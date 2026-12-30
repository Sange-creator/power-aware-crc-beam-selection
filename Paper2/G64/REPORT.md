# G64 · Site 6 direction correction

MEASURED, exploratory, 2026-12-30. Protocol committed in 3a677fd. Independent paper validation pending.

We reversed the bearing input for C1 and C2 using the physical orientation established in G63. We held that orientation fixed even for shorter contexts. The reduced-budget results therefore assume a known array direction. We reused the frozen searches, the recorded 1 dB definition and the original drive splits. Both towers count together as one of six sites. For pooled thresholds we recalculated every receiving site. All original results remain available.

## Changes for the paper agent

Values below are six-site means. The [summary](summary.txt) also gives Site 6 separately. See [checks](checks.txt) for rankings and counts.

| Mixed drives | Readings before → after | Misses before → after |
|---|---:|---:|
| Network, one beam | 3.87 → 3.72 | 9.92% → 9.60% |
| BeamCount, one | 4.07 → 3.80 | 9.73% → 9.35% |
| GP-EI, one | 5.46 → 5.12 | 9.91% → 9.54% |
| GP-UCB, one | 5.66 → 5.29 | 9.98% → 9.69% |
| GP-UCB, four | 6.86 → 6.60 | 9.56% → 8.81% |
| Network, four, common length | 8.09 → 7.88 | 4.90% → 4.61% |

- Appendix C, real-site table, rounds and one-beam comparison. The one-beam saving over BeamCount falls from 5.0% to 2.3% (95% site bootstrap −7.9 to 11.2%). The 10% mark still fails. Four-beam network and GP-EI reproduce G63 at both towers. First-round service rises from 76.0% to 77.3% and from 54.5% to 58.2%, respectively. The network saves 35.0% against a common length.
- Supplement, fewer sweeps. With three context and 19 calibration sweeps, GP-EI moves ahead of the network, 7.66 vs 7.82 readings. GP-UCB leads at 7.51. The network leads the other seven budget combinations. With nine calibration sweeps the list becomes its closest rival at all four budgets.
- Ablations and training cities. Removing matching or attention costs 0.7% or 2.5% more readings. Training on one ideal signal costs 37.9% more. Three cities cost 3.8% more than 23. The 10% city effect still fails.
- Copied thresholds appendix. Pooling other measured towers at 10% raises mixed calibration-user misses from 10.85% to 11.40% (worst 20.79%), first-sweep recorded order from 17.41% to 18.59%, and renewed from 16.25% to 17.29%. At the simulated 5% level the main, no-Tempe, three-city and ideal networks miss 4.92%, 4.87%, 5.35% and 4.73% on mixed calibration users. These are distinct from the held-out mixed test users.
- Supplement, recorded order and cost. At ten requests per drive and 14 readings per round the renewed 5+4 network costs 28.89 (was 28.96) with 10.57% misses. Unrenewed 8+4 GP-EI costs 27.73 (was 28.01) with 8.93% misses, worst 12.25%. The first cheaper integer workload for the renewed network moves from 12 to 13. Zero of ten configurations clear both original G59 criteria. The renewed variable tree moves from 25.98 to 26.21 and 19.26% to 18.50% misses. Renewed BeamCount still stays within 12% at two sites.
- Supplement, loss and modeled rate tables. Mean recorded loss moves from 0.349 to 0.340 dB for the network, 0.373 to 0.357 for GP-EI and 0.242 to 0.221 for the climbing list. Network rate wins remain 0, 9, 10 and 0 of 12 modeled cases at round costs 0, 7, 14 and 28. With free rounds, 9 intervals against the climbing list fall below zero (previously 7), one above. Rate is modeled only.

## Reproduction

From Paper2/G64 with the original local data, checkpoints and cached plays available, run in order:

    python3 replay.py
    python3 batch.py
    python3 score.py
    python3 checks.py

Wall times 72, 529, 40 and 13 seconds on M1. One replay with up to three CPU workers and one network worker. An initial split-by-split network attempt stopped after 105 seconds for batching. Its partial trace was excluded. An early scoring attempt stopped awaiting traces. The complete scoring and checks passed. The workspace moved during the run. Git history confirmed the protocol in the relocated repository.

Use a clean G64 output directory for a fresh run. The scripts skip cached jobs. G37 splits use seed 1301 and indices 0–99, G40 subsets [40,i] for i=0–9, recorded windows use G44 draws 0–9 on C1/C2, checkpoint indices 0–2, and bootstrap seed 0 with 4,000 draws. No training or tuning. G48 rates recomputed from individual plays agree with the tables at costs 0 and 14. The full-budget comparison agrees across both code paths.

[table.npz](table.npz) contains site arrays, original comparisons suffixed _old and network runs suffixed _runs. gp denotes GP-UCB, ei denotes GP-EI. Recorded-order keys end in 0 for no renewal or 1 for renewal. [results.csv.gz](results.csv.gz) records corrected later-drive means. Raw replay caches stay local. Earlier historical comparisons before the scenario 3 repair and scenario 41 are outside this replay.
