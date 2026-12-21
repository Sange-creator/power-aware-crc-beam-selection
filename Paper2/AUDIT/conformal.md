# Audit: conformal and statistical method code (MEASURED dev sites)

Auditor role: senior reviewer (ICML/TWC standard). Date 2026-12-22. Read-only audit. No repo file was changed.
Checks were run from a scratchpad with system `python3`, on MEASURED development scenarios 1, 2, 3, 4, 7 only.
Locked scenarios 5, 6, 8, 9, College Ave and the DeepMIMO test cities were not opened. Effects on Week 8 (locked) are estimated from code and dev numbers, not re-run.

Files read: Week4/pilot.py, Week5/budget.py, Week6/difficulty.py, Week7/shift.py, Week8/confirm.py, Week10/strata.py, Week11/mondrian.py, Week12/baselines.py (+ exploratory_coarse_cp.py), Week13/conf_search.py, Letter/l2_runs.py, Week3/calibrate.py (helpers).

## Summary

Most of the conformal machinery is correct. The quantile index ceil((1-a)(n+1)) with n < 9 giving an infinite cutoff is right, and there is no floating-point off-by-one for a = 0.01 to 0.2. The power-aware score, APS/RAPS, the weighted-CP quantile with the test point's mass at +inf, the Week 13 monotonised search score, and GHCP as written in L1_PROTOCOL are also implemented correctly. One point per sequence is used for fit, calibration and test, so calibration and test units are exchangeable within a site.

Four problems matter:

1. **CRITICAL: in-sample source scores for the `transfer` ranker.** Every "borrowed", "source_cp", "reweighted" and "topk_src" result for `transfer` uses source scores from a model trained on those same source scenarios. The scores are too optimistic, so the borrowed cutoff is too short. When the scores are cross-fitted, 2 of the 3 "unsafe" borrowed cells and 2 of the 3 "unsafe" reweighted cells in the letter become safe.
2. **MAJOR: normalised lists use ceil where floor is correct.** In every week except 13, `norm_cp` / `local_norm` round q·d up (ceil) instead of down (floor). That adds about 1 beam to 72–92% of requests. It also inflates the far-tercile "hard request" gain by 10–50%.
3. **MAJOR: the letter's sequence bootstrap under-covers.** It ignores the shared calibration draw within each split and the Monte Carlo error from only 100 splits. Its nominal 95% intervals covered the true site value 45 of 60 times (75%).
4. **MAJOR: "validity PASS" is true by construction.** Random within-site splits make the marginal guarantee a theorem, so these checks only test that the code is correct. They are not evidence about deployment shift. The per-deployment miss is very spread out: in Group E, 43% of splits are above 10%.

---

## CONFORMAL-01 (CRITICAL): `transfer` source scores are in-sample

**Where.** `Letter/l2_runs.py:141-159` (`pretrain(sources)`, then `w6.profile("transfer", model, ...)` on those same sources gives `src` (borrowed), `sS/sX` (reweighted) and `cs.source_tables` (topk_src, conf_search choice)). The same pattern is in `Week5/budget.py:67-81,91-93` (source_cp), `Week7/shift.py:72-88` (source_cp, weighted_source_cp), `Week8/confirm.py:50-66` and `Week13/conf_search.py:180-187`.

**What is wrong.** The pretrained network has seen every source row. The source score distribution for `transfer` is therefore an in-sample (training) distribution. It is not what a new site would produce. A cutoff borrowed from it is biased short, before any real site shift. `lookup` has no trained model and is not affected.

**Evidence (MEASURED dev, seed 0, F=6).** Cross-fitted means: score source group g with a model pretrained on the other source group only.

| held | source cutoff in-sample | cross-fitted | target miss, borrowed in-sample | cross-fitted | reweighted in-sample | cross-fitted |
|---|---|---|---|---|---|---|
| A | 22 | 34 | 0.132 | 0.064 | 0.157 | 0.084 |
| B | 18 | 25 | 0.221 | 0.140 | 0.178 | 0.123 |
| E | 27 | 31 | 0.099 | 0.076 | 0.100 | 0.089 |

(Target miss uses the seed-0 splits, every third split. The reported L2 values are borrowed/transfer 0.115 / 0.239 / 0.129 and reweighted/transfer 0.148 / 0.194 / 0.123.)

