# Audit synthesis: what is wrong, what is new, how to publish

Date: 2026-12-22. Read-only audit over 8 areas (data, conformal, evaluation, simulation, G2 code, theory, approach, opportunity). Each finding was checked by a second, adversarial reviewer. This file uses the **reviewer's numbers and severity** wherever the two disagree. Detail is in the per-area files in this folder (`<area>.md`, `<area>_verify.md`).

Labels: **MEASURED** means DeepSense dev scenarios 1, 2, 3, 4 and 7 only. **SIMULATED** means DeepMIMO train cities only. No locked data was opened (scenarios 5, 6, 8, 9; College Ave; DeepMIMO test cities).

**Bottom line.** No coding bug invalidates a conformal guarantee. The guarantee code is correct: quantile index, weighted CP, the G2 certificates and the proofs.

The problems lie elsewhere:

- **The baseline.** A plain coarse-to-fine search beats every conformal list on both readings and misses.
- **The framing.** "Validity confirmed" checks cannot fail, and the held-out site does not show that borrowing is unsafe.
- **The evaluation.** Confidence intervals are too narrow. Source scores are computed on the same data the model was trained on.
- **The data.** Much of the measured data sits near the noise floor. The simulated population and codebook are unrealistic.

The paper is publishable after a reformulation (Section 5), not in its current form.

---

## 1. Confirmed and partly confirmed findings (deduplicated, by severity)

IDs in brackets are the source findings that were merged.

### CRITICAL

| # | Finding | Exact fix | Numbers/claims to correct |
|---|---|---|---|
| C1 | **Conformal lists are dominated by a trivial hierarchical search** [APPROACH-01]. MEASURED dev: coarse4 (every 4th beam, then ±2) uses 20 readings and misses 0.0–0.3% raw (0.1–0.5% floor-subtracted). The conformal lists use 27–38 readings and miss 8–11%. Even with no calibration sweeps, coarse(8,±3) uses 14 readings and misses 2.7–9.8%. That beats the 25-sweep lists (16–18 beams at about 8.5%). A list cannot use the powers it has already read, so by design it loses to any two-stage search. | Stop using list length as the efficiency metric. Measure efficiency as total readings or overhead. Always compare against coarse4, coarse8 and the NR P1→P2 hierarchical search. | `paper/main.tex` abstract (line 21) and line 187 ("34.9→26.4"): add the coarse baseline or remove the efficiency claim. Retract `Week8/REPORT.md:39` ("72–75% fewer readings than a full sweep", a strawman comparison). Present every list-length comparison in G2-a (31–47 beams) and G2-c (39–44 beams) as a calibration statistic, not an efficiency result. |

### MAJOR

