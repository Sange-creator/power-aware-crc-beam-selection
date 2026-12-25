# Reproducing the paper

System `python3` with numpy, pandas, scipy, torch, matplotlib (`requirements.txt`). DeepSense files as listed in `docs/DATA.md`. Apple M1, 8 GB. All seeds are in the code.

| Paper | Command | Time |
|---|---|---|
| Tables I and IV, Fig. 2 (500 splits) | `python3 Paper2/G25/more.py`, then `more.py recorded` | 2 min |
| Independent rebuild | `python3 Paper2/G25/rebuild.py`, `same.py` | 3 min |
| Lag audit; Table V; Fig. 3 | `python3 Paper2/G22/lag.py audit`, then `run` | 1 min |
| "As recorded" curve in Fig. 3 (G15 is also needed as a check) | `Paper2/G17/rolling.py run`, `Paper2/G15/rivals.py` | see reports |
| Borrowed lengths, parts (100 splits), noise, fewer sweeps, targets | `python3 Paper2/G22/rerun.py parts` (also `borrowed`, `noise`, `sweeps`, `targets`) | under 10 min together |
| Refresh every 2 or 4 vehicles, one role only | `python3 Paper2/G22/partc.py` | 1 min |
| Cause of the drift, single sessions | `python3 Paper2/G21/cause.py` | 30 s |
| Leave-one-out | `python3 Paper2/G23/loo.py` | 15 s |
| Intervals of Table I | `python3 Paper2/G27/jack.py`, then `rest.py intervals` | 5 min |
| Table II (rate model); learned rivals; Fig. 1 | `rest.py link`, `rest.py learned`, `example.py`, and rounds of feedback `rounds.py`, in `Paper2/G27` | 30 s, 3 min, seconds |
| Table III: fresh site (stored result; the program refuses a second run) | `python3 Paper2/G26/fresh.py rehearse`, `open` | 3 min, 25 s |
| Table VI | `python3 Paper2/G24/upkeep.py` | 40 s |
| Simulated cities | `Paper2/G11/REPORT.md` | see report |
| Figures and tables | `python3 paper/journal/figures.py` | |
| Check of quoted numbers, theorem | `python3 paper/journal/check_numbers.py`, `check_theorem.py` | |
| PDF | `cd paper/journal && tectonic main.tex` | |
