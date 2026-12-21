# G2 scoping: reviewer view (Area Chair, ICML / Associate Editor, IEEE TWC)

Written 2026-12-21. Reads: Week4–Week13 REPORT.md (no Week9 report exists), P0/REPORT.md, Letter/L2_REPORT.md, Paper2/G0/REPORT.md and d4p_check.txt, Paper2/G1/REPORT.md, docs/PAPER2_PLAN.md, docs/DECISIONS.md (D1–D31), paper/REVIEW.md, docs/LITERATURE.md, and the shapes of `Sim/out/deepmimo/*/g1_bs*_beams.npz`. No locked data opened (DeepSense 5, 6, 8, 9; College Ave 32–34). Nothing downloaded, nothing committed, no existing file modified.

Labels: MEASURED = DeepSense; SIMULATED = DeepMIMO v4 (Remcom, 28 GHz) or synthetic.

---

## 0. What is being judged

The candidate paper is **"site calibration"**. At a new tower we have K source towers and n local full sweeps. The aim is a beam list or search that is valid, efficient and ideally valid **per site** (training-conditional), not only on average over calibration draws.

**Plain verdict on the evidence as it stands.** This paper has **no result yet**. Everything in the repo is motivation:

| Finding | Source | Status |
|---|---|---|
| Local split-conformal calibration with n = 9 is valid on average | W5, L2, W8 | MEASURED |
| Borrowed cutoffs are unreliable in both directions: up to 23.9% / 26% misses (B, transfer), 4.3% at E (over-cover) | L2, W5, P0 | MEASURED |
| SCAN-BEST-style reweighting is unsafe: 12.3–19.4% | L2 | MEASURED |
| GHCP is trivial at K = 2: 64 beams for 100% of requests | L2 | MEASURED |
| Per-split spread is large at n = 9: SD 11.3%, range 0–44.7%, 43% of splits above 10% | L2, tower E | MEASURED |
| Lookup on 19 local sweeps plus guided search saves 51% of readings at Columbus | G1 | SIMULATED |
| The same saves only 22% at San Francisco A, with 11.4% miss | G1 | SIMULATED |

These facts make a good **problem statement**. The method, the theorem and the confirmation all still need to be done.

Today's evidence supports a WCL letter. The internal review rated that at 5.5/10 before L2, and about 6–6.5 after L2. It supports neither a TCCN/TWC paper nor an ICML paper.

---

## 1. Numbers a reviewer will compute in the first ten minutes

These follow from order statistics. Each sets a hard limit the paper must state and design around.

1. **Marginal validity from local data only** needs n ≥ ⌈1/α⌉ − 1 = 9 at α = 0.1. With n = 9 the cutoff is the largest score. That is why lists are 30–40 of 64 beams (W5).
2. **Per-site (training-conditional, PAC) validity from local data only.** Take the cutoff at the largest of n scores. Then P(true miss > α) = (1 − α)^n.
   - At α = δ = 0.1 this needs **n ≥ 22** (0.9^22 = 0.098).
   - At δ = 0.05 it needs **n ≥ 29**.
   - Even then, the cutoff is still the largest score, so the lists are long.
   - So with n = 9, local data alone **cannot** give any per-site guarantee. The observed SD of 11.3% matches Beta(1, 9) (SD 9%), as L2 notes.
3. **Site-level borrowing.** Treat towers as exchangeable units, as GHCP and hierarchical conformal do.
   - To certify a site-level quantile at level δ you need about **K ≥ 1/δ − 1 = 9 exchangeable source sites**.
   - L2 says "≈ 1/α ≈ 10 towers" for the marginal version.
4. **Effective K in the simulated pool is not 24.** The pool has 8 DeepMIMO cities × 3 towers.
   - Towers in one city share a layout, a simulator configuration and an array.
   - A city-clustered analysis has **8 units**. Leave-one-city-out has 7 sources, which is below the 9 above.
   - The pool is also one simulator, at one frequency, in US cities only.
   - 6 of the 8 cities were G1 training cities and 2 were G1 validation cities. None is a clean test city for anything tuned in G1, such as score capping, fallback switches or search structure.
