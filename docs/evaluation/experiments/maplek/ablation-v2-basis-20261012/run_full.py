"""Fresh v2 ablation: capture, certify, freeze, then pair every C1–C10 row.

Run phases separately. Native source rejection, runtime errors, incomplete rows,
misses and source-generation failures have distinct dispositions. Previous v4
numbers are never imported into this population or its denominator.
"""
from __future__ import annotations
import argparse
from collections import Counter
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
STUDY=HERE.parents[4]
sys.path.insert(0,str(STUDY))
from full_workloads import NAMES, run
from execution_population import Injection, sites
from population import INAPPLICABLE, cases, verify_certificate, rank
from native_projection import SourcePremiseError
from projection import VIEWS, project
from replay import native, crosscheck
from witnesses import classify
from api_population import cases as api_cases, value_pool


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n');temporary.replace(path)


def append(path,value):
    with Path(path).open('a') as stream:
        stream.write(json.dumps(value,separators=(',',':'))+'\n');stream.flush();os.fsync(stream.fileno())


def load(path):
    return json.loads(Path(path).read_text())


def records(path):
    with (gzip.open(path,'rt') if str(path).endswith('.gz') else open(path)) as stream:
        return [json.loads(line) for line in stream]


def status(args,phase,**data):
    write(args.out/'status.json',{'phase':phase,'updated_at':time.time(),**data})


def source_state(args):
    import importlib
    for name in ('rpio_observation', 'rpclpy'):
        package = importlib.import_module(name)
        loaded = Path(package.__file__).resolve().parent
        if loaded != args.rpio.resolve() / name:
            raise RuntimeError(f'{name} imported from {loaded}, not selected RPIO checkout; set PYTHONPATH')
    files=list(HERE.glob('*.py'))+list((STUDY/'docs/evaluation/common').glob('*.py'))+[HERE/'campaign-policy.json',args.consistency,STUDY/'src/Resources/simulation.py']
    files += list(args.roots.glob('*.dsrv'))
    for directory in (STUDY/'src/Realization/ManagingSystem',STUDY/'src/Realization/ManagedSystem',args.rpio/'rpio_observation',args.rpio/'rpclpy'):
        files += [p for p in directory.rglob('*') if p.suffix in ('.py','.json','.yaml')]
    heads={name:subprocess.check_output(['git','-C',str(path),'rev-parse','HEAD'],text=True).strip()
           for name,path in (('study',STUDY),('producer',args.rpio))}
    return {'heads':heads,'files_sha256':{str(p.resolve()):sha(p) for p in sorted(set(files))}}


def capture(args):
    args.out.mkdir(parents=True,exist_ok=True)
    protocol=args.out/'capture-protocol.json'
    state=source_state(args)
    if protocol.exists() and load(protocol)['sources']!=state:
        raise RuntimeError('capture source changed; use a fresh output directory')
    write(protocol,{'basis':'native-v2-plus-current-callbacks','sources':state,
                   'behaviours':NAMES,'transports':args.transports.split(',')})
    index=load(args.out/'captures.json') if (args.out/'captures.json').exists() else []
    for transport in args.transports.split(','):
        for name in NAMES:
            label=f'{name}@{transport}'
            if any(item['name']==label for item in index):
                continue
            directory=args.out/'captures'/label
            if directory.exists():
                directory=directory/f'attempt-{len(list(directory.glob("attempt-*")))+1:03}'
            try:
                raw,effects,trial=run(name,transport,directory,redis={'host':'127.0.0.1','port':args.port,'db':0})
                item={'name':label,'behaviour':name,'transport':transport,
                      'journal':str((directory/trial['journal_file']).relative_to(args.out)),
                      'journal_sha256':trial['sha256'],'trial':trial,'effects':effects}
                index.append(item);write(args.out/'captures.json',index)
                status(args,'capture',completed=len(index),current=label)
                print('captured',label,len(raw),flush=True)
            except Exception as error:
                append(args.out/'generation-errors.jsonl',{'phase':'capture','name':label,'error':repr(error)})
                status(args,'capture-error',current=label,error=repr(error));raise


def save_case(args,case):
    directory=args.out/'cases'/case['name'];directory.mkdir(parents=True,exist_ok=True)
    raw=''.join(json.dumps(r,separators=(',',':'),sort_keys=True)+'\n' for r in case['records']).encode()
    archive=directory/'journal.jsonl.gz';archive.write_bytes(gzip.compress(raw,mtime=0))
    metadata={k:v for k,v in case.items() if k!='records'}
    metadata.update(journal=str(archive.relative_to(args.out)),journal_sha256=hashlib.sha256(raw).hexdigest(),records=len(case['records']))
    write(directory/'case.json',metadata)
    return metadata


