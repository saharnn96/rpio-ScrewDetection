"""Start the MAPLE-K nodes with the deployment's adaptation policy.

The generated ``maplek.bindings.roles.build_roles`` constructs the nodes
and subscribes their handwritten callbacks. This module starts them only
after every subscription and policy setting is in place.
"""

import logging
import os
import threading

# The dashboard reads REDIS_HOST at import time, defaulting to "localhost" -
# which Windows resolves to ::1 first and stalls ~21s per connection when
# redis only listens on IPv4. Pin it before the import (config.yaml uses
# 127.0.0.1 for the same reason).
os.environ.setdefault("REDIS_HOST", "127.0.0.1")

from rpclpy.DashboardApp import run_dashboard

from maplek.bindings.roles import ADAPTATION_CONFIG_KEY, build_roles
from maplek.policy import DEFAULT_ADAPTATION
from maplek.runtime import shutdown_nodes

# Preserve the original public imports for callers of maplek.nodes.
from maplek.bindings.roles import Analysis, Execute, Legitimate, Monitor, Plan
from rpclpy.node import Node
from rpclpy.utils import timeit_callback


def start_dashboard(**kwargs):
    """Run the rpclpy dashboard without blocking.

    `run_dashboard` calls Dash's `app.run()`, which serves Flask on the
    calling thread forever - entry points must not call it before their main
    loop. This wrapper puts it on a daemon thread instead.

    It also keeps the terminal reserved for MAPLE-K logs: werkzeug would log
    every 1-2s browser poll, and the dashboard's own logger would propagate
    to the root handler (it still ships to redis for the Logs panel).
    """
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    logging.getLogger("dashboard").propagate = False
    logging.getLogger("dash.dash").setLevel(logging.ERROR)
    # Flask print()s its "* Serving Flask app ..." banner outside the logging
    # system; blanking the banner hook is the only way to keep it off the
    # terminal. (Do NOT fake WERKZEUG_RUN_MAIN instead - werkzeug then expects
    # an inherited reloader socket and crashes.)
    import flask.cli
    flask.cli.show_server_banner = lambda *args, **kwargs: None
    t = threading.Thread(target=run_dashboard, kwargs=kwargs,
                         name="Dashboard", daemon=True)
    t.start()
    return t


def build_nodes(config, *, only=None, run_id=None, role_builder=build_roles, **node_options):
    """Build and start all MAPLE-K roles or just the role named by `only`.

    For a split deployment, pass the same `run_id` to each process.
    The optional RPIO launcher supplies its exported nodes through `role_builder`.

    `config` is the managing-system config from screw_app.config.load_config():
    per-node sections plus the `Adaptation_Config` policy block, which is
    applied over DEFAULT_ADAPTATION onto the nodes that use each value.
    A node is observed when its own section carries `Observation_Config`
    (see maplek/observation_trial.py, which also creates the run
    before this constructs the Monitor). `node_options` go to every node
    constructor, e.g. the shared `observation_backend` of a local trial.
    Every node is constructed and registered before any starts, so no event
    can reach a loop that is still being assembled.
    """
    config = config if isinstance(config, dict) else {}
    adaptation = {**DEFAULT_ADAPTATION, **(config.get(ADAPTATION_CONFIG_KEY) or {})}
    unknown = set(adaptation) - set(DEFAULT_ADAPTATION)
    if unknown:
        raise ValueError(f"Unknown {ADAPTATION_CONFIG_KEY} keys: {sorted(unknown)}; "
                         f"valid: {sorted(DEFAULT_ADAPTATION)}")

    nodes = role_builder(config, only=only, run_id=run_id, **node_options)
    try:
        for node in nodes:
            for param, value in adaptation.items():
                if hasattr(type(node), param):
                    setattr(node, param, value)
        for node in nodes:
            node.start()
    except BaseException:
        shutdown_nodes(nodes)
        raise
    return nodes
