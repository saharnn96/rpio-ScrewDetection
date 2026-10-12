# Updated MAPLE-K ablation trial

11,815 frozen cases; 104,797 paired projected replays. Manifest `1aaa302773e2132380340e161ab547b883ee7a02b40ea0e8e0eed6ca9c4a124b`.

Diagnosability divides detected independently witnessed faults by all admitted witnessed faults, including full-view misses. Alarm survival divides retained alarms by cases alarmed in the full view; its full-view row is 100% by construction. Controls and source rejection are separate. All numbers are case-level. Property-specific detection uses only positive independently verified certificates for that property.

The P1–P9 companion uses the identical admitted corpus, including P10-only faults, so its denominator is comparable. No alarm with missing premises is evidence of consistency. Disposition counts and complete timelines are retained in results.json and the per-case archives. Scenario bootstrap intervals resample the eight workload behaviours, keeping transports and mutations together; standalone API/boundary cases receive descriptive counts.

## Admitted population

| Origin | Witnessed faults | Controls | Source rejections |
| --- | --- | --- | --- |
| application-execution | 1573 | 717 | 0 |
| api-execution | 164 | 108 | 0 |
| capture-defect | 6941 | 24 | 2288 |

Source/decoder rejections are intentional malformed-capture cases. They receive native diagnostics and no reduced-view verdicts, and are excluded from diagnosability and alarm-survival denominators. Independently witnessed faults and controls are replayed in all eleven views.

## Reading the views

W, C and I refer to writer provenance, exact causal emissions and committed-version identity. Combined labels remove each named capability. Erasure applies to retained copies as well as primary records. Callback attribution on retained actual Writes remains available when W is removed.

Removing actual Reads leaves any evidence carried by retained Events and Ends. Removing steps also removes commits. Hidden scheduling ticks preserve record positions but reveal no removed access facts. Business identifiers do not substitute for erased version identity or causality.

| View | Removed evidence |
| --- | --- |
| F | All available evidence |
| -W | Embedded writer provenance and startup-node attribution removed |
| -C | Exact causal publication/emission information removed |
| -I | Exact committed-version references and their order removed |
| -W-I-C | Writer provenance, version identity and causality removed |
| -R | Actual Read records removed |
| -steps | Actual Read and commit records removed |
| -W-I-C-R | Writer provenance, version identity, causality and actual Reads removed |
| -W-steps | Writer provenance, actual Reads and commits removed |
| -W-I-C-steps | Writer provenance, version identity, causality, actual Reads and commits removed |
| -W-I | Writer provenance and version identity removed |

## Properties and independently witnessed coverage

| Property | Observed consistency check |
| --- | --- |
| P1 · Read freshness | A Read selects the latest earlier commit for its key; absence is correct only before the first commit. |
| P2 · Consistent read selection | Selected versions have overlapping validity intervals within a callback read-only region. The callback’s own Writes separate regions. |
| P3 · Monotonic reads | A reader does not regress to an older version or from presence to absence. Readers are partitioned by epoch, loop, producer and key. |
| P4 · Causal evidence continuity | Declared handoff evidence agrees with the exact publication that triggered the consumer, including consumers that start before the publisher ends. |
| P5 · Write ownership | Actual commits obey the declared role/producer/key policy, with a separate startup policy. |
| P6 · Declared reads | Every Read attempt uses a key allowed by its declared reader policy, including attempts returning no value. |
| P7 · Unrefreshed update base | A declared read-modify-write operation does not commit after another version displaced its last observed base. An own Write refreshes the base. |
| P8 · At-most-once consumption | An observed publication is not consumed repeatedly at its declared single-consumer boundary. This does not prove eventual delivery. |
| P9 · Observation integrity | Retained records, lifecycle and callback-local acquisitions/citations form a consistent history. Native source/decoder rejection is reported separately. |
| P10 · Committed-version provenance | An acquired or cited tuple agrees with an earlier actual commit in reference, key, typed value and writer. Authentic stale evidence and altered current evidence are distinct. |

Counts below are independently witnessed, source-valid cases, not monitor alarms; a case can witness several properties. In this population P1, P3 and P10 witnesses occur only in edited captures. Those rows assess evidence needed to diagnose defective observations. They do not show that the intact atomic producer generated these faults. Application execution and intact-API programs are kept separate throughout.

| Property | Application | Intact API | Edited capture |
| --- | --- | --- | --- |
| P1 | 0 | 0 | 3822 |
| P2 | 8 | 13 | 1581 |
| P3 | 0 | 0 | 1195 |
| P4 | 63 | 1 | 1413 |
| P5 | 756 | 69 | 0 |
| P6 | 741 | 67 | 0 |
| P7 | 30 | 13 | 513 |
| P8 | 14 | 1 | 0 |
| P9 | 14 | 1 | 1100 |
| P10 | 0 | 0 | 4004 |

### What P10 adds

2,019/8,678 independently witnessed faults have positive certificates only for P10. Adding P10 gives the full view an alarm for 2,019/8,678 faults that are quiet under P1–P9 on the same corpus. These are distinct counts: the first describes independent witnesses; the second describes monitor output. The edited-capture scope above applies to the P10 witnesses.

## P1–P10 · common population

In this trial the two P1–P10 columns coincide: the full view detected all 8,678 independently witnessed faults and alarmed on 0/849 controls, so the full-alarm set equals the witnessed-fault set. The P1–P9 companion uses the same 8,678 faults for diagnosability and 6,659 full alarms for survival.

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 8678/8678 (100.0%) | 8678/8678 (100.0%) | 0 | 0 | 0/849 (0.0%) |
| -W | 7489/8678 (86.3%) | 7489/8678 (86.3%) | 1189 | 0 | 0/849 (0.0%) |
| -C | 8326/8678 (95.9%) | 8326/8678 (95.9%) | 352 | 0 | 0/849 (0.0%) |
| -I | 1952/8678 (22.5%) | 1952/8678 (22.5%) | 6726 | 0 | 0/849 (0.0%) |
| -W-I-C | 1633/8678 (18.8%) | 1633/8678 (18.8%) | 7045 | 0 | 0/849 (0.0%) |
| -R | 3350/8678 (38.6%) | 3350/8678 (38.6%) | 5328 | 0 | 0/849 (0.0%) |
| -steps | 813/8678 (9.4%) | 813/8678 (9.4%) | 7865 | 0 | 0/849 (0.0%) |
| -W-I-C-R | 825/8678 (9.5%) | 825/8678 (9.5%) | 7853 | 0 | 0/849 (0.0%) |
| -W-steps | 813/8678 (9.4%) | 813/8678 (9.4%) | 7865 | 0 | 0/849 (0.0%) |
| -W-I-C-steps | 0/8678 (0.0%) | 0/8678 (0.0%) | 8678 | 0 | 0/849 (0.0%) |
| -W-I | 1952/8678 (22.5%) | 1952/8678 (22.5%) | 6726 | 0 | 0/849 (0.0%) |
## P1–P9 · same population

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 6659/8678 (76.7%) | 6659/6659 (100.0%) | 0 | 0 | 0/849 (0.0%) |
| -W | 6659/8678 (76.7%) | 6659/6659 (100.0%) | 0 | 0 | 0/849 (0.0%) |
| -C | 6307/8678 (72.7%) | 6307/6659 (94.7%) | 352 | 0 | 0/849 (0.0%) |
| -I | 1952/8678 (22.5%) | 1952/6659 (29.3%) | 4707 | 0 | 0/849 (0.0%) |
| -W-I-C | 1633/8678 (18.8%) | 1633/6659 (24.5%) | 5026 | 0 | 0/849 (0.0%) |
| -R | 1629/8678 (18.8%) | 1629/6659 (24.5%) | 5030 | 0 | 0/849 (0.0%) |
| -steps | 813/8678 (9.4%) | 813/6659 (12.2%) | 5846 | 0 | 0/849 (0.0%) |
| -W-I-C-R | 825/8678 (9.5%) | 825/6659 (12.4%) | 5834 | 0 | 0/849 (0.0%) |
| -W-steps | 813/8678 (9.4%) | 813/6659 (12.2%) | 5846 | 0 | 0/849 (0.0%) |
| -W-I-C-steps | 0/8678 (0.0%) | 0/6659 (0.0%) | 6659 | 0 | 0/849 (0.0%) |
| -W-I | 1952/8678 (22.5%) | 1952/6659 (29.3%) | 4707 | 0 | 0/849 (0.0%) |