5. **The measured pool has 3 development towers (A, B, E) plus one used locked tower (8/9).** You cannot estimate a distribution of per-site miss rates from 4 towers. Any claim about the fraction of sites meeting α + 3% is simulation-only unless College Ave or other new measured towers are added.

The core trade-off is therefore already visible:

- local-only per-site validity needs about 22 sweeps;
- borrowing needs about 10 exchangeable sites;
- the setting has n = 9 sweeps and K = 2 (measured) or 7 city clusters (simulated).

Whatever the method is, it must state the extra **assumption** that links the sites and lets it beat these limits. It must also show what happens when that assumption fails. Borrowed calibration already fails on measured data in both directions.

---

## 2. Weaknesses for an IEEE TWC / TCCN journal paper

Format of each entry: weakness → minimum fix → cost on an M1 with 8 GB → whether new unseen data is needed.

### Fatal (reject as is)

**J-F1. Novelty against GHCP and the meta-learned / few-shot conformal line.**
- The question "combine K reference groups with n local samples for a new group" is GHCP's stated problem (Mallick et al., arXiv 2608.15500).
- Closely related work, which a TCCN reviewer from the Simeone group will name:
  - Fisch, Schuster, Jaakkola, Barzilay, "Few-shot conformal prediction with auxiliary tasks" (ICML 2021);
  - Park, Cohen, Simeone, meta-learned cross-validation-based CP (meta-XB);
  - Dunn, Wasserman, Ramdas, two-layer hierarchical CP;
  - Lee, Barber, Willett, hierarchical-data CP;
  - Deng et al., arXiv 2611.07306: ICL plus conformal from 19 samples at a new environment, 128 beams. This is the closest wireless paper.
- Some of these I recall from memory and have **not** checked in this repo. `docs/LITERATURE.md` lists only GHCP, Deng and SCAN-BEST of this group.
- A TCCN reviewer from that group will say "this is meta-XB / GHCP applied to beams."

*Minimum fix:*
- A literature map (one table) for these papers plus Barber et al. 2023 (non-exchangeable CP with a coverage-gap term) and Cauchois et al. (f-divergence robust validation).
- An explicit claim of what is new. Defensible candidates:
  - (a) rank-type, power-aware scores, where ties and noise-floor saturation break continuous-score assumptions;
  - (b) the very-small-K regime (K = 2–8) with **concept** shift, where these methods are trivial or invalid, shown on measured data;
  - (c) a per-site (PAC) frontier in (K, n), see J-F3.
- At least 3 of these papers run as baselines (J-M3).

*Cost:* 3–4 days of reading, no compute. *New data:* no.

**J-F2. No efficiency gain on measured data, and a fragile one in simulation.**
- Measured, 64 beams: model-free every-4th search uses 20 readings with 0–0.2% misses. Every conformal list uses 27–38 beams (W12). The calibrated search did not beat source-tuned free search at 0 of 3 towers (W13, D22).
- SIMULATED, 256 beams: the only positive result is lookup-19 guided search. It saves 51% at Columbus but 22% at San Francisco A, where the miss is 11.4%, above α + 2 SE (G1).
- The map model was NO-GO (5–23% saving; direction error 7–40° against the 2–5° needed).
- A TCCN paper titled around "efficient" calibration will be killed by reviewer 2's question: "why not every 4th beam?"

*Minimum fix:* pick one of two framings.
- **(i)** Make the headline **reliability**: per-site validity at fixed n. Report efficiency only as list length against other valid methods, and concede the coarse-search result openly.
- **(ii)** Pre-register an efficiency claim **only** in the 256-beam SIMULATED regime, against the best model-free search, on frozen test towers, for example "≥ 30% fewer readings at ≥ 2/3 of test towers at the same α".

(i) is safer. (ii) can be a secondary result.

