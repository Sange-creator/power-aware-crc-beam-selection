# G31 report: the frozen search network in four unseen cities (SIMULATED)

## Verdict: passed. All four marks are met.
A network trained in other cities, frozen beforehand, finds a beam within 1 dB of the best in Pokhara, Biratnagar, Bharatpur and Butwal with misses below the 10% limit and **37% fewer readings** than the best rival at 1 dB noise (4 readings per round), and 46% fewer at 0.5 dB.

[Protocol](PROTOCOL.md) and 42 file hashes were pushed before the run (commit 1a4a3ba). Run once on 2026-12-27; nothing was changed afterwards. 18 towers, 25 local sweeps, 19 calibration users, 3 m position error.

| Mark | Wanted | Found |
|---|---|---|
| 1. Misses | at most 10.0% with noise, 10.4% without | 9.2%, 8.3%, 9.5%, 8.8%; 9.9% without noise |
| 2. Main: 1 dB, 4 per round | 10% fewer readings, interval above 0, 3 of 4 cities | **37.0% [26.4, 46.5], 4 of 4 cities**, 17 of 18 towers |
| 3. 0.5 dB, 4 per round | the same | **46.0% [42.4, 49.8], 4 of 4**, 18 of 18 |
| 4. Each training run alone, main setting | fewer than the rival | 44.8%, 27.1%, 39.0% |

## All settings, 25 local sweeps
Readings per request. The rival is the BeamCount version and stopping setting with the fewest readings *in these cities*, chosen afterwards, so the comparison favours it.

| Setting | Network (mean of 3) | its three runs | Best rival | No search | Saving, 95% interval |
|---|---|---|---|---|---|
| no noise, 1 per round | 12.4 | 12.6 / 12.5 / 12.0 | 15.1 | 256 | 18.3% [10.6, 24.1] |
| 0.5 dB, 1 | 15.4 | 15.0 / 15.3 / 15.7 | 23.4 | 273.5 | 34.4% [24.9, 40.9] |
| 1 dB, 1 | 63.2 | 56.6 / 72.7 / 60.3 | 83.0 | 512.3 | 23.9% [10.2, 35.1] |
| 0.5 dB, 4 | 24.0 | 23.1 / 24.2 / 24.8 | 44.5 | 273.5 | 46.0% [42.4, 49.8] |
| **1 dB, 4** | **95.4** | 83.5 / 110.3 / 92.3 | **151.3** | 512.3 | **37.0% [26.4, 46.5]** |

Without noise the older methods need more: tuned kernel 28.8, Hybrid 31.8, free search 52.1.

## Few or no local sweeps (main setting, no mark)
| Local sweeps | Network | runs | Best rival | Saving |
|---|---|---|---|---|
| 25 | 95.4 | 83.5 / 110.3 / 92.3 | 151.3 | 37.0% [26.4, 46.5] |
| 6 | 139.1 | 121.6 / 167.9 / 127.6 | 224.2 | 38.0% [29.0, 47.5] |
| 0 | 172.3 | 133.3 / 227.6 / 156.1 | 266.7 | 35.4% [27.7, 43.7] |

The 19 calibration sweeps are still needed in all three rows. The gain does not depend on having many local sweeps, and local sweeps still help: 25 of them save 77 readings per request, so they are paid back after about 83 requests.

## Where the saving comes from (added 2026-12-27, computed from `result.npz`)
A fallback costs well over 1,000 readings at 1 dB, so its price matters. Readings split into search and fallback:

| Setting | Network: search + fallback | Best rival: search + fallback | Saving in the search part alone |
|---|---|---|---|
| 0.5 dB, 1 | 14.8 + 0.5 | 18.7 + 4.7 | 21% |
| 1 dB, 1 | 22.4 + 40.7 | 31.0 + 52.0 | 28% |
| 0.5 dB, 4 | 22.4 + 1.7 | 35.0 + 9.5 | 36% |
| **1 dB, 4** | 28.5 + 66.9 | 48.5 + 102.8 | **41%** |

At 1 dB about two thirds of all readings are fallback, for both methods. The network is ahead in both parts, but the totals depend on how the fallback is priced: a cheaper one would change them.

## Checks
- `recheck.py`, with separately written stopping, fallback and averaging and other random draws: 80.8, 111.1 and 96.5 readings for the runs and 148.8 for the rival (35% fewer), misses 8.7% to 9.1%.
- All frozen files still match their hashes.
- With noise, no tower has mean misses above 10% for the average of the runs; the highest single-run tower is 10.1%. Without noise 3 of 18 towers are above 10%, the highest 10.3%, where the bound itself is 10%.

## What it does not show
1. **Nothing here is measured.** One simulator made all test cities.
2. **Not a fully fresh confirmation.** Older methods had opened these cities (G9 to G11, Week 18). This network and its rival had not been run there.
3. **Four cities in one country**, 9 of 18 towers in Pokhara. The interval redraws cities, but four are few.
4. **Training luck matters at 1 dB.** Run 1 saves 27% where run 0 saves 45%. At 1 dB with 1 reading per round run 1 alone is not certain (12.5% [-5.7, 27.9]), and neither is run 1 without local sweeps (14.7% [-0.4, 32.2]).
5. The saving is smaller than in the development cities (32% to 54% there by the same kind of comparison in the main setting; about 25% there against 18% here without noise). Use the numbers of this report.
6. Noise is Gaussian with known size, the channel stands still, and the 44 sweeps per tower (11,264 readings) are taken as noise-free and not counted.
7. The 10% is an average over calibration draws and users, not a promise for one tower with one draw.
8. Rounds in the main setting: 7.2 against 12.3 (9.4 at the rival's preset cut).

## Files
`summary.txt`, `result.npz`, `FROZEN`, `recheck.txt`, `play_*.log`. Run time: 56 minutes for the three networks, alongside 48 minutes for the rivals, on an Apple M1. The four cities are now used up for this method.

**Note on `PROTOCOL.md`.** Commit 3369d75 replaced this file by mistake with the protocol of another test (now in `Paper2/STRESS_G30/`), written by a second session working in the same folder at 13:44, after the test and its report. The original of commit 1a4a3ba was restored the same day and matches its hash in `FROZEN`.
