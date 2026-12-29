# G55 · One round, sized for each request

**MEASURED, exploratory. Run 2026-12-29.** Protocol and Amendment 1 were committed before the frozen run (d099c95). Sites F, H and C were used by earlier work, so this is not a confirmation.

## Answer
On F, H and C the new method costs **19.6** against **22.6** for the tuned one-round list, at a feedback cost of 14 readings per round (13% less). **It does not count as beating the list:** the modeled rate was higher in only 8 of the 12 cases, and nearly all of the gain comes from one site.

| Frozen run, cost at 14 | F | H | C | Mean | Mean misses |
|---|---|---|---|---|---|
| **New, one round, own length** | 19.18 | 19.93 | 19.68 | **19.60** | 10.07% |
| Same ranking, one common length | 19.70 | 20.70 | 20.52 | 20.31 | 8.68% |
| New, second round if needed | 20.29 | 23.26 | 22.19 | 21.91 | 6.68% |
| G51 list, tuned on A, B, E | 19.67 | 19.89 | 28.20 | 22.58 | 9.11% |
| Network, 4 per round | 22.92 | 23.80 | 20.94 | 22.55 | 7.81% |

## Marks
| Mark | Result |
|---|---|
| Mean cost at 14 lower | Met: -2.99, splits redrawn [-3.36, -2.59]. This interval holds for these three sites only |
| Misses at most 10% plus 2 standard errors (0.61) | Met: 10.07%. F alone 10.75% |
| Lower at 2 of 3 sites | Met: F and C. H is 0.04 higher |
| Higher modeled rate at 14 in all 12 cases | **Failed**: -1.35% to +2.63%, lower in 4 |

## Development sites A, B, E
| Version | A | B | E | Mean cost at 14 |
|---|---|---|---|---|
| V1, simulation only, up to two rounds | 23.86 | 38.19 | 27.14 | 29.73 |
| V2, also two measured sites, up to two rounds | 22.89 | 37.81 | 22.76 | 27.82 |
| V3, one round (Amendment 1) | 19.73 | 27.20 | 19.45 | **22.12** |
| G51 list | 21.51 | 23.58 | 23.36 | 22.82 |

V3 passed the gate by 0.7 and loses clearly at B.

## What it says
1. The planned idea, a second round when needed, **failed** in both versions. The revision to one round was made after seeing A, B and E.
2. The gain at C is mostly a failure of the list: settings tuned on A, B and E need 14.2 readings there. At F and H the two are equal.
3. The method allows about one point more misses than the list, and its beams lose 0.05 dB more on average. That is why it loses rate when little time is at stake.
4. V3 is trained on simulation **and** on measured beams of A, B and E. It is not the simulation-only network of the paper.

## Limits
Used sites, and only three. The interval above redraws splits, not sites; over sites the standard error is about 2.8.
Found by the audit (repaired on development sites in [G56](../G56/REPORT.md), no effect): the two halves used to train the later trees share towers and sites (`g55c.py:172`), so the length model may be overconfident; development folds take the direction slope partly from the left-out site; the older one-round list costs 21.8 at C, so the rival's 28.2 there is poor transfer of its settings (on average the older list is worse, 25.4).

## Recorded order and time (Amendment 2, run after the reviews)
**Corrected 2026-12-29 (E39):** Site B was repaired twice in the first run. Old table: `../G57/lag_twice/g55_order.txt`. Common length now passes the mark (5 of 6, was 4).

| One new sweep per drive | A | B | E | F | H | C | Mean misses | Within 12% | Readings |
|---|---|---|---|---|---|---|---|---|---|
| Trees, own length | 12.9 | 14.1 | 13.6 | 50.3 | 11.6 | 13.2 | 19.3 | **1 of 6** | 5.6 |
| Trees, common length | 11.4 | 11.3 | 9.4 | 41.7 | 9.5 | 10.5 | 15.6 | 5 of 6 | 6.6 |
| G51 list | 10.7 | 12.4 | 8.8 | 56.3 | 9.0 | 7.4 | 17.4 | 4 of 6 | 8.1 |
| Network (G44) | 12.2 | 11.7 | 10.9 | 24.2 | 8.2 | 9.8 | 12.8 | 4 of 6 | 5.2 |

**Mark (5 of 6): met by the common length only.** Without new sweeps the methods keep 12% at 1, 1 and 2 of 6. F has only four later drives. Median time per request, one thread: trees 3.04 ms, list 0.09 ms.

So the length per request is the weak part: it saves 0.7 readings and is the least stable over time.

Files: `g55.py` (V1, V2), `g55c.py` (V3), `frozen.py`, `frozen.txt`, `dev_V*.txt`.
