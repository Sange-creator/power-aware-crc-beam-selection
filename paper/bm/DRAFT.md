# Conformal Top-K Beam Prediction at a New mmWave Cell: Per-Tower Miss Guarantees from Eight Measured Beams

**Draft v0, 2026-12-22.** Built only from `BM/CLAIMS.md` ("May claim" rows) and the committed `BM/E0`–`BM/E5` REPORT/summary files. Every number carries a trailing source bracket; [NUMBERS.md](NUMBERS.md) maps each to a file and line. **MEASURED** = DeepSense development scenarios 1, 2, 3, 4, 7 (development evidence, already seen by the audit). **SIMULATED** = E3 only, never pooled. E4 (College Ave) results are placeholders: **[E4 pending owner approval]**.

---

## Abstract

A new mmWave cell must find a good beam among 64 with few measurements. In a 3GPP BM-Case1-style scheme, the cell reads every 8th beam, a small network ranks the remaining 56, and the cell reads the top K, with K set by split conformal calibration so that the probability of missing every beam within 1 dB of the best stays below a target. On measured DeepSense data at three towers (development evidence), local calibration keeps the target per tower, while calibration borrowed from other towers is too loose at one tower and too tight at another (miss 0.137 and 0.048 at target 0.10) [E0 summary]. At 16 readings the model's ordering misses 0.3–1.4% against 6.1–9.5% for coarse refinement in four of five scenarios, but not at a low-SNR tower [E1 summary]. Against a 20-reading coarse search (at most 0.3% miss), the method uses about 15 readings at 0.9–2.2% miss [E1 summary]: a trade-off, not a matched-reliability win. Calibration from censored top-N reports stays valid by construction (0 violations in 7.9 million checks) [E2 summary]. All efficiency statements hold **given a calibrated cell**: counting calibration probes, the pre-registered censored variant needs more readings than coarse search [E2 summary].

---

## I. Introduction

Millimetre-wave base stations steer narrow beams, and a new cell does not know which beam serves a user at a given spot. Reading every beam of a 64-beam codebook [E1 protocol] for every request is slow. 3GPP Release 18 studies "BM-Case1" spatial beam prediction: the cell measures a subset (Set-B) of the full codebook (Set-A) and a model predicts the best beams in Set-A [CITE? 3GPP TR 38.843, exact version and clause]. A wrong prediction costs link quality. An operator therefore needs to know how often the predicted list will miss a good beam, at the cell where the model is deployed, not on average over the sites where it was trained.

This paper asks three questions about a new cell with few full measurements:

1. Can the list length K be set so that the miss rate (no beam within 1 dB of the best was read) stays at or below a target **at this tower**, even when the model was trained elsewhere?
2. How many beam readings does that cost, compared with plain coarse-to-fine search?
3. Does the guarantee survive realistic conditions: calibration from the user's compressed beam reports instead of full sweeps, a change in drive order between calibration and use, and requests near the noise floor?

We answer with split conformal calibration [CITE: lei2018; gentle] of a top-K list on top of a small ranker, tested on measured 60 GHz DeepSense data [docs/DATA.md] at three base stations, and on 51 simulated towers as labelled breadth.

**Contributions.** Each item maps to a row of the claims ledger (`BM/CLAIMS.md`).

1. **Borrowed calibration gives no per-site control (measured).** A list cutoff calibrated on other towers misses 0.137 at one tower and 0.048 at another for a 0.10 target, with the same failure for a second ranker (0.148 and 0.058) [E0 summary] (Claim 1, Sec. VI-A).
2. **Local conformal K keeps the target per tower** (Claim 2, Sec. VI-B), in measured data [E1 summary] and at all 51 simulated towers [E3 summary].
3. **Model ordering beats coarse refinement at equal readings.** With 8 measured beams plus the model's top 8, the miss is 0.3–1.4% against 6.1–9.5% for coarse refinement at 16 readings in four of five scenarios [E1 summary]; it fails at a low-SNR tower (Claim 3, Sec. VI-C).
4. **An honest readings–reliability trade-off.** About 15 readings at 0.9–2.2% miss versus 20 readings at about 0% for coarse4 search [E1 summary]. This is not a matched-KPI win (Claim 4, Sec. VI-D).
5. **Calibration adapts K per site where a fixed K fails** (Claim 5, Sec. VI-E): at the low-SNR tower a fixed top-8 misses 5.3%, conformal K holds 2.0% [E1 summary].
6. **The guarantee survives drive-order shift** for this method (Claim 6, Sec. VI-F).
7. **Calibration from censored top-N beam reports stays valid**, with a one-line lemma (censored score ≥ full score) that held in all 7,938,000 checks [E2 summary] (Claim 7, Sec. IV-D, VI-G).
8. **Marginal coverage hides SNR-dependent misses** (Claim 8, Sec. VI-H).
9. **Observable-bin Mondrian calibration** keeps each observable bin within α + 0.03 with 19 sweeps, at a large reading cost [E5 summary] (Claim 9, Sec. VI-I).

**What we do not claim.** We do not claim the method is more efficient than coarse search at matched reliability, nor that it is cheaper once calibration probes are counted, nor that calibration from fine-grained reports is cheap (exploratory, Sec. VI-G), nor any simulation-based site heterogeneity, nor true-SNR conditional control, nor a significant data-rate gain. Sec. VIII lists the limits.

---

## II. Related work

