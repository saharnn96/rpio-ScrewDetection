"""Verify retained campaign evidence and prepare counts and native chartgen data."""

from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path

from prepare_impact import prepare_impact


ROOT = Path(__file__).resolve().parent
STRATA = {"managed-condition": "Managed conditions",
          "managing-loop-fault": "Managing-loop faults",
          "closed-loop-failure": "Closed-loop failures"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def prepare():
    source = ROOT / "campaign"
    provenance = json.loads((source / "provenance.json").read_bytes())
    require(provenance["schema_version"] == "campaign-slide-sources/1", "Unknown source schema")
    data, hashes = {}, {}
    for name, identity in provenance["snapshots"].items():
        raw = (source / name).read_bytes()
        require(sha256(raw) == identity["snapshot_sha256"], f"Snapshot changed: {name}")
        content = gzip.decompress(raw) if name.endswith(".gz") else raw
        hashes[name] = sha256(content)
        require(hashes[name] == identity["source_sha256"], f"Source bytes changed: {name}")
        if name.endswith(".jsonl.gz"):
            data[name] = [json.loads(line) for line in content.splitlines()]
        elif name.endswith(".json"):
            data[name] = json.loads(content)

    audit, manifest = data["independent-audit.json"], data["run-manifest.json"]
    scope, schedule = data["current-properties-scope.json"], data["predeclared-schedule.json"]
    status, summaries = data["status.json"], data["summaries.json"]
    rows, horizons = data["cases.jsonl.gz"], data["observed-horizons.json"]["cases"]
    require(audit["passed"] is True, "Independent audit failed")
    require(manifest["schema_version"] == "completed-run/1", "Unknown campaign schema")
    require(hashes["run-manifest.json"] == audit["run_manifest_sha256"], "Audit/manifest mismatch")
    for name, key in [("cases.jsonl.gz", "records_sha256"), ("summaries.json", "summaries_sha256"),
                      ("current-properties-scope.json", "property_scope_sha256"),
                      ("observed-horizons.json", "observed_horizon_sha256")]:
        require(hashes[name] == manifest[key], f"Manifest mismatch: {name}")
    for key, manifest_key in [("scope_sha256", "property_scope_sha256"),
                              ("model_sha256", "model_sha256"), ("checker_sha256", "checker_sha256")]:
        require(audit[key] == manifest[manifest_key], f"Subject mismatch: {key}")
    require(scope["specifications"][0]["sha256"] == manifest["model_sha256"], "Spec/scope mismatch")
    require(scope["catalog"]["sha256"] == manifest["fault_catalog_sha256"], "Catalogue mismatch")
    require(schedule["baseline_raw_sha256"] == manifest["baseline_trace_sha256"], "Capture mismatch")
    require(manifest["runtime"] == "dataflow" and manifest["semantics"] == "typed-untimed",
            "Runtime changed")
    require(status["phase"] == "complete" and status["child_exit_code"] == 0
            and status["validation_passed"] is True, "Campaign not complete")

    planned = {row["case_id"]: row for row in schedule["variants"]}
    observed = {row["case_id"]: row for row in horizons}
    ids = {row["case_id"] for row in rows}
    require(len(rows) == len(ids) == len(planned) == len(schedule["variants"]) == 3000,
            "Expected 3,000 unique scheduled cases")
    require(ids == set(planned) == set(observed) and len(horizons) == len(observed),
            "Case/schedule/horizon IDs differ or repeat")
    require(audit["cases"] == audit["unique_mutant_hashes"] == 3000 and audit["captures"] == 1,
            "Audited population differs")
    require(audit["provenance_files_verified"] == len(manifest["provenance_sha256"]) == 6000,
            "Audited provenance count differs")
    require(audit["baseline_finding_timeline_variants"] == audit["baseline_provenance_variants"] == 1,
            "Baseline was not stable")
    expected = {row["fault_class"]: set(row.get("expected_findings", [])) for row in scope["entries"]}
    grouped, timelines, captures, counter_misses = defaultdict(Counter), set(), set(), []
    category_counts, class_strata = defaultdict(Counter), {}
    for row in rows:
        case_id, fault_class = row["case_id"], row["fault_class"]
        plan, horizon = planned[case_id], observed[case_id]
        require(all(row["validity"][key] is True for key in ["well_typed", "applicable", "activated"]),
                f"Invalid/inactive case: {case_id}")
        require(plan["fault_class"] == fault_class and plan["predicate_established"] is True,
                f"Schedule mismatch: {case_id}")
        steps = row["recipe"]["steps"]
        require(len(steps) == 1 and steps[0]["operator"] == plan["operator"]
                and steps[0]["target"]["index"] == plan["target_index"]
                and steps[0]["parameters"] == plan["parameters"], f"Mutation mismatch: {case_id}")
        require(row["recipe"]["baseline_sha256"] == manifest["baseline_trace_sha256"],
                f"Baseline mismatch: {case_id}")
        require(len(row["specification_results"]) == 1, f"Multiple subjects: {case_id}")
        finding = row["specification_results"][0]
        require(finding["specification"] == "screw_detection"
                and finding["reviewed_disposition"] == "must-detect"
                and finding["replay_completion"] == "complete", f"Incomplete replay: {case_id}")
        require(finding["baseline_disposition"] == "retained-with-findings", f"Baseline changed: {case_id}")
        timelines.add(json.dumps(finding["baseline_findings"], sort_keys=True))
        captures.add(row["trace_id"])
        attributed = finding["attribution"]["kind"]
        require(attributed in ["detected", "unexpected-miss"], f"Other outcome: {case_id}")
        credited = finding["expected_differential_findings"]
        require(all(event["name"] in expected[fault_class]
                    and event["severity"] in scope["alarm_policy"]["counted_severities"]
                    for event in credited),
                f"Unexpected detection credit: {case_id}")
        require(bool(credited) == (attributed == "detected"), f"Attribution mismatch: {case_id}")
        require(finding["outcome"] == ("detected" if credited else "not-detected"),
                f"Outcome mismatch: {case_id}")
        h = horizon["horizon"]
        require(h["covered"] is True and h["declared_seconds"] == schedule["horizon_seconds"] == 120
                and h["observed_seconds"] >= 120 and horizon["effect_tick"] == plan["expected_effect_tick"],
                f"Short/incorrect horizon: {case_id}")
        grouped[fault_class][attributed] += 1
        stratum = row["source_stratum"]
        require(stratum in STRATA, f"Unknown category: {case_id}")
        require(class_strata.setdefault(fault_class, stratum) == stratum,
                f"Class belongs to multiple categories: {fault_class}")
        category_counts[stratum][attributed] += 1
        if fault_class == "MF-14-V" and attributed == "unexpected-miss":
            counter_misses.append({"case_id": case_id, "record_index": plan["target_index"],
                                   "replacement": plan["parameters"]["value"]})

    require(len(timelines) == len(captures) == 1, "Baseline findings/capture changed")
    require(captures == {schedule["one_capture_id"]}, "Capture identity differs")
    require(len(grouped) == audit["fault_classes"] == len(summaries) == 18, "Class partition differs")
    totals = sum(grouped.values(), Counter())
    require(dict(totals) == audit["attributions"] == {"detected": 2468, "unexpected-miss": 532},
            "Outcome totals differ")
    require(sum(category_counts.values(), Counter()) == totals, "Category partition differs")
    categories = [{"stratum": key, "name": label, "scheduled": sum(category_counts[key].values()),
                   "detected": category_counts[key]["detected"],
                   "missed": category_counts[key]["unexpected-miss"]}
                  for key, label in STRATA.items()]
    classes = []
    for summary in summaries:
        name = summary["fault_class"]
        counts = grouped[name]
        n = sum(counts.values())
        require(n == schedule["allocation_by_fault_class"][name]
                == summary["planned_cases"] == summary["attempted_cases"]
                == summary["valid_activated_completed_cases"], f"Allocation differs: {name}")
        require(counts["detected"] == summary["detected_cases"]
                and counts["unexpected-miss"] == summary["attributions"]["unexpected_miss"]
                and summary["excluded_cases"] == 0, f"Summary differs: {name}")
        require(dict(counts) == audit["by_fault_class"][name], f"Audit differs: {name}")
        classes.append({"fault_class": name, "scheduled": n, "detected": counts["detected"],
                        "missed": counts["unexpected-miss"]})
    classes.sort(key=lambda row: row["fault_class"])
    require(sorted((row["record_index"], row["replacement"]) for row in counter_misses)
            == [(4, 1), (4, 2), (4, 3)], "Counter miss description changed")
    elapsed = (datetime.fromisoformat(status["completed_at"])
               - datetime.fromisoformat(status["started_at"])).total_seconds()
    require(round(elapsed) == 8846, "Measured campaign duration changed")
    class_counts = {row["fault_class"]: row for row in classes}
    example_bytes = (ROOT / "fault-example.json").read_bytes()
    example = json.loads(example_bytes)
    require(example["schema_version"] == "campaign-fault-example/1"
            and example["baseline_sha256"] == manifest["baseline_trace_sha256"],
            "Example/capture mismatch")
    example_case = next(row for row in rows if row["case_id"] == example["case_id"])
    example_plan = planned[example["case_id"]]
    start, publication = example["start_record"]["payload"], example["publication_record"]["payload"]
    require(example_case["fault_class"] == "MF-03-01"
            and example_plan["target_index"] == example["publication_record_index"] == 9
            and start["activation"] == publication["activation"]
            and start["step"]["$tag"] == "Start"
            and publication["step"]["payload"]["name"] == "observation_recorded",
            "Example boundaries do not match")
    request_time = Decimal(str(start["arrival"]["journal_time"]))
    publication_time = Decimal(str(publication["arrival"]["journal_time"]))
    delay = Decimal(str(example_plan["parameters"]["seconds"]))
    baseline_elapsed = publication_time - request_time
    mutant_elapsed = baseline_elapsed + delay
    budget = Decimal(str(example["budget_seconds"]))
    require(baseline_elapsed <= budget < mutant_elapsed and budget == Decimal("0.5"),
            "Example does not cross its budget")
    expected_event = next(event for event in example_case["specification_results"][0]
                          ["expected_differential_findings"] if event["name"] == "v_mf03_01_budget")
    require(expected_event["tick"] == example_plan["expected_effect_tick"]
            and Decimal(str(expected_event["observation_time"])) == publication_time + delay,
            "Example finding differs from the campaign")
    require(not any(event["name"] == "v_mf03_01_budget" for event in
                    example_case["specification_results"][0]["baseline_findings"]),
            "Example finding already occurs in the baseline")
    replayed_rows, current_scope, impact = prepare_impact(rows, manifest)
    replacements = {row["case_id"]: row for row in replayed_rows}
    require(len(replacements) == impact["cases"] and set(replacements) <= ids,
            "Reconciled replay IDs differ")
    current_expected = {entry["fault_class"]: set(entry.get("expected_findings", []))
                        for entry in current_scope["entries"]}
    current_rows = [replacements.get(row["case_id"], row) for row in rows]
    current_grouped, current_categories = defaultdict(Counter), defaultdict(Counter)
    for row in current_rows:
        result = row["specification_results"][0]
        kind = result["attribution"]["kind"]
        require(all(event["name"] in current_expected[row["fault_class"]]
                    and event["severity"] in current_scope["alarm_policy"]["counted_severities"]
                    for event in result["expected_differential_findings"]),
                f"Reconciled credit is outside the current scope: {row['case_id']}")
        current_grouped[row["fault_class"]][kind] += 1
        current_categories[class_strata[row["fault_class"]]][kind] += 1
    current_totals = sum(current_grouped.values(), Counter())
    require(dict(current_totals) == {"detected": 2997, "unexpected-miss": 3},
            "Reconciled outcome totals differ")
    require(sum(current_categories.values(), Counter()) == current_totals,
            "Reconciled category partition differs")
    classes = [{"fault_class": name, "scheduled": sum(counts.values()),
                "detected": counts["detected"], "missed": counts["unexpected-miss"],
                "evidence_basis": "replayed" if name in impact["classes"] else "retained"}
               for name, counts in sorted(current_grouped.items())]
    categories = [{"stratum": key, "name": label,
                   "scheduled": sum(current_categories[key].values()),
                   "detected": current_categories[key]["detected"],
                   "missed": current_categories[key]["unexpected-miss"]}
                  for key, label in STRATA.items()]
    class_counts = {row["fault_class"]: row for row in classes}
    values = {"CampaignCases": "3,000", "CampaignDetected": f"{current_totals['detected']:,}",
              "CampaignMissed": current_totals["unexpected-miss"],
              "CampaignReplayed": impact["cases"], "CampaignRetained": f"{len(rows) - impact['cases']:,}",
              "CampaignFrameDetected": class_counts["MF-02-INF"]["detected"],
              "CampaignFrameCases": class_counts["MF-02-INF"]["scheduled"],
              "CampaignClasses": len(classes),
              "CampaignAggregateDetected": class_counts["MF-13-V"]["detected"],
              "CampaignCounterDetected": class_counts["MF-14-V"]["detected"],
              "CampaignCounterCases": class_counts["MF-14-V"]["scheduled"]}
    values.update({"ExampleBudgetSeconds": str(budget), "ExampleInjectedSeconds": str(delay),
                   "ExampleBaselineSeconds": str(baseline_elapsed),
                   "ExampleMutantSeconds": str(mutant_elapsed),
                   "ExampleFindingTick": expected_event["tick"]})
    (ROOT / "campaign-results.tex").write_text(
        "% Generated from reconciled campaign evidence; do not edit.\n"
        + "% Run manifest SHA-256: " + hashes["run-manifest.json"] + "\n"
        + "".join(f"\\newcommand{{\\{key}}}{{{value}}}\n" for key, value in values.items()))
    figures = ROOT / "figures"
    charts = [("campaign-categories", categories, 3000, 500)] + [
        (f"campaign-classes-{part}", subset, 700, 100)
        for part, subset in enumerate([classes[:9], classes[9:]], 1)]
    for identifier, subset, maximum, step in charts:
        is_category = identifier == "campaign-categories"
        labels = [(f"{r['name']} ({r['detected']:,}/{r['scheduled']:,})" if r["scheduled"]
                   else f"{r['name']} (not sampled)") if is_category
                  else f"{r['fault_class']} ({r['detected']}/{r['scheduled']})" for r in subset]
        chart = {"chartspec": 1, "id": identifier, "purpose": "analysis",
                 "facts": {"message": "compare_totals"},
                 "title": {"text": "Campaign outcomes by category" if is_category
                           else "Campaign outcomes by fault class"},
                 "data": {"x": {"kind": "nominal", "values": labels},
                          "measure": {"name": "count", "kind": "count", "zero": "meaningful",
                                      "unit": {"noun": "scheduled mutations"}},
                          "series": [{"id": key, "name": label, "values": [r[key] for r in subset]}
                                     for key, label in [("detected", "Detected"), ("missed", "Missed")]],
                          "parts": {"meaningful_total": True, "all_parts": True, "overlap": False}},
                 "scale": {"min": 0, "max": maximum, "step": step},
                 "chart": {"type": "stacked_bar", "orientation": "horizontal", "sort": "given",
                           "value_labels": "off"}}
        (figures / f"{identifier}.spec.json").write_text(json.dumps(chart, indent=2) + "\n")
    projection = {"schema_version": "campaign-slide-results/2", "cases": len(current_rows),
                  "evidence_basis": {"kind": "reconciled-case-ledger", "replayed_cases": len(replacements),
                                     "retained_cases": len(rows) - len(replacements),
                                     "complete_current_spec_rerun": False,
                                     "rule": "Replace matching case IDs with audited replay results; retain every other case once."},
                  "targeted_replay": impact,
                  "classes": classes, "categories": categories, "attributions": dict(current_totals), "captures": 1,
                  "counter_misses": counter_misses, "retained_source_elapsed_seconds_including_preflight": elapsed,
                  "fault_example_sha256": sha256(example_bytes), "fault_example_case": example["case_id"],
                  "source_hashes": hashes, "spec_sha256": impact["spec_sha256"],
                  "retained_results_spec_sha256": manifest["model_sha256"],
                  "checker_sha256": manifest["checker_sha256"], "scope_sha256": impact["scope_sha256"],
                  "retained_results_scope_sha256": manifest["property_scope_sha256"],
                  "adapter_sha256": sha256(Path(__file__).read_bytes()),
                  "chart_sha256": {f"{identifier}.spec.json": sha256(
                      (figures / f"{identifier}.spec.json").read_bytes()) for identifier, _, _, _ in charts},
                  "renderer_provenance_sha256": sha256((figures / "figure-provenance.json").read_bytes()),
                  "stage": "prepared-for-native-lua-rendering"}
    (figures / "campaign-provenance.json").write_text(json.dumps(projection, indent=2) + "\n")
    print("Reconciled 3,000 cases / 18 classes: 2,997 detected, 3 unexpected misses; 653 replayed, 2,347 retained.")


if __name__ == "__main__":
    prepare()