## api-execution

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 164/164 (100.0%) | 164/164 (100.0%) | 0 | 0 | 0/108 (0.0%) |
| -W | 164/164 (100.0%) | 164/164 (100.0%) | 0 | 0 | 0/108 (0.0%) |
| -C | 162/164 (98.8%) | 162/164 (98.8%) | 2 | 0 | 0/108 (0.0%) |
| -I | 137/164 (83.5%) | 137/164 (83.5%) | 27 | 0 | 0/108 (0.0%) |
| -W-I-C | 136/164 (82.9%) | 136/164 (82.9%) | 28 | 0 | 0/108 (0.0%) |
| -R | 70/164 (42.7%) | 70/164 (42.7%) | 94 | 0 | 0/108 (0.0%) |
| -steps | 1/164 (0.6%) | 1/164 (0.6%) | 163 | 0 | 0/108 (0.0%) |
| -W-I-C-R | 69/164 (42.1%) | 69/164 (42.1%) | 95 | 0 | 0/108 (0.0%) |
| -W-steps | 1/164 (0.6%) | 1/164 (0.6%) | 163 | 0 | 0/108 (0.0%) |
| -W-I-C-steps | 0/164 (0.0%) | 0/164 (0.0%) | 164 | 0 | 0/108 (0.0%) |
| -W-I | 137/164 (83.5%) | 137/164 (83.5%) | 27 | 0 | 0/108 (0.0%) |

## application-execution

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1573/1573 (100.0%) | 1573/1573 (100.0%) | 0 | 0 | 0/717 (0.0%) |
| -W | 1573/1573 (100.0%) | 1573/1573 (100.0%) | 0 | 0 | 0/717 (0.0%) |
| -C | 1527/1573 (97.1%) | 1527/1573 (97.1%) | 46 | 0 | 0/717 (0.0%) |
| -I | 1511/1573 (96.1%) | 1511/1573 (96.1%) | 62 | 0 | 0/717 (0.0%) |
| -W-I-C | 1497/1573 (95.2%) | 1497/1573 (95.2%) | 76 | 0 | 0/717 (0.0%) |
| -R | 775/1573 (49.3%) | 775/1573 (49.3%) | 798 | 0 | 0/717 (0.0%) |
| -steps | 28/1573 (1.8%) | 28/1573 (1.8%) | 1545 | 0 | 0/717 (0.0%) |
| -W-I-C-R | 756/1573 (48.1%) | 756/1573 (48.1%) | 817 | 0 | 0/717 (0.0%) |
| -W-steps | 28/1573 (1.8%) | 28/1573 (1.8%) | 1545 | 0 | 0/717 (0.0%) |
| -W-I-C-steps | 0/1573 (0.0%) | 0/1573 (0.0%) | 1573 | 0 | 0/717 (0.0%) |
| -W-I | 1511/1573 (96.1%) | 1511/1573 (96.1%) | 62 | 0 | 0/717 (0.0%) |

## capture-defect

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 6941/6941 (100.0%) | 6941/6941 (100.0%) | 0 | 0 | 0/24 (0.0%) |
| -W | 5752/6941 (82.9%) | 5752/6941 (82.9%) | 1189 | 0 | 0/24 (0.0%) |
| -C | 6637/6941 (95.6%) | 6637/6941 (95.6%) | 304 | 0 | 0/24 (0.0%) |
| -I | 304/6941 (4.4%) | 304/6941 (4.4%) | 6637 | 0 | 0/24 (0.0%) |
| -W-I-C | 0/6941 (0.0%) | 0/6941 (0.0%) | 6941 | 0 | 0/24 (0.0%) |
| -R | 2505/6941 (36.1%) | 2505/6941 (36.1%) | 4436 | 0 | 0/24 (0.0%) |
| -steps | 784/6941 (11.3%) | 784/6941 (11.3%) | 6157 | 0 | 0/24 (0.0%) |
| -W-I-C-R | 0/6941 (0.0%) | 0/6941 (0.0%) | 6941 | 0 | 0/24 (0.0%) |
| -W-steps | 784/6941 (11.3%) | 784/6941 (11.3%) | 6157 | 0 | 0/24 (0.0%) |
| -W-I-C-steps | 0/6941 (0.0%) | 0/6941 (0.0%) | 6941 | 0 | 0/24 (0.0%) |
| -W-I | 304/6941 (4.4%) | 304/6941 (4.4%) | 6637 | 0 | 0/24 (0.0%) |

## Scenario-cluster intervals

| View | Scenario diagnosability | 95% interval | Scenario survival | 95% interval |
|---|---:|---:|---:|---:|
| F | 8507/8507 (100.0%) | 100.0–100.0% | 8507/8507 (100.0%) | 100.0–100.0% |
| -W | 7319/8507 (86.0%) | 85.7–86.5% | 7319/8507 (86.0%) | 85.7–86.5% |
| -C | 8158/8507 (95.9%) | 95.8–96.0% | 8158/8507 (95.9%) | 95.8–96.0% |
| -I | 1814/8507 (21.3%) | 19.5–24.7% | 1814/8507 (21.3%) | 19.5–24.7% |
| -W-I-C | 1497/8507 (17.6%) | 15.7–21.0% | 1497/8507 (17.6%) | 15.7–21.0% |
| -R | 3275/8507 (38.5%) | 37.7–40.0% | 3275/8507 (38.5%) | 37.7–40.0% |
| -steps | 811/8507 (9.5%) | 7.8–10.6% | 811/8507 (9.5%) | 7.8–10.6% |
| -W-I-C-R | 756/8507 (8.9%) | 8.0–10.6% | 756/8507 (8.9%) | 8.0–10.6% |
| -W-steps | 811/8507 (9.5%) | 7.8–10.6% | 811/8507 (9.5%) | 7.8–10.6% |
| -W-I-C-steps | 0/8507 (0.0%) | 0.0–0.0% | 0/8507 (0.0%) | 0.0–0.0% |
| -W-I | 1814/8507 (21.3%) | 19.5–24.7% | 1814/8507 (21.3%) | 19.5–24.7% |

## Specifically witnessed properties

| Property | F | -W | -C | -I | -W-I-C | -R | -steps | -W-I-C-R | -W-steps | -W-I-C-steps | -W-I |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P1 | 3822/3822 (100.0%) | 3822/3822 (100.0%) | 3822/3822 (100.0%) | 0/3822 (0.0%) | 0/3822 (0.0%) | 0/3822 (0.0%) | 0/3822 (0.0%) | 0/3822 (0.0%) | 0/3822 (0.0%) | 0/3822 (0.0%) | 0/3822 (0.0%) |
| P2 | 1602/1602 (100.0%) | 1602/1602 (100.0%) | 1602/1602 (100.0%) | 0/1602 (0.0%) | 0/1602 (0.0%) | 0/1602 (0.0%) | 0/1602 (0.0%) | 0/1602 (0.0%) | 0/1602 (0.0%) | 0/1602 (0.0%) | 0/1602 (0.0%) |
| P3 | 1195/1195 (100.0%) | 1195/1195 (100.0%) | 1195/1195 (100.0%) | 0/1195 (0.0%) | 0/1195 (0.0%) | 0/1195 (0.0%) | 0/1195 (0.0%) | 0/1195 (0.0%) | 0/1195 (0.0%) | 0/1195 (0.0%) | 0/1195 (0.0%) |
| P4 | 1477/1477 (100.0%) | 1477/1477 (100.0%) | 0/1477 (0.0%) | 0/1477 (0.0%) | 0/1477 (0.0%) | 495/1477 (33.5%) | 495/1477 (33.5%) | 0/1477 (0.0%) | 495/1477 (33.5%) | 0/1477 (0.0%) | 0/1477 (0.0%) |
| P5 | 825/825 (100.0%) | 825/825 (100.0%) | 825/825 (100.0%) | 825/825 (100.0%) | 825/825 (100.0%) | 825/825 (100.0%) | 0/825 (0.0%) | 825/825 (100.0%) | 0/825 (0.0%) | 0/825 (0.0%) | 825/825 (100.0%) |
| P6 | 808/808 (100.0%) | 808/808 (100.0%) | 808/808 (100.0%) | 808/808 (100.0%) | 808/808 (100.0%) | 0/808 (0.0%) | 0/808 (0.0%) | 0/808 (0.0%) | 0/808 (0.0%) | 0/808 (0.0%) | 808/808 (100.0%) |
| P7 | 556/556 (100.0%) | 556/556 (100.0%) | 556/556 (100.0%) | 0/556 (0.0%) | 0/556 (0.0%) | 0/556 (0.0%) | 0/556 (0.0%) | 0/556 (0.0%) | 0/556 (0.0%) | 0/556 (0.0%) | 0/556 (0.0%) |
| P8 | 15/15 (100.0%) | 15/15 (100.0%) | 0/15 (0.0%) | 15/15 (100.0%) | 0/15 (0.0%) | 15/15 (100.0%) | 15/15 (100.0%) | 0/15 (0.0%) | 15/15 (100.0%) | 0/15 (0.0%) | 15/15 (100.0%) |
| P9 | 1115/1115 (100.0%) | 1115/1115 (100.0%) | 796/1115 (71.4%) | 319/1115 (28.6%) | 0/1115 (0.0%) | 319/1115 (28.6%) | 319/1115 (28.6%) | 0/1115 (0.0%) | 319/1115 (28.6%) | 0/1115 (0.0%) | 319/1115 (28.6%) |
| P10 | 4004/4004 (100.0%) | 2815/4004 (70.3%) | 4004/4004 (100.0%) | 0/4004 (0.0%) | 0/4004 (0.0%) | 1848/4004 (46.2%) | 0/4004 (0.0%) | 0/4004 (0.0%) | 0/4004 (0.0%) | 0/4004 (0.0%) | 0/4004 (0.0%) |

