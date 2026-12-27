# G35: published rivals (SIMULATED and MEASURED, exploratory)

> **Measured numbers replaced by [G37](../G37/REPORT.md) (E34):** site B was used here with a known recording fault.

2026-12-27. [Protocol](PROTOCOL.md) pushed before any result; code, settings and development results frozen in [FROZEN](FROZEN) (commit a08f3c5) before the Nepal run.

## Outcome
**A published method beats our network in the main simulated setting.** GP-UCB, a Bayesian search from the literature, was given the same local sweeps, simulated training data and calibration as ours. At 1 dB noise with 4 beams per round it needs fewer readings than the network. **The claim "37% fewer readings than the best rival" (G31, later 45%) holds only against our own rival BeamCount and must not be used as it stands.**

| Mark | Result |
|---|---|
| 1. MEASURED, 1 per round: both our searches at least 10% below the best published rival | **met**: network 30% [21, 36], BeamCount-64 28% [21, 34], 6 of 6 sites |
| 2. SIMULATED development, main setting: network at least 10% below | **failed**: the network needs 20% **more** [7, 33] |
| 3. SIMULATED Nepal, main setting | **failed**: 10% **more** [-3, 24] |

## Readings (misses), means
| Setting | Network (mean of 3) | GP-UCB | BeamCount (better version) | 2PHT&S calibrated |
|---|---|---|---|---|
| MEASURED, 1 per round | **4.4** | 6.2 | 4.5 | 14.7 |
| MEASURED, 4 per round | 8.3 | **7.3** | 14.9 | 18.3 |
| SIM. development: no noise, 1 | **10.3** | 15.6 | 13.9 | 142 |
| 0.5 dB, 1 | **12.7** | 17.9 | 20.1 | 240 |
| 1 dB, 1 | 26.4 | 27.5 | 42.0 | 162 |
| 0.5 dB, 4 | 19.3 | 18.3 | 37.1 | 240 |
| **1 dB, 4 (main)** | 32.8 | **27.3** | 61.6 | 163 |
| SIM. Nepal: no noise, 1 | **12.4** | 19.5 | 15.2 | 95 |
| 0.5 dB, 1 | **15.4** | 22.7 | 23.3 | 149 |
| 1 dB, 1 | **29.8** | 33.8 | 45.9 | 110 |
| 0.5 dB, 4 | 23.7 | 23.0 | 43.4 | 156 |
| **1 dB, 4 (main)** | 37.3 | **33.9** | 68.1 | 116 |

Bold: at least 10% ahead of the other of the first two, or the main setting. Misses are at or near 10% or below for all; GP-UCB highest tower 10.9% (development), 11.1% (Nepal). Full tables: [summary_real.txt](summary_real.txt), [summary_dev.txt](summary_dev.txt), [summary_nepal.txt](summary_nepal.txt).

## Meaning
1. **One beam per round:** the network is the best search in simulation (12% to 37% below GP-UCB in Nepal; 4% at 1 dB in development, not clear) and shares the lead with BeamCount-64 on measured sites.
2. **Four beams per round:** GP-UCB is level or better everywhere. It chooses the four beams so that each adds something; the network and BeamCount simply take their four best. That is the likely reason, not tested here.
3. **The method survives, the searcher is replaceable.** Simulation prior, 25 local sweeps, stop per user, 19 calibration users: with this the published search works too. That fits the story chosen in D91.
4. **Rounds on measured data:** GP-UCB with 4 beams per round needs 7.3 readings in 1.8 rounds, against 7.8 in one round for the best list. It is cheaper only if a round costs less than about half a reading.
5. **2PHT&S** knows nothing about the site and must read each group once, so it cannot compete here. It was built for large noise and no prior. As published it stays near its promised error without calibration (at most 8.5%).

## Checks
- [leak.py](leak.py): the GP reads 72 beams; changing unread beams or the users' true powers changes nothing.
- [test_pub.py](test_pub.py): the step-by-step posterior equals the direct formula.
- The scoring gives the same numbers for network and BeamCount as `STRESS_G30/summary_A.txt` and `summary_A2.txt`.
- All 9 hashes in FROZEN agree after the Nepal run.

## Limits
- **"Published" means the search rule.** The prior from local sweeps, the tuning on simulated towers and the calibrated stop are our additions. The original papers do not have them, and 2512.00036 was read as an abstract only.
- 2PHT&S is adapted: a group is read through its middle beam, the noise has equal variance in dB.
- The best cut of each rival is chosen on the same data (256 beams), which favours the rivals; the network has a fixed cut.
- Development cities, Nepal cities and measured sites had all been used before.
- One tuned GP; the network has three training runs.