*Cost:* (i) none; (ii) about 1 day of compute on the existing npz files, because lookup and guided search are cheap. *New data:* (ii) needs frozen test towers not used in G0/G1 tuning. See J-F4.

**J-F3. "Per-site guarantee" has no method or theorem behind it yet.**
- At n = 9 local-only PAC is impossible (§1.2).
- Every borrowing scheme tried so far is invalid somewhere (L2: borrowed, reweighted) or trivial (GHCP at K = 2).
- A paper that claims "site calibration" without a stated guarantee, even a conditional one, is a methods paper with no method.

*Minimum fix:* one proposition plus one algorithm, with a proof in the appendix.
- **Impossibility.** Assume no link between sites. Then any procedure that is (α, δ)-PAC at every site must output the full codebook unless n ≥ log δ / log(1 − α).
- **Achievability.** Assume sites are exchangeable, or the target's score distribution lies within a TV / Kolmogorov radius ε of a source mixture. A two-stage rule is then (α, δ)-PAC. Example: a site-level conformal step on the K source quantile curves, followed by a local check or refinement with the n sweeps. It must be shown to be non-trivial when K ≥ ~1/δ, or when n ≥ ~22, or for some stated combination.
- A **plot of the (K, n) frontier** with the empirical points (n = 9, 19; K = 2, 7, 23) placed on it.

This is TCCN-level theory, mostly careful order-statistic algebra. It is not ICML-level unless it is tight (see §3).

*Cost:* 1–2 weeks of thinking. Numerical checks take minutes. *New data:* no.

**J-F4. Not enough independent sites to test a per-site claim, and the simulated pool is partly used.**
- The measured pool is 3 development towers plus 1 used locked tower.
- The simulated pool is 24 towers in 8 cities. The cities are clustered, and NY and Phoenix (G0) and all 8 cities (G1 train/val) influenced earlier design choices.
- Per-site claims need a distribution over sites. A per-tower "fraction meeting α + 3%" is then estimated from a handful of clusters.

*Minimum fix:*
- (a) Before running any G2 method, freeze a G2 tower registry and a city-level dev/test split, with a protocol committed first (Rule 5). For example: dev = NY, Phoenix, Chicago (G0-touched cities plus one); test = the other 5 cities, 15 towers. Every method is run leave-one-city-out.
- (b) Grow the number of clusters to at least 10 test clusters. Two routes:
  - more DeepMIMO towers or cities, which needs a user-approved download;
  - Sionna OSM towers from the existing `Sim/` pipeline, which needs no download if OSM tiles are already cached, otherwise approval. This also gives a second simulator family.
- (c) One new measured site: College Ave, run once under a frozen protocol (D16-style).

*Cost:* (a) 1 hour. (b) Sionna at about 10–30 min per tower on the M1 means about 1 day for 20 towers; a DeepMIMO download is minutes plus disk (≈30 MB per city). (c) 1 day after the data is in. *New data:* (b) and (c) **yes**. (c) is the only new **measured** unseen data available, and only the user can supply and unlock it.

### Major (major revision)

**J-M1. Within-site exchangeability and the unit of analysis.**
- In the measured data there is one position per drive and the splits reuse drives. The MC SEs are optimistic, and L2 already switched to a sequence bootstrap.
- The simulated data are **grid points**: 2,101–18,846 per tower. G1 used tile-disjoint splits.
- Calibration "sweeps" drawn from a grid are spatially correlated, which affects per-site validity claims.

*Fix:* define the calibration unit as one point per tile (simulated) or one per drive (measured). Report the per-split miss distribution against the Beta(n + 1 − k, k) reference, with a KS or QQ plot, at every tower. *Cost:* hours. *New data:* no.

**J-M2. The GHCP comparison can be called a strawman.**
- GHCP was run only at K = 2, only with lookup, and with "our adaptation to rank scores" (L2 limits).
- Reviewers will ask whether GHCP works when K is large, as its theory says.

