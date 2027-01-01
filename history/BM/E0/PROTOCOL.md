# E0 protocol: corrections re-analysis on MEASURED development data

Written 2026-12-22, **before any E0 code**, and committed before running. Direction: the user adopted the audit's reformulation (D37). E0 is the first step of [Paper2/AUDIT/SYNTHESIS.md](../../../Paper2/AUDIT/SYNTHESIS.md) §5.

**Purpose:** replace the claims that [docs/ERRATA.md](../../../docs/ERRATA.md) marked as wrong or provisional with numbers computed the correct way. E0 also tests kill rule **K2** ("borrowed lacks per-site control").

**Data status.** MEASURED DeepSense development scenarios 1, 2, 3, 4 and 7 only. Towers: A = {1, 2}, B = {3, 4}, E = {7}. The audit agents already looked at these data, so **all E0 results are development evidence**. Locked scenarios 5, 6, 8 and 9 and College Ave are not touched.

## 1. Fixed pipeline (same as `Letter/l2_runs.py` except for the fixes)

- **Inputs:** calibrated GPS for scenarios 3 and 4; scores from raw power (as published), with the noise floor handled in §4.
- **Score:** rank of the first beam within 1 dB of the best. Budget is 6 fit + n calibration sweeps, with n ∈ {9, 19}. α = 0.1.
- **Sampling unit:** one random sample per sequence (`one_per_sequence`), drawn as in L2.
- **Rankers:** lookup and transfer (MLP pretrained on the source towers, last layer fine-tuned on the 6 fit sweeps).

**Fixes, all applied:**

| ID | Fix |
|---|---|
| F1 | **Cross-fitting.** Every source-derived quantity (borrowed cutoff, reweighting weights and scores, source tables) is computed for source group g with a transfer model pretrained **without g**: on the other source group only. The target's own model is still pretrained on both source groups. The lookup ranker needs no change. |
| F2 | **Floor rounding.** Normalised (difficulty-aware) lists use k = floor(q·d + 1e-9). |
| F3 | **Splits.** 2000 splits per target and setting. |
| F4 | **Two-level interval.** Resample splits, then sequences within the resampled splits (1000 bootstrap draws). The Monte Carlo SE across splits is reported as well. |

## 2. Methods

Run for every ranker, every n and every target tower:

| ID | Method |
|---|---|
| LOC | Local split conformal: the ⌈(1−α)(n+1)⌉-th smallest calibration score |
| PAC | Local-PAC (Vovk): smallest λ with P(Bin(n, β) ≤ #{X_i > λ}) ≤ δ, with β = 0.2 and δ = 0.1; all 64 if no λ qualifies |
| NORM | Difficulty-aware local list, floor-fixed, as Week 6 |
| BOR | Borrowed: pooled (1−α) source-score quantile, cross-fitted (F1) |
| RW | Reweighted borrowed (SCAN-BEST style, as Week 7), cross-fitted |
| C4 | Model-free coarse4 search: every 4th beam, then ±2 around the best (readings reported) |
| C8 | Model-free coarse8 search: every 8th beam, then ±4 (readings reported) |

## 3. Evaluation arms

- **R (random):** split by whole sequences at random, as in L2.
- **T (time-forward):**
  - Sort each scenario's sequences by **time** (first `time_stamp` of the sequence).
  - Before any results, check that time order agrees with `seq_index` and record the result.
  - Fit and calibration sweeps come from the earliest 50% of sequences; testing uses the latest 50%.
  - If timestamps are missing for a scenario, use `seq_index` order and record that.

## 4. Metrics

- Marginal miss, with the two-level CI and MC SE.
- Per-split miss distribution: P(miss > 0.15) and P(miss > 0.2).
- Mean list length or readings.
- **SNR strata.** Floor = the sample's weakest beam power. Peak-over-floor bins: < 3 dB, 3–6 dB, ≥ 6 dB.
  - Report miss and list size per bin, plus the share of samples in each bin per scenario.
  - Also report the number of beams within 1 dB with and without floor subtraction.

## 5. Hypotheses and pass rules (development evidence)

| ID | Statement | Pass if |
|---|---|---|
| E0-H1 (K2) | Borrowed calibration lacks per-site control after cross-fitting | For **each** ranker, there is at least one tower where BOR's marginal miss in arm R, n = 9, is outside [α − 0.02, α + 0.02] and the two-level 95% CI excludes α. If this fails for both rankers, **K2 triggers**: drop "borrowed fails" from the headline. |
| E0-H2 | Local conformal is marginally valid (sanity check, holds by construction in arm R) | LOC miss ≤ α + 2·MC SE at every tower × ranker × n, in arm R |
| E0-H3 | Validity survives time order | LOC miss in arm T ≤ α + 0.02 at every tower × ranker, n = 9. Otherwise report **drift** at the failing towers. |
| E0-H4 | Marginal coverage hides an SNR-conditional failure | In arm R, n = 9, lookup: LOC miss in the ≥ 6 dB bin > α + 0.03 at ≥ 1 tower, with a two-level CI lower bound > α |
| E0-H5 | The per-site spread matches the Beta law | P(miss > 0.2) for LOC at n = 9, arm R, is within ±0.04 of 0.134 at each tower (descriptive check of Vovk/Wilks) |

**Also reported, descriptive only:**
- the corrected L2 headline table (all methods, towers, rankers and n);
- coarse4 and coarse8 against the lists on readings and miss;
- RW vs BOR.

## 6. Outputs

In `BM/E0/`:
- `e0.py`;
- `results.csv.gz` (one row per tower × ranker × n × arm × method × split);
- `summary.txt`;
- `run.log`, with runtime;
- `REPORT.md`;
- `REVIEW.md` (adversarial check).

Seeds are fixed and **differ from L2, Week 5 and Week 6**: base 77_000 + 1000·tower + split. Peak memory must stay under 4 GB.
