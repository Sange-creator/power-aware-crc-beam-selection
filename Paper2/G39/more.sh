#!/bin/sh
# one more refining round, freeze by a pushed commit, tests, then ../G40
set -e
for K in 64 256; do for k in 6 7 8; do python3 g39.py tune $K $k 100 & done; wait; python3 g39.py trees $K; done
python3 g39.py sim
shasum -a 256 ei.py g39.py ei64.pkl ei256.pkl cut64.json > FROZEN
git add . && git commit -qm "G39: rival tuned on simulated training towers and frozen before the tests" -- . && git push -q
sh run.sh test
cd ../G40
for x in net gp score; do python3 g40.py $x; done
