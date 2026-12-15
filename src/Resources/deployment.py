"""Shared startup for the screw-detection deployments."""
from contextlib import ExitStack

from Realization.ManagedSystem.Nodes.ScrewDetectionCore.services import CoreServer
from Realization.ManagingSystem.Bindings.roles import INPUT_CONFIG_KEY
from Realization.ManagingSystem.startup import build_nodes, start_dashboard
from Resources.sensor import SensorPublisher


def start_core(resources: ExitStack, core, config):
    """Serve the managed core until the deployment exits."""
    server = CoreServer(config[INPUT_CONFIG_KEY], core)
    resources.callback(server.shutdown)
    server.start()


def start_deployment(resources: ExitStack, core, config, *, driver_type=SensorPublisher):
    """Start the dashboard deployment and return its sensor or pendant bridge."""
    start_core(resources, core, config)
    for node in build_nodes(config):
        resources.callback(node.shutdown)

    # build_nodes assigns the run ID used by the driver.
    driver = driver_type(config[driver_type.CONFIG_KEY])
    resources.callback(driver.shutdown)
    driver.start()
    start_dashboard(host="127.0.0.1", port=8050, debug=False, start_trust=True)
    return driver
