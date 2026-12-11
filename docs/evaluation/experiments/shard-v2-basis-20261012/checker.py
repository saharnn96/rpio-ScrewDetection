"""Complete four-root replay; compiler/runtime failures never earn fault credit."""
from __future__ import annotations
import hashlib
import gzip
import json
import os
from pathlib import Path
import re
import subprocess

ROOTS = ('sahar', 'strengthened', 'pv-a', 'pv-b')
FLAGS = ['--runtime', 'dataflow', '--semantics', 'gradual-typed-untimed',
         '--execution-policy', 'synchronous', '--output-stdout']
ROW = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)\[(\d+)\] = (.*)$')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse(stdout):
    rows, duplicates = {}, []
    for line in stdout.splitlines():
        match = ROW.match(line)
        if match:
            name, row, value = match.groups()
            values = rows.setdefault(name, {})
            if int(row) in values:
                duplicates.append([name, int(row)])
            values[int(row)] = value
    return rows, duplicates


def replay(binary, roots, root, journal, directory, journal_clock, expected_records, timeout=180):
    import shutil
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    staged = directory / 'roots'
    shutil.copytree(roots, staged)
    (staged / 'observation_clock.dsrv').write_text(
        'use experimental::high_level_dsrv\ndef label() -> Str = ' + json.dumps(journal_clock) + '\n')
    config = directory / 'input.json'
    config.write_text(json.dumps({'sources': {'journal': {
        'kind': 'rpio-observation-clock-file', 'variable': 'journal_input',
        'journal_clock': journal_clock, 'files': [str(Path(journal).resolve())],
        'clock_values': [], 'capture_checks': [{'records': expected_records,
            'sha256': sha(journal), 'journal_clock': journal_clock}]}}}, indent=2) + '\n')
    spec = staged / f'{root}.dsrv'
    names = set(re.findall(r'^\s*out\s+([A-Za-z_][A-Za-z0-9_]*)\s*:', spec.read_text(), re.M))
    command = [str(binary), str(spec), '--input-config', str(config), *FLAGS]
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=timeout,
                              env={**os.environ, 'RUST_LOG': 'error'})
    except subprocess.TimeoutExpired as error:
        return {'status': 'timeout', 'error': repr(error), 'findings': {}, 'command': command}
    (directory / 'stdout.txt.gz').write_bytes(gzip.compress(done.stdout.encode(), mtime=0))
    (directory / 'stderr.txt').write_text(done.stderr)
    rows, duplicates = parse(done.stdout)
    complete = (done.returncode == 0 and not duplicates and set(rows) == names and
                all(set(values) == set(range(expected_records)) for values in rows.values()))
    incomplete = any(v == 'true' for v in rows.get('journal_incomplete', {}).values())
    # Native finite-source errors carry this explicit marker. An arbitrary
    # process failure or missing output cannot be labelled source rejection.
    rejection = done.returncode != 0 and 'RPIO observation file `' in done.stderr
    status = ('source-integrity-rejected' if rejection else
              'source-incomplete' if incomplete else
              'runtime-or-compile-error' if done.returncode != 0 else
              'complete' if complete else 'incomplete-output')
    return {'status': status, 'exit_code': done.returncode, 'command': command,
            'expected_outputs': sorted(names), 'duplicates': duplicates,
            'output_rows': {name: len(values) for name, values in rows.items()},
            'findings': {name: sorted(i for i, v in values.items() if v == 'true')
                         for name, values in rows.items()}, 'stderr_tail': done.stderr[-3000:]}


def score(kind, expected, baseline, edited):
    if kind in ('source-integrity', 'capture-integrity'):
        statuses = {result['status'] for result in edited.values()}
        return 'source-integrity-detected' if statuses == {'source-integrity-rejected'} else 'inconclusive'
    if any(result['status'] != 'complete' for result in edited.values()):
        return 'inconclusive'
    if kind == 'valid-control':
        # Processing positions shift on insertion; compare semantic counts.
        return 'quiet-control' if all(
            {k:len(v) for k,v in result['findings'].items()} ==
            {k:len(v) for k,v in baseline[root]['findings'].items()}
            for root,result in edited.items()) else 'control-changed-findings'
    new = set(edited['strengthened']['findings'].get(expected, [])) - set(
        baseline['strengthened']['findings'].get(expected, []))
    if expected != 'journal_invalid' and edited['strengthened']['findings'].get('journal_invalid'):
        return 'integrity-finding-for-domain-case'
    return 'property-detected' if new else 'property-missed'