**Conformal beam selection.** SCAN-BEST [Deng, Shi, Li, Simeone, IEEE TCCN 2026; arXiv 2503.13801] maps a sub-6 GHz estimate to a near-field beam set and sets a conformal risk control threshold so the set holds an ε-suboptimal beam with high probability; it handles shift by likelihood-ratio weighting (weighted CRC after Tibshirani et al. [CITE: tibshirani2019]). Its data are simulated in one indoor room, and its shift is a change in line-of-sight share inside that room, not a new site. Deng, Li, Xu and Li [arXiv 2611.07306, ISIT 2026 workshop] adapt an in-context transformer to a new environment from 19 samples and wrap it with cross-validation conformal sets, on QuaDRiGa 28 GHz simulations with 128 beams. It is the closest in setting to ours; it has no power-aware (1 dB) target, no readings cost, and no measured data. Post-hoc conformal prediction for wireless [Su, Zhu, Simeone, Fischione, arXiv 2609.26625] fixes the set size and estimates miscoverage afterwards, on DeepMIMO. Meta-learned context-dependent conformal prediction [Yoo, Park, Popovski, Kang, Simeone, arXiv 2501.14566] learns covariate likelihood ratios for zero-shot weighted calibration under shift. A sequential conformal method for GPS-aided UAV beam tracking was reported on DeepSense scenario 23 [CITE? arXiv ID not found]. None of these tests a per-site guarantee on measured multi-site data, prices calibration in beam readings, or calibrates from censored beam reports.

**Beam prediction and transfer.** Morais et al. [CITE: morais2023] give real GPS beam-prediction baselines on DeepSense 1–9, the data source we use. Tosi et al. [CITE: tosi] fine-tune a reference-cell model with a small share of target data across simulated cities. WAIR-D [CITE: waird] pretrains on many simulated maps and fine-tunes at a new environment. These works report accuracy, not a calibrated miss guarantee at the new site. 3GPP TR 38.843 evaluates AI/ML beam management mainly with statistical channel models [CITE? 3GPP TR 38.843]. Standard NR hierarchical beam sweeping (P1/P2/P3) is the practical baseline that our C4/C8 coarse searches stand in for [CITE? NR beam-management reference]; we have no wide-beam measurements.

**Conformal prediction under shift and with few target samples.** Split conformal [CITE: lei2018; gentle] and conformal risk control [CITE: crc] give marginal guarantees under exchangeability. Weighted conformal [CITE: tibshirani2019] corrects covariate shift but fails with poor overlap. Robust conformal over f-divergence balls [CITE? Cauchois et al.] and adaptive conformal inference for online drift [CITE? Gibbs and Candès] address other shift models. For a new group with a few observations, generalized hierarchical conformal prediction [Mallick, Tchetgen Tchetgen, Dobriban, Lee, arXiv 2608.15500] and multi-environment split conformal [Duchi, Gupta, Jiang, Sharma, arXiv 2403.16336] give marginal or environment-level guarantees; Meta-PAC [Park, Dobriban, Lee, Bastani, NeurIPS 2022] and few-shot conformal [Fisch, Schuster, Jaakkola, Barzilay, ICML 2021] use local data to adapt scores. Training-conditional (PAC) validity of inductive conformal prediction goes back to Vovk [Vovk 2012, arXiv 1209.2673]. Our calibration is purely local and marginal; we use these works as context, not as baselines, in this paper. Online conformal methods with partial label feedback [Ge, Bastani, Bastani, ICML 2025; Yang, Kim, Park, arXiv 2604.17984; Skalse et al., arXiv 2608.07139] are related to our censored reports but study a different (online, semi-bandit) setting. Mondrian (class- or group-conditional) conformal prediction is standard [CITE? Vovk et al., Mondrian conformal predictors].

**Where we differ.** (i) Measured multi-tower data with splits by whole drives; (ii) the cost metric is beam readings, compared directly with coarse search; (iii) calibration from censored, quantised beam reports with a conservativeness lemma; (iv) failures and pre-registered negative results are reported (Secs. VI, VIII).

---

## III. System model and problem

**Codebook and readings.** The base station has a codebook Set-A of M = 64 beams [E1 protocol] with measured received powers P_1, …, P_64 for a request (raw powers, including the noise floor). Set-B is a fixed subset read for every request. Our primary Set-B is **B8**, every 8th beam, indices {1, 9, …, 57} [E4 draft], |Set-B| = 8 readings [E1 protocol]. A ranker maps the Set-B powers to an order π over the 56 beams of Set-A \ Set-B. The cell reads the first K beams of π and serves the strongest beam it has read. **Readings** per request are R = 8 + K [E1 summary].

**Miss and KPI.** For tolerance x (dB) the good set is G_x = {b : P_b ≥ max_j P_j − x dB}. A request is a **miss at x dB** if the served beam is not in G_x. The primary KPI is x = 1 dB (3GPP KPI-1 style [CITE? 3GPP TR 38.843]); x = 2 and 3 dB are secondary [E1 protocol]. The target miss level is α; the primary α is 0.02 for BM-Case1 [E1 protocol] (0.10 in the earlier position-based study, Sec. V-B, and in the Mondrian study).

**Calibration sweeps.** A **full sweep** (probe) reads all 64 beams at one request. At a new tower the budget is 6 fit sweeps (to adapt the ranker) and n calibration sweeps (to set K), with n ∈ {19, 49} [E1 protocol].

**Censored reports.** In 3GPP beam reporting the user reports only its top-N beams with quantised differential RSRP. We model a report as the top-N beams of all 64, N ∈ {1, 2, 4}, with d_i = P_best,dB − P_i,dB rounded into bins of q dB, q ∈ {0, 1, 2} [E2 protocol].

**Amortised cost.** If n probes are spread over a horizon of H requests, the probe rate is p = n/H and the mean readings per request are (1 − p)R + 64p [E2 summary]. Coarse search needs no calibration: 20 readings for C4 and 16 for C8 at every horizon [E2 summary].

**SNR proxy.** Without calibrated noise power we use a sample's peak over its weakest beam ("peak over floor") and bin it as < 3, 3–6 and ≥ 6 dB [E0 protocol]. This is for evaluation only; it is not observable at test time from Set-B.

