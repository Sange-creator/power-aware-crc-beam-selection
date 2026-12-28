#!/bin/sh
# One job at a time. Finished runs are skipped, so it can be started again.
cd "$(dirname "$0")"; M=../../Sim/out/g28_models/g45
for v in c3 c23 c8 c23one; do for s in 0 1 2; do [ -f $M/$v/g33_$s.pt ] || python3 g45.py train $v $s > train_${v}_$s.log 2>&1; done; done
for v in c3 c8 c23 c23one; do [ -f trace_64_${v}_C2.npz ] || python3 g45.py play $v > play_$v.log 2>&1; done
python3 g45.py score > score.log 2>&1
