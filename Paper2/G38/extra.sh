#!/bin/sh
# two more runs at 256 beams (PROTOCOL.md, addition of 2026-12-28), then play and score all runs
set -e
sh lane.sh 256 withheld:1 withheld:2 clean:1 clean:2 strongest:1 strongest:2
for v in withheld clean strongest; do python3 g38.py play256 $v; done
python3 g38.py score256
