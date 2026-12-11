# Data and native LaTeX plotting

The presentation uses the completed 3,000-mutation campaign. `campaign/` contains
its retained evidence; the historical 70-class report and plotting adapters are
no longer inputs to either deck.

## Data contract and verification

`prepare_campaign.py` verifies nine retained snapshots against
`campaign/provenance.json`. It accepts `completed-run/1`, `property-scope/1` and
`predeclared-variant-schedule/1`, then reconciles the 3,000 individual outcomes
with the schedule, scope, grouped summaries and independent audit. Checks cover
unique IDs, validity/activation, singleton mutation parameters, complete replays,
stable baseline findings, expected differential attribution and covered
120-second horizons. Unexpected differential findings receive no detection credit.

The independent source audit establishes distinct mutant hashes, unchanged inputs
and all 6,000 provenance files. The adapter checks its pinned manifest identity
and reconciles the totals, rather than rerunning that audit.
`campaign/cases.jsonl.gz` losslessly retains the case ledger; compressed and
original decompressed hashes are both checked.

`campaign-results.tex` contains the shared counts and worked-example macros.
`figures/campaign-provenance.json` uses `campaign-slide-results/2`, recording
source hashes, reconciled per-class counts, the three counter misses, measured
source-run supervisor elapsed time, the worked example, adapter/chart hashes
and renderer provenance. Its `evidence_basis` records 653 replayed cases,
2,347 retained results and `complete_current_spec_rerun: false`; both specification
and scope identities remain explicit.

## Native rendering

Build from this directory:

```sh
CHARTGEN_PYTHON=/path/to/python-with-chartgen \
CHARTGEN_MODULE=/path/to/libchartgen_luatex.so \
CHARTGEN_PROVENANCE=renderer/label-wrap-build.json latexmk
```

`.latexmkrc` runs `prepare_chartgen.py`, `prepare_campaign.py`, `write_latency.py`,
`write_ablation.py` and the source-listing check before compilation.
The document calls `\chartgen` on `figures/campaign-categories.spec.json` and
`figures/campaign-classes-{1,2}.spec.json`.
Chartgen asks LuaLaTeX to measure each label in place and returns drawing
instructions to the same run. No prepared chart image or PGF file is included.

The compatible vendored `chartgen.sty` and `chartgen.lua` adapters select the
in-process `lua` route. LuaTeX requires shell escape to load the native module,
which then runs inside LuaLaTeX. `chartgen-runtime.tex` holds the local module
path and is ignored by Git. Successful builds record `Campaign chart 1 route: lua`,
`Campaign chart 2 route: lua` and `Campaign category chart route: lua`. Lua file reads bypass TeX's dependency recorder,
so the configuration reruns LuaLaTeX on every build invocation.

The renderer is `jcooke848/diagrams` at
`b38c992fe7f5edcdfad99cad558517b9b8f3febb`, with statistical-chart patch
`50b5b97`, heatmap cell-text commit `f22c500`, and the local label-wrapping fix
used by the SEAMS paper on au-laptop. The default module lives in
`~/worktrees/chartgen-label-wrap` on neo; its SHA-256 is
`a4ef2978b0c566bcf84009a8d03301068d378ae7141d24593ec2d6c2147c4775`, matching
that paper's module. All eight plots use it; Python only prepares style and theme.

The statistical patch SHA-256 remains
`ab3808d0cb45c0330dfde9c90a03fc4eb17be7cffca5fca5ffd3e4cdd8dc713b`.
The source patch is at
`~/Documents/Research/Repositories/chartgen-statistical-charts/statistical-charts.patch`.
The additional multiline change, including its new source file, is retained in
`renderer/label-wrap.patch`, relative to `f22c500`. The matching build identity,
`renderer/label-wrap-build.json`, records all source and module hashes.
`prepare_chartgen.py` verifies the pinned statistical patch, heatmap commit,
wrapping patch and native hash before compilation. See README for rebuilding.

Plain horizontal bar labels use the fix's measured wrapping, with a maximum
width of 30% and at most two lines. Trailing counts stay together, and line
baselines use fixed spacing. The theme explicitly sets
`--category-label-max: 0.3` and `--category-label-lines: 2`.
Automatic wrapping does not cover interval bars, rich LaTeX labels, heatmaps
or the separate single-series stacked-bar layout. The survival chart therefore
uses explicit measured LaTeX line breaks as described below.

