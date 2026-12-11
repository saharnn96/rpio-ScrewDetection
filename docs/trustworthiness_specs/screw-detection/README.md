# ScrewDetection observation properties

Runnable paper specifications for the ScrewDetection MAPLE-K loop, over the
classic schema-2 RPIO Phase and Knowledge journals. The current callback,
causal, service and domain checks are retained through `v2_adapter.dsrv`.

| File | Content |
|---|---|
| `observation_schema.json` | The application's observation schema: each Knowledge key's fields, and the fields of the messages its callbacks send and receive, in DSRV type syntax. |
| `declarations.dsrv` | Knowledge and message declarations from `observation_schema.json`, using the local property interface. The Knowledge types and union, `Message`, `Trigger` and one accessor per key. |
| `schema.dsrv` | Property-facing identities: `JournalTime`, activation `Owner` and timing `Key`. |
| `evidence.dsrv` | The typed `Tick` the roots read, projected from the one journal coordinator (`state_v2`) and the shared MAPLE-K publication machines, with the application's protocol checks: the evidence slots each publication must cite and the publications each End outcome requires. Facts are values, never verdicts. |
| `sahar.dsrv` | Current journal formulation of the P1–P15 finding families; the unchanged original is preserved one directory above. |
| `strengthened.dsrv` | The strengthened properties, including the ten MF-03 responsibility budgets. |
| `v2_adapter.dsrv` | The native journal adapter and the property interface (see below). |
| `observation_clock.dsrv` | The journal clock label (see below). |
| `lib/` | Local copies of the TC journal library modules the roots need; see [`lib/README.md`](lib/README.md). |

The runnable roots preserve the finding families of Sahar's P1–P15 and the
strengthened service and evidence obligations. Their current boundaries are:

- the request boundary is the application's external request: a Monitor
  Start on topic `sensor_data_received` that no publication woke.
  `Capture.request` exposes the recorded request message, including its
  `detection_type`; comparing it with the frame is a property's choice, and
  nothing here claims the frame is what was asked for;
- a `Detection` is causally matched when its acquired `FrameRef` tuple
  (version, value and writer) is exactly the one the waking observation cited;
- a Start of a role other than Monitor with no waking emission (an
  unsolicited Start, such as an Execute woken by a `plan_validated` no
  Legitimate published) breaks the sensing or adaptation protocol
  (`protocol.sensing_ok` / `adaptation_ok`). It is a deployment protocol
  fact, not a journal-integrity finding;
- a publication without the evidence slots its role and topic require, or an
  End outcome field naming a version of another key than it requires
  (`protocol.missing_evidence`), makes the journal invalid from then on, as a
  coordinator finding does; a successful End whose activation did not publish
  what its outcome requires is `protocol.missing_publication`;
- every response deadline is one `std::timing::deadline` call, which reads
  the Tick's `clock` (the held "now" and the record's own instant).

## Recovery assessment after an execution

Each root keeps one pending assessment of an applied model swap, and every
applied execution starts it afresh. In `strengthened.dsrv`, `plan_executed`
with an effect model opens a recovery that counts fresh samples: the first
cycle completion of an adaptive Analysis whose detection was written after
that execution, by the deployed model, with entropy in [0, 1]. An outer
Analysis that started before the swap and completes after it does not count.
At the tenth or a later fresh sample, once a full, coherent window written after
the execution is available, the assessment closes: `unresolved_degradation` if that window's
average is still above the threshold, otherwise none. Until then
`recovery_pending` stays true. In `sahar.dsrv`, `assessing` opens at
`plan_executed` and closes at the first full window that follows it, where
`ineffective` or `effect_inconclusive` may be reported.

A second applied execution before the assessment closes replaces it: the
earlier swap then never receives a verdict, and only the new one is assessed.
An applied execution with no effect model clears the pending assessment and
opens no new one.
For example, a swap followed by nine fresh degraded samples and then another
swap before the tenth leaves `recovery_pending` true and reports no
`unresolved_degradation` for the first swap. This is the policy of the
historical strengthened specification and of the accepted preview; keeping
several overlapping assessments would need new bounded state and is not done
here. `tests/screw_detection_roots.rs` checks the tenth-sample closure, the
excluded outer cycle, a coherent degraded window and the retired recovery
boundaries on a fragment of an actual long capture.

## Retained state

Nothing is capped. The coordinator keeps the callbacks in flight, each
publication on a consumed topic (`evidence::consumed`: `observation_recorded`,
`anomaly_detected`, `plan_rejected`, `plan_generated`, `plan_validated`)
until the first Start it wakes, and the latest write of every key; a
publication on any other topic, such as `cycle_completed`, is never kept.
Each deadline keeps its open waits. Other root
state is constant size. `startup_incomplete` reports a trial whose first
workload Start comes before the four loop-state keys and the active model
were written.

## Native journal and property interface

`lib/classic_wire.dsrv` mirrors the native resolved record types with prefixed names.
`v2_adapter.dsrv` retains activation UUIDs and exact writers, maps the declared
publication evidence keys, and exposes the retained current property interface.
An activation's Knowledge record supplies immutable resolution; its Phase Write
is the callback's commit fact. The adapter counts replay positions only for
reporting. Recovery freshness compares the independent write order with the
execution's actually cited command version, rather than a replay position.
`journal_incomplete` exposes incomplete activations.

The `lib/` modules `journal_v2`, `timing_v2`, `state_v2` and `events_v2`
retain the current coordinator, timing and publication semantics locally, while
the TC native source uses the classic record/resolver ABI.

## Run over a capture

`observation_clock.dsrv` defaults to the live Redis producer clock. Replay
harnesses stage this module from frozen trial metadata, so source configuration,
capture checks and adapted Arrival records all share the same physical label.
Memory captures use `python:time.time_ns`; Redis captures use
`redis.server.time`. The latency harness separately declares its matched
synthetic replay clock.

```json
{"sources":{"journal":{
  "kind":"rpio-observation-clock-file", "variable":"journal_input",
  "journal_clock":"redis.server.time", "files":["trial.jsonl"], "clock_values":[]
}}}
```

```sh
"$TC_CHECKER" docs/trustworthiness_specs/screw-detection/strengthened.dsrv \
  --input-config trial.json --output-stdout --semantics gradual-typed-untimed \
  --execution-policy synchronous
```

The live source uses `rpio-observation-clock`, with separate `phase_stream` and
`knowledge_stream` names, the producer's clock label and a configured clock
period. The roots run on the `dataflow` runtime. Paper trials retain every output
row and distinguish complete trials, source rejection, runtime failure and
property findings. See the fresh v2 latency and ablation workspaces in
[`docs/evaluation/README.md`](../../evaluation/README.md).