| # | Finding | Exact fix | Numbers/claims to correct |
|---|---|---|---|
| M1 | **Held-out site 8/9 does not show that borrowed calibration is unsafe** [EVALUATION-01]. The plain borrowed cutoff was valid in all 4 cells (0.093, 0.077, 0.051, 0.047; `Week8/summary.txt:24,32,40,48`). On site 5 it was also valid. Only the reweighted variant failed, in lookup B15 (0.118). In the primary cell, borrowing gave the same length as local calibration (35.0 vs 34.9) with 9 fewer sweeps. C4 was met legitimately as pre-registered ("source OR weighted"). | Reword: "on the held-out site, borrowed cutoffs were valid; the failure is shown on development towers only". Make borrowed failure a primary hypothesis for College Ave. | `main.tex:224` (Conclusion), `docs/STATUS_REPORT.md:193`, `Week8/REPORT.md:49`. |
| M2 | **Within-site "validity PASS" checks hold by construction. The per-site law is the known Beta(1,9)** [CONFORMAL-04, EVALUATION-02, part of APPROACH-05]. Random permutations at one site make E[miss] ≤ α a theorem, so C1 and every H1 can fail only through a bug or Monte Carlo noise. With n = 9, P(miss > 0.2) = 0.8⁹ = 0.134 and P(miss > 0.15) = 0.85⁹ = 0.232. Observed values: SIMULATED 0.132 / 0.212; MEASURED 12–15% / 21–22%. G2-c C5 was pre-registered at ε = 0.05 after G2-a had already shown V = 0.177 there. | Relabel these as sanity and code checks. Cite Vovk 2012 for the per-site law. Make a training-conditional (PAC) statement the headline, with the n it requires. Test validity only where exchangeability can break: across sites, forward in time, or day versus night. | Week 8 "CONFIRMED" (C1 part); every "validity PASS" in Weeks 5–13 and L2; `PROJECT.md` "SIMULATED V 0.21; MEASURED 12–22%"; `REPORT_G2c` C5 PASS and "Can claim". |
| M3 | **The confidence intervals under-cover** [DATA-02, CONFORMAL-03, EVALUATION-03]. `boot()` in `Letter/l2_runs.py:165-169,234-237` averages each sequence over 100 fixed splits, then resamples sequences only. It ignores the shared calibration draw and the 100-split Monte Carlo error (SE about 0.011). The L2-style 95% CI covered the 2000-split value in only 75–80% of batches. The E local 0.113 [0.100, 0.127] excludes the long-run value of 0.093. | Use at least 2000 splits. Report a two-level (split × sequence) bootstrap, or the Monte Carlo SE plus the per-deployment miss distribution. | The L2 headline table: replace E local 11.3% with about 9.3% and widen every "Local" CI. **H1 at tower E likely FAILS with a correct CI** (upper bound about 13.5–13.9% against the 13% tolerance), even though the long-run miss is valid. Restate the E flag as noise. Remove the line "bootstrap is the honest interval". Also fix the P0 C3 intervals. |
| M4 | **L2's "six pre-registered hypotheses confirmed" re-reads known results on the same splits** [EVALUATION-03]. The seed `1000*t+split` is identical in L2, Week 5 and Week 6. The H1 tolerance was set after P0 showed E at [10.1, 12.7]. | Label L2 as a consolidation, not a confirmation. | README "All six confirmed"; STATUS_REPORT "All six were confirmed". |
| M5 | **Transfer-ranker source scores are in-sample** [CONFORMAL-01]. `pretrain()` trains on all source rows, and those same rows build `src`, `sS/sX` and `source_tables`. Seed 0, F = 6: source cutoffs are 22/18/27 in-sample vs 34/25/31 cross-fitted. Borrowed target miss moves from 0.127/0.226/0.101 to 0.061/0.143/0.077, and reweighted from 0.152/0.182/0.101 to 0.080/0.126/0.089. The lookup ranker is unaffected. | Cross-fit every source-derived quantity: score each source group with a model pretrained without it. Re-run L2, Week 5 and Week 7 on dev, and restate H2/H3 per ranker. | L2 H2: transfer A 0.115 and E 0.129 "unsafe" probably become over-covering; transfer B 0.239 falls to about 0.14. H3 "reweighted unsafe" then rests on transfer B alone (about 0.12). Also Week 5 H2 source_cp transfer (0.117/0.241/0.129), Week 7 H3, and Week 8 C4 (transfer). H2 still survives through lookup B. |
| M6 | **Near-floor measured data; marginal coverage hides a conditional failure** [DATA-01, APPROACH-03]. MEASURED, floor = per-sample weakest beam. Median best-beam signal-to-floor ratio is 7.9/8.0/2.8/2.0/−0.4 dB for scenarios 1/2/3/4/7, and 53.6% of scenario-7 rows have their peak less than 3 dB above the floor. Good beams at site 7 drop from 17.8 to 4.7 after floor subtraction. Local lookup CP at scenario 7 misses 15.9% on samples with a peak ≥ 3 dB and 3.5% on flat samples. At scenario 4 it misses 14.0% on samples with a peak ≥ 6 dB. P0's noise-floor check tested only validity (A3), which holds for any label. | Pre-register SNR-stratified reporting, or treat samples below about 5 dB as outage. Use floor-subtracted powers for lengths and readings. Try Mondrian (SNR-bin) calibration. Report each site's SNR distribution. | L2 claim 4 ("local calibration holds at all towers") needs the conditional caveat. Tower E as evidence for power-aware lists. The Week 12/13 "site 7 is easy" explanation. The Week 13 site-7 "−27% readings" win, which also comes at 11.7% vs 2.8% misses and is not a real win. Restate P0 C2 as validity-only. |
| M7 | **The metric does not match how the field judges beam management** [APPROACH-04]. The 1 dB rule equals 3GPP KPI-1, but 3GPP evaluates it at x = 1/2/3 dB with K ≤ 5, together with the average RSRP loss and the overhead. Our K is 26–40. No report gives the size of a miss or effective rate versus overhead. | Apply CRC to a bounded continuous loss (min(dB loss, L), or P(loss > 3 dB)). Report KPI-1 at 1/2/3 dB for small K, the average RSRP loss, and effective rate (1 − T_train/T_frame)·log2(1+SNR) versus overhead. | Every headline metric. Nothing changes numerically; it is a missing analysis that a reviewer will require. |
| M8 | **GPS-only input is non-standard; there is no 3GPP BM-Case1 (Set-B RSRP) baseline** [APPROACH-06]. MEASURED: the best of every 4th beam is alone within 1 dB in 84–98% of requests (misses 16.2/5.4/6.4/4.8/2.5%). The reviewer corrected two points: the G1 numbers are SIMULATED, and the Week 12 exploratory method ranks coarse beams by position, so it does not predict from Set-B input. | Add a Set-B → Set-A conformal top-K method, with GPS as an ablation. | Choice of main model; scope of the G1 NO-GO. |
| M9 | **Deployment premise and site exchangeability** [APPROACH-02, APPROACH-05]. Scarce full narrow-beam sweeps are a defensible premise, but the realistic feedback is censored. 31/46/65/70/83% of requests have more than 4 beams within 1 dB, so a top-4 report gives a conservative score. Borrowing for a per-site guarantee needs exchangeable sites. G2-c failed under population shift: fresh cities are harder (oracle 36.5 vs 30.9; V above the bound in 17/27 cells). | Model the labels NR actually delivers: censored top-N reports and occasional probes at duty cycle p. Either handle the shift explicitly (f-divergence-robust conformal at site-rank level, Cauchois et al.) or move to a monitoring guarantee. | G2 method claims; G2-d design. |
| M10 | **The source term in PC rarely binds** [G2CODE-3, part of EVALUATION-02]. `pc_lambda` returns max(q_(r), X_(n)) ≥ M1. At ε = 0.1 and n = 9, PC equals local M1 in 80–92% of runs (+0.5 to 2.3 beams). At ε = 0.05 it equals M1 in 61–71% of runs (+2.8 to 5.2 beams). The violation cut from 0.132 to 0.100–0.110 is mechanical. | Report the binding fraction. Compare PC with local-only rules at matched mean length (a higher order statistic, or local PAC at matched δ). Pre-register settings where the source term binds. | `REPORT_G2c` framing ("per-site guarantee from 1–16 towers + 9 sweeps"); C4. |
| M11 | **Simulated users with no coverage count as automatic hits** [SIMULATION-2, G2CODE-2, with SIMULATION-1 merged]. `g2a.py:64-67` and `g2c.py:159-162` add the −25 dB floor. Users below it have all 64 beams within 1 dB, so they score S = 1. Over 51 towers the median share is 6.4% and the maximum 42% (Columbus BS2). Dropping SNR < 0 users raises Columbus BS2 q90 from 17.9 to 26.0 (+45%). The −25 dB floor gives a median peak/median of 21–24 dB, against 2–7 dB MEASURED. The SIMULATION-1 claim of "19–25 dB below the fitted floor" compares different reference levels and was refuted. | Exclude users below an SNR threshold (0 or 5 dB) or count them as outage. Report the share removed per tower. Keep −25 dB only as a labelled high-SNR sensitivity run. | All G2-a/G2-c list, miss and V numbers. Tower heterogeneity, e.g. ICC 0.58 in `REVIEW.md:52`. The fresh-vs-G2-a gap (4.3 → 3.7 beams) and the C1 diagnosis are robust to this. |
| M12 | **The simulated "64 beams" are not a physical codebook** [SIMULATION-3]. `P64 = P256.reshape(n,64,4).max(2)` takes the best of 4 narrow beams from a 64-element array. DeepSense uses 16 elements. Against a real 16-element codebook on the same users, q90 is NY0 30.1/26.5, NY1 38.3/34.8, PHX0 36.0/23.8 (+51%). `scoping/data.md:12` wrongly says this matches the real setting. | Build `array_gain(b64−u, 16)` per tower as the primary codebook. Keep max-of-4 only as a labelled variant. | Oracle 29.7 and 36.5; every primary 64-beam G2 number; any "sim stands in for DeepSense" claim. |
| M13 | **The D4/D4′ lower bound is invalid on its own model** [THEORY-01]. Assumption A1 is false: off-lobe reads vary by about 12 dB at 1 dB noise, so they carry information. A model-free Bayesian sidelobe search needs 3.75/5.28/7.76 reads (N = 16/32/64) at success ≈ 0.95, below B′ = 4.47/7.96/14.64. This is MAJOR because D4 is not the headline after D32; it is CRITICAL if D4 stays in the paper. | Withdraw "valid lower bound". Either derive a Fano / noisy-20-questions bound with an explicit sidelobe model, or drop D4 as theory. | `D4_SKETCH.md` P4/P4′ PASS, "valid but loose", F3; D28 "bound valid in all 36 cases"; the kill-rule ratios 3.1–7.6. |
| M14 | **Inference on one held-out site from the same campaign** [EVALUATION-04]. Site 8/9 is 114.9 m from dev tower 1/2. The 100 m independence rule was set after those coordinates were known. All reported SEs are within one site. | Describe the result as one held-out tower in the same campaign. Make no site-level generalisation claim. College Ave is the first real cross-site test. | Week 8 "CONFIRMED"; the "arbitrary site shift" wording in the Contributions; STATUS_REPORT "strongest real result". |

