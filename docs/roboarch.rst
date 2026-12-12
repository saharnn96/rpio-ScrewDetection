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
packaged Python bindings and YAML wiring. Add ``--write-python`` to refresh
the bindings and wiring as described in :doc:`robochart`.
