# Replace the provisional result slides

Keep the current slides' rerun-pending labels until the frozen studies complete.
The export below collects existing summaries without recomputing metrics or
changing the experimental population:

```sh
python3 docs/evaluation/export_results.py \
  --performance /tmp/seams-v2-paper-run-20261012 \
  --ablation /tmp/seams-v2-paper-run-20261012/ablation-full \
  --out /tmp/seams-v2-paper-results-20261012
```

The exporter requires the complete 1,800-measurement/60-control/60-warmup latency
matrix, complete steady-rate rows and three completed replay measurements. It
checks the frozen performance subject and manifest hashes. Ablation must cover
the entire frozen population with matching protocol/index hashes, API-execution
origin and all eleven views. Generation, source/runtime, row-comparison or control
errors block slide-ready export. Explicit domain misses remain visible in the
export and are not removed from the denominator. The expanded API-origin
preflight is enforced by the reviewed `after-performance.sh` queue, not by
`run_full.py` or this exporter; cite its separate preflight summary.

Use `latency-summary.csv` for latency versus input rate and
`latency-by-witness.csv` for the six fault families. Use `steady-summary.csv` for
memory at rates where delivery keeps up; preserve unsuccessful rates as scaling
diagnostics. Peak memory includes startup and belongs to the checker, sender or
Redis separately. `replay-summary.csv` reports the three offline repetitions.
Ablation `protocol.json` supplies the new native-v2 denominator, origins,
inapplicable operators and views; `summary.json` supplies all dispositions.

Replace the existing latency/memory and C1–C10 ablation numbers together only
after checking their matching frozen checker, roots and source identities. Keep
zero decimal places where the user requested them. Each revised result slide
must cite its export artifact and run identity in delivery provenance. Remove
rerun-pending labels only for the results actually replaced. Rebuild and inspect
all affected PDFs; retain the previous three PDFs in the archive branch.

The exporter is prepared during the run and has only syntax
validation until real completion artifacts exist. It does not edit a deck or
assert that the paper's claims are ready merely because the queue exited.
