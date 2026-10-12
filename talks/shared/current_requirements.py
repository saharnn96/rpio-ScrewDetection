"""Current application and consistency descriptions shared by owner decks."""

import json
import re

FINDINGS = {
    "v_tw_c01_deadline": "response_late",
    "v_tw_i02_window": "bad_window",
    "v_tw_m02_uncertainty": "bad_uncertainty",
    "w_tw_k02_coherence": "observation_warning",
    "w_tw_m05_lighting": "lighting_warning",
    "v_tw_i02_anomaly": "bad_anomaly",
    "v_tw_c01_protocol": "protocol_bad",
    "v_tw_i03_proposal": "bad_proposal",
    "v_tw_i05_gate": "bad_gate",
    "v_tw_i04_best_available": "not_better",
    "v_tw_i05_budget": "retry_budget",
    "v_tw_i06_effect": "bad_effect",
    "v_tw_i07_reset": "bad_reset",
    "v_tw_c02_unresolved_degradation": "unresolved_degradation",
    "w_tw_c03_third_swap": "stability_warning",
    "w_tw_c03_ping_pong": "stability_warning",
    "v_tw_i01_fabricated_observation": "fabricated_observation",
    "v_tw_m01_association": "bad_association",
    "v_tw_m03_model_used": "wrong_model",
    "w_tw_m02_missing": "missing_entropy",
    "v_tw_m02_evidence_starvation": "evidence_starvation",
    "v_tw_i03_same_evidence_reproposal": "repeated_proposal",
    "v_tw_i04_acceptance": "bad_validation_evidence",
    "v_tw_c02_bounded_abort": "bounded_abort",
    "w_tw_k04_clock": "observation_warning",
    "observation_warning": "observation_warning",
}

CONSISTENCY = [
    ("Read Freshness", "Select the latest earlier commit for the key."),
    ("Consistent Read Selection", "Selected versions have overlapping validity intervals in one callback read-only region. Own Writes separate regions."),
    ("Monotonic Reads", "A reader does not regress to an older version or from presence to absence; readers are partitioned by epoch, loop, producer and key."),
    ("Causal Evidence Continuity", "Declared handoff evidence agrees with the exact publication that triggered the consumer."),
    ("Write Ownership", "Actual commits obey the declared role, producer and key policy, including the separate startup policy."),
    ("Declared Reads", "Every Read attempt uses an allowed key, including a Read returning no value."),
    ("Unrefreshed Update Base", "A declared read-modify-write commit does not follow an intervening version that displaced its last observed base. An own Write refreshes the base."),
    ("At-Most-Once Consumption", "A publication is not consumed repeatedly at its declared single-consumer boundary."),
    ("Observation Integrity", "Retained records, callback lifecycle and local acquisitions and citations form a consistent history."),
    ("Committed-Version Provenance", "An acquired or cited tuple matches an earlier actual commit in reference, key, typed value and writer."),
]


