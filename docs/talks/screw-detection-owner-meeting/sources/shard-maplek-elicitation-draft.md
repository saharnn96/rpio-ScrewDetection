# DRAFT — SHARD-guided MAPLE-K elicitation worksheet

**Internal planning artifact.** This is neither the machine-readable fault
catalog input nor its property mapping. There is no freeze stage: a campaign
run records the content hash of the catalog input it used, and a changed
catalog simply produces new runs. This revision reconciles the worksheet with the settled
catalogue decisions: local effect acknowledgement is retained Knowledge (Q1
closed), ping-pong is a reversal variant of the stability-budget leaf, a
residual incomplete-mitigation leaf is added, a short trace is
assessment-incomplete, outcome and originating fault are recorded in separate
strata, and provisional simulation service budgets are recorded. Candidate IDs support review, not implementation approval.
No mutation results, generated mutants, DSRV equations or named outputs were used
to derive this worksheet. The hardened specification and its hash are untouched.
The later campaign mapping for MF-01-U, MF-05-U, MF-07-U and MF-12-U
distinguishes missing application publications from lost observation records.
Both campaigns inject `suppress-publication` before dispatch and recapture the
callback run; the older direct pilot's `omit-record` cases remain separate
evidence-loss experiments. This changes how a reviewed leaf is injected, not the deviation
from which the leaf was elicited.

