# Week 3 | Multi-site model with orientation calibration

Rules fixed in advance: PROTOCOL.md. Code: calibrate.py (about 7 minutes on CPU). Raw rows: results.csv.gz. Calibration choices: picks.csv. Source alignment: sources.txt. Full tables: summary.txt. Scenarios 5, 6, 8, 9 stayed locked (the loader refuses them).

## Pre-registered result: Gate 1 FAILS

At 10 evenly spaced sweeps, orientation calibration (`calib`) did not beat pilot lookup by 0.3 dB in any of the three site groups (A: +1.39 dB worse, B: +0.03, E: +0.02).

## Mean dB loss, evenly spaced sweeps (lower is better)

Group A = scenarios 1 and 2, B = 3 and 4, E = 7. Each group is tested with a model trained on the other two.

| Method | Sweeps | A | B | E |
|---|---:|---:|---:|---:|
| Pilot lookup | 3 | 2.52 | 2.07 | 1.38 |
| Calibrate yaw and mirror | 3 | 2.30 | 1.64 | 0.95 |
| Calibrate, then fine-tune last layer | 3 | **2.17** | **1.49** | 0.96 |
| Pilot lookup | 10 | **0.83** | 1.40 | 0.95 |
| Calibrate yaw and mirror | 10 | 2.19 | 1.46 | 0.97 |
| Calibrate, then fine-tune last layer | 10 | 1.01 | **1.33** | **0.88** |
| Pilot lookup | 25 | **0.44** | 1.08 | 0.69 |
| Calibrate, then fine-tune last layer | 25 | 0.55 | 1.09 | 0.70 |
| Best possible calibration (uses all target data) | any | 1.74 | 1.34 | 0.86 |
| No calibration | any | 4.86 | 2.67 | 1.69 |
| Lookup with all target drives (reference) | any | 0.05 | 0.58 | 0.25 |

## What this says

1. **Calibration fixes most of the transfer gap.** Without it the shared model is very poor (4.86 / 2.67 / 1.69 dB). Yaw and mirror from 3 sweeps bring it close to the best possible calibration.
2. **The shared model has a ceiling.** Even with perfect calibration it reaches only 1.74 / 1.34 / 0.86 dB. Lookup passes that ceiling at about 10 sweeps. The bottleneck is the shared model, which was trained on only two site groups, not the calibration.
3. **The prior helps when sweeps are very few.** At 3 sweeps, calibrate-then-fine-tune beats lookup in all three groups: −0.37, −0.64 and −0.42 dB, with all intervals below zero. At 5 sweeps it helps in B and E but not A. This is an observed result, not a pre-registered one, so it needs confirmation on the locked sites.
4. **At 25 sweeps every method converges** toward lookup. Training a small network from scratch is the worst there.
5. **Mirroring is often uncertain.** For scenario 3 the mirror state matched the best calibration only 47–60% of the time. Yaw error was typically 5–25 degrees.
6. **Group A transfers worst.** Scenarios 3, 4 and 7 do not teach the model what scenarios 1 and 2 look like, even after calibration.

## Limits

- Three independent site groups only, and all three were used in earlier weeks.
- Source training lengths were fixed, not tuned; a larger or better-trained model could raise the ceiling.
- The low-sweep advantage (point 3) was found after looking at results. It is a hypothesis, not a finding.
- Raw dB metric with the noise floor, as in earlier weeks.

## What this means for the paper

The honest story so far: *a site-invariant model plus a two-parameter calibration is worth it only in the very-few-sweeps regime; after roughly 10 sweeps, plain lookup wins.* That is a clean, practical trade-off curve, and a defensible wireless-venue contribution if it holds on the locked sites. Pre-registered Gate 1 (at 10 sweeps) failed, so the method-paper framing (thesis B in SUPERVISOR_REVIEW.md) is not supported as stated.

Options from here:

1. **Write the trade-off paper (recommended).** Pre-register the low-sweep claim (3 and 5 sweeps), then test once on locked sites 5, 6, 8/9. Report the full curve against sweeps.
2. **Raise the ceiling first.** More source sites would help most, but every extra site has to come from the locked set or a new dataset. A second dataset (ray-traced or another measurement campaign) is the cleanest way.
3. **Hybrid method.** Use the calibrated model as the prior and let pilots correct it locally (calibrate-then-fine-tune already does this partly). Must be designed and pre-registered before the locked test.