## Generation, observed effects and exploratory performance

49/1,573 execution faults changed decision traces; 45/1,573 changed declared decision-value traces; 2/1,573 changed applied models. At least one observed difference occurred in 49/1,573 cases.

{
  "generation": {
    "applied": 11815,
    "unchanged": 743
  },
  "native": {
    "rejected": 2288,
    "coordinator_invalid": 1115
  },
  "effects": {
    "execution_faults": 1573,
    "decision_changed": 49,
    "decided_value_changed": 45,
    "applied_value_changed": 2,
    "any_observed_effect": 49
  },
  "effects_by_family": {
    "extra-read": {
      "execution_faults": 741,
      "adds_delivery_or_managed_cycle": false,
      "decision_changed": 1,
      "decided_value_changed": 0,
      "applied_value_changed": 0
    },
    "extra-write": {
      "execution_faults": 786,
      "adds_delivery_or_managed_cycle": false,
      "decision_changed": 2,
      "decided_value_changed": 0,
      "applied_value_changed": 0
    },
    "handoff-interleaving": {
      "execution_faults": 16,
      "adds_delivery_or_managed_cycle": true,
      "decision_changed": 16,
      "decided_value_changed": 16,
      "applied_value_changed": 0
    },
    "rmw-interleaving": {
      "execution_faults": 30,
      "adds_delivery_or_managed_cycle": true,
      "decision_changed": 30,
      "decided_value_changed": 29,
      "applied_value_changed": 2
    }
  },
  "p10": {
    "faults": 8678,
    "full_p10_additional": 2019,
    "witnessed_p10_only": 2019
  },
  "performance": {
    "replay": {
      "F": {
        "median_wall_seconds": 0.54,
        "median_peak_rss_kib": 29602.0,
        "measurements": 40
      },
      "-W": {
        "median_wall_seconds": 0.53,
        "median_peak_rss_kib": 29310.0,
        "measurements": 40
      },
      "-C": {
        "median_wall_seconds": 0.33999999999999997,
        "median_peak_rss_kib": 29240.0,
        "measurements": 40
      },
      "-I": {
        "median_wall_seconds": 0.355,
        "median_peak_rss_kib": 29322.0,
        "measurements": 40
      },
      "-W-I-C": {
        "median_wall_seconds": 0.185,
        "median_peak_rss_kib": 28760.0,
        "measurements": 40
      },
      "-R": {
        "median_wall_seconds": 0.29000000000000004,
        "median_peak_rss_kib": 29208.0,
        "measurements": 40
      },
      "-steps": {
        "median_wall_seconds": 0.22000000000000003,
        "median_peak_rss_kib": 28812.0,
        "measurements": 40
      },
      "-W-I-C-R": {
        "median_wall_seconds": 0.15500000000000003,
        "median_peak_rss_kib": 28586.0,
        "measurements": 40
      },
      "-W-steps": {
        "median_wall_seconds": 0.23500000000000001,
        "median_peak_rss_kib": 28542.0,
        "measurements": 40
      },
      "-W-I-C-steps": {
        "median_wall_seconds": 0.125,
        "median_peak_rss_kib": 28540.0,
        "measurements": 40
      },
      "-W-I": {
        "median_wall_seconds": 0.355,
        "median_peak_rss_kib": 29024.0,
        "measurements": 40
      }
    },
    "producer": {
      "clean@local": {
        "median_ratio": 11.379828985402078,
        "median_observed_seconds": 0.06673711293842643,
        "median_unobserved_seconds": 0.0058608329854905605,
        "pairs": 5
      },
      "retry_interleaved@local": {
        "median_ratio": 11.251716976761072,
        "median_observed_seconds": 0.10169998393394053,
        "median_unobserved_seconds": 0.009081535041332245,
        "pairs": 5
      },
      "clean@redis-store": {
        "median_ratio": 3.795034923904803,
        "median_observed_seconds": 0.21477176807820797,
        "median_unobserved_seconds": 0.05749207397457212,
        "pairs": 5
      },
      "retry_interleaved@redis-store": {
        "median_ratio": 4.326368084735475,
        "median_observed_seconds": 0.32155424903612584,
        "median_unobserved_seconds": 0.07299518899526447,
        "pairs": 5
      },
      "clean@redis": {
        "median_ratio": 1.9854307558901654,
        "median_observed_seconds": 0.3405787230003625,
        "median_unobserved_seconds": 0.17206886899657547,
        "pairs": 5
      },
      "retry_interleaved@redis": {
        "median_ratio": 2.01546411623446,
        "median_observed_seconds": 0.5067796539515257,
        "median_unobserved_seconds": 0.24998674495145679,
        "pairs": 5
      }
    }
  }
}

## family: altered-value

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 829/829 (100.0%) | 829/829 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 829/829 (100.0%) | 829/829 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 829/829 (100.0%) | 829/829 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 0/829 (0.0%) | 0/829 (0.0%) | 829 | 0 | 0/0 (—) |
| -W-I-C | 0/829 (0.0%) | 0/829 (0.0%) | 829 | 0 | 0/0 (—) |
| -R | 249/829 (30.0%) | 249/829 (30.0%) | 580 | 0 | 0/0 (—) |
| -steps | 0/829 (0.0%) | 0/829 (0.0%) | 829 | 0 | 0/0 (—) |
| -W-I-C-R | 0/829 (0.0%) | 0/829 (0.0%) | 829 | 0 | 0/0 (—) |
| -W-steps | 0/829 (0.0%) | 0/829 (0.0%) | 829 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/829 (0.0%) | 0/829 (0.0%) | 829 | 0 | 0/0 (—) |
| -W-I | 0/829 (0.0%) | 0/829 (0.0%) | 829 | 0 | 0/0 (—) |

## family: altered-writer

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1188/1188 (100.0%) | 1188/1188 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |
| -C | 1188/1188 (100.0%) | 1188/1188 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |
| -W-I-C | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |
| -R | 401/1188 (33.8%) | 401/1188 (33.8%) | 787 | 0 | 0/0 (—) |
| -steps | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |
| -W-I-C-R | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |
| -W-steps | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |
| -W-I | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |

## family: api-policy-control

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/10 (0.0%) |
| -W | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/10 (0.0%) |
| -C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/10 (0.0%) |
| -I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/10 (0.0%) |
| -W-I-C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/10 (0.0%) |
| -R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/10 (0.0%) |
| -steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/10 (0.0%) |
| -W-I-C-R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/10 (0.0%) |
| -W-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/10 (0.0%) |
| -W-I-C-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/10 (0.0%) |
| -W-I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/10 (0.0%) |

## family: api-policy-read

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 66/66 (100.0%) | 66/66 (100.0%) | 0 | 0 | 0/34 (0.0%) |
| -W | 66/66 (100.0%) | 66/66 (100.0%) | 0 | 0 | 0/34 (0.0%) |
| -C | 66/66 (100.0%) | 66/66 (100.0%) | 0 | 0 | 0/34 (0.0%) |
| -I | 66/66 (100.0%) | 66/66 (100.0%) | 0 | 0 | 0/34 (0.0%) |
| -W-I-C | 66/66 (100.0%) | 66/66 (100.0%) | 0 | 0 | 0/34 (0.0%) |
| -R | 0/66 (0.0%) | 0/66 (0.0%) | 66 | 0 | 0/34 (0.0%) |
| -steps | 0/66 (0.0%) | 0/66 (0.0%) | 66 | 0 | 0/34 (0.0%) |
| -W-I-C-R | 0/66 (0.0%) | 0/66 (0.0%) | 66 | 0 | 0/34 (0.0%) |
| -W-steps | 0/66 (0.0%) | 0/66 (0.0%) | 66 | 0 | 0/34 (0.0%) |
| -W-I-C-steps | 0/66 (0.0%) | 0/66 (0.0%) | 66 | 0 | 0/34 (0.0%) |
| -W-I | 66/66 (100.0%) | 66/66 (100.0%) | 0 | 0 | 0/34 (0.0%) |

