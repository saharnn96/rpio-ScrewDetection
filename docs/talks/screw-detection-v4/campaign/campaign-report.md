# Current-properties 3,000-case campaign

The campaign completed on 2026-10-05 at 02:08:45.883 UTC. The detached supervisor recorded an elapsed **8,846.190 seconds (2 h 27 min 26 s)**, including full mutation preflight. `campaign-run` exited 0; its final manifest was independently audited. The run directory is this folder.

## Protocol and evidence

The fixed schedule contains 3,000 primary singleton journal mutations, each with one operator, target and parameter tuple, paired against the same baseline replay. Selection used the admitted R8 journal and catalogue predicates before checker replay; checker outcomes did not select or filter cases. The input is one 3,350-record capture, `scheduled-producer-trace-r8`, source run group `instrumented-callback-fixture`; its raw and canonical SHA256 is `daf21702c79d5727b476c5b9f8998edb5ee73b3fa48ca65fca28a41ceeb35167`. The declared post-effect horizon is 120 seconds.

All 3,000 mutations passed preflight: valid, activated, at the predeclared first effect tick, within the baseline and mutant horizon, and with a distinct mutant SHA256. The completed run contains 3,000 unique case IDs, 18 grouped class summaries, 3,000 complete paired replay records, 6,000 verified baseline/mutant provenance files, and 3,000 covered observed horizons. Every record was well typed, applicable and activated; every replay completed, with no invalid, nonactivated, inconclusive or excluded cases. Observed horizons ranged from 120.015625 to 244.078125 seconds.

The paired baseline is a stable control reference, but it is not a quiet or clean replay: it was classified `retained-with-findings` in every case. Its finding timeline and provenance bytes were identical across all 3,000 replays. Only expected mutant-minus-baseline findings named by the pinned scope count toward detection; baseline findings and unexpected differential findings remain recorded separately.

The active specification is pinned to SHA256 `59f64ef8b1d61c002ae7312e4e944df6aa700d664354ef18a7611c0ee9b619a2`. The new scope is SHA256 `5e38d2663f33281baaa06a5e43d11e2fbe4b60ca5595f60fca6e34b48a756aae`; it maps the three retired P14 `v_tw_c02_ineffective_adaptation` references to the current merged `v_tw_c02_unresolved_degradation` output. The historical scope and reports were left intact. The evaluator binary SHA256 is `39aad194d05257b60474e42eee3a7856612f692acd0277fe03c1f595f18c1a7d` (source commit `69e8844`); the checker binary SHA256 is `0490232f2bce3d015af965f545feca41b6fef81ffdac1ddcea14c05f44b73779` (source commit `5987d754d848329a37e979d2734259c72dc8af45`). Runtime was `dataflow` with `typed-untimed` semantics.

## Outcomes by fault class

| Fault class | Planned | Detected | Unexpected miss |
|---|---:|---:|---:|
| MC-02-DOMAIN | 496 | 496 | 0 |
| MF-01-C | 62 | 62 | 0 |
| MF-01-V | 620 | 620 | 0 |
| MF-02-INF | 529 | 0 | 529 |
| MF-03-01 | 95 | 95 | 0 |
| MF-03-02 | 95 | 95 | 0 |
| MF-03-03 | 95 | 95 | 0 |
| MF-03-04 | 95 | 95 | 0 |
| MF-03-05 | 95 | 95 | 0 |
| MF-03-06 | 95 | 95 | 0 |
| MF-03-07 | 95 | 95 | 0 |
| MF-03-08 | 95 | 95 | 0 |
| MF-03-09 | 95 | 95 | 0 |
| MF-03-10 | 95 | 95 | 0 |
| MF-04-V | 62 | 62 | 0 |
| MF-05-C | 62 | 62 | 0 |
| MF-13-V | 183 | 183 | 0 |
| MF-14-V | 36 | 33 | 3 |
| **Total** | **3,000** | **2,468** | **532** |

The 529 MF-02-INF cases substitute an earlier admitted FrameRef path into Detections. All were valid, activated and replay-complete, but none produced an expected differential finding. The other three misses correspond to MF-14-V cases at counter record index 4, where baseline value 0 was replaced by 1, 2 and 3; this report does not diagnose a cause. All 183 MF-13-V in-domain RunningAvg variants were detected.

Expected differential finding names credited across detected case records were:

| Finding | Cases |
|---|---:|
| `v_mf03_01_budget` | 95 |
| `v_mf03_02_budget` | 95 |
| `v_mf03_03_budget` | 95 |
| `v_mf03_04_budget` | 95 |
| `v_mf03_05_budget` | 95 |
| `v_mf03_06_budget` | 95 |
| `v_mf03_07_budget` | 95 |
| `v_mf03_08_budget` | 95 |
| `v_mf03_09_budget` | 95 |
| `v_mf03_10_budget` | 95 |
| `v_tw_i01_fabricated_observation` | 62 |
| `v_tw_m01_association` | 62 |
| `v_tw_m03_model_used` | 62 |
| `v_tw_m02_uncertainty` | 496 |
| `w_tw_m05_lighting` | 620 |
| `v_tw_i02_window` | 183 |
| `v_tw_i05_budget` | 27 |
| `v_tw_i07_reset` | 6 |

The output also retains unexpected differential finding events: `v_mf03_responsibility_budget` (1,016), `v_mf03_03_budget` (157), `v_mf03_02_budget` (62), `v_tw_c01_deadline` (24), `v_tw_i02_anomaly` (8), and `v_tw_c01_protocol` (3). These additional events do not change the expected-finding attribution.

## Scope and limits

The allocation is intentionally unequal; `predeclared-schedule.json` is authoritative, and the grouped summaries report those actual class counts. The legacy campaign scalar `cases_per_trace_class: 1` is a schema floor, not the executed per-class allocation. Although the schedule contains 3,000 distinct mutant contents, this is one capture/run group with repeated sites and related parameter sweeps. It does not provide 3,000 independent captures or an estimate across independent runs. Results describe detection on the admitted R8 trace under the current pinned specification and scope.

## Retained artifacts

- [Independent audit](independent-audit.json) — all 3,000 IDs, recipes, class allocations, hashes, provenance files, horizons and summaries reconciled.
- [Run manifest](results/run-manifest.json), [case records](results/cases.jsonl), [group summaries](results/summaries.json), and [observed horizons](results/observed-horizons.json).
- [Preflight summary](preflight/preflight-summary.json) and [per-mutant ledger](preflight/mutants.jsonl).
- [Current-property scope](inputs/current-properties-scope.json), [campaign configuration](inputs/campaign.json), [reviewed cases](inputs/reviewed-cases.json), [predeclared schedule](inputs/predeclared-schedule.json), and [input hashes](input-hashes.json).
- [Supervisor status](status.json) and [campaign log](campaign.log).

The run-manifest SHA256 is `cd8de62de73c7c0de3f1b803e9be07e956fd8a2ca79c36338c809ba2930e53e4`; the independent audit passed. The exact runner command, supervisor timestamps and child exit code are retained in `status.json`.