`figures/figure-provenance.json` records the native binary, installed package,
Gotham fonts, stylesheet, theme, adapters and renderer preparation script.
Its input identities are the completed campaign manifest and latency provenance. The build log establishes
actual in-document rendering; provenance describes preparation.

## Chart interpretation

The first chart groups case-record outcomes by `source_stratum`, in managed,
managing and closed-loop order. The category partition is checked against the
full campaign totals. It shows 496/496 managed-condition detections and
2,501/2,504 managing-loop detections, using a 0–3,000 count axis in steps of 500.
Closed-loop failures have no scheduled cases: the row is labelled **not sampled**,
with no bar. This is an unevaluated category, not evidence of successful detection
or a miss. The categories reuse the earlier plot's terminology, while the values
come solely from the completed campaign.

The next two charts contain nine classes each in catalogue order. Category labels show
**detected/scheduled** counts. Stacked bars partition scheduled mutations into
detected and missed cases, with a shared zero-based 0–700 scale in steps of 100.
The three-case MF-14-V miss is also stated in the caption. Totals describe
mutations on one capture with unequal allocations and related sweeps; they are
not independent-run detection probabilities. No confidence interval or
population-level coverage estimate is inferred.

Charts use the established muted palette, white background and labelled legend.
Bar-chart layout is measured at 640 bp and scaled to the slide width. The ECDF
uses 960 bp and a 16 pt label theme to fit its two-axis layout while keeping
Gotham labels readable. Gotham definitions
come from `chart-font.tex`. Black text is restored after each chart and outside
its Beamer frame, preventing palette colours from affecting later prose.

The paired MF-03-01 figure uses TikZ and campaign-derived macros, with exact
records retained in `fault-example.json`. The adapter verifies shared activation,
recipe delay, budget crossing and named differential finding. It is a journal-time
illustration, not a runtime-latency measurement.

Inspect final PDFs at presentation size and enlarge dense plots and tables.
Retain chartgen warnings with build evidence; no approximate or dummy drawing
belongs in the presentation.

## Primary latency charts

`write_latency.py` verifies `latency/samples.csv` and `summary.json` against their
retained hashes and accepts only the 360 synchronous measurement detections.
It checks six witnesses, two rates, thirty trials per cell, quiet-control/warm-up
counts and both ordinal offsets, then recomputes median, nearest-rank p95 and
maximum for all cells and pooled rates. `latency-results.tex` supplies the table;
`figures/latency-witness-{median,p95}.spec.json` supply the two grouped bar charts.
`figures/latency-ecdf.spec.json` carries the complete raw samples: one array of
180 values per input rate. The native renderer computes exact empirical steps,
merging ties and retaining every outlier. Horizontal dotted lines mark cumulative
shares of 50% and 95%; they do not interpolate the observed step function.
The renderer reports auxiliary quantiles using its linear/type-7 default; those
metadata do not replace the nearest-rank p95 used in the table and witness bars.
The caption is also recomputed from the CSV: 176/180 and 149/180 within 5 ms.
`figures/latency-plot-provenance.json` records source/spec/adapter hashes, pooling,
quantile definitions and exact numerator/denominator counts.

All three latency charts use the same native Lua renderer, Gotham measurement and palette as
the campaign plots. Build logs record `Median latency chart route: lua` and
`Latency chart route: lua` and `ECDF latency chart route: lua`. No buffered timings or image plots are imported.
`latency/provenance.json` keeps the experiment subjects and measurement boundary
separate from the campaign. The values describe controlled journal replay under
concurrent campaign load, not live-simulation cadence or a worst-case bound.

## Inference-provenance impact update

All three charts use one reconciled ledger: each of the 3,000 scheduled case IDs
appears once. The 653 audited replay results replace the corresponding case
results, and the other 2,347 results are retained. The totals are 2,997 detections
and 3 misses. MF-02-INF is 529/529; MF-01-C and MF-05-C are 62/62 each.
There are no campaign-history comparison rows or stage distinctions in the
slides. The replayed/retained evidence basis is recorded in this documentation
and figure provenance; no complete 3,000-case current-specification rerun is
claimed. The historical three-recipe validation is excluded.

