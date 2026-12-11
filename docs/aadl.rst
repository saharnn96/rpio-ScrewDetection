Screw-detection AADL model
==========================

The reverse-engineered model lives in the repository under
``models/aadl/``. Open ``ScrewDetection.aadl`` for the system boundary and
``Adaptation.aadl`` for the callback connections. The bundle follows the
TurtleBot example's process, thread, messages and Behavior Annex layout.
Its source of truth for this revision was the Python implementation.

System boundary
---------------

A sensor tick or pendant request enters through ``sensor_data_received``.
Monitor captures a frame and records its path and pose. Analysis publishes
``detection_completed`` once the detections are available. This is the event
the pendant waits for. The subsequent planning and execution events describe
adaptation and can occur after the caller has received its result.

``Managed_Platform.impl`` composes the detection core with camera, telemetry
and detector interfaces. The simulation, light-box and field entry points
supply different adapters at those interfaces. Model selection on the
detector represents its mutable model identifier. Depth sampling is optional.

``Adaptation_Knowledge`` represents the shared rpclpy store. Its typed ports
identify which callbacks read and write each record, including the values
Monitor seeds at startup. They abstract synchronous store operations.
Event ports represent notifications. The Python payload carries correlation
identities; the corresponding fields are declared on the Knowledge records
in ``messages.aadl``.

Callback decisions
------------------

* **Monitor** records a frame before announcing the observation.
* **Analyse** publishes detections even for a fixed-route task or a missing
  entropy value. For adaptive samples, it updates the rolling mean. It opens
  an episode only with a full window, mean strictly above the threshold and
  no episode in progress. Both paths publish cycle completion.
* **Plan** selects the configured candidate if it is an approved alternative
  to the active model, otherwise the first available alternative. With no
  alternative it clears the planning flag and aborts.
* **Legitimate** scores the stored images using the candidate. A missing
  entropy contributes 1.0; an empty set yields no candidate mean. A candidate
  passes if its mean is below either the current mean or the threshold.
  A rejection increments the counter. Counts up to and including the budget
  trigger another plan; exceeding the budget aborts the episode.
* **Execute** checks authorization, candidate presence and duplicate
  acknowledgement before swapping. A successful swap records the active
  model and command, clears the entropy history and planning flag, and
  publishes execution completion.

The default policy uses a window of 10, a threshold of 0.35, preferred model
2 and a replan budget of 3. The simulation can supply a different profile.

Scope and interchange
---------------------

The annexes capture callback dispatch and publication order. Branches after
a computation enumerate the Python outcomes. Their source predicates appear
in the AADL comments and per-thread trace files. Numerical inference, Redis
transport, XML-RPC, journal persistence, timing and exception handling remain
implementation details. This abstraction permits paths that concrete data
would rule out and is unsuitable for proving numerical policy properties.

RoboTransform 0.1.8 can load the native bundle and its JSON interchange.
From the checkout, in an environment with RoboTransform installed::

   from pathlib import Path
   from robotransform.aadl.io import dumps_aadl, load_aadl_bundle, loads_aadl

   root = Path("models/aadl")
   native, _ = load_aadl_bundle(root)
   interchange = loads_aadl((root / "model.aadl.json").read_text())
   assert dumps_aadl(native) == dumps_aadl(interchange)

The trace files map transitions to qualified Python callbacks. The upstream
RoboChart models and their regeneration check are described in :doc:`robochart`.
