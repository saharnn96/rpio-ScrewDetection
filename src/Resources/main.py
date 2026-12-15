"""Launch the managing system against a separate managed system."""
from threading import Event

from maplek.nodes import build_nodes
from maplek.runtime import shutdown_nodes
from screw_app.config import load_config


def main():
    nodes = build_nodes(load_config())
    try:
        Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        shutdown_nodes(nodes)


if __name__ == "__main__":
    main()
