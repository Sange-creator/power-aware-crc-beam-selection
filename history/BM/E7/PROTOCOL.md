# E7 protocol: report-error sensitivity, pooled multi-site baseline, overhead model

Written 2026-12-22, **before any E7 code**, and committed before running.

**Source:** [paper/bm/MOCK_REVIEW_2.md](../../../paper/bm/MOCK_REVIEW_2.md), fixes 4 and 5.

**Method under test:** the E1 primary, frozen. B8, MLP-B, conformal K, α = 0.02, x = 1 dB, n = 49.

**Data:** MEASURED DeepSense dev scenarios 1, 2, 3, 4 and 7. All results are development evidence. Scenarios 5, 6, 8, 9 and College Ave are guarded out.

**Design** (as in E1):
- 6 fit sweeps.
- Calibration takes at most 3 samples per sequence.
- Arms R and T.
- 1000 splits.
- Seed base 155_000.

## Part A: errors in censored reports (extends E2)

The E2 censored calibration with top-4 reports is run with report noise added. Each reported power gets Gaussian noise σ ∈ {0, 1, 2, 3} dB, in dB and independent per beam, **before** the UE ranks and quantises.

- Calibration sees only the noisy report.
- The test is judged on the true powers.
- Resolution q ∈ {1, 2} dB.
- Criterion x ∈ {1, 2} dB.

At q = 2, x = 1 the result is again top-1-like, as in E2. This setting is kept for completeness.

**A-H1:** with N4, q = 1, x = 1, σ = 2 dB, the tower miss is ≤ 0.02 + 2·SE at every tower (arm R).
- If this fails, the claim "censored calibration stays valid" is restricted to error-free reports.

## Part B: pooled multi-site baseline

**POOL:** the conformal K uses the target's 49 calibration scores together with the 98 leak-free source scores from E6-A. All 147 are pooled and treated as exchangeable, at the same α. This is a standard "multi-environment" baseline, and it has no target-specific guarantee.

**B-H1:** at ≥ 1 tower, the POOL miss lies outside [0.01, 0.03] and its two-level CI excludes 0.02 (arm R).

**Descriptive:** POOL readings compared with LOCAL.

## Part C: overhead model (descriptive, no hypothesis)

Per request, all four overhead terms are counted in readings, i.e. reference-signal symbols:
1. Set-B readings.
2. Top-K readings.
3. Amortised calibration probes (49 × 64 / H).
4. Report bits: N × (7 beam-index bits + 4 bits of differential RSRP), with H ∈ {500, 2000, 5000}.

The same accounting is done for C4, C8 and the NR-like hierarchical scheme. The NR-like scheme is approximated by C4.

Output: one table per scenario. No pass rule.

## Outputs

In `BM/E7/`:
- e7.py
- results.csv.gz (< 40 MB)
- summary.txt
- run.log
- REPORT.md
- REVIEW.md
