"""Derive RQ2 slide values and chartgen data from the imported v4 evaluation results."""

from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics


HERE = Path(__file__).resolve().parent
WITNESSES = (
    ("uncertainty", "Invalid uncertainty"),
    ("model", "Wrong perception model"),
    ("acceptance", "Incomplete acceptance evidence"),
    ("effect", "Unacknowledged application"),
    ("deadline", "Overdue observation response"),
    ("recovery", "Unresolved ten-sample assessment"),
)
RATES = (128, 256, 512, 768, 1024, 1152, 1280, 1408, 1536, 2048)
SATURATION_RATES = (1152, 1280, 1408)
# The charts show the saturation rates added around the knee against the
# 256 records/s baseline.
CHART_RATES = (256, 1152, 1280, 1408)
TRIALS_PER_CELL = 30


def describe(values):
    ordered = sorted(values)
    return {"n": len(values), "median_ms": statistics.median(values),
            "p95_ms": ordered[math.ceil(.95 * len(values)) - 1],
            "max_ms": max(values), "min_ms": min(values)}


def number(value, digits):
    return f"{value:,.{digits}f}"


def main():
    inputs = HERE / "latency"
    provenance = json.loads((inputs / "provenance.json").read_text())
    for name, expected in provenance["imported_sha256"].items():
        if hashlib.sha256((inputs / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"{name} differs from the imported v4 evaluation results")
    completions = [json.loads((inputs / f"completion-{phase}.json").read_text())
                   for phase in ("latency-all", "latency-saturation")]
    for completion in completions:
        if (not completion["schedule_complete"] or completion["invalid_measurements"] or
                completion["trial_errors"] or completion["trace_incomplete"] or
                completion["controls_quiet"] != completion["controls_executed"] or
                completion["warmups_quiet"] != completion["warmups_executed"]):
            raise ValueError("Every latency phase must complete with valid measurements and quiet controls")
    with (inputs / "samples.csv").open(newline="") as source:
        rows = list(csv.DictReader(source))
    if len({(row["phase"], row["trial"]) for row in rows}) != len(rows):
        raise ValueError("Duplicate latency trial")
    groups, pooled = defaultdict(list), defaultdict(list)
    for row in rows:
        value = float(row["latency_ms"])
        if not math.isfinite(value) or value < 0:
            raise ValueError("Latency must be finite and nonnegative")
        rate = int(row["records_per_second"])
        expected_phase = "latency-saturation" if rate in SATURATION_RATES else "latency-all"
        if row["phase"] != expected_phase:
            raise ValueError(f"Rate {rate} measured in an unexpected phase")
        groups[(row["case"], rate)].append(value)
        pooled[rate].append(value)
    expected_cells = {(name, rate) for name, _ in WITNESSES for rate in RATES}
    if set(groups) != expected_cells or any(len(v) != TRIALS_PER_CELL for v in groups.values()):
        raise ValueError("Expected six witnesses, ten rates and thirty trials per cell")
    measured = sum(c["measurements_executed"] for c in completions)
    if measured != len(rows):
        raise ValueError("Sample count differs from the completion records")

    with (inputs / "steady.csv").open(newline="") as source:
        steady = list(csv.DictReader(source))
    with (inputs / "replay.csv").open(newline="") as source:
        replay = [row for row in csv.DictReader(source)
                  if row["role"] == "measurement" and row["status"] == "complete"]
    if len(replay) != 3:
        raise ValueError("Expected three measured replay runs")
    sustained = [int(float(r["records_per_sec"])) for r in steady if r["steady_delivery_valid"] == "True"]
    failed = [int(float(r["records_per_sec"])) for r in steady if r["steady_delivery_valid"] != "True"]
    if not sustained or not failed or max(sustained) > min(failed):
        raise ValueError("Steady delivery must keep up below one rate and fall behind above it")

    commands = {
        "LatencyMeasured": f"{measured:,}",
        "LatencyControls": sum(c["controls_executed"] for c in completions),
        "LatencyWarmups": sum(c["warmups_executed"] for c in completions),
        "SteadyLastSustained": f"{max(sustained):,}",
        "SteadyFirstFailed": f"{min(failed):,}",
    }
    commands["LatencyWithinFiveByRate"] = "; ".join(
        f"{100 * sum(v <= 5 for v in pooled[rate]) / len(pooled[rate]):.0f}\\% at {rate:,}" for rate in CHART_RATES)
    table = []
    for rate in RATES:
        stats = describe(pooled[rate])
        mark = ""
        table.append(f"{rate:,}{mark} & {stats['n']} & {number(stats['median_ms'], 2)} & "
                     f"{number(stats['p95_ms'], 1)} & {number(stats['max_ms'], 0)} \\\\")
    commands["LatencyRows"] = "\n".join(table)
    steady_rows = []
    for row in steady:
        rate = int(float(row["records_per_sec"]))
        mark = ""
        keeps = (r"\textcolor{green!45!black}{\textbf{yes}}"
                 if row["steady_delivery_valid"] == "True"
                 else r"\textcolor{red!75!black}{\textbf{no}}")
        steady_rows.append(f"{rate:,}{mark} & {number(float(row['cycles_per_sec']), 0)} & {keeps} & "
                           f"{number(float(row['steady_max_backlog_seconds']), 2)} & "
                           f"{number(float(row['record_lag_p99_ms']), 0)} & "
                           f"{number(float(row['checker_peak_mib']), 0)} \\\\")
    commands["SteadyRows"] = "\n".join(steady_rows)
    commands["SteadyMinMiB"] = number(min(float(r["checker_peak_mib"]) for r in steady), 0)
    commands["SteadyMaxMiB"] = number(max(float(r["checker_peak_mib"]) for r in steady), 0)
    median = lambda key: statistics.median(float(r[key]) for r in replay)
    commands["ReplayRecords"] = f"{int(replay[0]['records']):,}"
    commands["ReplayRecordsPerSecond"] = number(median("records_per_sec_task_clock"), 0)
    commands["ReplayCyclesPerSecond"] = number(median("cycles_per_sec_task_clock"), 0)
    commands["ReplayMegaInstructions"] = number(median("instructions_per_record") / 1e6, 1)
    commands["ReplayPeakMiB"] = number(median("peak_rss_mib"), 0)
    (HERE / "latency-results.tex").write_text(
        "% Generated from the imported v4 evaluation results; do not edit.\n" +
        "".join(f"\\newcommand{{\\{name}}}{{{value}}}\n" for name, value in commands.items()))

    cells = {key: describe(values) for key, values in groups.items()}
    for statistic, label, identifier in (("median_ms", "Median", "latency-witness-median"),
                                         ("p95_ms", "p95", "latency-witness-p95")):
        chart = {
            "chartspec": 1, "id": identifier, "purpose": "analysis",
            "title": {"text": f"{label} verdict delivery latency (ms)"},
            "data": {"x": {"kind": "nominal", "values": [label for _, label in WITNESSES]},
                     "measure": {"name": "latency", "kind": "quantity", "zero": "meaningful",
                                 "unit": {"suffix": " ms", "what": "verdict delivery latency"}},
                     "series": [{"id": f"rate{rate}", "name": f"{rate:,} records/s",
                                 "values": [cells[(case, rate)][statistic] for case, _ in WITNESSES]}
                                for rate in CHART_RATES]},
            "chart": {"type": "bar", "orientation": "horizontal", "sort": "given", "value_labels": "off"},
        }
        (HERE / "figures" / f"{identifier}.spec.json").write_text(json.dumps(chart, indent=2) + "\n")

    ecdf = {
        "chartspec": 1, "id": "latency-ecdf", "purpose": "analysis",
        "title": {"text": "Verdict delivery latency (ms)"},
        "data": {
            "x": {"kind": "nominal", "values": ["All six witnesses"]},
            "measure": {"name": "latency", "kind": "quantity", "zero": "meaningful",
                        "unit": {"suffix": " ms", "what": "verdict delivery latency"}},
            "series": [{"id": f"rate{rate}", "name": f"{rate:,} records/s",
                        "samples": [pooled[rate]]} for rate in CHART_RATES],
        },
        "chart": {"type": "ecdf", "reference_quantiles": [0.5, 0.95]},
    }
    (HERE / "figures/latency-ecdf.spec.json").write_text(json.dumps(ecdf, indent=2) + "\n")
    derived = {
        "schema_version": "latency-slide-plots/2",
        "source_sha256": provenance["imported_sha256"],
        "adapter_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "aggregation": "Six equally represented witnesses; 30 trials per witness and input rate",
        "ecdf": "F_n(x) = count(latency_ms <= x) / n; all 180 samples per curve, ties merged",
        "chart_rates": list(CHART_RATES),
        "reference_lines": "Horizontal empirical cumulative shares 0.50 and 0.95",
        "summary_p95_method": "nearest rank; renderer auxiliary quantile metadata uses linear/type 7",
        "within_5ms": {str(rate): {"count": sum(v <= 5 for v in pooled[rate]), "n": len(pooled[rate])}
                       for rate in CHART_RATES},
        "charts_sha256": {name: hashlib.sha256((HERE / "figures" / f"{name}.spec.json").read_bytes()).hexdigest()
                          for name in ("latency-ecdf", "latency-witness-median", "latency-witness-p95")},
    }
    (HERE / "figures/latency-plot-provenance.json").write_text(json.dumps(derived, indent=2) + "\n")
    print(f"RQ2: {measured} v4 samples checked over {len(RATES)} rates; "
          f"steady delivery sustained to {max(sustained)} records/s; charts derived")


if __name__ == "__main__":
    main()
