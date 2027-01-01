# E1 protocol: conformal top-K beam prediction from a measured subset (3GPP BM-Case1 style) vs coarse search

Written 2026-12-22, **before any E1 code**, and committed before running.

**Plan:** [Paper2/AUDIT/SYNTHESIS.md](../../../Paper2/AUDIT/SYNTHESIS.md) §5, experiment E1, decision D37. Corrected baselines come from [BM/E0/REPORT.md](../E0/REPORT.md). **Kill rule K1** was stated in SYNTHESIS (committed 9b71771) before this protocol and is used unchanged.

**Data:**
- MEASURED DeepSense development scenarios 1, 2, 3, 4, 7 only.
- Towers A = {1,2}, B = {3,4}, E = {7}.
- All results are development evidence.
- Locked scenarios 5, 6, 8, 9 and College Ave are guarded and never loaded.

## 1. The task

At a new cell, each request works as follows:

1. The base station reads a fixed **Set-B** of beams:
   - B16 = every 4th beam (16 readings), or
   - B8 = every 8th beam (8 readings).
2. A predictor ranks the remaining (Set-A \ Set-B) beams using the Set-B powers, plus GPS in one ablation.
3. The base station reads the top K of that ranking. It serves the best beam it has read.
4. **Readings** per request = |Set-B| + K.
5. **Miss at x dB:** the served beam is more than x dB below the best of all 64. Primary x = 1 dB (3GPP KPI-1 style); x = 2 and 3 dB are secondary.

**Conformal list size:**
- Score per calibration sweep: S = 0 if a Set-B beam is within x dB of the best beam. Otherwise S = rank, in the predictor's order over Set-A \ Set-B, of the first beam within x dB.
- K = the ⌈(1−α)(n+1)⌉-th smallest calibration score. If n is too small for that, K = all remaining beams.
- Marginal guarantee: P(miss) ≤ α under exchangeable calibration and test sweeps.

## 2. Rankers for Set-A \ Set-B (all fixed)

| ID | Ranker |
|---|---|
| GEO | Model-free geometry. Order non-B beams by distance in beam index to the best Set-B beam. Ties go to the side of the second-best Set-B beam, then to lower index. This is a conformal version of coarse refinement. |
| MLP-B | Small MLP (2 × 128, ReLU). Input: Set-B powers in dB relative to the Set-B maximum. Output: 64 logits. Trained with softmax cross-entropy on the best-beam label. Pretrained on the **other two towers** (cross-tower), then the last layer is fine-tuned on the target's 6 fit sweeps. Seeds 0, 1, 2, averaged over splits. |
| MLP-BG | MLP-B plus normalised GPS (same position features as Week 3). This is an ablation. |

## 3. Baselines (all fixed)

| ID | Method | Readings |
|---|---|---|
| C4 | Every 4th beam, then ±2 around the best. Stands in for NR P1→P2 hierarchical search; we have no wide-beam measurements. | 20 |
| C8 | Every 8th beam, then ±4 | 16 |
| C8-3 | Every 8th beam, then ±3 | 14 |
| FIXK | Fixed top-K, no calibration. Each predictor at K ∈ {1, 2, 4, 8, 12}. Gives the frontier. | \|B\| + K |
| LIST | Corrected E0 GPS-lookup conformal list (local, n = 9) | ~33–38 |

## 4. Design

**Budget at the target tower:**
- 6 fit sweeps (distinct sequences).
- n calibration sweeps, n ∈ {19, 49}.
- Calibration sweeps are drawn as up to 3 random samples from each of ⌈n/3⌉ calibration sequences. Sequences are disjoint from fit and test sequences.
- All samples of the remaining sequences are test requests.
- **Caveat:** several samples per calibration sequence makes calibration only block-exchangeable with the test.

**Arms:**
- **R:** random drive split.
- **T:** order-forward. Fit and calibration come from the earliest 50% of sequences by seq_index (as in E0); tests come from the latest 50%.

**Other settings:**
- α ∈ {0.10, 0.05, 0.02}. α = 0.02 needs n = 49.
- 1000 splits per (tower, arm, n).
- Two-level bootstrap CI over splits and sequences, as in E0.
- Results are reported **per scenario**, with calibration done at tower level.
- Seeds: base 88_000, different from L2, Week 5/6 and E0.

## 5. Metrics

Per method and setting:
- mean readings;
- miss at 1, 2 and 3 dB;
- mean RSRP loss in dB of the served beam (raw power, plus a floor-subtracted version);
- **effective rate** = (1 − readings · τ) · log2(1 + SNR_served). SNR uses the sample's weakest beam as the noise reference. τ = 0.005 per reading is primary; 0.002 and 0.01 are sensitivity values;
- SNR-stratified miss, in peak-over-floor bins < 3, 3–6 and ≥ 6 dB.

## 6. Hypotheses and pass rules

**Primary configuration (declared now, the only one used for H1–H2):** B8, MLP-B, n = 49, α = 0.02, x = 1 dB, arm R.

| ID | Statement | Pass if |
|---|---|---|
| E1-H1 (**K1**) | Conformal BM-Case1 beats coarse4 at matched KPI | In ≥ 3 of the 5 scenarios, the primary config has mean readings < 20 **and** miss ≤ miss(C4) + 0.02. If it fails, **K1 triggers**: drop the efficiency claim and go reliability-only (letter). |
| E1-H2 | The ML predictor adds value over geometry | Primary config with MLP-B uses fewer mean readings than the same config with GEO in ≥ 3 of 5 scenarios, at miss within ±0.01 |
| E1-H3 | Model ordering beats coarse refinement at equal readings (no calibration) | FIXK with B8 + MLP-B, K = 8 (16 readings) has lower 1 dB miss than C8 in ≥ 3 of 5 scenarios |
| E1-H4 | Calibration survives order shift | Primary config in arm T: miss ≤ 0.02 + 0.02 in ≥ 4 of 5 scenarios |
| E1-H5 | Marginal validity (sanity) | Primary config, arm R: miss ≤ α + 2·SE in every scenario |

**Descriptive only:**
- All other configurations, including B16, MLP-BG (the GPS ablation) and α / n combinations.
- Readings-vs-miss frontiers.
- 2 / 3 dB KPIs, RSRP loss and effective rate.
- SNR strata.

**Outcomes (from SYNTHESIS kill rules):**
- **K1 triggers:** reliability-only letter.
- **K1 does not trigger:** E2 (censored calibration) next.

## 7. Outputs

In `BM/E1/`:
- `e1.py`;
- `results.csv.gz`;
- `summary.txt`;
- `run.log`;
- `REPORT.md`;
- `REVIEW.md`.

Peak memory < 4 GB. Runtime is reported.
