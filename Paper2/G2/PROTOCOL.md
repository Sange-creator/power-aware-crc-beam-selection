# G2 protocol: per-site guarantees for beam lists at a new site, from K source towers and n local sweeps

Written 2026-12-21, **before any G2 code**. Committed before running. Plan context: after G1-a NO-GO (D31) the user asked for the strongest publishable paper; scoping notes in `scoping/` (literature, reviewer, data, method), all labelled exploratory.

**Disclosure.** The `scoping/data.md` agent already computed score heterogeneity and leave-one-tower-out borrowing on the 24 towers used in G2-a (SIMULATED, exploratory). G2-a is therefore **development evidence** on seen towers. Confirmatory claims come only from G2-b (locked towers and College Ave), run once with frozen code.

## 1. Question and claim we are testing

At a new tower, local split conformal with n = 9 calibration sweeps is valid **on average over sites**. It is not valid **per site**: about 1 site in 5 sees a miss rate well above target. A per-site (training-conditional) guarantee from local data alone needs (1 − α − ε)^n ≤ δ, which means n ≥ 11 at (α + ε, δ) = (0.2, 0.1), and n ≥ 22 at ε = 0.

**Claim to test:** with K ≥ about 1/δ exchangeable source towers, a site-level conformal certificate on the *level* of a local shrinkage-quantile rule (SC-PAC, below) gives:
- a finite-sample per-site guarantee P(m_t > α + ε) ≤ δ at n = 0–9, where every local-only per-site method returns all beams;
- lists clearly shorter than all beams;
- at n = 19–29, no loss against local-PAC.

The (n, K) frontier, together with any lower bound, is the second contribution.

**Closest prior work, all cited and used as baselines:**
- Shafiei–Zhou–Zeng, arXiv 2612.30613: same 1 dB rank score, single-site PAC, simulated, one tower (verified 2026-12-21).
- GHCP, arXiv 2608.15500.
- Fisch et al., ICML 2021.
- Meta-PAC (Park et al., NeurIPS 2022).
- Vovk 2012.
- Angelopoulos et al., conformal risk control (CRC).

## 2. Data

**Simulated data (always labelled SIMULATED):**
- Source: DeepMIMO v4, 28 GHz, beams built by `Paper2/G1/build.py`.
- Primary: 64 beams, made by taking the max power over each group of 4 adjacent beams of the 256-beam array.
- Secondary: 256 beams.
- Noise floor: 25 dB below the median peak.
- Users with no path are dropped, and their count is reported.

**G2-a (development):** 8 cities × 3 base stations = **24 towers**:
- New York, Chicago, Houston, Phoenix, Philadelphia, Santa Clara (train);
- San Francisco A, Columbus (val).

**G2-a extension (if the user approves the download):** the 9 remaining DeepMIMO *train* cities in the frozen registry (`Paper2/G1/CITIES.md`): Los Angeles, Miami, San Diego, Dallas, Austin, Fort Worth, Charlotte, Indianapolis, Denver. That gives about 51 towers. The analysis is identical, and its results are reported separately.

**G2-b (confirmation, one run, frozen code; each part needs user approval):**
- (i) DeepMIMO test cities from the registry: San Francisco B, Seattle, Oklahoma City, Boston. About 12 towers, scored as targets with the G2-a towers as sources.
- (ii) MEASURED College Ave (DeepSense 32–34) under the letter protocol: L3 audit first, then L4 one-shot.

The two kinds of result are never pooled.

## 3. Setting

**Sweeps and score:**
- A sweep is all beam powers at one user location.
- **Sampling design** (the same at sources and target): partition the tower's users into 10 m tiles, pick tiles at random, and take one random user per tile.
- Score S = rank of the first beam within 1 dB of the best under the ranker, in 1..M. A list of length λ misses iff S > λ.

**Budget per target tower:** 6 fit sweeps (for the ranker) + n calibration sweeps, n ∈ {0, 5, 9, 19, 29}. Fit and calibration sweeps are disjoint.

**Rankers** (training-free, so no ranker reuses source or target data):
- primary: local lookup from the 6 fit sweeps, a 1/(1 + d²)-weighted vote over the full power vectors;
- secondary: popularity order from the 6 fit sweeps.

**Population miss:** m_t(λ) = fraction of the tower's non-sweep users with S > λ.

**Targets:** α = 0.1. Per-site: ε ∈ {0.1 (primary), 0.05}, δ = 0.1.

**Site units and splits:**
- **Leave-one-city-out.** Each tower of the held-out city is a target. Sources are the towers of the other cities: 21 in G2-a.
- **Repetitions:** R = 50 per target tower. Each repetition redraws the fit and calibration sweeps, the source pseudo-target draws, and the prior/certification split.
- **K-scaling:** random source subsets of size K ∈ {3, 6, 9, 12, 15, 21}, 20 subsets each.

## 4. Methods (all fixed here)

