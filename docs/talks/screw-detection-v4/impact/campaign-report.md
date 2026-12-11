# Inference-provenance impact replay

The reviewed property revision recovered every miss in the exact predeclared subset of the completed 3,000-case campaign. The 653 selected cases retain their original IDs, order, recipes, and mutant bytes: 529 `MF-02-INF`, 62 `MF-01-C`, and 62 `MF-05-C`. The original audited outcomes are the old-side comparison; the new side uses a fresh baseline replay against the reviewed model.

| Fault class | Cases | Original outcome | Revised-model outcome | Revised-family result |
|---|---:|---|---|---|
| `MF-02-INF` | 529 | 529 unexpected misses | 529 detected | 529 credited `v_tw_m01_frame_path` |
| `MF-01-C` | 62 | 62 detected | 62 detected | No new-family differential findings |
| `MF-05-C` | 62 | 62 detected | 62 detected | No new-family differential findings |
| **Total** | **653** | **529 misses, 124 detections** | **653 detections** | **529 recovered misses** |

The revised-model baseline finding timelines match the original timelines, and the baseline has no findings from the new inference-provenance family. The 124 duplicate-class controls retain their old detected attribution and have no new-family differential findings.

## Separate historical validation

These three primary recipes were evaluated as a matched old/new cohort and are not pooled into the 653-case denominator. The same frozen checker, baseline trace, recipe bytes, and generated mutant bytes were used on both sides.

| Historical recipe | Old → revised attribution | Revised-family observations |
|---|---|---|
| `MF-02-OBS` (`mf-02-obs-recorded-evidence`) | Unexpected miss → detected | Credited `v_tw_m01_frame_read` at tick 45 |
| `MF-05-T` (`mf-05-t-recorded-evidence`) | Unexpected miss → detected | Credited `v_tw_m01_result_publication` at ticks 45 and 53; separate unexpected `v_tw_m01_frame_path` at tick 45 |
| `MF-05-U` (`mf-05-u-missing-completion`) | Detected → detected | Uncredited `w_tw_m01_provenance_missing` warning at tick 27; the existing `v_tw_c01_protocol` credit remains |

Both historical baselines are unchanged and have no new-family findings. The missing-evidence warning receives no class-specific detection credit.

## Integrity and timing

The revised model SHA-256 is `880645df0c45940ad2a45ec7aae90fec939423b2c4c18cbdcf34128ff16e40ab`; the new operative scope SHA-256 is `45726f8f952b208de16048068a196539884df06512bb60b92742d53d112d0148`. The frozen checker SHA-256 is `0490232f2bce3d015af965f545feca41b6fef81ffdac1ddcea14c05f44b73779`. All 701 prepared-input hashes, including the 21 pinned producer sources, were verified. The new-model scheduled run produced 1,306 verified provenance files; the six historical case replays produced 12 more.

All 653 revised scheduled replays and all six historical replays completed, were valid and activated, and covered the declared 120-second horizon. The persistent evaluator used dataflow / typed-untimed replay with the frozen buffered checker.

| Job | Validated cases | Elapsed |
|---|---:|---:|
| Historical old model | 3 | 15.05 s |
| Historical revised model | 3 | 15.05 s |
| Scheduled revised model | 653 | 2,116.43 s (35 min 16.43 s) |

The supervisor ran from 08:30:07.174 UTC to 09:05:54.588 UTC on 2026-10-05. Its progress counters were sampled just before the final case file appeared and therefore show 2/3 or 652/653; the terminal per-run validated counts, manifests, horizons, and independent audit confirm 3/3, 3/3, and 653/653.

The scheduled run manifest SHA-256 is `d6339cf5eb35017c6ee56e8e93c8497cea05a1d7c1d80d04793ad41bb43c9729`. The historical old and revised manifest hashes are `80fa8e8054e6bd19f5464720160418a21cb486f705c7fbbfa9fdd1bd8d0d4916` and `e50a186395feb69945f26170ed2f59896b5e00a2d57a947a2f921cc33d4c98d4`.

The independent reconciliation is in [`parent-independent-audit.json`](parent-independent-audit.json); live process and timing records are in [`status.json`](status.json). The historical cohort is a focused validation set and supports no population-level inference.

The revised properties and operative scope were declared after the original campaign and before this targeted replay. The mutations reuse one captured 3,350-record execution, with dependent cases and unequal class allocations. These results establish the effect on the selected cases; they are not a complete revised-model 3,000-case score. The three original MF-14-V counter misses were outside this revision and replay.
