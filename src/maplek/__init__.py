"""MAPLE-K managing system for screw detection.

The model generates ``maplek.bindings``. Its role builder connects the
handwritten callbacks in monitor, analysis, plan, legitimate and execute.
The callbacks use generated guards, events and service names.

Each role is an rpclpy Node. The roles exchange events and share the
Knowledge records in ``maplek.messages`` through rpclpy. They request
managed operations through ``maplek.runtime.ServiceClient``.
"""
