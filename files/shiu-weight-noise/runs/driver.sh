#!/bin/sh
# Published copy: the absolute paths of our machine are replaced by <repository> and <run directory, $Q080_RUN>.
# Q-080: one fresh process per draw (joblib/loky workers otherwise live and grow across draws).
# 1) wait until A2 is done, then stop the long-running process 59238 (it may have begun A3; run_draws resumes).
# 2) run the remaining planned draws, then the addendum, each with --only (stopping times are checked inside).
D=<repository>/research/q-080-shiu-weight-noise
PY=<run directory, $Q080_RUN>/.venv/bin/python
while [ ! -f $D/results/draws/A2.csv ] && kill -0 59238 2>/dev/null; do sleep 20; done
sleep 5
if kill -0 59238 2>/dev/null; then
  pkill -TERM -g 59238; sleep 5; pkill -KILL -g 59238
fi
cd $D
$PY -c "import run_draws as r; r.log('process change (protocol change 3): after A2 the long-running process was stopped; from now on each draw runs in a fresh process (driver.sh), because the joblib workers are reused across draws and had grown to 1-3 GB each')" 
for d in A2 B1 A3 A4 C2 A5 B2 A6 A7 C3 A8 B3 F1 H1 F2 H2 F3 H3 F4 H4; do
  $PY run_draws.py --only $d
done
