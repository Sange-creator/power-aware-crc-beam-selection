# Conformal Top-K Beam Prediction from Eight Measured Beams under Site Shift: A Measured Evaluation of Marginal Miss Control at mmWave Towers

**Draft v1, 2026-12-22.** Built only from `BM/CLAIMS.md` ("May claim" rows, updated after E6) and the committed `BM/E0`–`BM/E6` REPORT/summary/REVIEW files. Every number carries a trailing source bracket; [NUMBERS.md](NUMBERS.md) maps each to a file and line. **MEASURED** = DeepSense development scenarios 1, 2, 3, 4, 7 (development evidence, already seen by the audit). **SIMULATED** = E3 only, never pooled. **CONFIRMATORY** = E4, the one-shot run on College Ave (2026-12-22). Changes from v0 are listed in the CHANGES section at the end.

> **DO NOT SUBMIT (2026-12-22).** [Review 3](../../history/BM/REVIEW3/REVIEW.md) suspended claims 3 and 4: stronger simple baselines remove most of the stated gain. The text below has not been rewritten yet.

---

## Abstract

A mmWave cell must find a good beam among 64 with few measurements. We evaluate, on measured data, a 3GPP BM-Case1-style scheme: the cell reads every 8th beam, a small network ranks the remaining 56, and the cell reads the top K, with K set by split conformal calibration at the tower so that the rate of missing every beam within 1 dB of the best stays below a target. The method is textbook split conformal; the contribution is an evaluation of it under site shift with honest baselines. On three DeepSense **development** towers (data already examined during development), K borrowed from the other towers under-protects one tower (miss 0.054 at target 0.02) [E6 summary], while local K holds the target at tower level (0.0147, 0.0137, 0.0196) [E1 summary]. The guarantee is **marginal**, an average over calibration draws: a single draw of 49 sweeps exceeds twice the target in 5–12% of draws [E6 summary], and a distribution-free per-draw (PAC) rule needs at least 57 sweeps [E6 review]. At scenario level the target was narrowly exceeded in one of five scenarios (0.0220 vs bound 0.0214) [E1 summary]. At 16 readings the model's ordering misses 0.3–1.4% against 6.1–9.5% for coarse refinement in four of five scenarios, but not at a low-SNR tower [E1 summary]. Any readings saving holds **only for the 4×-oversampled codebook and given a calibrated cell**: about 15 readings at 0.9–2.2% miss versus 20 at ≤ 0.3% for coarse search [E1 summary]; on a 16-beam codebook the method is more reliable but uses more readings than coarse search [E6 summary], and counting calibration probes the pre-registered censored variant needs more readings than coarse search [E2 summary]. In a pre-registered one-shot test on an **unseen** site with two towers, local K held the target (0.0156 and 0.0074) and the ordering beat coarse refinement at 16 readings (0.0086 vs 0.0216; 0.0022 vs 0.0125); the readings trade-off met its rule but not statistical significance (Holm p = 0.0505) [E4 summary]. Borrowed K was also valid there, and a fixed top-8 missed less than conformal K, so calibration is insurance against hard sites rather than a general gain [E4 summary].

---

## I. Introduction

Millimetre-wave base stations steer narrow beams, and a cell does not know which beam serves a user at a given spot. Reading every beam of a 64-beam codebook [E1 protocol] for every request is slow. 3GPP Release 18 studies "BM-Case1" spatial beam prediction: the cell measures a subset (Set-B) of the full codebook (Set-A) and a model predicts the best beams in Set-A [CITE? 3GPP TR 38.843, exact version and clause]. A wrong prediction costs link quality. An operator therefore needs to know how often the predicted list will miss a good beam at the cell where the model is deployed, not on average over the sites where it was trained.

**Scope and novelty.** Conformal beam sets are not new (Sec. II), and the calibration rule we use is standard split conformal on a "rank of the first good beam" score. This paper is an **evaluation study**: it asks how such a conformal BM-Case1 list behaves when the model is moved to a different tower, on measured multi-tower data, with pre-registered tests, honest baselines (coarse search on the same codebook, a fixed list length, borrowed calibration) and the costs stated in beam readings. It asks:

1. Can the list length K be set so that the miss rate (no beam within 1 dB of the best was read) stays at or below a target **at this tower**, when the model was trained elsewhere, and what goes wrong if K is borrowed from other towers?
2. How strong is that control: on average over calibration draws, or for the one draw an operator actually gets?
3. How many beam readings does it cost compared with plain coarse-to-fine search, and how does that depend on the codebook?
4. Does the control survive calibration from the user's compressed beam reports, a change in drive order, and requests near the noise floor?

We answer with split conformal calibration [CITE: lei2018; gentle] of a top-K list on top of a small ranker, tested on measured 60 GHz DeepSense data [docs/DATA.md] at three development towers, and on 51 simulated towers as labelled breadth. The three towers are development data. The frozen methods were then run once on an unseen campaign, College Ave (Sec. VI-K).

**Findings.** Each item maps to a row of the claims ledger (`BM/CLAIMS.md`).

1. **Borrowed calibration gives no per-site control (measured, development).** In the BM-Case1 setting, K borrowed from the other two towers misses 0.054 at tower E for a 0.02 target, 2.7× the target, and costs about 26–28 extra readings at towers A and B [E6 summary]. The same two-sided failure appeared in an earlier position-based formulation for two rankers (0.137 / 0.048 and 0.148 / 0.058 at target 0.10) [E0 summary] (Claim 1, Sec. VI-A). On the unseen site borrowed K was valid (0.0051 and 0.0013) [E4 summary], so borrowing gives no assurance but does not always fail.
2. **Local conformal K keeps the target at tower level, on average over calibration draws** (Claims 2 and 10, Sec. VI-B). Tower-level miss 0.0147, 0.0137 and 0.0196 at α = 0.02 [E1 summary]; at scenario level the pre-registered check failed narrowly at s1 [E1 summary]. Per draw, P(miss > 2α) is 5–12% by tower [E6 summary]. One calibration sample per drive is equally valid at no extra cost in random splits [E6 summary]. Local K held at all 51 simulated towers [E3 summary] and at both towers of the unseen site (confirmed, Sec. VI-K) [E4 summary].
3. **Model ordering beats coarse refinement at equal readings** in four of five scenarios: 0.3–1.4% vs 6.1–9.5% miss at 16 readings; it fails at a low-SNR tower [E1 summary] (Claim 3, Sec. VI-C). Confirmed on the unseen site for the 1 dB miss, but not for mean power loss [E4 summary].
4. **A readings–reliability trade-off that depends on the codebook.** On the 4×-oversampled 64-beam codebook: about 15 readings at 0.9–2.2% miss versus 20 readings at ≤ 0.3% for coarse search [E1 summary]. On a 16-beam codebook: no readings gain (11.1–14.5 vs 10 readings), only a reliability gain in four of five scenarios [E6 summary] (Claim 4, Secs. VI-D, VI-E).
5. **Calibration adapts K per site where a fixed K fails** at the low-SNR tower (fixed top-8 5.3% vs conformal 2.0%) [E1 summary] (Claim 5, Sec. VI-F). On the unseen site the fixed top-8 was sufficient and missed less than conformal K [E4 summary].
6. **The control survives drive-order shift** for this method (Claim 6, Sec. VI-G).
7. **Calibration from censored top-N reports stays valid**, because the censored score can only be larger (Remark 1) (Claim 7, Secs. IV-D, VI-H).
8. **Marginal coverage hides SNR-dependent misses** (Claim 8, Sec. VI-I).
9. **Observable-bin Mondrian calibration** keeps every observable bin holding ≥ 5% of test requests within α + 0.03 with 19 sweeps, only through a conservative rule and at a large reading cost [E5 summary] (Claim 9, Sec. VI-J).

**What we do not claim.** We do not claim per-draw (PAC) control at the 49-sweep budget; a readings saving on a non-oversampled codebook; more efficiency than coarse search at matched reliability; a saving once calibration probes are counted; that calibration from fine-grained reports is cheap (exploratory, Sec. VI-H); any simulation-based site heterogeneity; true-SNR conditional control; or a significant data-rate gain [CLAIMS]. Sec. VIII lists the limits.

---

## II. Related work

