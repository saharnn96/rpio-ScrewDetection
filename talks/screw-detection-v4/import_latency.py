"""Import the v4 evaluation run's primary results into `latency/`.

    python3 import_latency.py RUN_DIR

RUN_DIR is the ScrewDetection v4 evaluation run (`runs/v4-20261010`). The
latency phases (`latency-all` and the added saturation rates) contribute one row
per valid measured trial; steady delivery and offline replay contribute their
summaries. `provenance.json` records the source hashes that `write_latency.py`
checks before deriving any slide value.
"""

import csv
import hashlib
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
LATENCY_PHASES = ("latency-all", "latency-saturation")
STEADY_PHASES = ("steady-all", "steady-saturation", "steady-saturation-high")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(run):
    out = HERE / "latency"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    sources, samples = {}, []
    for phase in LATENCY_PHASES:
        cell = run / "v4" / phase
        for name in ("trials.jsonl", "completion.json", "protocol.json"):
            sources[f"{phase}/{name}"] = digest(cell / name)
        shutil.copy(cell / "completion.json", out / f"completion-{phase}.json")
        for line in (cell / "trials.jsonl").open():
            trial = json.loads(line)
            if trial["measurement_status"] != "valid":
                continue
            directory = cell / Path(trial["checker_stderr_log"]).parent
            load = json.loads((directory / "host-snapshot.json").read_text())["loadavg"].split()[0]
            samples.append({"phase": phase, "trial": directory.name, "case": trial["case"],
                            "records_per_second": trial["rate_hz"], "latency_ms": trial["latency_ms"],
                            "max_source_backlog_records": trial["max_source_backlog_records"],
                            "host_load_1min": load})
    with (out / "samples.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(samples[0]))
        writer.writeheader()
        writer.writerows(samples)

    steady = []
    for phase in STEADY_PHASES:
        path = run / "v4" / phase / "steady-summary.csv"
        sources[f"{phase}/steady-summary.csv"] = digest(path)
        with path.open(newline="") as stream:
            steady += [{"phase": phase, **row} for row in csv.DictReader(stream)]
    steady.sort(key=lambda row: float(row["records_per_sec"]))
    with (out / "steady.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(steady[0]))
        writer.writeheader()
        writer.writerows(steady)

    replay = run / "v4" / "replay-all" / "replay-summary.csv"
    sources["replay-all/replay-summary.csv"] = digest(replay)
    shutil.copy(replay, out / "replay.csv")

    binaries = json.loads((run.parent.parent / "binaries.json").read_text())
    provenance = {
        "schema_version": "tc-v4-latency-slide-evidence/1",
        "source_directory": str(run),
        "source_sha256": sources,
        "imported_sha256": {path.name: digest(path) for path in sorted(out.iterdir())},
        "checker": binaries["v4"],
        "checker_commit": "035364f1 (journal-simplified; the run's binary was built from f73e3812 "
                          "plus this commit's diff before it was committed)",
        "protocol": str(run.parent.parent / "PROTOCOL.md"),
    }
    (out / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(f"imported {len(samples)} latency samples, {len(steady)} steady rates, replay summary")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
