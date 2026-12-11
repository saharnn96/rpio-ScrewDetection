"""Execute and compare every P1–P10 row, retaining complete replay evidence."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from projection import HERE, REQUIREMENTS, write_input
from reference import evaluate

sys.path.insert(0, str(HERE.parents[4] / 'docs/evaluation/common'))
import checker_output as checkerlib


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def crosscheck(facts, binary, spec, directory, label):
    facts = list(facts)
    expected = list(evaluate(facts))
    path = Path(directory) / f'{label}.input'
    write_input(facts, path)
    cmd = [str(binary), str(spec), '--input-file', str(path), *checkerlib.FLAGS]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180,
                            env={**os.environ, 'RUST_LOG': 'error'})
    Path(directory, f'{label}.stdout').write_text(result.stdout)
    Path(directory, f'{label}.stderr').write_text(result.stderr)
    rows = checkerlib.parse(result.stdout)
    if result.returncode:
        raise RuntimeError(f'{label}: checker failed ({result.returncode}): {result.stderr[-1600:]}')
    summary = {}
    for prop in REQUIREMENTS:
        for field in ('status', 'violation'):
            name = f'{prop}_{field}'
            observed = rows.get(name, {})
            if set(observed) != set(range(len(expected))):
                raise AssertionError(f'{label}: incomplete {name}: {len(observed)} / {len(expected)}')
            for tick, row in enumerate(expected):
                want = str(row[prop][field]).lower()
                if observed[tick] != want:
                    raise AssertionError(f'{label}: {name}[{tick}]={observed[tick]}, expected {want}')
        summary[prop] = {'violation_rows': [i for i, row in enumerate(expected) if row[prop]['violation']],
                         'not_observable_rows': sum(row[prop]['status'] == 1 for row in expected),
                         'invalid_premise_rows': sum(row[prop]['status'] == 2 for row in expected)}
    return {'rows': len(facts), 'command': cmd, 'input_sha256': sha(path), 'properties': summary}


def file_config(path, journal_clock, variable='observation'):
    if journal_clock not in ('python:time.time_ns', 'redis.server.time'):
        raise ValueError('actual capture needs its frozen producer clock label')
    return {'sources': {'journal': {'kind':'rpio-observation-clock-file',
            'variable':variable, 'journal_clock':journal_clock,
            'files':[str(path)], 'clock_values':[], 'capture_checks':[{'records':len(Path(path).read_text().splitlines()), 'sha256':sha(path), 'journal_clock':journal_clock}]}}}


def native(records, binary, roots, directory, label, journal_clock):
    """Validate the native v2 source and retain all complete coordinator findings."""
    import shutil
    staged = Path(directory) / 'native-spec'
    staged.mkdir(exist_ok=True)
    for path in Path(roots).glob('*.dsrv'):
        shutil.copy2(path, staged / path.name)
    # The source's configured physical clock and the facade Arrival label agree.
    clock_module = staged / 'observation_clock.dsrv'
    clock_module.write_text('use experimental::high_level_dsrv\ndef label() -> Str = '
                            + json.dumps(journal_clock) + '\n')
    spec = staged / 'probe.dsrv'
    spec.write_text(SPEC)
    path = Path(directory) / f'{label}.jsonl'
    path.write_text(''.join(json.dumps(r, separators=(',', ':')) + '\n' for r in records))
    config = Path(directory) / f'{label}.input.json'
    config.write_text(json.dumps(file_config(path, journal_clock), indent=2) + '\n')
    command = [str(binary), str(spec), '--input-config', str(config), *checkerlib.FLAGS]
    result = subprocess.run(command, capture_output=True, text=True, timeout=180,
                            env={**os.environ, 'RUST_LOG': 'error'})
    Path(directory, f'{label}.native.stdout').write_text(result.stdout)
    Path(directory, f'{label}.native.stderr').write_text(result.stderr)
    rows = checkerlib.parse(result.stdout)
    rows_complete = all(set(rows.get(k, {})) == set(range(len(records)))
                        for k in ('library_invalid', 'finding', 'source_incomplete'))
    source_incomplete = any(v == 'true' for v in rows.get('source_incomplete', {}).values())
    source_rejected = source_incomplete or (result.returncode != 0 and 'RPIO observation file `' in result.stderr)
    complete = result.returncode == 0 and rows_complete and not source_incomplete
    return {'complete': complete, 'returncode': result.returncode, 'command': command,
            'journal_sha256': sha(path), 'journal_clock': journal_clock,
            'source_rejected':source_rejected, 'source_incomplete':source_incomplete,
            'rows_complete':rows_complete, 'stderr_tail':result.stderr[-2400:],
            'staged_files_sha256': {p.name:sha(p) for p in staged.glob('*.dsrv')},
            'coordinator_invalid': any(x == 'true' for x in rows.get('library_invalid', {}).values()),
            'findings': sorted(set(rows.get('finding', {}).values()))}


SPEC = """use experimental::high_level_dsrv
mod classic_wire
mod journal_v2
mod timing_v2
mod state_v2
mod events_v2
mod declarations
mod schema
mod v2_adapter
mod observation_clock
use v2_adapter::{self, Input}
use timing_v2::{self, Observation}
use declarations::*
use schema::*
use state_v2::{self, Started, Stepped, JournalState, Finding}
use std::option::Option

def opened(s: Started<Knowledge, Message, Trigger, Bool>) -> Bool = false
def stepped(s: Stepped<Knowledge, Message, Trigger, Bool>) -> Bool = false
def consumed(topic: Str) -> Bool = true
in observation: v2_adapter::Input
aux journal: Observation<Knowledge, Message, Trigger, JournalTime> = v2_adapter::adapt(observation)
aux state: JournalState<Knowledge, Message, Trigger, Bool> =
  state_v2::track::<opened, stepped, consumed>(journal)
out library_invalid: Bool = state.report.invalid
out finding: Option<Finding> = state.finding
out source_incomplete: Bool = v2_adapter::incomplete(observation)
"""
