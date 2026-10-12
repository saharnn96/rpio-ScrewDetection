# ScrewDetection reference presentation

The editable meeting reference keeps the existing title and now presents RQ1
(provisional scenarios, hazard analysis and SHARD), then RQ2 latency and memory
and RQ3 consistency ablation, followed by TC mechanisms and application properties.
SC-04, SC-05, SC-06 and SC-09 are marked for revision or confirmation.
The owner introduction and workflow diagrams are retained; the deployment diagram
uses editable corrections in `../shared/deployment-diagram.tex` for the current journal.

The selected basis is the v2 journal with later runtime, language, producer and
property improvements. The proposal introduces the observation contract before the examples. Separate
callback/event records cite exact versions in the Knowledge history; TC joins
these inputs before checking. The measured v2 reader consumes two durable Redis
streams, not an independent subscription to the application's original Pub/Sub
topics. The simplified diagram and illustrative technical record retain this
observation boundary explicitly.

`talk.pdf` is the main reference; the other two deliverables are
`../screw-detection-owner-review/talk.pdf` and
`../screw-detection-owner-meeting/talk.pdf`. Their PDFs are copied into the
same repository's `slides/` folder with SHA-256 provenance.

## Evidence

`latency/` contains the completed ten-rate study: 1,800 valid measured detections,
60 controls and 60 excluded warm-ups. `write_latency.py` verifies input hashes,
trial counts and completion before deriving tables and charts. Steady delivery
is sustained through 1,536 records/s, with 96–99 MiB checker peak RSS;
three offline replay measurements have a median peak of 95 MiB.
These measurements retain their original binary and specification identities.
They were measured on the archived design; latency and memory must be rerun on
the selected v2-based implementation. The study opening marks that status.

`ablation-v4/` retains the audited full-trial-002 report and completion evidence:
11,815 classified cases and 104,797 paired projected replays. `write_ablation_v4.py`
checks hashes and denominators before deriving the presentation. The P1–P10
population contains 8,678 witnessed faults and 849 controls; 2,288 source
rejections remain separate. The heatmap uses whole-number percentages without
rounding the underlying measurements. This population is retained unchanged;
the ablation study must be rerun on the selected implementation.

`campaign/` and `impact/` preserve the earlier 3,000-case SHARD evidence and its
653-case targeted replay. These historical measurements are distinct from the
current journal's new pilot. SHARD catalogue revisions remain deferred.

## Build

Run `latexmk talk.tex` here. LuaLaTeX, the shared branded assets in `../include`,
Source Code Pro and the pinned native chartgen module are required. Set
`CHARTGEN_PYTHON`, `CHARTGEN_MODULE` and `CHARTGEN_PROVENANCE` when those dependencies
are outside the default paths; `PLOTTING.md` and `renderer/label-wrap-build.json`
retain the renderer build identity. A writable `TEXMFCACHE` may be needed.
`../tools/check_listings.py` verifies the eleven TC excerpts against the
SHA-pinned source snapshot bundled in `sources/listing-snapshot`. These archived
excerpts come from `a63564ea2832b3e948cec247d83f08a71265f042` and show the later
language and property patterns to retain; they are not listings of the current
native adapter. Wire examples are separately labelled illustrative. Presentation
qualifications and experiment identities live in notes and provenance rather
than repeated slide footers.

The earlier v2 adaptation and execution-boundary examples retain their original
Knowledge version labels and execution identifiers. They remain in the opening
sequence after the proposal overview.

The four old-versus-new property tables follow the second scenario-catalogue slide. They were imported from
the uncommitted `worktree-2026-10-12-b` presentation and map all 24 finding
outputs to Sahar's P1--P15, distinguishing strengthened counterparts and new checks.
Their highlighted rows map the catalogue scenarios to the corresponding checks.
SC-10 is omitted from this SHARD catalogue presentation because it is reserved
for separate conformance work.

The retained technical code excerpts use the bundled `sources/listing-snapshot`
files and SHA-256 manifest from the archived implementation. Listing validation
uses these files, so rebuilding needs no unpublished archive branch or commit.
The current runnable ScrewDetection roots use the native observation adapter.