### MINOR (fix, disclose or relabel)

| # | Finding | Fix / correction |
|---|---|---|
| m1 | **Normalised list uses ceil(q·d), but the exact rule is floor(q·d)** [CONFORMAL-02]. `Week6/difficulty.py:86,92` and copies in Week 7, 8, 10, 11, 12 and L2. About +1 beam on 72–93% of requests, and about 1 pp lower miss. Conservative. | Use `np.floor(q*d+1e-9)`. Re-run dev. Report the Week 8 C2/C3 correction only as a labelled re-analysis (C2 improves by about 0.9 beam; far-miss gain not verified). |
| m2 | **Time drift within a site** [DATA-03, OPPORTUNITY-05]. In a time-forward design, scenario 4 misses 11.5% (vs 9.8% random, about 5 SE). The other scenarios sit at 8.2–9.4%. Whether `seq_index` follows time is unverified. | Add a time-forward arm and verify the time order. |
| m3 | **Oracle M8 is set at α, while per-site methods aim at β** [G2CODE-1]. β-oracle 25.1 vs α-oracle 36.5. PC K8/n19 comes out "below the oracle". | Add list / q_t(β). |
| m4 | **Product-frontier claims overreach at M = 64** [THEORY-03]. A scaled rule is valid at 0.0559 < 0.0671. | Scope the bound to the scale-free model or class A0. Remove "exact", "sharp" and "minimum K"; fix `LIT_FRONTIER:50` and `REPORT_G2c:73`. |
| m5 | **Novelty and citations** [THEORY-04]. b_k is Wilks' (1941) tolerance-limit failure probability. The Ramsey step can be replaced by a greedy construction. | Cite Wilks, Krishnamoorthy & Mathew, and Learn-then-Test. Present the result as a lemma. |
| m6 | **A-pop slack is loose** [THEORY-05]. An exact binomial bound at λ̂ gives η 0.022 vs DKW 0.039 (N′ = 1000). | Optional tightening. |
| m7 | **Sidelobe-aware search beats the D4 comparators** [THEORY-02]: 4–5× fewer reads than coarse/climb. | Add it as a baseline if any search section is kept. |
| m8 | **Centroid-yaw rule** [SIMULATION-4]. At PHX bs0, 81% of kept users get their strongest path from behind the array; COL bs1 30%. | Use the yaw with maximum front power, or 3 × 120° sectors. |
| m9 | **Map patch too small** [SIMULATION-5]. A median of 18% of users lie outside the ±128 m patch. | Use a caveat on the G1-a NO-GO, or a 256 m patch. |
| m10 | **Single-frequency fading** [SIMULATION-6]. The best beam is the same for 79% of users. | Disclose. |
| m11 | **Pooled-51 overstated** [G2CODE-4]. Pooled V is above the bound in 2 of 27 cells, within 1 SE. | Reword `REPORT_G2c.md:43`. |
| m12 | **The MEASURED "area" metric is drive-weighted** [G2CODE-5]. | Relabel it, and do not compare it with the simulated area metric. |
| m13 | **Target is a point per sequence, not per request** [CONFORMAL-05]. The effect is ≤ 1 pp. | State the target distribution. |
| m14 | **Mondrian threshold uses test points** [CONFORMAL-06]. | Set the threshold from fit and calibration data. |
| m15 | **Week 2 settings tuned on a random-row split** [DATA-05]. | Mark as exploratory. |
| m16 | **Locked-scenario data loaded in Week 1** [DATA-06, EVALUATION-08]. Scenarios 5, 6, 8, 9: shape asserts and metadata only. "Scenario 6 unread" is literally false. | Add a guard to the loops and disclose that the metadata was seen. |
| m17 | **Scenario 5's BS is 38.6 m from site A's BS** [DATA-04]. Route overlap is unverified. | The owner checks positions only and records the result. |
| m18 | **README overstates pre-registration** [EVALUATION-06]. Weeks 1–4 and 9; P0 and L1 timing. | Reword, and commit the protocol separately with a dry-run log. |
| m19 | **Stale claims and ranges** [EVALUATION-07]. The circular hard-request claim in `PROJECT.md:42` and the Week 8 REPORT; "13–17%" should be 11.2–15.2%; "up to 24%" should be 26.9%. | Correct them. |
| m20 | **The 9-sweep budget rule optimises the marginal list only** [EVALUATION-09]. Per-site V is 0.132 at n = 9 vs 0.072 at n = 19. | State the criterion, and give the per-site version of the rule. |
| m21 | **G2-d design reacts to G2-c** [EVALUATION-05]. | Label it as development; fix C1 and its multiplicity rule before confirmation. |

