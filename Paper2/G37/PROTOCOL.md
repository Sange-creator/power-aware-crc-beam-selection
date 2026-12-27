# G37 protocol: the measured results again without the recording fault (MEASURED, exploratory)

Written 2026-12-27 before any result of this step. Found while writing the paper: G33 to G36 load scenario 3 (site B) as recorded. Its positions lag the beams by 6 samples, about 6.5 m (found in G21, repaired in G22, erratum E30). The journal draft uses the repaired data; the search results do not. Site B is also where the copied threshold fails worst (24.7% and 28.4%), so the fault could be behind part of claim C1.

## Change
Positions of scenario 3 are shifted by 6 samples inside each drive, exactly as in `../G22/lag.py`. Sites A, E, F, H and C change only through the pointing slope and the settings learned at B. No weight, rule, cut or simulated tuning changes.

## Runs
Six used sites, 100 splits, 25 + 19 local sweeps, as in G33 to G36:
- network (three runs), 1 per round, and 4 per round with the joint picks of G36;
- BeamCount-64, 1 per round; GP-UCB, 1 and 4 per round;
- the kernel list, with settings chosen again on the repaired sites (same search as G13) so that it gets the same repair. The old settings are reported too.

Also new: the joint picks and GP-UCB are played on the SIMULATED development towers, so that a copied threshold can be tested for them as in G34.

## Marks (what the paper may say)
1. **Copied threshold (C1):** for the network at 4 per round, misses above 15% at one site or more; with 19 local users at most 10% + two standard errors at every site. If the first half fails, the paper may not say that the threshold does not carry over on measured data.
2. **Lead version (C2):** the network at 4 per round with joint picks needs at least 10% fewer readings than the list and than GP-UCB.
3. **Stop per user (C3):** at least 10% fewer readings than one common length for the same search.

The repaired numbers replace the recorded ones in the paper whatever they are. Both are shown in the report.