`prepare_campaign.py` calls `prepare_impact.py`, which verifies every retained
`impact/provenance.json` snapshot, reconciles the new ledger with the original
case IDs/order/recipes, checks stable baselines, credited findings, completed
replays and horizons, and matches the independent audit's class totals and 529
recovered misses. It then verifies current-scope credit for each reconciled case,
recomputes all class/category totals, and checks their common partition.
`figures/campaign-provenance.json` records both subjects
separately. Renderer provenance includes the impact-source manifest hash.

## RQ3 ablation charts

`write_ablation.py` prepares both ablation charts from `ablation/summary.json`.
The script works in this order:

1. It checks the summary and the copied DSRV run table `ablation/dsrv-run.txt`
   against the hashes in `ablation/provenance.json`.
2. It cross-checks every property row, exact survival counts and the run's totals
   against the table, and checks the slide claims and complete reference agreement.
3. It writes the two specs and `ablation-results.tex`.

Typography follows the slides. Property identifiers P1–P9 are set with `\prop`
(Gotham Medium, lining fixed-width figures), in slide text, in the generated
table rows and in the heatmap's row labels. Typewriter text is Source Code Pro
Medium, scaled to Gotham's lowercase height (`\setmonofont` in `preamble.tex`), in
place of the thinner default Latin Modern Mono. In both charts the view codes are set in `\texttt`. Each spec's `data.x.names`
maps a category to `{"latex": "\\texttt{-W} no writers", "alternative": …}`,
which chartgen's LuaTeX route typesets and measures in the document. The plain
`alternative` is the label's text wherever LaTeX is not available.

### Survival by view

This chart shows, for each of the ten journal views, how many of the violating
mutants some property still flags. The chart is chartgen's `interval_bar`, horizontal, in the given view order. Each
view's bar is the observed proportion on a zero-based percent axis. The v2
summary supplies 95% percentile intervals from 2,000 bootstrap resamples of the
eight scenarios: mutants within a scenario are not independent. The spec passes
`values` and `intervals` objects with `lo` and `hi` fields; chartgen draws
these supplied intervals. Each row label includes its exact flagged count in
parentheses; long labels use right-aligned two-line `\shortstack` boxes,
measured in the document with their view codes and counts. Joining those lines
is checked against the original description. The axis title states the common
denominator of 6,778 mutants once.
The optional interval `n` field is omitted, since it would print the same
denominator in every row's gutter without its numerator. Exact survival counts
and Wilson intervals also remain in `ablation/dsrv-run.txt`; the
plotted whiskers use the scenario bootstrap. The type requires the
statistical charts build of the native module.

The slide title is the figure's title, so the spec has no title. Chartgen always
draws the method note on interval charts and has no option to omit it. The
slide therefore trims the bottom 13 bp of the chart with
`\adjustbox{trim=0pt 13bp 0pt 0pt,clip}`, which removes the note and keeps the
axis title. The bootstrap method is retained in the slide's speaker note. A
change to the note's size or position in chartgen would need that
trim re-checked.

Row height in that layout family is fixed, so the ten rows need about 450 bp of
height whatever the width. The chart is therefore laid out 815 bp wide, which
matches the slide's proportions, and scaled to 97% of the text width. At the
usual 640 bp the bars would not span the slide once the chart was scaled to fit
its height. The family refuses highlights, so the chart does not mark the
views without Read steps by colour; the labels name each view's removal instead.

### Which capability each property needs

`figures/ablation-capability.spec.json` is a chartgen `heatmap`. It has one row
per property (its label carries the number of mutants violating it in F) and one
column per reduced view, leaving out F, where every cell is 100%. Each cell is
the rounded share of that property's violations that it still flags in the view.
The colour steps are linear (`classing: linear`) on a sequential ramp from 0 to
100%, and each value is printed in its cell (`value_labels: on`).

Each value is white on cells darker than luminance 0.3 and black on lighter ones,
set by `--cell-text-light-below: 0.3` in the stylesheet `prepare_chartgen.py` writes.
Chartgen's default picks whichever of black or white has more WCAG contrast;
that rule switches only near luminance 0.18 and leaves black text on the
seventh ramp step. The token is included in the selected label-wrapping build (README).

With values printed, chartgen draws no colour key. A one-line slide footer
therefore says what the cells and the bracketed counts are. The heatmap is laid
out 720 bp wide, the narrowest width at which the view labels (`-W-I-C-R`,
`-W-I-C-P`) do not run together, and scaled to 97% of the text width.