## 2. Refuted, overstated or unverified items (one line each)

- DATA-03: "12.3% at scenario 4" is refuted; the reviewer measured 11.5%. A random permutation is the standard exchangeable design, not a defect.
- DATA-04: the distances 114.9 m to {8,9} and 370 m to {3,4} are wrong; the correct figures are 153.4 m and 397.5 m. (114.9 m is the 8/9 to 1/2 distance.)
- DATA-01: "a code bug" is refuted. Marginal CP promises nothing per stratum; the issue is one of reporting and design.
- CONFORMAL-01: the cross-fitted model learns from one group instead of two, so it may over-correct. The size of the true bias is bracketed, not pinned down.
- CONFORMAL-02: the far-tercile effects (10–50%) are unverified.
- CONFORMAL-05: the per-request numbers are unverified.
- SIMULATION-1: "19–25 dB below the fitted floor" is refuted (different reference levels), as is "uniformly 7–34% longer" (the reviewer found −3% to +45% by tower).
- SIMULATION-4: Los Angeles bs0 and Denver bs1 were not rechecked.
- G2CODE-2: the sub-claim "median over all users" is negligible (flat share 11.2% vs 11.3%). The G2-a β-oracle of 20.5 is unverified.
- APPROACH-01: the "40× misses" figure compares a dev-site baseline with a site-8/9 list, which is not like for like.
- APPROACH-05: "valid only with no site shift" is overstated. Heterogeneous exchangeable sites are allowed; what failed was population shift.
- APPROACH-06: "G1 numbers are measured" is wrong (they are SIMULATED). The Week 12 method does not use Set-B input.
- EVALUATION-05: "G2-d removes the shift" is overstated; a shift arm is pre-declared.
- OPPORTUNITY-01 as a headline is refuted. At K = 16 every target gets all 16 other cities, so concentration is mechanical. PC K16 also fails the equal-V test.
- OPPORTUNITY-02's "leak" reading is refuted. PC is marginal over cities, and Barber et al. 2023 already give shift bounds.
- OPPORTUNITY-03: the budgets were unequal (19 vs 6 sweeps), and guided search falls back to free search in up to 54% of splits.
- OPPORTUNITY-04: the order reverses on g2a24.
- Negative check: G2-c keeps the rest of each fit drive in the test set, but this changes results by ≤ 0.0005.
- Unverified: whether `seq_index` is time order, scenario 5 route overlap, the DATA-05 0.43 m step, and the SIMULATION-6 neighbour-agreement figure.

