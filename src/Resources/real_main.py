"""Real-hardware entry point (composition root).

Wires the MANAGED system (real adapters + core) to the MANAGING system
(MAPLE-K nodes) and serves the UR pendant through the XML-RPC bridge:

    Realization/ManagingSystem/   the five MAPLE-K Nodes + adaptation policy
                       (Realization/ManagingSystem/config.yaml and Realization/ManagingSystem/Bindings/wiring.py)
    Realization/ManagedSystem/    ScrewDetectionCore + RealCamera/RealRTDE/RealDetector
                       (Realization/ManagedSystem/config.yaml: robot IP, ports, models)
    bridge.py          pendant XML-RPC contract on port 50000, mapping the
                       synchronous UR calls onto the async event bus

To run in the field:
    uv sync --locked   # install hardware dependencies separately
    uv run screw-detection-real
"""

from contextlib import ExitStack
import logging
import os

from Realization.ManagedSystem.Nodes.ScrewDetectionCore.ScrewDetectionCore import ScrewDetectionCore
from Resources.bridge import RobotBridge, build_server
from Resources.config import load_config
from Resources.deployment import start_deployment

_HERE = os.path.dirname(os.path.abspath(__file__))
if not os.path.isfile(os.path.join(_HERE, "pyproject.toml")):
    _HERE = os.getcwd()

# Fallback when Realization/ManagedSystem/config.yaml is absent - same layout the
# original code used.
DEFAULT_CALIB_FOLDER = os.path.join(
    _HERE, "screw_detection", "python", "camera_robot_calibration",
    "screwdriver_tcp", "CalibData",
)


def main():
    logging.getLogger().setLevel(logging.INFO)
    print("=" * 78)
    print("Screw-detection MAPLE-K (real hardware)  (rpclpy + redis)")
    print("=" * 78)

    managed_cfg = load_config("Realization.ManagedSystem")
    managing_cfg = load_config()

    # --- MANAGED system: real adapters + core ------------------------------
    from Realization.ManagedSystem.Adapters.real import RealCamera, RealRTDE, RealDetector
    cam_cfg = managed_cfg.get("camera") or {}
    with ExitStack() as resources:
        camera = RealCamera(width=cam_cfg.get("width", 1280),
                            height=cam_cfg.get("height", 720),
                            exposure_us=cam_cfg.get("exposure_us", 2500))
        resources.callback(camera.close)
        rtde = RealRTDE(robot_ip=managed_cfg.get("robot_ip", "192.168.1.100"))
        det_cfg = managed_cfg.get("detector") or {}
        detector = RealDetector(model_id=det_cfg.get("model_id", 1),
                                model_paths=det_cfg.get("model_paths"))

        calib_folder = managed_cfg.get("calib_folder", DEFAULT_CALIB_FOLDER)
        if not os.path.isabs(calib_folder):
            calib_folder = os.path.join(_HERE, calib_folder)
        core = ScrewDetectionCore(
            camera=camera, rtde=rtde, detector=detector,
            out_dir=managed_cfg.get("out_dir", "./_prod_out"),
            calib_folder=calib_folder,
        )

        # --- MANAGING system: MAPLE-K nodes + bridge ----------------------------
        bridge = start_deployment(resources, core, managing_cfg, driver_type=RobotBridge)

        # --- Serve the pendant ---------------------------------------------------
        xmlrpc_port = managed_cfg.get("xmlrpc_port", 50000)
        server = build_server(bridge, xmlrpc_port)
        resources.callback(server.server_close)
        print(f"Listening on port {xmlrpc_port} ...")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Server stopped.")


if __name__ == "__main__":
    main()
