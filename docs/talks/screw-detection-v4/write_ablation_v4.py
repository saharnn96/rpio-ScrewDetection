"""Verify frozen schema-4 evidence and derive presentation counts and charts."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIEWS = ("F", "-W", "-C", "-I", "-W-I-C", "-R", "-steps",
         "-W-I-C-R", "-W-steps", "-W-I-C-steps", "-W-I")
NAMES = ("Read freshness", "Consistent read selection", "Monotonic reads",
         "Causal evidence continuity", "Write ownership", "Declared reads",
         "Unrefreshed update base", "At-most-once consumption",
         "Observation integrity", "Committed-version provenance")


def view_label(view):
    return view.replace("-steps", "-S")


def main():
    evidence = HERE / "ablation-v4"
    provenance = json.loads((evidence / "provenance.json").read_text())
    for name, expected in provenance["files"].items():
        if hashlib.sha256((evidence / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Frozen ablation evidence changed: {name}")
    data = json.loads((evidence / "report/results.json").read_text())
    audit = json.loads((evidence / "report/completion-audit.json").read_text())
    if data["manifest_sha256"] != provenance["manifest_sha256"]:
        raise ValueError("Ablation summary uses a different population")
    if (audit["manifest_sha256"] != data["manifest_sha256"]
            or audit["cases"] != data["cases"]
            or audit["pairs"] != data["projected_pairs"]
            or not audit["sources_verified"]
            or not audit["all_generation_attempts_resolved"]):
        raise ValueError("Ablation completion audit does not verify the summary")
    counts = data["classifications"]
    faults = sum(v for k, v in counts.items() if k.endswith("/fault"))
    controls = sum(v for k, v in counts.items() if k.endswith("/valid-control"))
    rejected = sum(v for k, v in counts.items() if k.endswith("/source-rejection"))
    if faults + controls + rejected != data["cases"]:
        raise ValueError("Ablation origin counts do not partition the frozen cases")
    if data["projected_pairs"] != (faults + controls) * len(VIEWS):
        raise ValueError("Every admitted case must have every projected replay")
    for analysis in ("overall_p1_p10", "overall_p1_p9"):
        for view in VIEWS:
            row = data[analysis][view]
            if row["faults"] != faults or row["controls"] != controls:
                raise ValueError("Projection changed an admitted denominator")
            if row["retained"] + row["lost"] != row["full_alarms"]:
                raise ValueError("Paired alarm counts disagree")

    def pct(numerator, denominator):
        return 100 * numerator / denominator

    macros = {
        "VFourCases": f"{data['cases']:,}",
        "VFourPairs": f"{data['projected_pairs']:,}",
        "VFourFaults": f"{faults:,}",
        "VFourControls": f"{controls:,}",
        "VFourRejected": f"{rejected:,}",
        "VFourAdditional": f"{data['incremental_p10']['full_p10_additional']:,}",
    }
    macros["VFourOriginRows"] = "\n".join(
        f"{label} & {counts.get(origin+'/fault', 0):,} & "
        f"{counts.get(origin+'/valid-control', 0):,} & "
        f"{counts.get(origin+'/source-rejection', 0):,} \\\\"
        for origin, label in (("application-execution", "Application execution"),
                              ("api-execution", "Intact API programs"),
                              ("capture-defect", "Edited captures")))
    macros["VFourComparisonRows"] = "\n".join(
        f"\\texttt{{{view_label(view)}}} & {data['overall_p1_p10'][view]['detected']:,}/{faults:,} & "
        f"{data['overall_p1_p9'][view]['detected']:,}/{faults:,} & "
        f"{data['overall_p1_p9'][view]['retained']:,}/{data['overall_p1_p9'][view]['full_alarms']:,} \\\\"
        for view in ("F", "-W", "-C", "-I", "-R", "-steps", "-W-I-C-steps"))
    macros["VFourValueRows"] = "\n".join(
        f"{label} & {rows['F']['faults']:,} & {rows['F']['detected']:,} & {rows['-I']['detected']:,} \\\\"
        for label, rows in (("Equal values", data["breakdowns"]["equal"]["True"]),
                            ("Different values", data["breakdowns"]["equal"]["False"])))
    (HERE / "ablation-v4-results.tex").write_text(
        "% Generated from verified full-trial-002 evidence.\n" +
        "".join(f"\\newcommand{{\\{name}}}{{{value}}}\n" for name, value in macros.items()))

    # All-origin point estimates. Bootstrap intervals in the full report apply
    # only to scenario-linked cases, so they are not attached to these bars.
    chart = {
        "chartspec": 1, "id": "ablation-v4-diagnosability", "purpose": "analysis",
        "data": {
            "x": {"kind": "nominal", "values": list(VIEWS),
                  "names": {v: f"{view_label(v)} ({data['overall_p1_p10'][v]['detected']:,})" for v in VIEWS}},
            "measure": {"name": "Independently witnessed faults detected", "kind": "percent",
                        "zero": "meaningful", "min": 0, "max": 100,
                        "unit": {"suffix": "%", "noun": "of independently witnessed faults"}},
            "series": [{"id": "detected", "name": "C1–C10",
                        "values": [pct(data["overall_p1_p10"][v]["detected"], faults) for v in VIEWS]}]},
        "chart": {"type": "bar", "orientation": "horizontal", "sort": "given", "value_labels": "off"}}
    (HERE / "figures/ablation-v4-diagnosability.spec.json").write_text(json.dumps(chart, indent=2) + "\n")
    heatmap = {
        "chartspec": 1, "id": "ablation-v4-capability", "purpose": "analysis",
        "data": {
            "x": {"kind": "nominal", "values": list(VIEWS[1:]),
                  "names": dict(zip(VIEWS[1:], ("-W", "-C", "-I", "-WIC", "-R", "-S", "-WICR", "-WS", "-WICS", "-WI")))},
            "measure": {"name": "Witnessed property faults detected", "kind": "percent", "precision": 1,
                        "zero": "meaningful", "min": 0, "max": 100,
                        "unit": {"suffix": "%", "noun": "of independently witnessed property faults"}},
            "series": [{"id": f"p{i}", "name": {"latex": f"\\prop{{C{i}}} {name} ({data['targeted'][f'p{i}']['F']['faults']:,})",
                                 "alternative": f"C{i} {name} ({data['targeted'][f'p{i}']['F']['faults']:,})"},
                        "values": [pct(data["targeted"][f"p{i}"][v]["detected"],
                                       data["targeted"][f"p{i}"][v]["faults"]) for v in VIEWS[1:]]}
                       for i, name in enumerate(NAMES, 1)]},
        "chart": {"type": "heatmap", "classing": "linear", "sort": "given", "value_labels": "on"}}
    (HERE / "figures/ablation-v4-capability.spec.json").write_text(json.dumps(heatmap, indent=2) + "\n")
    print(f"RQ3: {data['cases']:,} cases, {data['projected_pairs']:,} paired replays verified")


if __name__ == "__main__":
    main()