## 3. Wrong approaches: what to abandon and the standard replacement

| Current approach | Why it fails review | Standard alternative |
|---|---|---|
| List length vs a full sweep as the efficiency metric | A strawman comparison, and dominated by coarse4 | Readings or overhead (OFDM symbols) against hierarchical search (NR P1→P2, coarse4/coarse8) and a Bayesian sidelobe search; effective rate vs overhead |
| Binary 1 dB miss at K = 26–40 | Not how 3GPP evaluates beam management | KPI-1 at x = 1/2/3 dB with K ≤ 5, average RSRP loss, CRC on a bounded continuous loss |
| GPS / position-only ranker as the main model | Not in NR reporting, and transfers poorly | 3GPP BM-Case1: Set-B RSRPs (+ position) → Set-A top-K; position as an ablation |
| Within-site random splits presented as "confirmation" | Validity holds by construction | Sanity check only. Confirmation comes cross-site, forward in time, or on new campaigns. Headline a training-conditional PAC statement |
| Sequence-only bootstrap over 100 fixed splits | Under-covers (75–80%) | ≥ 2000 splits and a two-level bootstrap, or MC SE plus the per-deployment distribution |
| Source scores computed on the training sources | Biases borrowed cutoffs short | Cross-fitting (as in split / CV+ conformal) |
| Raw-power labels at all SNRs | Flat profiles inflate coverage | SNR-stratified (Mondrian) reporting, outage treatment, floor-subtracted lengths |
| Re-reading old splits and calling it a new test | Not independent | New splits, new data, protocol and code committed separately |
| Borrowing for per-site PAC while assuming exchangeable sites | Contradicts the deployment-shift premise | Robust (f-divergence) conformal at site level, or online monitoring with censored feedback |
| PC vs M1 at different mean lengths | The gain is mechanical | Matched-length comparison with local order-statistic / local-PAC and shrinkage baselines |
| α-oracle as the reference for β-level methods | Misleading ratios | β-oracle for per-site methods |
| Sim: −25 dB floor, noise-only users counted, max-of-4 beams, centroid yaw | Unrealistic population | 16-element 64-beam codebook, SNR cut-off, floor sensitivity, sector yaw; the sim gives breadth only |
| D4 "lower bound" under assumption A1 | Invalid | An information-theoretic bound with a sidelobe model, or drop D4 |
| "Exact / sharp frontier" at M = 64 | Counterexample exists | Scope to the scale-free model / class A0, and cite Wilks |

