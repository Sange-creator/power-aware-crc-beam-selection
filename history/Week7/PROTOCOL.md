# Week 7: hard-vs-easy miss rates, and shift-weighted calibration (SCAN-BEST style) — measured development sites

Written 2026-12-19, before any Week 7 result. Same data, splits, rankers and difficulty model as Week 6.

## Why this serves the paper

1. The guarantee is an average over requests. Reviewers will ask whether hard requests (far from any measured sweep) miss far more often than 10%. Difficulty-aware lists should spread misses more evenly; this checks it.
2. The closest published method, SCAN-BEST (Deng, Shi, Li, Simeone, IEEE TCCN 2026), handles shift with **weighted** conformal risk control: calibration data from elsewhere, reweighted by an estimated likelihood ratio of features (covariate shift, Tibshirani et al. 2019). We have read only its abstract, so we implement the standard weighted-conformal correction it describes, not their code, and label it "SCAN-BEST-style". Week 5 suggests the shift between sites is not only in features, so this correction may not restore the guarantee.

## Allocations

Budget 15 (6 fit + 9 calibration) and budget 25 (16 + 9). Rankers `lookup` and `transfer`. 100 splits per scenario as in Weeks 5–6. Groups A = {1, 2}, B = {3, 4}, E = {7}; 5, 6, 8, 9 locked.

## Methods

- `power_cp`, `norm_cp`: as Week 6 (target calibration only).
- `source_cp`: unweighted source cutoff (Week 5), zero target calibration.
- `weighted_source_cp` (SCAN-BEST style): calibration scores from source scenarios (same ranker procedure, 20 one-per-sequence draws per source scenario, as in Week 6). Weights w(x) = estimated p_target(x) / p_source(x) from a logistic-regression classifier (L2 = 1, standardised features) separating source calibration rows from all target pool units (unlabelled, using the same four label-free features as Week 6). Per test request: smallest k such that the weighted share of source scores ≤ k, with the test point's own weight placed at +∞, reaches 0.9. Uses only the fit sweeps of the target (no target calibration labels).

## Hard vs easy

Strata = terciles of distance from the request to its nearest fit sweep, computed per split over that split's test units (label-free, fixed now). Miss rate per stratum, averaged over splits and scenarios in a group.

## Hypotheses and decision rules

- **H1 (validity replication).** `norm_cp` and `power_cp` miss ≤ 0.10 + 2 MC SE in every group, ranker and allocation.
- **H2a (unevenness exists).** `power_cp` miss in the far tercile > 0.10 + 2 MC SE in at least one group.
- **H2b (difficulty-aware evens it out).** Far-tercile miss of `norm_cp` is lower than that of `power_cp` by more than 2 MC SE (paired) in at least 2 of 3 groups, for both rankers, at 6+9.
- **H3 (weighting does not fix site shift).** `weighted_source_cp` miss > 0.10 + 2 MC SE in at least one group for at least one ranker.
- Reported, no claim: list sizes and readings for all methods; whether weighting moves `source_cp` toward or away from 10%.

## Outputs

`Week7/results.csv.gz`, `summary.txt`, `REPORT.md`, `run.log`. Seeds fixed; runtime recorded.

## Limits known in advance

Our weighted method follows the published idea, not SCAN-BEST's exact implementation; likelihood ratios from four features and few units are noisy; strata are within-site and label-free, not true per-request coverage.
