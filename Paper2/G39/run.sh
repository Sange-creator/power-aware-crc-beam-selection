#!/bin/sh
# run.sh tune | test : one stage after another, at most 4 processes
set -e
if [ "$1" = tune ]; then
  for K in 64 256; do
    for k in 0 1 2; do python3 g39.py tune $K $k 150 & done; wait
    for k in 3 4 5; do python3 g39.py tune $K $k 100 & done; wait
    python3 g39.py trees $K
  done
  python3 g39.py sim
else
  for x in real dev nepal; do python3 g39.py $x; done
  python3 g39.py score64; python3 g39.py score dev; python3 g39.py score nepal
fi
