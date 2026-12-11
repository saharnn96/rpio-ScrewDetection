# Current v2 basis: latency, capacity and memory rerun

This workspace records the latest real business callbacks through the classic
Phase/Knowledge reference journal and uses the current strengthened properties.
The previous v4 results and PDFs remain historical measured evidence. This
workspace contains no replacement paper measurements yet.

`workloads.py` retains the 65-cycle degradation workload and the six established
fault meanings, now captured with the current generic RPIO producer. Values are
stored once in immutable Knowledge records. Faults edit those definitions without
fabricating inline copies. Acceptance and effect are observed at their decisive
publications; recovery compares the independent Knowledge write counter with
the actually cited execution command version.

`verify.py` requires complete output coverage, a quiet nominal control, no invalid
premises, and the independently addressed first finding for every fault. The
initial verification used 1,684 records per capture and passed all seven cases;
it is functional validation, not a latency measurement. The immutable quick-pilot
inputs are separately frozen at `/tmp/v2-basis-pilot-subject-20261012` for the
three ingress variants being compared. The main branch currently uses two
durable streams; a Pub/Sub prototype is not promoted by this workspace.

The matched driver freezes every staged property module and records the binary
hash, flags, captures, CPU placement, load and completion evidence. The replay
position used in receipts is independent of callback UUIDs and Knowledge version
identities. Timed trials require the quiet gate to pass. Do not overlap ablation
or builds with these measurements.

```sh
export RPIO_SOURCE=/path/to/RoboSAPIENS-Adaptive-Platform
export PYTHONPATH="$RPIO_SOURCE:$PWD"
export PYTHONDONTWRITEBYTECODE=1
export TC_CHECKER=/path/to/frozen/bench-fast-jemalloc/trustworthiness_checker
export TC_MEASUREMENTS_PER_CELL=30
python docs/evaluation/experiments/latency-v2-basis-20261012/workloads.py RUN/fixtures --long-cycles 6100
python docs/evaluation/experiments/latency-v2-basis-20261012/verify.py RUN/fixtures --checker "$TC_CHECKER"
python docs/evaluation/experiments/latency-v2-basis-20261012/driver/run.py check \
  --variant v2-basis --checker "$TC_CHECKER" --manifest RUN/fixtures/manifest.json RUN/check
```

After verification, a dedicated disposable Redis and a quiet host are needed
for the full study. The published ten-rate schedule
is 128, 256, 512, 768, 1024, 1152, 1280, 1408, 1536 and 2048 records/s. Thirty
measurements per six-fault/rate cell yield 1,800 measured trials, plus 60 warm-ups
and 60 paired quiet controls.

```sh
python docs/evaluation/experiments/latency-v2-basis-20261012/driver/run.py latency \
  --variant v2-basis --checker "$TC_CHECKER" --manifest RUN/fixtures/manifest.json \
  --rates 128,256,512,768,1024,1152,1280,1408,1536,2048 \
  --redis 127.0.0.1:16660 RUN/latency
python docs/evaluation/experiments/latency-v2-basis-20261012/driver/run.py steady \
  --variant v2-basis --checker "$TC_CHECKER" --manifest RUN/fixtures/manifest.json \
  --rates 128,256,512,768,1024,1152,1280,1408,1536,2048 --redis-port 16661 RUN/steady
python docs/evaluation/experiments/latency-v2-basis-20261012/driver/run.py replay \
  --variant v2-basis --checker "$TC_CHECKER" --manifest RUN/fixtures/manifest.json \
  --repeats 3 --warmups 1 RUN/replay
```

Keep the final binary and all inputs frozen before starting. As of 2026-10-12,
the production source/driver operational preflight passed with the paper checker
`8a534607b69647d881297d1eb4d5859d5ac96f87a5b9f1aab33fea9942980025`.
The persistent run's `/tmp/seams-v2-paper-run-20261012/status.json` records its
current phase; `frozen-provenance.json` records the exact subject. The driver
retains the historical experiment identifier to match those frozen source bytes.

Matched synthetic live trials omit `clock_period_ms`: their recorded/synthetic
clock is distinct from Redis server sampling. A large period still selects
sampling and is not equivalent to disabling it. Actual live producer operation
uses its physical Redis clock and retains configured clock samples.

`current-functional-verification.json` records fresh current-source nominal and
six fault fixtures: all seven inputs produce the exact 35 declared output
channels for 1,684 records; each decisive finding occurs at its independently
addressed record. This functional result does not replace latency or memory
measurements.

`run_overnight.py --run RUN --study SOURCE --python VENV_PYTHON` executes the
frozen subject's latency, steady-memory and replay phases sequentially. It
verifies source/binary/fixture hashes, requires all 1,800 measured latency
trials and 120 controls/warmups to complete with quiet controls and complete
traces, then waits for a reviewed `RUN/after-performance.sh`. That queue gates
full ablation on expanded API-origin preflight. SHARD is not scheduled in
the current overnight queue; no pushes are scheduled.
