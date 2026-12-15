# rpio-ScrewDetection — self-adaptive screw detection (MAPLE-K)

Port of the MAPLE-K loop that lives inside the original
`screw_detection/python/ScrewSegmentation.py` (the `take_new_image_and_detect`
method), restructured along the self-adaptive-systems reference architecture:
a **managed system** that does the work and a **managing system** that
watches and adapts it. The same MAPLE-K logic runs against a fake
camera/robot/model (laptop), the light box (real camera, mocked robot), or
the full field deployment — only the composition root changes.

The original code under `screw_detection/` serves as a read-only parity
reference.

---

## Where to make changes

[RoboArch](roboarch.rst) → [RoboChart](robochart.rst) → [AADL](aadl.rst)
→ **generated Python** in `src/Realization/ManagingSystem/Bindings/`. Regenerating replaces
the files in this directory. The handwritten callbacks live in the RPIO node folders.

| Change | Edit |
|---|---|
| Components, ports and connections | `models/roboarch/` |
| Triggers, guards and publications | The callback refinements in `models/roboarch/components/*.rct` |
| What a callback does with its inputs | The role module in `src/Realization/ManagingSystem/Nodes/` |
| Shared Knowledge records | `src/Realization/ManagingSystem/Messages/messages.py` and the corresponding model types |
| Transport, logging, QoS and policy values | `src/Realization/ManagingSystem/config.yaml` |
| Detection, coordinates or hardware access | `src/Realization/ManagedSystem/Nodes/ScrewDetectionCore/ScrewDetectionCore.py` and `src/Realization/ManagedSystem/Adapters/` |
| Sensor ticks or pendant XML-RPC calls | `src/Resources/sensor.py` or `src/Resources/bridge.py` |

For example, the generated `build_roles()` subscribes `Analysis.analysis`
to `observation_recorded`. The handwritten callback requests detection
through rpclpy, writes `Detections` to Knowledge and publishes
`detection_completed`. It passes the window statistics and policy values
to the generated `evaluate_window()` guard to decide whether to start planning.

The three entry points in `src/Resources/` select the adapters.
`simulation.py` uses simulated hardware, `lightbox_main.py` uses a real camera
with a simulated robot, and `real_main.py` serves the robot pendant.
For a pendant error, look up its `[rpc:xxxxxxxx]` ID in `xmlrpc_errors.log`.

---

## Prerequisites

Use Python 3.11 or later and `uv sync --locked` (see [installation](installation.rst)).
The dashboard deployments use Redis at `127.0.0.1:6379` by default.
For a local run without Redis, use `uv run screw-detection-sim --observe OUT`
with a fresh output directory.

---

## Running

### Simulation (no hardware)
```bash
uv run screw-detection-sim
```
Around tick ~12 the simulated lighting drops and you should see, in order:

1. `ANALYZE` running-average entropy climbs above the `0.35` threshold.
2. `ANALYZE` emits `anomaly_detected`.
3. `PLAN` proposes candidate model id `2`.
4. `LEGITIMATE` re-tests model 2 on the rolling images, accepts the swap.
5. `EXECUTE` commits the swap; subsequent ticks show low entropy again.

Artefacts land in `./_sim_out/`.

### Light box (real camera, no robot)
```bash
pip install pyrealsense2                     # + ultralytics torch torchmetrics deepluq for real detection
uv run screw-detection-lightbox
```
Change the box lighting by hand mid-run to trigger the adaptation.

### Real hardware (field)

1. **Install the hardware dependencies**: `pyrealsense2`, `ultralytics`, `torch`,
   `torchmetrics`, `deepluq`, `ur_rtde`. Note: `run_uq` expects the
   project's **patched ultralytics fork** (the one exposing raw logits via
   `Results.detection`), same as the original code.
2. **Add the original repo**: place the untouched `screw_detection` tree in
   this repo's root — `<repo-root>/screw_detection/` (it is gitignored).
   The real adapters use it for three things:
   * the vendored `RDTEReceive` package (`screw_detection/python/`),
   * the hand-eye calibration
     (`screw_detection/python/camera_robot_calibration/screwdriver_tcp/CalibData/`),
   * the model weights.
3. **Configure** `src/Realization/ManagedSystem/config.yaml`: set `robot_ip`, check
   `xmlrpc_port`, and point `detector.model_paths` ids 1 and 2 at your two
   lighting-calibrated closeup `.pt` files (the in-code defaults are
   fixture-weight stand-ins).
4. **Run**:
   ```bash
   uv run screw-detection-real
   ```
   This starts the MAPLE-K nodes, the dashboard, and the XML-RPC bridge,
   then serves the pendant on port 50000 — run the URScript program as
   before. The RPC surface is identical to the original
   (`take_new_image_and_detect`, `get_detected_object_coords`,
   exposure/calibration calls, …).

If something fails deep inside a detection cycle, the pendant call returns a
timeout Fault (default 120 s) instead of the original exception text — the
traceback is in the Analysis node's log on the dashboard, and RPC errors are
also written to `xmlrpc_errors.log` with a `[rpc:xxxxxxxx]` correlation id.

### Dashboard

Open **http://127.0.0.1:8050** while any entry point runs (it is started
automatically). *System Logs* shows each node's log stream — tick the
sources you want, e.g. `Analysis:logs` for entropy values and anomaly
warnings. The timeline at the top shows when each MAPLE-K phase executed.

