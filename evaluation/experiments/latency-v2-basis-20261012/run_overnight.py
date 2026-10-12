#!/usr/bin/env python3
import hashlib,json,os,subprocess,time
from pathlib import Path
import argparse
parser=argparse.ArgumentParser(description='Run frozen latency, steady-memory and replay, then a reviewed evaluation queue.')
parser.add_argument('--run',type=Path,required=True)
parser.add_argument('--study',type=Path,required=True)
parser.add_argument('--python',required=True)
args=parser.parse_args()
run=args.run.resolve();subject=run/'subject';python=args.python
study=args.study.resolve()
env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','TC_MEASUREMENTS_PER_CELL':'30','TC_ROOTS':str(subject/'roots')}
provenance=json.loads((run/'frozen-provenance.json').read_text())
for name,digest in provenance['frozen_subject_files_sha256'].items():
 if hashlib.sha256((subject/name).read_bytes()).hexdigest()!=digest:raise RuntimeError('frozen subject changed: '+name)
manifest=run/'fixtures/manifest.json'
if hashlib.sha256(manifest.read_bytes()).hexdigest()!=provenance['fixture_manifest_sha256']:raise RuntimeError('fixture manifest changed')
raw=json.loads(manifest.read_text())
for case in raw['cases']:
 name=case['fault']['file'];wanted=json.loads((run/'fixtures/fixture-provenance.json').read_text())['files_sha256'][name]
 if hashlib.sha256((run/'fixtures'/name).read_bytes()).hexdigest()!=wanted:raise RuntimeError('fixture changed: '+name)
if hashlib.sha256((run/'fixtures/long-healthy.jsonl').read_bytes()).hexdigest()!=raw['steady']['sha256']:raise RuntimeError('long fixture changed')
rates='128,256,512,768,1024,1152,1280,1408,1536,2048'
base=[python,str(subject/'driver/run.py')];common=['--variant','v2-basis','--checker',str(subject/'trustworthiness_checker'),'--manifest',str(manifest)]
redis_pid=subprocess.check_output(['podman','inspect','--format','{{.State.Pid}}','seams-2027-twright-redis'],text=True).strip()
phases=[('latency',base+['latency',*common,'--rates',rates,'--redis','127.0.0.1:16381','--redis-pid',redis_pid,str(run/'latency')]),('steady-memory',base+['steady',*common,'--rates',rates,'--redis-port','16661',str(run/'steady-memory')]),('replay',base+['replay',*common,'--repeats','3','--warmups','1',str(run/'replay')])]
def status(phase,**data):
 p=run/'status.json';tmp=run/'status.json.tmp';tmp.write_text(json.dumps({'phase':phase,'updated_at':time.time(),**data},indent=2)+'\n');tmp.replace(p)
for name,command in phases:
 status(name,command=command);print('START',name,flush=True)
 with (run/(name+'.log')).open('w') as output:
  code=subprocess.call(command,cwd=study,env=env,stdout=output,stderr=subprocess.STDOUT)
 if code:status('failed',failed_phase=name,exit_code=code);raise SystemExit(code)
 if name=='latency':
  result=json.loads((run/'latency/completion.json').read_text())
  if not (result['full_matrix_complete'] and result['measurements_executed']==1800 and result['valid_measurements']==1800 and result['controls_quiet']==60 and result['warmups_quiet']==60 and result['trace_incomplete']==0 and result['trial_errors']==0):
   status('failed',failed_phase=name,reason='full coverage/control/trace checks',completion=result);raise SystemExit(1)
 if name=='replay':
  result=json.loads((run/'replay/summary.json').read_text())
  if result['measured_complete']!=3:status('failed',failed_phase=name,reason='replay completion',summary=result);raise SystemExit(1)
 print('DONE',name,flush=True)
status('performance-complete-awaiting-ablation-api-gate')
# Root writes this script only after the standalone API-origin port is certified
# and its exact current source/checker/population provenance is ready to freeze.
after=run/'after-performance.sh'
while not after.exists():time.sleep(30)
status('reviewed-evaluation-queue',script=str(after));print('START reviewed-evaluation-queue',flush=True)
code=subprocess.call(['/usr/bin/bash',str(after)],cwd=study,env={**env,'PYTHONPATH':os.environ.get('RPIO_SOURCE',str(study.parent/'RoboSAPIENS-Adaptive-Platform-worktree-2026-10-12'))+':'+str(study)})
status('complete' if code==0 else 'failed',exit_code=code);raise SystemExit(code)
