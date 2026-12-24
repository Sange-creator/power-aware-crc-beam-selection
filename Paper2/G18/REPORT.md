# G18 report: which part of Lookup matters (MEASURED, exploratory, 2026-12-24)

## Outcome: the position map is Va et al.'s in substance; the first grid and the climb do most of the work
Mean readings over the six used sites, 25 + 19 sweeps, 10% target, random splits. Misses average 7 to 9%.

| Ordering | No grid, no climb | Climb only | Grid only | Grid and climb |
|---|---|---|---|---|
| 5 m bin, mean power (Va's AvgPow) | 17.5 | 12.8 | 13.0 | **8.3** |
| 5 m bin, how often strongest (after Va's MinMisProb) | 17.3 | 12.6 | 13.0 | 8.3 |
| Soft weights, mean power (Lookup) | 19.0 | 13.6 | 12.7 | **8.4** |
| *Chosen fixed search, no position (G15)* | | | | *11.3* |

- **By the reading rule, credit goes to Va et al. for the map.** Their best variant per site, picked with hindsight, needs 8.16 readings against 8.36 for Lookup. Soft weights bring nothing on average.
- **A plain calibrated position list is worse than a simple fixed search** (17.3 to 19.0 against 11.3). Position pays only together with an even first grid and a climb to the stronger neighbour. The grid protects against a wrong map; the climb finds the peak near a good beam.
- In drive order with one sweep per drive the picture is the same (Lookup 8.0, bin 8.0; without grid and climb 16 to 17). There Lookup misses a little less on average (10.5% against 11.5%), which is within what F alone can cause.

## Correction during the run
The first run stopped at its own check: the soft-weight variant broke ties differently from Lookup (at most 0.014 readings in a split). It now calls the exact Lookup function. No result had been printed before the change.

## Limits
Va et al. used about 250 sweeps per bin and simulated channels; here a bin holds a few sweeps. The drive-order part used 10 draws. Seen on used sites; the lead method was fixed as Lookup beforehand.
