#!/bin/sh
# Published copy: the absolute paths of our machine are replaced by <repository> and <run directory, $Q080_RUN>.
# Q-080 addendum F: wait for the planned run (pid 59238) to end, then run the eight F/H draws.
while kill -0 59238 2>/dev/null; do sleep 60; done
cd <repository>/research/q-080-shiu-weight-noise
exec <run directory, $Q080_RUN>/.venv/bin/python run_draws.py --addendum
