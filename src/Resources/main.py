"""Launch the managing system against a separate managed system."""
from threading import Event

from Realization.ManagingSystem.startup import build_nodes
from Realization.ManagingSystem.runtime import shutdown_nodes
from Resources.config import load_config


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