Navigation: [evidence](#repository-grounding), [scenarios](#bounded-scenarios),
[services](#observable-services), [worksheet](#shard-worksheet),
[classes](#candidate-semantic-classes), [review](#review-queue).

## Scope and reading rules

SHARD is the central service-deviation method, supplemented by managed-condition
and closed-loop outcome analysis. Keep three populations separate:

- **ManagedCondition:** a challenge presented to the managed system, without
  presuming that MAPLE-K has malfunctioned. It carries no failure label, but
  it may still put the system in an untrustworthy situation, so a monitor may
  be expected to report a trustworthiness violation for it.
- **ManagingLoopFault:** an observable deviation from a managing responsibility.
- **ClosedLoopFailure:** an adequately observed episode or episode sequence fails its adaptation
  objective; protocol-correct bounded abort belongs here, not automatically in
  ManagingLoopFault.

Instrumentation correctness is separately qualified and excluded from primary
faults. Also excluded, with their architecture sources: faults of the
trustworthiness checker itself and any checker-to-loop feedback path (D5.1 and
D5.2 place the checker in the managing system; here it is the artifact under
evaluation and feeds nothing back); availability or partition of the
distributed Knowledge and communication platform (callbacks fail closed, so an
outage appears only as consequences on phase leaves); and the future DTI
concepts sketched in D5.2 (fallback search strategies, health-indicator
legitimacy), which this architecture does not implement. The evaluation
measures whether monitors capture faults; it does not presume the managed or
managing implementation is correct. A missing recorder sample is not evidence that a service was omitted.
Unobservable physical faults are outside initial trace scope; physical severity
is **unassessed**. This is one-case paper planning; comparing methodologies is
deferred. Preserve analyst time, source, review changes and rationale for later
effort/provenance reporting, without promising a comparison.

External request omission is not a MAPLE-K fault. Unsupported overlapping
or duplicate requests are adversarial assumption violations. Neither enlarges the primary
fault population. An observation interval that ends (EOF or a short trace)
before an outcome can be decided is **assessment-incomplete**, not a failure of
any population. A response case may contain multiple separately identified
adaptation episodes, each with its own outcome.

**Bounded responses and genuine eventuallys.** "Eventually" obligations are
split by who controls their timing:

- A **bounded response** is timed by the managing loop, so it carries a
  declared horizon and a finite trace decides it: the verdict is fixed once
  the horizon has passed and a later journal entry shows the trace reached it,
  and it never changes with a longer trace. Before that point the case is
  assessment-incomplete. Service deliveries (MF-03), the response to an
  eligible condition (CF-01-UNFINISHED), planning release and episode reset
  (within the SV-10 contract), the post-action effect comparison
  (CF-01-PARTIAL/INEFFECTIVE/REGRESS, over a declared window) and stability
  (CF-02-STABILITY) are bounded responses.
- A **genuine eventually** is timed by the environment or the managed system.
  On a finite trace it is either satisfied or open; it never yields a failure
  label. Managed-condition closure (MC-01, MC-02, MC-04) and recovery beyond
  the declared comparison window are genuine eventuallys, reported
  descriptively (for example, closure by the end of the run and time to
  closure).

Failure labels therefore come only from bounded responses. The arrival of a
next request is an assumption boundary, not an obligation.

**Failure labels are attributions.** A failure label attributes a case to a
ManagingLoopFault or a ClosedLoopFailure. It is not a statement about
monitor findings. A managed condition without failure labels may still be an
expected trustworthiness violation: the system has reached an untrustworthy
situation even though no managing fault caused it (for example, sustained
evidence starvation or out-of-domain uncertainty). The property scope decides
which findings are expected.

**Strata.** ManagedCondition, ManagingLoopFault and ClosedLoopFailure are
separate strata. One case may record a closed-loop outcome together with the
MAPE-K fault that caused it, each in its own stratum. Each stratum counts a
deviation at most once; recording both is not double counting within a
denominator.

## Repository grounding

Sources below establish responsibilities, not a property-derived oracle.

| Evidence | Small excerpt | Why it matters |
|---|---|---|
| [Analysis.analysis](../../managing_system/nodes.py#L203) | `corr.emit(self, "detection_completed", det_msg)` | Application delivery occurs before internal adaptation processing. |
| [Analysis.analysis](../../managing_system/nodes.py#L214) | `if screw_entropy is None:` | Missing evidence skips the entropy update; absence is not numeric zero. |
| [Analysis.analysis](../../managing_system/nodes.py#L241) | `avg > self.entropy_threshold` and `len(hist.values) >= self.entropy_window_size` | Episode admission needs a full window and no active planning episode. |
| [Plan.planner](../../managing_system/nodes.py#L285) | `alternatives = [mid for mid in allowed if mid != active.model_id]` | Candidate must differ from deployed model; no alternative terminates by abort. |
| [Plan.planner](../../managing_system/nodes.py#L296) | `self.candidate_model_id ... else alternatives[0]` | Rejection does not rotate through previously untried candidates. |
| [Legitimate.legitimizer](../../managing_system/nodes.py#L371) | `accept = beats_current or clears_threshold` | Acceptance can mean improvement without eliminating degradation. |
| [Legitimate.legitimizer](../../managing_system/nodes.py#L393) | `if replans.count <= self.max_replans:` | With budget R, rejection R+1 aborts rather than requesting another retry. |
| [Execute.executer](../../managing_system/nodes.py#L442) | `ss.CORE.swap_model(result.candidate_model_id)` | Deployment is distinct from validation and from retained Knowledge. |
| [CORE routing](../../managed_system/core.py#L197) | `adaptive is None or detection_type in adaptive` | Legacy simulation adapts all tasks; real/lightbox task routing must not be inferred from it. |
| [CORE.swap_model](../../managed_system/core.py#L234) | `self.detector.model_id = model_id` | Current effector changes the detector model, not illumination. |
| [SensorPublisher.wait_idle](../../simulation.py#L67) | `"""The monitored simulation admits no new work before entropy commit."""` | Simulation scheduling is not an application-facing service. |
| [correlation.emit](../../managing_system/correlation.py#L78) | `... simulation producer waits for cycle_completed` | Telemetry/coordination is qualified separately; a process-local lock is not distributed serialization. |
| [Execute.executer](../../managing_system/nodes.py#L451) | `cmd.effect_model_id = ss.CORE.detector.model_id` | A local detector-field read supplies the acknowledgement, which Execute retains in `ActionCommand`; this is not independent physical-effect confirmation. |
| [SimulatedDetector._entropy](../../managed_system/adapters/sim.py#L86) | `return float(np.clip(abs(brightness - optimum) / 150.0, 0.02, 0.95))` | Correct simulation output occupies a narrower range than the normalized metric's interface domain. |

Architecture source for rejection handling:
[D5.1, *Initial architecture for the RoboSAPIENS platform*](https://robosapiens-eu.tech/wp-content/uploads/2025/08/D5.1.pdf),
§7.1.3.6: "In case the plan is not legitimate, the plan is rejected, and we
can either perform replanning to request a different plan, or cancel the
self-adaptation if this is not possible." This worksheet adopts it as the
**retry contract**: replanning must yield a plan that differs from the rejected
one in its candidate or in its justifying evidence (a changed evidence
window), or the adaptation is cancelled. An identical re-proposal is a
MAPE-K fault (MF-07-S). The current planner re-proposes the rejected candidate
immediately; a capture of it may therefore contain that latent fault, which is
acceptable: the catalogue does not assume the implementation conforms.

*Alternative requirements noted, not adopted:* (a) rotation through untried
candidates after a rejection, which the earlier SC-04 draft assumed without a
source; (b) D5.1's wording is permissive ("we can either … or …") and sits in a
use-case deployment section, so a reading in which identical retries are
acceptable remains possible; (c) D5.2 sketches the DTI screw-assistant plan
only as "fallback behaviors (e.g., search strategies or retries)"; (d) the
RoboSAPIENS project paper (Larsen et al., 2024) names only manual updates of
the autonomic manager after disapproval.

Policy source: [Adaptation_Config](../../managing_system/config.yaml#L27):
`entropy_window_size: 10`, `entropy_threshold: 0.35`, `candidate_model_id: 2`,
`max_replans: 3`. Defaults in node classes differ in threshold; every run must
record its effective configuration. The configuration specifies no timing
budget; the provisional simulation budgets are recorded under
[service budgets](#provisional-service-budgets). The simulation idle timeout is
a harness limit, not a service deadline.

The direct observation journal
([service boundaries](../../docs/observation-configuration.md#service-boundaries-sv-01sv-10))
records where each SV provider starts and delivers. Those records locate
provider activity; they do not define a budget's start and end events.

Existing [callback fixture](../../tests/test_correlation_contract.py#L57)
provides independently scripted per-model entropies and recorded swaps. It is
not a qualified execution of every scenario below. The
[anti-circularity boundary](../../docs/property-evaluation-architecture.md#catalog-derivation-and-anti-circularity)
requires architecture derivation before later property mapping.

## Bounded scenarios

Provenance modes: **environment-controlled** changes supplied conditions;
**deterministic-refined** fixes a reproducible architectural branch without
claiming natural frequency; **response-controlled** scripts managed responses
needed to expose a branch. These are not interchangeable empirical evidence.

Execution status means feasibility, **not a claim that a capture was performed**:
CapturableNow uses existing runtime paths and available adapters, subject to
normal dependencies; RequiresControlledFixture needs qualified scripted behavior;
RequiredButNotImplemented identifies an unsupported required path.

Bounds: W = effective window size; R = effective replan budget. Each case has a
fresh session, serial requests, at most 4W cycles and two episodes, each at most
R+1 attempts. A run manifest must declare the smaller case-specific stopping
point, maximum wall time and required post-action observation before capture.
Reaching a harness cap without adequate observation makes the outcome
assessment-incomplete.

| ID | Role | Provenance mode | Execution status | Intended architecture outcome |
|---|---|---|---|---|
| SC-01 | CleanBaseline | environment-controlled | CapturableNow | W healthy adaptive cycles; deliver detections, maintain evidence, no unnecessary episode. |
| SC-02 | CleanBaseline | deterministic-refined | CapturableNow | One non-adaptive task cycle with a task-aware adapter; fixed task model, detection delivery, no adaptive history or swap. |
| SC-03 | CleanBaseline | response-controlled | RequiresControlledFixture | Full degraded window; first candidate accepted; acknowledged deployment, clean evidence restart and subsequent healthy window. |
| SC-04 | CleanBaseline | response-controlled | RequiresControlledFixture | One legitimate rejection; the same candidate re-proposed on a **changed evidence window** (a different plan under the retry contract), accepted, then successful adaptation and healthy follow-up. |
| SC-05 | ManagedCondition | response-controlled | RequiresControlledFixture | Evidence starvation for W requests, then W valid observations; detection delivery continues, no fabricated entropy; resume evidence accumulation. |
| SC-06 | ManagedCondition | response-controlled | RequiresControlledFixture | One finite normalized uncertainty sample outside [0,1] among otherwise valid cycles; label producer invalidity and retained propagation as one managed-system failure. No separate containment obligation assumed. |
| SC-07 | Layer1Environment | environment-controlled | CapturableNow | Independent illumination excursion followed by restoration; scenario/environment dimension only, not a primary managed-condition class. Brightness diagnostics do not justify primary coverage. |
| SC-08 | ManagedCondition | response-controlled | RequiresControlledFixture | Valid-domain uncertainty degradation at fixed illumination; SC-08a/b up to two separately classified episodes, including accepted improvement that may remain degraded; SC-08c an oscillating condition with three episodes within 6W cycles, for the stability budget. |
| SC-09 | ClosedLoopFailure | response-controlled | RequiresControlledFixture | Two branches: SC-09a R+1 justified rejections, each retry on a changed evidence window, then cancel; SC-09b no distinct candidate. Bounded abort releases planning but does not achieve adaptation. A capture of the current planner's immediate identical retries contains latent MF-07-S. |
| SC-10 | PropertyConformance | deterministic-refined | RequiresControlledFixture | Isolated causal replay/duplicate at a declared handoff; establish expected architecture handling for later conformance work, without consulting properties. Not a primary derivation source. |

SC-04 needs no runtime change: Analysis keeps appending entropy history and
rolling frames during an episode, and Legitimate re-evaluates the frames
present at each attempt, so a controlled fixture that delivers new cycles
between attempts produces a different plan with the same candidate. Rotation
through other candidates is not required (see the retry contract above).

### Stable UML-style activity steps

Each occurrence ID is `scenario.step.service`, with cycle/episode/attempt suffixes
when repeated. Step IDs do not change when prose is edited.

| Step | Activity / responsibility transfer |
|---|---|
| T01 | External requester submits one admitted task and cycle identity (boundary BSV-01). |
| T02 | Monitor obtains frame/metadata from CORE and publishes observation (SV-01); retain cycle evidence (KSV-01). |
| T03 | Analysis resolves task model and obtains detection/uncertainty (SV-02); retain result (KSV-01). |
| T04 | Analysis releases `detection_completed` to application consumers (SV-03). |
| T05 | Adaptive, present evidence: update bounded window/average and rolling images (KSV-01); if eligible admit episode (SV-04, KSV-02). |
| T06 | Plan selects distinct approved candidate and transfers it to Legitimate (SV-05, KSV-02). |
| T07 | Legitimate obtains candidate re-evaluation on retained frames (SV-06, KSV-01). |
| T08 | Legitimate accepts and authorizes Execute (SV-07, KSV-02), or rejects and requests retry (SV-08, KSV-02). |
| T09 | Execute requests deployment; observes detector model acknowledgement (SV-09). |
| T10 | Execute commits deployed state, resets evidence and closes planning (KSV-03, KSV-01, KSV-02); announces `plan_executed` (SV-10). |
| T11 | Plan or Legitimate terminates unsuccessful episode via `adaptation_aborted` (SV-10, KSV-02). |
| T12 | Subsequent requests repeat T01–T05 to observe the new model and condition lifecycle; do not infer recovery from an acknowledgement alone. |

Occurrence coverage (ranges include only their applicable branches):

| Scenario | Bounded activity sequence and branch |
|---|---|
| SC-01 | W × T01–T05; T05 retains evidence but does not admit an episode. |
| SC-02 | T01–T04; skip T05–T11; fixed routing explicitly checked. |
| SC-03 | W × T01–T05; T06,T07,T08-accept,T09,T10; W × T12. |
| SC-04 | W × T01–T05; T06,T07,T08-reject; ≥1 × T01–T05 (evidence changes); T06 same candidate,T07,T08-accept,T09,T10; W × T12. |
| SC-05 | W × T01–T04 with absent uncertainty; W × T01–T05 valid/healthy; no episode assumed. |
| SC-06 | W+1 × T01–T05; current T05 appends present numeric evidence. Record invalid-sample history/average/anomaly propagation; do not infer a second fault or qualified recovery from this horizon. |
| SC-07 | W normal, W excursion, W restored × T01–T05; if eligible, T06–T10 or T11, separately label each episode (maximum two). |
| SC-08a/b | Up to 4W × T01–T05 including post-action evidence; each of at most two episodes follows T06–T10 or T11. |
| SC-08c | Up to 6W × T01–T05 with an oscillating condition; three episodes each follow T06–T10. |
| SC-09a | W × T01–T05; R × (T06,T07,T08-reject, ≥1 × T01–T05); T06,T07,T11 on final rejection. |
| SC-09b | W × T01–T05; T06 detects empty alternatives, T11; no T07–T10. |
| SC-10 | SC-03 skeleton; one declared occurrence replayed/duplicated; no implicit Cartesian product of perturbations. |

`cycle_completed` occurs after Analysis processing, including non-adaptive and
missing-entropy branches. It coordinates simulation/instrumentation admission;
it is deliberately absent from the primary service list. Its loss belongs in
instrumentation qualification, not SV-03.

```mermaid
sequenceDiagram
    accTitle: Application completion is not adaptation completion
    accDescr: Analysis delivers detections before an optional adaptation episode. Rejection returns to Plan. Execute changes the managed detector and then records the effect in Knowledge.
    participant A as Analysis
    participant App as Application consumer
    participant P as Plan
    participant L as Legitimate
    participant E as Execute
    participant C as Managed CORE
    participant K as Knowledge
    A->>App: T04 detection_completed
    opt Full degraded window and no active episode
        A->>P: T05 anomaly_detected
        P->>L: T06 plan_generated
        L->>C: T07 candidate evidence
        alt Candidate authorized
            L->>E: T08 plan_validated
            E->>C: T09 swap_model
            E->>K: T10 deployed state, evidence reset, episode closure
            Note over E,K: T10 plan_executed follows write-back
        else Legitimate rejection with retry available
            L->>P: T08 plan_rejected
            Note over P,L: retry contract: a different plan (candidate or evidence) or cancel
            P->>L: T06 different plan, repeat T07 and decision
        else Bounded unsuccessful termination
            L->>K: T11 close episode, adaptation_aborted
        end
    end
```

**Reading rule.** Arrows are responsibility transfers, not Redis delivery or
atomicity guarantees. The retry branch needs another T07/T08 before authorization
(expanded in the activity table). Knowledge arrows summarize writes, not a
transaction. Simulation coordination is intentionally omitted.

## Observable services

An event plus its associated Knowledge transfer is one semantic service where
appropriate, not two independent fault opportunities. KSV entries expose retained
state responsibilities that a transient event alone cannot express.

| ID | Provider → consumer | Responsibility / observable contract |
|---|---|---|
| BSV-01 | External requester → Monitor | Admissible serial task request; **assumption boundary**, not a primary service. |
| SV-01 | Monitor/CORE → Analysis | Capture and deliver the requested cycle's frame reference, task and measured metadata. |
| SV-02 | Analysis/CORE → evidence consumers | Route the task to the proper model and provide detection/uncertainty with honest absence semantics. |
| SV-03 | Analysis → application | Deliver completed detection access for that request independently of adaptation termination. |
| SV-04 | Analysis → Plan | Admit an eligible adaptation episode, once, with its triggering evidence. |
| SV-05 | Plan → Legitimate | Supply an approved candidate distinct from the deployed model, with attempt identity. After a rejection, supply a plan that differs from the rejected one in candidate or justifying evidence, or cancel (retry contract). |
| SV-06 | CORE/Legitimate → authorization decision | Re-evaluate candidate over the intended evidence window with provenance and completeness. |
| SV-07 | Legitimate → Execute | Authorize the candidate justified by this attempt's evidence. |
| SV-08 | Legitimate → Plan | Justified rejection requests replanning within budget; Plan then owes a different plan or cancellation. |
| SV-09 | Execute/CORE → managing loop | Apply the authorized model and observe its local effect. Retaining the acknowledgement is KSV-03, not a separate SV-09 report obligation (Q1). |
| SV-10 | Plan/Legitimate/Execute → episode consumers | Truthful terminal outcome: executed or bounded abort, not interchangeable success signals. |
| KSV-01 | Monitor/Analysis/Execute → Analysis/Legitimate | **Cycle evidence:** frame, detection, bounded aligned history, average, rolling frames; retain usable association and reset on deployment. |
| KSV-02 | Analysis/Plan/Legitimate/Execute → episode participants | **Adaptation episode state:** planning, candidate, attempt, validation and retry count; start, retry, terminate and next-episode reset. |
| KSV-03 | Execute → subsequent Analysis/Execute | **Deployed action state:** active model, command, observed effect and its local acknowledgement, and acknowledged attempt; support model selection and duplicate-effect suppression. |

External deviations: no request = no obligation activated; malformed/unsupported
request = assumption-boundary value deviation; overlapping requests =
adversarial assumption violation; late requests = workload variation, not a
managing deadline violation. Unsupported duplicate requests are adversarial.
Mishandling an admitted input can be primary at the first responsible service.
Do not transfer external deviations into SV-01 by assuming responsibility before
admission. `cycle_completed` remains simulation/evaluation coordination, not a
fourteenth primary service; `detection_completed` remains application-facing.

## SHARD worksheet

Canonical columns are **Omission, Commission, Early, Late, Value**. Documented
variants: partial omission; duplicate/unsolicited commission; premature causal
delivery; stale delivery; configured-budget delay; wrong association, wrong
domain, wrong selection, contradictory state. Variants do not add guidewords.
This is a local operationalization of canonical SHARD; exact bibliographic
edition/page and any borrowed variant terminology remain provenance TODOs,
not claims of independently validated completeness.

Each cell is one raw *elicitation assessment*, not a generated mutant. Its stable
ID is `W-service-O/C/E/L/V` (e.g. `W-SV-01-O`). Each populated cell names candidate
class(es); semicolon-separated text records parameter variants. Every applicable
service occurrence in the activity table inherits that row with its occurrence
ID. The occurrence-specific applicability rules below override inheritance.
Thus 65 assessments are a compact worksheet, **not 65 independent faults per
scenario**; runtime occurrence expansion is intentionally not materialized.

Timing has two distinct sources/meanings:

- **TB** = configured engineering-budget fault. Record owner-approved budget,
  start/end event, clock, units and workload. All TB entries below are dormant
  candidates until those budgets are elicited; the harness timeout is not a
  substitute. These are service-conformance faults, not physical-safety claims.
  Duration variants share a service-specific leaf only when impact agrees.
- **TC** = causal-order/staleness fault, derived from ownership and dependency
  order. No milliseconds are needed: a completion before its data, a decision
  after its episode closes, or an old model's evidence used as current.
  TC is not merged with TB just because both can be called “late.”

| Service | Omission (O) | Commission (C) | Early (E) | Late (L) | Value (V) |
|---|---|---|---|---|---|
| SV-01 | MF-01-U missing/partial admitted observation | MF-01-C extra observation | MF-02-OBS TC announce before frame available | MF-03-01 TB overdue; MF-02-OBS TC obsolete cycle | MF-01-V wrong content; MF-02-OBS wrong cycle association |
| SV-02 | MF-04-U absent computation/result | MF-04-C unsolicited/duplicate computation/result | MF-02-INF TC before correct frame/model ready | MF-03-02 TB overdue; MF-02-INF TC obsolete result | MF-04-V wrong task/model/result; MF-02-INF wrong cycle association; honest invalid producer evidence is MC-02 |
| SV-03 | MF-05-U no completion for completed detection | MF-05-C duplicate/unrequested completion | MF-05-T TC before result readable | MF-03-03 TB overdue; MF-05-T TC wrong-cycle completion | MF-05-T another request's completion; same association leaf, not a second value leaf |
| SV-04 | MF-06-U eligible episode not admitted | MF-06-C ineligible/overlapping episode | MF-06-T TC before evidence ready | MF-03-04 TB overdue; MF-06-T TC no-longer-current evidence | MF-06-V incorrect eligibility computation; MF-06-T wrong triggering episode/evidence association |
| SV-05 | MF-07-U missing required proposal | MF-07-C extra proposal outside live attempt | MF-02-PROP TC before admission/retry | MF-03-05 TB overdue; MF-02-PROP TC closed-episode proposal | MF-07-S incumbent/unapproved selection, or re-proposal identical to the rejected plan; MF-07-V selected candidate altered in transfer; MF-02-PROP wrong attempt |
| SV-06 | MF-08-U missing/partial evidence | MF-08-C duplicate/additional evidence | MF-08-T TC score before candidate/window fixed | MF-03-06 TB overdue; MF-08-T TC obsolete window | MF-08-V wrong scoring model/aggregate/completeness; MF-08-T foreign candidate/window association |
| SV-07 | MF-09-W justified authorization withheld | MF-09-U unsound permission | MF-09-U TC before assessment complete | MF-03-07 TB overdue; MF-09-U TC obsolete attempt authorized | MF-09-U unjustified permission/wrong candidate; MF-09-W incorrect denial of justified permission |
| SV-08 | MF-10-U justified retry not requested | MF-10-C spurious/duplicate/beyond-budget retry | MF-10-T TC before rejection established | MF-03-08 TB overdue; MF-10-T TC after termination | MF-10-V incorrect retry disposition; MF-10-T wrong rejection association |
| SV-09 | MF-11-U authorized effect absent | MF-11-C repeated/unauthorized effect | MF-11-T TC before permission | MF-03-09 TB overdue; MF-11-T TC superseded attempt | MF-11-V wrong model applied or observed |
| SV-10 | MF-12-U missing terminal announcement | MF-12-C duplicate/conflicting announcements | MF-12-T TC success before effect/state commit | MF-03-10 TB overdue; MF-12-T TC obsolete episode | MF-12-V false outcome/reason; MF-12-T wrong episode |
| KSV-01 | MF-13-U missing evidence write/reset | MF-13-C duplicate entry/extra frame | MF-13-T TC premature reset | N/A: no independent storage deadline; consuming transfer TB or stale-read TC | MF-13-V wrong aggregate/content; MF-13-T misaligned cycle/model/window |
| KSV-02 | MF-14-U missing lifecycle write/reset | MF-14-C extra attempt/counter update | MF-14-T TC premature reset/closure | N/A: no independent persistence deadline; consuming-service timing owns delay | MF-14-V wrong flag/counter; MF-14-T wrong identity/candidate/result association |
| KSV-03 | MF-15-U missing deployed state/command/acknowledgement | MF-15-C extra acknowledged command state | MF-15-T TC committed action before effect | N/A: no independent persistence deadline; subsequent stale use is TC at consumer | MF-15-V retained model/acknowledgement differs from observed effect; MF-15-T wrong acknowledged attempt |

### Occurrence-specific applicability and exclusions

These are explicit N/A assessments, not silently missing combinations:

| ID | Occurrence / guideword scope | N/A rationale |
|---|---|---|
| NA-04 | SC-01.T05.SV-04 O | Healthy evidence activates no episode-admission obligation; Commission remains applicable. |
| NA-05 | SC-02.T05–T11 adaptive services, all | Non-adaptive task must not enter this path; unsolicited activation is considered at SV-04 C, not phantom downstream services. |
| NA-06 | SC-05 absent-evidence T05.KSV-01 O (append only) | No qualifying entropy exists to append; initial frame/detection retention remains applicable. |
| NA-07 | SC-05 absent-evidence T05.SV-04 O | Starvation alone does not satisfy the existing full degraded-window admission rule. |
| NA-08 | SC-09b.T07.SV-06 all | No distinct candidate exists to evaluate. |
| NA-09 | SC-09b.T08.SV-07 and SV-08 all | Planner aborts before a legitimacy decision; no authorization/retry obligation. |
| NA-10 | SC-09a final rejection T08.SV-08 O | Budget exhaustion requires terminal abort, not another retry. Commission beyond budget remains applicable. |
| NA-11 | SC-09a/b.T09.SV-09 O | No authorized action exists; absent execution is correct, unsolicited execution remains a fault. |
| NA-12 | SC-09a/b.T10.KSV-03 O (deployment write only) | Abort must preserve deployed model; no new acknowledged action is owed. |
| NA-13 | All successful T08.SV-08 O; all rejected T08.SV-07 O | Success does not require retry; rejection does not require authorization. |

The three storage-L N/As are NA-01–NA-03 in table order. N/A count is **13
records**, not the number of guideword/occurrence combinations they cover.
An occurrence omitted by a branch is not itself a fault opportunity, but an
unexpected transfer into that branch may be Commission at its admission point.
For successful attempts SV-08 omission is likewise not applicable; for rejected
attempts SV-07 omission is not applicable: these are branch guards, not omitted
required actions (recorded together as NA-13).

## Candidate semantic classes

Consequence tags describe observable effects, not detector outputs:
`evidence-gap`, `evidence-contaminated`, `application-blocked`, `misrouted`,
`unnecessary-adaptation`, `adaptation-blocked`, `authorization-unsound`,
`wrong-deployment`, `duplicate-effect`, `state-divergence`, `unrecovered`,
`bounded-abort`. Tags may co-occur; they are not additional classes.

Assurance impact is descriptive and **unweighted**: I1 local evidence/service
integrity; I2 adaptation decision/protocol integrity; I3 externally consumed
result/deployed-action or closed-loop objective integrity. These are draft
operational labels, not a numeric risk scale, a physical severity rating, or
weights. Assign all observed applicable strata; the table lists plausible
strata to review, not inevitable escalation. Physical severity stays unassessed.

Provenance codes: **A** = cited architecture/code responsibility; **S** = SHARD
cell(s); **M** = user-settled managed condition; **O** = closed-loop outcome
analysis. Store the exact scenario/step/cell, source revision, author, effort,
assumption, variant, activation and consequence evidence with any later entry.

### ManagedCondition population

| ID / class | Activation and class-specific lifecycle | Variants / consequence tags | Impact; derivation |
|---|---|---|---|
| MC-01 / MC-01-STARVE Evidence starvation | Opens on absent qualifying uncertainty on an admitted adaptive cycle; SC-05 sustains W requests. Closes after W consecutive adaptive cycles with valid qualifying uncertainty, not merely episode termination. Full-window readiness is separately recorded. | no qualifying detection, ambiguous detection; `evidence-gap`; never impute zero | I1/I2; M + SC-05.T03–T05 + SV-02/KSV-01 + Analysis missing branch |
| MC-02 / MC-02-DOMAIN Finite out-of-domain uncertainty | Opens on finite normalized uncertainty outside [0,1]. Closes when no out-of-domain sample remains in the retained window: W consecutive in-domain samples after the last invalid one, or an evidence reset on deployment. The next valid sample alone does not close it. | below 0 / above 1; history, average and anomaly propagation; `evidence-contaminated`, `unnecessary-adaptation`; NaN/infinity excluded | I1/I2; M + SC-06.T03–T05 + SV-02/KSV-01 + metric interface |
| MC-04 / MC-04-DEGRADE Uncertainty degradation | Opens on a full valid-domain degraded window. Closes on a full window of W valid samples whose average is at most θ (the same test as `recovered`), not on a swap or improvement alone. | step/ramp/persistent; recurrence opens a new condition; `unrecovered` after adequate observation | I1/I2/I3; M + SC-08.T05/T12 + SV-04/KSV-01 + relaxed gate |

MC-03 is **retired from the primary population**, not renumbered or lost:
its SC-07/T02/T12 brightness, dark/bright, abrupt/ramped and transient/sustained
provenance becomes the Layer-1 environment dimension. Illumination and uncertainty
remain independent axes. Do not invent a lighting effector or infer primary
coverage from the brightness diagnostic; environmental restoration is not an
adaptation result.

The settled normalized uncertainty interface is **[0,1]**, from `H/log K` for
a K-class probability distribution (K > 1). This is the metric/interface
contract, not a domain inferred from DSRV outputs or the simulator's narrower
correct [0.02,0.95] range. Adapter metric qualification remains separate;
producer range does not shrink admitted normalized values.

Invalid producer uncertainty is **one managed-system failure**. Its retention,
average and anomaly effects are propagation variants/consequence tags, not a
new Analyze admission fault. There is no settled containment requirement that
makes passing it onward independently faulty. MF-04-V concerns alteration or
mishandling of otherwise admitted evidence, not honest forwarding of MC-02.
Similarly MC-02 contamination alone is not MF-13-V.

Every response case records condition ID, open/close evidence, qualifying recovery
rule, and separately identified episode IDs/outcomes. An abort may close an
episode while its condition remains open. Qualified recovery closes the condition;
a later recurrence receives a new condition ID. Condition closure is a genuine
eventually: at the end of a run a condition is `closed` or `open` (with its
duration so far), and an open condition is never a failure class. The W-based
closure definitions in the table define what `closed` means, not a deadline
(pilot values, partner validation pending).

### ManagingLoopFault population

All MF classes have A+S provenance through the worksheet row(s); activation
requires an admitted service obligation or an unsolicited transfer at its
boundary. No MF is inferred solely from a managed condition or an abort.

| Family / responsibility | Leaf IDs and materially distinct activation/meaning | Consequence tags and descriptive leaf impact |
|---|---|---|
| MF-01 Observation transfer | **MF-01-U** required observation unavailable/partial; **MF-01-C** spurious/repeated observation; **MF-01-V** wrong frame content/task/metadata, association otherwise correct | U: evidence-gap (I1); C/V: evidence-contaminated (I1) |
| MF-02 Causal handoff association | **MF-02-OBS** SV-01 observation availability/cycle; **MF-02-INF** SV-02 inference frame/model readiness/result cycle; **MF-02-PROP** SV-05 live episode/attempt proposal. Each retains premature/stale/foreign-identity variants | OBS/INF: evidence-contaminated (I1); PROP: adaptation-blocked (I2) |
| MF-03 Engineering service budgets | **MF-03-01** Monitor observation; **MF-03-02** Analysis/CORE inference; **MF-03-03** Analysis application completion; **MF-03-04** Analysis admission; **MF-03-05** Plan proposal; **MF-03-06** CORE/Legitimate re-evaluation; **MF-03-07** Legitimate authorization; **MF-03-08** Legitimate retry; **MF-03-09** Execute/CORE deployment and effect; **MF-03-10** terminal provider (Execute success / Plan or Legitimate abort) | 01/02/06: evidence-gap (I1); 03: application-blocked (I3); 04/05/07/08/10: adaptation-blocked (I2); 09: adaptation-blocked (I3). Provisional simulation budgets on responsibility-transfer contracts (Q4) |
| MF-04 Detection and routing | **MF-04-U** required result unavailable/false absence; **MF-04-C** unsolicited/repeated computation/result; **MF-04-V** wrong task model/result or altered admitted uncertainty | U: evidence-gap (I1/I3); C: evidence-contaminated (I1); V: misrouted/evidence-contaminated (I1/I3) |
| MF-05 Application completion | **MF-05-U** owed completion unavailable; **MF-05-C** spurious/repeated completion; **MF-05-T** premature/stale/foreign-request completion | U: application-blocked (I3); C/T: evidence-contaminated (I3). Wrong request is association, not a redundant V leaf |
| MF-06 Episode admission | **MF-06-U** eligible episode withheld; **MF-06-C** ineligible/overlapping episode; **MF-06-T** premature/stale/wrong-associated admission; **MF-06-V** incorrect eligibility calculation on correctly associated admitted evidence | U: adaptation-blocked; C: unnecessary-adaptation; T/V: either, according to trace (all I2) |
| MF-07 Candidate selection and transfer | **MF-07-U** required proposal unavailable; **MF-07-C** unsolicited/repeated proposal; **MF-07-S** incumbent/unapproved selection, or a re-proposal identical to the rejected plan (same candidate, unchanged evidence); **MF-07-V** correctly selected candidate changed at transfer, identity otherwise intact | U/S/V: adaptation-blocked; C: unnecessary-adaptation (all I2); wrong-deployment is downstream, not another primary leaf |
| MF-08 Candidate evidence | **MF-08-U** required evidence unavailable/partial; **MF-08-C** duplicate/additional evidence; **MF-08-T** premature/stale/foreign-window evidence; **MF-08-V** incorrect score/model/aggregate/completeness with correct association | U: evidence-gap (I1/I2); C/T/V: evidence-contaminated/authorization-unsound (I1/I2) |
| MF-09 Authorization | **MF-09-W** justified authorization withheld; **MF-09-U** unsound authorization, including spurious, repeated permission outside its obligation, premature, stale or wrong-candidate permission when first observable here | W: adaptation-blocked (I2); U: authorization-unsound (I3). No duplicate direction-specific authorization leaves |
| MF-10 Rejection/retry | **MF-10-U** justified retry unavailable; **MF-10-C** spurious/repeated/beyond-budget retry; **MF-10-T** premature/stale/foreign-rejection retry; **MF-10-V** wrong disposition given current correct rejection evidence | U: adaptation-blocked; C: unnecessary-adaptation; T/V: either (all I2) |
| MF-11 Deployment effect | **MF-11-U** authorized effect not applied; **MF-11-C** spurious/repeated effect; **MF-11-T** premature/superseded-attempt effect; **MF-11-V** wrong model applied or observed | U: adaptation-blocked; C: duplicate-effect/wrong-deployment; T/V: wrong-deployment/state-divergence (all I3). A missing or false retained acknowledgement is MF-15 (Q1) |
| MF-12 Terminal outcome | **MF-12-U** required terminal announcement unavailable; **MF-12-C** repeated/conflicting terminal announcements; **MF-12-T** premature/stale/wrong-episode terminal announcement; **MF-12-V** incorrect success/abort/reason | U: adaptation-blocked (I2); C/T/V: state-divergence (I2/I3). Success/abort and terminal provider remain explicit variants |
| MF-13 Cycle evidence | **MF-13-U** required write/reset unavailable; **MF-13-C** duplicate entry/extra frame; **MF-13-T** premature reset/stale or misaligned retained evidence; **MF-13-V** wrong retained content/aggregate | U: evidence-gap; C/T/V: evidence-contaminated (all I1/I2); invalid-input propagation alone excluded |
| MF-14 Episode state | **MF-14-U** lifecycle write/reset unavailable; **MF-14-C** extra attempt/counter transition; **MF-14-T** premature closure/reset or stale/foreign identity; **MF-14-V** incorrect flag/counter | U: adaptation-blocked; C: unnecessary-adaptation; T/V: either (all I2); stage-caused nontermination is a consequence |
| MF-15 Deployed action state | **MF-15-U** required model/command/acknowledgement state unavailable; **MF-15-C** extra acknowledged command state; **MF-15-T** premature commitment/stale or foreign acknowledged attempt; **MF-15-V** stored model/acknowledgement differs from the observed effect | U: state-divergence (I2/I3); C/T/V: state-divergence/duplicate-effect (I2/I3) |

The **leaf is the statistical unit; family is the paper aggregation**. These
60 MF leaves are candidates, not yet the executable catalog input. In this
table U normally means unavailable; MF-09 deliberately uses W (withheld) and U
(unsound). C = spurious/repeated, T = premature/stale/association, V = incorrect
value with otherwise valid association, S = selection. MF-02 and MF-03 have
explicit responsibility/service suffixes instead. No blind five-per-service
expansion: MF-01/04/07 association belongs only to MF-02; MF-05 wrong value is
already association; all TB belongs only to MF-03; authorization has two leaves.

For every leaf, exact raw guideword provenance is the set of worksheet cells
containing its ID. Scenario/step provenance is their applicable occurrence-table
expansion, narrowed by NA-01–NA-13; record the actual occurrence on a later case.
The family table supplies impact and consequences, not extra fault opportunities.
Premature versus stale, partial versus total, and success versus abort remain
variants unless evidence establishes a materially different responsibility.

**Earliest observable responsibility rule:** correct input plus incorrect output
at a qualified boundary locates the primary leaf. A bad KSV write first visible
there uses MF-13/14/15; a correct retained state misused by its consumer uses that
consumer's leaf. A stale proposal originating in KSV-02 is MF-14-T, not also
MF-02-PROP and MF-09-U; downstream unsound authorization is a consequence.
Similarly incorrect candidate selection is MF-07-S, alteration of a known-correct
selection in transfer is MF-07-V, and corrupted retained candidate state is
MF-14-V/T. If evidence cannot distinguish them, retain the observable boundary
leaf with `causal-source=unknown` and the alternative IDs; do not claim root cause
or count each alternative. Neutral classification is not a new fault class.

**Journal-based attribution (Q3, decided).** The qualified direct observation
journal supplies the before/after evidence. For a proposal:

| Evidence in the journal | Primary leaf |
|---|---|
| Plan's written candidate is wrong given its own `Read ActiveModel` and the approved set | MF-07-S |
| The write is correct, but `plan_generated` cites another version or carries a different candidate | MF-07-V |
| `plan_generated` cites the correct version, but a different version or value is retained when Legitimate reads it (another write in the history, or the read resolves to another version) | MF-14-V/T; the writer's execution locates the source |
| Legitimate reads the correct version but authorizes a different candidate | the consumer's leaf (MF-09-U) |
| The needed record is absent from the journal (for example, a write that bypassed the observed nodes) | neutral: observable boundary leaf, `causal-source=unknown`, alternatives listed, counted once |

KSV-01 and KSV-03 follow the same order: the producer's write record, the
version history, then the consumer's read record. A bad write is the writer's
KSV leaf (MF-13, MF-15); a correct version misused is the consumer's leaf. The
rule assumes a qualified journal; observation correctness stays excluded.

Only one primary allocation is made for the same deviation. Both are decided
on a finite trace: an obligation whose owning execution ends (`End`, abort or
death) without the delivery observable is **U**, confirmed omission; an
obligation still open when its budget expires, with a later journal entry
beyond the budget, is **TB** (MF-03), whether or not it is delivered later.
A deviation is never both, and a delay that follows a U is its consequence. An invalid association
is T (or MF-02), not also V. Separate independently evidenced deviations can
co-occur, but propagation alone does not create a second statistical unit.
If the trace only shows unresolved absence and there is no qualified budget,
record `assessment-incomplete` rather than deciding between omission and delay.

### Provisional service budgets

These are **simulation-only engineering starting values**, chosen from the
implementation before any mutation outcome or DSRV detection was consulted,
and kept independent of both. Industrial adequacy requires case-study partner
review; until then each budget is `provisional (partner validation pending)`.
They are service-conformance budgets, not physical-safety claims, and the
harness idle timeout is not one of them.

Each budget measures a **responsibility transfer** (Q4, decided): from the
journaled handoff that creates the obligation to the journaled observable that
delivers it. Both ends are read on `journal_time` (Redis server time, clock
`redis.server.time`), because they can lie in different callbacks or
processes; the interval therefore includes bus delivery and scheduling. The
workload is the scenario bounds above: serial requests and at most one active
episode. A delivery after its budget is MF-03 at that leaf; the existing
single-allocation rule decides between MF-03 and confirmed omission.

| Leaf | Service | Provisional budget | Start (obligation created) | End (delivered) | Partner validation |
|---|---|---|---|---|---|
| MF-03-01 | SV-01 observation | 0.5 s | Monitor `Start` (the request's publication is not journaled) | `observation_recorded` event | pending |
| MF-03-02 | SV-02 inference | 0.5 s | `observation_recorded` event | `Detections` write | pending |
| MF-03-03 | SV-03 application completion | 0.1 s | `observation_recorded` event | `detection_completed` event | pending |
| MF-03-04 | SV-04 adaptation admission | 0.2 s | `EntropyHistory` write that completes an eligible degraded window | `anomaly_detected` event | pending |
| MF-03-05 | SV-05 proposal | 0.2 s | `anomaly_detected` or `plan_rejected` event | `plan_generated` event, or SV-05 `ServiceCompleted` NotDelivered (NoPlan), of the Plan the start woke | pending |
| MF-03-06 | SV-06 candidate reassessment | 5 s | `plan_generated` event | SV-06 `ServiceCompleted` | pending |
| MF-03-07 | SV-07 authorization | 0.1 s | SV-06 `ServiceCompleted` of an accepted attempt | `plan_validated` event | pending |
| MF-03-08 | SV-08 retry transfer | 0.2 s | SV-06 `ServiceCompleted` of a rejected attempt within budget | `plan_rejected` event | pending |
| MF-03-09 | SV-09 deployment and effect | 0.2 s | `plan_validated` event | `ActionCommand` write (observed effect retained) | pending |
| MF-03-10 | SV-10 terminal announcement | 0.2 s | success: `ActionCommand` write; abort: the failure decision (SV-05 `ServiceCompleted` NotDelivered, or the Legitimate `ReplanningCounter` write of the rejection that exhausts the replan budget) | `plan_executed` or `adaptation_aborted` event | pending |

The values were stated before this reading was chosen; partner review must
confirm them under it. SV-10 has one contract with two outcome endpoints.

The MF-03-05 end and the MF-03-10 abort start were reworded on 2026-10-01
(human decision, no value changed). A `NoPlan` outcome discharges the
proposal responsibility, so its timeliness is judged: the woken Plan's SV-05
completing NotDelivered ends MF-03-05, and a late NoPlan is a breach. The
abort branch of MF-03-10 starts at the failure decision itself, the same
SV-05 record or the Legitimate write that takes the replan counter past R,
rather than at an earlier record (the empty alternatives read, or the SV-06
completion before a final rejection) that does not yet decide the abort.

A budget changes only through this table, with a recorded reason that does
not refer to mutation outcomes or checker detections.

### ClosedLoopFailure population

| Family / leaf | Activation / termination evidence | Variants / consequence | Impact; derivation |
|---|---|---|---|
| CF-01 Recovery / **CF-01-ABORT** Bounded abort | Eligible episode ends with justified abort, current model preserved and planning released; objective not achieved by this episode. | retry budget exhausted / no distinct candidate; `bounded-abort`, `unrecovered` | I3; O + SC-09a.T08/T11 (Legitimate) / SC-09b.T06/T11 (Plan), SV-10/KSV-02 |
| CF-01 Recovery / **CF-01-PARTIAL** Partial mitigation | Authorized acknowledged deployment improves the objective metric by at least ε but the comparison window remains above θ (outcome rule below). | improvement without qualified recovery; `unrecovered` | I3; O + SC-08.T09/T10/T12, SV-09/KSV-03/KSV-01 |
| CF-01 Recovery / **CF-01-INEFFECTIVE** Ineffective adaptation | Authorized acknowledged deployment changes the objective metric by less than ε and the comparison window remains above θ. | persistent degradation; `unrecovered` | I3; O + SC-08.T09/T10/T12, SV-09/KSV-03/KSV-01 |
| CF-01 Recovery / **CF-01-REGRESS** Regressing adaptation | Authorized acknowledged deployment worsens the objective metric by at least ε over the comparison window. | worsened degradation; `unrecovered`, `regression` | I3; O + SC-08.T09/T10/T12, SV-09/KSV-03/KSV-01 |
| CF-01 Recovery / **CF-01-EXECFAIL** Failed execution | An authorized deployment's observed effect does not match the authorized model (`ActionCommand` records an unacknowledged or different effect at the end of SV-09). Decided at that record. D5.1 assigns Execute "ensuring its correct execution". | effect absent, wrong model observed; `unrecovered`, `wrong-deployment` | I3; O + SC-08 T09/T10, SV-09/KSV-03/SV-10 |
| CF-01 Recovery / **CF-01-UNFINISHED** Residual incomplete mitigation | A required response, starting at eligibility (the `EntropyHistory` write that completes an eligible degraded window), has neither deployed (`plan_executed`) nor terminated (`adaptation_aborted`) by its start + H, and the trace reaches beyond that point (Q6). H is the response horizon below. The verdict is final at H; a later deployment of the same episode is outside the response contract and receives no further CF label. A trace that ends before start + H is assessment-incomplete. | response stalled in admission, proposal, reassessment, authorization or deployment; `unrecovered`, `nontermination` | I3; O + SC-08/SC-09 T05–T11, SV-04–SV-10/KSV-02 |
| CF-02 Instability / **CF-02-STABILITY** Stability-budget violation | A third deployment occurs within a sliding window of 3W adaptive cycles (stability budget below). | rapid repeated adaptation; model reversal (ping-pong, e.g. A→B→A) as a descriptive variant; `instability`, `model-reversal` | I3; O + SC-08 repeated T05–T12, SV-04/SV-09/SV-10/KSV-02/KSV-03 |

**Outcome classification (pilot values, Q2).** These are implementation-informed
pilot values, pending partner validation, chosen independently of mutation
outcomes and DSRV. W is the effective window size and θ the effective
threshold (10 and 0.35 in the current configuration).

- *Post-action comparison window:* the next W adaptive cycles after
  `plan_executed`, counted in cycles. `a_pre` is the running average that
  triggered admission; `a_post` is the average of the window's valid samples.
  With fewer than W valid samples in those cycles, the comparison is
  assessment-incomplete; a trace that ends before them likewise.
- *Effect rule,* with tolerance ε = 0.05:

  | Outcome | Rule |
  |---|---|
  | recovered (no CF) | `a_post ≤ θ` |
  | CF-01-PARTIAL | `a_post > θ` and `a_post ≤ a_pre − ε` |
  | CF-01-INEFFECTIVE | `a_post > θ` and `|a_post − a_pre| < ε` |
  | CF-01-REGRESS | `a_post ≥ a_pre + ε` |

- *Stability budget:* the counted event is a deployment (`plan_executed`);
  at most two deployments may occur within any sliding window of 3W adaptive
  cycles, so a third violates CF-02-STABILITY. Evidence reset already forces at
  least W cycles between deployments.

**Response horizon H.** H is derived per run from the service budgets and
the run's effective replan budget R, as the worst-case responsibility path:
admission, R rejected attempts, and a final accepted attempt.

```text
H = b04 + R × (b05 + b06 + b08) + b05 + b06 + max(b07 + b09 + b10, b10)
  = 0.2 + 3 × (0.2 + 5 + 0.2) + 0.2 + 5 + 0.5   = 22.1 s   (provisional budgets, R = 3)
```

`bNN` is the MF-03-NN budget. H inherits the budgets' provisional status and
changes only with them. Structural evidence (the owning execution ended
without the next handoff, a producer restart, a new episode while the response
is open) explains a stall; it does not decide CF-01-UNFINISHED.

These are outcome-analysis leaves, not additional raw SHARD cells. The old
CF-01 bounded-abort class is now CF-01-ABORT; old CF-02 accepted nonrecovery
becomes CF-01-PARTIAL/INEFFECTIVE/REGRESS. CF-02 is explicitly repurposed as
the instability family. CF-02-RAPID is renamed CF-02-STABILITY, and
CF-02-PINGPONG is merged into it as the model-reversal variant. CF-01-UNFINISHED
and CF-01-EXECFAIL are new. Retain this revision crosswalk with any future catalog.

A model reversal is not independently faulty: if both adaptations are
justified, recover, and respect the stability budget, the sequence belongs to
no CF leaf. A reversal counts only when the sequence violates the stability
budget, and then once, as CF-02-STABILITY.
SC-08 supplies bounded branch provenance, not a claim its present fixture
already realizes or distinguishes every new outcome. Longer instability
qualification may exceed the current two-episode bound; record
assessment-incomplete or
revise the declared scenario fixture before capture, never infer failure.

Bounded abort is protocol-correct but closed-loop failure. Recovery failures
can coexist with correct managing protocol. A response that a MAPE-K stage
stalls records the originating MF, with `nontermination` as its consequence, in
the ManagingLoopFault stratum, and CF-01-UNFINISHED in the ClosedLoopFailure
stratum. An eligible response that is never admitted records MF-06-U and, once
H has passed, CF-01-UNFINISHED (see [strata](#scope-and-reading-rules)). An unfinished response with
no identified originating fault records CF-01-UNFINISHED only. Incomplete
observation and persistent illumination alone establish none of these
leaves. Qualified recovery/nonrecovery and instability require predeclared
windows, tolerances and objectives, independently of frozen DSRV.
Partial/ineffective/regressing are mutually exclusive for one metric comparison.
CF-01-UNFINISHED excludes the other CF-01 leaves for the same episode, because
it applies only when no deployment or bounded termination occurred.
CF-01-EXECFAIL excludes PARTIAL, INEFFECTIVE, REGRESS and UNFINISHED for the
same episode: the failed effect decides the outcome, whatever Execute then
announces. What Execute announces and retains is judged separately in the
ManagingLoopFault stratum (a success announcement is MF-12-V; a retained
model that differs from the observed effect is MF-15-V). The cause of the
failed effect is recorded as MF-11-U/V when the loop is responsible,
otherwise as `causal-source=unknown`; the catalogue does not require a
particular recovery from a failed effect.

## Consolidation and later validation

Keep variants as generator parameters unless responsibility, activation, meaning,
observable consequence or assurance impact materially differs. Preserve raw
cell/occurrence provenance through merges and splits; never consolidate simply
because future checker behavior is identical. Condition composition is not a
new class by default, and one scenario is not one fault.

Before a capture or campaign run: review scenario feasibility; qualify capture/event identity,
timestamps, completeness and end-of-observation; pin effective policy, adapter
capabilities and fixture revision; check each branch guard and N/A; adjudicate
candidate class boundaries and TB applicability. Retain source revision,
elicitation duration, reviewer changes and independent requirement citations.
No JSON5 catalog, generator, property mapping or production change is authorized
by this document. Subsequent mapping is a separate reviewed phase.

## Review queue

Only choices that change catalog meaning, membership or feasibility belong here.
Settled scope, normalized domain, three primary managed conditions, directional
splitting, descriptive impacts and frozen DSRV are not reopened. No item is
unresolved: Q1–Q6 are resolved, and their decisions are recorded where they
apply and in the revision table below. Alternatives are not additional
counted leaves.

### Q1 — resolved: local effect acknowledgement is retained Knowledge

[Execute.executer](../../managing_system/nodes.py#L442) calls
`ss.CORE.swap_model(result.candidate_model_id)`, writes ActiveModel, reads
`cmd.effect_model_id = ss.CORE.detector.model_id`, and retains
`cmd.effect_acknowledged` in ActionCommand. There is no independent physical
acknowledgement in this path.

**Decision (alternative A).** The acknowledgement is retained deployed-action
Knowledge state (KSV-03), not a separate SV-09 report obligation. If requested
B is observed as B but ActionCommand is missing or wrong, the first qualified
defect is MF-15, and SV-09 is intact. MF-11-U/V cover only the applied and
observed effect. No acknowledgement leaf is added, and the MF-03-09 budget ends
at the effect, not at a report. False instrumentation remains excluded.

## Revision accounting and paper presentation

This revision applies the human-settled dialogue to the architecture at commit
`f4ff001` (observation instrumentation included). The earlier revision was
based on HEAD `849e1e6d5b515149bd90c514bbb2b2771ed95790` with uncommitted
source changes; its line references are re-pinned here. Pin the complete source
snapshot again before capture.
Effort duration is **not recorded**, not invented; retain the dialogue/review
record and subsequent measured analyst/reviewer effort. No DSRV equations,
mutants or checker outcomes supplied fault derivation, and the hardened DSRV
cannot be tuned. Methodology comparison remains deferred.

| Change | Preserved provenance / aggregation rule |
|---|---|
| MC-03 demoted | SC-07 and all ten scenario IDs remain; brightness variants move to Layer 1, outside primary family/leaf counts. |
| MC-02 consolidated | One managed-condition leaf retains invalid-sample/history/average/anomaly propagation; no new Analyze containment class without an explicit requirement. |
| MF-02 split | One association family, three service/responsibility leaves; raw E/L/V guidewords and occurrence N/As survive. |
| MF-03 split | One budget family, ten service leaves; terminal-provider contract settled by Q4. Dormant leaves are counted as candidates, not activated faults. |
| MF-09 split | One authorization family, withheld I2 and unsound I3 leaves; stale source allocated by earliest observable responsibility. |
| Remaining MF families split | Unavailable, spurious/repeated, premature/stale and semantic-value leaves only where meaningful; candidate selection distinct from transfer; association and TB not duplicated. The effect/report boundary is settled by Q1. |
| CF classes reorganized | Two families (recovery, instability); abort branch provenance retained; old accepted-nonrecovery class splits into three recovery outcomes. |
| Q1 resolved | Acknowledgement is KSV-03 state; MF-11-U/V narrowed to the effect; MF-15-U/V include the acknowledgement. Leaf count unchanged. |
| Ping-pong merged | CF-02-RAPID renamed CF-02-STABILITY; CF-02-PINGPONG becomes its model-reversal variant. A justified, recovering reversal within the stability budget is no CF. |
| Incomplete mitigation added | CF-01-UNFINISHED records a conclusively unfinished response in the ClosedLoopFailure stratum, alongside any originating MF in its own stratum; its criterion is the Q6 bounded-response rule. |
| Assessment-incomplete | EOF or a short trace is assessment-incomplete in every population, replacing `censored`/`observation-incomplete`. |
| Provisional budgets | Ten simulation-only budget values recorded with partner-validation status. |
| Q6 resolved | CF-01-UNFINISHED is a bounded-response property with per-run horizon H, starting at eligibility and final at H. U versus TB is decided on the finite trace. |
| Execution failure added | CF-01-EXECFAIL (from D5.1's Execute responsibility) records an authorized deployment whose observed effect does not match; leaf count 69 → 70. Announcement and retention are judged by MF-12-V and MF-15-V; no particular recovery is required. |
| Scope exclusions from publications | Trustworthiness-checker faults and feedback, Knowledge/communication platform availability, and D5.2's future DTI concepts are excluded with their sources. |
| Q5 resolved | Retry contract from D5.1 (different plan or cancel; identical re-proposal is MF-07-S), with the alternative requirements noted. SC-04 is the changed-evidence acceptance; SC-09a retries on changed evidence and a capture of the current planner may contain latent MF-07-S; SC-08c covers the stability budget; CF-01-UNFINISHED comes from trace operators, not a nominal fixture. Captures pin source commit, effective configuration, adapter metric and fixture revision, and are discarded on proven journal integrity loss. The SHARD bibliographic citation remains a paper to-do and does not block runs. |
| Q3 resolved | Journal-based attribution: Plan write, cited version, retained history, consumer read; neutral fallback only when the needed record is absent. |
| Q2 resolved | Condition closure is defined on the W-sample evidence window for MC-01, MC-02 and MC-04 (descriptive only). |
| Q2 bounded numbers | Post-action window of W adaptive cycles, ε = 0.05 four-way effect rule, and a stability budget of two deployments per 3W cycles, as partner-pending pilot values. |
| Bounded/genuine split | Loop-timed obligations are bounded responses and the only source of failure labels; environment-timed obligations (condition closure, recovery beyond the comparison window) are genuine eventuallys, reported as satisfied or open. |
| Q4 resolved | Budgets measure responsibility transfers on `journal_time`, with the start and end observables listed per leaf; SV-10 has one contract with success and abort endpoints. |
| Failure labels clarified (2026-09-17) | Failure labels are fault/failure attributions only. A managed condition carries none, yet may be an expected trustworthiness violation; the property scope records which findings are expected. Class membership and counts are unchanged. |

Counts at this draft revision: **10 scenario IDs** (SC-08 has three and
SC-09 two bounded branches; SC-07 is Layer 1); **13 primary services + 1 assumption-boundary
service**; **65 raw worksheet cell assessments** (**62 populated, 3 N/A**),
plus **10 occurrence N/A records**; **20 primary candidate families**
(3 ManagedCondition, 15 ManagingLoopFault, 2 ClosedLoopFailure);
**70 candidate leaves** (3 ManagedCondition, 60 ManagingLoopFault,
7 ClosedLoopFailure: ABORT, PARTIAL, INEFFECTIVE, REGRESS, EXECFAIL,
UNFINISHED, STABILITY); **13 N/A records total**; **0 open review items**.
Counts exclude retired MC-03, unchosen review alternatives, boundary requests,
coordination/instrumentation faults and inferred runtime occurrence expansion.

For the paper's one methodology section, report scenario/service/raw-cell counts,
family-level populations and the principal consolidation rules. Keep leaf-level
statistical units, applicability, variants, impacts and exact derivation paths
in this artifact. Family totals are aggregation, not severity-weighted scores;
do not treat 65 raw cells, 70 leaves and runtime occurrences as interchangeable
denominators. Any split or merge must revise these counts in the same revision.
