# G57 · Batch sizes chosen for the cost of a round

Written 2026-12-29 before any code was run. The owner asked for an improvement (D80 and D93 lifted for this). **Known already (G56):** on development sites A, B, E the unchanged network costs 22.4 at 14 readings per round with a first round of 6 beams, against 24.4 with 4. The network was always played with 4 per round, whatever a round costs.

**Method.** Weights, joint picks and local calibration of the paper are unchanged. New: size a of the first round, size b of later rounds, and the price c per reading in the stop score. They are chosen **only on the 15 SIMULATED development towers** at a given round cost: a in 2, 3, ..., 10; b in 2, 4, 6, 8; c in 0, 0.05, 0.1, 0.2, 0.4. Smallest mean of readings + cost x rounds, three training runs together. Chosen for a round cost of 14 (main) and 28. Limit 48 readings, then a full scan, counted as one more round.

**Rival treated alike.** GP-EI gets the same choice of a, b, c on the same towers.

**Test, MEASURED, exploratory (used sites), once with the frozen choice.** All six sites, 100 splits of G37, three training runs. Development sites A, B, E have been seen with this idea; F, H, C have not.
1. **Primary (F, H, C, cost at 14):** mean cost below the tuned list of G55 (22.58), lower at 2 of 3 sites, misses at most 10% + 2 SE.
2. **"Beats the list":** 1, and mean cost below the G51 list at A, B, E (22.82), and a higher modeled rate at 14 in all 12 cases for the six-site mean.
3. **Recorded order**, windows of G44, never renewed and one new sweep per drive: at most 12% misses at 5 of 6 sites with renewal.
Reported without a mark: GP-EI with its own choice, the trees of G55, costs at 0, 28, 56, 112, 224.

All outcomes are reported. No second choice of a, b, c is made.
