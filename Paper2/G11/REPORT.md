# G11 report: a tuned classical method matches the network (SIMULATED, 2026-12-24)

## Verdict (third row of the protocol's table)
**The network does not need fewer readings than the classical rival in Pokhara at 25 sweeps: 27.7 against 27.5** (-0.7% [-5.0%, +3.4%], fewer at 5 of 9 towers). The claim that a neural network helps is withdrawn. The kernel method is the method.

This is a follow-up on two opened cities, not a fresh test. It includes the repair of erratum E28 (amendment 1), confirmed by an independent recount.

## Readings per request, 3 m error, 25 local sweeps, safe nested search
| City | Model-free | Point | Lookup | Hybrid | GP | **Kernel** | Ray2 | Ray2 without map |
|---|---|---|---|---|---|---|---|---|
| Pokhara (9 towers) | 52.1 | 40.8 | 42.7 | 35.2 | 30.6 | **27.5** | 27.7 | 28.5 |
| Biratnagar (3 towers) | 61.1 | 54.0 | 42.5 | 39.9 | 41.1 | 36.9 | 35.2 | 37.0 |

Misses are 8.3 to 9.3% for every method (target 10%).

| Ray2 against the classical rival | 0 sweeps | 6 sweeps | 25 sweeps |
|---|---|---|---|
| Pokhara | 7.3% [1.3, 13.7], 7/9 (kernel) | 2.5% [-1.5, 6.6], 6/9 (GP) | -0.7% [-5.0, 3.4], 5/9 (kernel) |
| Biratnagar | -1.2%, 1/3 (kernel) | 3.7%, 1/3 (GP) | 4.6% [-1.0, 11.4], 1/3 (kernel) |

## What survives
- **Learning from many cities still helps, without a network.** The kernel method takes its widths and its typical beam pattern from the 12 training cities, then uses 25 local sweeps. Against Hybrid it needs 22% fewer readings in Pokhara and 7% fewer in Biratnagar. This comparison was not planned as a test, so it needs a fresh one.
- **Nested search is worth having.** With it no calibration ended without a safe length. With the old search on every 4th beam this happened in 3% of the splits in Pokhara and 11% in Biratnagar, and each such case costs 256 readings.
- Without local sweeps the network has a small advantage in Pokhara, but not in Biratnagar.

## Corrected G9 and G10 numbers (old search, full scan where no safe length exists)
| Test | Against Hybrid | Against model-free | Misses | Marks |
|---|---|---|---|---|
| G9 Biratnagar | 13.1% -> **8.4%**, 3/3 | 40.4% -> **29.1%** | 8.9% | **savings marks no longer met** |
| G10 Pokhara | 21.5% -> **18.4%** [11.8, 25.9], 9/9 | 46.2% -> **41.4%** | 9.0% | still met |

## Tuning
200 random settings per rival and sweep count on the 36 training towers, 15 finalists on new splits. The kernel's best finalist (30.9 readings on the training cities) is clearly better than the median random setting (36.3), so untuned kernels would have made the network look needed. The rivals had separate settings per sweep count, the network one model for all; this favours the rivals, as announced.

## Limits
Simulated; two cities, 12 towers; both had been opened. Equal readings do not prove equality: the interval allows about 5% either way in Pokhara. The network was trained with cross-entropy and not on readings, while the rivals were tuned on readings. A network trained differently might do better; that is not a reason to keep the claim.
