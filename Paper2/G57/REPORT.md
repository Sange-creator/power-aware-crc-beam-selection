# G57 · Batch sizes chosen for the cost of a round

**MEASURED, exploratory (used sites). Run 2026-12-29.** Sizes were chosen on 15 SIMULATED development towers and committed (03a5de3) before the measured run.

## Answer
Choosing the batch size for the cost of a round helps the network everywhere, by 0.84 on average. It now **ties** the tuned one-round list. It does **not** count as beating it: the primary mark failed.

Frozen choice at 14 readings per round: first round 5 beams, later rounds 4, price 0. GP-EI: 8, 4, 0.05.

| Cost at 14 | S1 | S2 | S3 | S4 | S5 | S6 | Mean | Misses |
|---|---|---|---|---|---|---|---|---|
| **Network, chosen sizes** | 21.6 | 22.9 | 24.5 | 21.8 | 23.7 | 20.7 | **22.54** | 7.4% |
| Network, 4 per round | 22.8 | 24.2 | 25.6 | 22.9 | 23.8 | 20.9 | 23.38 | 8.3% |
| GP-EI, chosen sizes | 25.7 | 24.0 | 25.9 | 25.0 | 30.1 | 23.2 | 25.65 | 7.0% |
| Tuned list | 21.5 | 23.6 | 23.4 | 19.7 | 19.9 | 28.2 | 22.70 | 8.6% |
| Trees, common length | 20.3 | 28.2 | 21.7 | 19.7 | 20.7 | 20.5 | 21.85 | 8.5% |
| Trees, length per request | 19.7 | 27.2 | 19.4 | 19.2 | 19.9 | 19.7 | 20.86 | 9.8% |

## Marks
| Mark | Result |
|---|---|
| 1. Sites 4 to 6: mean cost below 22.58 | Met, 22.08 |
| lower at 2 of 3 of them | **Failed**: lower only at Site 6 (+2.2, +3.9, -7.5) |
| misses at most 10% + 2 SE | Met, 6.7% |
| 2. Beats the list | **Failed**, because mark 1 failed. The modeled rate was higher in all 12 cases, by only 0.1 to 0.5% |
| 3. Recorded order, one new sweep per drive, 12% at 5 of 6 sites | Met: 5 of 6, mean 10.9%. Site 4 has 20.9% |

Sites redrawn, cost minus the list: -0.16 [-3.4, 2.3]. Training runs: 22.95, 22.43, 22.24.

## Correction during the work
Site 2 was first scored with its time shift repaired twice, because two modules each repaired it (E39). This affected recorded order only. With the fault, mark 3 failed (4 of 6). It is met after the repair. Old output: `lag_twice/`.

## Limits
Used sites. The idea was seen on Sites 1 to 3 first (G56). The tie rests on Site 6, where the list transfers poorly. Trees are trained also on measured sites; the network is not. At round costs from 28 up the one-round methods are cheaper.

## Added after the review
| Recorded order, misses | S1 | S2 | S3 | S4 | S5 | S6 | Mean | Without S4 | Readings |
|---|---|---|---|---|---|---|---|---|---|
| Network, chosen sizes, new sweeps | 9.2 | 10.0 | 10.0 | 20.9 | 7.3 | 7.8 | 10.9 | 8.9 | 5.8 |
| Tuned list, new sweeps | 10.7 | 12.4 | 8.8 | 56.3 | 9.0 | 7.4 | 17.4 | 9.7 | 8.1 |
| GP-EI, chosen sizes, new sweeps | 7.8 | 7.9 | 8.2 | 12.5 | 7.7 | 5.4 | 8.3 | 7.4 | 9.1 |
| Network, chosen sizes, none | 14.2 | 15.7 | 11.1 | 23.4 | 17.9 | 8.8 | 15.2 | 13.5 | 5.3 |
| **GP-EI, chosen sizes, none** | 8.7 | 9.5 | 9.9 | 12.2 | 8.2 | 4.8 | 8.9 | 8.2 | 9.3 |

The lead of the network over the list in recorded order is mostly Site 4, which has four later drives. GP-EI with larger batches is the steadiest and reads more. Without Site 6 the network costs 1.32 more than the list on mixed drives.