### Tests
Plain Python scripts (no pytest); redis must be running. Hardware checks
SKIP cleanly when the device/stack is absent, so the same scripts run on a
laptop, on the light box and in the field:
```bash
python tests/test_lightbox_adapters.py     # step 1: adapter functions
python tests/test_lightbox_application.py  # step 2: ScrewDetectionCore
python tests/test_lightbox_maple_k.py      # step 3: full MAPLE-K loop
python tests/test_real_bridge.py           # step 4: pendant XML-RPC contract
python tests/test_real_adapters.py         # step 5: field-deployment checks
```

### Trustworthiness checker

The current paper roots are [`sahar.dsrv`](https://github.com/saharnn96/rpio-ScrewDetection/blob/arch/docs/trustworthiness_specs/screw-detection/sahar.dsrv)
and [`strengthened.dsrv`](https://github.com/saharnn96/rpio-ScrewDetection/blob/arch/docs/trustworthiness_specs/screw-detection/strengthened.dsrv).
They read the classic Phase and Knowledge journals, including exact acquired evidence,
callback activations, causal publications and service timing. The TC paper branch
supplies the native input adapters and shared DSRV libraries.

Put the RPIO paper worktree on `PYTHONPATH` and run
`python -m pytest tests/test_observation_trials.py tests/test_correlation_contract.py`.
Set `SD_TEST_REDIS=HOST:PORT` to include real Redis producer captures. Native
checker replay uses the evaluation scripts: set `TC_CHECKER` to the frozen
checker and `TC_ROOTS` to `docs/trustworthiness_specs/screw-detection`.
See [docs/evaluation/README.md](https://github.com/saharnn96/rpio-ScrewDetection/blob/arch/docs/evaluation/README.md) for the native-v2 rerun protocols and validation status. The three meeting PDFs are in
[slides/](https://github.com/saharnn96/rpio-ScrewDetection/tree/arch/docs/slides), with exact evidence and source identities in their manifest.
Sahar's original `maple_k.dsrv` and `maple_k.lola` remain available separately.

An observed trial journals every MAPLE-K callback (activation Start/End,
exact-version Knowledge reads/writes, emissions and SV-01..SV-10 service
boundaries) as a classic reference-journal JSONL export: `uv run screw-detection-sim --observe OUT`
(add `--redis HOST:PORT` for Redis Knowledge and pub/sub). See the
[observation architecture](maple-observation-architecture.md) and
[configuration](observation-configuration.md). A deployment is observed
only when its nodes carry an `Observation_Config`; the default simulation is not.

---

## Simulation notes

The sim adapters (`src/Realization/ManagedSystem/Adapters/sim.py`) satisfy the same
interfaces as the real ones. `SimulatedCamera` renders a synthetic scene
whose background dims after tick 12 — that brightness swing is the "lighting
change" driving the adaptation. `SimulatedDetector` computes screw entropy
as a pure function of frame brightness:

```
optimum = {1: 150.0, 2: 50.0}
entropy = clip(|brightness - optimum[model_id]| / 150, 0.02, 0.95)
```

so model 1 is confident on bright frames and model 2 on dim ones. Because
entropy is deterministic given the image, Legitimate's re-test on the saved
rolling frames is consistent with what Analyze measured live — mirroring how
the real LEGITIMATE region works — and after the drift model 2 strictly
beats model 1, so the swap is accepted.

Every mode uses rpclpy for events, shared Knowledge and service messages.
Observed simulation uses the synchronous LocalBus and in-memory Knowledge
by default. With `--redis HOST:PORT` it uses Redis and asynchronous event
delivery. The sensor waits for the matching cycle and adaptation events.

---

## What the MAPLE-K loop does per cycle

| Role | Handwritten callback | Responsibility |
|---|---|---|
| Monitor | `Monitor.monitor` | Ask the core to capture a frame and store its reference. |
| Analysis | `Analysis.analysis` | Report detections, update the entropy window and signal anomalies. |
| Plan | `Plan.planner` | Propose another model or abort if none is available. |
| Legitimate | `Legitimate.legitimizer` | Rescore the same frames, then accept, retry or abort. |
| Execute | `Execute.executer` | Apply an authorised swap once, record the acknowledgement and reset the window. |

Knowledge is the shared rpclpy store. Monitor seeds it at startup. The
five nodes use `read_knowledge()` and `write_knowledge()` for records such
as `FrameRef`, `CandidateModel` and `ActionCommand`. The generated port
table in `src/Realization/ManagingSystem/Bindings/wiring.py` lists each role's inputs and outputs.

The adaptation parameters each node uses (window, threshold, candidate id,
budget) come from `Adaptation_Config` in `src/Realization/ManagingSystem/config.yaml`,
applied by `build_nodes()`.

---

## Remaining field-deployment gaps

| # | Task | Files to touch |
|---|---|---|
| 1 | Point ids 1/2 at the real closeup weights (in-code defaults are fixture stand-ins) | `src/Realization/ManagedSystem/config.yaml` |
| 2 | Segmentation model (screen/screen_frame obj_types) not ported — those pendant calls raise a Fault | `src/Realization/ManagedSystem/Adapters/real.py`, `core.py` |
| 3 | Brightness-variant closeup models + auto-exposure from the original are not ported | `src/Realization/ManagedSystem/Adapters/real.py` |
| 4 | (Optional) smarter Plan policy with more than one candidate model | `src/Realization/ManagingSystem/Nodes/Plan/Plan.py` |