**Conformal beam selection.** SCAN-BEST [Deng, Shi, Li, Simeone, IEEE TCCN 2026; arXiv 2503.13801] maps a sub-6 GHz estimate to a near-field beam set and sets a conformal risk control threshold so the set holds an ε-suboptimal beam with high probability; it handles shift by likelihood-ratio weighting (weighted CRC after Tibshirani et al. [CITE: tibshirani2019]). Its data are simulated in one indoor room, and its shift is a change in line-of-sight share inside that room, not a new site. Deng, Li, Xu and Li [arXiv 2611.07306, ISIT 2026 workshop; ID to verify] adapt an in-context transformer to a new environment from 19 samples and wrap it with cross-validation conformal sets, on QuaDRiGa 28 GHz simulations with 128 beams. It is the closest in setting to ours; it has no power-aware (1 dB) target, no readings cost, and no measured data. Post-hoc conformal prediction for wireless [Su, Zhu, Simeone, Fischione, arXiv 2609.26625; ID to verify] fixes the set size and estimates miscoverage afterwards, on DeepMIMO. Meta-learned context-dependent conformal prediction [Yoo, Park, Popovski, Kang, Simeone, arXiv 2501.14566] learns covariate likelihood ratios for zero-shot weighted calibration under shift. A sequential conformal method for GPS-aided UAV beam tracking was reported on DeepSense scenario 23 [CITE? arXiv ID not found]. We do not propose a new conformal method relative to these works. What we add is an evaluation: a per-tower test on measured multi-tower data with splits by whole drives, costs in beam readings against coarse search, a borrowed-calibration baseline in the same formulation, per-draw risk, and calibration from censored beam reports.

**Beam prediction and transfer.** Morais et al. [CITE: morais2023] give real GPS beam-prediction baselines on DeepSense 1–9, the data source we use. Tosi et al. [CITE: tosi] fine-tune a reference-cell model with a small share of target data across simulated cities. WAIR-D [CITE: waird] pretrains on many simulated maps and fine-tunes at a new environment. These works report accuracy, not a calibrated miss rate at the new site. 3GPP TR 38.843 evaluates AI/ML beam management mainly with statistical channel models and reports high Set-B → Set-A top-K accuracy [CITE? 3GPP TR 38.843]; that a learned ranker beats a local refinement at equal readings (Sec. VI-C) is therefore expected, and the informative part of our result is where it fails. Standard NR hierarchical beam sweeping (P1/P2/P3) is the practical baseline that our coarse searches stand in for [CITE? NR beam-management reference]; we have no wide-beam measurements.

**Conformal prediction under shift and with few target samples.** Split conformal [CITE: lei2018; gentle] and conformal risk control [CITE: crc] give marginal guarantees under exchangeability. Weighted conformal [CITE: tibshirani2019] corrects covariate shift but fails with poor overlap. Robust conformal over f-divergence balls [CITE? Cauchois et al.] and adaptive conformal inference for online drift [CITE? Gibbs and Candès] address other shift models. For a new group with a few observations, generalized hierarchical conformal prediction [Mallick, Tchetgen Tchetgen, Dobriban, Lee, arXiv 2608.15500; ID to verify] and multi-environment split conformal [Duchi, Gupta, Jiang, Sharma, arXiv 2403.16336] give marginal or environment-level guarantees; Meta-PAC [Park, Dobriban, Lee, Bastani, NeurIPS 2022] and few-shot conformal [Fisch, Schuster, Jaakkola, Barzilay, ICML 2021] use local data to adapt scores. Training-conditional (PAC) validity of inductive conformal prediction goes back to Vovk [Vovk 2012, arXiv 1209.2673]; we test its cost in Sec. VI-B. Our calibration is purely local and marginal. We do not compare with shift-aware (weighted, hierarchical or online) conformal methods: they need either source–target likelihood ratios, many environments, or a stream of labelled feedback, none of which our three-tower development set supports in a pre-registered way. This is a stated limitation (Sec. VIII), not a claim that local calibration is better. Online conformal methods with partial label feedback [Ge, Bastani, Bastani, ICML 2025; Yang, Kim, Park, arXiv 2604.17984; Skalse et al., arXiv 2608.07139; IDs to verify] are related to our censored reports but study a different (online, semi-bandit) setting. Mondrian (class- or group-conditional) conformal prediction is standard [CITE? Vovk et al., Mondrian conformal predictors].

---

## III. System model and problem

**Codebook and readings.** The base station has a codebook Set-A of M = 64 beams [E1 protocol] with measured received powers P_1, …, P_64 for a request (raw powers, including the noise floor). The DeepSense codebook is about 4× oversampled [E1 report]; Sec. VI-E tests a 16-beam subset that approximates a codebook without oversampling [E6 protocol]. Set-B is a fixed subset read for every request. Our primary Set-B is **B8**, every 8th beam, indices {1, 9, …, 57} [E4 draft], |Set-B| = 8 readings [E1 protocol]. A ranker maps the Set-B powers to an order π over the 56 beams of Set-A \ Set-B. The cell reads the first K beams of π and serves the strongest beam it has read. **Readings** per request are R = 8 + K [E1 summary].

**Miss and KPI.** For tolerance x (dB) the good set is G_x = {b : P_b ≥ max_j P_j − x dB}. A request is a **miss at x dB** if the served beam is not in G_x. The primary KPI is x = 1 dB on raw powers (3GPP KPI-1 style [CITE? 3GPP TR 38.843]); x = 2 and 3 dB are secondary [E1 protocol]. Near the noise floor many beams fall within 1 dB of the best on raw powers, so we also report a descriptive **floor-subtracted** miss (Sec. VI-B) [E6 summary]. The target miss level is α; the primary α is 0.02 for BM-Case1 [E1 protocol] (0.10 in the earlier position-based study, Sec. V-B, and in the Mondrian study).

**Calibration sweeps.** A **full sweep** (probe) reads all 64 beams at one request. At a new tower the budget is 6 fit sweeps (to adapt the ranker) and n calibration sweeps (to set K), with n ∈ {19, 49} [E1 protocol].

**Censored reports.** In 3GPP beam reporting the user reports only its top-N beams with quantised differential RSRP. We model a report as the top-N beams of all 64, N ∈ {1, 2, 4}, with d_i = P_best,dB − P_i,dB rounded into bins of q dB, q ∈ {0, 1, 2} [E2 protocol]. A report still requires the base station to transmit all 64 beams; censoring reduces **feedback (report size), not beam transmissions**, and each calibration probe is still counted as 64 readings [E2 summary].

**Amortised cost.** If n probes are spread over a horizon of H requests, the probe rate is p = n/H and the mean readings per request are (1 − p)R + 64p [E2 summary]. Coarse search needs no calibration: 20 readings for C4 and 16 for C8 at every horizon [E2 summary].

**SNR proxy.** Without calibrated noise power we use a sample's peak over its weakest beam ("peak over floor") and bin it as < 3, 3–6 and ≥ 6 dB [E0 protocol]. This is for evaluation only; it is not observable at test time from Set-B.

**Problem.** Given a ranker trained elsewhere, 6 fit sweeps and n calibration sweeps (full or censored) at the tower, choose K so that P(miss at 1 dB) ≤ α at that tower, with as few readings as possible.

---

## IV. Method

### A. MLP-B ranker

The ranker is a small multilayer perceptron with two hidden layers of 128 ReLU units [E1 protocol]. Its input is the 8 Set-B powers in dB relative to the Set-B maximum; its output is 64 logits, trained with softmax cross-entropy on the best-beam label [E1 protocol]. The non-Set-B beams are ranked by logit. A GPS-augmented variant (MLP-BG) was run as an ablation and is not used for any claim, because its position frame was not aligned [E1 report].

### B. Cross-tower pretraining and fine-tuning

For a target tower, the MLP is pretrained on the other two development towers (leave-one-tower-out) for 4000 steps [E2 summary], then only its last layer is fine-tuned on the target's 6 fit sweeps [E1 protocol]. Three model seeds (0, 1, 2) are used and results are averaged over splits [E1 protocol]. Before fine-tuning, top-1 accuracy on the target is 0.542–0.560 at tower A, 0.463–0.484 at tower B and 0.139–0.144 at tower E [E1 summary], so tower E is a hard transfer case.

### C. Conformal top-K

