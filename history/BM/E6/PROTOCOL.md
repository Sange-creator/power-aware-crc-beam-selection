# E6 protocol: reviewer asks on measured data

E6 covers three asks: borrowed K in the BM-Case1 setting, per-draw risk with one sample per drive, and a non-oversampled codebook.

- Written 2026-12-22, **before any E6 code**, and committed before running.
- Source of the asks: [paper/bm/MOCK_REVIEW_1.md](../../../paper/bm/MOCK_REVIEW_1.md), fixes 2, 3 and 4.
- Method: the E1 primary, frozen (`BM/E1/e1.py`): B8 Set-B, the MLP-B ranker, conformal K, α = 0.02, x = 1 dB, n = 49.
- Data: MEASURED DeepSense dev scenarios 1, 2, 3, 4 and 7, as development evidence. Scenarios 5, 6, 8, 9 and College Ave are guarded out.
- Design: as in E1 (6 fit sweeps, 1000 splits, arms R and T). Seed base 144_000.

## Part A: borrowed K in the BM-Case1 setting

**Borrowed K** for target tower t uses calibration scores from the **other two towers**. Each source sweep is scored with a model that has never seen it:
- pretrained on the tower that is neither the source nor the target;
- fine-tuned on 6 fit sweeps of the source tower.

Up to 49 scores are drawn per source tower in each split, 98 pooled, at the same α.

**A-H1 (K2 analogue):** at ≥ 1 tower the borrowed-K miss is outside [0.01, 0.03] and its two-level CI excludes 0.02 (arm R).
- If it fails, "borrowed fails" is claimed **only** for E0's GPS lists, not for BM-Case1.

## Part B: per-draw risk and one-sample-per-drive calibration

**B1, per-draw violation:** P_split(miss > 2α) and P_split(miss > α + 0.01) for the E1 primary, per tower.

**Variant ONE.** Calibration takes **one random sample per calibration sequence**, with n = min(49, number of available sequences) and 6 fit sweeps. If n < ⌈1/α⌉ − 1, K = all remaining beams.

**PAC variant (Wilks / binomial).** At β = 0.04 and δ = 0.1: the smallest K such that P(Bin(n, β) ≤ #{scores > K}) ≤ δ. This is the same rule as the old PAC method.

Both variants are applied to the standard design and to ONE.

- **B-H1:** ONE has tower miss ≤ 0.02 + 2·SE at every tower (arm R).
- **B-H2:** PAC on the standard design has P_split(miss > 0.04) ≤ 0.10 at every tower.

**Descriptive:**
- the readings cost of ONE and PAC;
- miss with the noise floor subtracted, which redefines "good" as within 1 dB after subtracting each sample's weakest-beam power in linear scale.

## Part C: non-oversampled codebook

**Codebook C16:** keep only beams {1, 5, 9, …, 61} (16 beams). This approximates a codebook without 4× oversampling. "Good" means within 1 dB of the best **of these 16**.

| ID | Method | Readings |
|---|---|---|
| EX16 | Exhaustive over C16; miss 0 by definition | 16 |
| H-C16 | Coarse: every 2nd C16 beam, then ±1 C16 neighbour | 8 + 2 = 10 |
| P-C16 | E1 pipeline on C16: Set-B = every 4th C16 beam (4 readings), MLP-B retrained on C16 with E1 settings, conformal K at α = 0.02, n = 49 | — |

- **C-H1:** P-C16 has mean readings < 10 **and** miss ≤ miss(H-C16) + 0.02 in ≥ 3 of 5 scenarios.
- **Descriptive:** the C16 miss of every method, judged against the best of all 64 beams.

## Outputs

In `BM/E6/`:
- e6.py
- results.csv.gz (< 40 MB)
- summary.txt
- run.log
- REPORT.md
- REVIEW.md
