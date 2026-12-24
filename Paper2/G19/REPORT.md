# G19 report: which refresh matters, other targets, intervals (MEASURED, exploratory, 2026-12-24)

## 1. Refreshing either the map or the calibration repairs Site B; doing both is shortest there
| Lookup, one sweep per drive | Neither | Calibration only | Map only | Both |
|---|---|---|---|---|
| Sites within the limit (of 6) | 4 | 5 | 5 | 5 |
| Mean misses | 14.0% | 10.3% | 9.3% | 10.0% |
| Mean readings | 7.5 | 8.2 | 8.1 | 7.9 |
| Site B: misses / readings | 24.7% / 9.2 | 10.3% / 11.4 | 5.3% / 11.9 | 10.5% / 9.9 |

F fails in all four. **Our expectation that the map alone would not help was wrong.** A likely reason: the old calibration sweeps are scored with a map from a later time, which makes them look harder and the lists longer. That is luck of direction, not a guarantee. (30 draws here, 100 in G17, hence B at 24.7% and not 29.2%.)

## 2. The claim depends on the tolerance
| Setting | Lookup safe and at least 10% shorter at | Loses at |
|---|---|---|
| 10% target, 1 dB (standard) | 5 of 6 | B |
| 5% target, 1 dB | 4 of 6 | B; E only 5% |
| 10% target, 0.5 dB | 5 of 6 | B only 2% |
| **10% target, 3 dB** | **3 of 6: fails** | B (31% more), E (5% more), C only 9% |

With a loose tolerance neighbouring beams count as good, the fixed search needs only 6 to 9 readings, and there is little left to save. We had expected the claim to hold at 3 dB and to be in doubt at 0.5 dB and 5%; it is the other way round.

## 3. Savings in drive order, one sweep per drive, block bootstrap over later drives
A 33% [29, 36], B 13% [9, 17], E 22% [19, 24], H 37% [35, 40], C 29% [28, 30]. F has 4 later drives, fewer than one block, so it has no usable interval. The rival here is the chosen fixed search with the same refresh. The intervals leave out the choice of sites and of the first 25 drives.

## Checks and notes
Neither and both equal G17 on every draw used; the standard setting equals G16. A first start of `tol.py` stopped at its own check because the number of constants had been written down wrongly (5 instead of 3); all three are the 1 dB limit.
