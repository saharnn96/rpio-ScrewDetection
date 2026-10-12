#!/usr/bin/env python3
"""Build the lighter owner-meeting deck from independently pinned evidence."""
import hashlib,json,re
from pathlib import Path
from deck_helpers import plain,tex,frame,fields,tables,table_by_header
HERE=Path(__file__).resolve().parent
SOURCE=HERE/'sources'

def bullets(items, intro='', label=None, title='', source=''):
    body=r'\normalfont\robosapiensbook\fontsize{10.5}{13}\selectfont'+'\n'
    if intro:body+=tex(intro)+r'\par\medskip'+'\n'
    body+=r'\begin{itemize}\setlength{\itemsep}{.16cm}'+'\n'
    def item(x):
        text = tex(x)
        if any(ident in x for ident in ("SC-04", "SC-05", "SC-06", "SC-09")):
            text = r"\textcolor{orange!65!black}{" + text + r" $^\dagger$}"
        return r"\item " + text
    body += "\n".join(item(x) for x in items) + "\n" + r"\end{itemize}"
    if any(any(ident in x for ident in ("SC-04", "SC-05", "SC-06", "SC-09")) for x in items):
        body += r"\par\smallskip\footnotesize $^\dagger$ Revision or confirmation pending."
    return frame(title,body,source,label)

def derivation(title,normal,rows):
    body=r'\normalfont\robosapiensbook\fontsize{10.5}{13}\selectfont'+ '\n'+tex(normal)+r'\par\medskip'+'\n'
    body+=r'''{\normalfont\robosapiensbook\fontsize{10.5}{12.5}\selectfont
\renewcommand{\arraystretch}{1.08}
\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}p{.16\textwidth}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{.20\textwidth}@{}}
\toprule
\textbf{Guideword} & \textbf{Concrete deviation} & \textbf{Derived fault} \\
\midrule
'''
    body+='\n\\midrule\n'.join(tex(g)+' & '+tex(example)+' & '+tex(fault.split(':',1)[0])+r' \\' for g,example,fault in rows)
    body+='\n'+r'\bottomrule\end{tabularx}}'
    return frame(title,body,'Source: SHARD worksheet, selected responsibility row. Hypothetical deviations; timing budgets provisional.')