**Affects.**
- `Letter/l2_main/summary.txt` H2: the unsafe cells A/transfer and E/transfer likely become over-covering. Only B/lookup and B/transfer stay unsafe, so "both directions" still holds through lookup.
- H3 ("reweighting does not fix it"): it rests only on transfer cells A, B and E. After cross-fitting, only B (about 0.12) is likely to remain.
- Week 5 H2 source_cp transfer (B 0.241, A 0.117, E 0.129 at 6+9).
- Week 7 H3, and Week 8 C4 for transfer.
- Week 6 and later transfer difficulty betas are fitted on in-sample scores. This costs efficiency only, not validity.
- Week 13 H5 uses lookup only, so it is unaffected.

**Fix.** Cross-fit all source-derived quantities: leave one source group out of pretraining when scoring it. Then re-run L2, Week 5 and Week 7 on dev. Restate H2/H3 per ranker.

## CONFORMAL-02 (MAJOR): normalised lists use ceil(q·d) instead of floor(q·d)

**Where.** `Week6/difficulty.py:86` `np.ceil(q * d_top[test] - 1e-9)` (and the window variant, `:92`). The same expression is copied in `Week7/shift.py:114`, `Week8/confirm.py:91`, `Week10/strata.py:93`, `Week11/mondrian.py:37,48`, `Week12/baselines.py:168` and `Letter/l2_runs.py:193`.

**What is wrong.** The score is S/d and S is an integer. So S/d ≤ q ⟺ S ≤ floor(q·d). The exact conformal list is k = floor(q·d + 1e-9). Using ceil gives k = floor+1 whenever q·d is not an integer. Week 13 does this correctly (`k_of`: floor(q·d)+1 for score (k*−1)/d). The extra beam is conservative, so validity is unaffected, but both sizes and misses are biased.

**Evidence (MEASURED dev, lookup, 6+9, 300 splits).** ceil equals floor+1 for 92% / 72% / 91% of requests (A/B/E).

| group | mean size ceil | mean size floor | overall miss ceil → floor (100 splits) | far-tercile miss: power_cp / ceil / floor |
|---|---|---|---|---|
| A | 29.9 | 29.0 | 0.076 → 0.085 | 0.174 / 0.133 / 0.152 |
| B | 38.3 | 37.5 | 0.089 → 0.100 | 0.154 / 0.089 / 0.099 |
| E | 28.3 | 27.4 | 0.111 → 0.124 | 0.146 / 0.068 / 0.075 |

**Affects.**
- Week 8 C2 (size diff −8.5): about 0.9 beam more favourable with floor.
- Week 8 C3 (far-miss diff −0.064): about 0.01–0.02 smaller with floor. This is estimated from dev, because locked data was not re-run. It likely still passes.
- Dev far-tercile gains shrink by 10–50% (A: 0.041 → 0.022).
- `local_norm` sizes and misses in L2, and Weeks 6, 7 and 10–12, all shift by about 1 beam and about 1 pp.

**Fix.** Use `np.floor(q*d + 1e-9)` (and `floor(q*d)-1` for the window). Re-run dev. Report the corrected Week 8 numbers only as a labelled re-analysis.

## CONFORMAL-03 (MAJOR): the letter's sequence bootstrap CIs are anti-conservative

**Where.** `Letter/l2_runs.py:165-169` pools each sequence's misses over the splits. `Letter/l2_runs.py:234-237` then resamples sequences only.

**What is wrong.** The cutoff is shared by all test sequences in a split, so per-sequence outcomes are positively correlated through the calibration draw. Each sequence's average is also over only 100 splits. Resampling sequences ignores both the calibration-draw variance (per-split SD about 0.11) and the 100-split Monte Carlo error (MC SE about 0.011).

**Evidence (MEASURED dev, lookup `local`, 6+9).** The "truth" is the site value from 2000 splits: 0.092 / 0.093 / 0.094 for A/B/E. The test repeated the L2 bootstrap on 20 independent 100-split batches. The nominal 95% CI covered the truth in 17/20, 13/20 and 15/20 batches, which is 75% overall. The reported E local CI [0.100, 0.127] excludes the 2000-split value 0.094. E conf_search (0.117 [0.103, 0.131] for lookup) would count as "unsafe" under the letter's own H2 rule (lower end > α), even though it is valid by construction. It shares the same unlucky splits as `local`.

**Affects.** All bracketed intervals in `Letter/l2_main/summary.txt` and `L2_REPORT.md`. H1 is affected because the E upper end of 0.127 is only just below 0.13; with a correct interval it probably fails. The H2/H3 "lower end > α" decisions are also affected. Fixed-cutoff methods (borrowed) are less affected than calibrated ones.

**Fix.** Use 1000–2000 splits, which is cheap. Report an interval that includes the split variance, for example a two-way (split × sequence) bootstrap. Alternatively, report the MC SE for the site expectation and a separate per-deployment distribution.

## CONFORMAL-04 (MAJOR): the validity checks cannot fail, and the guarantee is marginal

