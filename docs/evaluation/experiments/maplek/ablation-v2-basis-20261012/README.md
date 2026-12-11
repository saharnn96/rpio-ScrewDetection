# Fresh ablation on the v2 reference-journal basis

The current application callbacks, finite eight-behaviour workloads, access
policy, C1–C10 definitions and eleven evidence views are retained. The native
capture is schema 2, with immutable Knowledge values and writers stored once.
`native_projection.py` joins only admitted definitions. Callback UUIDs and
Knowledge write counters retain their meanings; a verified replay-position
lookup is used solely to index the projected monitor's retained commit facts.

Status (2026-10-12): the bounded 49-case preflight passes all 274 paired views,
including 24 unchanged controls, raw integrity families and actual nested
callbacks, with checker
`1495db025d918060c167c998c64684cf428e5d075e5d4562a6387142df61717a`
and RPIO `952c943`. The full rerun uses the separate frozen paper checker
`8a534607b69647d881297d1eb4d5859d5ac96f87a5b9f1aab33fea9942980025`.
The restored standalone API-origin population is syntax checked; expanded native
and paired preflight is queued after the exclusive performance phases and gates
generation, freeze and scoring. These functional checks do not establish a full
paper denominator or result.

The prospective population consists of all eight repaired behaviours under
local, Redis-store and Redis transports; unchanged controls; native trace edits
with independent field certificates; and actual extra read/write API operations
at each first `(role, access kind, key)` site, over every declared target key.
Allowed API accesses supply matched controls. Stale acquisitions also exercise
snapshot, monotonic-read, handoff and read-modify-write conditions where their
raw premises apply. Finite interleaved baseline behaviours and the retained nested API handoff/RMW
operators are included. The latter execute real callbacks through LocalBus under
memory or Redis-store admission; the asynchronous Redis transport cannot execute
a synchronous nested callback and is explicitly inapplicable for those sites.
`--execution-limit 1` retains the deterministic original per-family/site-group
selection, including later occurrence addresses. The standalone API-origin
population in `api_population.py` retains all role/key policy accesses, matched
controls, nested RMW conflicts and read-cohort schedules through actual native
admissions and independent raw certificates.

The schema-4 inline value/writer and conflicting-inline-copy operators cannot be
expressed on native v2 references. They are listed as inapplicable before the new
denominator is frozen. The v4 equality between a commit counter and its global
record position also has no v2 premise; callback UUIDs and Knowledge write
counters are independent. Unknown references, unseen publication causes and conflicting immutable
definitions are external-reference integrity/source cases and are reported separately from
scored property counterexamples. The old 8,678-fault denominator is not reused.
C10 remains in the paired monitor and capability views; its immutable value and
writer premise requires the updated native resolver integrity checks. Earlier
candidates silently overwrote conflicting definitions; the corrected checker
must pass unknown-reference, conflicting-definition and counter/key-collision
preflight before scoring.

`run_full.py` exposes four resumable phases. Capture and generation hash their
sources; freeze copies the checker, roots, standalone consistency specification
and population index; score runs the native source first and compares every
C1–C10 status and violation row with the independent imperative reference for
all eleven views. Compressed captures, field certificates and replay outputs are
retained. Generation errors, source rejection, native errors, incomplete or
mismatched rows, control findings and misses have separate dispositions.

```sh
export RPIO_SOURCE=/path/to/RoboSAPIENS-Adaptive-Platform
export PYTHONPATH="$RPIO_SOURCE:$PWD"
export PYTHONDONTWRITEBYTECODE=1
export TC_CHECKER=/path/to/frozen/bench-fast-jemalloc/trustworthiness_checker
python docs/evaluation/experiments/maplek/ablation-v2-basis-20261012/run_full.py capture \
  --out RUN --checker "$TC_CHECKER" --rpio "$RPIO_SOURCE" --port 16381
python docs/evaluation/experiments/maplek/ablation-v2-basis-20261012/run_full.py generate \
  --out RUN --checker "$TC_CHECKER" --rpio "$RPIO_SOURCE" --port 16381
python docs/evaluation/experiments/maplek/ablation-v2-basis-20261012/run_full.py freeze \
  --out RUN --checker "$TC_CHECKER" --rpio "$RPIO_SOURCE"
python docs/evaluation/experiments/maplek/ablation-v2-basis-20261012/run_full.py score \
  --out RUN --checker "$TC_CHECKER" --rpio "$RPIO_SOURCE"
```

Use the final v2-basis RPIO and checker, and dedicated Redis. `--rpio`, `--roots`
and `--consistency` override sibling checkout defaults. Finish latency/capacity
measurements before starting the CPU-intensive replay phase. Inspect `status.json`,
`generation-errors.jsonl`, the frozen `protocol.json`, append-only `results.jsonl`
and final `summary.json`. A summary is a completed attempt with explicit
remaining misses/errors, not an automatic statement that the paper is ready.

A bounded post-pilot preflight freezes a separate checker and root snapshot. It
checks all 24 unchanged captures, one representative of each native fault/source
family, idempotent immutable re-admission, and actual API access/interleaving
operators under memory and Redis-store admission. Every control is checked for
all full-view C1–C10 findings; a policy-allowed access can still have other
observable side effects and receives an explicit control-finding disposition.

```sh
python docs/evaluation/experiments/maplek/ablation-v2-basis-20261012/run_full.py capture \
  --out PREFLIGHT/captures --checker "$TC_CHECKER" --rpio "$RPIO_SOURCE" --port 16381
python docs/evaluation/experiments/maplek/ablation-v2-basis-20261012/preflight.py \
  --captures PREFLIGHT/captures --out PREFLIGHT/checks \
  --checker "$TC_CHECKER" --rpio "$RPIO_SOURCE" --port 16381
```

`functional-validation.json` records the bounded preflight's exact source and
checker hashes and remaining scope. The Python join's idempotent-repeat and
conflicting value/writer checks pass on the retained clean functional capture.

`python3 -m unittest discover -s docs/evaluation/experiments/maplek/ablation-v2-basis-20261012 -p test_native_projection.py` passes five independent reference-join integrity tests.
Unknown-cause cases are source rejections; known-publication reuse stays within
the same typed trigger boundary and retains C8/C9 domain evaluation. Explicit
stale handoff cases retain their independent C4 field certificates.

Native source rejection requires an explicit RPIO source error or an Incomplete
record from the source. Missing output rows due to model parsing or runtime
failure receive no source-integrity credit. The probe retains source-incomplete
flags, stderr and staged module hashes alongside every result.

`witnesses.py` retains the latest whole-run classification rule: independent raw
prefix witnesses can reclassify a policy-permitted API operation as a fault in
another condition. It imports neither the projection nor the verdict reference.
Snapshot feasibility uses verified commit admission positions while immutable
reference counters remain unchanged. Seven focused join/classification tests
pass; all 24 actual controls have no raw witnesses and native edited cases retain
their certified membership.

The code's `-steps` view removes both Read and Write facts; the slides display
that ablation as `-S`, including combinations such as `-W-S`.
