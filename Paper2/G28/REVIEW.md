> **2026-12-26 update.** The 48% reduction used the former rival. See [matched results](../../history/Week20/REPORT.md) for BeamCount, corrected single-beam selection and charged terminal repeats. Historical noisy numbers below are withdrawn as evidence of reliability.

# G28 status and strict review (SIMULATED, development only, 2026-12-25)

**Paused by the owner.** Nothing is frozen and the four test cities have not been touched by this model. One model exists (`v1`, one seed, trained without reading noise). The noise-aware run `v2` was stopped at about 1,000 of 14,000 steps and is lost.

## Result so far: five development cities, 15 towers, 25 + 19 sweeps, 3 m error
| Method | Readings | Misses |
|---|---|---|
| **New model, stops per user** | **10.7** | 8.9% |
| New model, one length for all users | 13.9 | 9.1% |
| Kernel order, stops per user with boosted trees | 20.4 | 10.2% |
| Kernel of G11, one length | 25.5 | 8.9% |
| Hybrid | 27.5 | 8.8% |
| Sequential Bayesian vote | 64.6 | 10.3% |

58% fewer than the kernel [52, 64], 48% fewer than the best rival [38, 56], fewer at 15 of 15 towers (bootstrap over cities and towers; five cities are few). These are development numbers: the cut by reading count was chosen on the same cities, so they are optimistic.

## Side checks (`sidecheck.py`, `noise.py`), 4 splits per tower
| Check | New model | Kernel + trees | Kernel | Reading |
|---|---|---|---|---|
| As is | 11.6 | 21.0 | 29.9 | |
| Unread powers replaced by garbage | same to 2e-7 | | | no leak |
| 0 local sweeps | 19.0 | 60.4 | 49.0 | much of the gain needs no local map |
| 6 local sweeps | 14.8 | 28.7 | 34.5 | |
| Positions shuffled | 28.6 | 61.0 | 47.3 | worse, but misses stay at 9.8% |
| Noise floor 10 dB higher | 14.8 | 58.0 | 26.0 | gain stays |
| 4 readings per round | 19.2 | | | about 5 rounds |
| 8 readings per round | 24.6 | | | about 3 rounds |

With 0.5 dB reading noise: 18.3 against 37.4 for kernel + trees. With 1 dB: 83 against about 115, so every method breaks down. (These two were scored with a full scan counted as a success, which is wrong with noise; the scoring is fixed, the numbers are not rerun.) The stopping rule agrees with brute force in 300 of 300 cases and misses 10.2% (standard error 0.2) with useless scores.

## What a strict reviewer would say, most serious first
1. **"You beat rivals that do not know the antenna."** With 256 beams from 64 antennas, neighbouring beams overlap heavily and a few exact readings nearly reveal the direction. A search that knows the beam shape and updates a posterior over the direction (posterior matching) needs no training. **It has not been tested. If it comes close, the main claim falls.** The good result with 0 local sweeps makes this suspicion stronger.
2. **"Noise-free readings."** The gain holds at 0.5 dB and the whole problem collapses at 1 dB. The noise level must be justified, and the 1 dB target may have to be relaxed.
3. **"Ten rounds of feedback."** The new model waits for each reading. Kernel and fixed searches need 2 to 4 rounds. With equal rounds (8 per round) it needs 24.6 readings, close to the kernel's 25 to 30. **In rounds as well as readings the advantage may vanish.** Both must be on one plot.
4. **"Simulation only."** On measured sites, sequential networks gained 2 to 3 readings and lost that under noise (BM/E9). Nothing shows that the new gain carries over.
5. **"The test cities are not fresh."** Pokhara and the other three were opened by earlier methods. A top venue will want locked cities, once, by protocol.
6. **"The guarantee is only an average."** 4 of 15 towers have a mean miss above 10% (highest 14.5%), with 8 splits each. The rule holds on average over calibration draws, not for each tower, user group or time.
7. **"Known parts."** Transformers for sequential beam alignment (Zhang, Yu, Zhu, Evans, SPAWC 2025), calibrated early stopping (arXiv 2402.00857) and conformal risk control exist. The new part is learning from local sweeps plus readings in one model, with a calibrated stop at a new site. For ICML this needs more than an application; a wireless journal fits better today.
8. **"One seed, one simulator family at test time."**

## Is the project on track?
Yes, for the first time since G11: this answers the owner's original question. The useful finding is that **knowing when to stop costs more than ranking**: the kernel would need about 7 readings with perfect stopping, against 25.5.

## Order of work when it resumes
1. The antenna-aware rival (item 1). No long training needed. **Stop rule: if it is within 10% of the new model, the network claim is dropped.**
2. Readings against rounds, all methods on one plot (item 3).
3. Only then the noise-aware model, three seeds, blind ablation, freeze, four Nepal cities.
4. Measured sites (used, exploratory). Locked cities last, with the owner's approval.