## 4. Strongest new findings (all EXPLORATORY on dev or sim; none confirmed)

1. **Hierarchical search dominates conformal lists** (MEASURED dev). coarse4 uses 20 readings at ≤ 0.5% misses; coarse(8,±3) uses 14 readings at 2.7–9.8%. Lists use 27–38 readings at about 10%. *Confirm:* pre-register as a primary comparison on College Ave, one shot.
2. **Set-B measurements carry most of the information** (MEASURED). The best of every 4th beam is within 1 dB in 84–98% of requests. This makes a conformal top-K from Set-B input with a small K plausible. *Confirm:* a pre-registered dev protocol, then College Ave.
3. **Marginal coverage hides an SNR-conditional failure** (MEASURED). At scenario 7, misses are 15.9% on samples with a real peak vs 3.5% on flat samples; at scenario 4, 14.0% on samples with a peak ≥ 6 dB. The data sit near the floor (median signal-to-floor −0.4 dB at site 7). *Confirm:* an SNR-Mondrian method on dev (pre-registered), then College Ave.
4. **Part of the "borrowed is unsafe" evidence is an in-sample artefact** (MEASURED). After cross-fitting, transfer A and E over-cover and B is about 0.14. What survives: lookup B is unsafe, and lookup E over-covers. Together with M1 (site 8/9 borrowed valid), the honest claim is "borrowed calibration has no per-site control: it may over- or under-cover", not "unsafe". *Confirm:* a cross-fitted re-run on dev, then the College Ave primary hypothesis.
5. **Within-site time drift** (MEASURED): +1.7 pp at scenario 4 in a time-forward design. *Confirm:* verify that `seq_index` follows time, then a pre-registered time-forward arm and College Ave in time order.
6. **Censored reports are the realistic label** (MEASURED). 31–83% of requests have more than 4 good beams, so top-4 reports give conservative scores. This opens a real methods problem: conformal calibration from censored top-N feedback plus sparse probes. *Confirm:* simulate censoring on dev; no new data needed.
7. **A sidelobe-aware Bayesian search reads 4–5× fewer beams than coarse/climb** (SYNTHETIC single-path). *Confirm:* DeepMIMO multipath with the fixed codebook, and dev measured 64-beam profiles. It could be a strong baseline, or the adaptive core of the method.
8. **Reporting statistics for heterogeneity** (SIMULATED). Equal-V test, worst-decile V and hardness–V correlation. Borrowed risk concentrates on hard towers, but this is partly mechanical. Use these as diagnostics, not as a headline.