def generate(args):
    if source_state(args)!=load(args.out/'capture-protocol.json')['sources']:
        raise RuntimeError('source changed after capture')
    policy=load(HERE/'campaign-policy.json')
    index=load(args.out/'captures.json')
    existing=load(args.out/'cases.json') if (args.out/'cases.json').exists() else []
    done={c['name'] for c in existing}
    def retain(case):
        if case['name'] not in done:
            case['truth'],case['certificate'],case['certificates']=classify(case['records'],case['truth'],case['certificate'])
            existing.append(save_case(args,case));done.add(case['name']);write(args.out/'cases.json',existing)
            status(args,'generate',cases=len(existing),current=case['name'])
    for capture in index:
        clock = capture['trial']['journal_clock']
        raw=records(args.out/capture['journal']);label=capture['name']
        retain({'name':label,'journal_clock':clock,'origin':'application-execution','family':'unchanged-capture','truth':'valid-control',
                'paired_control':None,'certificate':{'predicate':'unchanged actual callback capture','sha256':capture['journal_sha256']},'records':raw})
        for candidate in cases(raw,label,args.capture_limit,args.seed):
            candidate['journal_clock'] = clock
            if not verify_certificate(candidate,raw):
                raise AssertionError(f'independent raw certificate failed: {candidate["name"]}')
            retain(candidate)
        execution_groups={}
        for site in sites(raw,policy):
            if site['family'] in ('rmw-interleaving','handoff-interleaving') and capture['transport']=='redis':
                continue
            group=tuple(site[k] for k in ('family','role','kind','key','target'))
            execution_groups.setdefault(group,[]).append(site)
        selected_sites=[site for group in sorted(execution_groups) for site in
            sorted(execution_groups[group],key=lambda s:rank(args.seed,label,*group,s['ordinal']))[:args.execution_limit]]
        for number,site in enumerate(selected_sites):
            name=f'{label}-execution-{number:04}-{site["family"]}-{site["target"]}'
            if name in done:
                continue
            injection=Injection(site)
            directory=args.out/'execution-captures'/name
            if directory.exists():
                directory=directory/f'attempt-{len(list(directory.glob("attempt-*")))+1:03}'
            try:
                edited,effects,trial=run(capture['behaviour'],capture['transport'],directory,
                    redis={'host':'127.0.0.1','port':args.port,'db':0},injection=injection)
                certificate=injection.certificate(edited,policy)
                retain({'name':name,'journal_clock':trial['journal_clock'],'origin':'application-execution','family':site['family'],
                    'truth':site['truth'],'paired_control':label,'certificate':certificate,
                    'site':site,'effects':effects,'trial':trial,'records':edited})
            except Exception as error:
                append(args.out/'generation-errors.jsonl',{'phase':'execution','name':name,'site':site,'error':repr(error)})
    pool=value_pool(records(args.out/c['journal']) for c in index)
    for candidate in api_cases(pool):
        retain(candidate)
    write(args.out/'inapplicable.json',{'native_basis':'v2 external references',
        'schema4_only_operators':INAPPLICABLE,'disposition':'not expressible; excluded before denominator freeze',
        'application_interleavings':'retained nested handoff/RMW API operators use LocalBus with memory or Redis store; asynchronous Redis delivery cannot execute a synchronous nested callback, so that transport/site combination is not applicable'})


def freeze(args):
    if source_state(args)!=load(args.out/'capture-protocol.json')['sources']:
        raise RuntimeError('source changed after generation')
    source=args.out/'subject';source.mkdir(exist_ok=True)
    roots=source/'roots';roots.mkdir(exist_ok=True)
    for p in args.roots.glob('*.dsrv'):
        shutil.copy2(p,roots/p.name)
    shutil.copy2(args.consistency,source/'consistency.dsrv')
    binary=source/'trustworthiness_checker';shutil.copy2(args.checker,binary)
    case_index=load(args.out/'cases.json')
    for case in case_index:
        raw=gzip.decompress((args.out/case['journal']).read_bytes())
        if hashlib.sha256(raw).hexdigest()!=case['journal_sha256']:
            raise AssertionError('case changed before freeze')
    protocol={'basis':'native-v2-plus-current-improvements','sources':source_state(args),
        'checker_sha256':sha(binary),'case_index_sha256':sha(args.out/'cases.json'),
        'subject_files_sha256':{str(p.relative_to(source)):sha(p) for p in source.rglob('*') if p.is_file()},
        'seed':args.seed,'capture_limit':args.capture_limit,'execution_limit':args.execution_limit,'views':list(VIEWS),
        'denominator':dict(Counter(c['truth'] for c in case_index)),
        'origins':dict(Counter(c['origin'] for c in case_index)),
        'inapplicable':load(args.out/'inapplicable.json'),'frozen_at':time.time()}
    write(args.out/'protocol.json',protocol);status(args,'frozen',cases=len(case_index),denominator=protocol['denominator'])


