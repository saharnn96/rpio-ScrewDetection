RoboArch architecture
=====================

Start with ``models/roboarch/ScrewDetection.rac``. The planning layer applies
the MAPLE-K pattern to the screw-detection platform. It declares the sensor
trigger, four public notifications, shared data types, and the operations
that the managed platform provides. The layer assigns recorded data to
Monitor, analysis results to Analyse, candidate data to Plan, verification
data to Legitimate, and the execution notification to Execute.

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
The pattern describes the architecture. The project-specific callback states,
ordered publications, additional Knowledge accesses and service calls are
defined in each role's ``*.callback.xml`` model beside its ``.rac`` file.
A transition names its source and target states, optional triggering event,
and publications in delivery order. The branch text records the condition
implemented by the Python callback. The refinement uses the native
Knowledge interfaces to expand record groups such as ``@RecordedData``.

The refined RCT files are written to ``build/roboarch/robochart/``. The check
compares their complete file set and ordered tokens with the checked-in
RoboChart models, including the branch comments and ignoring formatting whitespace. It then becomes
possible to check the downstream path against those freshly generated files::

   ../turtlebot-validation/.venv/bin/python docs/tools/check_robochart.py --robochart build/roboarch/robochart

This second command checks the AADL declarations, Behavior Annexes and
packaged Python bindings as described in :doc:`robochart`.
