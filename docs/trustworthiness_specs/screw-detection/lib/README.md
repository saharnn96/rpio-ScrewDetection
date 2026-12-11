# Local copies of the journal library modules

These modules are local copies of Trustworthiness Checker (TC) library code
that the ScrewDetection roots (`../sahar.dsrv`, `../strengthened.dsrv`) need,
kept here so the roots run against the classic schema-2 RPIO journals. They are
not application properties.

| File | Content |
|---|---|
| `classic_wire.dsrv` | The native resolved record types, with prefixed names. |
| `journal_v2.dsrv` | Journal records, activations, emissions, roles and outcomes. |
| `timing_v2.dsrv` | Observation times, clocks and service timing. |
| `state_v2.dsrv` | The journal coordinator: callbacks in flight, consumed publications and latest writes. |
| `events_v2.dsrv` | MAPLE-K publication and milestone events. |

The TC branch's native source uses the classic record/resolver ABI, so the
current coordinator, timing and publication semantics are kept here as they
are, rather than taken from the TC library. The roots declare them as
`mod lib::<name>`.

The evaluation drivers under `docs/evaluation/experiments/` stage only the top-level
`*.dsrv` files and are kept byte-identical to the measured runs, which used
their own frozen copies of the flat layout from before these files moved here.
