# Research plan from 2026-12-19: reviewer-driven route to a top venue

Status: **P0 APPROVED 2026-12-19 (only P0; later phases need separate approval). Deliverable 1 is the IEEE WCL letter (see §8).** Written after Weeks 1–13 and Gates 0/0b, starting from what a reviewer at NeurIPS/ICML or IEEE TWC would demand and working backwards. Nothing in it is a result. Every theory listed is a **candidate**: it must pass a literature check (is it new?) and a feasibility check (is it true, and does it show in data?) before it becomes a claim.

---

## 0. Lessons from Weeks 1–13 (process changes)

| Mistake | Rule from now on |
|---|---|
| Strong simple baselines (coarse search) tested only in Week 12 | **Baselines first.** Every new question starts with the strongest simple and naive methods. |
| Data sufficiency (how many independent sites?) never planned | **Data audit before method work.** Count independent sites first; the venue follows from that count. |
| Simulation planned before its realism was checked | **Feasibility before investment.** A cheap check gates every expensive step. |
| Week-by-week reaction, no end-to-end claim | **Claim-first.** Each phase states the paper sentence it could support, and what would kill it. |
| Novelty assumed, not checked | **Literature gate.** A candidate theory is dropped or reframed if prior work already has it. |

The standing rules (CLAUDE.md) are unchanged: locked sites, sites not scenarios, sequence splits, protocol before results, simulated always labelled, failures reported.

---

## 1. Where we really stand (reviewer view)

**Assets a reviewer will credit:**
- **A1.** Real measured multi-site data. The closest competitors (SCAN-BEST, TCCN 2026; few-shot ICL conformal, ISIT-W 2026; Tosi et al.) are simulation-only.
- **A2.** A solid negative result on real data: calibration or tuning borrowed from other sites fails at a new site.
  - Lists: up to 26% misses at α = 10%.
  - Searches: 12–22%.
  - The published reweighting fix: 12–20%.
- **A3.** Site-local split conformal with 9 sweeps holds the guarantee everywhere, including a one-shot locked-site test (8.8% misses).
- **A4.** The process: pre-registration, one-shot confirmation, reported failures.

**Weaknesses a reviewer will attack:**
- **W1.** Only 4 independent real towers, 1 of them a locked confirmation.
- **W2.** The method is standard split / normalised conformal: little ML novelty.
- **W3.** No efficiency win: a fixed coarse search is as cheap, because the codebook is 4× oversampled.
- **W4.** No theory beyond textbook validity.
- **W5.** All routes are short and line of sight; one antenna/codebook.
- **W6.** Simulation is not validated (Gates 0 and 0b failed).
- **W7.** Monte Carlo uncertainty is optimistic: splits reuse sequences.

**A top-venue paper needs:** at least one new, general, provable insight (fixes W2 and W4), evidence across enough independent sites (W1), and a setting where the method matters in practice (W3).

---

## 2. Candidate research directions (theory, claims, findings)

Each direction lists the claim it could support, why it might be new, the first cheap check, and what kills it. **None is assumed true.**

### D1. Few-shot calibration without splitting (jackknife+/CV+ for site deployment)
- **Observation.** We split 15 sweeps into 6 fit + 9 calibrate. Jackknife+ / CV+ (Barber et al. 2021) uses all n for both, at a cost of 1−2α worst case (typically about 1−α). For the `lookup` ranker, leave-one-out is nearly free.
- **Candidate claim.** At small n, leave-one-out calibration gives shorter lists or searches than any split, and lowers the minimum budget.
- **Theory angle.** The expected cutoff of split vs jackknife+ as a function of n under a model-error curve. When does not splitting win?
- **Novelty risk:** high. The method is known; the contribution would be the few-shot deployment analysis.
- **Cheap check (dev data, 1 day):** jackknife+ with `lookup` at n = 15 and n = 25, against 6+9 split.
- **Kill:** no size gain, or validity fails.

