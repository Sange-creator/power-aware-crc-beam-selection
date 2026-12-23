# E11 report: the "best beam" label cannot be predicted reliably, by any model

MEASURED DeepSense, 60 GHz, 64 beams. Rules: [PROTOCOL.md](PROTOCOL.md) (frozen in commit 428915d before stage 2), attacks: [PROTOCOL_CHECKS.md](PROTOCOL_CHECKS.md).
Outputs: `stage1*.txt`, `stage2_dev.txt`, `stage2_frozen.txt`, `checks.txt`. About 1 minute in total.

> **Update after [E12](../E12/REPORT.md), same day:** beam overlap causes much of this. With 16 beams instead of 64 the ceiling rises to 0.65-0.89. Also, "the power is not unreliable" holds for stopped cars; between two drives the named beam is within 1 dB only 0.55-0.97 of the time.

## In plain words

Papers score beam prediction by "did the model name the strongest beam?" We asked the data itself: when two cars pass the same spot, do their sweeps name the same strongest beam? Usually not. That puts a ceiling on every model that uses position, whatever its size. The reason is simple: the runner-up beam is typically only 0.05 to 0.21 dB weaker, and that gap itself moves by 0.13 to 0.22 dB (standard deviation, stopped cars) from one sweep to the next.

## Main result (r = 0.25 m)

R2 = chance that two different drives at the same place name the same beam. No position-only model can exceed sqrt(R2).

| Scenario | Stage | R2 | Ceiling on top-1 (95% interval) | Our position model | Published network | Smallest possible 90% set for the named beam |
|---|---|---|---|---|---|---|
| 1 | dev | 0.408 | 0.639 (0.608-0.667) | 0.510 | 0.556 | 1.98 |
| 2 | dev | 0.355 | 0.596 (0.549-0.651) | 0.474 | 0.489 | 2.28 |
| 3 | dev | 0.215 | 0.464 (0.399-0.513) | 0.299 | 0.311 | 3.77 |
| 4 | dev | 0.177 | 0.420 (0.362-0.468) | 0.225 | 0.291 | 4.58 |
| 7 | dev | 0.200 | 0.447 (0.379-0.505) | 0.237 | 0.278 | 4.06 |
| 5 | frozen | 0.362 | 0.601 (0.553-0.648) | 0.440 | 0.431 | 2.24 |
| 8 | frozen | 0.312 | 0.558 (0.528-0.589) | 0.425 | 0.437 | 2.60 |
| 9 | frozen | 0.259 | 0.508 (0.487-0.527) | 0.362 | 0.387 | 3.13 |
| 32 | frozen | 0.366 | 0.605 (0.565-0.636) | 0.458 | - | 2.21 |
| 33 | frozen | 0.362 | 0.602 (0.556-0.657) | 0.472 | - | 2.24 |
| 34 | frozen | 0.346 | 0.588 (0.559-0.619) | 0.423 | - | 2.34 |

Published: Morais et al., arXiv 2205.09054, Table II. Their released code splits by random sample, not by drive (checked in [E15](../E15/REPORT.md)), so this is a comparison of levels, not a like-for-like test. A 2025 paper with higher scores uses beam powers as input; see E15. Set sizes are average sizes, for any method with 90% coverage, conformal or not.

## Frozen predictions

| | Prediction | Result |
|---|---|---|
| P1 | Upper end of the ceiling below 0.75 | **6 of 6**, replicates (highest 0.657) |
| P2 | No model breaks the ceiling | **6 of 6**, replicates; all three published values are below it |
| P3 | Within 1 dB at least 0.25 more often than exact | **6 of 6**, replicates (0.37 to 0.56 more) |
| P4 | 90% list for the named beam at least 1.5 times the list for "within 1 dB" | **6 of 6**, replicates (1.69 to 4.92 times) |
| P5 | Stopped cars: ceiling for any sensor below 0.98, and named beam within 1 dB next sweep at least 99% | **2 of 3**: scenario 33 gave 98.8%. By our rule "mostly" |

**Stopped cars at College Ave.** Two sweeps about 0.1 s apart name the same beam in 0.565, 0.634 and 0.396 of pairs (32, 33, 34). For those moments the ceiling is 0.752, 0.796 and 0.630 for *any* sensor that does not read the beams: camera, lidar, radar or position. Yet the first sweep's beam is still within 1 dB on the next sweep 98.8 to 99.5% of the time. The label is unreliable; the power is not.

## Attacks

- A1: brute-force recomputation matches in all 11 scenarios.
- A2: with invented (SIMULATED) labels whose best possible accuracy is known, the computed ceiling was never too low. It was 0.13 to 0.15 too high, so the true ceilings are probably lower.
- A3: at College Ave, agreement does not fall between 1 and 10 samples apart, nor with a stricter 0.01 m rule. This looks like reading noise, not a moving scene. In scenario 2 it falls a little (0.877 to 0.808).
- A4: the runner-up is within 0.25 dB in 56 to 95% of samples.

## What this means for the project

A conformal set built for the *named* beam has to be large because the label is noisy, not because the model is poor. More training cannot remove that part. Judging by power removes most of it. This is a measured, model-free reason for the "power-aware" in our title, and it does not rest on a contest between methods at towers A, B and E.

## Limits a reviewer would raise

1. The top-1 ceiling is **not new mathematics**: agreement between two samples at one place is what a 1-nearest-neighbour rule measures, and Cover and Hart (IEEE Trans. Inf. Theory, 1967) bound the best accuracy from it. Their form, (1+sqrt((M-1)(M R2-1)))/M, is slightly tighter than sqrt(R2) (0.637 against 0.639 in scenario 1). Added after publication of this report. Bayes error from soft labels is known (arXiv 2202.00395) and so are entropy bounds on conformal set size (arXiv 2405.02140). The possible novelty is the measurement and its use for beam sets.
2. The dataset's authors already say the best beam can vary at one position and that near-equal beams make accuracy misleading. A MILCOM 2024 paper (Vuckovic et al.) already proposes power-based metrics for this reason, so that advice is not new. We found no measured ceiling in the papers checked, but the search was quick; arXiv 2308.06868 was only partly read.
3. The array has 16 elements and the 64-beam codebook is oversampled, so neighbours overlap heavily. A codebook with less overlap would have a higher ceiling. Everything is one dataset, one band and one metropolitan area.
4. The position ceiling includes GPS and clock error. Stage 1c suggests per-drive offsets matter in scenarios 3 and 4, so better data would raise it there.
5. Models are not at the ceiling: 0.08 to 0.21 is left between it and the best model listed. We do not claim they are finished.
6. The any-sensor ceiling covers stopped cars at one street plus scenario 2, not driving cars.
7. P4 is partly built in: "within 1 dB" is an easier goal, so its list can never be longer for the same ranking.
8. These scenarios had been used before for other questions. This is a frozen repeat, not unseen data. Scenario 6 was not touched.
