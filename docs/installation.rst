Installation and development
============================

Install the checkout and run its hardware-independent characterization tests::

   uv sync --locked
   uv run pytest tests/test_managed_core.py tests/test_observation_codec.py

The locked environment includes the Adaptive Platform fork that supplies
rpclpy and rpio_observation. To run the full CI test suite locally, start a
dedicated Redis server and point the tests at it::

   SD_TEST_REDIS=127.0.0.1:6379 uv run --locked pytest tests

With the platform installed, start the simulation with::

   uv run screw-detection-sim --ticks 24

The light-box and field entry points are screw-detection-lightbox and
screw-detection-real. Build the distributions and documentation with::

   uv build
   uv run sphinx-build -W -b html docs docs/_build/html