### D2. Two-level (site + sample) calibration: how many sites vs how many local sweeps
- **Observation.** Borrowed cutoffs failed with 3 development groups. If sites are exchangeable draws from a site population, a site-level conformal guarantee needs about ⌈1/α⌉ − 1 = 9 source **sites** before any finite cutoff exists (two-layer hierarchical conformal: Dunn, Gupta, Ramdas 2022; Lee, Barber, Willett 2023). Local calibration needs 9 **samples** at the new site.
- **Candidate claim / theorem.** A hybrid that uses K source sites and n target samples, with a guarantee over a random new site, can interpolate between the two. The open question is the feasible region of (K, n) and the set-size trade-off.
- **Candidate finding.** "Borrowed calibration failed because 3–4 sites cannot support a site-level guarantee at α = 10%." This explains W2's failures in principle, not just empirically.
- **Novelty risk:** medium. Hierarchical conformal exists; the few-shot hybrid and its (K, n) frontier may not. Needs a literature check.
- **Data need:** many sites. Real data gives K ≤ about 7. Simulated OSM sites can test the theorem (labelled; realism not needed, because the theorem concerns exchangeable sites).
- **Kill:** prior work has the hybrid result, or the hybrid gives no gain over local-only at realistic K.

### D3. Online calibration with sparse full-sweep probes (deployment over time)
- **Observation.** A deployed tower serves cars for months. After measuring k beams it does **not** learn whether it missed, because the true best beam was unmeasured. Misses are censored, so it sees bandit-type feedback. An occasional full sweep (a probe) reveals the truth.
- **Candidate claim / theorem.** An adaptive conformal update (Gibbs and Candès 2021 ACI style) driven only by probes, sent with probability p, keeps the long-run miss rate ≤ α + O(1/(γ·p·T)) **under arbitrary drift**, with no exchangeability: day/night, traffic and season changes. Set size and probe cost trade off through p.
- **Why it matters.** It removes the exchangeability assumption entirely. It addresses "deployment" literally, and it links to the RL/bandit literature the user asked about.
- **Novelty risk:** medium. Online conformal under partial or bandit feedback has recent work; probe-based beam deployment may be new. Needs a literature check.
- **Cheap check:** DeepSense sequences carry an index. Check whether it gives a real time order (day/night scenarios exist: 1 vs 2, 3 vs 4). Replay a site in time order with probes.
- **Kill:** prior work covers it exactly, or no usable time order.

### D4. The cost of a guarantee: a lower bound on readings
- **Observation.** Week 12/13: with ρ-times oversampling and G good beams per request, a coarse grid already hits a good beam with high probability.
- **Candidate theorem.** For any search that guarantees miss ≤ α, the expected readings are bounded below by a quantity set by the posterior spread of the best-beam direction and the codebook overlap. Calibrated search is within a constant factor of that bound; fixed coarse search is optimal only when the posterior is flat.
- **Candidate finding.** It predicts *when* learning plus calibration pays (narrow beams, confident ranker) and when it does not (DeepSense). This turns W3 from an embarrassment into a characterised result.
- **Novelty risk:** unknown; needs a literature check (beam search complexity and hierarchical codebook bounds exist).
- **Check:** synthetic and simulated codebooks at 64, 128 and 256 beams (labelled simulated), plus DeepSense as the oversampled corner.
- **Kill:** the bound is loose or known.

### D5. Label-free help, and its limit
- **Candidate theorem (impossibility).** Under concept shift (P(best beam | position) changes between sites), no calibration that uses unlabelled target positions only can guarantee coverage. A quantitative bound gives the worst-case miss in terms of conditional shift. Reweighting (Tibshirani 2019; SCAN-BEST) is a special case.
- **Candidate positive use.** Unlabelled target positions choose **where** to take the fitting sweeps (coverage design). Calibration sweeps stay random, so validity is kept.
- **Novelty risk:** the impossibility is close to known domain-adaptation results (Ben-David et al. 2010). Its value is as an explanation of SCAN-BEST's real-data failure. Sweep placement may be new for this problem.
- **Check:** coverage-designed vs random fit sweeps on dev data.

### D6. Beyond wireless (needed for NeurIPS/ICML)
- If D1, D2 or D3 yields a general theorem, the ML venues require evidence beyond one domain.
- Natural match: **WILDS** benchmarks with site shift, for example iWildCam (new camera trap site) and possibly FMoW or PovertyMap (new region). Same question: few labelled samples at a new site, many source sites.
- **Check:** licence and download size; a small pilot.

### D7. Big model training: a stronger ranker (the "foundation" model)
- **Role.** Every guarantee in D1–D5 wraps around a ranker; the guarantee holds for any ranker, but a better one gives shorter lists and fewer readings (W3). This is where large-scale training enters.
- **Options, from cheapest to most expensive:**
  - (a) A larger position model pretrained on all source towers.
  - (b) A multimodal model: GPS plus camera and/or LiDAR (DeepSense records them; College Ave too).
  - (c) A map-conditioned model pretrained on many **labelled simulated** OSM sites, then fine-tuned and **evaluated only on real** towers. Simulated pretraining is allowed as long as no realism claim is made; real data judges it.
  - (d) Self-supervised pretraining on unlabelled camera/LiDAR frames.