**Where.**
- `Week8/confirm.py:136-137` (C1: `m <= ALPHA + 2*s`, where s is the MC SE over splits that reuse sequences).
- The H1 checks in `Week5/budget.py:153-155`, `Week6/difficulty.py:180-182`, `Week7/shift.py:155-157`, `Week12:220`, `Week13:282-284` and `Letter/l2_runs.py:257-259`.

**What is wrong.** Every split is a uniform random permutation of one-point-per-sequence units at a single site. Under that design, E[miss] ≤ α holds as a theorem: fit, calibration and test points are exchangeable, and ties only make it conservative. "C1 validity PASS" therefore tests code correctness only. It is not evidence of validity under deployment shift. Calibration-time vs request-time drift cannot be tested because scenarios 1–9 have no time order (P0 C5).

The quantity reported, "miss ≤ 10%", is also the average over calibration draws. A single deployment with 9 sweeps has a miss that is roughly Beta(1,9). L2 reports a Group E per-split SD of 0.113, 43% of splits above 0.10, and a maximum of 0.447.

**Affects.** The Week 8 "CONFIRMED" claim (C1 part) and every "validity PASS" in Weeks 5–13 and L2. The claims remain true, but they should be presented as the theorem plus a code check, not as empirical confirmation. G2-c's finding that local calibration is not per-site safe (12–22% of splits) is the same issue.

**Fix.** Describe these checks as sanity checks. Make the headline validity statement a training-conditional (PAC) one: P(miss > α + ε) ≤ δ, with the required n. Test shift robustness only in settings where exchangeability can fail: cross-site, College Ave with real timestamps (time-ordered replay), or day → night calibration.

## CONFORMAL-05 (MINOR): the guarantee is per sequence, not per request

**Where.** Test units are `pool[budget:]`, one random point per sequence (`Week6/difficulty.py:28`, used everywhere). Long drives are down-weighted compared with per-request traffic.

**Evidence (MEASURED dev, lookup).** Miss over all rows of the test sequences vs one point per sequence: power_cp B 6+9 0.079 vs 0.086; norm_cp B 0.096 vs 0.089, with size 35.4 vs 38.0. Miss differs by ≤ 1 pp everywhere; size differs by up to 2.6 beams.

**Fix.** State the target distribution (a uniform point of a uniform drive). Optionally also report the per-request numbers.

## CONFORMAL-06 (MINOR): the Mondrian group boundary uses the test points

**Where.** `Week11/mondrian.py:94` `near = rng_m <= np.median(rng_m)` over the whole pool, including the test units.

**What is wrong.** The median is a symmetric function of label-free features, so validity holds. But it cannot be deployed, because future requests are unknown when the threshold is set. A deployable rule takes the threshold from fit and calibration units, or from the source sites. The impact on the numbers is small; Mondrian at 6+9 mostly returns 64 anyway.

---

## Checked and found correct (no finding)

- **Quantile index:** `int(np.ceil((1-a)*(n+1)))` gives no floating-point mismatch for a ∈ {0.01, 0.05, 0.1, 0.15, 0.2} and n ≤ 500. n < 9 gives inf → 64 (Weeks 5–13), and the Week 4 integer form is equivalent.
- **Scores:** first rank within 1 dB (`Week5:30-34`, `Week6:44-52`) is consistent between the dB and ratio forms. Ties use a stable argsort, and discrete ties are conservative.
- **Weighted CP (`Week7/shift.py:42-53`):** the quantile has the test mass at +inf and the odds scale constant cancels. The density-ratio classifier is fit on the calibration points themselves (no split). That is a minor deviation, and the result is negative anyway.
- **APS/RAPS (`Week12:37-57`):** non-randomised, monotone sets. RAPS (λ, k_reg) is chosen on source data only, so there is no target data reuse.
- **Week 13:** the `kstar` monotonisation and `k_of` = floor(q·d)+1 are exact. The search structure is chosen on source data, and `free_oracle` is labelled as an oracle.
- **GHCP (`Letter:61-84`):** matches L1_PROTOCOL Eq. 5 (donor size, floor(o/2) = 7 removed, implicit +inf mass = (N−15)/(2(N−7))). The donor is excluded from calibration; including it gives w∞ ≈ 0.3, still > α. So H4 is an analytic consequence of K = 2 rather than an empirical finding, and the letter should say so.
- **Data reuse:** no target calibration data is used for method selection in Weeks 5–13 or L2.

## Scratch scripts (not in repo)

`/private/tmp/claude-501/s/825986092096/scratchpad/{norm_check,far_check,e_check,boot_check,insample,insample2,insample3,seqs}.py`
