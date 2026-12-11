# Optional current/original SHARD comparison

Optional; not scheduled. This comparison follows the mandatory paper work. The present SHARD runner uses the
current four journal roots; it does not execute the unchanged original P1–P15.

The exact original sources are upstream `dec31d4ef96d99034f384cfadf0fc0dab8bf49c0`:

| Source | SHA-256 |
|---|---|
| `trustworthiness_specs/maple_k.dsrv` | `c9caef891497d9436a1c8ac6a51db5ae4916b79281b88db77bfc47724d08cb39` |
| `trustworthiness_specs/maple_k.lola` | `43e58d145160efb1ad7a980daa455970653479a60f961bc3fb0e2e6235ac2889` |
| Upstream `trustworthiness_specs/README.md`, retained as `original-p1-p15.md` | `4cc1f56229c6f7f33e4fa9006695b7f7c5a68d001a4a4d91e5a01bbd218db010` |

The DSRV source includes a mean recomputation that the plain LOLA source cannot
express. Freeze the chosen original source explicitly. The current `sahar.dsrv`
is a journal formulation with later changes, so its name alone is insufficient
to identify the original property set.

Before running, audit compatibility of the original stream grammar and implement
a narrow input bridge preserving its documented event/latest-value contract:

- Use admitted Phase events and authoritative Knowledge definitions/Write facts
  to maintain the sampled values, original numeric sentinels and default booleans.
  This latest-value view is distinct from the current exact acquired-evidence view.
- Retain monitor-relative elapsed time and explicit timer ticks at at least 1 Hz,
  including quiet periods. Keep the source clock label and replay origin separate.
- The external sensor publisher is not separately journalled. Monitor Start
  records request receipt; using it requires an explicit receipt-boundary label
  rather than claiming the original external-publication boundary was observed.
- Preserve original parameters and P1–P15 output mapping. Report parameter or
  semantic differences from the current strengthened root separately.

Generate one immutable fault population independently of either checker. Freeze
its raw captures, certificates and representability dispositions, then require a
complete paired baseline for each property set. Apply the same source/extent
gates to both; source rejection, runtime failure and incomplete output cannot
count as a P1–P15 domain detection. Compare each set's newly introduced findings
relative to its own baseline. The archived campaign is not native-v2 rerun data.

The current bounded schedule is at most 8 rounds × 8 behaviours × 3 transports =
192 fresh captures, with 9 representable derivatives per eligible capture and
an 8-hour wall limit. A two-set comparison adds an original baseline and its
own nine replays for each capture. Duration must be estimated from the first
paired smoke after the bridge is validated; the existing single-set time limit
is not a guarantee that both sets finish. No comparison has started.
