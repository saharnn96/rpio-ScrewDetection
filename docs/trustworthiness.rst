Trustworthiness checker
=======================

For an observed simulator run, use the Phase and Knowledge journal described
in :doc:`observation-configuration`. The journal specifications include
callback evidence, service timing and adaptation outcomes.

The TC integration also supplies an event-based P1–P15 specification,
a fault driver and a dashboard. The driver supplies its own clock, events
and JSON Knowledge values. Use a dedicated Redis instance because its
event names are the same ones used by the robot.

Run these commands from ``docs/trustworthiness_specs/events/`` in separate
terminals with the project environment active. Start Redis with keyspace
notifications enabled (``notify-keyspace-events KA``). With the external
Trustworthiness Checker v0.2.0 on your path, start the checker first::

   trustworthiness_checker maple_k.dsrv --input-config maplek_input.json5 --redis-output --runtime semi-sync

Start the dashboard and inject a counter leak::

   python tc_dashboard.py
   python violation_simulation.py --scenario counter-leak

Open ``http://127.0.0.1:8090``. The expected finding is ``v_counter_leak``
under P11. Use ``--list`` to see the other fault scenarios.

:download:`Event profile and scenario guide <trustworthiness_specs/events/README.md>` ·
:download:`Industrial experience paper draft <paper/industrial-experience-paper.md>`