*Fix:*
- Run GHCP as faithfully as possible on the 24 SIMULATED towers (city-clustered, K up to 7 clusters or 23 towers). Use a continuous tie-broken score, for example the rank plus U(0, 1), or the dB gap.
- Show where GHCP becomes non-trivial, and compare with ours.
- If GHCP matches ours at K ≥ 10, say so. The contribution then becomes the small-K and measured regime.

*Cost:* half a day. *New data:* only for the test split (J-F4).

**J-M3. Missing baselines.**
- Present already: local split CP, borrowed, reweighted, Mondrian (W11), APS/RAPS (W12), GHCP.
- Missing:
  - (1) local PAC / training-conditional CP (Vovk 2012; Bian and Barber 2023);
  - (2) a Fisch-style meta-learned quantile, or meta-XB;
  - (3) empirical-Bayes / beta-binomial shrinkage of the cutoff toward the source pool, which is the obvious engineer's baseline;
  - (4) a robust margin: borrowed cutoff at α − ε with ε from a TV bound (Barber et al. 2023; Cauchois et al.);
  - (5) Deng et al. 2611.07306 (ICL plus CV conformal), at least in simplified form;
  - (6) every-4th / best model-free search, kept in every table.

*Fix:* implement (1)–(4) on the npz pool and on the 3 development towers; (5) in simplified form. *Cost:* 2–3 days of coding, minutes of compute each. *New data:* no.

**J-M4. Selecting how much to borrow on the same local sweeps breaks validity.**
- G1 showed that choosing structure or fallback on the same 19 calibration sweeps let misses slip to 10.8–12.0%.
- Any adaptive borrowing that uses the n local sweeps to decide how much to trust the sources has the same problem.
- W13 had a similar hazard: one bad sweep among 9 made the cutoff infinite, giving 45% full sweeps at A.

*Fix:* either cross-fit (for example a 9 + 10 decision/calibration split, as listed in the G1 protocol), or a finite-menu union bound (pay α/|menu|), or conformal model selection (Yang and Kuchibhotla). Prove that the chosen variant is valid and measure its cost in beams. *Cost:* 2 days. *New data:* no.

**J-M5. Scores across sites depend on the ranker, so cross-site exchangeability is unclear.**
- The score (rank of the first beam within 1 dB) depends on a ranker fitted on 6 local sweeps (lookup) or on source plus fine-tuning (transfer).
- Hierarchical or site-exchangeable borrowing needs the pair (site, ranker procedure) to be exchangeable.
- With the transfer ranker this fails by construction, because sources train the ranker. L2 had to restrict GHCP to lookup for this reason.

*Fix:* state the assumption formally. Use one ranker procedure that is identical at every site (lookup with a fixed n_fit, or a frozen global model plus fixed fine-tuning). Report transfer-ranker results as a robustness row with no guarantee claimed. *Cost:* 1 day. *New data:* no.

**J-M6. Simulation realism and the lack of a second simulator.**
- Gates 0 and 0b failed (D13, D20). Simulation is a stress test only.
- All 24 towers are Remcom / DeepMIMO, 28 GHz, US.
- "Per-site" findings may reflect one simulator's site-to-site variance.

*Fix:* repeat the main table on a second family of 10–20 Sionna towers. Label everything SIMULATED and never pool it with measured data. *Cost:* about 1 day of ray tracing plus a day of analysis. *New data:* new simulated towers, which are unseen by construction.

**J-M7. Group-wise reliability is an open, reported failure.**
- One fixed length misses 13–21% on independent groups (W10).
- Mondrian by distance cuts the worst group to 11–16% but costs about 40 beams (W11).
- A "per-site" paper will be asked about "per-group within a site".

*Fix:* not needed as a contribution. A limits paragraph plus the W10/W11 table is enough. *Cost:* none.

### Minor

