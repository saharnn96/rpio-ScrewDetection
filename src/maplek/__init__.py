"""MANAGING SYSTEM - the MAPLE-K self-adaptation loop.

    nodes.py      Monitor / Analysis / Plan / Legitimate / Execute (rpclpy
                  nodes; require a redis server on 127.0.0.1:6379)
    messages.py   the K: knowledge classes flowing through the store
    config.yaml   deployment settings and adaptation policy
    bindings/wiring.yaml   generated event and Knowledge ports

This package adapts the managed system (`detection/`) exclusively through
the rpclpy services provided by ScrewDetectionCore.
"""