## 5. Gated publication plan

### Headline claim (proposed)

> At a new mmWave cell, a beam-management predictor that uses Set-B measurements can be given a distribution-free, SNR-conditional reliability guarantee: KPI-1 at x dB with a conformally chosen small top-K. Calibration uses censored top-N reports plus a few probes. This comes at lower measured overhead than hierarchical search at matched KPI. Calibrating at the site itself is necessary: borrowed calibration has no per-site control under deployment shift (measured: it both over- and under-covers).

### Contributions

1. Conformal risk control for BM-Case1 top-K with a bounded RSRP loss, with an SNR-conditional (Mondrian) version.
2. Calibration from censored top-N reports plus sparse probes, with a validity proof (conservative-score argument) and the cost of censoring.
3. A training-conditional per-site statement (Vovk / Wilks), with an honest budget rule (marginal vs per-site).
4. Measured evidence on DeepSense dev plus one or two pre-registered held-out campaigns. Baselines: coarse4/8, NR P1→P2, Bayesian sidelobe search, GPS lookup, local / borrowed / cross-fitted borrowed.
5. SIMULATED breadth (fixed DeepMIMO) for 256 beams and heterogeneity, clearly labelled.

### Required experiments (all feasible on an M1 with 8 GB)

- **E0 Corrections re-analysis** (dev, MEASURED). Cross-fitting, floor rule, 2000 splits with two-level CIs, time-forward arm, SNR strata. NumPy plus a small MLP; minutes to about 1 hour.
- **E1 BM-Case1 conformal** (dev, pre-registered). Set-B = every 4th or 8th beam. Metrics: readings, KPI-1 at 1/2/3 dB, RSRP loss, effective rate. Every baseline from contribution 4. Under 1 hour.
- **E2 Censored calibration** (dev). Top-4 reports, quantised differential RSRP, probe rate p ∈ {1, 5, 10}%. Under 1 hour.
- **E3 Simulation rebuild** (SIMULATED). 16-element codebook, SNR cut-off, floor sweep {0, −6, −15, −25} dB, sector yaw, using existing DeepMIMO paths (no new ray tracing). Hours, within 8 GB if processed per tower.
- **E4 One-shot confirmations.** College Ave (MEASURED, different campaign) and the DeepMIMO test cities (SIMULATED), frozen code, each one time.

