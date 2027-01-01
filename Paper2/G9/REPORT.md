# G9 report: a model trained on 12 Sionna cities, tested once in unseen Biratnagar (SIMULATED, 2026-12-23)

> **Corrected 2026-12-24 (E28).** Where the calibration found no safe length, the code read 64 beams instead of all 256. Repaired: 8.4% fewer than Hybrid (10% needed) and 29.1% fewer than model-free (30% needed), misses 8.9%. **The savings marks are not met.** The numbers below are the original ones. See [G11](../G11/REPORT.md) and [Week 14](../../history/Week14/REPORT.md).


## Verdict
- **All three one-city marks of amendment 3 are met** (3 m position error, 25 local sweeps).
- **The original two-city gate stays inconclusive**, because Darjeeling was dropped for an incomplete map.
- With 6 local sweeps the result is just under the mark (9.6%, 10% wanted), with fewer readings at 2 of 3 towers.

## What was run
Ray2, three seeds averaged, trained on 12 cities and 36 towers, frozen (`FROZEN`) before Biratnagar was traced; all hashes were checked again just before the run. Three towers, 1,043 to 1,230 users each, 78 to 87% of them blocked. 100 random splits per tower, 19 separate calibration sweeps, one-knob calibration for every method.

## Beam readings per user, 3 m position error
| Local sweeps | Model-free | Point | Lookup | Hybrid | **Ray2** | Ray2 without map | Ray2 from 16 US cities (DeepMIMO) |
|---|---|---|---|---|---|---|---|
| 0 | 53.4 | 49.0 | 49.0 | 49.0 | 50.1 | 47.8 | 53.6 |
| 6 | 53.4 | 49.0 | 46.2 | 44.8 | **40.5** | 41.1 | 44.1 |
| 25 | 53.4 | 49.0 | 39.7 | 36.6 | **31.8** | 33.8 | 33.4 |

| Mark (25 sweeps) | Wanted | Found | Met |
|---|---|---|---|
| Fewer than model-free | 30% | 40.4% | yes |
| Fewer than the best simple rule (Hybrid) | 10%, and at 3 of 3 towers | 13.1%; 29.7 / 37.4 / 28.4 against 34.2 / 43.5 / 32.2 | yes |
| Miss | at most 10.7% | 9.3% (Hybrid 9.3%) | yes |

Exact positions (descriptive): 13.9% fewer than Hybrid at 25 sweeps, 11.1% at 6.

## What it means
- Learning from other cities helps in this unseen city, but only together with local sweeps. **With no local sweeps the model is no better than pointing at the car** (50.1 against 49.0).
- **The map adds little:** 5.9% fewer readings at 25 sweeps, 1.5% at 6, and slightly worse at 0. Most of the gain comes from learning how to use local sweeps. A claim that the model "understands the map" is not supported.
- The model trained on US cities in another simulator is close at 25 sweeps (33.4 against 31.8), so the cities and simulator used for training matter less than expected there.

## Check made because a number looked wrong
The columns printed as "top-1 LoS / NLoS" in `gate_*.txt` (and in `Paper2/G8/fixed_*.txt`) hold the **miss rates** of visible and blocked users since the G8 correction; only the label is old. The geometry was checked directly: pointing at the car is within 1 dB for 68 to 87% of visible users at the three towers.

## Limits
One city, three towers, one simulator, flat ground, mostly guessed building heights. The cost of the local measurements (25 + 19 full sweeps per tower) is not in the readings count. The three towers do not support a claim about cities in general. Biratnagar is used up as a check. The replacement of the two-city gate by a one-city test was decided before any Biratnagar signal was seen, and must be disclosed.