- **Gate first (P0 headroom check).** Replace the ranker by an oracle and by noisy oracles. If even a near-perfect ranker shortens lists or searches by less than about 20% over `lookup`, big training cannot pay on this hardware, and D7 is dropped or moved to the narrow-beam simulated regime (D4).
- **If the gate passes:**
  - P1: pilot (a) vs (b) on development towers, in the deploy-at-a-new-tower setup, with the conformal layer on top.
  - P3: full training of the winner, then confirmation on locked College Ave.
- **Kill:** no gain over `lookup` + calibration at the new tower (as Week 2 found for the small network).

---

## 3. Data plan (W1, W5, W6)

| Source | Independent towers | Status | Action |
|---|---|---|---|
| DeepSense 1–9 | 4 (A, B, E, {8,9}); 5 and 6 doubtful | have | — |
| DeepSense 32–34 College Ave (testbed 5) | 1–3 (audit: same tower?) | user downloading | Location audit, positions only (`Week9/audit.py`) |
| DeepSense 31 McAllister, 35 Rural Rd | 0–2 (may share towers with 1/2, 8/9, 3/4) | not downloaded | Audit before use |
| Other DeepSense scenarios (camera/LiDAR/radar scenarios; drones; indoor) | unknown | partly checked | Full scenario-list audit: 64-beam sweep + position + outdoor |
| Other public measured mmWave datasets | unknown | earlier search found none | Wider search (IEEE DataPort, NIST, university testbeds) |
| Simulated OSM sites (Sionna; Tempe, Kathmandu, other cities) | hundreds | pipeline exists | **Labelled**; for D2 (many exchangeable sites) and D4 (narrow beams) only |
| WILDS (non-wireless) | many sites | not downloaded | Only if D6 is pursued |

**Data gate G-DATA:**
- ≥ 6 independent real towers → TWC with real multi-site evaluation is credible.
- < 6 → real data is the confirmation layer only; breadth must come from the theory and labelled simulation, and the paper says so.

**Unseen data discipline:** at least one real tower stays locked for the final one-shot confirmation of the final method. College Ave is the default.

---

## 4. Baselines (fixed before any new method work)

1. Model-free coarse searches (all strides and radii).
2. Hierarchical codebook search.
3. Exhaustive sweep.
4. Ranker top-k tuned on source sites.
5. Split conformal (fixed length).
6. Normalised conformal (ours, Weeks 6–8).
7. APS and RAPS.
8. Jackknife+ / CV+.
9. Weighted conformal / SCAN-BEST-style reweighting.
10. Mondrian conformal (per group).
11. ACI and online conformal (for D3).
12. A bandit beam-selection baseline (UCB/Thompson) for D3.
13. Few-shot fine-tuning without calibration.

Each new direction is compared against all relevant baselines, with paired differences and sequence-level bootstrap intervals (fixes W7).

---

## 5. Phases, gates and timeline (dates approximate)

| Phase | Weeks | Work | Gate (go / reframe / kill) |
|---|---|---|---|
| **P0. Audit** | 1 | (a) Literature check for D1–D5, written into `docs/LITERATURE.md` with verified sources. (b) Data audit (§3). (c) DeepSense time order check (D3). (d) Headroom check: oracle ranker vs ours. | Keep only directions that are new **and** feasible; G-DATA decided |
| **P1. Feasibility pilots** | 2–3 | One small pre-registered pilot per surviving direction on dev sites, plus synthetic data for the theory. Baselines first. | Each direction: effect size and novelty, or drop |
| **P2. Theory** | 3–7 | Proofs for the surviving 1–2 directions. Synthetic experiments that match the theorems' predictions. Internal adversarial proof review. | Theorem proved and non-trivial, or reframe as an empirical study |
| **P3. Scale-up** | 6–9 | Big model training (D7) if its gate passed. Real leave-one-tower-out on all audited towers. Labelled simulation (D2 many sites, D4 narrow beams). WILDS if D6. | Results consistent with theory on real data |
| **P4. Confirmation** | 10 | Freeze the method and code; one-shot run on locked real towers (College Ave). | Pre-registered criteria |
| **P5. Writing and mock review** | 11–14 | Full paper. Three mock reviews (ML theory, wireless systems, statistics), then revision. | Mock scores ≥ accept threshold, or retarget |

