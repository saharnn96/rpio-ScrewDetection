# Paper evaluation on the classic reference journals

The paper basis is the current ScrewDetection callbacks and property semantics
on RPIO's two durable Phase and Knowledge journals (schema 2; `v2` in
experiment names). These workspaces keep source,
immutable captures, property roots, checker and output coverage together:

| Workspace | Purpose | Current evidence |
|---|---|---|
| [`latency-v2-basis-20261012`](experiments/latency-v2-basis-20261012/README.md) | Six decisive faults, matched quiet controls, delivery latency, steady memory and offline replay | Seven functional fixtures pass (checker `1495db…`). The frozen 30-repetition, ten-rate study is running separately. |
| [`ablation-v2-basis-20261012`](experiments/maplek/ablation-v2-basis-20261012/README.md) | C1–C10 and eleven evidence views over application captures, trace edits and actual API operations | The bounded 49-case/274-view preflight passes (checker `1495db…`). Expanded standalone API-origin preflight gates the queued full rerun. |
| [`shard-v2-basis-20261012`](experiments/shard-v2-basis-20261012/README.md) | Bounded representable SHARD recipes over the current four roots | Functional smoke passes; no full SHARD run is queued. |

Functional checks establish source admission, complete outputs and independently
addressed findings. They are not replacement paper latency or coverage results.
As of 2026-10-12, the active persistent unit is `seams-2027-twright-v2-paper-reruns.service`;
`/tmp/seams-v2-paper-run-20261012` retains frozen provenance and progress. Its
checker SHA-256 is
`8a534607b69647d881297d1eb4d5859d5ac96f87a5b9f1aab33fea9942980025`,
RPIO source is `952c94305d959ce9f8f3a72f7649fbc4bfe5ef24`, and its reviewed
ablation queue uses detached Screw source `89072de`. Those copies are unaffected
by this branch's history cleanup or presentation edits. Latency, steady memory
and replay run before ablation. The queue includes expanded API-origin preflight,
then capture, generation, population freeze and scoring; SHARD and pushes are
excluded.

Select the RPIO checkout explicitly for a new run:

```sh
export RPIO_SOURCE=/absolute/path/to/RoboSAPIENS-Adaptive-Platform
export PYTHONPATH="$RPIO_SOURCE:$PWD"
export PYTHONDONTWRITEBYTECODE=1
export TC_CHECKER=/absolute/path/to/frozen/trustworthiness_checker
export TC_ROOTS="$PWD/docs/trustworthiness_specs/screw-detection"
```

A new study must freeze its own files and pass its own native/paired preflight.
Do not reuse a historical denominator or treat source/runtime failures as domain
property detections. Capture metadata supplies the physical clock label; matched
synthetic latency replay has its own documented clock and disables periodic live
sampling. The two small helpers in `common/` retain the scripted managed-system
capture and checker stdout parsing shared by these workspaces.

[Results delivery](RESULTS-DELIVERY.md) describes the gates and files used to
replace the provisional result slides. [Optional paired SHARD](SHARD-COMPARISON.md)
identifies the unchanged original P1–P15 contract and the bridge still needed
for a comparison with current properties.

Legacy v3/v4 experiments, recorded results, draft catalogues, container deployment
and research manuscripts remain in the separate local worktree
`.local-design/history-cleanup/screw-experiments`, on
`research/seams-screw-experiments-20261012` at `27e0cc5`. The exact complete tip is
also preserved as `archive/seams-2027-twright-before-history-cleanup-20261012`.
They are historical evidence, not rerun results for the selected journal basis.
