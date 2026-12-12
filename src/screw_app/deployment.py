"""Shared startup for the screw-detection deployments."""
from contextlib import ExitStack

from detection.services import CoreServer
from maplek.nodes import build_nodes, start_dashboard
from screw_app.bridge import RobotBridge
from screw_app.sensor import SensorPublisher


def start_core(resources: ExitStack, core, config):
    """Serve the managed core until the deployment exits."""
    server = CoreServer(config["Monitor_Config"], core)
    resources.callback(server.shutdown)
    server.start()


def start_deployment(resources: ExitStack, core, config, *, pendant=False):
    """Start the dashboard deployment and return its sensor or pendant bridge."""
    start_core(resources, core, config)
    for node in build_nodes(config):
        resources.callback(node.shutdown)

    # build_nodes assigns the run ID used by the driver.
    if pendant:
        driver = RobotBridge(config["RobotBridge_Config"])
        resources.callback(driver.shutdown)
        driver.register_callbacks()
    else:
        driver = SensorPublisher(config["Monitor_Config"])
        resources.callback(driver.shutdown)
    driver.start()
    start_dashboard(host="127.0.0.1", port=8050, debug=False, start_trust=True)
    return driver
