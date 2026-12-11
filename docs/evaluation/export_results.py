#!/usr/bin/env python3
"""Collect completed paper summaries and their frozen provenance for slide editing."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path):
    return json.loads(path.read_text())


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def export(performance: Path, ablation: Path, out: Path) -> None:
    require(not out.exists(), 'Use a fresh export directory.')
    frozen = load(performance / 'frozen-provenance.json')
    for name, digest in frozen['frozen_subject_files_sha256'].items():
        require(sha(performance / 'subject' / name) == digest, f'Performance subject changed: {name}')
    require(sha(performance / 'fixtures/manifest.json') == frozen['fixture_manifest_sha256'],
            'Performance fixture manifest changed.')
    completion = load(performance / 'latency/completion.json')
    required = {'measurements_executed': 1800, 'valid_measurements': 1800,
                'controls_executed': 60, 'controls_quiet': 60,
                'warmups_executed': 60, 'warmups_quiet': 60,
                'trace_incomplete': 0, 'trial_errors': 0, 'invalid_measurements': 0}
    require(completion['full_matrix_complete'] and not completion['fatal_error'], 'Latency matrix incomplete.')
    for name, value in required.items():
        require(completion[name] == value, f'Latency gate failed: {name}')
    steady = load(performance / 'steady-memory/summary.json')
    require(len(steady['rows']) == len(frozen['rates']) and
            {row['records_per_sec'] for row in steady['rows']} == set(frozen['rates']),
            'Steady memory schedule incomplete.')
    # Failed capacity points remain diagnostics; only valid delivery points are headlines.
    require(any(row['steady_delivery_valid'] for row in steady['rows']), 'No valid steady memory point.')
    replay = load(performance / 'replay/summary.json')
    require(replay['measured_complete'] == replay['measured_expected'] == 3, 'Replay measurements incomplete.')

    protocol = load(ablation / 'protocol.json')
    summary = load(ablation / 'summary.json')
    cases = load(ablation / 'cases.json')
    results = [json.loads(line) for line in (ablation / 'results.jsonl').read_text().splitlines() if line.strip()]
    require(protocol['checker_sha256'] == frozen['checker_sha256'], 'Studies used different checker binaries.')
    require(summary['protocol_sha256'] == sha(ablation / 'protocol.json'), 'Ablation protocol changed.')
    require(protocol['case_index_sha256'] == sha(ablation / 'cases.json'), 'Ablation population changed.')
    for name, digest in protocol['subject_files_sha256'].items():
        require(sha(ablation / 'subject' / name) == digest, f'Ablation subject changed: {name}')
    for name, digest in frozen['frozen_subject_files_sha256'].items():
        if name.startswith('roots/'):
            require(protocol['subject_files_sha256'].get(name) == digest, f'Property roots differ: {name}')
    require(len(protocol['views']) == 11 and protocol['origins'].get('api-execution', 0) > 0,
            'Full views or standalone API origin absent.')
    require(dict(Counter(case['truth'] for case in cases)) == protocol['denominator'] == summary['frozen_denominator'],
            'Ablation denominator mismatch.')
    expected = {case['name'] for case in cases}
    require(len(results) == len(expected) == summary['cases'] and {row['name'] for row in results} == expected,
            'Ablation population not completely scored, or duplicate results.')
    dispositions = dict(Counter(row['disposition'] for row in results))
    require(dispositions == summary['dispositions'], 'Ablation disposition summary differs from ledger.')
    require(set(dispositions) <= {'detected', 'miss', 'quiet-control', 'source-rejection'},
            'Ablation contains source/runtime/comparison/control errors; inspect its ledger.')
    require(all(set(row.get('views', {})) == set(protocol['views'])
                for row in results if row['disposition'] != 'source-rejection'), 'Paired views incomplete.')
    errors = ablation / 'generation-errors.jsonl'
    require(not errors.exists() or not errors.read_text().strip(), 'Generation errors remain.')

    artifacts = {
        'performance': (performance, ['frozen-provenance.json', 'fixtures/manifest.json',
            'latency/completion.json', 'latency/summary.json', 'latency/latency-summary.csv',
            'latency/latency-by-witness.csv', 'steady-memory/summary.json',
            'steady-memory/steady-summary.csv', 'replay/summary.json', 'replay/replay-summary.csv']),
        'ablation': (ablation, ['protocol.json', 'summary.json', 'cases.json', 'results.jsonl', 'inapplicable.json']),
    }
    # Read every file before creating the export, so absent artifacts do not leave a partial bundle.
    hashes = {f'{group}/{name}': sha(directory / name)
              for group, (directory, names) in artifacts.items() for name in names}
    out.mkdir(parents=True)
    for group, (directory, names) in artifacts.items():
        for name in names:
            destination = out / group / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(directory / name, destination)
    (out / 'export-provenance.json').write_text(json.dumps({
        'purpose': 'Completed result artifacts for reviewed slide updates; domain misses retained',
        'performance': str(performance), 'ablation': str(ablation),
        'checker_sha256': frozen['checker_sha256'], 'files_sha256': hashes,
        'ablation_dispositions': dispositions,
        'denominator': protocol['denominator'],
        'missed_cases': sorted(row['name'] for row in results if row['disposition'] == 'miss'),
        'missed_expected_outputs': {row['name']: (row['certificate']['expected_property'] + '_violation'
            if row['certificate'].get('expected_property') in row.get('views', {}).get('F', {}).get('properties', {})
            else None) for row in results if row['disposition'] == 'miss'},
        'ablation_source_heads': protocol['sources']['heads'],
    }, indent=2) + '\n')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--performance', type=Path, required=True)
    parser.add_argument('--ablation', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    export(args.performance.resolve(), args.ablation.resolve(), args.out.resolve())


if __name__ == '__main__':
    main()
