#!/bin/sh
# lane.sh <beams> <variant:seed>... : trains one after another
K=$1; shift
for x in "$@"; do python3 variants.py train "$K" "${x%:*}" "${x#*:}" > "train_${K}_${x%:*}_${x#*:}.log" 2>&1 || echo "FAILED $x"; done
echo "lane $K done"
