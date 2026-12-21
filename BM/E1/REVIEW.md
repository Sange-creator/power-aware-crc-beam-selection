# E1 adversarial review (TWC-reviewer stance)

Reviewed 2026-12-22: `e1.py`, `summary.txt`, `results.csv.gz` and `run.log` against `PROTOCOL.md` (commit 05091ad). The reviewer's scratch code is outside the repo (`rev_e1.py`, `rev2.py` in the session scratchpad). It was not committed. MEASURED development data only (scenarios 1, 2, 3, 4, 7).

## 1. Independent reproduction

The reviewer wrote a separate loop-based implementation from the protocol text, not from `e1.py`. It covers:

- coarse search with its own refinement loop;
- the GEO order from a per-sample sort key;
- the score as the first rank at or above the threshold;
- the conformal K;
- cross-tower MLP pretraining;
- an **un-batched** last-layer fine-tune, one split at a time;
- K, readings and 1 dB miss.

Only the split RNG call sequence follows the code. That was needed to get the same splits.

**Result:** splits 0–5, every tower, arms R and T, n = 49, every scenario: 60 rows × 10 quantities = **600 of 600 match** the CSV (tolerance 6e-4 for `%.4g` rounding). The quantities are:

- n_test;
- C4 miss and readings;
- C8 miss;
- GEO-conformal K and miss;
- primary K, readings and miss;
- FIXK-8 miss.

Further checks:

- The pooled primary miss and readings recomputed from the CSV match the summary: s1 0.0220 / 15.64, s2 0.0088 / 15.66, s3 0.0144 / 14.71, s4 0.0130 / 14.71, s7 0.0196 / 20.99.
- The effective-rate formula reproduces (C4, split 0, s1: 2.534 vs 2.534 in the CSV).
- Readings are exactly |B| + K. Set-B beams are excluded from the ranked set, so nothing is counted twice. Coarse readings are 20 / 16 / 14 on 100% of samples, because the edge beams are never the coarse best.

## 2. Line-by-line protocol check

| Item | Verdict |
|---|---|
| Set-B (B8 = 0, 8, …, 56; B16 = every 4th) and the ranked set A \ B | OK |
| Miss at x dB on the served beam (served < max·10^(−x/10)) | OK |
| Score (0 if Set-B is within x dB, else first rank) and K = ⌈(1−α)(n+1)⌉-th smallest, else all | OK. At α = 0.02 and n = 49, K is the **maximum** of the 49 calibration scores. |
| Calibration: at most 3 samples from each of ⌈n/3⌉ sequences, disjoint from fit and test | OK (asserted in code; reproduced) |
| 6 fit sweeps from distinct sequences; fine-tune on these only, last layer | OK |
| Pretraining on the other two towers only, no target labels | OK. Target data enter only as unlabeled features for the logged "top-1 before fine-tune" diagnostic. |
| Arm T: earliest ⌈N/2⌉ sequences per scenario by seq_index for fit and calibration, latest for test | OK |
| Per-scenario reporting with tower-level calibration | OK |
| H1–H5 pass rules | Applied exactly as written (see §3) |
| Blinding guard | Raises `RuntimeError` for anything outside {1, 2, 3, 4, 7} and for a data root other than `Gathered_data_DEV`. Week12's `load` is also patched. The Week3 loader asserts on locked scenarios as a second layer. **OK** |
| Calibrated GPS for 3 and 4 | `calibrate.load` uses `unit2_loc_cal` for 3 and 4. OK |

## 3. Findings

**FATAL: none.** No leakage, no double counting and no wrong pass rule were found. Every number checked reproduces.

**MAJOR**

