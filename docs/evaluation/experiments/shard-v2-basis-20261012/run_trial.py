"""Bounded v2 SHARD trial with frozen subjects and paired complete controls.

The paper hazard catalogue remains unchanged. This working port exercises five
representable smoke recipes, two source-integrity cases, verified-extent
truncation and an identical immutable-definition control.
"""
from __future__ import annotations
import argparse
from collections import Counter
import datetime
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[3]
import checker
import mutations


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def failed(counts):
    return any(counts.get(name, 0) for name in (
        'inconclusive', 'property-missed', 'unusable-baseline', 'capture-error',
        'control-changed-findings', 'integrity-finding-for-domain-case'))


def write(path, value):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')
    temporary.replace(path)


def changes(before, after, path=''):
    """Monitor-independent field witness; array edits preserve full evidence."""
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(before.keys() | after.keys()):
            if key not in before or key not in after:
                yield {'path': f'{path}/{key}', 'before_present': key in before,
                       'after_present': key in after, 'before': before.get(key), 'after': after.get(key)}
            else:
                yield from changes(before[key], after[key], f'{path}/{key}')
    elif isinstance(before, list) and isinstance(after, list) and len(before) == len(after):
        for index, (left, right) in enumerate(zip(before, after)):
            yield from changes(left, right, f'{path}/{index}')
    elif before != after:
        if isinstance(before, list) and isinstance(after, list):
            yield {'path': path, 'before_count': len(before), 'after_count': len(after)}
        else:
            yield {'path': path, 'before': before, 'after': after}


def encode(records):
    return ''.join(json.dumps(record, separators=(',', ':')) + '\n' for record in records).encode()


def freeze_case(directory, data, *, parent=None, recipe='unchanged', kind='valid-control', witness=None):
    directory.mkdir(parents=True, exist_ok=False)
    journal = directory / 'journal.jsonl'
    journal.write_bytes(data)
    archive = directory / 'journal.jsonl.gz'
    archive.write_bytes(gzip.compress(data, mtime=0))
    certificate = {'created': now(), 'recipe': recipe, 'kind': kind,
        'journal_sha256': checker.sha(journal), 'archive_sha256': checker.sha(archive),
        'records': len(data.splitlines()), 'paired_capture_sha256': parent, 'field_witness': witness or []}
    write(directory / 'case.json', certificate)
    return journal, certificate


def freeze_subject(args):
    subject = args.output / 'subject'
    subject.mkdir()
    shutil.copy2(args.checker, subject / 'trustworthiness_checker')
    shutil.copytree(args.roots, subject / 'roots')
    scripts = subject / 'runner'
    scripts.mkdir()
    for path in HERE.glob('*.py'):
        shutil.copy2(path, scripts / path.name)
    # Future capture rounds import a private producer/application snapshot.
    application = subject / 'application'
    application.mkdir()
    for name in ('managed_system', 'managing_system'):
        shutil.copytree(STUDY / 'src' / name, application / name, ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(STUDY / 'src/rpio_screw_detection', application / 'rpio_screw_detection',
                    ignore=shutil.ignore_patterns('__pycache__'))
    rpio = subject / 'rpio'
    rpio.mkdir()
    for name in ('rpclpy', 'rpio_observation'):
        shutil.copytree(args.rpio / name, rpio / name, ignore=shutil.ignore_patterns('__pycache__'))
    helper = subject / 'helpers'
    helper.mkdir()
    basis = STUDY / 'docs/evaluation/experiments/maplek/ablation-v2-basis-20261012'
    for name in ('full_workloads.py', 'native_projection.py'):
        shutil.copy2(basis / name, helper / name)
    return subject


def capture(subject, name, transport, directory, redis, python):
    command = [str(python), str(subject / 'runner/capture.py'), name, transport,
               str(directory), json.dumps(redis)]
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONPATH': os.pathsep.join(str(subject / name)
            for name in ('application', 'rpio', 'helpers'))}
    done = subprocess.run(command, capture_output=True, text=True, timeout=150, env=env)
    if done.returncode:
        raise RuntimeError(f'capture failed ({done.returncode}): {done.stderr[-3000:]}')
    trial = json.loads((directory / 'capture-metadata.json').read_text())
    return directory / trial['journal_file'], trial