**Problem.** Given a ranker trained elsewhere, 6 fit sweeps and n calibration sweeps (full or censored) at the new tower, choose K so that P(miss at 1 dB) ≤ α at that tower, with as few readings as possible.

---

## IV. Method

### A. MLP-B ranker

The ranker is a small multilayer perceptron with two hidden layers of 128 ReLU units [E1 protocol]. Its input is the 8 Set-B powers in dB relative to the Set-B maximum; its output is 64 logits, trained with softmax cross-entropy on the best-beam label [E1 protocol]. The non-Set-B beams are ranked by logit. A GPS-augmented variant (MLP-BG) was run as an ablation and is not used for any claim, because its position frame was not aligned [E1 report].

### B. Cross-tower pretraining and fine-tuning

For a target tower, the MLP is pretrained on the other two development towers (leave-one-tower-out) for 4000 steps [E2 summary], then only its last layer is fine-tuned on the target's 6 fit sweeps [E1 protocol]. Three model seeds (0, 1, 2) are used and results are averaged over splits [E1 protocol]. Before fine-tuning, top-1 accuracy on the target is 0.542–0.560 at tower A, 0.463–0.484 at tower B and 0.139–0.144 at tower E [E1 summary], so tower E is a hard transfer case.

### C. Conformal top-K

Let r(b) = 0 for b ∈ Set-B and r(b) = position of b in π otherwise. For a calibration sweep, the **score** is

  S = min_{b ∈ G_x} r(b),

that is, 0 if some Set-B beam is good, otherwise the rank of the first good beam in the ranker's order [E1 protocol]. With n calibration scores, K is the ⌈(1 − α)(n + 1)⌉-th smallest score; if that index exceeds n, K = 56 (read every remaining beam) [E1 protocol]. With α = 0.02 this needs n = 49 [E1 protocol]; at n = 19 the rule returns all beams (64 readings) [E1 summary].

**Miss equivalence.** For a test request with score S, a good beam is read if and only if S ≤ K, and then the served beam (the strongest read) is also good. Hence miss ⇔ S > K. The code checks this equivalence on every evaluated request; 0 mismatches were found [E5 summary].

**Guarantee.** If the n calibration scores and the test score are exchangeable, P(S > K) ≤ α (standard split conformal [CITE: lei2018; gentle]; equivalently conformal risk control with the 0–1 miss loss, which is monotone in K [CITE: crc]). The guarantee is **marginal**: it averages over calibration draws and test requests. Calibration takes at most 3 samples from each of ⌈n/3⌉ calibration drives [E1 protocol], so the calibration set is only block-exchangeable with the test set (Sec. VIII).

### D. Calibration from censored reports

From a top-N report with step q, a beam is **certified good** if it is the reported best, or if its bin upper edge (m + 1)q ≤ x (for q = 0: d_i ≤ x) [E2 protocol]. Let C ⊆ Set-A be the certified set. The **censored score** is S_c = min_{b ∈ C} r(b). The best beam is always certified, so S_c is finite.

**Lemma 1.** If reports are error-free, then S_c ≥ S for every calibration sweep, and the conformal K computed from {S_c} is at least the K computed from {S}. Hence P(miss) ≤ α still holds under exchangeability.

*Proof.* Every certified beam is good: the reported best is in G_x; a beam with d_i in [mq, (m + 1)q) and (m + 1)q ≤ x has d_i < x; for q = 0, d_i ≤ x. So C ⊆ G_x, and a minimum over a subset is no smaller: S_c = min_C r ≥ min_{G_x} r = S. Order statistics are monotone under element-wise dominance, so the ⌈(1 − α)(n + 1)⌉-th smallest S_c is at least that of S, i.e. K_c ≥ K. Then P(S_test > K_c) ≤ P(S_test > K) ≤ α. ∎

The lemma held on 7,938,000 calibration sweeps across all towers, arms, splits, N, q and x, with 0 violations and 0 certified-but-not-good beams [E2 summary]. One consequence was not noticed when the protocol was written: with q = 2 dB and x = 1 dB, no bin can satisfy (m + 1)·2 ≤ 1, so only the best beam is ever certified and the pre-registered primary (N = 4, q = 2) behaves exactly like N = 1 [E2 report].

### E. Observable-bin Mondrian calibration

To target SNR-dependent misses, each request is assigned an **observable** bin from o = (max Set-B power)/(min Set-B power) in dB: O1 < 6, O2 6–12, O3 ≥ 12 dB, fixed before the run [E5 protocol]. K_b is the conformal quantile of the calibration scores in bin b; if a bin has fewer than ⌈1/α⌉ − 1 calibration sweeps, K_b = 56 (all remaining beams) [E5 summary]. Each test request uses the K of its own bin. With 9–18 sweeps in a bin at α = 0.10, the quantile index equals the bin size, so K_b is the largest score seen [E5 report]. The true-SNR bins of Sec. III are used for evaluation only.

---

## V. Experimental setup

### A. Data, towers and locked sites

**MEASURED.** DeepSense 6G development scenarios 1, 2, 3, 4 and 7: 64 beam powers per sample at 60 GHz [docs/DATA.md]. Scenarios that share a base station form one tower: A = {1, 2}, B = {3, 4}, E = {7} [E1 summary]. Tower sizes: A 5396 samples in 62 sequences, B 3354 in 124, E 856 in 62 [E1 summary]. Per scenario: 29, 33, 52, 72 and 62 sequences [E0 summary]. A sequence is a drive (a grouping label in the release; Sec. VIII). Scenarios 5, 6, 8, 9 and the College Ave campaign are guarded and never loaded in E0–E5 [E1 summary]; 5, 8, 9 were used once in an earlier confirmation and are no longer unseen, and 6 is unread [CLAUDE.md rule 1]. **All measured results here are development evidence**: audit agents had already looked at these data [E0 report].

