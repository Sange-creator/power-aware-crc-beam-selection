# G56 · What limits the search? And the reviewers' open findings

Written 2026-12-29 before any code was run. MEASURED, exploratory, used sites. The owner asked why nothing beats the tuned list. Part 1 uses development sites A, B, E only. No new method is claimed from it.

## Part 1 · Diagnosis (A, B, E; splits of G37, seed 1301, first 40)
1. **Ranking.** Cost at 14 of three rankings with one common length: G51 list, trees V3, and trees trained on all other drives of the **same site** (four groups of drives). The last is not allowed in use. It estimates what position can give at best with this kind of model.
2. **Calibration.** Each ranking with 19 users, and with the length that gives exactly 10% misses on the test users (not allowed in use).
3. **Rounds.** Network of the paper, same weights, first round of 4, 6, 8, 10 or 12 beams, later rounds of 4, price and stop as before. Is 4 per round simply the wrong size at a round cost of 14?
Reading: the largest of the three differences is called the main limit.

## Part 2 · Open review findings (all six sites, no choice made from them)
4. **Adaptive conformal inference** (Gibbs and Candes) in recorded order, for the network with 4 per round, the G51 list and both tree lists: level a <- a + g (0.10 - miss of the newest sweep), g = 0.05, start 0.10, rank floor(20 a) of the newest 19 sweeps, a full scan if the rank is 0. Mark as before: at most 12% misses at 5 of 6 sites.
5. **Rounded reports.** Strongest read beam to 1 dB, others to 2 dB steps below it, as in 5G reports; network with 4 per round, calibrated with the same rounding.
6. **Round costs** 56, 112 and 224: rate and cost of the network, G51 list, trees.
7. **Repair of the two training defects** of G55 (halves split by tower and site; direction slope without the left-out site). Development sites only; the frozen run is not repeated.
