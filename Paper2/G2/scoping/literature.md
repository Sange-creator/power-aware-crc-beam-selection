# G2 scoping: literature and novelty check ("site calibration")

Date: 2026-12-21. Author role: literature / novelty check (scoping agent). Exploratory scoping, no experiments run, no data opened.

Read levels: **full** = main text read via HTML/ar5iv this session; **abstract** = arXiv abstract page or search summary only; **memory** = known, not re-checked this session (verify before citing). The fetch tool sometimes summarises; exact theorem wording should be re-checked from the PDF before citing.

Question being checked: how to combine K source towers with n local sweeps at a new tower to get a valid, efficient, ideally per-site (training-conditional / PAC) guarantee for the list length, where the score is the rank of the first beam within 1 dB of the best and alpha = 0.1.

---

## 0. Headline findings (read this first)

1. **A new, very close paper appeared three days ago: Shafiei, Zhou, Zeng, "Learning a Shared Beam-Pair Subset with Beamforming Gain Guarantees", arXiv 2612.30613 (18 Dec 2026, no venue). (full)** It uses **our score exactly**: the rank of the first ε-near-optimal beam pair (ε = 1 dB), nested split-conformal over ranked prefixes. It gives a **marginal** guarantee (Thm 1) and a **PAC / training-conditional** guarantee via Vovk's binomial order-statistic rule (Thm 2), plus a subset-size bound and a greedy (1-1/e) ranking result. Data: SIMULATED, DeepMIMO O1_28, one base station, 4096 beam pairs, 300 calibration points. **No multi-site, no new-site, no shift experiments** (weighted CP and ACI are only proposed in Sec. 6). Their resampling study shows marginal calibration met the target in only 62.7% of repetitions vs 98.2% for PAC, which is the same "per-split spread" phenomenon we report. **Consequence:** "1 dB rank score + split-conformal list length" and "PAC list length at one site" are no longer novel. Must be cited and used as a baseline (its PAC rule = our "local PAC" baseline).
2. **Meta-PAC (Park, Dobriban, Lee, Bastani, NeurIPS 2022) already gives an (ε, α, δ) guarantee "for most future tasks"** by calibrating a threshold over N calibration tasks (two-level binomial). (full) This is the ML method that most directly answers "per-site guarantee from K source towers". It is a **required baseline** and it shapes what is novel for us.
3. **The hierarchical / new-group line is mature:** Dunn-Wasserman-Ramdas (JASA 2023), Lee-Barber-Willett HCP (arXiv 2306.06342), GHCP (Mallick et al. 2608.15500). All give marginal-over-groups guarantees under exchangeable groups and need many groups (simulations use K = 20 to 1000).
4. **"Valid per group from local data, efficient by borrowing" is a known design pattern:** FAB conformal for small areas (Bersson & Hoff, 2204.08122) and meta-XB (Park, Cohen, Simeone 2022) both keep validity from within-group data and use other groups only to shape the score / hyperparameters. A reviewer will see a "shrink the local quantile toward the source towers" idea as this pattern unless we add something new.
5. **No paper found that tests conformal beam lists across several real measured sites, or that shows borrowed calibration failing on measured data.** Every conformal beam paper found is simulated (QuaDRiGa, DeepMIMO, Remcom) or uses one DeepSense scenario without guarantees. This empirical gap is still ours.
6. **Arithmetic that will drive the G2 design (my computation, standard order-statistic facts):**
   - Local-only PAC at alpha = 0.1 needs (1-alpha)^n <= delta, i.e. **n >= 22 sweeps for delta = 0.1, n >= 29 for delta = 0.05.** With n = 9, the best achievable delta is 0.9^9 = 0.39. So **no non-trivial site-conditional PAC list from 9 local sweeps alone** is possible distribution-free.
   - With n = 9, marginal split-conformal coverage of a fixed site is Beta(9, 1): SD = **9.0%** in miss rate. Our measured ~11% spread (L2) is this textbook effect plus finite test sets. It is a known fact (Vovk 2012; Angelopoulos & Bates tutorial), so do not present it as a finding; present it as motivation.
   - Meta-PAC's second level over towers has the same form: with tower-level failure alpha_site = 0.1 and delta = 0.1 it needs about **22 calibration towers** (0.9^22 = 0.098). We have 24 simulated towers in 8 cities; leave-one-city-out leaves **21** (0.9^21 = 0.109 > 0.1), i.e. **just short**. Either relax (alpha_site, delta) to e.g. (0.2, 0.1), or split sources into training and calibration towers knowingly. This must be decided in the protocol before running.

