# G38: which parts of the search network matter (exploratory)

2026-12-28. [Protocol](PROTOCOL.md) and variants pushed before any result. One part is taken out at a time, the network is trained again from scratch, and everything is calibrated with the same 19 local users. More readings means the missing part was useful.

## Outcome: the training matters, the structure hardly does
| Taken out | Test | Readings, full | Readings, without | Change | Verdict by the rule |
|---|---|---|---|---|---|
| Varied training signal (one ideal signal instead) | MEASURED, 64 beams, 3 runs | 5.2 | 7.3 | **+41%** [28, 58], 6 of 6 sites | **matters** |
| Comparing readings with local sweeps | MEASURED, 3 runs | 5.2 | 5.3 | +1% [-1, 3] | no clear effect |
| Exchange between distant beams | MEASURED, 3 runs | 5.2 | 5.3 | +3% [1, 4], 6 of 6 sites | no clear effect |
| Noise in training | SIMULATED, 256 beams, 1 dB, 1 run | 27.1 | 123 | +350% | matters (one run) |
| Learned choice of the served beam (strongest reading instead) | SIMULATED, 1 dB, 1 run | 27.1 | 123 | +350% | matters (one run) |
| Telling the network the noise level | SIMULATED, 1 dB, 1 run | 27.1 | 36.2 | +33% [22, 56] | matters (one run) |

At 0.5 dB noise: no noise in training +36%, strongest reading +92%, noise level withheld +9% (inside the band where the protocol asks for two more runs; they are being trained). Misses stay at or below the target on average in every case, because the stop is calibrated.

## What it means
1. **The varied training signal is what carries the search to real streets.** Without it the network loses 41% on measured sites but only 10% in the simulated development cities. A test in simulation alone would have hidden most of its value.
2. **With noise, three things are needed:** noisy training, a learned choice of the beam to serve, and knowing the noise level. Without the first two about a quarter of the users never reach a safe stop and take the 320-reading fallback; that is where the extra readings come from.
3. **The two special parts of the network are not needed at 64 beams.** The paper must not present them as the reason for the gain. Smaller networks may do as well. The lead network stays as it is (nothing may be changed on used sites).
4. The copied threshold still fails for every variant (worst site 14% to 22% misses in all but one run; that one, "plain" run 1, has 11.5%). Local calibration is needed however the network is trained.

## Checks
- The stored full networks give the values of G36 and G37 again through this scoring code ([c64.txt](c64.txt), [c256.txt](c256.txt)).
- [recheck.py](recheck.py): plain loops without the shared scoring code, on part of the data, give the same order and close values (measured 5.20, 5.24, 5.44, 7.38).

## Limits
Used sites and cities. The pick rule and cut were chosen for the full network; with the best cut for each variant the picture is the same. One part at a time: two parts that replace each other can both look useless. The structure tests were done at 64 beams only.

Files: `summary64.txt`, `summary256.txt`. Training 11 to 14 minutes per 64-beam run, 23 to 28 per 256-beam run on an Apple M1.