def application_frames(here, frame, fields):
    properties = json.loads((here / "properties.json").read_text())
    for prop in properties:
        prop["findings"] = list(dict.fromkeys(FINDINGS[f] for f in prop["findings"]))
        if prop["id"] == "TW-C01":
            prop["qualification"] = "Pending waits are keyed by their causal owners. EOF supplies no completion evidence."
        elif prop["id"] == "TW-I06":
            prop["current"] = "The accepted plan version must equal the plan Execute acquired. Requested, observed-effect and active detector IDs agree, with a positive acknowledgement."
        elif prop["id"] == "TW-C02":
            prop["current"] = "After deployment, count ten fresh valid adaptive samples from that detector, using original acquisition positions. A coherent full window above 0.35 reports unresolved degradation."
            prop["qualification"] = "A second applied swap replaces the pending assessment. An outer pre-swap Analysis does not supply a fresh post-swap sample."
        elif prop["id"] == "TW-C03":
            prop["current"] = "The third applied swap within 600 seconds reports stability_warning. The earlier separate ping-pong and third-swap warnings are consolidated."
    content = "\\section{The Full Property Set}\n"
    content += frame("Application Requirements and Findings", fields([
        ("Requirements", "TW identifiers name application requirements; findings use the current root's output names."),
        ("Checks", "Domain values, exact acquired evidence, causal responses, deadlines, recovery and retained state."),
        ("Consistency", "C1–C10 are the consistency requirements evaluated by the ablation study."),
    ]), label="properties")
    for prop in properties:
        content += frame(prop["id"] + ": " + prop["title"], fields([
            ("Requirement", prop["requirement"]),
            ("Implemented check", prop["current"]),
            ("Findings", "; ".join("`" + f + "`" for f in prop["findings"])),
        ]), note=prop["qualification"])
        if prop["id"] == "TW-I06":
            content += "\\input{property-example-frames.tex}\n"
    content += frame("Responsibility Deadlines", fields([
        ("Matching", "Each response closes the wait opened by its activation or exact causal publication."),
        ("Budgets", "MF-03-01–10: 500 ms, 500 ms, 100 ms, 200 ms, 200 ms, 5 s, 100 ms, 200 ms, 200 ms and 200 ms."),
        ("Finding", "`responsibility_late` combines the ten responsibility checks. Acceptance and retry budgets are selected when the verdict is known."),
    ]), note="Budgets remain provisional owner-validation values. Pending silence and later completed intervals are distinct observations.")
    content += frame("Observation and Finding Summaries", fields([
        ("Observation", "`journal_invalid` and `startup_incomplete` report the observation premises; `pending_checks` counts open waits."),
        ("Recovery", "`recovery_pending` records an assessment still collecting post-deployment evidence."),
        ("Verdicts", "`safety_violation`, `conformance_violation`, `violation` and `warning` group the findings."),
        ("History", "`ever_violation` and `ever_warning` retain whether a finding has occurred."),
    ]))
    authored = {f for p in properties for f in p["findings"]}
    expected = authored | {"responsibility_late", "startup_incomplete", "journal_invalid", "recovery_pending",
                           "safety_violation", "conformance_violation", "violation", "warning", "ever_violation", "ever_warning"}
    actual = set(re.findall(r"^out ([a-z_]+): Bool", (here / "sources/screw_detection.dsrv").read_text(), re.M))
    assert expected == actual, ("application output coverage", actual - expected, expected - actual)
    return content, properties, actual


def consistency_frames(here, frame, fields):
    content = frame("Consistency Requirements", fields([
        ("Evidence", "Versioned reads and commits, callback attribution and exact causal publications."),
        ("Labels", "C1–C10 identify the same requirements throughout this presentation and the ablation results."),
    ]), label="consistency")
    for i, (title, requirement) in enumerate(CONSISTENCY, 1):
        content += frame(f"C{i}: {title}", fields([
            ("Requirement", requirement),
            ("Finding", f"`p{i}_violation`"),
        ]), note=f"The paired consistency monitor also reports p{i}_status: evaluated, not observable or invalid premise. Native source rejections remain separate.")
    policy = json.loads((here / "sources/campaign-policy.json").read_text())
    for roles in (("Monitor", "Analysis", "Plan"), ("Legitimate", "Execute")):
        rows = []
        for role in roles:
            for kind in ("reads", "writes"):
                values = ", ".join("`" + k + "`" for k in policy[kind].get(role, [])) or "None"
                rows.append((role + " " + kind, values))
        content += frame("Declared Knowledge Access", fields(rows, 10))
    content += frame("Case-Study Decisions to Confirm", fields([
        ("Scenarios", "SC-04, SC-05, SC-06 and SC-09 need revision or confirmation."),
        ("Policy", "Confirm detector choices, uncertainty window, retry evidence, response budgets and recovery criteria."),
    ]), label="owner-decisions")
    content += "\\thanksslide\n"
    actual = set(re.findall(r"^out (p\d+_violation): Bool", (here / "sources/consistency.dsrv").read_text(), re.M))
    assert actual == {f"p{i}_violation" for i in range(1, 11)}
    return content, actual
