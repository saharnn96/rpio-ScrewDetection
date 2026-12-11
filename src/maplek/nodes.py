"""MANAGING SYSTEM - the five MAPLE-K rpclpy nodes.

Monitor / Analysis / Plan / Legitimate / Execute adapt the managed system
(`detection/`). Nodes never talk to hardware. They only:
  * read/write knowledge objects (messages.py),
  * publish/subscribe events,
  * request the managed system's probe and effector services through rpclpy.

Adaptation POLICY (entropy threshold, window size, candidate model, replan
budget) lives in `maplek/config.yaml` under `Adaptation_Config`;
`build_nodes()` applies it on top of the DEFAULT_ADAPTATION class attributes.

Each callback returns what it decided (an `rpio_observation.outcomes` object
naming the Knowledge objects the decision rests on), names, for every event it
publishes, the Knowledge objects the event is about, and marks the provider
boundaries of services SV-01..SV-10 (budgets MF-03-01..10; SV-10 is the
terminal provider: Execute on success, Plan or Legitimate on abort). Nothing
here depends on observation: when a node's configuration carries
`Observation_Config`, rpclpy journals its callbacks, Knowledge access, service
boundaries and publications (classic reference journal, `observation_schema.json`
describes the values); otherwise those calls do nothing and the outcomes are
ignored.

`Node`, `timeit_callback` and `run_dashboard` are re-exported so downstream
files (`simulation.py`, `real_main.py`) import them from here. rpclpy requires
a reachable redis server (127.0.0.1:6379 - see config.yaml; never use
"localhost", which stalls ~21s per connection on Windows).
"""

import contextlib
import logging
import os
import threading
from types import MethodType

# The dashboard reads REDIS_HOST at import time, defaulting to "localhost" -
# which Windows resolves to ::1 first and stalls ~21s per connection when
# redis only listens on IPv4. Pin it before the import (config.yaml uses
# 127.0.0.1 for the same reason).
os.environ.setdefault("REDIS_HOST", "127.0.0.1")

from rpclpy.node import Node
from rpclpy.utils import timeit_callback
from rpclpy.DashboardApp import run_dashboard

from maplek.monitor import Monitor
from maplek.analysis import Analysis
from maplek.plan import Plan
from maplek.legitimate import Legitimate
from maplek.execute import Execute
from maplek.policy import DEFAULT_ADAPTATION
from maplek.runtime import subscribe
from maplek.bindings.roles import NODE_BINDINGS
from maplek import correlation as corr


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

# Wiring helper - used by both simulation.py and real_main.py.
# ===========================================================================
def build_nodes(config, **node_options):
    """Instantiate, register and start all five MAPLE-K nodes.

    `config` is the managing-system config (maplek/config.yaml):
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
    adaptation = {**DEFAULT_ADAPTATION, **(config.get("Adaptation_Config") or {})}
    unknown = set(adaptation) - set(DEFAULT_ADAPTATION)
    if unknown:
        raise ValueError(f"Unknown Adaptation_Config keys: {sorted(unknown)}; "
                         f"valid: {sorted(DEFAULT_ADAPTATION)}")

    run_id = corr.uuid.uuid4().hex
    for name in [*(role.__name__ for role in NODE_BINDINGS), "RobotBridge"]:
        key = f"{name}_Config"
        config[key] = {**(config.get(key) or {}), "run_id": run_id}
    nodes = []
    try:
        for cls, callbacks in NODE_BINDINGS.items():
            node = cls(config.get(f"{cls.__name__}_Config"), **node_options)
            nodes.append(node)
            for param in DEFAULT_ADAPTATION:
                if hasattr(type(node), param):
                    setattr(node, param, adaptation[param])
            for event, callback in callbacks.items():
                subscribe(node, event, MethodType(callback, node))
        for node in nodes:
            node.start()
    except BaseException:
        # A partial build must not leave constructed nodes listening or
        # holding their clients.
        for node in reversed(nodes):
            with contextlib.suppress(Exception):
                node.shutdown()
        raise
    return nodes
