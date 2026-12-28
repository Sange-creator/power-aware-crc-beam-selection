# G41: calibration when nothing is known exactly (SIMULATED, exploratory)

2026-12-28. [Protocol](PROTOCOL.md) pushed before code and results. Fifteen towers in five used cities, 256 beams, 4 per round. Until now our noisy tests gave the station the true beam powers of its 19 calibration users and noise-free context sweeps. Here it has only noisy readings, and every reading is counted.

## Outcome: works at 0.5 dB, expensive at 1 dB. One mark failed
| Noise | What the station knows | Network, readings (true misses) | Fallback used | GP-EI | Network against GP-EI | Readings spent on the site first |
|---|---|---|---|---|---|---|
| 0.5 dB | true labels, noisy context | 14.2 (9.4%) | 0.1% | 15.4 | 8% fewer [0, 16] | |
| **0.5 dB** | **measured labels, 16 repeats (main)** | **14.9 (8.9%)** | 0.2% | 15.9 | 6% fewer [-2, 14], unclear | 18,800 |
| 1 dB | true labels, noisy context | 27.7 (8.4%) | 1.6% | 25.1 | 10% more [-5, 27], unclear | |
| **1 dB** | **measured labels, 16 repeats (main)** | **89.8 (5.8%)** | 9.3% | 80.5 | 12% more [-11, 44], unclear | 18,800 |
| 1 dB | measured labels, 64 repeats | 33.6 (7.9%) | 2.3% | 29.5 | 14% more [-2, 32], unclear | 33,700 |

## Marks
| Mark | Result |
|---|---|
| 1. True misses at most 10% | **met**: 5.8% at 1 dB, 8.9% at 0.5 dB; highest tower 9.6% |
| 2. At most 10% more readings than with true labels | **failed at 1 dB (+225%)**, met at 0.5 dB (+5%) |

## What it means
1. **The miss target survives.** Mistakes in the labels are almost all on the safe side. The chance that a user is truly missed while the label says "good" (the slip, which is added to the 10% bound) is 0.5% or less in the two main cases and at most 0.55% in all 24.
2. **Strong noise makes labels the bottleneck.** With 16 repeats an average still has an error of 0.25 dB, close to beams that lie near the 1 dB line. A good beam called bad anywhere on a user's path lowers the threshold. In about 4% of the calibration draws the fallback itself seems to fail too often and the certified one (about 1,100 readings) is used for everyone; that alone is about half of the 90 readings.
3. **More repeats repair it, at a price.** 64 repeats give 33.6 readings, 21% above true labels. They cost 14,900 readings more per site and are worth it after about 260 users. This setting was in the protocol as a side case; preferring it is a choice made after seeing the results.
4. **More candidate beams do not help.** Reading 8, 16 or 32 of the strongest beams gives nearly the same result. The number of repeats decides.
5. **Paid back quickly in every sensible case.** Against the fallback alone (320 readings per user) the whole cost of the site is recovered after 62 users at 0.5 dB and 72 (16 repeats) or 116 (64 repeats) at 1 dB.
6. **Against us:** the lead of the network over GP-EI at 0.5 dB with 4 beams per round was 10% [2, 19] with noise-free context. With noisy context it is 8% with an interval that touches zero, and with measured labels too it is unclear. The paper must say so. One beam per round was not repeated here.

## Checks
- New code against the stored traces of G36 and G39, noise-free context: success marks identical in all 60 files. The miss chance differs for 3 users of the network (up to 0.13, GPU rounding changes a pick) and by nothing for GP-EI.
- [recheck.py](recheck.py), plain loops, own noise, no shared scoring code: network run 0 gives 88.2 readings and 5.9% misses at 1 dB (main code 83.5), 14.3 and 9.0% at 0.5 dB (14.5). GP-EI with cut 0.1: 77.5 and 16.1. The certified fallback has a fixed cost there, so equality is not expected.

## Limits
Used cities, simulated. Gaussian noise in dB, independent between readings. The channel stands still for 650 (16 repeats) to 1,440 readings (64 repeats) per calibration user, which a moving user will not allow; calibration would need parked users or a survey device. GP-EI has its best cut chosen on these cities, the network has not.

Files: `g41.py`, `summary.txt` (all 24 label settings), `table.npz`, `recheck.txt`. Traces are not in git: `python3 g41.py play gp`, `play net`, `score`, 8 minutes together.