The share of samples within 3 dB of the floor differs strongly by scenario: 3.7% (s1), 4.1% (s2), 9.8% (s3), 21.9% (s4) and 53.4% (s7) [E0 summary]. Tower E (s7) is a low-SNR tower: its median peak over floor is 2.8 dB against 8.5 dB at s1 [E0 summary].

### B. Experiments

| ID | Question | Formulation | Key settings |
|---|---|---|---|
| E0 | Does borrowed calibration give per-site control? (corrected re-analysis) | Position-based variable-length lists: lookup and transfer (MLP) rankers on GPS, score = rank of first beam within 1 dB | α = 0.10, n ∈ {9, 19}, 6 fit, one sample per sequence, 2000 splits [E0 summary] |
| E1 | BM-Case1 conformal top-K vs coarse search | Sec. III–IV | α ∈ {0.10, 0.05, 0.02}, x ∈ {1, 2, 3}, n ∈ {19, 49}, primary B8 / MLP-B / n = 49 / α = 0.02 / x = 1 / arm R, 1000 splits [E1 summary] |
| E2 | Calibration from censored reports; amortised cost | E1 frozen | N ∈ {1, 2, 4}, q ∈ {0, 1, 2}, primary N = 4, q = 2, H ∈ {500, 1000, 2000, 5000}, 1000 splits [E2 summary] |
| E3 | Simulated breadth (SIMULATED) | E1 frozen | 17 cities × 3 towers, α = 0.02, n = 49, 200 splits per tower [E3 summary] |
| E5 | Observable-bin Mondrian K | E1 frozen | primary α = 0.10, n = 19; descriptive α = 0.10 / 0.05 at n = 49; 1000 splits [E5 summary] |
| E4 | One-shot confirmation on College Ave | Frozen E1/E2/E5 | **[E4 pending owner approval]** |

Each protocol was committed before its code; verdicts below use the pre-registered pass rules [E0–E5 reports]. Each run was checked by an independent reimplementation (E0: 30,000 per-split values matched; E1: 600 of 600; E2: 8,400 of 8,400 rows; E5: every count and K across 108 split-settings) [E0, E1, E2, E5 reports].

### C. Splits by drive and evaluation arms

Splits are always by whole sequences, never by rows. In each split, 6 fit sweeps come from distinct sequences, n calibration sweeps are drawn as up to 3 random samples from each of ⌈n/3⌉ calibration sequences, and all samples of the remaining sequences are test requests [E1 protocol]. Calibration is done per tower; results are reported per scenario and per tower [E1 summary].

- **Arm R (random):** random drive splits.
- **Arm T (order-forward):** fit and calibration from the earliest 50% of sequences, test on the latest 50% [E1 protocol]. The development data have no timestamps; order is by `seq_index`, which is non-decreasing in file order and contiguous per sequence in every scenario [E0 summary]. Arm T therefore tests **drive-order** shift, not proven time drift.

Confidence intervals use a two-level bootstrap (splits, then sequences within splits) with 1000 draws [E1 summary].

### D. Baselines

| ID | Method | Readings |
|---|---|---|
| C4 | Every 4th beam, then ±2 around the best; stands in for NR hierarchical search | 20 [E1 summary] |
| C8 | Every 8th beam, then ±4 | 16 [E1 summary] |
| FIXK | Same MLP-B ranker, fixed top-K, K ∈ {1, 2, 4, 8, 12}, no calibration | 8 + K [E1 summary] |
| GEO | Model-free geometric order around the best Set-B beam, conformal K | variable [E1 protocol] |
| BOR (E0, E3) | Borrowed cutoff: pooled source-tower quantile (cross-fitted in E0) | variable [E0 report] |
| MARG (E5) | Marginal conformal K (E1) on the same splits | variable [E5 summary] |

### E. Seeds and runtime

Split seed bases: E0 77,000 [E0 code e0.py], E1 88,000 [E1 protocol], E2 99,000 [E2 summary], E3 111,000 [E3 summary], E5 122,000 [E5 summary]. Model seeds 0, 1, 2 [E1 protocol]. Runtimes on an Apple M1 with 8 GB RAM: E0 13.4 min, E1 7.3 min, E2 1.8 min, E3 15.7 min (run) plus 46 s (build), E5 83 s [E0, E1, E2, E3, E5 reports].

---

## VI. Results

Unless stated otherwise: MEASURED, arm R, x = 1 dB. "Miss" is the 1 dB miss rate; "readings" are mean readings per request.

### A. Borrowed calibration gives no per-site control (Claim 1)

*Setting: E0, position-based lists, α = 0.10, n = 9.*

**Table I.** Miss / mean list size. Source: [E0 summary, lines 16–27].

| Ranker | Method | Tower A | Tower B | Tower E |
|---|---|---|---|---|
| lookup | Local conformal (LOC) | 0.092 / 35.7 | 0.095 / 37.6 | 0.090 / 32.8 |
| lookup | Borrowed (BOR) | 0.093 / 35.0 | **0.137** / 32.0 | **0.048** / 37.0 |
| lookup | Reweighted borrowed (RW) | 0.112 / 34.5 | 0.110 / 34.6 | 0.061 / 34.9 |
| transfer | Local conformal (LOC) | 0.094 / 31.5 | 0.095 / 36.8 | 0.095 / 33.8 |
| transfer | Borrowed (BOR, cross-fitted) | **0.058** / 34.3 | **0.148** / 26.3 | 0.082 / 32.0 |
| transfer | Reweighted borrowed (RW) | 0.069 / 34.3 | 0.129 / 28.5 | 0.089 / 30.6 |

A cutoff borrowed from the other towers is too loose at one tower and too tight at another, for both rankers. For the lookup ranker the borrowed miss is 0.137 [0.129, 0.145] at tower B and 0.048 [0.042, 0.053] at tower E; for the transfer ranker it is 0.058 [0.054, 0.063] at tower A and 0.148 [0.138, 0.159] at tower B [E0 summary]. Each of these intervals excludes α = 0.10, so the pre-registered kill rule K2 did not trigger [E0 summary]. Reweighting the borrowed scores does not restore control (lookup: 0.112, 0.110, 0.061) [E0 summary]. Local conformal stays between 0.090 and 0.095 at every tower [E0 summary].

