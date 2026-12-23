# G10 report: the locked Pokhara test (SIMULATED, 2026-12-23)

> **Corrected 2026-12-24 (E28).** Repaired numbers: 18.4% fewer than Hybrid [11.8, 25.9] at 9 of 9 towers, 41.4% fewer than model-free, misses 9.0%. **All marks are still met.** But a tuned classical method does as well as the network ([G11](../G11/REPORT.md)), so this is no evidence that a network is needed. The numbers below are the original ones.


## Verdict: passed. All three marks are met.
A model trained on 12 other cities, frozen beforehand, needs fewer beam readings in unseen Pokhara than the model-free search and than every untrained rule tested, given 25 local sweeps, at the same miss target.

| Mark (3 m position error, 25 sweeps) | Wanted | Found |
|---|---|---|
| Against the model-free search | 30% fewer | **46.2% fewer** |
| Against the best untrained rule (Hybrid) | 10% fewer; fewer at 7 of 9 towers; interval above 0 | **21.5% fewer** [13.7%, 30.4%]; **9 of 9** |
| Misses | mean at most 10.4%; at most 13% at 85% of towers | **9.1%**; all towers |

## What was run
Approval and hashes in `APPROVED`. One map file (13.9 MB). Nine grid points in the fixed order: three qualified (4, 5 and 8), the minimum, so nine towers. Points 1 and 3 failed narrowly (14.4% and 13.7% mapped, 15% needed); the rule was not changed. `cover.py`, written after the approval, only printed the coverage early. 1,108 to 1,297 reachable users per tower; blocked share 4 to 86%.

## Readings per request, mean of nine towers, 3 m error
| Local sweeps | Model-free | Point | Lookup | Hybrid | **Ray2** | Ray2 without map | Ray2 from 16 US cities |
|---|---|---|---|---|---|---|---|
| 0 | 50.2 | 39.9 | 39.9 | 39.9 | 37.6 | 39.4 | 40.6 |
| 6 | 50.2 | 39.9 | 47.0 | 41.2 | **32.7** | 35.1 | 34.2 |
| 25 | 50.2 | 39.9 | 42.0 | 34.4 | **27.0** | 27.8 | 27.6 |

Per tower at 25 sweeps, Ray2 / Hybrid: 33.1/41.5, 34.9/41.4, 24.8/45.1, 32.7/34.2, 32.1/36.5, 28.1/34.3, 24.1/35.4, 22.9/29.4, 10.0/11.8.

## Other settings (no pass mark)
| Setting | Ray2 against the best rule, 25 sweeps | 6 sweeps | 0 sweeps |
|---|---|---|---|
| 3 m error (main) | 21.5% fewer, 9/9 | 18.0%, 9/9 | 5.9% [-2.8, 14.0], 6/9 |
| Unknown heights 6-15 m | 17.4%, 9/9 | 23.6%, 9/9 | 21.1%, 8/9 |
| Exact positions | 23.0%, 9/9 | 19.3%, 9/9 | 6.6% [-1.5, 14.0], 6/9 |

By the rule of the protocol the result is robust to the height guess. The 25 extra sweeps are paid back after about 276 requests per tower against the model-free search (6 sweeps: 88).

## Checks after the result
Protocol, code and weights match their hashes. Pointing at the car is within 1 dB for 73 to 93% of visible users at every tower, so the geometry is right. Against the better of Point and Hybrid chosen separately at each tower, which favours the rules, the saving is still 21.5%, 9 of 9. One graphics warning was printed at the last tower of area 5; its output looks like that of its neighbours.

## What it does not show
- **The map is not the reason.** Without the map the same network needs 27.8 readings, so the map adds 3% (11% with the 6-15 m heights). The gain comes from how the network learned to use local sweeps.
- **The choice of training cities matters little here.** The network from 16 US cities, made with another simulator, needs 27.6. We cannot claim that South Asian training cities were needed.
- **The older mark of 2026-12-19** asked for 30% fewer than the best of coarse search and lookup. Against Lookup alone the saving is 35.7%, against the later and stronger Hybrid 21.5%. So it is met as first written, and not met against today's best rule.
- **No strong classical rival yet.** Since the gain comes from using local sweeps, a tuned kernel method might reach much of it. This is the most serious open question.
- Simulated by one program, flat ground, about 99% of heights guessed, one city, nine towers in three areas (saving by area 27%, 12%, 26%). Resampling towers does not cover differences between cities. Nothing here is measured in Pokhara.

Pokhara is used up as an unseen city.