## family: api-policy-write

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 68/68 (100.0%) | 68/68 (100.0%) | 0 | 0 | 0/32 (0.0%) |
| -W | 68/68 (100.0%) | 68/68 (100.0%) | 0 | 0 | 0/32 (0.0%) |
| -C | 68/68 (100.0%) | 68/68 (100.0%) | 0 | 0 | 0/32 (0.0%) |
| -I | 68/68 (100.0%) | 68/68 (100.0%) | 0 | 0 | 0/32 (0.0%) |
| -W-I-C | 68/68 (100.0%) | 68/68 (100.0%) | 0 | 0 | 0/32 (0.0%) |
| -R | 68/68 (100.0%) | 68/68 (100.0%) | 0 | 0 | 0/32 (0.0%) |
| -steps | 0/68 (0.0%) | 0/68 (0.0%) | 68 | 0 | 0/32 (0.0%) |
| -W-I-C-R | 68/68 (100.0%) | 68/68 (100.0%) | 0 | 0 | 0/32 (0.0%) |
| -W-steps | 0/68 (0.0%) | 0/68 (0.0%) | 68 | 0 | 0/32 (0.0%) |
| -W-I-C-steps | 0/68 (0.0%) | 0/68 (0.0%) | 68 | 0 | 0/32 (0.0%) |
| -W-I | 68/68 (100.0%) | 68/68 (100.0%) | 0 | 0 | 0/32 (0.0%) |

## family: capture-control

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/24 (0.0%) |
| -W | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/24 (0.0%) |
| -C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/24 (0.0%) |
| -I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/24 (0.0%) |
| -W-I-C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/24 (0.0%) |
| -R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/24 (0.0%) |
| -steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/24 (0.0%) |
| -W-I-C-R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/24 (0.0%) |
| -W-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/24 (0.0%) |
| -W-I-C-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/24 (0.0%) |
| -W-I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/24 (0.0%) |

## family: captured-read

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -W | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -C | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -I | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |
| -W-I-C | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |
| -R | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |
| -steps | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |
| -W-I-C-R | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |
| -W-steps | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |
| -W-I-C-steps | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |
| -W-I | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |

## family: causal-handoff

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -W | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -C | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -I | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-I-C | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -R | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-I-C-R | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-I-C-steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-I | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |

## family: committed-provenance

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 3/3 (100.0%) | 3/3 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 2/3 (66.7%) | 2/3 (66.7%) | 1 | 0 | 0/0 (—) |
| -C | 3/3 (100.0%) | 3/3 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 0/3 (0.0%) | 0/3 (0.0%) | 3 | 0 | 0/0 (—) |
| -W-I-C | 0/3 (0.0%) | 0/3 (0.0%) | 3 | 0 | 0/0 (—) |
| -R | 3/3 (100.0%) | 3/3 (100.0%) | 0 | 0 | 0/0 (—) |
| -steps | 0/3 (0.0%) | 0/3 (0.0%) | 3 | 0 | 0/0 (—) |
| -W-I-C-R | 0/3 (0.0%) | 0/3 (0.0%) | 3 | 0 | 0/0 (—) |
| -W-steps | 0/3 (0.0%) | 0/3 (0.0%) | 3 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/3 (0.0%) | 0/3 (0.0%) | 3 | 0 | 0/0 (—) |
| -W-I | 0/3 (0.0%) | 0/3 (0.0%) | 3 | 0 | 0/0 (—) |

## family: extra-read

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 741/741 (100.0%) | 741/741 (100.0%) | 0 | 0 | 0/369 (0.0%) |
| -W | 741/741 (100.0%) | 741/741 (100.0%) | 0 | 0 | 0/369 (0.0%) |
| -C | 741/741 (100.0%) | 741/741 (100.0%) | 0 | 0 | 0/369 (0.0%) |
| -I | 741/741 (100.0%) | 741/741 (100.0%) | 0 | 0 | 0/369 (0.0%) |
| -W-I-C | 741/741 (100.0%) | 741/741 (100.0%) | 0 | 0 | 0/369 (0.0%) |
| -R | 0/741 (0.0%) | 0/741 (0.0%) | 741 | 0 | 0/369 (0.0%) |
| -steps | 0/741 (0.0%) | 0/741 (0.0%) | 741 | 0 | 0/369 (0.0%) |
| -W-I-C-R | 0/741 (0.0%) | 0/741 (0.0%) | 741 | 0 | 0/369 (0.0%) |
| -W-steps | 0/741 (0.0%) | 0/741 (0.0%) | 741 | 0 | 0/369 (0.0%) |
| -W-I-C-steps | 0/741 (0.0%) | 0/741 (0.0%) | 741 | 0 | 0/369 (0.0%) |
| -W-I | 741/741 (100.0%) | 741/741 (100.0%) | 0 | 0 | 0/369 (0.0%) |

## family: extra-write

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 786/786 (100.0%) | 786/786 (100.0%) | 0 | 0 | 0/324 (0.0%) |
| -W | 786/786 (100.0%) | 786/786 (100.0%) | 0 | 0 | 0/324 (0.0%) |
| -C | 756/786 (96.2%) | 756/786 (96.2%) | 30 | 0 | 0/324 (0.0%) |
| -I | 756/786 (96.2%) | 756/786 (96.2%) | 30 | 0 | 0/324 (0.0%) |
| -W-I-C | 756/786 (96.2%) | 756/786 (96.2%) | 30 | 0 | 0/324 (0.0%) |
| -R | 761/786 (96.8%) | 761/786 (96.8%) | 25 | 0 | 0/324 (0.0%) |
| -steps | 14/786 (1.8%) | 14/786 (1.8%) | 772 | 0 | 0/324 (0.0%) |
| -W-I-C-R | 756/786 (96.2%) | 756/786 (96.2%) | 30 | 0 | 0/324 (0.0%) |
| -W-steps | 14/786 (1.8%) | 14/786 (1.8%) | 772 | 0 | 0/324 (0.0%) |
| -W-I-C-steps | 0/786 (0.0%) | 0/786 (0.0%) | 786 | 0 | 0/324 (0.0%) |
| -W-I | 756/786 (96.2%) | 756/786 (96.2%) | 30 | 0 | 0/324 (0.0%) |

## family: handoff

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 351/351 (100.0%) | 351/351 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 351/351 (100.0%) | 351/351 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 351/351 (100.0%) | 351/351 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 0/351 (0.0%) | 0/351 (0.0%) | 351 | 0 | 0/0 (—) |
| -W-I-C | 0/351 (0.0%) | 0/351 (0.0%) | 351 | 0 | 0/0 (—) |
| -R | 119/351 (33.9%) | 119/351 (33.9%) | 232 | 0 | 0/0 (—) |
| -steps | 119/351 (33.9%) | 119/351 (33.9%) | 232 | 0 | 0/0 (—) |
| -W-I-C-R | 0/351 (0.0%) | 0/351 (0.0%) | 351 | 0 | 0/0 (—) |
| -W-steps | 119/351 (33.9%) | 119/351 (33.9%) | 232 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/351 (0.0%) | 0/351 (0.0%) | 351 | 0 | 0/0 (—) |
| -W-I | 0/351 (0.0%) | 0/351 (0.0%) | 351 | 0 | 0/0 (—) |

## family: handoff-interleaving

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 16/16 (100.0%) | 16/16 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 16/16 (100.0%) | 16/16 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 0/16 (0.0%) | 0/16 (0.0%) | 16 | 0 | 0/0 (—) |
| -I | 0/16 (0.0%) | 0/16 (0.0%) | 16 | 0 | 0/0 (—) |
| -W-I-C | 0/16 (0.0%) | 0/16 (0.0%) | 16 | 0 | 0/0 (—) |
| -R | 0/16 (0.0%) | 0/16 (0.0%) | 16 | 0 | 0/0 (—) |
| -steps | 0/16 (0.0%) | 0/16 (0.0%) | 16 | 0 | 0/0 (—) |
| -W-I-C-R | 0/16 (0.0%) | 0/16 (0.0%) | 16 | 0 | 0/0 (—) |
| -W-steps | 0/16 (0.0%) | 0/16 (0.0%) | 16 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/16 (0.0%) | 0/16 (0.0%) | 16 | 0 | 0/0 (—) |
| -W-I | 0/16 (0.0%) | 0/16 (0.0%) | 16 | 0 | 0/0 (—) |