*Caveats.* This is measured development evidence at 3 towers, in the earlier position-based list formulation, not the BM-Case1 top-K of Secs. VI-B to VI-I. Cross-fitting reduced the earlier in-sample tower-B transfer value from 0.239 to 0.148 and flipped the direction at towers A and E [E0 report]. In simulation the same contrast did not appear (Sec. VII), so this claim rests on measured data only.

### B. Local conformal K keeps the target per tower (Claim 2)

In E0, local conformal was marginally valid at every tower, ranker and n in arm R (E0-H2 PASS) [E0 summary]. For the BM-Case1 primary (α = 0.02, n = 49), the tower-level miss in arm R is 0.0147 at A, 0.0137 at B and 0.0196 at E [E1 summary]. Per scenario, the pre-registered sanity rule (miss ≤ α + 2·SE) failed narrowly at s1 (0.0220 vs bound 0.0214) and passed elsewhere (s2 0.0088, s3 0.0144, s4 0.0130, s7 0.0196) [E1 summary]. Because K is calibrated per tower, the guarantee is per tower, not per scenario [E1 report]. Across the full E1 grid, no tower-level arm-R conformal cell exceeded α + 3·SE + 0.005 [E1 summary]. In simulation, local conformal held at all 51 towers (Sec. VII).

*Caveats.* The guarantee is marginal over calibration draws. For a single calibration draw, P(miss > 2α) is 7%, 4% and 14% at towers A, B and E [E1 report]. Calibration is block-exchangeable, not exchangeable, with the test set.

### C. Model ordering beats coarse refinement at equal readings (Claim 3)

At 16 readings and without calibration, reading 8 Set-B beams plus the model's top 8 (FIXK-8) is compared with C8 (every 8th beam, then ±4).

**Table II.** 1 dB miss at 16 readings, arm R [two-level 95% CI]. Source: [E1 summary, lines 132–136].

| Scenario | FIXK-8 (B8 + MLP-B) | C8 coarse |
|---|---|---|
| s1 (A) | 0.0140 [0.0106, 0.0182] | 0.0607 [0.0495, 0.0716] |
| s2 (A) | 0.0049 [0.0042, 0.0058] | 0.0690 [0.0594, 0.0802] |
| s3 (B) | 0.0051 [0.0032, 0.0072] | 0.0953 [0.0769, 0.1172] |
| s4 (B) | 0.0029 [0.0019, 0.0043] | 0.0643 [0.0517, 0.0796] |
| s7 (E) | **0.0533** [0.0450, 0.0611] | **0.0151** [0.0083, 0.0221] |

In s1–s4 the model finds a beam within 1 dB in 98–99% of requests, against 90–94% for coarse refinement at the same effort [E1 report]. The pre-registered test passed in 4 of 5 scenarios (E1-H3) [E1 summary]. It **fails at s7**, the low-SNR tower, where C8 is better [E1 summary]. In simulation, FIXK-8 beat C8 at 50 of 51 towers [E3 report] (Sec. VII).

### D. Readings–reliability trade-off against coarse4 (Claim 4)

**Table III.** BM-Case1 primary (B8, MLP-B, conformal K, α = 0.02, n = 49) vs baselines. Miss / mean readings. Source: [E1 summary, lines 62–115].

| Method | s1 | s2 | s3 | s4 | s7 |
|---|---|---|---|---|---|
| **Primary, arm R** | 0.0220 / 15.64 | 0.0088 / 15.66 | 0.0144 / 14.71 | 0.0130 / 14.71 | 0.0196 / 20.99 |
| Primary, arm T | 0.0253 / 15.43 | 0.0088 / 15.43 | 0.0110 / 14.79 | 0.0111 / 14.79 | 0.0158 / 21.70 |
| FIXK-8 | 0.0140 / 16.00 | 0.0049 / 16.00 | 0.0051 / 16.00 | 0.0029 / 16.00 | 0.0533 / 16.00 |
| C4 coarse | 0.0025 / 20.00 | 0.0000 / 20.00 | 0.0033 / 20.00 | 0.0000 / 20.00 | 0.0000 / 20.00 |
| C8 coarse | 0.0607 / 16.00 | 0.0690 / 16.00 | 0.0953 / 16.00 | 0.0643 / 16.00 | 0.0151 / 16.00 |

In s1–s4 the primary uses 14.71–15.66 readings at 0.88–2.20% miss, while C4 uses 20 readings at 0–0.33% miss [E1 summary]. The pre-registered kill rule K1 (fewer than 20 readings and miss ≤ C4 + 0.02 in ≥ 3 of 5 scenarios) passed 4/5 [E1 summary], so the efficiency line was not dropped. However, the 0.02 margin equals α, and the method misses 1–2% where C4 almost never misses. The honest statement is **about 20–25% fewer readings for a 1–2% miss rate** [E1 report], i.e. 4–5 fewer readings [E1 report]. At s7 the method needs 20.99 readings and does not beat C4 [E1 summary]. The previous position-based lists needed 33–38 beams at about 9% miss [E1 report].

*Caveats.* C4 is very strong here because the codebook is 4× oversampled [E1 report]. This trade-off assumes K is already calibrated; Sec. VI-G prices calibration. A geometry-only conformal ranker (GEO) needed 26.86–34.52 readings at the same target [E1 summary]; this comparison is outside the claims ledger and is shown for completeness only.

### E. Calibration adapts K per site where a fixed K fails (Claim 5)