- **M1. H1 passes on the letter of the rule, but the title claim "beats coarse4 at matched KPI" is not supported.**
  - The +0.02 margin equals α. The primary misses 4–9× more often than C4: 0.9–2.2% vs 0–0.33%.
  - At equal readings the ML ordering does **not** beat C4. FIXK B8 MLP-B K = 12 (20 readings) misses 0.003 / 0.000 / 0.001 / 0.001 / 0.017, against C4 at 0.002 / 0 / 0.003 / 0 / 0.
  - A trivial non-ML, uncalibrated variant, B16 GEO K = 2 (18 readings), misses 0.008 / 0.003 / 0.016 / 0.009 / 0.000. That is about the primary's KPI at 2–3 more readings.
  - So the honest efficiency gain is about 2–3 readings over the best simple geometry, and about 4–5 readings over C4 at a higher miss rate.
  - **The verdict stands (K1 does not trigger), but the claim must be worded as a trade-off.**
- **M2. Calibration buys the guarantee and site adaptivity, not efficiency.** In s1–s4, fixed K = 8 (16 readings) has lower miss than the conformal primary (about 15.6 readings). The value of conformal shows at s7, where fixed K = 8 misses 5.3% and conformal raises K to about 13 (21 readings) and holds 2%. The paper should be framed this way.
- **M3. Validity is marginal and tower-level only.**
  - H5 FAIL at s1 (0.0220 > 0.0214) stands. Calibration pools s1 and s2, and s2 runs at 0.0088.
  - Calibration is sequence-weighted (at most 3 per sequence), while test is sample-weighted. Sequence lengths vary from 40 to 238 in s2 and from 3 to 50 in s7, so exchangeability is only approximate even at tower level.
  - Conditional on one calibration draw, P(split miss > 2α) is 7%, 4% and 14% at towers A, B and E. **Do not claim per-scenario or per-deployment (conditional) coverage.**

**MINOR**

- **H5 SE definition.** H5 uses the MC SE across splits (about 0.0007), following the E0-H2 precedent. With a bootstrap-scale SE (about 0.0025) s1 would pass. The literal FAIL stands; report both.
- **Effective rate.** It uses SNR = P_served / P_min with no −1. The weakest beam is not pure noise: the median peak-over-floor is 2.8 dB at s7 and 4.2–4.6 dB at s3 and s4. With −1, C4's rate falls by about 9% (2.534 → 2.299 in the checked split). Primary-vs-C4 rate margins are ≤ 0.05 (≤ 2.5%), and C4 wins at s7. **Claim no rate advantage.**
- **s7 is mostly in the < 3 dB SNR bin.** The 1 dB KPI there is close to noise, and cross-tower top-1 is about 0.14. Both explain the failures of H1 and H3 at s7.
- **MLP-BG uses an unaligned cross-tower GPS frame** (deviation 2). Target top-1 drops to about 0.20 at tower B. "GPS does not help" cannot be concluded; it is a handicapped ablation.
- **Training hyperparameters** (deviation 1) are not in the protocol. Saying they were "fixed before results" cannot be verified from the records, because smoke runs printed numbers. Label them as implementer choices.
- **Arm T has one fixed test set.** Its CI reflects sequence resampling only.
- **LIST is quoted from E0**, which used a different design. It is not a matched baseline.

## 4. What may be claimed (development evidence only)

- K1 does not trigger under the pre-registered rule, so E2 is next.
- At towers A and B, conformal BM-Case1 (B8 plus a cross-tower MLP fine-tuned on 6 sweeps) uses 14.7–15.7 readings vs 20 for C4. Tower-level 1 dB miss is 1.4–1.5%, at or below α = 2%. C4 itself misses about 0.2%.
- The model ordering beats ±4 refinement at 16 readings in 4 of 5 scenarios.
- MLP-B roughly halves the readings of conformal GEO at B8. It does not beat B16 GEO, which needs about 18 readings.
- Coverage survives the order-forward shift (arm T miss 0.9–2.5%).
- Marginal coverage holds at tower level only.

**Not claimable:**

- "beats coarse search at matched KPI";
- per-scenario or conditional coverage;
- an effective-rate gain;
- "GPS is useless";
- any efficiency gain at tower E.
