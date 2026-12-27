# Stress test of the search network (SIMULATED, 2026-12-27)

[Protocol](PROTOCOL.md) written before the tables; one tower had been seen as a code test. No training, no new city. Development: 15 towers in 5 cities. Part A2: the stored searches of the one-time test G31, 18 towers in 4 Nepal cities, looked at again, so exploratory. The G31 result stands as reported.

## In short
1. **The saving is not an artefact of an expensive fallback.** With a cheap calibrated fallback for every method, the network needs **37 readings against 68** in the Nepal cities at 1 dB, 4 per round: 45% fewer [41, 49], each training run between 44% and 47%. Under the G31 rule it was 95 against 151 (37%).
2. **The new fallback is the larger finding.** It cuts the network's readings by about 60% at 1 dB, keeps misses at 8.7%, and removes most of the difference between training runs.
3. **One real weakness: calibration labels.** If the 19 calibration users are labelled by a single noisy scan, misses stay far below 10%, but at 1 dB the threshold becomes so strict that 62% of users fall back and the network saves nothing. Labels need repeated measurements, and that cost must be counted.

## The calibrated fallback
G29 to G31 use a fallback with a worst-case proof. It costs about 1,100 to 1,200 readings at 1 dB. Here the fallback may fail: one fresh scan, then the 8 strongest beams 8 more times, 320 readings. Its failures on the 19 calibration users count against the same 10% budget as the early stops. If more calibration users fail than the budget allows, the expensive fallback is used for everyone (0.1% to 0.3% of draws when the noise is as stated). The proof is in the protocol; `test_rule.py` checks it on made-up users, highest miss 9.85% against a bound of 10%. The noise size is needed only for the expensive fallback.

It is conformal risk control on a combined loss. The principle is known (BCEA, 2606.16667, calibrates whole policies), so only this use of it for a failing fallback in beam search may be new, and a literature check is still to be done.

## Marks
| Mark | Result |
|---|---|
| 1. Claim survives a cheap fallback (1 dB, 4 per round) | **met**: 49.9%, 44.2%, 46.3% on development cities, intervals above zero |
| 2. Misses at most 10% in all five settings | **met** for the network (8.0% to 9.8%); BeamCount without noise 10.02% |
| 3. Noisy local sweeps, 1 dB | **met**: 51.4%, 45.1%, 45.6%; misses 8.5% to 8.8% |
| 4. Noisy labels, misses at most 10% | **met, against my expectation** (0.4% to 3.1%), but the saving is gone at 1 dB (-1% to -2%) and falls to 14% to 19% at 0.5 dB |
| 5. Wrong noise | **met**: told 0.5, true 1 dB: 44% to 51%; receiver noise: 28% to 30%. Misses 8.2% to 8.7% |

## Nepal cities (A2), readings (misses), 25 local sweeps
| Setting | Network, mean of 3 | Best rival (setting chosen afterwards) | Saving, 95% interval | G31 rule: network, rival |
|---|---|---|---|---|
| no noise, 1 per round | 12.4 (9.9%) | 15.2 (10.1%) | 18.4% [10.2, 24.4] | 12.4, 15.2 |
| 0.5 dB, 1 | 15.4 (9.2%) | 23.3 (8.8%) | 33.8% [24.1, 39.9] | 15.5, 23.5 |
| 1 dB, 1 | 29.8 (8.2%) | 45.9 (8.0%) | 35.1% [26.6, 41.7] | 64.8, 85.1 |
| 0.5 dB, 4 | 23.7 (9.5%) | 43.4 (9.6%) | 45.4% [40.7, 49.6] | 24.1, 44.1 |
| **1 dB, 4** | **37.3 (8.7%)** | **68.1 (8.4%)** | **45.2% [41.3, 49.2]** | 95.5, 153.4 |

Scanning everyone without a search costs 321 readings with the same help.

## Where the gain comes from
- **Ranking.** With a perfect stop the network needs 11.0 to 11.2 readings and the rival 17.1 (1 dB, 4 per round, development).
- **Fewer fallbacks.** 2.4% of users against 7.8% (Nepal, 1 dB, 4 per round).

## Does it depend on the size of the fallback? (`sens.py`, afterwards)
A bare second scan is too weak: the saving drops to 3%, because the expensive fallback is then needed half the time. With 8 x 8 or more extra readings the saving is 46% to 51% and the network needs 37 to 39 readings. 8 x 8 was fixed before the tables, but it is also the cheapest of the sizes tried. Freeze it before any new test.

## Limits
1. Everything is simulated, and the Nepal cities had been read before.
2. Labels, and whether the fallback failed for a calibration user, are true powers everywhere except the labels in B2. A trusted label at 1 dB costs about 1,100 readings with the certified fallback, so 19 of them cost about 21,000 per tower.
3. The 10% is an average over calibration draws. The highest tower in Nepal is at 9.7% for the mean of the runs in the main setting, 10.8% without noise.
4. Five or four cities are few. A t-interval on the five city means is reported next to the bootstrap in `summary_A.txt`; it does not change a mark.
5. The channel stands still during search and fallback.

## Files
`stress.py` (play, score), `fast_b.py` (part B for the networks in one pass; identical outcomes on the two towers compared), `summary_A.txt`, `summary_A2.txt`, `summary_BC.txt`, `sens.txt`, `test_rule.txt`, `play_*.log`. Traces are not in git. Scoring takes under two minutes per part.