At s7 the pretrained ranker transfers poorly (top-1 before fine-tuning 0.139–0.144) [E1 summary]. A fixed top-8 misses 0.0533 there [E1 summary], more than twice the target. Conformal calibration raises the list length and holds the target: 0.0196 miss at 20.99 readings [E1 summary]. In s1–s4 a fixed top-8 was already as good as the calibrated list (0.0029–0.0140 miss at 16 readings) [E1 summary]. What calibration buys is a guarantee and per-site adaptation, not efficiency [E1 report].

*Caveat.* One tower.

### F. The guarantee survives drive-order shift (Claim 6)

For the BM-Case1 primary, arm T misses are 0.0253, 0.0088, 0.0110, 0.0111 and 0.0158 in s1, s2, s3, s4, s7, all within the pre-registered limit 0.04 (E1-H4 PASS 5/5) [E1 summary]. At tower level, arm T gives 0.0163 (A), 0.0111 (B) and 0.0158 (E) [E1 summary]. With censored calibration (N = 4, q = 2), arm T misses are 0.0014, 0.0005 and 0.0004 at towers A, B, E (E2-H4 PASS) [E2 summary]. With observable-bin Mondrian (α = 0.10, n = 19), every observable bin with ≥ 5% share stays at or below 0.0903 against a limit of 0.15 (E5-H4 PASS) [E5 summary].

*Failure to report.* The earlier position-based list (E0) did not survive the same shift in one of six cells [E0 report]: tower B with the transfer ranker missed 0.145 [0.125, 0.168] at α = 0.10 (E0-H3 FAIL) [E0 summary]. Claim 6 is therefore limited to the BM-Case1 method.

*Caveat.* No timestamps on development data; this is drive-order shift by `seq_index` [E0 summary].

### G. Calibration from censored reports stays valid (Claim 7)

**Table IV.** Censored calibration, α = 0.02, arm R. Miss / mean operational readings. Source: [E2 summary, lines 258–271].

| Calibration from | s1 | s2 | s3 | s4 | s7 |
|---|---|---|---|---|---|
| Full sweeps | 0.0228 / 15.55 | 0.0092 / 15.61 | 0.0151 / 14.64 | 0.0136 / 14.65 | 0.0191 / 20.97 |
| Top-4, 2 dB steps (**pre-registered primary**; = top-1) | 0.0017 / 26.18 | 0.0002 / 26.16 | 0.0007 / 27.36 | 0.0004 / 27.37 | 0.0015 / 34.72 |
| Top-2, 0–1 dB steps | 0.0051 / 20.72 | 0.0013 / 20.73 | 0.0025 / 19.63 | 0.0015 / 19.64 | 0.0056 / 26.19 |
| Top-4, 0–1 dB steps (*exploratory*) | 0.0169 / 16.74 | 0.0064 / 16.78 | 0.0070 / 16.30 | 0.0054 / 16.30 | 0.0127 / 22.49 |
| C4 coarse | 0.0025 / 20.00 | 0.0000 / 20.00 | 0.0033 / 20.00 | 0.0000 / 20.00 | 0.0000 / 20.00 |

**Validity.** With the primary censored configuration the tower-level miss is 0.0009 (A), 0.0005 (B) and 0.0015 (E), well under α = 0.02 (E2-H1 PASS) [E2 summary]. Lemma 1 held in all 7,938,000 checks [E2 summary].

**Cost (pre-registered failures).** Censoring with 2 dB steps costs +10.55 to +13.75 readings over full sweeps (E2-H2 FAIL 0/5) [E2 summary]. Counting the 49 probes at H = 2000, the primary needs 27.09–35.44 amortised readings, above C4's 20 (E2-H3 FAIL 0/5) [E2 summary]. By the pre-registered decision, every efficiency statement in this paper is limited to **"given a calibrated cell"** [E2 report].

**Exploratory, not a claim.** With top-4 reports at 1 dB steps, the list is only about 1–2 readings longer than with full sweeps [E2 report], and the amortised readings at H = 2000 are 17.90, 17.93, 17.47 and 17.47 in s1–s4 against 20 for C4, but 23.51 at s7 [E2 summary]. This configuration was chosen after seeing the data. It is pre-registered as hypothesis C-H4 for the confirmation run and is **[E4 pending owner approval]**.

*Caveats.* Reports are assumed error-free. The amortised cost uses a formula, not a simulation [E2 report].

### H. Marginal coverage hides SNR-dependent misses (Claim 8)

*Setting: E0 position-based lists, lookup ranker, local conformal, α = 0.10, n = 9.* By peak-over-floor bin, the tower-E miss is 0.034 below 3 dB, 0.152 [0.142, 0.162] at 3–6 dB and 0.179 [0.146, 0.207] at ≥ 6 dB, while the marginal miss is 0.090 [E0 summary]. At tower B the ≥ 6 dB bin misses 0.123 [0.114, 0.132] [E0 summary]. Near the floor almost any beam is within 1 dB of the best (tower E has 17.8 beams within 1 dB on average with raw powers, 4.8 after floor subtraction), so the low bin pulls the marginal rate down [E0 summary].

The same pattern appears for BM-Case1 with marginal K at α = 0.10, n = 19: the tower-E 3–6 dB bin misses 0.1575 and the tower-B 3–6 dB bin 0.0907 [E5 summary].

*Caveat.* Thin bins: tower E's ≥ 6 dB bin holds 3.1% of its test samples [E0 summary] and only 9 sequences [E0 report].

### I. Observable-bin Mondrian K (Claim 9)

**Table V.** E5 primary (α = 0.10, n = 19, arm R), tower level. Miss / mean readings. Source: [E5 summary, lines 26–60, 442–445].

