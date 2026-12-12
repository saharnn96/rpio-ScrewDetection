RoboArch architecture
=====================

Start with ``models/roboarch/ScrewDetection.rac``. The planning layer applies
the MAPLE-K pattern to the screw-detection platform. It declares the sensor
trigger, four public notifications, shared data types, and the operations
that the managed platform provides. The layer assigns recorded data to
Monitor, analysis results to Analyse, candidate data to Plan, verification
data to Legitimate, and the execution notification to Execute.
The ``PendantEvents`` interface declares the events and Knowledge reads
used by RobotBridge.

Generate and verify
-------------------

Use Python 3.11 or later, a JDK (tested with Java 21), and the unpacked
`RoboTool v1.3.2026102101 distribution <https://github.com/UoY-RoboStar/robotool/releases/tag/v1.3.2026102101>`_.
From the repository root, pass the directory containing its plugins folder::

   python docs/tools/check_roboarch.py --robotool /path/to/robotool

The five active roles under ``models/roboarch/components/`` use RoboArch's
native component syntax. The exporter parses each file with its own Xtext
grammar rule, attaches the components to the Adaptation planning layer, and
links the types declared in ``Knowledge.rac``. RoboTool's editor expects a
complete system. Open ``build/roboarch/ScrewDetection.rac`` after generation
to inspect the composed model.

The exporter validates the composed model and runs RoboTool's published
Epsilon rules to produce native RoboChart XMI in ``build/roboarch/native/``.
Each active role has a native RoboChart state machine in
``models/roboarch/components/Adaptation_<role>.rct``. These refinements
supply the callback states, event actions, typed Knowledge ports, service
requirements and decision guards. The exporter derives the controller wiring
from the machines and the RoboArch platform. Run it in the RoboTransform
Python environment used for the downstream check.

RoboTransform translates the guards into the AADL Behavior Annex. The
binding generator compiles the guarded decisions into Python methods.
Callbacks supply the observations and policy parameters at each decision and
carry out the selected outcome. An ``else`` transition is the fallback
when the other guards are false.

The refined RCT files are written to ``build/roboarch/robochart/``. The check
compares their complete file set and ordered tokens with the checked-in
RoboChart models, including the executable guards and ignoring formatting whitespace. It then becomes
possible to check the downstream path against those freshly generated files::

   ../turtlebot-validation/.venv/bin/python docs/tools/check_robochart.py --robochart build/roboarch/robochart

This second command checks the AADL declarations, Behavior Annexes,
JSON model, transition traces, packaged Python bindings and port wiring.
Add ``--write-python`` to refresh the traces, bindings and wiring as
described in :doc:`robochart`.

Trace a simulator run
---------------------

Use a fresh output directory and run::

   uv run --locked screw-detection-sim --observe build/trial --ticks 24
   uv run --locked python docs/tools/trace_journal.py build/trial/simulation.trial.json

Open ``build/trial/simulation.trace.json``. Each activation lists its journal
line numbers, callback, trigger, ordered publications, service labels, outcome
and AADL transitions. Startup writes appear under ``setup_lines``. The report
checks the journal checksum and the model fingerprint from the trial record.
Older trials without a fingerprint remain readable but cannot be verified
against a particular model.

For example, find ``Adaptation_Analyse.impl.t3`` in the report. The matching
entry in ``models/aadl/Adaptation_Analyse.trace.json`` links the transition to
``Analyse.rac``, its RoboChart refinement, the deployed RoboChart and AADL,
``Analysis.analysis`` and the generated ``evaluate_window`` guard. The journal
shows ``anomaly_detected`` followed by ``cycle_completed``. The checker infers
paths from triggers and ordered events and rejects ambiguous matches.
Guard inputs are tested separately.

Simulator coverage
------------------

Run all four scenarios in a fresh directory to check all 18 transitions::

   uv run --locked python -m docs.tools.simulator_coverage build/coverage

``coverage.json`` lists the combined counts. Each scenario keeps its own
journal, trial record and trace. The command fails if a transition is missing.

The standard run uses 24 ticks. The other scenarios use one dim frame,
a one-frame window and one retry. In the redelivery scenario the simulator
captures ``plan_validated`` on the local rpclpy bus. After the swap completes,
it sends the same envelope again. Execute reads the acknowledged command
and returns ``Executed/NotApplied``. The trace links this activation to the
first with ``redelivery_of``. Ordinary trials still reject duplicate causes.

Run ``uv run --locked pytest tests`` to check the links.

.. list-table::
   :header-rows: 1

   * - Test
     - Transitions
   * - ``test_simulation_transition_coverage``
     - Monitor and Analyse all, Plan t0 and t2, Legitimate t0 and t1,
       Execute t0, t2 and t3
   * - ``test_no_candidate_transition``
     - Plan t3
   * - ``test_rejection_retry_and_budget_transitions``
     - Legitimate t2 and t3, Plan t1
   * - ``test_acknowledged_validation_is_not_applied_twice``
     - Execute t1 after a successful swap

The simulator tests live in ``tests/test_observation_trials.py``.
``tests/test_callback_guards.py`` exercises decision boundaries.
``tests/test_aadl_model.py`` checks the source links, callback publications,
Knowledge ports and managed-core operations. Journal service labels describe
the application services within a callback. Individual core RPC calls do
not produce separate journal records.
