# SHARD on the selected v2 basis

This is a working port for bounded SHARD trials. It uses the classic v2 Phase/event
journal and exact immutable Knowledge journal with the current TC runtime and
current ScrewDetection properties. It preserves the verified-source, immutable
derivative, paired baseline and complete replay rules of the pre-simplification
workflow at `ScrewDetection 5d0d692`,
`evaluation/experiments/maplek/bounded-observation-v3-20261009/shard.py`.

The earlier native-v2 full campaign and its monolithic 51-output property file are
historical references. The selected property set is the current four roots:
Sahar (23 outputs), strengthened (35), PV-A (8) and PV-B (8). Their exact module
hashes and declared outputs are frozen in each run's `protocol.json`. The current
C1–C10 consistency population remains in
`../maplek/ablation-v2-basis-20261012`; this smoke trial does not replace it or
import its denominator. The SHARD hazard catalogue has not been revised.

Five existing smoke recipes remain representable: remove a required event
reference, cite an unacquired older reference, remove a consuming callback's
cause, coherently change a Detections entropy definition, and delay subsequent
arrivals by 30 seconds. A missing cause is wire-valid and is checked by the
current `protocol_bad` property, rather than the `journal_invalid` output used
by the v4 smoke mapping. In v2 each Knowledge value occurs once, so the old
`inconsistent-copy`, `copies-edit` and `event-copy-edit` recipes have no wire
representation. They are recorded as inapplicable, rather than silently counted
as tested. Unknown references and conflicting immutable definitions are separate
source-integrity cases. Truncation retains the original verified record extent.
An identical Knowledge re-admission is a valid control.

Every replay must produce every declared output at every processing row, without
duplicates, with success status and no source-incomplete marker. Baselines with
source/coordinator failure are ineligible. Domain property detection requires a
new expected finding relative to the paired complete baseline. Source-integrity
credit requires the native finite-source rejection marker in all four roots;
compiler errors, crashes, timeouts and partial output remain inconclusive. A
domain edit that instead causes a journal-invalid finding is reported separately.

The runner freezes its CLI, root modules, producer packages, application modules,
workload driver and Python runner before starting. New captures execute from that
snapshot in a child process. Producer capture SHA-256, record count, final LF and
physical clock label are checked before deriving cases. Native finite replay uses
`rpio-observation-clock-file`, `journal_input` and explicit count/hash/clock
checks; Knowledge write counters are never treated as processing positions.
Outputs are always created in a fresh directory. `status.json` and an append-only
`results.jsonl` preserve partial progress.

Run the bounded functional smoke against verified existing controls:

```sh
python3 docs/evaluation/experiments/shard-v2-basis-20261012/run_trial.py OUT \
  --checker FROZEN_TC \
  --capture-index /tmp/v2-postpilot-preflight-003/captures/captures.json
```

For a fresh overnight trial, use an otherwise idle dedicated Redis server and the
same Python environment as the application preflight. Start this after latency
measurements have finished:

```sh
nice -n 10 python3 docs/evaluation/experiments/shard-v2-basis-20261012/run_trial.py OUT \
  --checker FROZEN_TC \
  --python /home/twright/worktrees/journal-comparison-tools/venv/bin/python \
  --port 16381 --rounds 8 --hours 8 \
  --names clean,identity,retry,retry_interleaved,starvation,recovery,abort,abort_interleaved \
  --transports local,redis-store,redis
```

The fresh-capture runner requires NumPy, OpenCV, PyYAML and Redis in its Python
environment. The validated environment is
`/home/twright/worktrees/journal-comparison-tools/venv/bin/python`; select it with
`--python` if the runner itself uses system Python. Interpreter and package
versions are retained with each fresh capture. `--capture-index` is for
functional smoke only: repeated replay of
the same capture is not an independent application execution.

The runner returns a failing status for unusable baselines, capture failures,
inconclusive cases and missed expected findings. The result ledger separates
property findings, source-integrity rejection and valid controls; none is reported
as the final paper coverage result.
