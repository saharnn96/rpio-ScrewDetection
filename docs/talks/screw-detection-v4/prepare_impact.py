"""Reconcile the targeted inference-provenance replay with the original cases."""

from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def prepare_impact(original_rows, original_manifest):
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    def digest(raw):
        return hashlib.sha256(raw).hexdigest()

    provenance = json.loads((ROOT / "impact/provenance.json").read_bytes())
    require(provenance["schema_version"] == "impact-slide-sources/1", "Unknown impact source schema")
    data, hashes = {}, {}
    for name, identity in provenance["snapshots"].items():
        raw = (ROOT / "impact" / name).read_bytes()
        require(digest(raw) == identity["snapshot_sha256"], f"Impact snapshot changed: {name}")
        content = gzip.decompress(raw) if name.endswith(".gz") else raw
        hashes[name] = digest(content)
        require(hashes[name] == identity["source_sha256"], f"Impact source changed: {name}")
        if name.endswith(".jsonl.gz"):
            data[name] = [json.loads(line) for line in content.splitlines()]
        elif name.endswith(".json"):
            data[name] = json.loads(content)

    audit, manifest = data["parent-independent-audit.json"], data["run-manifest.json"]
    preparation, scope = data["preparation-manifest.json"], data["scope.json"]
    schedule, rows = data["predeclared-schedule.json"], data["cases.jsonl.gz"]
    require(audit["passed"] is True and manifest["schema_version"] == "completed-run/1",
            "Impact replay/audit not complete")
    require(hashes["run-manifest.json"] == audit["scheduled_subset"]["run_manifest_sha256"],
            "Impact audit/manifest mismatch")
    for name, key in [("cases.jsonl.gz", "records_sha256"), ("summaries.json", "summaries_sha256"),
                      ("scope.json", "property_scope_sha256"),
                      ("observed-horizons.json", "observed_horizon_sha256")]:
        require(hashes[name] == manifest[key], f"Impact manifest mismatch: {name}")
    require(manifest["model_sha256"] == preparation["new_spec_sha256"]
            == scope["specifications"][0]["sha256"], "Revised spec identity differs")
    require(manifest["property_scope_sha256"] == preparation["new_scope_sha256"],
            "Revised scope identity differs")
    for key in ["checker_sha256", "baseline_trace_sha256"]:
        require(manifest[key] == original_manifest[key] == preparation[key],
                f"Impact comparison subject changed: {key}")
    require(manifest["runtime"] == "dataflow" and manifest["semantics"] == "typed-untimed",
            "Impact runtime changed")
    require(audit["scheduled_baseline_findings_unchanged"] is True,
            "Impact baseline findings changed")
    allocation = {"MF-01-C": 62, "MF-02-INF": 529, "MF-05-C": 62}
    originals = [row for row in original_rows if row["fault_class"] in allocation]
    require([r["case_id"] for r in rows] == [r["case_id"] for r in originals]
            == [r["case_id"] for r in schedule["variants"]], "Impact IDs/order changed")
    require(len(rows) == len({r["case_id"] for r in rows}) == 653,
            "Expected 653 distinct impact cases")
    require(len(manifest["provenance_sha256"]) == audit["scheduled_subset"]
            ["provenance_files_verified"] == 1306, "Impact provenance count differs")
    horizons = {r["case_id"]: r for r in data["observed-horizons.json"]["cases"]}
    require(set(horizons) == {r["case_id"] for r in rows}, "Impact horizons differ")
    expected = {r["fault_class"]: set(r.get("expected_findings", [])) for r in scope["entries"]}
    family = {"v_tw_m01_frame_path", "v_tw_m01_frame_read",
              "v_tw_m01_result_publication", "w_tw_m01_provenance_missing"}
    grouped, transitions, family_cases = defaultdict(Counter), Counter(), Counter()
    for row, old in zip(rows, originals):
        require(row["recipe"] == old["recipe"] and row["trace_id"] == old["trace_id"],
                f"Impact recipe/capture changed: {row['case_id']}")
        require(all(row["validity"][key] is True for key in ["well_typed", "applicable", "activated"]),
                f"Invalid impact case: {row['case_id']}")
        finding, previous = row["specification_results"][0], old["specification_results"][0]
        require(finding["replay_completion"] == "complete"
                and finding["baseline_findings"] == previous["baseline_findings"],
                f"Impact replay/baseline changed: {row['case_id']}")
        credit = finding["expected_differential_findings"]
        require(bool(credit) and finding["attribution"]["kind"] == finding["outcome"] == "detected",
                f"Impact case not detected: {row['case_id']}")
        require(all(e["name"] in expected[row["fault_class"]]
                    and e["severity"] in scope["alarm_policy"]["counted_severities"] for e in credit),
                f"Impact detection credit differs: {row['case_id']}")
        new_names = {e["name"] for key in ["expected_differential_findings", "unexpected_differential_findings"]
                     for e in finding[key]} & family
        if row["fault_class"] == "MF-02-INF":
            require("v_tw_m01_frame_path" in {e["name"] for e in credit}, "Recovered credit missing")
        else:
            require(not new_names and credit == previous["expected_differential_findings"],
                    "Duplicate control acquired new credit")
        family_cases.update(new_names)
        h = horizons[row["case_id"]]["horizon"]
        require(h["covered"] is True and h["declared_seconds"] == 120 and h["observed_seconds"] >= 120,
                "Impact horizon incomplete")
        grouped[row["fault_class"]]["detected"] += 1
        transitions[f"{previous['attribution']['kind']} -> detected"] += 1
    require(dict(transitions) == audit["scheduled_transitions"]
            == {"detected -> detected": 124, "unexpected-miss -> detected": 529},
            "Impact transitions differ")
    require(dict(family_cases) == audit["scheduled_subset"]["new_differential_findings_by_case"]
            == {"v_tw_m01_frame_path": 529}, "Impact family attribution differs")
    for summary in data["summaries.json"]:
        name = summary["fault_class"]
        require(summary["detected_cases"] == summary["planned_cases"]
                == summary["valid_activated_completed_cases"] == allocation[name]
                and summary["excluded_cases"] == 0
                and dict(grouped[name]) == audit["scheduled_subset"]["by_fault_class"][name],
                f"Impact class summary differs: {name}")
    require(set(grouped) == set(allocation), "Impact class partition differs")
    classes = {name: {"fault_class": name, "scheduled": n, "detected": n, "missed": 0,
                      "subject": "revised"} for name, n in allocation.items()}
    return rows, scope, {"cases": 653, "recovered_misses": 529, "transitions": dict(transitions),
                     "classes": classes, "source_hashes": hashes,
                     "spec_sha256": manifest["model_sha256"],
                     "scope_sha256": manifest["property_scope_sha256"],
                     "checker_sha256": manifest["checker_sha256"],
                     "elapsed_seconds": data["status.json"]["completed_jobs"]["scheduled-new"],
                     "adapter_sha256": digest(Path(__file__).read_bytes()),
                     "interpretation": "653 impacted cases replayed; remaining scheduled case results are retained, not rerun."}