def compact(directory):
    for suffix in ('.stdout','.stderr','.jsonl','.input'):
        for path in directory.glob('*'+suffix):
            if path.exists():
                data=path.read_bytes();path.with_name(path.name+'.gz').write_bytes(gzip.compress(data,mtime=0));path.unlink()


def score(args):
    protocol=load(args.out/'protocol.json');subject=args.out/'subject'
    for name,wanted in protocol['subject_files_sha256'].items():
        if sha(subject/name)!=wanted:
            raise RuntimeError('frozen subject changed')
    if sha(args.out/'cases.json')!=protocol['case_index_sha256']:
        raise RuntimeError('frozen population changed')
    completed=set()
    results=args.out/'results.jsonl'
    if results.exists():
        completed={row['name'] for row in records(results)}
    for case in load(args.out/'cases.json'):
        if case['name'] in completed:
            continue
        directory=args.out/'scores'/case['name'];directory.mkdir(parents=True,exist_ok=True)
        result={'name':case['name'],'truth':case['truth'],'origin':case['origin'],'family':case['family'],
                'certificate':case['certificate'],'certificates':case.get('certificates',[]),'journal_sha256':case['journal_sha256']}
        start=time.monotonic()
        try:
            raw=records(args.out/case['journal'])
            actual=hashlib.sha256(''.join(json.dumps(r,separators=(',',':'),sort_keys=True)+'\n' for r in raw).encode()).hexdigest()
            if actual!=case['journal_sha256']:
                raise AssertionError('frozen journal changed')
            native_result=native(raw,subject/'trustworthiness_checker',subject/'roots',directory,'native',case['journal_clock'])
            result['native']=native_result
            try:
                list(project(raw,'F'))
            except SourcePremiseError as error:
                result.update(disposition='source-rejection' if case['truth']=='source-rejection' and native_result['source_rejected'] else 'unexpected-source-premise-error',error=str(error))
            else:
                if not native_result['complete']:
                    result['disposition']='native-runtime-or-source-error'
                elif case['truth']=='source-rejection':
                    result['disposition']='missed-source-rejection'
                else:
                    result['views']={view:crosscheck(project(raw,view),subject/'trustworthiness_checker',
                        subject/'consistency.dsrv',directory,'view-'+str(number)) for number,view in enumerate(VIEWS)}
                    expected=case['certificate'].get('expected_property')
                    full=result['views']['F']['properties']
                    found=(bool(full[expected]['violation_rows']) if case['truth']=='fault' and expected in full
                           else any(p['violation_rows'] for p in full.values()))
                    result['disposition']=('detected' if found else 'miss') if case['truth']=='fault' else ('control-finding' if found else 'quiet-control')
        except Exception as error:
            result.update(disposition='replay-error',error=repr(error))
        finally:
            compact(directory)
        result['seconds']=time.monotonic()-start
        append(results,result);completed.add(case['name'])
        status(args,'score',completed=len(completed),current=case['name'],disposition=result['disposition'])
        print(case['name'],result['disposition'],flush=True)
    dispositions=Counter(row['disposition'] for row in records(results))
    write(args.out/'summary.json',{'protocol_sha256':sha(args.out/'protocol.json'),
        'frozen_denominator':protocol['denominator'],'dispositions':dict(dispositions),
        'cases':len(completed),'paired_replays':sum(len(row.get('views',{})) for row in records(results))})
    status(args,'complete',cases=len(completed),dispositions=dict(dispositions))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=('capture','generate','freeze','score'))
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--checker',type=Path,required=True)
    parser.add_argument('--roots',type=Path,default=STUDY/'docs/trustworthiness_specs/screw-detection')
    parser.add_argument('--rpio',type=Path,default=Path(os.environ.get('RPIO_SOURCE', STUDY.parent/'RoboSAPIENS-Adaptive-Platform-worktree-2026-10-12')))
    parser.add_argument('--consistency',type=Path,default=HERE/'consistency.dsrv')
    parser.add_argument('--transports',default='local,redis-store,redis')
    parser.add_argument('--port',type=int,default=16381)
    parser.add_argument('--capture-limit',type=int,default=4)
    parser.add_argument('--execution-limit',type=int,default=1)
    parser.add_argument('--seed',type=int,default=0)
    args=parser.parse_args();args.out=args.out.resolve();args.checker=args.checker.resolve()
    globals()[args.phase](args)
