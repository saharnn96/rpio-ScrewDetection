#!/usr/bin/env python3
"""Generate complete owner-review tables from the retained source snapshot.

No remote repositories, chart renderer or experiment reruns are needed to build.
Markdown table cells are preserved, transposed where needed for projection.
"""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "sources"


def plain(s):
    s = re.sub(r"\bCORE\b", "managed system", s)
    substitutions = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%",
                     "$": r"\$", "#": r"\#", "_": r"\_\allowbreak{}",
                     "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
                     "^": r"\textasciicircum{}", "θ": r"\(\theta\)",
                     "ε": r"\(\varepsilon\)", "≥": r"\(\geq\)",
                     "≤": r"\(\leq\)", "→": r"\(\rightarrow\)",
                     "×": r"\(\times\)", "⟺": r"\(\Leftrightarrow\)",
                     "−": r"\(-\)"}
    return "".join(substitutions.get(c, c) for c in s)


def tex(s):
    s = s.replace(r"\|", "|")
    return "".join(r"\texttt{" + plain(p[1:-1]) + "}" if p.startswith("`")
                   else r"\textbf{" + tex(p[2:-2]) + "}" if p.startswith("**")
                   else plain(p)
                   for p in re.split(r"(`[^`]+`|\*\*.+?\*\*)", s))


