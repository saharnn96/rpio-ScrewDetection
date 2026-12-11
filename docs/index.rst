RPIO Screw Detection
====================

The managed system captures images and detects screws. The managing system monitors
detection uncertainty and decides when to switch models.

.. image:: diagrams/system.svg
   :alt: RoboArch, RoboChart and AADL generate Python bindings for the MAPLE-K callbacks. The callbacks share Knowledge and use the managed system core with simulator or hardware adapters.

:download:`Edit the diagram in draw.io <diagrams/system.drawio>`

The generated bindings in ``maplek.bindings`` register each callback
and evaluate its branch guards. The callbacks read and write shared Knowledge
and send rpclpy requests to the managed core to capture a frame, detect
screws or switch models. At startup, ``simulation.py`` or ``real_main.py`` selects the adapters
and starts the same five callbacks.

.. toctree::
   :maxdepth: 2

   installation
   overview
   maple-observation-architecture
   observation-configuration
   trustworthiness
   api
   aadl
   roboarch
   robochart