**Venue mapping (decided at the P2 gate, not now):**
- **NeurIPS/ICML.** Needs a general theorem (D2 or D3 most likely) plus a non-wireless domain (D6). The NeurIPS 2027 deadline is about mid-May 2027 (verify); it fits a 14–20 week plan. ICML 2027 (about late January 2027) is too soon.
- **IEEE TWC.** Needs theory (D2/D3/D4) plus ≥ 6 real towers or strong labelled simulation for breadth.
- **Fallback, IEEE WCL letter.** A2 + A3 on all real towers. Always available, and costs about 2 weeks of writing at any point.

---

## 6. Reviewer threat list (each must have an answer in the paper)

| Likely question | Planned answer |
|---|---|
| "Only a few sites." | Real towers counted and audited; theory says what K and n are needed; labelled many-site simulation for the theorem. |
| "Standard conformal; where is the novelty?" | D2/D3 theorem; D4 bound. |
| "Why not just sweep coarsely?" | D4 characterises when learning pays; real data is the oversampled corner. |
| "Why not RL/bandits?" | D3 compares and explains censored feedback. |
| "Why not use unlabelled data?" | D5 impossibility plus sweep placement. |
| "Simulation unrealistic." | Gates reported; simulation used only where the theory does not need realism. |
| "Exchangeability unrealistic over time." | D3 online guarantee under drift. |
| "Error bars optimistic." | Sequence-level bootstrap; independent-site counts. |
| "Hardware specific." | Testbed 1 vs 5 (College Ave); simulated 64/128/256 codebooks. |
| "Reproducibility." | Code, frozen commits, protocols, seeds. |

---

## 7. Immediate next actions (P0, week 1), on approval

1. **Literature check for D1–D5** with verified sources only: hierarchical/multi-environment conformal, few-shot conformal, online conformal under partial or bandit feedback, beam-search complexity bounds, domain-adaptation impossibility.
2. **Data audit:** full DeepSense scenario list (any other outdoor 64-beam + position scenarios?); the College Ave location audit when files arrive; wider search for measured datasets.
3. **Time-order check** on DeepSense sequences (needed for D3).
4. **Headroom check (gate for D7, big model training):** oracle and near-oracle ranker vs ours. How much can a better model gain?
5. **P0 report** with a go/drop decision per direction, then pilot protocols for the survivors.

---

## 8. Revision 2026-12-19 (user direction): letter first, theory gated

**Order of deliverables.**
1. **Deliverable 1, IEEE WCL letter (weeks 1–3).** Thesis: *on real 60 GHz multi-site data, borrowed and feature-reweighted conformal calibration fail for both beam lists (12–26%) and beam searches (12–22%); local 9-sweep calibration restores validity, exposes a small-sample infinite-cutoff hazard, and reveals when fixed coarse search already dominates on oversampled codebooks.* Confirmed once on locked College Ave before submission. Every figure must be explainable on a whiteboard.
2. **Only after the letter is submitted:** a short P1–P2 gate on D4 (reading-complexity bound), or OCPQ applied to beams.
   - TCCN/TWC if: D4 gives a clean, non-trivial theorem + labelled narrow-beam simulation + ≥ 6 real towers.
   - NeurIPS/ICML only if a general statistical theorem emerges on its own.

**P0 tasks (approved):**
- **(a) Read in full and map overlaps** in `docs/LITERATURE.md` before any D2/D3 proof work. All four were verified to exist (arXiv API, 2026-12-19):
  - OCPQ: Skalse, Pona, Simeone, Paoletti, "Online Conformal Prediction Beyond Feedback," arXiv 2608.07139. Predict-or-query each round; label-efficient; coverage β − O(T^-1/3). **Overlaps D3 directly.**
  - GHCP: Mallick, Tchetgen Tchetgen, Dobriban, Lee, "Generalized Hierarchical Conformal Prediction," arXiv 2608.15500. Hierarchical conformal when the test group already has a few observations. **Overlaps D2 directly.**
  - Ge, Bastani, Bastani, "Stochastic Online Conformal Prediction with Semi-Bandit Feedback," ICML 2025 (arXiv 2405.13268).
  - Yang, Kim, Park, "Online Conformal Prediction with Adversarial Semi-bandit Feedback via Regret Minimization," arXiv 2604.17984 (ICLR 2026).