## family: local-citation

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 795/795 (100.0%) | 795/795 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 795/795 (100.0%) | 795/795 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 795/795 (100.0%) | 795/795 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 0/795 (0.0%) | 0/795 (0.0%) | 795 | 0 | 0/0 (—) |
| -W-I-C | 0/795 (0.0%) | 0/795 (0.0%) | 795 | 0 | 0/0 (—) |
| -R | 795/795 (100.0%) | 795/795 (100.0%) | 0 | 0 | 0/0 (—) |
| -steps | 0/795 (0.0%) | 0/795 (0.0%) | 795 | 0 | 0/0 (—) |
| -W-I-C-R | 0/795 (0.0%) | 0/795 (0.0%) | 795 | 0 | 0/0 (—) |
| -W-steps | 0/795 (0.0%) | 0/795 (0.0%) | 795 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/795 (0.0%) | 0/795 (0.0%) | 795 | 0 | 0/0 (—) |
| -W-I | 0/795 (0.0%) | 0/795 (0.0%) | 795 | 0 | 0/0 (—) |

## family: local-integrity

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/0 (—) |
| -W-I-C | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/0 (—) |
| -R | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/0 (—) |
| -steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/0 (—) |
| -W-I-C-R | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/0 (—) |
| -W-steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/0 (—) |
| -W-I | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/0 (—) |

## family: nominal

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/25 (0.0%) |
| -W | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/25 (0.0%) |
| -C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/25 (0.0%) |
| -I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/25 (0.0%) |
| -W-I-C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/25 (0.0%) |
| -R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/25 (0.0%) |
| -steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/25 (0.0%) |
| -W-I-C-R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/25 (0.0%) |
| -W-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/25 (0.0%) |
| -W-I-C-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/25 (0.0%) |
| -W-I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/25 (0.0%) |

## family: orphan

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1188/1188 (100.0%) | 1188/1188 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 1188/1188 (100.0%) | 1188/1188 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 1188/1188 (100.0%) | 1188/1188 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |
| -W-I-C | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |
| -R | 399/1188 (33.6%) | 399/1188 (33.6%) | 789 | 0 | 0/0 (—) |
| -steps | 127/1188 (10.7%) | 127/1188 (10.7%) | 1061 | 0 | 0/0 (—) |
| -W-I-C-R | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |
| -W-steps | 127/1188 (10.7%) | 127/1188 (10.7%) | 1061 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |
| -W-I | 0/1188 (0.0%) | 0/1188 (0.0%) | 1188 | 0 | 0/0 (—) |

## family: policy-read

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -W | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -C | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -I | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -W-I-C | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -R | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-I-C-R | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-I-C-steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-I | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |

## family: policy-write

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -W | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -C | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -I | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -W-I-C | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -R | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-I-C-R | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -W-steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-I-C-steps | 0/1 (0.0%) | 0/1 (0.0%) | 1 | 0 | 0/1 (0.0%) |
| -W-I | 1/1 (100.0%) | 1/1 (100.0%) | 0 | 0 | 0/1 (0.0%) |

## family: publication-reuse

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -W | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -C | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |
| -I | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -W-I-C | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |
| -R | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -steps | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -W-I-C-R | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |
| -W-steps | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0/1 (0.0%) |
| -W-I-C-steps | 0/2 (0.0%) | 0/2 (0.0%) | 2 | 0 | 0/1 (0.0%) |
| -W-I | 2/2 (100.0%) | 2/2 (100.0%) | 0 | 0 | 0/1 (0.0%) |

## family: read-cohort

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 13/13 (100.0%) | 13/13 (100.0%) | 0 | 0 | 0/13 (0.0%) |
| -W | 13/13 (100.0%) | 13/13 (100.0%) | 0 | 0 | 0/13 (0.0%) |
| -C | 13/13 (100.0%) | 13/13 (100.0%) | 0 | 0 | 0/13 (0.0%) |
| -I | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -W-I-C | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -R | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -steps | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -W-I-C-R | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -W-steps | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -W-I-C-steps | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -W-I | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |

## family: rmw-conflict

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 13/13 (100.0%) | 13/13 (100.0%) | 0 | 0 | 0/13 (0.0%) |
| -W | 13/13 (100.0%) | 13/13 (100.0%) | 0 | 0 | 0/13 (0.0%) |
| -C | 13/13 (100.0%) | 13/13 (100.0%) | 0 | 0 | 0/13 (0.0%) |
| -I | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -W-I-C | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -R | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -steps | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -W-I-C-R | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -W-steps | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -W-I-C-steps | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |
| -W-I | 0/13 (0.0%) | 0/13 (0.0%) | 13 | 0 | 0/13 (0.0%) |

## family: rmw-interleaving

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 30/30 (100.0%) | 30/30 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 30/30 (100.0%) | 30/30 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 30/30 (100.0%) | 30/30 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 14/30 (46.7%) | 14/30 (46.7%) | 16 | 0 | 0/0 (—) |
| -W-I-C | 0/30 (0.0%) | 0/30 (0.0%) | 30 | 0 | 0/0 (—) |
| -R | 14/30 (46.7%) | 14/30 (46.7%) | 16 | 0 | 0/0 (—) |
| -steps | 14/30 (46.7%) | 14/30 (46.7%) | 16 | 0 | 0/0 (—) |
| -W-I-C-R | 0/30 (0.0%) | 0/30 (0.0%) | 30 | 0 | 0/0 (—) |
| -W-steps | 14/30 (46.7%) | 14/30 (46.7%) | 16 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/30 (0.0%) | 0/30 (0.0%) | 30 | 0 | 0/0 (—) |
| -W-I | 14/30 (46.7%) | 14/30 (46.7%) | 16 | 0 | 0/0 (—) |

## family: source-commit-position

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I-C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I-C-R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |

## family: source-corruption

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I-C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I-C-R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |

## family: source-gap

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I-C | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I-C-R | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |
| -W-I | 0/0 (—) | 0/0 (—) | 0 | 0 | 0/0 (—) |

## family: stale-first

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1140/1140 (100.0%) | 1140/1140 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 1140/1140 (100.0%) | 1140/1140 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 1140/1140 (100.0%) | 1140/1140 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 0/1140 (0.0%) | 0/1140 (0.0%) | 1140 | 0 | 0/0 (—) |
| -W-I-C | 0/1140 (0.0%) | 0/1140 (0.0%) | 1140 | 0 | 0/0 (—) |
| -R | 118/1140 (10.4%) | 118/1140 (10.4%) | 1022 | 0 | 0/0 (—) |
| -steps | 118/1140 (10.4%) | 118/1140 (10.4%) | 1022 | 0 | 0/0 (—) |
| -W-I-C-R | 0/1140 (0.0%) | 0/1140 (0.0%) | 1140 | 0 | 0/0 (—) |
| -W-steps | 118/1140 (10.4%) | 118/1140 (10.4%) | 1022 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/1140 (0.0%) | 0/1140 (0.0%) | 1140 | 0 | 0/0 (—) |
| -W-I | 0/1140 (0.0%) | 0/1140 (0.0%) | 1140 | 0 | 0/0 (—) |

## family: stale-prev

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1140/1140 (100.0%) | 1140/1140 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 1140/1140 (100.0%) | 1140/1140 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 1140/1140 (100.0%) | 1140/1140 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 0/1140 (0.0%) | 0/1140 (0.0%) | 1140 | 0 | 0/0 (—) |
| -W-I-C | 0/1140 (0.0%) | 0/1140 (0.0%) | 1140 | 0 | 0/0 (—) |
| -R | 116/1140 (10.2%) | 116/1140 (10.2%) | 1024 | 0 | 0/0 (—) |
| -steps | 116/1140 (10.2%) | 116/1140 (10.2%) | 1024 | 0 | 0/0 (—) |
| -W-I-C-R | 0/1140 (0.0%) | 0/1140 (0.0%) | 1140 | 0 | 0/0 (—) |
| -W-steps | 116/1140 (10.2%) | 116/1140 (10.2%) | 1024 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/1140 (0.0%) | 0/1140 (0.0%) | 1140 | 0 | 0/0 (—) |
| -W-I | 0/1140 (0.0%) | 0/1140 (0.0%) | 1140 | 0 | 0/0 (—) |

