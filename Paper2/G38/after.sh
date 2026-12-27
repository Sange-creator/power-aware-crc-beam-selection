#!/bin/sh
# waits for the training lane (pid $1), then plays and scores everything, one job at a time
while kill -0 "$1" 2>/dev/null; do sleep 10; done
for v in nomatch noattn plain; do python3 g38.py play64 $v || echo "FAILED play64 $v"; done
python3 g38.py score64 || echo "FAILED score64"
for v in clean withheld strongest; do python3 g38.py play256 $v || echo "FAILED play256 $v"; done
python3 g38.py score256 || echo "FAILED score256"