Let r(b) = 0 for b ∈ Set-B and r(b) = position of b in π otherwise. For a calibration sweep, the **score** is

  S = min_{b ∈ G_x} r(b),

that is, 0 if some Set-B beam is good, otherwise the rank of the first good beam in the ranker's order [E1 protocol]. With n calibration scores, K is the ⌈(1 − α)(n + 1)⌉-th smallest score; if that index exceeds n, K = 56 (read every remaining beam) [E1 protocol]. With α = 0.02 this needs n = 49 [E1 protocol], and at n = 49 the index equals n, so K is the largest calibration score [E6 review]; at n = 19 the rule returns all beams (64 readings) [E1 summary].

**Miss equivalence.** For a test request with score S, a good beam is read if and only if S ≤ K, and then the served beam (the strongest read) is also good. Hence miss ⇔ S > K. The code checks this equivalence on every evaluated request; 0 mismatches were found [E5 summary].

**Guarantee.** If the n calibration scores and the test score are exchangeable, P(S > K) ≤ α (standard split conformal [CITE: lei2018; gentle]; equivalently conformal risk control with the 0–1 miss loss, which is monotone in K [CITE: crc]). The guarantee is **marginal**: the probability is over both the calibration draw and the test request, so it holds on average over calibration draws, not for each draw (Sec. VI-B). Calibration takes at most 3 samples from each of ⌈n/3⌉ calibration drives [E1 protocol], so the calibration set is only block-exchangeable with the test set. A variant **ONE** takes one random sample from each of n calibration drives [E6 protocol] (Sec. VI-B).