## family: unknown-cause

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 303/303 (100.0%) | 303/303 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 303/303 (100.0%) | 303/303 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 0/303 (0.0%) | 0/303 (0.0%) | 303 | 0 | 0/0 (—) |
| -I | 303/303 (100.0%) | 303/303 (100.0%) | 0 | 0 | 0/0 (—) |
| -W-I-C | 0/303 (0.0%) | 0/303 (0.0%) | 303 | 0 | 0/0 (—) |
| -R | 303/303 (100.0%) | 303/303 (100.0%) | 0 | 0 | 0/0 (—) |
| -steps | 303/303 (100.0%) | 303/303 (100.0%) | 0 | 0 | 0/0 (—) |
| -W-I-C-R | 0/303 (0.0%) | 0/303 (0.0%) | 303 | 0 | 0/0 (—) |
| -W-steps | 303/303 (100.0%) | 303/303 (100.0%) | 0 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/303 (0.0%) | 0/303 (0.0%) | 303 | 0 | 0/0 (—) |
| -W-I | 303/303 (100.0%) | 303/303 (100.0%) | 0 | 0 | 0/0 (—) |

## scenario: None

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 171/171 (100.0%) | 171/171 (100.0%) | 0 | 0 | 0/108 (0.0%) |
| -W | 170/171 (99.4%) | 170/171 (99.4%) | 1 | 0 | 0/108 (0.0%) |
| -C | 168/171 (98.2%) | 168/171 (98.2%) | 3 | 0 | 0/108 (0.0%) |
| -I | 138/171 (80.7%) | 138/171 (80.7%) | 33 | 0 | 0/108 (0.0%) |
| -W-I-C | 136/171 (79.5%) | 136/171 (79.5%) | 35 | 0 | 0/108 (0.0%) |
| -R | 75/171 (43.9%) | 75/171 (43.9%) | 96 | 0 | 0/108 (0.0%) |
| -steps | 2/171 (1.2%) | 2/171 (1.2%) | 169 | 0 | 0/108 (0.0%) |
| -W-I-C-R | 69/171 (40.4%) | 69/171 (40.4%) | 102 | 0 | 0/108 (0.0%) |
| -W-steps | 2/171 (1.2%) | 2/171 (1.2%) | 169 | 0 | 0/108 (0.0%) |
| -W-I-C-steps | 0/171 (0.0%) | 0/171 (0.0%) | 171 | 0 | 0/108 (0.0%) |
| -W-I | 138/171 (80.7%) | 138/171 (80.7%) | 33 | 0 | 0/108 (0.0%) |

## scenario: abort

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1085/1085 (100.0%) | 1085/1085 (100.0%) | 0 | 0 | 0/100 (0.0%) |
| -W | 938/1085 (86.5%) | 938/1085 (86.5%) | 147 | 0 | 0/100 (0.0%) |
| -C | 1039/1085 (95.8%) | 1039/1085 (95.8%) | 46 | 0 | 0/100 (0.0%) |
| -I | 242/1085 (22.3%) | 242/1085 (22.3%) | 843 | 0 | 0/100 (0.0%) |
| -W-I-C | 201/1085 (18.5%) | 201/1085 (18.5%) | 884 | 0 | 0/100 (0.0%) |
| -R | 413/1085 (38.1%) | 413/1085 (38.1%) | 672 | 0 | 0/100 (0.0%) |
| -steps | 91/1085 (8.4%) | 91/1085 (8.4%) | 994 | 0 | 0/100 (0.0%) |
| -W-I-C-R | 102/1085 (9.4%) | 102/1085 (9.4%) | 983 | 0 | 0/100 (0.0%) |
| -W-steps | 91/1085 (8.4%) | 91/1085 (8.4%) | 994 | 0 | 0/100 (0.0%) |
| -W-I-C-steps | 0/1085 (0.0%) | 0/1085 (0.0%) | 1085 | 0 | 0/100 (0.0%) |
| -W-I | 242/1085 (22.3%) | 242/1085 (22.3%) | 843 | 0 | 0/100 (0.0%) |

## scenario: abort_interleaved

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1094/1094 (100.0%) | 1094/1094 (100.0%) | 0 | 0 | 0/100 (0.0%) |
| -W | 947/1094 (86.6%) | 947/1094 (86.6%) | 147 | 0 | 0/100 (0.0%) |
| -C | 1048/1094 (95.8%) | 1048/1094 (95.8%) | 46 | 0 | 0/100 (0.0%) |
| -I | 242/1094 (22.1%) | 242/1094 (22.1%) | 852 | 0 | 0/100 (0.0%) |
| -W-I-C | 201/1094 (18.4%) | 201/1094 (18.4%) | 893 | 0 | 0/100 (0.0%) |
| -R | 423/1094 (38.7%) | 423/1094 (38.7%) | 671 | 0 | 0/100 (0.0%) |
| -steps | 93/1094 (8.5%) | 93/1094 (8.5%) | 1001 | 0 | 0/100 (0.0%) |
| -W-I-C-R | 102/1094 (9.3%) | 102/1094 (9.3%) | 992 | 0 | 0/100 (0.0%) |
| -W-steps | 93/1094 (8.5%) | 93/1094 (8.5%) | 1001 | 0 | 0/100 (0.0%) |
| -W-I-C-steps | 0/1094 (0.0%) | 0/1094 (0.0%) | 1094 | 0 | 0/100 (0.0%) |
| -W-I | 242/1094 (22.1%) | 242/1094 (22.1%) | 852 | 0 | 0/100 (0.0%) |

## scenario: clean

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 342/342 (100.0%) | 342/342 (100.0%) | 0 | 0 | 0/33 (0.0%) |
| -W | 294/342 (86.0%) | 294/342 (86.0%) | 48 | 0 | 0/33 (0.0%) |
| -C | 325/342 (95.0%) | 325/342 (95.0%) | 17 | 0 | 0/33 (0.0%) |
| -I | 102/342 (29.8%) | 102/342 (29.8%) | 240 | 0 | 0/33 (0.0%) |
| -W-I-C | 90/342 (26.3%) | 90/342 (26.3%) | 252 | 0 | 0/33 (0.0%) |
| -R | 164/342 (48.0%) | 164/342 (48.0%) | 178 | 0 | 0/33 (0.0%) |
| -steps | 12/342 (3.5%) | 12/342 (3.5%) | 330 | 0 | 0/33 (0.0%) |
| -W-I-C-R | 42/342 (12.3%) | 42/342 (12.3%) | 300 | 0 | 0/33 (0.0%) |
| -W-steps | 12/342 (3.5%) | 12/342 (3.5%) | 330 | 0 | 0/33 (0.0%) |
| -W-I-C-steps | 0/342 (0.0%) | 0/342 (0.0%) | 342 | 0 | 0/33 (0.0%) |
| -W-I | 102/342 (29.8%) | 102/342 (29.8%) | 240 | 0 | 0/33 (0.0%) |

## scenario: identity

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1322/1322 (100.0%) | 1322/1322 (100.0%) | 0 | 0 | 0/101 (0.0%) |
| -W | 1130/1322 (85.5%) | 1130/1322 (85.5%) | 192 | 0 | 0/101 (0.0%) |
| -C | 1268/1322 (95.9%) | 1268/1322 (95.9%) | 54 | 0 | 0/101 (0.0%) |
| -I | 251/1322 (19.0%) | 251/1322 (19.0%) | 1071 | 0 | 0/101 (0.0%) |
| -W-I-C | 201/1322 (15.2%) | 201/1322 (15.2%) | 1121 | 0 | 0/101 (0.0%) |
| -R | 494/1322 (37.4%) | 494/1322 (37.4%) | 828 | 0 | 0/101 (0.0%) |
| -steps | 151/1322 (11.4%) | 151/1322 (11.4%) | 1171 | 0 | 0/101 (0.0%) |
| -W-I-C-R | 102/1322 (7.7%) | 102/1322 (7.7%) | 1220 | 0 | 0/101 (0.0%) |
| -W-steps | 151/1322 (11.4%) | 151/1322 (11.4%) | 1171 | 0 | 0/101 (0.0%) |
| -W-I-C-steps | 0/1322 (0.0%) | 0/1322 (0.0%) | 1322 | 0 | 0/101 (0.0%) |
| -W-I | 251/1322 (19.0%) | 251/1322 (19.0%) | 1071 | 0 | 0/101 (0.0%) |

