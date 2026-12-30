# Reproducing the numerical checks

From the root of a clean checkout with Python 3 and NumPy, run

```sh
python3 paper/unseen/checks.py --verify
python3 Paper2/G65/audit.py
python3 Paper2/G65/summarize.py --verify
```

These commands read tracked files only. The first reproduces draft 13's
checks.txt including the historical values that used the original Site 6
orientation. Its small check_inputs.npz contains tower means of first-round
misses and AUC and site means of modeled rates for four round prices. It
checks the two overlapping price settings against G48. The second checks
the main table, extra stored claims and corrected G64 controls. It verifies that draft 14 uses full precision before rounding. The third recomputes G65 from
results.csv.gz, compares 1 dB controls by site and checks summary.txt.
All three commands exit with an error on unexpected discrepancies.

For the original first-round and rate calculations, use
`python3 paper/unseen/checks.py --raw --verify` with G37, G39 and G48
local traces and plays, the original measured datasets and local environment.
This recomputes the aggregates and compares them with the public inputs.

## Replaying searches locally

Run in a clean G65 experiment directory inside this repository with
the project's existing data, cached models, simulation development
tasks and Python environment. The commands below are relative to G65.
They require the same local assets as G37, G39, G48 and G63. The network
and rival scripts cache completed arrays locally. Use an empty output
directory in a separate checkout to avoid mixing different runs.

```sh
python3 experiment.py
python3 mixed_drives.py
python3 baselines65.py
python3 summarize.py --export
```

The first command computes the network's simulated cutoffs and recorded
windows. The second uses those cutoffs on mixed drives. The third runs
the competitors. The fourth aggregates results and writes the CSV and
summary. The public CSV contains means over model seeds and, for recorded
drives, repeated draws. It contains no coordinates or raw powers.
Arm mixed uses split indices 0–99. Order and renewed use zero-based
later-drive indices within each tower. Within a tower average the rows,
then combine C1/C2 equally, then average the six sites.

The original two columns score 1 dB decisions at 1 dB. Frozen half scores
those decisions at 0.5 dB with identical readings. Recal half uses 0.5 dB
for calibration and evaluation. The threshold labels copy10, copy5,
copy2 and copy1 refer to simulated calibration levels in percent. Local
uses the second of 19 ordered scores and strict uses the first. For lists
and fixed search the local cutoff is the 18th of 19 required lengths.
GP-EI is ei, GP-UCB is gp, and the numerical suffix is the batch size.
The list climbs to a neighboring peak and one uses a single round.
