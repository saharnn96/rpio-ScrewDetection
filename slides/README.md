# ScrewDetection presentations

The three presentations keep their existing titles:

| PDF | Purpose | Pages |
| --- | --- | --- |
| [reference.pdf](reference.pdf) | ScrewDetection Trustworthiness — Evaluation, Ablation and TC Extensions | 59 |
| [owner-review.pdf](owner-review.pdf) | ScrewDetection Trustworthiness — Scenarios, SHARD and Properties | 131 |
| [owner-meeting.pdf](owner-meeting.pdf) | ScrewDetection Trustworthiness — Workflow and Fault Derivation | 41 |

The selected basis is the v2 observation journal plus later producer, TC runtime,
language and property improvements. Callback/event records cite exact versions
in separate Knowledge history; TC joins those references to committed values and
writers. The measured v2 candidate consumes two durable Redis streams. The decks
do not assert an independent TC subscription to original application Pub/Sub topics.

Latency and memory come before consistency ablation, followed by provisional
scenarios, hazard analysis and SHARD. Existing latency and ablation numbers are
retained exactly and each study opening says **Rerun pending on the selected
design**. SC-04, SC-05, SC-06 and SC-09 remain marked for revision or confirmation.
The camera diagram and technical examples are retained; the split-record wire
example is illustrative. The owner decks provide the workflow and fault derivations.

Editable LaTeX, shared assets, build scripts and imported measurement provenance
live under [`../talks/`](../talks/) in this ScrewDetection repository. Exact PDF hashes, archived
implementation identities and the measured v2 candidate are recorded in
[delivery-provenance.json](delivery-provenance.json). Language/property excerpts
are checked against the archived latest implementation whose improvements
have been retained on the selected basis. The historical SHARD campaign retains its
original provenance; broader catalogue revisions remain deferred.

The reference deck's slides 6 and 7 retain the original v2 adaptation and execution-boundary diagrams
in their opening positions, with concrete Knowledge version and execution labels.

The reference deck opens evaluation with RQ1, then RQ2 latency/memory and RQ3
ablation. Slides 14--17 compare all 24 current finding outputs with Sahar's
P1--P15; the authored tables were imported from the uncommitted 2026-10-12-b deck.

Proposed extended-property tables follow scenario slide 13, with orange rows
for SC-04/05/06/09. MC-01 and MC-02 also use orange.
SC-10 is omitted from the reference scenario table because it is reserved for
separate conformance work. The redundant handoff-evidence diagram is removed.

Ablation step removal is labelled S in every table and chart; combined views
use the same letter. Extended-property tables use orange provisional highlights.

Historical experiment paths in `delivery-provenance.json` are retained on the
separate `research/seams-screw-experiments-20261012` branch/worktree.

Build the reference deck first with `latexmk talk.tex` in
`talks/screw-detection-v4/`, then build the owner decks in
`talks/screw-detection-owner-review/` and `talks/screw-detection-owner-meeting/`.
The reference deck README documents the TeX and chart-renderer dependencies.
The bundled SHA-pinned listing snapshot lets the source checks run without a
TC checkout or unpublished TC archive commits:

```sh
python3 talks/tools/check_listings.py
```