- **(b) Data audits:**
  - DeepSense 31–35 / College Ave tower count (`Week9/audit.py`, when files arrive);
  - scenario 3 residual GPS lag: the stated 12.2 m bidirectional figure is **not in our records**, so measure it (cross-correlate position-implied bearing with best-beam index over time shifts);
  - noise-floor-subtracted loss sensitivity (`Sim/noise_floor_fit.py`).
- **(c) Fix W7:** sequence-level bootstrap intervals for all headline numbers.
- **Headroom gate (D7) extended:** include an SNR/noise-floor check, the GPS-lag check, and tighter tolerances (0.2 dB and exact best) next to 1 dB.

**Consequence for D2/D3:** GHCP and OCPQ cover the core of D2 and D3. Any remaining novelty must come from the beam-specific structure:
- a full sweep both *serves* the request and *reveals* the label (OCPQ's query does not serve);
- misses are never observed after a partial sweep (weaker than semi-bandit feedback);
- concept shift across towers.

No proofs start until this mapping is written.


---

## 9. Plan after P0 (2026-12-19)

### Weaknesses now (reviewer view, after P0)
| # | Weakness | Severity | Fix in plan |
|---|---|---|---|
| W1 | 4 real towers; 1 locked confirmation used | Fatal for a journal, major for the letter | College Ave one-shot (L4); 31/35 audit |
| W2 | Method is standard conformal; GHCP already targets the same setting | Major | Letter claims a measured finding, not a new method; GHCP as a baseline |
| W3 | No efficiency win (coarse search as cheap) | Major | Stated as a finding (oversampled codebook); D4 later |
| W4 | Borrowed-cutoff failure appears in 1 of 3 development groups | Major | Wording "unreliable in both directions"; locked 8/9 and College Ave as independent evidence |
| W5 | Group E local miss slightly above 10% (CI 10.1–12.7%) | Moderate | Show it; explain finite-sample variation; College Ave tests it again |
| W6 | Scenario 3 GPS misaligned about 6.5 m | Moderate | Report; show conclusions survive correction |
| W7 | Short, line-of-sight routes; one hardware type | Moderate | College Ave is testbed 5 (different hardware); state the limit |
| W8 | Simulation not validated | Minor for the letter (not used) | Gates reported in one sentence |

### When training is needed
- **Small ranker training** (the `transfer` network: pretrain on source towers, fine-tune the last layer on 6 local sweeps) is part of every run. It is needed again in L2 (all baselines on all development towers) and in **L4, the final training**: pretrain on all 5 development scenarios, freeze, deploy once at College Ave.
- **Big model training** (multimodal, maps, large networks) is **not needed for the letter**. The D7 gate failed on 64-beam data. It returns only in the journal route (J2), if D4 shows a narrow-beam regime where a better ranker pays, or if new data with narrower beams appears.

### Deliverable 1: IEEE WCL letter
| Step | Week | Work | Done when |
|---|---|---|---|
| L1 | 1 | Protocol for the letter's final development runs. Add GHCP (adapted to rank scores) next to local, borrowed, reweighted (SCAN-BEST-style), APS/RAPS and coarse search. Sequence bootstrap CIs. Scenario 3 lag-corrected sensitivity. | Protocol committed before code |
| L2 | 1–2 | Run on development towers (lookup + transfer; includes ranker training) | Report written |
| L3 | 2 | College Ave location audit (positions only) → locked confirmation protocol with frozen code | Protocol approved by user |
| L4 | 2–3 | **Final training** on all development data, then one-shot run at College Ave | Pass/fail per pre-set criteria |
| L5 | 3 | Write the 4–5 page letter; every figure explainable on a whiteboard; three mock reviews | Mock reviews addressed |
| L6 | 3–4 | References re-checked, authors, code release, submit | Submitted |

Blocker: College Ave files (user download). L1–L2 proceed without them.

### Deliverable 2 (only after submission): journal gate on D4
| Step | Work | Gate |
|---|---|---|
| J1 | Literature check and proof attempt: lower bound on readings for any guaranteed search (codebook overlap, ranker uncertainty) | Bound new and non-trivial? |
| J2 | Labelled narrow-beam simulation (128/256 beams) to show where calibrated search and a stronger ranker (big training) pay | Effect ≥ 20% fewer readings |
| J3 | ≥ 6 real towers (DeepSense 31–35 audit) | Count met |
| J4 | TCCN/TWC paper if J1–J3 pass; otherwise stop at the letter | — |
