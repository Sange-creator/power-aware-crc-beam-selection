# G29: a cheap fallback for noisy beam search (SIMULATED, exploratory, 2026-12-26)

Five development cities, 15 towers, 8 splits, 3 m position error, 25 + 19 local sweeps. Saved traces only: no training, no new site. Run `python3 g29.py`, `python3 g29.py check` and `python3 g29.py sens` (a few seconds). Needs the traces in `../G28/matched`, made by `../G28/matched_rollouts.py`.

## 1. Independent check of Week20
New code, written without the Week20 functions, gives the same numbers: 196.1 against 132.5 readings (primary rule, 0.5 dB), 14.4 against 44.1 (random rank), 3555.6 against 2440.8 (1 dB). The proof in `SAFE_STOP.md` was read line by line and no error was found under its assumptions. Its tests and audit pass here too.

## 2. The cheap fallback
Week20 repeats all 256 beams 7 to 52 times. The shortlist fallback scans once, keeps the few beams near the top and repeats only those. At true powers from the traces it costs 311 readings on average instead of 2,304 for the same 0.5% error bound at 0.5 dB, and 1,214 instead of 8,704 at 1 dB. In brute-force tests, made-up hard cases included, misses stayed under the bound every time. It is not always cheaper: if all beams are nearly equal it costs up to about 30% more than full repeats.

## 3. Results
Readings per request (misses), network | BeamCount

| Rule | 0.5 dB, 1 per round | 0.5 dB, 4 per round | 1 dB, 1 per round |
|---|---|---|---|
| Week20 primary | 196.1 (4.6%) \| 132.5 (5.1%) | 232.1 (4.6%) \| 216.3 (5.1%) | 3555.6 (4.4%) \| 2440.8 (5.4%) |
| Week20 random rank | 14.4 (9.1%) \| 44.1 (10.6%) | 32.0 (8.7%) \| 108.7 (9.2%) | 2815.9 (8.4%) \| 2020.7 (9.3%) |
| **Random rank + shortlist** | **17.9 (8.7%) \| 21.5 (10.1%)** | **26.9 (8.3%) \| 39.0 (8.8%)** | **434.8 (8.0%) \| 229.1 (8.9%)** |
| No search, shortlist for everyone | 272.8 (0.1%) | 272.8 (0.1%) | 578.3 (0.1%) |
| Network saving with the shortlist | 16.6% [-5.6, 35.3] | 31.0% [22.1, 37.9] | -89.8% [-122, -53] |
| Cities / towers where the network needs fewer | 4 of 5 / 10 of 15 | 5 of 5 / 14 of 15 | 0 of 5 / 1 of 15 |

Marks. A (network): met in all three settings (misses at most 10%, fewer readings than no search). BeamCount misses A in the first column by 0.1 points. B: met at 0.5 dB in both settings, although the interval with 1 per round includes zero; **failed at 1 dB**.

## 4. What it means
1. **The saving of 67% to 70% in Week20 is mostly the price of the old fallback.** BeamCount falls back a little more often (0.8% against 0.03%), and each time cost 3,656 readings. With a cheap fallback for both, the saving is 17% and 31%. The larger figures should not be used.
2. **The shortlist cuts the cost at 1 dB by 6 to 9 times**, at the same guarantee.
3. **The network is not robust to 1 dB.** It was trained without noise. BeamCount, which needs no network, is better there.
4. For the network with 1 reading per round at 0.5 dB the shortlist is slightly worse than full repeats (17.9 against 14.4). The larger error budget makes it use the strict rank more often, and it almost never falls back.

## 5. Sensitivity to the error budget (looked at afterwards)
The budget 0.005 was fixed before the run. A smaller budget (0.0002 to 0.001) gives 13.8 to 14.5 readings for the network and savings of 25% to 27% (1 per round) and 37% to 39% (4 per round); a larger one (0.05) removes the saving. So the size of the saving depends on this choice, and it must be frozen before any fresh test. At 1 dB the network loses at every budget tried.

## 6. Limits a reviewer will raise
- Post hoc on development cities that were also used to choose stop settings. One network seed.
- The noise is Gaussian in dB with a known size, and the channel must stand still during the fallback (about 300 readings at 0.5 dB, up to several thousand for weak users at 1 dB).
- The 19 calibration users need trusted labels. With noisy sweeps each label has a cost and an error that are not counted here.
- The guarantee is an average over calibration draws. 3 to 7 of 15 towers have mean misses above 10% at 0.5 dB.
- Keeping the top beams and repeating them is a known idea (racing, successive elimination in best-arm search). The possible new part is its use inside calibrated stopping with a split error budget. A literature check has not been done.