## scenario: recovery

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1349/1349 (100.0%) | 1349/1349 (100.0%) | 0 | 0 | 0/102 (0.0%) |
| -W | 1154/1349 (85.5%) | 1154/1349 (85.5%) | 195 | 0 | 0/102 (0.0%) |
| -C | 1296/1349 (96.1%) | 1296/1349 (96.1%) | 53 | 0 | 0/102 (0.0%) |
| -I | 251/1349 (18.6%) | 251/1349 (18.6%) | 1098 | 0 | 0/102 (0.0%) |
| -W-I-C | 201/1349 (14.9%) | 201/1349 (14.9%) | 1148 | 0 | 0/102 (0.0%) |
| -R | 498/1349 (36.9%) | 498/1349 (36.9%) | 851 | 0 | 0/102 (0.0%) |
| -steps | 138/1349 (10.2%) | 138/1349 (10.2%) | 1211 | 0 | 0/102 (0.0%) |
| -W-I-C-R | 102/1349 (7.6%) | 102/1349 (7.6%) | 1247 | 0 | 0/102 (0.0%) |
| -W-steps | 138/1349 (10.2%) | 138/1349 (10.2%) | 1211 | 0 | 0/102 (0.0%) |
| -W-I-C-steps | 0/1349 (0.0%) | 0/1349 (0.0%) | 1349 | 0 | 0/102 (0.0%) |
| -W-I | 251/1349 (18.6%) | 251/1349 (18.6%) | 1098 | 0 | 0/102 (0.0%) |

## scenario: retry

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1334/1334 (100.0%) | 1334/1334 (100.0%) | 0 | 0 | 0/102 (0.0%) |
| -W | 1145/1334 (85.8%) | 1145/1334 (85.8%) | 189 | 0 | 0/102 (0.0%) |
| -C | 1281/1334 (96.0%) | 1281/1334 (96.0%) | 53 | 0 | 0/102 (0.0%) |
| -I | 251/1334 (18.8%) | 251/1334 (18.8%) | 1083 | 0 | 0/102 (0.0%) |
| -W-I-C | 201/1334 (15.1%) | 201/1334 (15.1%) | 1133 | 0 | 0/102 (0.0%) |
| -R | 509/1334 (38.2%) | 509/1334 (38.2%) | 825 | 0 | 0/102 (0.0%) |
| -steps | 147/1334 (11.0%) | 147/1334 (11.0%) | 1187 | 0 | 0/102 (0.0%) |
| -W-I-C-R | 102/1334 (7.6%) | 102/1334 (7.6%) | 1232 | 0 | 0/102 (0.0%) |
| -W-steps | 147/1334 (11.0%) | 147/1334 (11.0%) | 1187 | 0 | 0/102 (0.0%) |
| -W-I-C-steps | 0/1334 (0.0%) | 0/1334 (0.0%) | 1334 | 0 | 0/102 (0.0%) |
| -W-I | 251/1334 (18.8%) | 251/1334 (18.8%) | 1083 | 0 | 0/102 (0.0%) |

## scenario: retry_interleaved

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 1323/1323 (100.0%) | 1323/1323 (100.0%) | 0 | 0 | 0/101 (0.0%) |
| -W | 1134/1323 (85.7%) | 1134/1323 (85.7%) | 189 | 0 | 0/101 (0.0%) |
| -C | 1269/1323 (95.9%) | 1269/1323 (95.9%) | 54 | 0 | 0/101 (0.0%) |
| -I | 251/1323 (19.0%) | 251/1323 (19.0%) | 1072 | 0 | 0/101 (0.0%) |
| -W-I-C | 201/1323 (15.2%) | 201/1323 (15.2%) | 1122 | 0 | 0/101 (0.0%) |
| -R | 503/1323 (38.0%) | 503/1323 (38.0%) | 820 | 0 | 0/101 (0.0%) |
| -steps | 147/1323 (11.1%) | 147/1323 (11.1%) | 1176 | 0 | 0/101 (0.0%) |
| -W-I-C-R | 102/1323 (7.7%) | 102/1323 (7.7%) | 1221 | 0 | 0/101 (0.0%) |
| -W-steps | 147/1323 (11.1%) | 147/1323 (11.1%) | 1176 | 0 | 0/101 (0.0%) |
| -W-I-C-steps | 0/1323 (0.0%) | 0/1323 (0.0%) | 1323 | 0 | 0/101 (0.0%) |
| -W-I | 251/1323 (19.0%) | 251/1323 (19.0%) | 1072 | 0 | 0/101 (0.0%) |

## scenario: starvation

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 658/658 (100.0%) | 658/658 (100.0%) | 0 | 0 | 0/102 (0.0%) |
| -W | 577/658 (87.7%) | 577/658 (87.7%) | 81 | 0 | 0/102 (0.0%) |
| -C | 632/658 (96.0%) | 632/658 (96.0%) | 26 | 0 | 0/102 (0.0%) |
| -I | 224/658 (34.0%) | 224/658 (34.0%) | 434 | 0 | 0/102 (0.0%) |
| -W-I-C | 201/658 (30.5%) | 201/658 (30.5%) | 457 | 0 | 0/102 (0.0%) |
| -R | 271/658 (41.2%) | 271/658 (41.2%) | 387 | 0 | 0/102 (0.0%) |
| -steps | 32/658 (4.9%) | 32/658 (4.9%) | 626 | 0 | 0/102 (0.0%) |
| -W-I-C-R | 102/658 (15.5%) | 102/658 (15.5%) | 556 | 0 | 0/102 (0.0%) |
| -W-steps | 32/658 (4.9%) | 32/658 (4.9%) | 626 | 0 | 0/102 (0.0%) |
| -W-I-C-steps | 0/658 (0.0%) | 0/658 (0.0%) | 658 | 0 | 0/102 (0.0%) |
| -W-I | 224/658 (34.0%) | 224/658 (34.0%) | 434 | 0 | 0/102 (0.0%) |

## transport: local

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 2846/2846 (100.0%) | 2846/2846 (100.0%) | 0 | 0 | 0/248 (0.0%) |
| -W | 2450/2846 (86.1%) | 2450/2846 (86.1%) | 396 | 0 | 0/248 (0.0%) |
| -C | 2728/2846 (95.9%) | 2728/2846 (95.9%) | 118 | 0 | 0/248 (0.0%) |
| -I | 607/2846 (21.3%) | 607/2846 (21.3%) | 2239 | 0 | 0/248 (0.0%) |
| -W-I-C | 499/2846 (17.5%) | 499/2846 (17.5%) | 2347 | 0 | 0/248 (0.0%) |
| -R | 1092/2846 (38.4%) | 1092/2846 (38.4%) | 1754 | 0 | 0/248 (0.0%) |
| -steps | 270/2846 (9.5%) | 270/2846 (9.5%) | 2576 | 0 | 0/248 (0.0%) |
| -W-I-C-R | 252/2846 (8.9%) | 252/2846 (8.9%) | 2594 | 0 | 0/248 (0.0%) |
| -W-steps | 270/2846 (9.5%) | 270/2846 (9.5%) | 2576 | 0 | 0/248 (0.0%) |
| -W-I-C-steps | 0/2846 (0.0%) | 0/2846 (0.0%) | 2846 | 0 | 0/248 (0.0%) |
| -W-I | 607/2846 (21.3%) | 607/2846 (21.3%) | 2239 | 0 | 0/248 (0.0%) |

## transport: memory-api

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 171/171 (100.0%) | 171/171 (100.0%) | 0 | 0 | 0/108 (0.0%) |
| -W | 170/171 (99.4%) | 170/171 (99.4%) | 1 | 0 | 0/108 (0.0%) |
| -C | 168/171 (98.2%) | 168/171 (98.2%) | 3 | 0 | 0/108 (0.0%) |
| -I | 138/171 (80.7%) | 138/171 (80.7%) | 33 | 0 | 0/108 (0.0%) |
| -W-I-C | 136/171 (79.5%) | 136/171 (79.5%) | 35 | 0 | 0/108 (0.0%) |
| -R | 75/171 (43.9%) | 75/171 (43.9%) | 96 | 0 | 0/108 (0.0%) |
| -steps | 2/171 (1.2%) | 2/171 (1.2%) | 169 | 0 | 0/108 (0.0%) |
| -W-I-C-R | 69/171 (40.4%) | 69/171 (40.4%) | 102 | 0 | 0/108 (0.0%) |
| -W-steps | 2/171 (1.2%) | 2/171 (1.2%) | 169 | 0 | 0/108 (0.0%) |
| -W-I-C-steps | 0/171 (0.0%) | 0/171 (0.0%) | 171 | 0 | 0/108 (0.0%) |
| -W-I | 138/171 (80.7%) | 138/171 (80.7%) | 33 | 0 | 0/108 (0.0%) |