| Tower | Mondrian | Marginal | Worst true-SNR bin, Mondrian vs marginal | Fallback to all beams |
|---|---|---|---|---|
| A | 0.0407 / 29.69 | 0.0707 / 11.97 | 0.0453 vs 0.0730 (≥ 6 dB) | O1: 60.2% of splits |
| B | 0.0381 / 21.90 | 0.0742 / 11.80 | 0.0491 vs 0.0907 (3–6 dB) | O2: 95.7% of splits |
| E | 0.0819 / 15.10 | 0.0885 / 14.45 | 0.1454 vs 0.1575 (3–6 dB) | none in O1 |

Every observable bin holding ≥ 5% of a tower's test requests stays at or below α + 0.03 = 0.13; the largest is 0.0822 (tower E, O1) (E5-H1 PASS, kill rule K3 not triggered) [E5 summary]. This holds **only through a conservative rule**: with few sweeps per bin, K is the largest score seen, or the bin falls back to all beams [E5 report]. The cost is +9.09 to +18.64 readings in s1–s4 (E5-H3 FAIL, 1/5) [E5 summary]. With 49 sweeps (descriptive) the fallback mostly disappears at tower A and the cost drops to +0.76 readings (12.40 vs 11.64), while tower B still falls back in 26.2% of splits [E5 summary].

The worst true-SNR bin improves at all three towers (E5-H2 PASS 3/3) [E5 summary], but at A and B mostly because Mondrian reads 2–2.5× more beams [E5 report]. At tower E, 99.6% of samples fall into one observable bin [E5 summary], so Mondrian changes almost nothing and the 3–6 dB bin still misses 0.1454 [E5 summary]. **The observable spread of the 8 Set-B readings does not reveal tower E's near-floor problem**; we make no true-SNR conditional claim.

### J. One-shot confirmation at an unseen campaign (E4)

**[E4 pending owner approval].** The draft protocol (`BM/E4/PROTOCOL_DRAFT.md`) freezes the primary method, FIXK-8, C4/C8, the censored top-4 / 1 dB variant and the Mondrian variant, and tests them once on College Ave (towers CA1 and CA2, counted as one independent site), with time-ordered arm T as primary. Hypotheses C-H1 (validity), C-H2 (ordering vs C8), C-H3 (trade-off vs C4), C-H4 (cheap censored calibration), C-H5 (validity, arm R) and C-H6 (observable-bin control) will be reported pass or fail, whatever the result.

**Table VI (placeholder).** College Ave results per tower: miss / readings for P, F8, C4, C8, CR, M. **[E4 pending owner approval]**

---

## VII. Simulation breadth (SIMULATED)

**All results in this section are SIMULATED** (DeepMIMO v4, 28 GHz, 17 cities × 3 towers) [E3 summary] and are never pooled with measured data. The rebuilt pipeline uses a 64-beam codebook from a 16-element array [E3 report], a per-tower noise floor, and drops users without coverage. The frozen E1 method was run at each tower with the ranker pretrained on the other 16 cities [E3 report], 200 splits per tower [E3 summary].

**Table VII.** Means over 51 towers, primary setting. Source: [E3 summary, lines 55, 65–69]; fixed top-8 readings (16) from [E3 report].

| Method | Miss | Readings |
|---|---|---|
| Local conformal (E1 method) | 0.0148 (towers 0.0099–0.0198) | 18.0 |
| Borrowed K (other cities) | 0.0175 (towers 0.0003–0.0945) | 17.3 |
| Fixed top-8 | 0.025 | 16 |
| C4 coarse | 0.008 | 20.0 |
| C8 coarse | 0.077 | 15.8 |

**What replicates.** Local conformal held at every tower (no tower above 0.03; E3-H3 PASS) [E3 summary]. FIXK-8 beat C8 at 0.980 of towers, i.e. 50 of 51 (E3-H5 PASS) [E3 summary; E3 report]. The E1 trade-off (fewer than 20 readings with miss ≤ C4 + 0.02) held at 78.4% of towers (E3-H4 PASS) [E3 summary]; in the floor sweep it fell to 51.0% at the −25 dB floor (descriptive) [E3 summary].

**What does not.** Borrowed K was too loose (> 0.04) at only 5.9% of towers, against the 10% required, so the pre-registered kill rule K5 triggered and **all simulation-based heterogeneity claims are dropped** [E3 summary]. The site-heterogeneity claim (Sec. VI-A) rests on measured data alone.

**Fidelity limits.** The fidelity gate passed only at its edge: the median number of beams within 1 dB is 2.0 against 4–6 in DeepSense, and the median peak-to-median ratio is 20.7 dB against 2.1–7.1 dB measured [E3 summary]. The floor reference was about 35 dB too low [E3 report]. Fine-tuning on 6 users lowered target top-1 accuracy from 0.59 to 0.22 [E3 report]; per protocol it was not retuned. The simulation is a high-SNR stress test, **not DeepSense-like**; users are i.i.d., so there is no drive-order shift [E3 report].

---

## VIII. Limitations

1. **Development data only.** All measured results come from scenarios 1, 2, 3, 4 and 7, which audit agents had already examined [E0 report]. The confirmation on unseen data is **[E4 pending owner approval]**, and the status of scenario 6 (second confirmation site or retired) is undecided [CLAIMS].
2. **Three measured towers, one campaign family.** All measured towers are from DeepSense. A journal-level claim needs E4 to pass and ideally a second independent measured site [CLAIMS].
3. **Marginal, block-exchangeable guarantee.** The guarantee averages over calibration draws; for one draw P(miss > 2α) reached 14% at tower E [E1 report]. Calibration samples are clustered within drives (≤ 3 per drive) while tests use all samples [E1 report]. Sequence IDs are grouping labels in the release, not verified unique drives [docs/DATA.md].
4. **No timestamps.** Arm T is drive order by `seq_index`, not time [E0 summary].
5. **Efficiency is conditional.** No matched-KPI win over C4, which is strong on a 4× oversampled codebook [E1 report]; with probes counted the pre-registered censored variant loses to C4 [E2 summary]. The cheap fine-report variant is exploratory.
6. **Error-free reports.** Lemma 1 assumes correct reports; real L1-RSRP reports carry measurement error.
7. **Near-floor failure at tower E.** Neither marginal nor observable-bin Mondrian calibration controls tower E's 3–6 dB bin (0.1454 under Mondrian) [E5 summary]. A better observable signal for near-floor requests is future work.
8. **Pre-registration errors.** The E2 primary (q = 2 dB > x = 1 dB) was degenerate [E2 report]; the E0-H5 pass rule was mis-specified [E0 report]. Training hyperparameters of the MLP were set by the implementer and not fixed in the protocol [E1 report]. The GPS ablation used an unaligned position frame and is not a fair test of GPS [E1 report].
9. **No rate claim.** Effective-rate differences are at most 2.5% and depend on the SNR definition [E1 report].
10. **Simulation fidelity.** E3 is too clean (Sec. VII) and supports only the replication statements listed there.