def tables(path):
    result, current = [], []
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if line.strip().startswith("|"):
            cells = [s.strip() for s in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if not all(re.fullmatch(r"[:\- ]+", c) for c in cells):
                current.append((number, cells))
        elif current:
            result.append(current)
            current = []
    if current:
        result.append(current)
    return result


def table_by_header(all_tables, first):
    matches = [t for t in all_tables if t[0][1][0] == first]
    assert len(matches) == 1, (first, len(matches))
    return matches[0]


def frame(title, body, source="", label=None, note="", size="small"):
    options = "t" + (",label=" + label if label else "")
    display_title = tex(title)
    if title.startswith(("SC-04", "SC-05", "SC-06", "SC-09")):
        display_title = r"\textcolor{orange!65!black}{" + display_title + r" $^\dagger$}"
        body += r"\par\smallskip\footnotesize $^\dagger$ Revision or confirmation pending."
    content = [rf"\begin{{frame}}[{options}]{{{display_title}}}", rf"\{size}", body]
    if source:
        content.append(r"\evidence{" + tex(source) + r"\hfill\hyperlink{overview}{Overview}}")
    if note:
        content.append(r"\note{" + tex(note) + "}")
    content.append(r"\end{frame}")
    return "\n".join(content) + "\n\n"


def fields(rows, font=10.5):
    body = [rf"{{\normalfont\robosapiensbook\fontsize{{{font}}}{{{font+2}}}\selectfont",
            r"\renewcommand{\arraystretch}{1.18}",
            r"\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}p{.18\textwidth}>{\raggedright\arraybackslash}X@{}}",
            r"\toprule"]
    for index, (key, value) in enumerate(rows):
        body.append(r"\textbf{" + tex(key) + "} & " + tex(value) + r" \\")
        if index != len(rows)-1:
            body.append(r"\midrule")
    body.extend([r"\bottomrule", r"\end{tabularx}}"])
    return "\n".join(body)


def source_line(number):
    return f"Source: SHARD elicitation worksheet, line {number}."


def run():
    provenance = json.loads((HERE / "source-provenance.json").read_text())
    for entry in provenance["sources"]:
        path = HERE / entry["snapshot"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"], path
    worksheet = SOURCE / "shard-maplek-elicitation-draft.md"
    all_tables = tables(worksheet)
    scenarios = next(t[1:] for t in all_tables if t[0][1] == ["ID", "Role", "Provenance mode", "Execution status", "Intended architecture outcome"])
    steps = table_by_header(all_tables, "Step")[1:]
    sequences = table_by_header(all_tables, "Scenario")[1:]
    services = next(
        t[1:] for t in all_tables if t[0][1] == ["ID", "Provider → consumer", "Responsibility / observable contract"])
    shard = table_by_header(all_tables, "Service")[1:]
    na = next(t[1:] for t in all_tables if t[0][1][0:2] == ["ID", "Occurrence / guideword scope"])
    conditions = table_by_header(all_tables, "ID / class")[1:]
    families = table_by_header(all_tables, "Family / responsibility")[1:]
    outcomes = table_by_header(all_tables, "Family / leaf")[1:]
    budgets = table_by_header(all_tables, "Leaf")[1:]
    assert (len(scenarios), len(shard), len(na), len(conditions), len(families), len(outcomes), len(budgets)) == (10, 13, 10, 3, 15, 7, 10)
    assert all(len(row) == 6 for _, row in shard)
    service_map = {row[0]: row for _, row in services}
    sequence_map = {row[0]: row[1] for _, row in sequences}
    sections = {}
    s = frame("Case-Study Owner Discussion", fields([
        ("Scenarios", "All ten scenario IDs, including the SC-08 and SC-09 branches, their activity paths and feasibility status."),
        ("SHARD", "All five guidewords for SV-01–SV-10 and KSV-01–KSV-03, including the explicit N/A cells and occurrence exclusions."),
        ("Properties", "The full current application and consistency property sets, with a worked detector-swap example."),
        ("Review", "Confirm responsibilities, task routing, candidate/retry policy, evidence adequacy, service budgets and recovery/stability criteria.")
    ]), label="meeting-map")
    s = s.replace(r"\textbf{Scenarios}", r"\textbf{\hyperlink{scenarios}{Scenarios}}")
    s = s.replace(r"\textbf{SHARD}", r"\textbf{\hyperlink{shard}{SHARD}}")
    s = s.replace(r"\textbf{Properties}", r"\textbf{\hyperlink{properties}{Properties}}")
    s = s.replace(r"\textbf{Review}", r"\textbf{\hyperlink{owner-decisions}{Review}}")
    s = s.replace(r"\end{frame}", r"\evidence{\hyperlink{outcomes}{Managed conditions and outcomes}\hfill\hyperlink{budgets}{Service budgets}\hfill\hyperlink{consistency}{Consistency}\hfill\hyperlink{leaf-definitions}{Full leaf definitions}}" + "\n" + r"\end{frame}", 1)
    s += r"\section{Scenarios and SHARD Analysis}" + "\n"
    s += frame("Catalogue Scope and Parameters", fields([
        ("Parameters", "W = 10 uncertainty samples; threshold θ = 0.35; retry budget R = 3; approved detector IDs {1, 2}. Record the effective configuration for each run."),
        ("Populations", "Managed conditions (3 leaves), managing-loop faults (60 leaves), and closed-loop outcome failures (7 leaves) have separate attribution and counts."),
        ("Assumptions", "Admitted serial requests; one active episode. Missing requester work activates no obligation. Unsupported overlap/duplication is an assumption violation."),
        ("Evidence", "Software observations and local effect acknowledgements. A lost observation is not proof of a missing service. An insufficient trace leaves assessment incomplete.")
    ]), "Source: SHARD worksheet, scope, repository grounding and revision counts.")
    s += frame("Scenario Bounds and Execution Status", fields([
        ("Provenance", "Environment-controlled varies supplied conditions. Deterministic-refined fixes an architectural branch. Response-controlled scripts managed responses to expose a branch."),
        ("Feasibility", "CapturableNow means existing runtime paths are available; RequiresControlledFixture needs qualified scripted behaviour. Neither label claims that a capture was performed."),
        ("Bounds", "Default: fresh session, serial requests, at most 4W cycles, two episodes and R+1 attempts per episode. SC-08c explicitly extends to 6W cycles and three episodes."),
        ("Stopping", "Declare each case's stopping point, maximum wall time and required post-action observation. Reaching a harness cap does not establish failure.")
    ]), "Source: SHARD worksheet, Bounded scenarios.", label="scenarios")
    for start, title in ((0, "Sensing and Application Delivery"), (4, "Admission, Proposal and Decision"), (8, "Effect, Closure and Follow-up")):
        rows = [(row[0], row[1]) for _, row in steps[start:start+4]]
        s += frame("Activity Steps: " + title, fields(rows), source_line(steps[start][0]))
    names = ["Healthy Adaptive Cycles", "Non-Adaptive Task", "Successful Adaptation", "Rejection Followed by Acceptance", "Missing Uncertainty", "Invalid Uncertainty", "Illumination Excursion", "Degradation and Oscillation", "Unsuccessful Termination", "Causal Replay or Duplicate"]
    for (number, row), name in zip(scenarios, names):
        ident, role, mode, status, intent = row
        paths = [(k, v) for k, v in sequence_map.items() if k.startswith(ident)]
        s += frame(ident + ": " + name, fields([
            ("Role", role), ("Provenance", mode + "; " + status),
            ("Intended outcome", intent),
            ("Activity path", "\n".join(k + ": " + v for k, v in paths))
        ], 10 if ident in ("SC-08", "SC-09") else 10.5), source_line(number))
    s += frame("SHARD: Service-Deviation Analysis", fields([
        ("Method", "Software Hazard Analysis and Resolution in Design: a HAZOP-style analysis of software information and control flows."),
        ("Starting point", "Describe a service's intended behaviour: provider, consumer, activation, prerequisites, delivered value and completion evidence."),
        ("Analysis", "Apply guidewords to suggest deviations; investigate their possible causes and downstream effects, then identify detection, protection or design changes."),
        ("This case", "Use the MAPLE-K workflow to identify responsible services. The worksheet links deviations to MF leaves; separate analyses describe managed conditions and closed-loop outcomes.")
    ]), "Fenelon et al., Towards Integrated Safety Analysis and Design (1994); local SHARD worksheet.")
    s += frame("SHARD Guidewords: Provision, Timing and Value", fields([
        ("Omission", "An owed service or result is absent. Example: Monitor never publishes the admitted observation."),
        ("Commission", "A service occurs when it is not owed, or an extra instance occurs. Example: two detector calls serve one request."),
        ("Early", "A service precedes its permitted time or prerequisites. Example: a swap occurs before permission."),
        ("Late", "A service exceeds its time allowance or uses obsolete evidence. Example: an observation arrives after its budget."),
        ("Value", "The content or selected value is incorrect. Example: the observed detector differs from the authorized detector.")
    ], 10.5), "Local five-column worksheet groups coarse and subtle incorrect values under Value; SHARD literature distinguishes both.")
    s += "\\input{workflow-sequence-frames.tex}\n"
    s += frame("SHARD Worksheet Reading Rules", fields([
        ("Guidewords", "Omission, Commission, Early, Late and Value. Partial omission, duplicate action, wrong association and stale delivery are variants of these guidewords."),
        ("Timing", "TB = engineering-budget delay. TC = causal order or staleness; TC needs no millisecond deadline. The engineering budgets remain simulation starting values pending partner validation."),
        ("Unit", "13 responsibilities × 5 guidewords = 65 assessments: 62 populated cells and 3 storage-Late N/A cells. They are not 65 independent faults per scenario."),
        ("Occurrence", "Each applicable activity occurrence inherits its responsibility row. Branch-specific exclusions override inheritance; the next slides reproduce every cell.")
    ]), "Source: SHARD worksheet, SHARD worksheet section.", label="shard")
    for number, row in shard:
        ident, *cells = row
        contract = service_map[ident]
        body = fields([("Responsibility", contract[1] + ": " + contract[2])], 10)
        guidewords = ["Omission", "Commission", "Early", "Late", "Value"]
        if ident.startswith("KSV-"):
            guidewords[3] = "Late (NA-" + ident[-2:] + ")"
        body += "\n\\par\\medskip\n" + fields(list(zip(guidewords, cells)), 10)
        s += frame("SHARD: " + ident, body, source_line(number))
    boundary = service_map["BSV-01"]
    s += frame("BSV-01: External Request Boundary", fields([
        ("Contract", boundary[1] + ": " + boundary[2]),
        ("No request", "No obligation is activated; requester omission is not a managing-loop fault."),
        ("Unsupported input", "Malformed/unsupported value or overlapping/duplicate requests violate the boundary assumptions. Late external requests are workload variation."),
        ("Admitted input", "Mishandling an admitted input is primary at its first responsible service. Do not assign responsibility to SV-01 before admission.")
    ]), "Source: SHARD worksheet, Observable services and external deviations.")
    for start in (0, 4, 8):
        rows = [(row[0], row[1] + ": " + row[2]) for _, row in na[start:start+4]]
        s += frame("Occurrence Applicability: " + " / ".join(row[0] for _, row in na[start:start+4]), fields(rows, 10), source_line(na[start][0]))
    s += frame("Primary Attribution and Confirmed Omission", fields([
        ("Boundary", "Correct input plus incorrect output locates the earliest observable responsibility. Bad retained writes use MF-13/14/15; correct retained state misused by a consumer uses the consumer's leaf."),
        ("Omission", "The owning execution ends without its owed delivery: confirmed omission. If still open when its budget expires and observation reaches beyond it: TB delay, whether or not delivery follows."),
        ("Association", "Wrong association is T or MF-02, not an additional Value leaf. Record independent deviations separately; propagation alone creates no new statistical unit."),
        ("Unknown cause", "If evidence cannot distinguish causes, keep one observable boundary leaf, causal-source unknown and alternative IDs; do not count all alternatives.")
    ]), "Source: SHARD worksheet, ManagingLoopFault population.")
    s += "\\input{workflow-example-frames.tex}\n"
    s += frame("Managed Conditions and Closed-Loop Outcomes", fields([
        ("Managed condition", "A challenge supplied to the managed system does not presume a managing-loop fault. Invalid uncertainty is one managed-condition leaf; its retention and propagation do not create an assumed containment fault."),
        ("Closed loop", "A correctly executed protocol can still fail to recover. Record an originating MF fault and resulting CF outcome in their own strata."),
        ("Environment", "MC-03 is retired from the primary population. SC-07 remains the illumination dimension; environmental restoration is not a detector-swap result."),
        ("Provenance", "A = architecture/code; S = SHARD cell; M = settled managed condition; O = outcome analysis. I1/I2/I3 describe assurance impact and are unweighted; physical severity is unassessed.")
    ]), "Source: SHARD worksheet, candidate semantic classes.", label="outcomes")
    for number, row in conditions:
        title, lifecycle, variants, provenance_text = row
        s += frame(title, fields([("Lifecycle", lifecycle), ("Variants", variants), ("Derivation", provenance_text)]), source_line(number))
    for number, row in outcomes:
        title, activation, variants, provenance_text = row
        title = re.sub(r"^CF-01 Recovery / |^CF-02 Instability / ", "", title).replace("**", "")
        s += frame(title, fields([("Outcome", activation), ("Variants", variants), ("Derivation", provenance_text)], 10.5), source_line(number))
    s += frame("Post-Action Recovery and Stability Criteria", fields([
        ("Observation", "Next W adaptive cycles after plan_executed. a_pre is the mean that triggered admission; a_post is the mean of valid samples in that window. Fewer than W valid samples leaves the comparison incomplete."),
        ("Recovered", "a_post ≤ θ. No closed-loop recovery-failure leaf applies."),
        ("Partial", "a_post > θ and a_post ≤ a_pre − ε."),
        ("Ineffective", "a_post > θ and |a_post − a_pre| < ε."),
        ("Regressing", "a_post ≥ a_pre + ε."),
        ("Stability", "At most two deployments in any sliding window of 3W adaptive cycles. A justified reversal within this budget is not a separate failure.")
    ], 10), "Source: SHARD worksheet, outcome classification. Pilot values θ = 0.35, ε = 0.05; partner validation pending.")
    s += frame("Outcome Boundaries and Response Horizon", fields([
        ("Horizon", "H = b04 + R × (b05 + b06 + b08) + b05 + b06 + max(b07 + b09 + b10, b10) = 22.1 s for R = 3 and the provisional service budgets."),
        ("Start", "Eligibility: the EntropyHistory write completing an eligible degraded window. At start + H, adequate observation decides the unfinished-response outcome; later completion does not undo it."),
        ("Exclusions", "UNFINISHED excludes other CF-01 leaves for the same episode. EXECFAIL excludes partial, ineffective, regressing and unfinished outcomes. Failed-effect announcement and retention are judged separately as MF faults."),
        ("Condition closure", "Environment-timed condition closure is satisfied or open, not failed on EOF. CF failure labels require a bounded obligation and adequate observation.")
    ]), "Source: SHARD worksheet, Response horizon H and outcome exclusion rules.")
    s += frame("Service Budgets for Owner Validation", fields([
        ("Status", "All ten values are simulation-only engineering starting points, pending case-study partner validation. They were selected independently of mutation outcomes and monitor findings."),
        ("Clock", "journal_time, Redis server time (redis.server.time). Responsibility transfers can cross callbacks/processes and include bus delivery and scheduling."),
        ("Workload", "Serial requests and at most one active episode. The harness idle timeout is not a service deadline."),
        ("Endpoints", "Start creates the obligation; end delivers it. Review both endpoints as well as the value, workload and relevant deployment.")
    ]), "Source: SHARD worksheet, Provisional service budgets.", label="budgets")
    for start in (0, 2, 4, 6, 8):
        body = ""
        for number, row in budgets[start:start+2]:
            leaf, service, budget, begin, end, status = row
            body += fields([(leaf, f"{service}; {budget}; partner validation {status}"), ("Start", begin), ("End", end)], 10)
            body += "\n\\par\\medskip\n"
        s += frame("Responsibility Budgets: " + budgets[start][1][0] + " / " + budgets[start+1][1][0], body, source_line(budgets[start][0]))
    sections["analysis-frames.tex"] = s

    import sys
    sys.path.insert(0, str(HERE.parent / "shared"))
    from current_requirements import application_frames, consistency_frames
    sections["property-frames.tex"], properties, all_app = application_frames(HERE, frame, fields)
    sections["consistency-frames.tex"], all_consistency = consistency_frames(HERE, frame, fields)

    s = "\\appendix\n\\section{Full Managing-Loop Leaf Definitions}\n"
    for number, row in families:
        family, definitions, impacts = row
        leaves = re.split(r"; (?=\*\*MF-)", definitions)
        rows = []
        for leaf in leaves:
            match = re.match(r"\*\*(MF-[A-Z0-9-]+)\*\*\s*(.*)", leaf)
            assert match, leaf
            rows.append((match.group(1), match.group(2)))
        # The budget family has ten leaves and is split into two readable pages.
        chunks = [rows[i:i+5] for i in range(0, len(rows), 5)]
        for index, chunk in enumerate(chunks):
            body = fields(chunk + [("Effects", impacts)], 10.5)
            title = family + (f" ({index+1}/{len(chunks)})" if len(chunks)>1 else "")
            s += frame(title, body, source_line(number), label="leaf-definitions" if family.startswith("MF-01 ") else None)
    sections["leaf-definition-frames.tex"] = s
    for filename, content in sections.items():
        (HERE / filename).write_text("% Generated by prepare_deck.py; edit the pinned source or properties.json.\n" + content)

    mf_leaves = set(re.findall(r"MF-\d\d-(?:\d\d|[A-Z]+)", " ".join(c for _, row in shard for c in row)))
    assert len(mf_leaves) == 60
    assert set(re.findall(r"\*\*(MF-[A-Z0-9-]+)\*\*", " ".join(row[1] for _, row in families))) == mf_leaves
    report = {"scenarios": len(scenarios), "scenario_branches": len(sequences),
              "shard_cells": len(shard)*5, "shard_populated": 62,
              "storage_late_na": 3, "occurrence_na_records": len(na),
              "managed_condition_leaves": len(conditions), "managing_fault_leaves": len(mf_leaves),
              "closed_loop_leaves": len(outcomes), "original_properties": 0, "current_property_groups": len(properties),
              "application_findings": sorted(all_app), "consistency_findings": sorted(all_consistency),
              "source_frames": {f: len(re.findall(r"\\begin\{frame\}", c)) for f, c in sections.items()},
              "example_frames": {f: len(re.findall(r"\\begin\{frame\}", (HERE / f).read_text())) for f in ("workflow-sequence-frames.tex", "workflow-example-frames.tex", "property-example-frames.tex")}}
    (HERE / "coverage.json").write_text(json.dumps(report, indent=2) + "\n")
    for generated in HERE.glob("*-frames.tex"):
        text = generated.read_text()
        generated.write_text("\n".join(line.rstrip() for line in text.splitlines()).rstrip() + "\n")
    print(f"Verified all 65 SHARD cells, 70 leaves, current property set, {len(all_app)} application findings and 10 consistency findings.")


if __name__ == "__main__":
    run()