- **Uncertainty.** Use a cluster bootstrap over cities and towers in SIMULATED results, and a sequence bootstrap in MEASURED results, everywhere. Hours.
- **α and tolerance sensitivity** for the new method (α ∈ {0.05, 0.1, 0.2}; 1 dB vs 0.2 dB; noise floor). P0 did this for the old claims. Minutes.
- **Ties and the k(x) = ⌊q̂·d(x)⌋ + 1 detail** (W13). State the rule once and keep it consistent.
- **Group E local-miss interval [10.1, 12.7]** (P0, L2). Show it and explain it as marginal-versus-conditional coverage. This is actually a motivating figure for per-site calibration.
- **Scenario 3 GPS lag of 6.5 m** (P0). Report it; the conclusions survive.
- **Records.** PROJECT.md still says "keep 5, 6, 8, 9 locked until the confirmation protocol is finalized" (stale since D17), and the "Next research decision" block is a run-on. A collaborator or reviewer reading the repo will be confused. 15 minutes.
- **Runtime and overhead accounting**, plus a code and data-licence statement (DeepMIMO terms).

---

## 3. Weaknesses for an ICML paper

ICML judges the ML contribution. Beams are only the application.

### Fatal

**I-F1. The conformal theory is largely known.**
- Marginal local validity: standard.
- Site-exchangeable borrowing: GHCP, Dunn–Wasserman–Ramdas, Lee–Barber–Willett.
- Few-shot meta-calibration: Fisch et al. 2021, meta-XB.
- Shift with weights: Tibshirani et al. 2019, Barber et al. 2023.
- PAC: Vovk 2012.
- D4 (a readings lower bound) failed its own kill rule. The bound is 3–8× loose, with guided/B′ = 3.1–7.6 (D28).
- There is currently **no new theorem**.

*Minimum fix:* a **tight minimax characterisation** of training-conditional coverage at a new group, as a function of (K, n, α, δ) and a heterogeneity parameter τ, the between-site spread of the score quantile.
- A lower bound: no method can beat a frontier of the form min{n ≳ log(1/δ)/α, K ≳ 1/δ, or a τ-dependent mix}.
- A matching upper bound by an explicit procedure, with set size controlled by τ.
- The result must be **not** a corollary of GHCP's (1 + Eρ)/K slack.

If it reduces to known algebra, ICML is out; send it to TCCN with the proposition in J-F3.

*Cost:* 3–6 weeks of theory. Risky: the D4 history suggests a 30–40% chance of a tight result. *New data:* no.