**PAC variant.** A training-conditional rule at miss level β and confidence δ picks the smallest K with P(Bin(n, β) ≤ #{scores > K}) ≤ δ [E6 protocol]. At β = 0.04 and δ = 0.1 no K is admissible until n ≥ 57 (0.96^49 = 0.135 > 0.1; 0.96^57 = 0.098) [E6 review], so at our 49-sweep budget it reads all 64 beams.

### D. Calibration from censored reports

From a top-N report with step q, a beam is **certified good** if it is the reported best, or if its bin upper edge (m + 1)q ≤ x (for q = 0: d_i ≤ x) [E2 protocol]. Let C ⊆ Set-A be the certified set. The **censored score** is S_c = min_{b ∈ C} r(b). The best beam is always certified, so S_c is finite.

**Remark 1 (censored calibration is conservative).** With error-free reports every certified beam is good (the reported best is in G_x; a beam with d_i in [mq, (m + 1)q) and (m + 1)q ≤ x has d_i < x; for q = 0, d_i ≤ x), so C ⊆ G_x and S_c ≥ S. Order statistics are monotone under element-wise dominance, so the conformal K from {S_c} is at least the K from {S}, and P(miss) ≤ α still holds under exchangeability. This is an elementary observation, not a new result. The code's check of S_c ≥ S on every calibration sweep found no violation [E2 summary]; this verifies the implementation, not the mathematics.

One consequence was not noticed when the protocol was written: with q = 2 dB and x = 1 dB, no bin can satisfy (m + 1)·2 ≤ 1, so only the best beam is ever certified and the pre-registered primary (N = 4, q = 2) behaves exactly like N = 1 [E2 report].

### E. Observable-bin Mondrian calibration

To target SNR-dependent misses, each request is assigned an **observable** bin from o = (max Set-B power)/(min Set-B power) in dB: O1 < 6, O2 6–12, O3 ≥ 12 dB, fixed before the run [E5 protocol]. K_b is the conformal quantile of the calibration scores in bin b; if a bin has fewer than ⌈1/α⌉ − 1 calibration sweeps, K_b = 56 (all remaining beams) [E5 summary]. Each test request uses the K of its own bin. With 9–18 sweeps in a bin at α = 0.10, the quantile index equals the bin size, so K_b is the largest score seen [E5 report]. The true-SNR bins of Sec. III are used for evaluation only.

---

## V. Experimental setup

### A. Data, towers and locked sites

**MEASURED.** DeepSense 6G development scenarios 1, 2, 3, 4 and 7: 64 beam powers per sample at 60 GHz [docs/DATA.md]. Scenarios that share a base station form one tower: A = {1, 2}, B = {3, 4}, E = {7} [E1 summary]. Tower sizes: A 5396 samples in 62 sequences, B 3354 in 124, E 856 in 62 [E1 summary]. Per scenario: 29, 33, 52, 72 and 62 sequences [E0 summary]. A sequence is a drive (a grouping label in the release; Sec. VIII). Scenarios 5, 6, 8, 9 and the College Ave campaign are guarded and never loaded in E0–E6 [E1 summary; E6 summary]; 5, 8, 9 were used once in an earlier confirmation and are no longer unseen, and 6 is unread [CLAUDE.md rule 1]. **All measured results here are development evidence**: audit agents had already looked at these data [E0 report]. "New tower" in this paper means a tower held out from the ranker's pretraining, not a site unseen by the authors.

The share of samples within 3 dB of the floor differs strongly by scenario: 3.7% (s1), 4.1% (s2), 9.8% (s3), 21.9% (s4) and 53.4% (s7) [E0 summary]. Tower E (s7) is a low-SNR tower: its median peak over floor is 2.8 dB against 8.5 dB at s1 [E0 summary].

### B. Experiments

| ID | Question | Formulation | Key settings |
|---|---|---|---|
| E0 | Does borrowed calibration give per-site control? (corrected re-analysis) | Position-based variable-length lists: lookup and transfer (MLP) rankers on GPS, score = rank of first beam within 1 dB | α = 0.10, n ∈ {9, 19}, 6 fit, one sample per sequence, 2000 splits [E0 summary] |
| E1 | BM-Case1 conformal top-K vs coarse search | Sec. III–IV | α ∈ {0.10, 0.05, 0.02}, x ∈ {1, 2, 3}, n ∈ {19, 49}, primary B8 / MLP-B / n = 49 / α = 0.02 / x = 1 / arm R, 1000 splits [E1 summary] |
| E2 | Calibration from censored reports; amortised cost | E1 frozen | N ∈ {1, 2, 4}, q ∈ {0, 1, 2}, primary N = 4, q = 2, H ∈ {500, 1000, 2000, 5000}, 1000 splits [E2 summary] |
| E3 | Simulated breadth (SIMULATED) | E1 frozen | 17 cities × 3 towers, α = 0.02, n = 49, 200 splits per tower [E3 summary] |
| E5 | Observable-bin Mondrian K | E1 frozen | primary α = 0.10, n = 19; descriptive α = 0.10 / 0.05 at n = 49; 1000 splits [E5 summary] |
| E6 | Borrowed K in BM-Case1; per-draw risk, ONE and PAC; 16-beam codebook | E1 frozen | α = 0.02, n = 49 (98 pooled source scores for borrowed K), 1000 splits per tower and arm [E6 summary] |
| E4 | One-shot confirmation on College Ave | Frozen E1/E2/E5 | α = 0.02, n = 49; arm T 200 draws (primary), arm R 1000; run once [E4 protocol] |

Each protocol was committed before its code; verdicts below use the pre-registered pass rules [E0–E6 reports]. Each run was checked by an independent reimplementation (E0: 30,000 per-split values matched; E1: 600 of 600; E2: 8,400 of 8,400 rows; E5: every count and K across 108 split-settings; E6: every K exactly and every per-split miss within 5e-7) [E0, E1, E2, E5, E6 reports].

### C. Splits by drive and evaluation arms

Splits are always by whole sequences, never by rows. In each split, 6 fit sweeps come from distinct sequences, n calibration sweeps are drawn as up to 3 random samples from each of ⌈n/3⌉ calibration sequences, and all samples of the remaining sequences are test requests [E1 protocol]. Calibration is done per tower; results are reported per scenario and per tower [E1 summary]. Each experiment draws its own splits from its own seed base (Sec. V-E), so the same configuration can differ slightly between experiments (e.g. tower-E local miss 0.0196 in E1 vs 0.0189 in E6) [E1 summary; E6 summary].

- **Arm R (random):** random drive splits.
- **Arm T (order-forward):** fit and calibration from the earliest 50% of sequences, test on the latest 50% [E1 protocol]. The development data have no timestamps; order is by `seq_index`, which is non-decreasing in file order and contiguous per sequence in every scenario [E0 summary]. Arm T therefore tests **drive-order** shift, not proven time drift.

Confidence intervals use a two-level bootstrap (splits, then sequences within splits) with 1000 draws [E1 summary].

### D. Baselines

| ID | Method | Readings |
|---|---|---|
| C4 | Every 4th beam, then ±2 around the best; stands in for NR hierarchical search | 20 [E1 summary] |
| C8 | Every 8th beam, then ±4 | 16 [E1 summary] |
| FIXK | Same MLP-B ranker, fixed top-K, K ∈ {1, 2, 4, 8, 12}, no calibration | 8 + K [E1 summary] |
| BOR (E0, E3, E6) | Borrowed K: pooled source-tower scores (cross-fitted in E0; scored by a model not trained on the source tower in E6) | variable [E0 report; E6 protocol] |
| MARG (E5) | Marginal conformal K (E1) on the same splits | variable [E5 summary] |
| H-C16 (E6) | 16-beam codebook {1, 5, …, 61}: every 2nd C16 beam, then ±1 C16 neighbour | 10 [E6 protocol] |

### E. Seeds and runtime

Split seed bases: E0 77,000 [E0 code e0.py], E1 88,000 [E1 protocol], E2 99,000 [E2 summary], E3 111,000 [E3 summary], E5 122,000 [E5 summary], E6 144,000 [E6 summary]. Model seeds 0, 1, 2 [E1 protocol]. Runtimes on an Apple M1 with 8 GB RAM: E0 13.4 min, E1 7.3 min, E2 1.8 min, E3 15.7 min (run) plus 46 s (build), E5 83 s, E6 4.6 min [E0, E1, E2, E3, E5, E6 reports].

---

## VI. Results

Unless stated otherwise: MEASURED development data, arm R, x = 1 dB on raw powers. "Miss" is the 1 dB miss rate; "readings" are mean readings per request.

### A. Borrowed calibration gives no per-site control (Claim 1)

**BM-Case1 formulation (E6, α = 0.02, n = 49 local vs 98 pooled source scores).**

**Table I.** Borrowed vs local K, tower level, arm R. Miss [two-level 95% CI] / mean readings. Source: [E6 summary, lines 64–69].

| Tower | Borrowed K | Local K | P(miss > 0.04) per draw, borrowed |
|---|---|---|---|
| A | 0.0002 [0.0001, 0.0005] / 41.80 | 0.0147 [0.0120, 0.0179] / 15.71 | 0.000 |
| B | 0.0001 [0.0000, 0.0001] / 42.58 | 0.0134 [0.0115, 0.0154] / 14.65 | 0.000 |
| E | **0.0537** [0.0459, 0.0618] / 17.51 | 0.0189 [0.0150, 0.0226] / 20.86 | **0.589** |

At tower E, K borrowed from towers A and B misses 0.054, 2.7× the 0.02 target; 59% of calibration draws exceed 0.04 [E6 summary]. The interval excludes 0.02 at every tower, so the pre-registered A-H1 passed 3/3 [E6 summary]. Arm T gives the same picture (tower E 0.0514 [0.0390, 0.0656]) [E6 summary]. At towers A and B borrowed K over-protects and costs 26.1 and 27.9 extra readings [E6 summary].

*How to read A and B.* The A/B direction is partly built into the design: at α = 0.02 the conformal K is the largest calibration score for both n = 49 and n = 98, and a maximum over 98 scores is larger; the source scores were also produced by weaker single-tower models [E6 review]. We therefore treat A and B as a readings cost confounded with the source models, and rest the coverage failure on tower E [E6 review; CLAIMS].

**Earlier position-based formulation (E0, α = 0.10, n = 9).**

**Table II.** Miss / mean list size. Source: [E0 summary, lines 16–27].

| Ranker | Method | Tower A | Tower B | Tower E |
|---|---|---|---|---|
| lookup | Local conformal (LOC) | 0.092 / 35.7 | 0.095 / 37.6 | 0.090 / 32.8 |
| lookup | Borrowed (BOR) | 0.093 / 35.0 | **0.137** / 32.0 | **0.048** / 37.0 |
| lookup | Reweighted borrowed (RW) | 0.112 / 34.5 | 0.110 / 34.6 | 0.061 / 34.9 |
| transfer | Local conformal (LOC) | 0.094 / 31.5 | 0.095 / 36.8 | 0.095 / 33.8 |
| transfer | Borrowed (BOR, cross-fitted) | **0.058** / 34.3 | **0.148** / 26.3 | 0.082 / 32.0 |
| transfer | Reweighted borrowed (RW) | 0.069 / 34.3 | 0.129 / 28.5 | 0.089 / 30.6 |

A cutoff borrowed from the other towers is too loose at one tower and too tight at another, for both rankers: lookup 0.137 [0.129, 0.145] at B and 0.048 [0.042, 0.053] at E; transfer 0.058 [0.054, 0.063] at A and 0.148 [0.138, 0.159] at B [E0 summary]. Each interval excludes α = 0.10 (kill rule K2 not triggered) [E0 summary]. Reweighting the borrowed scores does not restore control (lookup: 0.112, 0.110, 0.061) [E0 summary]. Local conformal stays between 0.090 and 0.095 at every tower [E0 summary]. Cross-fitting reduced the earlier in-sample tower-B transfer value from 0.239 to 0.148 and flipped the direction at towers A and E [E0 report].

*Caveats.* Three development towers; with three towers, a spread of this kind is three data points, and we have no estimate of how often it would arise across many sites. In simulation the contrast did not appear (Sec. VII), so this claim rests on measured data only.

### B. Local conformal K: marginal control, per-draw risk, ONE, PAC (Claims 2 and 10)

**Marginal control.** In E0, local conformal was marginally valid at every tower, ranker and n in arm R (E0-H2 PASS) [E0 summary]. For the BM-Case1 primary (α = 0.02, n = 49), the tower-level miss in arm R is 0.0147 at A, 0.0137 at B and 0.0196 at E [E1 summary]. Per scenario, the pre-registered sanity rule (miss ≤ α + 2·SE) **failed** at s1 (0.0220 vs bound 0.0214) and passed elsewhere (s2 0.0088, s3 0.0144, s4 0.0130, s7 0.0196) (E1-H5 FAIL at s1) [E1 summary]. K is calibrated per tower, so the guarantee is a tower-level statement; tower A pools s1 and s2, and s1 alone sits slightly above the bound. Across the full E1 grid, no tower-level arm-R conformal cell exceeded α + 3·SE + 0.005 [E1 summary]. In simulation, local conformal held at all 51 towers (Sec. VII).

**Per-draw risk.** An operator gets one calibration draw. **Table III.** Share of calibration draws whose tower miss exceeds 2α = 0.04, arm R, E6 splits. Source: [E6 summary, lines 92–93].

| Design | Tower A | Tower B | Tower E |
|---|---|---|---|
| Standard (≤ 3 per drive) | 0.080 | 0.046 | 0.116 |
| ONE (1 per drive) | 0.075 | 0.061 | 0.133 |

So the 0.02 target holds on average over calibration draws, but 5–12% of single draws give more than twice the target [E6 summary]. (The earlier E1 splits gave 7%, 4% and 14% [E1 report].)

**One sample per drive (ONE).** Taking one calibration sample from each of 49 drives stays valid: tower miss 0.0141, 0.0143, 0.0189 against bounds 0.0210, 0.0209, 0.0214 (B-H1 PASS) at 15.76, 14.61 and 21.00 readings, against 15.71, 14.65 and 20.86 for the standard design [E6 summary]. Drive clustering of the calibration set therefore does not visibly change validity or cost in arm R. In arm T, ONE is infeasible at towers A and E, which have only 26 and 25 early drives left after the 6 fit drives (of 32 and 31 early drives), so it falls back to all 64 beams [E6 summary; E6 review].

**PAC.** A per-draw (β = 0.04, δ = 0.1) rule is infeasible at n = 49 and first becomes feasible at n = 57 [E6 review]; at n = 49 it reads all 64 beams (miss 0) [E6 summary]. The pre-registered B-H2 "PASS" is therefore vacuous, a protocol design error we record and do not repair [E6 report]. **Per-draw control is not affordable at a 49-sweep budget.**

**Floor-subtracted miss (descriptive).** Judging "good" after subtracting the noise floor, the standard design's tower miss is 0.0235, 0.0368 and 0.0336 at A, B and E, above α at every tower [E6 summary]. The 0.02 statement holds for the raw-power KPI only.

*Caveats.* Marginal over calibration draws; block-exchangeable calibration; development data.

### C. Model ordering beats coarse refinement at equal readings (Claim 3)

At 16 readings and without calibration, reading 8 Set-B beams plus the model's top 8 (FIXK-8) is compared with C8 (every 8th beam, then ±4).

**Table IV.** 1 dB miss at 16 readings, arm R [two-level 95% CI]. Source: [E1 summary, lines 132–136].

| Scenario | FIXK-8 (B8 + MLP-B) | C8 coarse |
|---|---|---|
| s1 (A) | 0.0140 [0.0106, 0.0182] | 0.0607 [0.0495, 0.0716] |
| s2 (A) | 0.0049 [0.0042, 0.0058] | 0.0690 [0.0594, 0.0802] |
| s3 (B) | 0.0051 [0.0032, 0.0072] | 0.0953 [0.0769, 0.1172] |
| s4 (B) | 0.0029 [0.0019, 0.0043] | 0.0643 [0.0517, 0.0796] |
| s7 (E) | **0.0533** [0.0450, 0.0611] | **0.0151** [0.0083, 0.0221] |

In s1–s4 the model finds a beam within 1 dB in 98–99% of requests, against 90–94% for coarse refinement at the same effort [E1 report]. The pre-registered test passed in 4 of 5 scenarios (E1-H3) [E1 summary]. It **fails at s7**, the low-SNR tower, where C8 is better [E1 summary]. This direction is expected from the Set-B → Set-A literature (Sec. II); the s7 failure is the informative part. In simulation, FIXK-8 beat C8 at 50 of 51 towers [E3 report] (Sec. VII).

### D. Readings–reliability trade-off on the oversampled codebook (Claim 4)

**Table V.** BM-Case1 primary (B8, MLP-B, conformal K, α = 0.02, n = 49) vs baselines. Miss / mean readings. Source: [E1 summary, lines 62–115].

| Method | s1 | s2 | s3 | s4 | s7 |
|---|---|---|---|---|---|
| **Primary, arm R** | 0.0220 / 15.64 | 0.0088 / 15.66 | 0.0144 / 14.71 | 0.0130 / 14.71 | 0.0196 / 20.99 |
| Primary, arm T | 0.0253 / 15.43 | 0.0088 / 15.43 | 0.0110 / 14.79 | 0.0111 / 14.79 | 0.0158 / 21.70 |
| FIXK-8 | 0.0140 / 16.00 | 0.0049 / 16.00 | 0.0051 / 16.00 | 0.0029 / 16.00 | 0.0533 / 16.00 |
| C4 coarse | 0.0025 / 20.00 | 0.0000 / 20.00 | 0.0033 / 20.00 | 0.0000 / 20.00 | 0.0000 / 20.00 |
| C8 coarse | 0.0607 / 16.00 | 0.0690 / 16.00 | 0.0953 / 16.00 | 0.0643 / 16.00 | 0.0151 / 16.00 |

In s1–s4 the primary uses 14.71–15.66 readings at 0.88–2.20% miss, while C4 uses 20 readings at 0–0.33% miss [E1 summary]. The pre-registered kill rule K1 (fewer than 20 readings and miss ≤ C4 + 0.02 in ≥ 3 of 5 scenarios) passed 4/5 [E1 summary], so the efficiency line was not dropped. However, the 0.02 margin equals α, and the method misses 1–2% where C4 almost never misses. The honest statement is **22–26% fewer readings (4.3–5.3 fewer) for a 1–2% miss rate** [E1 summary, derived]. At s7 the method needs 20.99 readings and does not beat C4 [E1 summary]. The earlier position-based lists needed 31.5–37.6 beams at about 9% miss [E0 summary, derived].

*Caveats.* This trade-off assumes K is already calibrated; Sec. VI-H prices calibration. C4 is strong because the codebook is 4× oversampled [E1 report], and Sec. VI-E shows the readings saving does not survive without oversampling. We give no operational argument that a calibrated 1–2% miss at about 15 readings is preferable to about 0% at 20; that depends on the cost of a reading versus a miss, which we have not measured.

### E. Without oversampling: no readings gain, only a reliability gain (Claim 4, E6-C)

*Setting:* codebook C16 = beams {1, 5, …, 61}; "good" means within 1 dB of the best of these 16. The E1 pipeline is rebuilt on C16 (Set-B = every 4th C16 beam, 4 readings; MLP-B retrained; conformal K at α = 0.02, n = 49) and compared with a 10-reading coarse search H-C16 [E6 protocol].

**Table VI.** C16 codebook, arm R. Miss (vs best of 16) / mean readings. Source: [E6 summary, lines 179–193].

| Method | s1 | s2 | s3 | s4 | s7 |
|---|---|---|---|---|---|
| Network + conformal K (P-C16) | 0.0116 / 11.11 | 0.0115 / 11.10 | 0.0129 / 11.59 | 0.0161 / 11.60 | 0.0163 / 14.45 |
| Coarse H-C16 | 0.0483 / 10.00 | 0.0659 / 10.00 | 0.0756 / 10.00 | 0.0537 / 10.00 | 0.0046 / 10.00 |

The pre-registered C-H1 (fewer than 10 readings and miss ≤ coarse + 0.02 in ≥ 3 of 5) **failed 0/5**: the network needs 11.1–14.5 readings against 10 [E6 summary]. It is more reliable in s1–s4 (1.2–1.6% vs 4.8–7.6% miss) but not at s7 [E6 summary]. Structurally, 4 Set-B readings plus the maximum of 49 scores rarely falls below 10 [E6 review]. Judged against the best of all 64 beams, even an exhaustive C16 sweep misses 2.5–16.2% (descriptive), so C16 itself gives up a lot [E6 summary]. **The readings saving of Sec. VI-D is specific to the oversampled codebook** that DeepSense hardware uses [E6 report].

### F. Calibration adapts K per site where a fixed K fails (Claim 5)

At s7 the pretrained ranker transfers poorly (top-1 before fine-tuning 0.139–0.144) [E1 summary]. A fixed top-8 misses 0.0533 there [E1 summary], more than twice the target. Conformal calibration raises the list length and holds the target: 0.0196 miss at 20.99 readings [E1 summary]. In s1–s4 a fixed top-8 was already as good as the calibrated list (0.0029–0.0140 miss at 16 readings) [E1 summary]. What calibration buys is a guarantee and per-site adaptation, not efficiency [E1 report].

*Caveat.* One tower.

### G. The control survives drive-order shift (Claim 6)

For the BM-Case1 primary, arm T misses are 0.0253, 0.0088, 0.0110, 0.0111 and 0.0158 in s1, s2, s3, s4, s7, all within the pre-registered limit 0.04 (E1-H4 PASS 5/5) [E1 summary]. At tower level, arm T gives 0.0163 (A), 0.0111 (B) and 0.0158 (E) [E1 summary]. With censored calibration (N = 4, q = 2), arm T misses are 0.0014, 0.0005 and 0.0004 at towers A, B, E (E2-H4 PASS) [E2 summary]. With observable-bin Mondrian (α = 0.10, n = 19), every observable bin with ≥ 5% share stays at or below 0.0903 against a limit of 0.15 (E5-H4 PASS) [E5 summary].

*Failure to report.* The earlier position-based list (E0) did not survive the same shift in one of six cells [E0 report]: tower B with the transfer ranker missed 0.145 [0.125, 0.168] at α = 0.10 (E0-H3 FAIL) [E0 summary]. Claim 6 is therefore limited to the BM-Case1 method.

*Caveat.* No timestamps on development data; this is drive-order shift by `seq_index` [E0 summary].

### H. Calibration from censored reports stays valid (Claim 7)

**Table VII.** Censored calibration, α = 0.02, arm R. Miss / mean operational readings. Source: [E2 summary, lines 258–271]. E2 uses its own splits (seed base 99,000), so the "Full sweeps" row differs slightly from the E1 primary in Table V.

| Calibration from | s1 | s2 | s3 | s4 | s7 |
|---|---|---|---|---|---|
| Full sweeps | 0.0228 / 15.55 | 0.0092 / 15.61 | 0.0151 / 14.64 | 0.0136 / 14.65 | 0.0191 / 20.97 |
| Top-4, 2 dB steps (**pre-registered primary**; = top-1) | 0.0017 / 26.18 | 0.0002 / 26.16 | 0.0007 / 27.36 | 0.0004 / 27.37 | 0.0015 / 34.72 |
| Top-2, 0–1 dB steps | 0.0051 / 20.72 | 0.0013 / 20.73 | 0.0025 / 19.63 | 0.0015 / 19.64 | 0.0056 / 26.19 |
| Top-4, 0–1 dB steps (*exploratory*) | 0.0169 / 16.74 | 0.0064 / 16.78 | 0.0070 / 16.30 | 0.0054 / 16.30 | 0.0127 / 22.49 |
| C4 coarse | 0.0025 / 20.00 | 0.0000 / 20.00 | 0.0033 / 20.00 | 0.0000 / 20.00 | 0.0000 / 20.00 |

**Validity.** With the primary censored configuration the tower-level miss is 0.0009 (A), 0.0005 (B) and 0.0015 (E), well under α = 0.02 (E2-H1 PASS) [E2 summary]. This follows from Remark 1.

**What censoring saves.** Each calibration probe still needs all 64 beams transmitted; a censored report reduces the uplink report, not beam readings (Sec. III).

**Cost (pre-registered failures).** Censoring with 2 dB steps costs +10.55 to +13.75 readings over full sweeps (E2-H2 FAIL 0/5) [E2 summary]. Counting the 49 probes at H = 2000, the primary needs 27.09–35.44 amortised readings, above C4's 20 (E2-H3 FAIL 0/5) [E2 summary]. By the pre-registered decision, every efficiency statement in this paper is limited to **"given a calibrated cell"** [E2 report].

**Exploratory, not a claim.** With top-4 reports at 1 dB steps, the list is only about 1–2 readings longer than with full sweeps [E2 report], and the amortised readings at H = 2000 are 17.90, 17.93, 17.47 and 17.47 in s1–s4 against 20 for C4, but 23.51 at s7 [E2 summary]. This configuration was chosen after seeing the data. It is pre-registered as hypothesis C-H4 for the confirmation run, where it **failed**: 26.06 and 22.90 amortised readings against the limit of 20 (Sec. VI-K) [E4 summary].

*Caveats.* Reports are assumed error-free. The amortised cost uses a formula, not a simulation [E2 report].

### I. Marginal coverage hides SNR-dependent misses (Claim 8)

*Setting: E0 position-based lists, lookup ranker, local conformal, α = 0.10, n = 9.* By peak-over-floor bin, the tower-E miss is 0.034 below 3 dB, 0.152 [0.142, 0.162] at 3–6 dB and 0.179 [0.146, 0.207] at ≥ 6 dB, while the marginal miss is 0.090 [E0 summary]. At tower B the ≥ 6 dB bin misses 0.123 [0.114, 0.132] [E0 summary]. Near the floor almost any beam is within 1 dB of the best (tower E has 17.8 beams within 1 dB on average with raw powers, 4.8 after floor subtraction), so the low bin pulls the marginal rate down [E0 summary].

*Descriptive, BM-Case1 (not part of the ledger evidence for Claim 8).* With marginal K at α = 0.10, n = 19, the tower-E 3–6 dB bin misses 0.1575 and the tower-B 3–6 dB bin 0.0907 [E5 summary]. The floor-subtracted miss above α at every tower (Sec. VI-B) points the same way [E6 summary].

*Caveat.* Thin bins: tower E's ≥ 6 dB bin holds 3.1% of its test samples [E0 summary] and only 9 sequences [E0 report].

### J. Observable-bin Mondrian K (Claim 9)

**Table VIII.** E5 primary (α = 0.10, n = 19, arm R), tower level. Miss / mean readings. Source: [E5 summary, lines 26–60, 442–445].

| Tower | Mondrian | Marginal | Worst true-SNR bin, Mondrian vs marginal | Fallback to all beams |
|---|---|---|---|---|
| A | 0.0407 / 29.69 | 0.0707 / 11.97 | 0.0453 vs 0.0730 (≥ 6 dB) | O1: 60.2% of splits |
| B | 0.0381 / 21.90 | 0.0742 / 11.80 | 0.0491 vs 0.0907 (3–6 dB) | O2: 95.7% of splits |
| E | 0.0819 / 15.10 | 0.0885 / 14.45 | 0.1454 vs 0.1575 (3–6 dB) | none in O1 |

Every observable bin holding ≥ 5% of a tower's test requests stays at or below α + 0.03 = 0.13; the largest is 0.0822 (tower E, O1) (E5-H1 PASS, kill rule K3 not triggered) [E5 summary]. This holds **only through a conservative rule**: with few sweeps per bin, K is the largest score seen, or the bin falls back to all beams [E5 report]. The cost is +9.09 to +18.64 readings in s1–s4 (E5-H3 FAIL, 1/5) [E5 summary]. With 49 sweeps (descriptive) the fallback mostly disappears at tower A and the cost drops to +0.76 readings (12.40 vs 11.64), while tower B still falls back in 26.2% of splits [E5 summary].

The worst true-SNR bin improves at all three towers (E5-H2 PASS 3/3) [E5 summary], but at A and B mostly because Mondrian reads 1.9–2.5× more beams (29.69/11.97 and 21.90/11.80) [E5 summary, derived]. At tower E, 99.6% of samples fall into one observable bin [E5 summary], so Mondrian changes almost nothing and the 3–6 dB bin still misses 0.1454 [E5 summary]. **The observable spread of the 8 Set-B readings does not reveal tower E's near-floor problem**; we make no true-SNR conditional claim.

### K. One-shot confirmation at an unseen campaign (E4)

*CONFIRMATORY, MEASURED.* The methods, splits and pass rules were frozen and committed before any beam value of College Ave (DeepSense 32–34; towers CA1 and CA2, one independent site) was read, and the code ran once [E4 protocol]. The ranker was pretrained on all development towers. In the primary arm, fit and calibration sweeps come from the first 23 drives by time, and the test set is every later drive (10 at CA1, 8 at CA2).

**Table IX.** College Ave, arm T. Miss [two-level 95% CI] / mean readings. Source: [E4 summary].

| Method | CA1 | CA2 |
|---|---|---|
| P, conformal K | 0.0156 [0.0108, 0.0210] / 15.27 | 0.0074 [0.0041, 0.0113] / 15.95 |
| Fixed top-8 | 0.0086 [0.0060, 0.0116] / 16.00 | 0.0022 [0.0010, 0.0037] / 16.00 |
| C8 | 0.0216 [0.0152, 0.0287] / 15.99 | 0.0125 [0.0051, 0.0231] / 15.96 |
| C4 | 0.0000 / 20.00 | 0.0000 / 19.99 |
| Borrowed K (descriptive) | 0.0051 [0.0033, 0.0074] / 18.57 | 0.0013 [0.0005, 0.0024] / 18.57 |
| Censored top-4, 1 dB | 0.0024 [0.0013, 0.0038] / 25.11 | 0.0008 [0.0004, 0.0015] / 21.87 |

**Confirmatory family.** Validity (C-H1) and the ordering advantage over C8 (C-H2) are confirmed, with Holm-adjusted p = 0.0003 and 0.0006. The trade-off against C4 (C-H3) meets its pass rule at both towers, but its p-value is 0.0505, so it is not statistically established [E4 summary]. The C-H1 test rejects a miss of 0.04 or more; it does not prove a miss below 0.02 [E4 protocol].

**Secondary.** Calibration from censored reports fails on cost (C-H4: 26.06 and 22.90 amortised readings against 20). Validity in random splits (C-H5: 0.0166 and 0.0160) and observable-bin control (C-H6) pass [E4 summary].

**Descriptive.** Three results narrow the development findings. Borrowed K was valid. The fixed top-8 missed less than conformal K, by 0.0070 [0.0038, 0.0110] and 0.0052 [0.0027, 0.0083], at nearly equal readings [E4 report]. The ordering advantage is specific to the 1 dB miss: mean loss was 0.017 dB [0.003, 0.032] higher than C8 at CA1 and indistinguishable at CA2 [E4 report].

---

## VII. Simulation breadth (SIMULATED)

**All results in this section are SIMULATED** (DeepMIMO v4, 28 GHz, 17 cities × 3 towers) [E3 summary] and are never pooled with measured data. The rebuilt pipeline uses a 64-beam codebook from a 16-element array [E3 report], a per-tower noise floor, and drops users without coverage. The frozen E1 method was run at each tower with the ranker pretrained on the other 16 cities [E3 report], 200 splits per tower [E3 summary].

**Table X.** Means over 51 towers, primary setting. Source: [E3 summary, lines 55, 65–69]; fixed top-8 readings (16) from [E3 report].

| Method | Miss | Readings |
|---|---|---|
| Local conformal (E1 method) | 0.0148 (towers 0.0099–0.0198) | 18.0 |
| Borrowed K (other cities) | 0.0175 (towers 0.0003–0.0945) | 17.3 |
| Fixed top-8 | 0.025 | 16 |
| C4 coarse | 0.008 | 20.0 |
| C8 coarse | 0.077 | 15.8 |

C8's mean of 15.8 readings is below the nominal 16 [E3 summary]; the E3 report lists 16 and does not explain the difference. **[TODO: check E3 C8 readings, possibly refinement clipped at codebook edges, before submission.]**

**What replicates.** Local conformal held at every tower (no tower above 0.03; E3-H3 PASS) [E3 summary]. FIXK-8 beat C8 at 0.980 of towers, i.e. 50 of 51 (E3-H5 PASS) [E3 summary; E3 report]. The E1 trade-off (fewer than 20 readings with miss ≤ C4 + 0.02) held at 78.4% of towers (E3-H4 PASS) [E3 summary]; in the floor sweep it fell to 51.0% at the −25 dB floor (descriptive) [E3 summary].

**What does not.** Borrowed K was too loose (> 0.04) at only 5.9% of towers, against the 10% required, so the pre-registered kill rule K5 triggered and **all simulation-based heterogeneity claims are dropped** [E3 summary]. The site-heterogeneity claim (Sec. VI-A) rests on measured data alone.

**Fidelity limits.** The fidelity gate passed only at its edge: the median number of beams within 1 dB is 2.0 against 4–6 in DeepSense, and the median peak-to-median ratio is 20.7 dB against 2.1–7.1 dB measured [E3 summary]. The floor reference was about 35 dB too low [E3 report]. Fine-tuning on 6 users lowered target top-1 accuracy from 0.59 to 0.22 [E3 report]; per protocol it was not retuned. The simulation is a high-SNR stress test, **not DeepSense-like**; users are i.i.d., so there is no drive-order shift [E3 report].

---

## VIII. Limitations

1. **Mostly development data.** Except for E4, all measured results come from scenarios 1, 2, 3, 4 and 7, which audit agents had already examined [E0 report]. "New tower" means held out from pretraining, not unseen. The exception is E4, which tests one unseen site once; its two towers are 66–68 m apart and count as one [E4 protocol]. Its time-ordered arm has 10 and 8 test drives, all within one recording session. Scenario 6 remains unused and its status is undecided [CLAIMS].
2. **Three measured towers, one campaign family.** All measured towers are from DeepSense. The unseen site (E4) is also from DeepSense, with different hardware. A second dataset is still missing [CLAIMS].
3. **Marginal guarantee only.** The guarantee averages over calibration draws; for one draw P(miss > 2α) is 5–12% by tower [E6 summary], and a PAC rule needs at least 57 sweeps [E6 review]. At scenario level s1 narrowly exceeded the pre-registered bound [E1 summary]. Calibration is block-exchangeable; one sample per drive gave the same validity in arm R but is infeasible in arm T at two towers [E6 summary]. Sequence IDs are grouping labels in the release, not verified unique drives [docs/DATA.md].
4. **No timestamps.** Arm T is drive order by `seq_index`, not time [E0 summary].
5. **Efficiency is conditional.** No matched-KPI win over C4 [E1 report]; the readings saving disappears on a 16-beam codebook [E6 summary]; with probes counted the pre-registered censored variant loses to C4 [E2 summary]. The fine-report variant failed its confirmatory test [E4 summary]. The trade-off against C4 was not statistically established on the unseen site (Holm p = 0.0505) [E4 summary]. No operational argument for 1–2% miss at ~15 readings over ~0% at 20 is given.
6. **Raw-power KPI.** The 1 dB miss on raw powers is lenient near the floor; the floor-subtracted miss is above α at every tower, including the unseen site (0.0693 and 0.0248) [E6 summary; E4 summary].
7. **Error-free reports.** Remark 1 assumes correct reports; real L1-RSRP reports carry measurement error, and it can break under such error. In a development study with 2 dB Gaussian report error, calibration stayed below the target only because lists grew to 39.5–57.0 readings [E7 report].
8. **Near-floor failure at tower E.** Neither marginal nor observable-bin Mondrian calibration controls tower E's 3–6 dB bin (0.1454 under Mondrian) [E5 summary].
9. **Missing baselines.** No shift-aware conformal method (weighted, hierarchical, online), no NR P1/P2/P3 wide-beam search (no wide-beam measurements), no stronger ranker, and no fair (aligned) GPS ablation (Sec. II).
10. **Pre-registration errors.** The E2 primary (q = 2 dB > x = 1 dB) was degenerate [E2 report]; the E0-H5 pass rule was mis-specified [E0 report]; the E6 PAC test (B-H2) could pass only vacuously [E6 report]. Training hyperparameters of the MLP were set by the implementer and not fixed in the protocol [E1 report]. The GPS ablation used an unaligned position frame [E1 report].
11. **No rate claim.** Effective-rate differences are at most 2.5% and depend on the SNR definition [E1 report].
12. **Simulation fidelity.** E3 is too clean (Sec. VII) and supports only the replication statements listed there.

---

## IX. Conclusion

We evaluated a conformal BM-Case1 top-K list (8 of 64 beams read, a small cross-tower-pretrained network orders the rest) on three measured development towers. Borrowing K from other towers under-protects the low-SNR tower (0.054 at target 0.02) [E6 summary], while local calibration keeps the 1 dB raw-power miss target at tower level, under drive-order shift and with censored reports, but only on average over calibration draws: one draw in roughly ten exceeds twice the target, and per-draw control needs more sweeps than budgeted [E6 summary; E6 review]. At equal readings the model's ordering finds a good beam far more often than coarse refinement, except at the low-SNR tower. Its readings saving of 22–26% at a 1–2% miss rate holds only on the 4×-oversampled codebook and given a calibrated cell; on a 16-beam codebook it buys reliability, not readings [E1 summary; E6 summary]. Marginal coverage hides SNR-dependent misses that observable-bin Mondrian calibration only partly and expensively addresses. In a one-shot test on an unseen site, the target held and the ordering advantage was confirmed, but the readings trade-off was not statistically established, borrowed K was also valid, and a fixed top-8 did better than conformal K [E4 summary]. Local calibration is best read as insurance: it is not needed at every site, and we have no way to tell in advance where it is.

---

## Table list

| # | Content | Section | Data source (exact) |
|---|---|---|---|
| I | Borrowed vs local K, BM-Case1, tower level (E6, α = 0.02, arm R) | VI-A | `BM/E6/summary.txt` lines 64–69, 96 |
| II | Local vs borrowed vs reweighted cutoff, position-based (E0, α = 0.10, n = 9, arm R) | VI-A | `BM/E0/summary.txt` lines 16–27 |
| III | Per-draw P(miss > 0.04), standard and ONE | VI-B | `BM/E6/summary.txt` lines 92–93 |
| IV | FIXK-8 vs C8 at 16 readings with CIs | VI-C | `BM/E1/summary.txt` lines 132–136 |
| V | BM-Case1 primary (R, T) vs FIXK-8, C4, C8 per scenario | VI-D | `BM/E1/summary.txt` lines 62–115 |
| VI | C16 codebook: P-C16 vs H-C16 | VI-E | `BM/E6/summary.txt` lines 179–193, 209–214 |
| VII | Censored calibration miss / readings per scenario | VI-H | `BM/E2/summary.txt` lines 258–271 |
| VII-b (optional) | Amortised readings vs H | VI-H | `BM/E2/summary.txt` lines 273–330 |
| VIII | Mondrian vs marginal, tower level, worst true-SNR bin, fallback | VI-J | `BM/E5/summary.txt` lines 26–60 and 411–445 |
| IX | E4 College Ave | VI-K | `BM/E4/summary.txt`, arm T block |
| X | SIMULATED 51-tower overview | VII | `BM/E3/summary.txt` lines 53–69 |

## Figure plan

| # | Figure | Section | Data source (exact) | Notes |
|---|---|---|---|---|
| 1 | System diagram: Set-B read → MLP-B ranks 56 → read top-K → serve; calibration sweeps / censored reports feed K | III–IV | none (drawn) | Show readings = 8 + K |
| 2 | Readings vs 1 dB miss frontier per scenario: FIXK-K (K = 1, 2, 4, 8, 12) curve, conformal points at α = 0.10/0.05/0.02, C4 and C8 points | VI-C, VI-D | `BM/E1/results.csv.gz` (filter `arm == "R"`, `n == 49`, `setB == "B8"`, `ranker == "MLP-B"`, `method` in FIXK/CONF and C4/C8 rows; columns `reads`, `m1`); cross-check `BM/E1/summary.txt` lines 217–225, 410–437 | Mark target α; one panel per scenario |
| 3 | Borrowed vs local miss per tower: E6 BM-Case1 panel and E0 position-based panel, with CIs and α line | VI-A | `BM/E6/results.csv.gz` (BOR/STD rows); `BM/E0/results.csv.gz` (`arm == "R"`, `n == 9`, LOC/BOR/RW) | MEASURED development |
| 4 | Per-calibration-draw miss distribution (histogram over splits), STD vs ONE, per tower, with 2α line | VI-B | `BM/E6/results.csv.gz` (STD/ONE rows, per-split tower miss) | Shows marginal vs per-draw behaviour |
| 5 | C16 vs 64-beam codebook: readings vs miss for network and coarse search | VI-D, VI-E | `BM/E6/results.csv.gz` (P-C16, H-C16, EX16); `BM/E1/results.csv.gz` | |
| 6 | Censored calibration: operational readings and miss vs (N, q); amortised readings vs H with C4 = 20 line | VI-H | `BM/E2/results.csv.gz` (`method` FULL/N1q0/N2q1/N4q1/N4q2; `reads`, `miss_own`); `BM/E2/summary.txt` lines 273–330 | Label N4q1 "exploratory" |
| 7 | Miss by true-SNR bin, marginal vs Mondrian, three towers | VI-I, VI-J | `BM/E5/results.csv.gz` (`alpha == 0.1`, `n_cal == 19`, `arm == "R"`; `miss_T0..T2`, `n_T0..T2`); E0 panel from `BM/E0/summary.txt` lines 121–123 | Annotate bin shares |
| 8 | Mondrian per-observable-bin miss and fallback frequency | VI-J | `BM/E5/results.csv.gz` (`miss_O1..O3`, `fallback_O1..O3`) | |
| 9 | SIMULATED: per-tower miss of local vs borrowed K (sorted strip plot), C4/C8 reference | VII | `BM/E3/results.csv.gz` (`setting == "primary"`, `method` CONF/BORROW/FIXK/C4/C8); `BM/E3/towers.csv` | Title must say SIMULATED |
| 10 | E4 College Ave: miss vs readings, both towers, with intervals | VI-K | `BM/E4/results.csv.gz` (`arm == "T"`); intervals from `BM/E4/summary.txt` | CONFIRMATORY |

Existing `paper/figs/*.pdf` and `paper/figures.py` belong to the earlier paper version and are not used by this draft. Column names for E6 figures must be checked against `BM/E6/results.csv.gz` before plotting.

---

## CHANGES (v0 → v1, 2026-12-22)

Sources: `BM/CLAIMS.md` (after E6), `BM/E6/REPORT.md`, `BM/E6/summary.txt`, `BM/E6/REVIEW.md`, `paper/bm/MOCK_REVIEW_1.md`.

1. **Title.** Dropped "at a New mmWave Cell" and "Per-Tower Miss Guarantees"; now names marginal control, development towers and site shift (review §2.1, fix 1).
2. **Abstract rewritten.** States development towers, marginal guarantee (average over calibration draws), per-draw 5–12% and PAC n ≥ 57, the s1 scenario-level failure, and that efficiency holds only on the oversampled codebook and given a calibrated cell. Removed the "0 violations in 7.9 million checks" line (review §2.6).
3. **Novelty repositioned** as an evaluation study of textbook conformal BM-Case1 under site shift (Sec. I "Scope and novelty", Sec. II); "Contributions" renamed "Findings" (review §3).
4. **Lemma 1 demoted to Remark 1** (Sec. IV-D); the 7.9 M checks described as verifying code, not mathematics (review §3).
5. **E6 added:** borrowed K in BM-Case1 (Table I, tower E 0.054, A/B readings cost with the M2 mechanical caveat); per-draw risk (Table III, 5–12%); ONE (B-H1 PASS, arm-T infeasibility); PAC infeasible below n = 57 (B-H2 vacuous, protocol error); floor-subtracted miss 0.024–0.037; 16-beam codebook (Table VI, C-H1 FAIL: no readings gain, reliability gain). New Secs. VI-B (expanded), VI-E; E6 rows in Secs. V-B, V-D, V-E; Claim 10 cited.
6. **Claim 1** now rests primarily on E6 tower E; E0 kept as the earlier formulation (Table II).
7. **Recomputed numbers:** "20–25% fewer readings / 4–5 fewer" → "22–26% / 4.3–5.3 fewer" (from E1 summary); "Mondrian reads 2–2.5×" → "1.9–2.5×" (from E5 summary); "33–38 beams" → "31.5–37.6 beams" (from E0 summary Table II). Per-draw risk now quoted from E6 (5–12%), with the E1 value (7/4/14%) given as an earlier estimate.
8. **s1 E1-H5 scenario-level FAIL** now in abstract, Findings 2, Sec. VI-B and Limitation 3 (review §2.5).
9. **Contribution/Finding 9** qualified to bins holding ≥ 5% of test requests (review §2.4).
10. **GEO comparison removed** from Sec. VI-D and the baseline table (not in the claims ledger; review §2.2).
11. **E5 marginal-K bins in Sec. VI-I labelled descriptive**, not ledger evidence for Claim 8 (review §2.3). Owner may add E5/E6 to the Claim 8 evidence row in `BM/CLAIMS.md`.
12. **Censoring saves feedback, not beam transmissions** stated in Secs. III and VI-H (review §3).
13. **Table VII (censored) caption** explains the different E2 splits (seed 99,000) (review §1).
14. **Table VII (sim) C8 15.8 readings** flagged with a TODO; the reviewer's clipping explanation is not documented in E3 and was not asserted (review §1).
15. **Shift-aware conformal baselines:** reason for exclusion stated (Sec. II) and listed as a limitation; operational argument for 1–2% vs ~0% stated as missing (review §3, fix 3).
16. **Related work:** unverified arXiv IDs marked "ID to verify"; no new citations added; existing `[CITE?]` kept.
17. **Limitations** expanded (raw-power KPI, PAC, ONE, C16, missing baselines, E6 protocol error). Tables and figures renumbered; E6 figure rows added.
18. **Not done (need new experiments or owner approval):** E4 run (placeholders kept), NR P1/P2/P3 and shift-aware baselines, report-error sensitivity, stronger ranker / aligned GPS ablation, leave-one-scenario-out heterogeneity analysis, ledger edits.
19. **Mock review 2 fix (2026-12-22):** Sec. VI-B arm-T ONE sentence said towers A and E "have only 26 and 25 early drives"; 26 and 25 are the early drives left for calibration after the 6 fit drives (early halves are 32 and 31: `BM/E6/summary.txt` L117, L125; `BM/E5/summary.txt` L11, L21; `BM/E0/summary.txt` L114–115, L118). Wording corrected; no number changed. See `paper/bm/MOCK_REVIEW_2.md`.
20. **E4 added (2026-12-22):** abstract, findings 1–3 and 5, Table IX and Sec. VI-K, limitations 1, 2, 5 and 6, and the conclusion. E7 is used only in limitation 7 so far.
