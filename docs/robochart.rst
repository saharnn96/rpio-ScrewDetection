RoboChart models
================

Start with ``models/robochart/ScrewDetection.rct``. Its Adaptation controller
connects six state machines: five callbacks and shared Knowledge. Each callback
has its own file. For example, Analyse publishes detection completion before
it chooses whether to report an anomaly, and Legitimate can route a rejected
plan back to Plan. As in the reference AADL, numerical decision predicates
are recorded in comments; the machine enumerates the possible outcomes.

``Hardware.rct`` supplies a second view of the robotic platform. It identifies
the detection core and its camera, telemetry and detector providers. Both
views import their shared records and service interfaces from ``Types.rct``.

Generate and compare
--------------------

Use a Python environment containing RoboTransform 0.1.8. From this checkout,
the sibling TurtleBot validation environment can run the check directly::

   ../turtlebot-validation/.venv/bin/python docs/tools/check_robochart.py

The command calls the same RoboTransform bundle exporter as TurtleBot. The
two unmodified exports are under ``build/screw-detection/logical/`` and
``hardware/``. The stock export preserves callback dispatch and publication
order but emits bidirectional event ports, flattens operation interfaces,
and represents the platform as an opaque system.

The repository's deployment refinement recovers port direction from the
controller wiring, maps typed Knowledge events to data ports, binds required
operations to providers, and composes the platform from the hardware view.
It writes a third bundle to ``build/screw-detection/aadl/``. Only after
writing and reloading that bundle does the check read the reference AADL.

The comparison covers native classifiers, records, features, connections,
and Behavior Annex states, triggers and ordered actions. It disregards
connection labels, independent declaration order and source trace metadata.
A difference produces a unified diff and a failing exit status. This checks
the modelled architecture and callback behaviour; numerical inference and
physical device behaviour remain outside the model.
