set -e
python3 g57.py simnet; python3 g57.py simgp; python3 g57.py choose
git add g57.py go.sh FROZEN.json PROTOCOL.md; git commit -qm "G57: batch sizes and price frozen from simulated development towers" -- . ; git push -q
python3 g57.py net; python3 g57.py ordernet; python3 g57.py gp; python3 g57.py ordergp; python3 g57.py score
