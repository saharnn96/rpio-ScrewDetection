RoboChart models
================

Start with ``models/robochart/ScrewDetection.rct``. Its Adaptation controller
connects six state machines: five callbacks and shared Knowledge. Each callback
has its own file. For example, Analyse publishes detection completion before
it chooses whether to report an anomaly, and Legitimate can route a rejected
plan back to Plan. Transition guards evaluate observations and policy parameters
to select the outcome.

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
and Behavior Annex states, triggers, guards and ordered actions. It disregards
connection labels, independent declaration order and source trace metadata.
A difference produces a unified diff and a failing exit status. This checks
the modelled architecture and callback behaviour; numerical inference and
physical device behaviour remain outside the model.

Generate the Python runtime
---------------------------

From the repository root, run::

   ../turtlebot-validation/.venv/bin/python docs/tools/check_robochart.py --write-python

This command transforms both RoboChart models, reloads the refined AADL,
checks it against the reference, and writes the Python bindings to
``src/Realization/ManagingSystem/Bindings/``. Omit ``--write-python`` to check the generated
files for drift without changing them.

The deployment refinement connects the required operations to their
providers. The project generates the bindings from this refined AADL
because RoboTransform 0.1.8's general Python backend cannot resolve
these subprogram access connections.

The same command generates the five ``models/aadl/*.trace.json`` files and
the model fingerprint in ``roles.py``. See :doc:`roboarch` to match a trial
to these transitions and the tests that cover them.

How handwritten callbacks plug in
----------------------------------

Each role in ``src/Realization/ManagingSystem/Nodes/`` inherits directly from ``rpclpy.node.Node``.
The ``CALLBACKS`` mapping in ``docs/tools/generate_runtime.py`` connects an
AADL entry state to its Python class and method. For example, ``DetectFrame``
maps to ``Analysis.analysis`` in ``src/Realization/ManagingSystem/Nodes/Analysis/Analysis.py``. The model supplies
the triggers. Keep subscription registration in the generated builder.

1. Generated ``roles.build_roles()`` constructs the nodes in model order and
   subscribes their bound callbacks through ``Realization.ManagingSystem.runtime.subscribe()``.
2. Handwritten ``Realization.ManagingSystem.startup.build_nodes()`` applies the configured policy
   and starts the nodes once all subscriptions are ready.
3. Each callback reads and writes Knowledge through rpclpy, supplies inputs
   to the generated functions in ``guards.py`` and publishes the selected
   events using the names in ``events.py``. The callback supplies the payload,
   evidence and observation outcome.
4. For a managed operation, the node's ``ServiceClient`` sends an rpclpy
   message to the managed system’s ``CoreServer``. Both use the operation names
   in the generated ``services.py``. The core calls the selected adapters.

Deployment settings
-------------------

The five MAPLE-K roles and RobotBridge get their event and Knowledge inputs
and outputs from their AADL ports. Edit the model to change these ports.
Edit ``src/Realization/ManagingSystem/config.yaml`` for transport, logging, observation, adaptation
and QoS settings. Generation leaves this file untouched.
``Resources.config.load_config()`` passes ``QoS_Config`` to the generated
``build_wiring(qos)`` in ``Bindings/wiring.py``. The generator emits one call per
rpclpy group with the AADL ports in model order. For example,
``monitor("knowledgeOut", _FRAME_REF, _ACTIVE_MODEL)`` adds two Knowledge
outputs. A call with just the group name creates an empty group.
The generated group function matches the port arguments and builds the
property list directly.
Each port gets a fresh copy of its rpclpy properties with the default QoS
or its per-port override.

``Node_Defaults`` applies to every MAPLE-K role and RobotBridge. The loader
replaces ``{node}`` in the Redis channel with the node name. To change one
setting, add a top-level section for that node. For example, this changes
only Monitor's log level and keeps all other logging settings::

   Monitor_Config:
     Logger_Config:
       log_level: DEBUG

To override the default QoS of 10 for one port, specify its node, port
group and name in ``config.yaml``::

   QoS_Config:
     default: 10
     Monitor_Config:
       eventIn:
         sensor_data_received: 5

For a split deployment, each process calls
``build_nodes(config, only=role, run_id=run_id)`` with the same run ID.
Observed trials use the generated ``ROLES`` tuple and take their transport settings
from the role that receives the external sensor event.
The generator derives the YAML section keys in ``roles.py`` from the MAPLE-K
roles, the adaptation process and the bridge component in the hardware model.

To exercise the generated runtime with a simulated camera and an in-process
journal, choose a fresh output directory and run::

   uv run --locked screw-detection-sim --observe build/forward-trial --ticks 24

RPIO layout
-----------

The simulator, light box and robot use the same RPIO node modules.
Each managing node has a Python file and a local ``config.yaml`` under
``src/Realization/ManagingSystem/Nodes/<Role>/``. Local settings override
``Node_Defaults``. Explicit node sections in the shared configuration take
precedence. Generated wiring supplies the ports.

``src/Realization/ManagedSystem/Nodes/ScrewDetectionCore/`` contains the
core and its rpclpy service. ``src/Resources/deployment.py`` starts both sides.
Run ``screw-detection-managing`` to start only the managing nodes.
Generated bindings import each RPIO class directly. Transition traces link
to the same Python source file.

Optional deployment export
~~~~~~~~~~~~~~~~~~~~~~~~~~

After checking the model, run this from the repository root with the project
environment active. Choose an empty output directory to protect local edits.

.. code-block:: console

   python -m docs.tools.export --rpio build/rpio
   cd build/rpio
   python -m Resources.main

The export follows the `RPIO node template <https://github.com/INTO-CPS-Association/rpio/blob/a08d5cdc083aa62aecfef5c6f5349003fd7a69a6/rpio/transformations/templates/swc_py.template>`_.
Each folder under ``Realization/ManagingSystem/Nodes`` contains a role module
and its resolved ``config.yaml``. Shared policy, observation and bridge settings
are saved in ``Realization/ManagingSystem/config.yaml``.
The module marks the handwritten callback
bodies and registers the triggers from the checked AADL traces.

The launcher starts the five managing nodes. It needs the installed project
for shared messages, runtime helpers and the pinned rpclpy runtime.
Run Redis and the managed system separately.