### New data and approvals needed (owner decisions)

- Approve College Ave as the one-shot confirmation, with a protocol written first.
- Decide the status of scenario 6. It was loaded for a shape check in Week 1; is it still usable as locked?
- Optionally, more independent measured 60 GHz 64-beam campaigns (e.g. other DeepSense scenarios). This needs download approval and a licence check.
- Owner checks scenario 5 route overlap (positions only).

### Kill rules (written before E1–E4)

- **K1.** If Set-B conformal top-K does not beat coarse4 in readings at matched KPI-1 (1 dB, ≤ 2% miss difference) on ≥ 3 of 5 dev scenarios, drop the efficiency claim and go reliability-only (letter).
- **K2.** If, after cross-fitting, borrowed miss is within α ± 0.02 at all dev towers for both rankers, drop "borrowed fails" from the headline.
- **K3.** If the SNR-Mondrian method cannot keep the per-bin miss ≤ α + 0.03 at ≤ 19 sweeps, report it as a limitation and do not claim conditional control.
- **K4.** If College Ave fails a primary hypothesis, report the failure. Never retune on it.
- **K5.** If the fixed simulation removes the between-tower heterogeneity, drop simulation-based heterogeneity claims.

### Venues, ranked by fit (acceptance probabilities are honest judgements, assuming E0–E4 are done well)

| Rank | Venue | Fit | P(accept) |
|---|---|---|---|
| 1 | IEEE TMLCN | ML reliability for comms; measured data plus conformal fits well | 30–40% |
| 2 | IEEE Wireless Comm. Letters (short version of E0 + E1) | Quick, narrow, measured | 35–45% |
| 3 | IEEE TCCN | Needs the censored-feedback contribution | 25–35% |
| 4 | IEEE TWC | Needs ≥ 2 independent measured held-out sites plus a full overhead/rate analysis | 15–25% |
| 5 | IEEE JSAC | Only through a fitting special issue | ~10% |
| 6 | AISTATS | Only if contribution 2 becomes a real theorem (censored / online CRC under drift) | ~10% |
| 7 | ICML / NeurIPS | The theory is a Wilks plus exchangeable-rank lemma; not competitive as it stands | < 5% |

In its current form (before any fixes), I would estimate a TWC or TCCN submission at about 5–10%, because of C1, M1–M3 and M7.

## 6. First 5 actions, in order

1. **Correct the records.** This is the owner's edit; the audit is read-only. Retract `Week8/REPORT.md:39`. Reword the borrowed-unsafe claim in `main.tex:224`, `STATUS_REPORT:193` and `Week8/REPORT:49`. Relabel L2 as a consolidation. Withdraw the D4 bound. Fix the README pre-registration wording and the stale ranges. Log every change in `docs/LOG.md` and `DECISIONS.md`.
2. **Write and commit a protocol (code separately), then run E0** on dev (MEASURED): cross-fitting, floor rule, 2000 splits with two-level CIs, time-forward arm, SNR strata. Report the corrected L2 table (H1 at E, H2/H3 per ranker) as a labelled re-analysis.
3. **Pre-register E1 + E2** (BM-Case1 conformal top-K with censored feedback). Include every baseline, the 3GPP metrics and kill rules K1–K3. Run on dev.
4. **Fix the simulation (E3)** and re-run G2-a/G2-c as development only. Decide whether PC stays: report the binding fraction and the matched-length comparison.
5. **Write the College Ave one-shot protocol**, with primary hypotheses from E1/E2, the borrowed direction, the Beta law and SNR-conditional coverage. Get owner approval, resolve the scenario 6 and scenario 5 questions, then run once with frozen code.
