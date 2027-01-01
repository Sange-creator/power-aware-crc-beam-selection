# E8 report: untuned ranker against the best simple search

**Date:** 2026-12-23. **Protocol:** [PROTOCOL.md](PROTOCOL.md), committed before the code.
**Data:** MEASURED dev scenarios 1, 2, 3, 4, 7. **Development evidence only.** No locked or College Ave data was loaded.
**Files:** [e8.py](e8.py), [summary.txt](summary.txt), [results.csv.gz](results.csv.gz), [check.txt](check.txt), [fair.txt](fair.txt). Runtime 30 s.

> **Correction note, 2026-12-23:** the numbers stand, two conclusions do not. The loss at tower E came from how the network was trained ([E9](../E9/REPORT.md)). The 13-reading search depends on its grid start ([Review 4](../REVIEW4/REVIEW.md)). See ERRATA E21–E23.

## Result: the gate failed at every tower

The network (U: no local tuning, 49 calibration sweeps, 2% target) was compared with the best of 925 simple searches. The best one was picked separately per tower, in the baseline's favour.

| Tower | U: miss / readings | Best simple search: miss / readings | Saving [95% interval] | Needed | Gate |
|---|---|---|---|---|---|
| A | 0.0131 / 11.99 | 0.0097 / 13.00 | +1.01 [0.83, 1.27] | 2 | **fail** |
| B | 0.0136 / 11.16 | 0.0018 / 13.00 | +1.84 [1.65, 1.97] | 2 | **fail** |
| E | 0.0201 / 18.48 | 0.0117 / 11.00 | −7.48 [−7.85, −6.61] | 2 | **fail** |

- **E8-H1 (gate): FAIL** at all three towers. We had expected a pass at A and B, and were wrong.
- **E8-H2 (validity): PASS** at all three. This follows from theory.
- **E8-H3 (drive order): FAIL.** Savings +1.19 / +2.10 / −7.72.
- At A and B the saving is real but small, and the simple search also misses less. It takes about 2,500 and 1,400 requests to pay back the calibration.

## The simple search that wins

Read every 6th beam starting at the second (11 readings). Fit a parabola in dB through the strongest and its two neighbours, then read the 2 beams nearest the estimated peak. **13 readings, no training, no calibration.**

| | A | B | E |
|---|---|---|---|
| Miss | 0.0097 | 0.0018 | 0.0011 |

- It is the only search in the family with a miss of at most 0.02 at all three towers in 13 readings.
- Parabolic peak interpolation is a classical trick, not a new idea.
- It was the best of 925 on these towers, so these misses are somewhat optimistic. Chosen on the other two towers, it was picked for B and for E; for A, a 12-reading version was picked and missed 0.036.

## Added 2026-12-23: fixed list against calibrated list

The gate compared the **calibrated** list. With a fixed list of 2 extra beams the network reads 10 beams and misses 0.0176 (A) and 0.0169 (B); the best simple search needs 13 readings to match. That is a saving of 3 at A and B. At E it still loses. The gate result does not change (it needed all three towers), but "saves less than 2 readings" must always say "with a calibrated list". The number 2 was read off this same data.

## Where the network does help

At a very small fixed budget, A and B only (miss, network / best simple search):

| Readings | A | B | E |
|---|---|---|---|
| 9 | 0.037 / 0.280 | 0.042 / 0.190 | 0.197 / **0.097** |
| 10 | 0.018 / 0.198 | 0.017 / 0.121 | 0.178 / **0.032** |
| 11 | 0.012 / 0.103 | 0.006 / 0.066 | 0.146 / **0.012** |
| 12 | 0.008 / 0.036 | 0.003 / 0.019 | 0.107 / **0.002** |
| 13 | 0.005 / 0.010 | 0.002 / 0.002 | 0.079 / **0.001** |

Between 9 and 12 readings the network is far better at A and B, and far worse at E. The advantage at A and B is gone by about 13–15 readings.

## Checks

- A separately written per-sample loop gives the same misses for the winning searches (`check.txt`).
- U agrees with the Review 3 follow-up, which used other splits (readings 12.2 / 10.9 / 18.4).
- **Fairness (exploratory, after the gate).** The winning searches use shifted grids and U did not. With shifted grids for the network too, the best saving is +1.9 at A, +2.9 at B and −2.3 at E (`fair.txt`). These are the best of five grids, so they are optimistic. The conclusion does not change.

## What it means

By the decision fixed in the protocol, there is **no general method claim**, and the next step is the **negative evaluation paper**.

- Three claims have now fallen to simple searches: Week 12, Review 3 and E8.
- The networks and calibration work as designed. This codebook has overlapping beams, so there is little left for them to gain.

## Limits

- One small network, trained on two towers. Tower E has much weaker signals than its training towers. A network trained across signal strengths was not tested, so this does not show that no network can win.
- 64 overlapping beams from a 16-element array. With narrow, non-overlapping beams, interpolation may not work, and the answer could change.
- Development data that we have used many times.