---

## 1. Few-shot, cross-task and meta conformal prediction

| Work | Guarantee | Key assumptions | Data scale | Required baseline? | Read |
|---|---|---|---|---|---|
| **Fisch, Schuster, Jaakkola, Barzilay, "Few-shot Conformal Prediction with Auxiliary Tasks", ICML 2021 (PMLR 139:3329-3339), arXiv 2102.08898** | Thm 4.3: coverage ≥ 1-ε **marginal over tasks and their examples**. Prop 4.7: (δ, ε) version, w.p. ≥ 1-δ over calibration data (adjusted ε'). Prop 4.5: task-conditional only **asymptotically** in k (in-task examples). Meta-learned quantile predictor (deep sets on the k support examples) shifted by a correction computed on held-out calibration tasks. | Calibration tasks and test task **exchangeable** (i.i.d. for Prop 4.7). | ChEMBL: 296 assays (208/44/44 split); mini-ImageNet, FewRel episodes. | **Yes**: it is literally "use k local examples + many source tasks to predict the local quantile". Our K = 2 to 24 towers is far fewer tasks than they use. | full (ar5iv) |
| **Park, Cohen, Simeone, "Few-Shot Calibration of Set Predictors via Meta-Learned Cross-Validation-Based Conformal Prediction" (meta-XB), arXiv 2210.03067, NeurIPS 2022 Meta-Learning Workshop (later IEEE TPAMI 2023 per memory, unverified)** | **Per-task validity** for any task: CV-based (XB) CP with meta-learned hyperparameters; meta-training affects only set size. | Within-task exchangeability; permutation-invariant training. Meta-tasks i.i.d. only for efficiency, not validity. | N_τ = 9 per task (same as our 9 sweeps); RadioML 2018 modulation tasks; mini-ImageNet. | **Yes** (valid per site from local data, borrowing for efficiency). Note XB-CP coverage is 1-2α-type in worst case (jackknife+ style) unless their α range condition holds. | full (ar5iv) |
| **Park, Dobriban, Lee, Bastani, "PAC Prediction Sets for Meta-Learning", NeurIPS 2022, arXiv 2207.02440** | (ε, α, δ)-meta-PAC: w.p. ≥ 1-δ over calibration tasks, for ≥ 1-α fraction of new tasks, the adapted set is ε-correct. Two-level PS-Binom (Clopper-Pearson) over per-task thresholds. Test task's t adaptation examples adapt the **score**, not the threshold. | Tasks **i.i.d.**; meta-learned score fixed before calibration. | N = 250 to 500 calibration tasks, n = 2500 to 5000 points per task, δ = 1e-5. | **Yes, the main ML baseline** for a per-site guarantee. Expect it to be trivial or very conservative at K ≤ 24 towers (see arithmetic above). | full (ar5iv) |
| **Dunn, Wasserman, Ramdas, "Distribution-Free Prediction Sets for Two-Layer Hierarchical Models", JASA 118(544):2491-2502, 2023, arXiv 1809.07441** | Prediction for a new group; CDF pooling (asymptotic), single / repeated subsampling (finite-sample). Marginal over groups. | Groups i.i.d., within-group i.i.d. | Sleep-deprivation study; simulations. | Optional (superseded by HCP/GHCP). Cite. | abstract |
| **Lee, Barber, Willett, "Distribution-free inference with hierarchical data" (HCP), arXiv 2306.06342 (v4 Aug 2025; venue not confirmed)** | Marginal coverage over new group ≥ 1-α (upper bound 1-α+2/(K₁+1)); HCP2 gives **second-moment coverage** E[α_D(X)²] ≤ α², controlling how often conditional miscoverage is large. | Hierarchical exchangeability; test group outcomes not observed (Remark 1 allows a data-dependent score if a few are). | Simulations K = 800 to 1000 groups. | Yes (HCP is GHCP's special case; second-moment coverage is a natural "between marginal and per-site" target we could adopt or beat). My inference: HCP2 needs ≳ 1/α² groups (~100 at α = 0.1) for finite sets. | full (partial, first 100k chars) |
| **Mallick, Tchetgen Tchetgen, Dobriban, Lee, "Generalized Hierarchical Conformal Prediction" (GHCP), arXiv 2608.15500 (Aug 2026)** | Marginal coverage for a new observation in a new group that already has a few observations; random donated reference size restores symmetry; uses the test group's initial points to improve scores. | Hierarchical exchangeability across groups. | Simulation K = 20; ACS PUMS. | **Already our baseline** (L2: all 64 beams at K = 2). | full (earlier, P0) + abstract re-check |
| **Yang & Jin, "Multi-Distribution Robust Conformal Prediction" (MDCP), ICML 2026 (PMLR 306), arXiv 2601.02998** | Uniform finite-sample coverage over each of K sources and any mixture (max-p = union of per-source sets), plus learned joint score. **Not** for an unseen distribution (listed as open). | K labelled i.i.d. sources; test from one of them. | K = 2 to 6. | Yes as a "robust borrowing" baseline: union over source-tower sets. Expect it to be wasteful (it covers the worst source tower). | full (partial) |
| **Duchi, Gupta, Jiang, Sur, "Predictive Inference in Multi-environment Scenarios", arXiv 2403.16336 (v2 Nov 2024; venue not confirmed)** | Split-conformal / jackknife coverage across environments under hierarchical sampling; a "resizing" step using limited test-environment information to shrink sets; limits on conditional coverage. | Hierarchical; details not verified. | Neurochemical sensing, species classification. | Probably yes for an ICML reviewer (closest "multi-environment + a little test-environment info"). **Read the full paper before G2 protocol.** | abstract only |
| Liu, Levis, Normand, Han, "Multi-Source Conformal Inference Under Distribution Shift", ICML 2024, arXiv 2405.09331 | Target site with **no** outcomes; covariate shift + heterogeneous conditionals. | Assumptions on shared conditionals. | Medical. | Cite; not our regime (we have labelled local sweeps). | abstract |
| Multi-source weighted CP, arXiv 2405.06479 | Merge per-source weighted sets or joint reweighting. | Covariate shift. | — | Cite. | abstract |
| Bersson & Hoff, "Optimal Conformal Prediction for Small Areas" (FAB-CP), arXiv 2204.08122 (journal unverified) | Area-level frequentist coverage regardless of working model; indirect (borrowed) information enters only through the conformity score (posterior predictive density); volume-optimal if model correct. | Within-area exchangeability. | EPA radon (many counties). | **Yes conceptually**: it is the empirical-Bayes / shrinkage answer that stays valid. For our discrete rank score the analogue is "use source towers to order beams / build the score, calibrate locally". | abstract |
| Snell & Griffiths, "Conformal Prediction as Bayesian Quadrature", arXiv 2502.13228 (ICML 2025 per memory, unverified) | Posterior over expected loss from a small calibration set; prior can encode outside knowledge; high-probability (PAC-like) threshold choice. | Calibration matches deployment. | — | Yes if we propose a prior-from-towers method: this is the natural "informative prior" competitor. | abstract |
| Empirical Bayes conformal for VLMs, arXiv 2605.23189 | EB stabilises nonconformity scores. | — | — | Cite only. | search summary |

## 2. Training-conditional / PAC conformal and risk control

| Work | Guarantee | Notes for us | Read |
|---|---|---|---|
| **Vovk, "Conditional validity of inductive conformal predictors", ACML 2012 (PMLR 25) / Machine Learning 92 (2013), arXiv 1209.2673** | Split CP is automatically training-conditional: (ε, δ) via binomial / Hoeffding bounds (Props 2a, 2b). | This is the rule Shafiei et al. use, and our "local PAC" baseline. | abstract + citing summary |
| **Bian & Barber, "Training-conditional coverage for distribution-free predictive inference", EJS 17(2), 2023, arXiv 2205.03647** | Split CP has it; jackknife+ / full CP cannot be guaranteed without extra assumptions. Follow-ups: stability restores it (arXiv 2311.04295; 2404.13731). | **Important for us:** Deng et al. (LOO-CVCP) and meta-XB are CV-type, so a "per-site" claim cannot rest on them without stability arguments. | abstract |
| Kivaranovic et al. (PAC regression intervals) | PAC-type intervals. | Not verified this session. | memory |
| **Bates, Angelopoulos, Lei, Malik, Jordan, "Distribution-Free, Risk-Controlling Prediction Sets" (RCPS), arXiv 2101.02703 (J. ACM 2021 per memory, not verified)** | (γ, δ)-RCPS: w.p. ≥ 1-δ, risk ≤ γ, monotone 1-D parameter, UCB calibration. | Our miss rate is a monotone 0/1 loss in list length, so RCPS with binomial UCB = Vovk PAC rule. Baseline in the PAC column. | abstract |
| **Angelopoulos, Bates, Candès, Jordan, Lei, "Learn then Test", arXiv 2110.01052 (Ann. Appl. Stat. per memory, unverified)** | Multiple-testing calibration of multi-dim / non-monotone parameters with finite-sample risk control. | The right tool if we tune (list length, search parameters) jointly, or select which towers to borrow from with a valid guarantee. G1-a showed picking settings on the calibration sweeps broke validity; LTT is the principled fix. | abstract |
| Angelopoulos et al., Conformal Risk Control (ICLR 2024) | Marginal expected-loss control. | Base method of SCAN-BEST. | memory |
| Cohen, Park, Simeone, Shamai, cross-validation CRC, arXiv 2401.11974 | CV-based CRC for scarce data. | Data-reuse baseline for the 9-sweep regime; marginal only. | search summary (earlier) |
| Gibbs, Cherian, Candès, "Conformal prediction with conditional guarantees" (JRSSB 2025 per memory) | Exact coverage over a class of (overlapping) groups / covariate shifts. | Baseline for "per-distance-group" lists (Week 11) and for site-indexed groups if sites are pooled. | memory |
| Zecchin & Simeone, "Localized Adaptive Risk Control" (L-ARC), NeurIPS 2024, arXiv 2405.07976 | Online, RKHS-localized long-term risk; beam-selection experiment shows ARC uneven across areas, L-ARC more uniform. | Online baseline if we stream sweeps at the new tower. Simulated. | abstract |
| Tibshirani et al. 2019 weighted CP; group-weighted CP (arXiv 2401.17452) | Valid under covariate shift with known ratios; weight-estimation error breaks coverage. | Already shown failing on measured data (Week 7, L2 reweighting 19.4%). | search summary |

## 3. Conformal / uncertainty-aware beam selection and beam management (2022-2026)

| Work | What / guarantee | Shift / sites | Data | Baseline? | Read |
|---|---|---|---|---|---|
| **Deng, Li, Xu, Li, "Few-Shot Beam Selection for Embodied AI via In-Context Learning and Conformal Prediction", ISIT 2026 Workshop, arXiv 2611.07306** | ICL transformer + **LOO cross-validation CP** (min-score aggregation), marginal coverage of the **optimal** beam (not near-best). No risk control, no training-conditional result, no analysis of ICL error on validity. | New "task" (a0, b0, θ, σ) with **n = 19** demonstrations; 120/40/40 meta-train/val/test tasks. | SIMULATED QuaDRiGa, 28 GHz, 128-beam DFT, 100 m x 100 m. Reports only relative set-size gains (ICL+CVCP 11.4% smaller than ICL+SCP at 90%). Internal inconsistencies (0.90 vs 0.91; 11.42% vs 11.50%). | **Yes**; at least ICL+SCP / ICL+CVCP style (LOO-CV CP on our ranker) must be run. Full ICL transformer optional. | full (HTML) |
| **Shafiei, Zhou, Zeng, arXiv 2612.30613 (Dec 2026)** | See headline 1. Same score; marginal + PAC (Vovk binomial); shared (not per-user) subset; greedy ranking. | One BS, no shift. | SIMULATED DeepMIMO O1_28. | **Yes** (its PAC rule; and its shared-subset idea vs our position-conditional list). | full (HTML) |
| **SCAN-BEST, Deng, Shi, Li, Simeone, IEEE TCCN 2026, arXiv 2503.13801** | CRC on uncertainty-adjusted score; ε-suboptimal beam set; weighted CRC for covariate shift (LoS fraction change). | Same room, not a new site. | SIMULATED Remcom, 73 GHz. | Yes (already ours, Week 7). | full (earlier) |
| Su, Zhu, Simeone, Fischione, "Post-Hoc CP for Reliable Wireless Communications", arXiv 2609.26625 | Fix set size, estimate miscoverage (BCP, ST-BCP, δ-PAC). Location-based beam selection is the running example. | Not discussed. | SIMULATED DeepMIMO. | Optional (a "report the miss rate of a fixed list" alternative). | HTML partial (earlier) |
| Yoo, Park, Popovski, Kang, Simeone, ML-WCP, arXiv 2501.14566 | Meta-learned context-to-likelihood-ratio; zero-shot weighted CP in a new context. | Context shift, no local labels. | Mostly simulated. | Yes as "zero-shot borrowed" baseline if feasible; else argue via weighted-CP failure. | HTML (earlier) |
| Simeone, Park, Zecchin, "Conformal Calibration: Ensuring the Reliability of Black-Box AI in Wireless Systems", arXiv 2504.09310 (tutorial, submitted to a journal) | Review: pre-deployment CP, online monitoring, counterfactual. | — | — | Cite as the wireless CP survey. | abstract |
| Cohen, Park, Simeone, Shamai, "Calibrating AI Models for Wireless Communications via Conformal Prediction", arXiv 2212.07775 (IEEE TMLCN 2023 per memory) | CP / CV-CP for demodulation, modulation classification, channel prediction. | — | Simulated + RadioML. | Cite. | abstract |
| Hiam, Soleymani, Schaefer, "Confidence-Guided Adaptive Beam Selection for Vision-Aided Beam Tracking", arXiv 2610.21880 (Oct 2026, letter) | Temperature scaling + cumulative-probability (τ) adaptive top-K, cap 8. **No formal guarantee**; CP named as future work. | One scenario, no cross-site. | Measured DeepSense **Scenario 8** (a locked site for us; paper read, data not opened). Random 72/8/20 split (not by sequence). | Yes as the "calibrated confidence mass" non-conformal baseline. | full (HTML) |
| Orimogunje et al., "Sensing-Assisted Adaptive Beam Probing with Calibrated Multimodal Priors and Uncertainty-Aware Scheduling", arXiv 2603.24024 | Q-ensemble disagreement, entropy-adaptive probe budget; no formal guarantee. | Train DeepSense 42, 44; test 43. | Measured, 21 beams. | Optional (adaptive probing baseline). | abstract |
| "BeamGuard", arXiv 2608.25433 | Risk-aware multimodal beam forecasting, empirical outage ~0.006; no conformal / formal guarantee found in abstract. | Uses DeepSense 31-34 (College Ave; paper abstract only read, no data). | Measured. | Cite only. | abstract |
| Transition-aware CP for GPS-aided UAV beam tracking (SCP-ETP) | Sequential CP sets, coverage 0.945, size 3.61. | — | DeepSense 23. | Cite; arXiv ID still not found. | search summary (earlier) |
| Morais & Alkhateeb (ICC 2023); Tosi et al. 2503.14287; WAIR-D; TUNE | Beam prediction transfer / fine-tuning to new sites, no guarantees. | New sites. | Real (DeepSense 1-9) / simulated. | Cite (transfer literature). | earlier |

Not found despite searching (as of 2026-12-21): any conformal / risk-controlled beam selection evaluated across **multiple measured sites**; any paper combining a **PAC per-site** guarantee with borrowing from other towers in wireless; any paper on splitting a fixed sweep budget between model adaptation and calibration with a guarantee.

---

## 4. What is already done (do not claim)

1. Split-conformal / CRC beam lists with a near-best (ε dB) target and the "rank of first near-best beam" score (Shafiei 2612.30613; SCAN-BEST uses rate-ratio ε).
2. A PAC / training-conditional list length at one site via binomial order statistics (Shafiei; Vovk; RCPS).
3. Few-shot conformal beam sets at a new environment from ~19 local samples (Deng 2611.07306, simulated).
4. Borrowing from many tasks with task-marginal guarantees (Fisch), per-task validity with borrowed efficiency (meta-XB, FAB-CP), and "most future tasks" PAC (meta-PAC).
5. New-group conformal under hierarchical exchangeability (Dunn; HCP; GHCP) and uniform coverage over known sources (MDCP).
6. Weighted CP and its fragility under estimated weights (Tibshirani; group-weighted CP).
7. Large spread of realised coverage at small n (Beta(n+1-k, k) law; Vovk 2012). Our "SD ~11% at 9 sweeps" is an instance, not a discovery.
8. Training-conditional failure of CV / jackknife+ type methods without stability (Bian & Barber).

## 5. What would still be novel (strict)

Ranked from most to least defensible.

**N1 (empirical, strong, ours).** First multi-site **measured** evaluation of conformal / PAC beam lists under site shift, showing borrowed calibration fails in both directions (unsafe up to ~24-26% miss or wasteful) and that the hierarchical / meta methods (GHCP, meta-PAC, MDCP) are trivial or wasteful at realistic tower counts. Nothing found contradicts this. Strength depends on more than one locked confirmation site.

**N2 (theory + design, moderately novel if done cleanly).** A **(K, n) feasibility / sample-complexity characterisation** for a distribution-free per-site (ε, δ) list-length guarantee: local-only needs n ≥ ln δ / ln(1-α) (22 at α = δ = 0.1); tower-only (exchangeable towers) needs K of the same order at the tower level; plus a **hybrid** rule that provably interpolates (e.g. tower-level PAC bound on the shift between the pooled and site quantile, tightened by n local sweeps), with a matching lower bound showing no distribution-free method does better in some regime. The individual bounds are folklore; a **tight hybrid result with a lower bound** is not found in the literature. Risk: an ICML reviewer may call the upper bounds corollaries of Vovk + meta-PAC; the lower bound and the "interpolation" theorem must carry the paper. Realistic target: TWC/TCCN with this as the theory section; ICML only if the hybrid bound is non-trivial and tight.

**N3 (method, novel in combination).** A site-calibration rule that is **valid per site from local data regardless of source towers** (fallback guarantee, like meta-XB / FAB-CP) **and** uses K towers to cut the required n (e.g. towers choose the ranking / score family and a prior over the quantile; local sweeps certify via Vovk/LTT). Novelty is in (i) discrete rank-score setting with a power-aware loss, (ii) a guarantee that degrades gracefully when towers are **not** exchangeable with the target (robust to adversarial / mismatched sources), and (iii) measured validation. Without (ii) it is close to FAB-CP / meta-XB and will be seen as incremental.

**N4 (wireless-specific, novel).** Optimal **split of a fixed sweep budget** between adapting the ranker / lookup and calibrating, with a guarantee (data must not be reused, per G1-a). Not found in the literature. Could be framed via LTT or cross-fitting with a stability argument.

**N5 (weak).** Guarded adaptive search with a calibrated stop rule and a per-site guarantee. Related: hierarchical search, Shafiei shared subset, Deng. Week 13 showed no readings saving over model-free search on measured data; only claim it if the local-lookup result (51% saving, SIMULATED, one city) holds across many simulated towers and the measured dev sites.

**Not novel / avoid as headline:** new score; marginal guarantee at the new site; "small n gives high variance"; weighted-CP failure in general (only the measured-site evidence is new); map-model generalisation (G1-a NO-GO).

## 6. Baselines a TWC / TCCN / ICML reviewer will demand

Must-have (all methods use the same ranker unless stated):
1. **Local split CP** (marginal) at n local sweeps.
2. **Local PAC** (Vovk binomial / RCPS-UCB), same as Shafiei et al. Theorem 2. Report how often it returns all beams at n = 9, 19.
3. **Pooled / borrowed calibration** from source towers (naive), and **weighted CP / weighted CRC** (Tibshirani; SCAN-BEST).
4. **GHCP** and **HCP** (marginal over towers).
5. **Meta-PAC** (Park et al. 2022), with its (ε, α, δ) knobs reported and the tower-count limit made explicit.
6. **Fisch et al. meta-CP** (quantile predictor from local sweeps + correction from calibration towers).
7. **LOO-CV CP / meta-XB-style** on the local sweeps (the Deng et al. recipe), with the caveat that it is not training-conditional.
8. **MDCP / max-p union** over source towers (robust borrowing).
9. **Oracle**: site-specific list length from all of that site's data (lower bound on list size at target).
10. Non-conformal wireless: fixed top-K, confidence-mass adaptive top-K with temperature scaling (Hiam et al.), hierarchical search, model-free coarse-to-fine search, exhaustive sweep.

Should-have:
11. Bayesian-quadrature CP (Snell & Griffiths) or a Beta-binomial empirical-Bayes prior from towers (the obvious "shrinkage" competitor), to show what the guarantee costs.
12. Conditional-guarantee CP (Gibbs-Cherian-Candès) for group-conditional lists.
13. Online ACI / L-ARC if sweeps arrive sequentially.
14. Deng et al. ICL+CVCP itself, if feasible on 256-beam DeepMIMO towers (optional; their code availability not checked).

Reviewer checks to pre-empt: report the **distribution over sites** of realised miss rate (not only the mean); the fraction of sites above target (that is what a per-site guarantee means); list-size and readings; tower count K and how towers are split into train / calibration (24 simulated towers is right at the meta-PAC limit, see Section 0); site exchangeability is an assumption, so include a non-exchangeable source scenario (other city / other array); everything SIMULATED labelled and never pooled with measured.

## 7. Could not verify / to do before the G2 protocol

- Duchi-Gupta-Jiang-Sur 2403.16336: full text not read; its "resizing with limited test-environment information" may overlap N3. **Read before committing.**
- Exact form of Fisch Prop 4.7 (whether conditional on the test task) needs PDF check.
- Venues marked "per memory": meta-XB journal version, RCPS (J. ACM), LTT (Ann. Appl. Stat.), Snell & Griffiths (ICML 2025), Gibbs et al. (JRSSB), Cohen et al. (TMLCN), Bersson & Hoff journal.
- Kivaranovic et al. PAC intervals: not found this session.
- SCP-ETP UAV paper: arXiv ID still not found.
- Search may have missed very recent (Nov-Dec 2026) preprints; Shafiei et al. appeared 18 Dec 2026, so re-search right before submission.
- Deng et al. code availability not checked.

## Sources

- https://proceedings.mlr.press/v139/fisch21a.html ; https://arxiv.org/abs/2102.08898
- https://arxiv.org/abs/2210.03067
- https://arxiv.org/abs/2207.02440 ; https://papers.nips.cc/paper_files/paper/2022/hash/f7bc3ee2dade037a4d2f9e85f4519370-Abstract-Conference.html
- https://arxiv.org/abs/1809.07441
- https://arxiv.org/abs/2306.06342
- https://arxiv.org/abs/2608.15500
- https://arxiv.org/abs/2601.02998
- https://arxiv.org/abs/2403.16336
- https://arxiv.org/abs/2405.09331 ; https://arxiv.org/abs/2405.06479
- https://arxiv.org/abs/2204.08122
- https://arxiv.org/abs/2502.13228
- https://arxiv.org/abs/1209.2673 ; https://arxiv.org/abs/2205.03647 ; https://arxiv.org/abs/2311.04295
- https://arxiv.org/abs/2101.02703 ; https://arxiv.org/abs/2110.01052
- https://arxiv.org/abs/2405.07976
- https://arxiv.org/abs/2611.07306
- https://arxiv.org/abs/2612.30613
- https://arxiv.org/abs/2503.13801
- https://arxiv.org/abs/2609.26625 ; https://arxiv.org/abs/2501.14566 ; https://arxiv.org/abs/2504.09310 ; https://arxiv.org/abs/2212.07775
- https://arxiv.org/abs/2610.21880 ; https://arxiv.org/abs/2603.24024 ; https://arxiv.org/abs/2608.25433