## transport: redis

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 2809/2809 (100.0%) | 2809/2809 (100.0%) | 0 | 0 | 0/247 (0.0%) |
| -W | 2413/2809 (85.9%) | 2413/2809 (85.9%) | 396 | 0 | 0/247 (0.0%) |
| -C | 2698/2809 (96.0%) | 2698/2809 (96.0%) | 111 | 0 | 0/247 (0.0%) |
| -I | 600/2809 (21.4%) | 600/2809 (21.4%) | 2209 | 0 | 0/247 (0.0%) |
| -W-I-C | 499/2809 (17.8%) | 499/2809 (17.8%) | 2310 | 0 | 0/247 (0.0%) |
| -R | 1078/2809 (38.4%) | 1078/2809 (38.4%) | 1731 | 0 | 0/247 (0.0%) |
| -steps | 267/2809 (9.5%) | 267/2809 (9.5%) | 2542 | 0 | 0/247 (0.0%) |
| -W-I-C-R | 252/2809 (9.0%) | 252/2809 (9.0%) | 2557 | 0 | 0/247 (0.0%) |
| -W-steps | 267/2809 (9.5%) | 267/2809 (9.5%) | 2542 | 0 | 0/247 (0.0%) |
| -W-I-C-steps | 0/2809 (0.0%) | 0/2809 (0.0%) | 2809 | 0 | 0/247 (0.0%) |
| -W-I | 600/2809 (21.4%) | 600/2809 (21.4%) | 2209 | 0 | 0/247 (0.0%) |

## transport: redis-store

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 2852/2852 (100.0%) | 2852/2852 (100.0%) | 0 | 0 | 0/246 (0.0%) |
| -W | 2456/2852 (86.1%) | 2456/2852 (86.1%) | 396 | 0 | 0/246 (0.0%) |
| -C | 2732/2852 (95.8%) | 2732/2852 (95.8%) | 120 | 0 | 0/246 (0.0%) |
| -I | 607/2852 (21.3%) | 607/2852 (21.3%) | 2245 | 0 | 0/246 (0.0%) |
| -W-I-C | 499/2852 (17.5%) | 499/2852 (17.5%) | 2353 | 0 | 0/246 (0.0%) |
| -R | 1105/2852 (38.7%) | 1105/2852 (38.7%) | 1747 | 0 | 0/246 (0.0%) |
| -steps | 274/2852 (9.6%) | 274/2852 (9.6%) | 2578 | 0 | 0/246 (0.0%) |
| -W-I-C-R | 252/2852 (8.8%) | 252/2852 (8.8%) | 2600 | 0 | 0/246 (0.0%) |
| -W-steps | 274/2852 (9.6%) | 274/2852 (9.6%) | 2578 | 0 | 0/246 (0.0%) |
| -W-I-C-steps | 0/2852 (0.0%) | 0/2852 (0.0%) | 2852 | 0 | 0/246 (0.0%) |
| -W-I | 607/2852 (21.3%) | 607/2852 (21.3%) | 2245 | 0 | 0/246 (0.0%) |

## equal: False

These tables cover 4,311 faults with a recorded value comparison: 691 equal and 3,620 different. The other 4,367 faults have no value-comparison label. The generation ledger retains 743 unchanged attempts; they were not redrawn.

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 3620/3620 (100.0%) | 3620/3620 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 3620/3620 (100.0%) | 3620/3620 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 3620/3620 (100.0%) | 3620/3620 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 8/3620 (0.2%) | 8/3620 (0.2%) | 3612 | 0 | 0/0 (—) |
| -W-I-C | 0/3620 (0.0%) | 0/3620 (0.0%) | 3620 | 0 | 0/0 (—) |
| -R | 1192/3620 (32.9%) | 1192/3620 (32.9%) | 2428 | 0 | 0/0 (—) |
| -steps | 148/3620 (4.1%) | 148/3620 (4.1%) | 3472 | 0 | 0/0 (—) |
| -W-I-C-R | 0/3620 (0.0%) | 0/3620 (0.0%) | 3620 | 0 | 0/0 (—) |
| -W-steps | 148/3620 (4.1%) | 148/3620 (4.1%) | 3472 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/3620 (0.0%) | 0/3620 (0.0%) | 3620 | 0 | 0/0 (—) |
| -W-I | 8/3620 (0.2%) | 8/3620 (0.2%) | 3612 | 0 | 0/0 (—) |

## equal: None

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 4367/4367 (100.0%) | 4367/4367 (100.0%) | 0 | 0 | 0/849 (0.0%) |
| -W | 3178/4367 (72.8%) | 3178/4367 (72.8%) | 1189 | 0 | 0/849 (0.0%) |
| -C | 4015/4367 (91.9%) | 4015/4367 (91.9%) | 352 | 0 | 0/849 (0.0%) |
| -I | 1938/4367 (44.4%) | 1938/4367 (44.4%) | 2429 | 0 | 0/849 (0.0%) |
| -W-I-C | 1633/4367 (37.4%) | 1633/4367 (37.4%) | 2734 | 0 | 0/849 (0.0%) |
| -R | 1939/4367 (44.4%) | 1939/4367 (44.4%) | 2428 | 0 | 0/849 (0.0%) |
| -steps | 446/4367 (10.2%) | 446/4367 (10.2%) | 3921 | 0 | 0/849 (0.0%) |
| -W-I-C-R | 825/4367 (18.9%) | 825/4367 (18.9%) | 3542 | 0 | 0/849 (0.0%) |
| -W-steps | 446/4367 (10.2%) | 446/4367 (10.2%) | 3921 | 0 | 0/849 (0.0%) |
| -W-I-C-steps | 0/4367 (0.0%) | 0/4367 (0.0%) | 4367 | 0 | 0/849 (0.0%) |
| -W-I | 1938/4367 (44.4%) | 1938/4367 (44.4%) | 2429 | 0 | 0/849 (0.0%) |

## equal: True

| View | Diagnosability | Full-view alarms retained | Lost | Gained | Control alarms |
|---|---:|---:|---:|---:|---:|
| F | 691/691 (100.0%) | 691/691 (100.0%) | 0 | 0 | 0/0 (—) |
| -W | 691/691 (100.0%) | 691/691 (100.0%) | 0 | 0 | 0/0 (—) |
| -C | 691/691 (100.0%) | 691/691 (100.0%) | 0 | 0 | 0/0 (—) |
| -I | 6/691 (0.9%) | 6/691 (0.9%) | 685 | 0 | 0/0 (—) |
| -W-I-C | 0/691 (0.0%) | 0/691 (0.0%) | 691 | 0 | 0/0 (—) |
| -R | 219/691 (31.7%) | 219/691 (31.7%) | 472 | 0 | 0/0 (—) |
| -steps | 219/691 (31.7%) | 219/691 (31.7%) | 472 | 0 | 0/0 (—) |
| -W-I-C-R | 0/691 (0.0%) | 0/691 (0.0%) | 691 | 0 | 0/0 (—) |
| -W-steps | 219/691 (31.7%) | 219/691 (31.7%) | 472 | 0 | 0/0 (—) |
| -W-I-C-steps | 0/691 (0.0%) | 0/691 (0.0%) | 691 | 0 | 0/0 (—) |
| -W-I | 6/691 (0.9%) | 6/691 (0.9%) | 685 | 0 | 0/0 (—) |

## Limits

Producer measurements use scripted managed-system inputs with the actual managing-system callbacks. Their ratios describe these simulations; robot and vision workload timings require separate measurements.

The population is deliberately injected and does not estimate field failure prevalence. Capture edits have no application-effect labels. Nested synchronous callback schedules use LocalBus with memory and Redis-store admission; ordinary Redis pub/sub retains its listener-thread schedule. Extra policy Writes preserve the current domain value; API competing Writes and altered capture values use repeated-version natural-frequency pools. P7 proves a stale update base, not a lost value; secondary traces record decisions and applied models, not safety harm. Nested operators add a sensor cycle or redeliver an event; their trace differences can reflect additional work and cannot be attributed solely to a consistency violation. Effect counts are therefore also separated by operator family. Performance includes process startup/specification loading and uses the current uncapped finite replay. Producer ratios compare the complete observation-enabled architecture with the current observation-disabled application, not isolated log-call cost.