---

## IX. Conclusion

At a new mmWave cell, reading 8 of 64 beams and letting a small cross-tower-pretrained network order the rest, with a conformally calibrated top-K, keeps a per-tower 1 dB miss target on measured development data, including under drive-order shift and when calibration comes from censored top-N reports. At equal readings the model's ordering finds a good beam far more often than coarse refinement, except at a low-SNR tower. It does not beat a 20-reading coarse search on reliability; its saving of about 4–5 readings at a 1–2% miss rate [E1 report] holds given a calibrated cell. Calibration borrowed from other towers lacks per-site control, and marginal coverage hides SNR-dependent misses that observable-bin Mondrian calibration only partly and expensively addresses. The one-shot test on an unseen campaign is **[E4 pending owner approval]**.

---

## Table list

| # | Content | Section | Data source (exact) |
|---|---|---|---|
| I | Local vs borrowed vs reweighted cutoff, two rankers, three towers (E0, α = 0.10, n = 9, arm R) | VI-A | `BM/E0/summary.txt` lines 16–27 (`=== arm R, n = 9 ===`) |
| II | FIXK-8 vs C8 at 16 readings with CIs | VI-C | `BM/E1/summary.txt` lines 132–136 (E1-H3 block) |
| III | BM-Case1 primary (R, T) vs FIXK-8, C4, C8 per scenario | VI-D | `BM/E1/summary.txt` lines 62–115 (key per-scenario table) |
| IV | Censored calibration miss / readings per scenario | VI-G | `BM/E2/summary.txt` lines 258–271 (`=== Compact ...`) |
| IV-b (optional) | Amortised readings vs H | VI-G | `BM/E2/summary.txt` lines 273–330 |
| V | Mondrian vs marginal, tower level, worst true-SNR bin, fallback | VI-I | `BM/E5/summary.txt` lines 26–60 and 411–445 |
| VI | E4 College Ave (placeholder) | VI-J | **[E4 pending owner approval]** (`BM/E4/` not yet run) |
| VII | SIMULATED 51-tower overview | VII | `BM/E3/summary.txt` lines 53–69 |

## Figure plan

| # | Figure | Section | Data source (exact) | Notes |
|---|---|---|---|---|
| 1 | System diagram: Set-B read → MLP-B ranks 56 → read top-K → serve; calibration sweeps / censored reports feed K | III–IV | none (drawn) | Show readings = 8 + K |
| 2 | Readings vs 1 dB miss frontier per scenario: FIXK-K (K = 1, 2, 4, 8, 12) curve, conformal points at α = 0.10/0.05/0.02, C4 and C8 points | VI-C, VI-D | `BM/E1/results.csv.gz` (filter `arm == "R"`, `n == 49`, `setB == "B8"`, `ranker == "MLP-B"`, `method` in FIXK/CONF and C4/C8 rows; columns `reads`, `m1`); cross-check `BM/E1/summary.txt` lines 217–225, 410–437 | Mark target α; one panel per scenario |
| 3 | Local vs borrowed miss per tower, two rankers, with two-level CIs and α line | VI-A | `BM/E0/results.csv.gz` (`arm == "R"`, `n == 9`, `method` in LOC/BOR/RW; column `miss`); CIs from `BM/E0/summary.txt` lines 16–25 | MEASURED, position-based formulation |
| 4 | Per-calibration-draw miss distribution (histogram over splits) for the primary, per tower | VI-B | `BM/E1/results.csv.gz` (primary config rows; `miss_own` per split) | Shows marginal vs per-draw behaviour |
| 5 | Censored calibration: operational readings and miss vs (N, q); amortised readings vs H with C4 = 20 line | VI-G | `BM/E2/results.csv.gz` (`method` FULL/N1q0/N2q1/N4q1/N4q2; `reads`, `miss_own`); `BM/E2/summary.txt` lines 273–330 | Label N4q1 "exploratory" |
| 6 | Miss by true-SNR bin, marginal vs Mondrian, three towers | VI-H, VI-I | `BM/E5/results.csv.gz` (`alpha == 0.1`, `n_cal == 19`, `arm == "R"`; `miss_T0..T2`, `n_T0..T2`); E0 panel from `BM/E0/summary.txt` lines 121–123 | Annotate bin shares |
| 7 | Mondrian per-observable-bin miss and fallback frequency | VI-I | `BM/E5/results.csv.gz` (`miss_O1..O3`, `fallback_O1..O3`) | |
| 8 | SIMULATED: per-tower miss of local vs borrowed K (sorted strip plot), C4/C8 reference | VII | `BM/E3/results.csv.gz` (`setting == "primary"`, `method` CONF/BORROW/FIXK/C4/C8); `BM/E3/towers.csv` | Title must say SIMULATED |
| 9 | E4 College Ave results | VI-J | **[E4 pending owner approval]** | |

Existing `paper/figs/*.pdf` and `paper/figures.py` belong to the earlier paper version and are not used by this draft.