def run():
    provenance=json.loads((HERE/'source-provenance.json').read_text())
    for p in provenance['sources']:
        assert hashlib.sha256((HERE/p['snapshot']).read_bytes()).hexdigest()==p['sha256'],p['snapshot']
    all_tables=tables(SOURCE/'shard-maplek-elicitation-draft.md')
    scenarios=next(t[1:] for t in all_tables if t[0][1]==['ID','Role','Provenance mode','Execution status','Intended architecture outcome'])
    sequences=table_by_header(all_tables,'Scenario')[1:]
    shard=table_by_header(all_tables,'Service')[1:]
    services=next(t[1:] for t in all_tables if t[0][1]==['ID','Provider → consumer','Responsibility / observable contract'])
    summary=[
      '**SC-01 — Healthy adaptive cycles:** collect a healthy window; deliver detections without unnecessary adaptation.',
      '**SC-02 — Non-adaptive task:** use its fixed task model; deliver the detection without an adaptive window or swap.',
      '**SC-03 — Successful adaptation:** degraded window → first candidate accepted → acknowledged swap → healthy follow-up.',
      '**SC-04 — Rejection then acceptance:** reject once; re-propose the same candidate with changed evidence; accept and recover.',
      '**SC-05 — Missing uncertainty:** 10 requests with absent uncertainty, then 10 valid observations; preserve honest absence.',
      '**SC-06 — Invalid uncertainty:** one finite sample outside [0,1]; track the managed condition and its propagation.',
      '**SC-07 — Illumination excursion:** vary and restore lighting; an environment dimension independent of a detector swap.',
      '**SC-08 — Degradation and oscillation:** a/b follow up to two episodes; c uses three episodes in 60 cycles for stability.',
      '**SC-09 — Unsuccessful termination:** a exhausts four rejections on changed evidence; b has no distinct candidate.',
      '**SC-10 — Causal replay or duplicate:** perturb one declared handoff to examine conformance.'
    ]
    s=bullets(summary[:5], '',label='scenarios',title='Scenario Overview: Baselines and Missing Evidence',source='Source: SHARD worksheet, bounded scenarios. Feasibility does not imply an existing capture.')
    s+=bullets(summary[5:],title='Scenario Overview: Conditions and Conformance',source='Source: SHARD worksheet. SC-07 is environmental; SC-10 is not a primary derivation source.')
    for number,row in scenarios:
        if row[0] not in ('SC-03','SC-04'):continue
        ident,role,mode,status,intent=row
        name={'SC-03':'Successful Adaptation','SC-04':'Rejection Followed by Acceptance'}[ident]
        body=r'\normalfont\robosapiensbook\fontsize{10.5}{13}\selectfont'+'\n'+tex(intent)+r'\par\medskip\centering'+'\n'
        body+=r'\input{scenario-success-diagram.tex}' if ident=='SC-03' else r'\input{scenario-retry-diagram.tex}'
        s+=frame(ident+': '+name,body,f'Source: SHARD worksheet, line {number}. Scenario illustration.')
    (HERE/'scenarios-frames.tex').write_text(s.replace(r'\hyperlink{overview}{Overview}',r'\hyperlink{scenarios}{Scenarios}'))
    s=bullets([
        'Start from a workflow interaction and its intended service: who owes what to whom, and under which prerequisites.',
        'Apply guidewords to suggest concrete deviations. Investigate causes, downstream effects and required evidence.',
        'Assign each deviation to the first responsibility whose correct input produces incorrect behaviour.',
        'Record distinct faults separately; group premature, stale and foreign-identity variants when they share one leaf.'
    ],'SHARD means Software Hazard Analysis and Resolution in Design. It adapts HAZOP-style analysis to software information and control flows.',label='shard',title='SHARD: From Service Contracts to Faults',source='Fenelon et al., Towards Integrated Safety Analysis and Design (1994); local SHARD worksheet.')
    s+=bullets([
        '**Omission:** an owed service or result is absent.',
        '**Commission:** an extra or unrequested service occurs.',
        '**Early:** the service precedes its permitted time or prerequisites.',
        '**Late:** delivery exceeds its budget, or obsolete evidence is used.',
        '**Value:** content or selection differs from the required value.'
    ],'Apply all five worksheet guidewords at each selected responsibility.',title='SHARD Guidewords',source='Local worksheet: Value groups coarse/subtle incorrect values; Late includes causal staleness.')
    s+=frame('Selected Responsibilities in the Workflow',fields([
        ('SV-05 / T06','Plan → Legitimate: one distinct approved candidate for a live attempt; after rejection, a different candidate or changed justifying evidence, or cancellation.'),
        ('SV-09 / T09','Execute / managed system → loop: apply the authorized detector and observe its local effect.'),
        ('KSV-03 / T10','Execute → later consumers: retain the active model, command, observed effect, acknowledgement and acknowledged attempt.'),
    ],10.5),'Source: SHARD worksheet, observable contracts.')
    rows={
    'SV-05':[
        ('Omission','The live attempt needs a proposal; model 2 is available, but Plan ends without supplying one.','MF-07-U: required proposal absent.'),
        ('Commission','One live attempt emits two proposals when it owes one.','MF-07-C: extra proposal.'),
        ('Early','The proposal arrives before anomaly admission or before a justified retry.','MF-02-PROP: premature proposal.'),
        ('Late — time','Admission/retry at t = 0; proposal at t = 0.25 s exceeds b05 = 0.2 s.','MF-03-05: overdue proposal.'),
        ('Late — order','Attempt a2 has superseded a1, but a1\'s proposal arrives as current.','MF-02-PROP: stale/foreign attempt; same association leaf.'),
        ('Value — select','Select incumbent 1 or unapproved 3; after rejection, repeat candidate 2 with unchanged evidence.','MF-07-S: invalid selection or unchanged re-proposal.'),
        ('Value — transfer','Plan selects 2, but transfers candidate 1 with the correct attempt identity.','MF-07-V: selected value altered.')
    ],
    'SV-09':[
        ('Omission','Attempt a2 authorizes detector 2, but Execute never applies that swap; detector 1 remains active.','MF-11-U: authorized effect absent.'),
        ('Commission','Execute applies an unrequested swap, or applies the authorized swap twice.','MF-11-C: extra effect.'),
        ('Early','The swap takes effect before Legitimate authorizes it.','MF-11-T: premature effect.'),
        ('Late — time','Authorization at t = 0; effect record at t = 0.25 s exceeds b09 = 0.2 s.','MF-03-09: overdue effect.'),
        ('Late — order','Execute acts on superseded attempt a1 after current attempt a2 replaces it.','MF-11-T: superseded effect; same temporal leaf.'),
        ('Value','The applied/observed detector is different from the detector authorized by the current attempt.','MF-11-V: wrong model applied or observed.')
    ],
    'KSV-03':[
        ('Omission','The effect is observed, but required model, command or acknowledgement state is missing.','MF-15-U: deployed state unavailable.'),
        ('Commission','One effect creates an extra acknowledged command entry.','MF-15-C: extra acknowledged state.'),
        ('Early','Knowledge claims deployment before Execute observes the effect.','MF-15-T: premature commitment.'),
        ('Late','No independent persistence budget applies. Stale use is analysed at the later consumer.','N/A: no separate storage-Late leaf.'),
        ('Value — identity','Knowledge attributes a2\'s observed effect to old or foreign attempt a1.','MF-15-T: wrong acknowledged attempt; same identity leaf.'),
        ('Value — content','The local detector is 1 with acknowledgement false, but Knowledge stores model 2 or acknowledgement true.','MF-15-V: retained state contradicts the effect.')
    ]}
    normals={
      'SV-05':'**Responsibility:** supply one distinct approved candidate for a live attempt; after rejection, change the candidate or justifying evidence, or cancel.',
      'SV-09':'**Responsibility:** apply the authorized detector swap once and observe its local effect for the current attempt.',
      'KSV-03':'**Responsibility:** retain the active model, command, observed effect, acknowledgement and acknowledged attempt for later consumers.'
    }
    titles={'SV-05':['Proposal Provision and Order','Proposal Timing and Value'],'SV-09':['Deployment Provision and Order','Deployment Timing and Value'],'KSV-03':['Retained Action Provision and Order','Retained Action Timing and Value']}
    for ident,rr in rows.items():
        for index,chunk in enumerate((rr[:3],rr[3:])):
            s+=derivation(ident+': '+titles[ident][index],normals[ident],chunk)
    import sys
    sys.path.insert(0, str(HERE.parent / "shared"))
    from current_requirements import CONSISTENCY
    c = ""
    for offset, group in ((0, CONSISTENCY[:5]), (5, CONSISTENCY[5:])):
        c += bullets([f"**C{i} — {name}:** {meaning}" for i, (name, meaning) in enumerate(group, offset + 1)],
                     title="Consistency Properties" if offset == 0 else "Consistency Properties: Access and Provenance",
                     source="Consistency requirements C1–C10.")
    (HERE/'consistency-frames.tex').write_text(c)
    (HERE/'derivation-frames.tex').write_text(s.replace(r'\hyperlink{overview}{Overview}',r'\hyperlink{shard}{Derivation}'))
    selected={'SV-05','SV-09','KSV-03'}
    expected=set(re.findall(r'MF-\d\d-(?:\d\d|[A-Z]+)',' '.join(c for _,r in shard if r[0] in selected for c in r[1:])))
    authored=set(re.findall(r'MF-\d\d-(?:\d\d|[A-Z]+)',' '.join(x for rr in rows.values() for r in rr for x in r)))
    assert expected==authored,(expected-authored,authored-expected)
    assert len(expected)==15
    assert len(scenarios)==len(summary)==10
    consistency=set(re.findall(r'^out (p[0-9]+_violation): Bool',(SOURCE/'consistency.dsrv').read_text(),re.M))
    assert len(consistency)==10
    content_files=['introduction.tex','execution-boundary-frames.tex','scenarios-frames.tex','workflow-sequence-frames.tex','derivation-frames.tex','consistency-frames.tex','properties-frames.tex','results-frames.tex','ablation-design-frame.tex','../shared/owner-evaluation-summary-frames.tex']
    report={'scenario_ids':[r[0] for _,r in scenarios],'detailed_scenarios':['SC-03','SC-04'],'selected_responsibilities':sorted(selected),'guideword_assessments':15,'derived_leaves':sorted(expected),'consistency_properties':sorted(consistency),'closed_loop_failure_slides':0,'example_property_outputs':['bad_proposal','repeated_proposal','responsibility_late','bad_effect'],'source_frames':{f:len(re.findall(r'\\begin\{frame\}',(HERE/f).read_text())) for f in content_files}}
    (HERE/'coverage.json').write_text(json.dumps(report,indent=2)+'\n')
    for generated in HERE.glob("*-frames.tex"):
        text = generated.read_text()
        generated.write_text("\n".join(line.rstrip() for line in text.splitlines()).rstrip() + "\n")
    print('Verified ten scenario summaries, two full scenarios, all 15 selected fault leaves, ten consistency properties; no CF slides.')
if __name__=='__main__':run()
