RoboArch architecture
=====================

Start with ``models/roboarch/ScrewDetection.rac.in``. The planning layer applies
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

The command assembles the pattern blocks and Knowledge declarations from
``models/roboarch/components/`` into ``build/roboarch/ScrewDetection.rac``.
Open that assembled file in RoboTool. The command validates the RAC with RoboTool's Xtext validator, runs its
published Epsilon transformation rules, and writes the native RoboChart XMI
packages under ``build/roboarch/native/``. The native Monitor, for example,
waits in ReadInput and uses RecordData and SendData; the deployed Monitor
captures on sensor_data_received and publishes observation_recorded.

Each active role has a TOML file containing its native RoboArch block and
its deployment refinement. Together these files supply the deployed
dispatches, states, ordered publications, additional Knowledge accesses and
service use for each callback. Entries beginning with @ take the record
types directly from a native Knowledge interface. The exporter maps the
platform's service and adapter interfaces into the separate logical and
hardware views used by this project.

The refined RCT files are written to ``build/roboarch/robochart/``. The check
compares their complete file set and ordered tokens with the checked-in
RoboChart models, including the branch comments and ignoring formatting whitespace. It then becomes
possible to check the downstream path against those freshly generated files::

   ../turtlebot-validation/.venv/bin/python docs/tools/check_robochart.py --robochart build/roboarch/robochart

This second command checks the AADL declarations, Behavior Annexes and
packaged Python bindings as described in :doc:`robochart`.
