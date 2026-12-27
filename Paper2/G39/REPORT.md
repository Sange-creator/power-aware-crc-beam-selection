# G39: the expected-improvement rival (exploratory)

2026-12-28. [Protocol](PROTOCOL.md), code and frozen settings pushed before any test. GP-EI is the Bayesian search of G35 (same help from 25 local sweeps, tuning in simulation, learned stop, 19 local users) with another rule for the next beam: largest expected improvement, as in the published work on measured 60 GHz beams (arXiv 2512.00036).

## Outcome: it is our strongest rival. Measured mark met; in simulation the network leads only with little noise

**MEASURED**, 64 beams, six used sites, 25 + 19 local sweeps. Misses near 10% for all.

| Search | 4 per round | rounds | 1 per round |
|---|---|---|---|
| Network | **5.20** | 1.3 | **3.9** |
| BeamCount | not run with joint picks | | 4.1 |
| **GP-EI** | **6.35** | 1.6 | **5.5** |
| GP-UCB | 6.86 | 1.7 | 5.7 |
| Best list | 7.11 | 1 | |

- **Mark 1 met:** network against GP-EI with 4 per round 18% fewer readings [14, 24], at 6 of 6 sites. The 24% of the draft against GP-UCB must become 18%.
- With 1 per round the network needs 29% fewer [25, 33], BeamCount 25% fewer [19, 31].
- The copied threshold fails here too: worst site 22.9% misses with 4 per round, 31.6% with 1.

**SIMULATED**, 256 beams, calibrated fallback, readings per request. The rival gets its best cut on the tested cities, the network does not.

| Cities | Noise | Per round | Network | GP-EI | GP-UCB | Network against GP-EI |
|---|---|---|---|---|---|---|
| Development | 0 dB | 1 | 10.3 | 13.0 | 15.6 | 21% fewer [13, 28] |
| | 0.5 dB | 1 | 12.7 | 15.0 | 17.9 | 16% fewer [7, 25] |
| | 1 dB | 1 | 26.4 | 25.3 | 27.5 | 4% more [-21, 10], no clear difference |
| | 0.5 dB | 4, joint picks | 14.1 | 15.7 | 18.3 | 10% fewer [2, 19] |
| | 1 dB | 4, joint picks | 27.1 | 25.4 | 27.3 | 7% more [-22, 6], no clear difference |
| Nepal | 0 dB | 1 | 12.4 | 15.7 | 19.5 | 21% fewer [16, 28] |
| | 0.5 dB | 1 | 15.4 | 18.5 | 22.7 | 17% fewer [11, 24] |
| | 1 dB | 1 | 29.8 | 30.6 | 33.8 | 3% fewer [-8, 14], no clear difference |
| | 0.5 dB | 4, independent picks | 23.7 | 19.0 | 23.0 | **24% more** [-36, -10] |
| | 1 dB | 4, independent picks | 37.3 | 30.3 | 33.9 | **23% more** [-38, -8] |

Brackets are 95% intervals of the saving, cities and towers redrawn; minus means more readings.

## What it means
1. GP-EI beats GP-UCB on average in every setting (4% to 8% measured, 7% to 19% simulated). **By rule 3 the paper compares with GP-EI from now on.** Comparisons with GP-UCB alone were too kind to us.
2. At 1 dB noise the network has no advantage left. The claim for narrow beams is limited to no noise and 0.5 dB.
3. In Nepal with 4 per round the network was run only with independent picks (G36 failed its mark, so by its rule joint picks were not run there). There it loses clearly.
4. The method (train or tune in simulation, calibrate the stop with 19 local users) holds for all searchers.

## Checks
- GP-UCB returns the stored values of G37 (5.657 and 6.860) and G35 through this code.
- [../G40/recheck.py](../G40/recheck.py): plain loops on 20 of the 100 splits give 6.61 readings and 8.8% misses; the main code gives 6.613 and 8.76% on the same splits.
- `ei.py` checks its formula against random drawing.
- Tuning: the best margin was at the edge of the first range, so one more round was added before any test. It now lies inside (4.4 dB for 64 beams, 3.8 for 256).

## Limits
Used sites and cities. Not the published method itself, which starts from scratch at each place with a fixed budget. No condition for GP-EI existed when the network was chosen.

Files: `summary64.txt`, `summary_dev.txt`, `summary_nepal.txt`. About 6 minutes for all tests on an Apple M1.