**I-F2. One niche application, partly simulated.**
- ICML reviewers expect the method to be general and to have at least two domains.
- *Minimum fix:* add one standard grouped-data benchmark. Examples: ACS PUMS by state (GHCP's own benchmark), or WILDS-type grouped data.
- *Cost:* 1–2 days. *New data:* yes. It is a download, so it needs user approval. It is public, not locked.

### Major

**I-M1. Empirical scale.**
- 24 towers, 8 clusters; ICML wants about 50 or more groups for a "new group" paper.
- Fix: J-F4 (b), plus the non-wireless benchmark, where hundreds of groups are easy.

**I-M2. No learned component to evaluate.**
- If the method is "conformal on top of lookup", the ML contribution is purely statistical. That is fine only with I-F1.
- An optional fix: a meta-learned difficulty or quantile function, extending W6 (which saved 3–7 beams at 2 of 3 towers), with the guarantee preserved.

**I-M3. Pre-registration is a strength, but the many pivots read as forking paths** (TWC → letter → TCCN → NO-GO).
- Fix: one clean frozen protocol for G2, a public commit hash, and dev/test cities fixed before any code.

### Minor

- Notation for ranks and ties.
- The claim of a "guarantee" must say marginal versus PAC everywhere.
- Simulated results must be marked visibly in every figure.

---

## 4. Ranked must-do list (max 8)

| # | Item | Fixes | Cost (M1) | New unseen data? |
|---|---|---|---|---|
| 1 | **Freeze the G2 protocol and tower registry**: city-level dev/test split of the 24 DeepMIMO towers; NY and Phoenix plus one city as dev; leave-one-city-out; calibration unit = one point per tile; hypotheses and kill rules written before code | J-F4a, I-M3 | 1 day | No (uses existing npz) |
| 2 | **Literature map plus positioning** against GHCP, Fisch 2021, meta-XB, Dunn–Wasserman–Ramdas, Lee–Barber–Willett, Barber 2023, Cauchois, Vovk PAC, Deng 2611.07306, SCAN-BEST. Write the one-sentence novelty claim | J-F1, I-F1 | 3–4 days | No |
| 3 | **(K, n) frontier proposition**: impossibility (local-only PAC needs n ≥ 22 at α = δ = 0.1; site-level needs K ≳ 9) plus an achievable two-stage rule under an explicit site-link assumption; selection-aware (cross-fit or union bound) | J-F3, J-M4, (I-F1 if tight) | 1–2 weeks | No |
| 4 | **Baselines on the simulated pool and the 3 dev towers**: local split CP, local PAC, borrowed, reweighted, faithful GHCP (K up to 7 clusters), Fisch / meta quantile, beta-binomial shrinkage, TV-margin borrowing, every-4th / best free search | J-M2, J-M3 | 3 days coding, under 1 h compute | No |
| 5 | **Main experiment (SIMULATED)**: per-tower miss distribution (fraction ≤ α + 3%, PAC violation rate δ̂), list length and readings vs n ∈ {5, 9, 19, 29} and K ∈ {1, 3, 7}, at 64 and 256 beams, cluster bootstrap. Headline = reliability per site at fixed n | J-F2(i), J-F3, J-M1 | about 1 day | Test cities only (frozen in item 1) |
| 6 | **Second simulator family**: 10–20 Sionna OSM towers; repeat the item 5 table; brings test clusters to ≥ 10 | J-F4b, J-M6, I-M1 | about 2 days | Yes, new SIMULATED towers (download only if OSM is not cached, with user approval) |
| 7 | **Measured anchor**: same methods on dev towers A, B, E (development evidence); report W8 8/9 numbers as already obtained, without new methods; **College Ave one-shot** confirmation of the frozen recipe | J-F4c | 1 day after the data arrives | **Yes**: College Ave, supplied and unlocked by the user only |
| 8 | **Secondary efficiency claim at 256 beams (SIMULATED)**, pre-registered against the best model-free search on test towers; otherwise drop efficiency from the headline | J-F2(ii) | half a day | Test towers only |

For ICML only, add: a tight minimax theorem (I-F1), 3–6 weeks and high risk, and a non-wireless grouped benchmark (I-F2), which needs a public download and user approval.

---

## 5. Verdict

**Realistic venue: IEEE TCCN.**
- With must-do items 1–7 it reaches about 6.5–7/10: accept after minor or major revision.
- TWC is realistic only if item 8 gives a clear efficiency win at 256 beams and the proposition in item 3 is clean. I estimate about 4/10 today against about 6/10 then.
- **ICML is not realistic on current evidence.** I put it at 2–3/10 today. It reaches about 5–6/10 (borderline) only with a tight, new minimax result plus a second domain. The chance of that is about 15–25% in a 6–8 week window, given that D4 and D4′ both failed their kill rules.
- A reasonable ML fallback is AISTATS or UAI, or an ICML workshop, built on the TCCN paper.

**Headline claim to aim for (TCCN):**

> At a new mmWave site, calibration borrowed from other sites is unreliable in both directions on measured 60 GHz data (5–24% misses at a 10% target). Few-sweep local calibration is valid only on average (per-split miss SD ≈ 11% at 9 sweeps).
>
> A per-site guarantee needs either about 22 local sweeps or about 10 exchangeable source sites. We characterise this (K, n) frontier and give a selection-safe rule that combines both. The rule holds the per-site miss target at ≥ 85–90% of unseen towers with n = 9–19 sweeps and shorter lists than local-only PAC calibration. This is validated on 30+ SIMULATED towers from two simulators, development MEASURED towers, and one locked MEASURED site.

**Do not claim:**
- fewer readings than coarse search on 64-beam measured data (W12, W13);
- map-model transfer to a new city (G1 NO-GO);
- better service for hard requests (W10, D18);
- a readings lower bound as a theorem (D28).
