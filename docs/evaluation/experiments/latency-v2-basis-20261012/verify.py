"""Verify six decisive faults and their quiet controls before timing delivery."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import re
import shutil
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[3]
sys.path.insert(0, str(STUDY/'docs/evaluation/common'))
import checker_output as checkerlib


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify(directory, checker, roots):
    manifest = json.loads((directory/'manifest.json').read_text())
    cases = [('nominal', manifest['nominal']['file'], 'violation', None)]
    cases += [(c['name'], c['fault']['file'], c['finding'], c['fault']['target_seq']) for c in manifest['cases']]
    frozen_hashes=json.loads((directory/'fixture-provenance.json').read_text())['files_sha256']
    summary = {}
    staged = directory/'verification-roots'
    staged.mkdir(exist_ok=True)
    for path in roots.glob('*.dsrv'):
        shutil.copy2(path, staged/path.name)
    (staged/'observation_clock.dsrv').write_text('use experimental::high_level_dsrv\ndef label() -> Str = '
                                               + json.dumps(manifest['journal_clock']) + '\n')
    names=set(re.findall(r'^\s*out\s+([A-Za-z_][A-Za-z0-9_]*)\s*:', (roots/'strengthened.dsrv').read_text(), re.M))
    for name,filename,finding,target in cases:
        capture = directory/filename
        if sha(capture)!=frozen_hashes[filename]:
            raise RuntimeError(f'frozen capture changed: {filename}')
        config = directory/(name+'.verify-input.json')
        config.write_text(json.dumps({'sources':{'journal':{
            'kind':'rpio-observation-clock-file', 'variable':'journal_input',
            'journal_clock':manifest['journal_clock'], 'files':[str(capture.resolve())], 'clock_values':[],
            'capture_checks':[{'records':len(capture.read_text().splitlines()), 'sha256':sha(capture), 'journal_clock':manifest['journal_clock']}]}}},indent=2)+'\n')
        command = [str(checker),str(staged/'strengthened.dsrv'),'--input-config',str(config),*checkerlib.FLAGS]
        result = subprocess.run(command,capture_output=True,text=True,timeout=180,env={**os.environ,'RUST_LOG':'error'})
        (directory/(name+'.verify.stdout')).write_text(result.stdout)
        (directory/(name+'.verify.stderr')).write_text(result.stderr)
        rows = checkerlib.parse(result.stdout)
        count = len(capture.read_text().splitlines())
        complete = result.returncode == 0 and set(rows)==names and all(set(v)==set(range(count)) for v in rows.values())
        true = [i+1 for i,v in rows.get(finding,{}).items() if v=='true']
        invalid = {k:[i+1 for i,v in rows.get(k,{}).items() if v=='true']
                   for k in ('journal_invalid','startup_incomplete','journal_incomplete')}
        valid = complete and not any(invalid.values()) and (not true if target is None else bool(true) and true[0]==target)
        summary[name] = {'passed':valid,'complete':complete,'records':count,
            'finding':finding,'first_finding_seq':true[0] if true else None,'target_seq':target,
            'returncode':result.returncode,'invalid':invalid,'journal_sha256':sha(capture),'command':command}
        print(f'{name}: {"PASS" if valid else "FAIL"}; first={true[0] if true else None}; target={target}',flush=True)
    report = {'passed':all(v['passed'] for v in summary.values()),'cases':summary,
              'checker_sha256':sha(checker),'root_files_sha256':{p.name:sha(p) for p in sorted(roots.glob('*.dsrv'))},
              'staged_root_files_sha256':{p.name:sha(p) for p in sorted(staged.glob('*.dsrv'))},
              'journal_clock':manifest['journal_clock'], 'clock_domain':'matched synthetic capture/replay',
              'manifest_sha256':sha(directory/'manifest.json')}
    (directory/'verification-current-roots.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--checker',required=True,type=Path)
    parser.add_argument('--roots',type=Path,default=STUDY/'docs/trustworthiness_specs/screw-detection')
    args=parser.parse_args()
    report=verify(args.directory.resolve(),args.checker.resolve(),args.roots.resolve())
    raise SystemExit(0 if report['passed'] else 1)