| ID | Method | Guarantee claimed |
|---|---|---|
| M1 | Local split conformal: λ = ⌈(1−α)(n+1)⌉-th smallest calibration score (M if n < 9) | marginal |
| M2 | Local-PAC (Vovk 2012 / Shafiei): smallest λ with P(Bin(n, α+ε) ≤ #{S_i > λ}) ≤ δ; M if none | per-site |
| M3 | Borrowed: pooled (1−α) quantile of all source-tower scores (same ranker and sweep design) | none |
| M4 | GHCP (Mallick et al.): one random point per source tower, as implemented in `Letter/l2_runs.py` | marginal over sites |
| M5 | Site-CRC (method note Package B, B = 1) | marginal over sites |
| M6 | **SC-PAC (proposed)**, below | per-site |
| M7 | Site-PAC with no local data: M6 with n = 0 (pooled prior only); Meta-PAC-style | per-site |
| M8 | Oracle per-site list: smallest λ with m_t(λ) ≤ α (reference only, not a method) | n/a |

**SC-PAC (M6)**, exactly as in `scoping/method.md` §2:
1. **Split the sources:** prior set I₁ = ⌊K/3⌋ towers, certification set I₂ = the rest (K₂ towers).
2. **Build the prior:** pooled score CDF F₀ over I₁. Concentration c by moments at the pooled (1−α) quantile, clipped to [0.5, 1000].
3. **Rule:** F_post = (c F₀ + n F_loc)/(c + n), and λ_θ = min{l : F_post(l) ≥ θ}. The level θ takes values on a 201-point grid in [0, 1].
4. **Certify on the sources.** For each source j in I₂:
   - draw one local sample of size n using the same tile design;
   - its window is the rest of that tower's users;
   - θ_j = min{θ : window miss of λ_θ ≤ α + ε}, or +∞ if none.
5. **Output:**
   - r = ⌈(1−δ)(K₂+1)⌉.
   - If r > K₂, output M.
   - Otherwise θ̂ = the r-th smallest θ_j, and λ̂ = λ_θ̂ computed on the target's local sample.

**Rule sets the ranker for every source:** each source tower uses its own 6 fit sweeps with the same lookup ranker. This keeps sources and target exchangeable.

**No other tuning.** The only free choices are the prior fraction (1/3), the θ grid and the moment estimator, all fixed above.

## 5. Metrics

Per (method, n, K, ranker, beams):
1. Mean population miss over targets × repetitions.
2. **Per-site violation rate** V = P(m_t(λ̂) > α + ε).
3. Mean list length.
4. Fraction of trivial lists (= M).
5. Mean list length divided by the oracle list (M8).

**Uncertainty:** city-cluster bootstrap (1000 resamples of cities). SE is reported for V and for the mean miss.

## 6. Hypotheses (G2-a, development; 64 beams, lookup ranker, ε = 0.1, δ = 0.1, K = 21 unless stated)

| ID | Hypothesis | Pass if |
|---|---|---|
| H1 | SC-PAC is valid per site | V(M6) ≤ δ + 2·SE at every n |
| H2 | Local conformal is not valid per site at n = 9 | V(M1, n=9) > δ |
| H3 | SC-PAC is efficient where local per-site methods are trivial | At n ∈ {5, 9}: mean list(M6) ≤ 54 beams, and shorter than every other method whose V ≤ δ + 2·SE |
| H4 | Borrowing fails per site | V(M3) > δ + 2·SE |
| H5 | Source-count threshold | M6 is trivial when K₂ < 1/δ − 1 = 9 and non-trivial at K = 21; M4 is trivial for K < 9 |
| H6 | No loss at larger n | At n ∈ {19, 29}: mean list(M6) ≤ mean list(M2) + 2 beams |

**Secondary, descriptive only:**
- 256 beams;
- popularity ranker;
- ε = 0.05;
- the K-scaling curves;
- city-level clustering (intraclass correlation of per-tower quantiles).

**Pre-listed fix, used only if H1 fails:** SC-PAC with **city-level certification**: one pseudo-target per city (a random tower), with δ = 0.2. It is reported as a fix, not as the main result.

## 7. Decision rules

| Outcome | Action |
|---|---|
| H1, H2, H3 and H4 pass | Method paper (TCCN/TWC): proceed to G2-b with frozen code |
| H1 fails, and the fix passes | Report clustering as a limit; G2-b uses the city-level variant |
| H1 fails, and the fix fails | No per-site method claim; the paper becomes a characterisation of the (n, K) frontier |
| H3 fails, H1 passes | Valid but not efficient: frontier and characterisation paper; no efficiency claim |

## 8. Theory deliverables (in parallel, not data-dependent)

- **T1:** a rigorous proof of Theorem A, for both the window version and the population version (DKW).
- **T2:** a proof of Theorem B (site-CRC).
- **T3:** an attempt at the lower bound A3: distribution-free per-site validity with a non-trivial list needs K + 1 ≥ 1/δ or (1−α−ε)^n ≤ δ.

**Kill rule for T3:** if it is neither proved nor refuted, it stays labelled as a conjecture. The paper does not depend on it.

## 9. College Ave (MEASURED) in this phase

- **L3 audit only:**
  - archive integrity;
  - sample counts;
  - scenario CSV columns;
  - sequence structure;
  - beam count;
  - GPS lag from positions and bearing only.
- **No mmWave power values are read.**
- L4, the one-shot run, needs explicit user approval because it spends the last unseen real site.

## 10. Outputs

`Paper2/G2/` contains:
- `g2a.py`;
- `results.csv.gz` (one row per target tower × repetition × method × setting);
- `summary.txt`;
- `run.log`;
- `REPORT.md`;
- `theory.md` (T1–T3);
- `L3_AUDIT.md`.

Seeds are fixed in code. Runtime is reported.
