#!/bin/sh
# Only G28 simulated development cities. No model training or held-out reads.
set -eu
cd "$(dirname "$0")/.."
G=Paper2/G28
python3 -B "$G/test_safe_stop.py"
python3 -B "$G/test_matched_rollouts.py"
python3 -B Week20/test_audit.py
python3 -B "$G/matched_rollouts.py"
python3 -B "$G/matched_rollouts.py" --batch 4
python3 -B "$G/matched_audit.py"
python3 -B Week20/floor.py
python3 -B Week20/replay.py
python3 -B Week20/mixture.py
python3 -B Week20/check.py
python3 -B Week20/figure.py