def verify_capture(path, trial):
    data = path.read_bytes()
    if not data.endswith(b'\n') or checker.sha(path) != trial['sha256']:
        raise ValueError('capture bytes differ from producer-verified source')
    records = [json.loads(line) for line in data.splitlines()]
    if len(records) != trial['record_count'] or not records:
        raise ValueError('capture record count differs from verified source')
    if trial['journal_clock'] not in ('python:time.time_ns', 'redis.server.time'):
        raise ValueError('unsupported producer clock metadata')
    if any(record.get('schema_version') != 2 for record in records):
        raise ValueError('classic v2 capture required')
    return data, records


def main(args):
    args.output.mkdir(parents=True, exist_ok=False)
    subject = freeze_subject(args)
    binary, roots = subject / 'trustworthiness_checker', subject / 'roots'
    output_sets = {name: sorted(__import__('re').findall(
        r'^\s*out\s+([A-Za-z_][A-Za-z0-9_]*)\s*:', (roots / f'{name}.dsrv').read_text(), __import__('re').M))
        for name in checker.ROOTS}
    protocol = {'started': now(), 'basis': 'classic-v2-event-journal-plus-Knowledge-journal',
        'scope': 'bounded SHARD smoke port; hazard catalogue unchanged',
        'checker_sha256': checker.sha(binary), 'root_output_sets': output_sets,
        'subject_sha256': {str(path.relative_to(subject)): checker.sha(path)
            for path in sorted(subject.rglob('*')) if path.is_file()},
        'source_heads': {name: subprocess.check_output(['git', '-C', str(path), 'rev-parse', 'HEAD'], text=True).strip()
            for name, path in (('ScrewDetection', STUDY), ('RPIO', args.rpio))},
        'workloads': args.names.split(','), 'transports': args.transports.split(','),
        'rounds': args.rounds, 'hours': args.hours, 'inapplicable': mutations.INAPPLICABLE,
        'recipes': {name: {'kind': kind, 'expected_output': expected}
                    for name, (_, kind, expected) in mutations.MUTATIONS.items()},
        'credit': 'complete native paired replay with a new expected property finding; explicit source rejection scored separately',
        'prior_workflow': 'bounded-observation-v3-20261009/shard.py at ScrewDetection 5d0d692; source verification, immutable derivatives and complete paired replay retained',
        'property_source': str(args.roots), 'capture_python': str(args.python),
        'runner_python': sys.executable, 'runner_python_version': sys.version,
        'capture_index': str(args.capture_index) if args.capture_index else None}
    write(args.output / 'protocol.json', protocol)
    counts = Counter()
    state = {'state': 'running', 'started': now()}
    started = time.monotonic()
    def checkpoint():
        state.update(updated=now(), elapsed_seconds=time.monotonic()-started, counts=dict(counts))
        write(args.output / 'status.json', state)
    def replay_all(path, directory, clock, expected_records):
        results = {}
        for root in checker.ROOTS:
            results[root] = checker.replay(binary, roots, root, path, directory / root,
                                          clock, expected_records, args.timeout)
            write(directory / f'{root}.result.json', results[root])
        return results
    reused = json.loads(args.capture_index.read_text()) if args.capture_index else None
    checkpoint()
    with (args.output / 'results.jsonl').open('a', buffering=1) as ledger:
        try:
            for round_no in range(args.rounds):
                for name in args.names.split(','):
                    for transport in args.transports.split(','):
                        if time.monotonic() - started > args.hours * 3600:
                            state['state'] = 'time-limit-complete'
                            return bool(failed(counts))
                        label = f'{round_no:03}-{name}-{transport}'
                        state['current'] = label
                        checkpoint()
                        capture_dir = args.output / label
                        capture_dir.mkdir()
                        try:
                            if reused is None:
                                path, trial = capture(subject, name, transport, capture_dir / 'capture',
                                                      {'host': '127.0.0.1', 'port': args.port, 'db': 0}, args.python)
                            else:
                                selected = next(item for item in reused if item['name'] == f'{name}@{transport}')
                                path = args.capture_index.parent / selected['journal']
                                trial = selected['trial']
                            data, records = verify_capture(path, trial)
                        except Exception as error:
                            counts['capture-error'] += 1
                            ledger.write(json.dumps({'capture': label, 'status': 'capture-error', 'error': repr(error)}) + '\n')
                            checkpoint()
                            continue
                        counts['captures'] += 1
                        clock = trial['journal_clock']
                        baseline_dir = capture_dir / 'baseline'
                        baseline_path, certificate = freeze_case(baseline_dir, data)
                        write(baseline_dir / 'producer-trial.json', trial)
                        baseline = replay_all(baseline_path, baseline_dir, clock, len(records))
                        if any(result['status'] != 'complete' or result['findings'].get('journal_invalid')
                               for result in baseline.values()):
                            counts['unusable-baseline'] += 1
                            ledger.write(json.dumps({'capture': label, 'status': 'unusable-baseline', 'baseline': baseline}) + '\n')
                            checkpoint()
                            continue
                        for recipe, (mutate, kind, expected) in mutations.MUTATIONS.items():
                            try:
                                edited = mutate(records)
                                witness = list(changes(records, edited))
                                if not witness:
                                    raise ValueError('mutation changed no native field')
                            except (StopIteration, IndexError, AssertionError, ValueError) as error:
                                counts['inapplicable-site'] += 1
                                ledger.write(json.dumps({'case': label+'/'+recipe, 'status': 'inapplicable-site', 'error': repr(error)}) + '\n')
                                checkpoint()
                                continue
                            directory = capture_dir / recipe
                            edited_path, frozen = freeze_case(directory, encode(edited), parent=certificate['journal_sha256'],
                                                               recipe=recipe, kind=kind, witness=witness)
                            # Truncation keeps the declared source extent; all other
                            # recipes explicitly declare their derived record count.
                            extent = len(records) if kind == 'capture-integrity' else len(edited)
                            results = replay_all(edited_path, directory, clock, extent)
                            outcome = checker.score(kind, expected, baseline, results)
                            counts['cases'] += 1
                            counts[outcome] += 1
                            counts[f'{recipe}/{outcome}'] += 1
                            ledger.write(json.dumps({'case': label+'/'+recipe, 'status': outcome,
                                'kind': kind, 'expected_output': expected, 'case_sha256': checker.sha(directory/'case.json'),
                                'journal_sha256': frozen['journal_sha256'], 'native': results}) + '\n')
                            checkpoint()
            state['state'] = 'schedule-complete'
        except BaseException as error:
            state.update(state='failed', error=repr(error))
            raise
        finally:
            checkpoint()
            print(json.dumps(state), flush=True)
    return bool(failed(counts))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--checker', type=Path, required=True)
    parser.add_argument('--python', type=Path, default=Path(sys.executable),
                        help='Python environment with application dependencies for fresh captures')
    parser.add_argument('--roots', type=Path, default=STUDY/'docs/trustworthiness_specs/screw-detection')
    parser.add_argument('--rpio', type=Path, default=Path(os.environ.get('RPIO_SOURCE', STUDY.parent/'RoboSAPIENS-Adaptive-Platform-worktree-2026-10-12')))
    parser.add_argument('--capture-index', type=Path, help='verified existing captures.json for functional smoke only')
    parser.add_argument('--names', default='clean')
    parser.add_argument('--transports', default='local')
    parser.add_argument('--rounds', type=int, default=1)
    parser.add_argument('--hours', type=float, default=8)
    parser.add_argument('--port', type=int, default=16381)
    parser.add_argument('--timeout', type=int, default=180)
    args = parser.parse_args()
    if args.rounds < 1 or args.hours <= 0:
        parser.error('rounds and hours must be positive')
    if not set(args.names.split(',')) <= {'clean','identity','retry','retry_interleaved','starvation','recovery','abort','abort_interleaved'}:
        parser.error('unknown workload')
    if not set(args.transports.split(',')) <= {'local','redis-store','redis'}:
        parser.error('unknown transport')
    for name in ('output','checker','roots','rpio','capture_index'):
        if getattr(args,name) is not None:
            setattr(args,name,getattr(args,name).resolve())
    raise SystemExit(main(args))
