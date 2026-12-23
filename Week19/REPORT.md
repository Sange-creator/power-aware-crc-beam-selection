# Week 19 | Predicting expensive fallbacks before calibration
**SIMULATED development study, 2026-12-24. Neural efficiency criterion failed.** The neural switch achieved 9.014% observed misses and saved 18.09% over safe coarse Hybrid, but always using nested Hybrid was cheaper by 1.70 readings per request. Relative to that control the neural switch cost 5.18% more. Even deleting any one city, the neural policy cost 3.51–5.79% more than nested. No neural efficiency claim is supported.

## Primary results
| Policy | Fraction choosing nested | Mean reads | Fraction losing over 1 dB |
|---|---:|---:|---:|
| Safe coarse Hybrid | 0% | 42.107 | 9.155% |
| Always nested Hybrid | 100% | 32.790 | 9.017% |
| Source event rate | 100% | 32.790 | 9.017% |
| Context binomial | 35.17% | 37.649 | 9.116% |
| Logistic regression | 100% | 32.790 | 9.017% |
| Random forest | 99.92% | 32.790 | 9.017% |
| Neural switch | 87.39% | 34.489 | 9.014% |

All policies spend 44 × 256 = 11,264 readings up front. At 1,000 requests the neural total is about 45,753 vs 44,054 for nested. Every method uses identical Hybrid scores within each partition. The network chooses a policy once per calibration episode; it does not rank beams or replace Ray2. Both base policies retain a safe exhaustive action. The secondary 5% decision threshold increased MLP cost to 39.43. No threshold was changed after evaluation.

## Why prediction did not pay
The event is that at least two of the 19 calibration samples cannot reach within 1 dB at the last coarse depth. There were 198 events in 3,600 splits. The MLP flagged 164 of those but also 2,982 of 3,402 non-events. The remaining 34 missed fallbacks cost 256 readings each. Its pooled out-of-fold ROC AUC was 0.470 and average precision 0.055, equal to prevalence to three decimals. Binomial ranking was better at 0.563 AUC but its chosen actions still cost more. Low cost at this threshold often reflects almost always choosing nested, not reliable discrimination. See prediction.csv and summary.txt for all diagnostics.

**Exploratory hindsight bound.** For each split any policy choosing either of these two actions for that entire split must spend at least min(coarse mean, nested mean). Averaged over the observed splits the bound is 31.953 reads vs 32.790 always nested. Even choosing after inspecting outcomes saves only 2.55%. The perfect event-based switch matches this bound on these observations. It does not provide a valid deployable rule. This is a finite-sample bound on these two choices only, not a bound on new search algorithms or other cities. The 5% gate is unreachable here. Prioritize reducing the cost of ordinary searches.

## Reliability and scope
Train on eight cities, score the other four, rotate three folds. All 12 are previously used G9 training simulations. No sealed sites, external tests, or measured data. Input comprises 27 statistics from the 25 context sweeps alone. Pooled statistics count 36 towers with 100 overlapping random partitions each. Three PyTorch seeds per fold, source-only normalization. The original job stopped before producing episodes on a 138-tile Paris tower. The recorded amendment reduces test positions from 100 to 94 everywhere. The 19 calibration sweeps and 25 context sweeps are unchanged.

Conditional on training and context, the choice is fixed before calibration. If the calibration and future scores are exchangeable, the 18th smallest of 19 permanent-success scores bounds the marginal failure probability by 2/20. Infinite cutoff pays all 256 readings. This argument requires fixed powers and a correct terminal action. Neither arbitrary deployment shift nor every particular calibration draw has a 10% guarantee. MLP city-average empirical misses ranged from 8.26% to 9.90%. No assertion of lower risk than nested. Overlapping simulations and related cities limit interpretation of the descriptive city bootstrap.

## Artifacts
Read PROTOCOL.md and AMENDMENT.md. Source baseline f991d07. For the review archive install requirements.txt in a fresh environment and run python3 Week19/replay.py from the extracted root. The archive includes reduced simulation arrays with identical input fields but different container digests. INPUTS records original local file hashes. Map provenance © OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright. No raw measured data. Review begins at cached simulation features. Full local reproduction commands in order are episodes.py, train.py, headroom.py and verify.py from this folder. Use scratch copies because training writes checkpoints. See training.csv for learning curves, indices.npy for row assignments (25/19/94), fold JSON for scalers and membership, results.csv.gz for paired outcomes and headroom.txt for the hindsight calculation.
