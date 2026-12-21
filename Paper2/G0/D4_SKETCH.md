# G0-a: D4 proof sketch — the cost of a guaranteed beam search

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E10 (D4/D4′ bound withdrawn: assumption A1 false). Numbers below are kept as originally reported.

Written 2026-12-20. **The statement, the predictions and the kill rule were written before the numerical check was run.** Results are appended at the end.

## 1. Setup

- **Codebook:** a ULA with N antennas and K beams, pointing at angles b_1..b_K, with u_k = sin b_k. Two beams are within one *main lobe* of each other if |u_j − u_k| ≤ 2/N (null-to-null half-width).
- **Request:** context X (position, map, …) and a true beam-power vector P. The good set is G = {k : P_k ≥ γ · max P}, with γ = 10^(−0.1) (1 dB).
- **Search policy π:**
  - reads beams one at a time; the next choice may depend on X and on all powers read so far (fully adaptive);
  - stops after T reads;
  - succeeds if some read beam is in G.
- **Requirement:** P(miss) ≤ α over the deployment distribution of (X, P). This is marginal, as conformal methods give.

**Assumption A1 (local information).** Given X, the power of a read beam j carries information about where G lies only if j is within one main lobe of some good beam. Formally: conditional on X and on the event that j touches no good beam's main lobe, the law of P_j does not depend on the location of G.

- A1 models urban links: outside the main lobe of the strong path, a read sees sidelobes of several paths plus noise. That mix is weakly structured.
- It is an **assumption to test**, not a fact. Section 4 checks it: no real search may beat the bound.

## 2. Results (sketch)

**Lemma 1 (first touch).** Under A1, before the first read that touches a good beam's main lobe, every observation is independent of G given X. So the sequence of beams read up to that point is a fixed (possibly randomized) function of X.

- Sketch: induction on reads. Each read's distribution does not depend on G until a touch happens.
- Hence success needs a touch, and P(touch within t reads | X) ≤ F_X(t).
  - F_X(t) is the largest predictive mass that any t windows can cover.
  - It is bounded by min(1, sum of the t largest m_X(j)), where m_X(j) = P(window j meets G | X).

**Theorem 1 (lower bound).** For any policy with P(miss) ≤ α:

E[T] ≥ B(α) := min { E[t(X)] : E[F_X(t(X))] ≥ 1 − α }.

- The minimum is over randomized per-request budgets t(X).
- B is a linear program. Its solution reads windows in descending predictive mass across all requests until the average covered mass reaches 1 − α.

**Corollary 1 (no model).** If X carries no information (flat predictive over the span), then B ≥ (1 − α) · K / w̄. Here w̄ is the number of beams per main-lobe window, about 2ρ·(span factor), where ρ is the oversampling.

So a **model-free search costs at least about (1 − α) × (number of resolvable directions)**. That number grows in proportion to N when ρ is fixed.

**Corollary 2 (model with angular error).** Let the predictive for the best direction be Gaussian with angular s.d. σ (degrees). Then B ≈ max(1, 2 z_{1−α/2} σ / Δ_w), where Δ_w is the window width in degrees, about 115/N near broadside.

**Proposition 2 (achievability).**
- (a) Coarse search with stride ≤ w̄, then refining inside the main lobe, reads about K/w̄ + c. It is within a constant factor of Corollary 1.
- (b) A calibrated list that ranks beams by predictive mass meets the α guarantee without knowing the predictive (conformal). It matches B up to the *heterogeneity gap*: one shared cutoff where B uses per-request budgets.
- Difficulty-normalised cutoffs (our norm_cp) shrink this gap.
- This is the link to the method: **conformal calibration attains the unknown optimal budget with n local sweeps.**

## 3. Predictions (falsifiable; fixed before the check)

| # | Prediction | Where checked |
|---|---|---|
| P1 | Model-free cost grows about in proportion to N: coarse readings roughly double per doubling of antennas | Synthetic; DeepMIMO pilot (18 → 32 → 55 suggests ×1.7–1.8) |
| P2 | For a model with **fixed angular error σ (degrees)**, readings also grow about in proportion to N. The **fraction** saved versus coarse search is therefore set by σ/span and is roughly **independent of N**; the **absolute** saving grows with N. | Synthetic; DeepMIMO with an angular-error ranker |
| P3 | Learning pays when 2 z σ ≪ (1 − α) · span. On DeepSense, lookup's angular error is a sizeable fraction of the span, so headroom is small (as P0 found). | P0 numbers (consistency only) |
| P4 | No real search beats B. If one does, A1 is false in that setting. | Synthetic (with 1 dB read noise) and DeepMIMO |

**Kill rule (from the plan):**
- If the best practical search exceeds B by more than 3× on synthetic single-path data, the bound is too loose to be a contribution.
- If P4 fails (a search beats B), the bound is invalid as stated.
- Either case shrinks D4 to a "characterisation" section.

## 4. Honest novelty assessment (before results)

- **Known ingredients:**
  - Optimal search with detection under a prior (Koopman; Stone, *Theory of Optimal Search*): reading in order of descending mass is optimal for hit-only feedback.
  - Information bounds for noisy 20 questions (Tsiligkaridis et al. 2014).
- **Candidate new pieces:**
  1. **Lemma 1:** the reduction from power-feedback beam search to hit-feedback search over main-lobe windows (A1).
  2. Placing a **marginal α guarantee** inside the bound (the LP B).
  3. Showing that a **conformal calibrated list attains B** up to a measurable heterogeneity gap, without knowing the predictive.
  4. **P2:** narrow beams raise the absolute saving from learning but not the fraction. This is a non-obvious, testable design rule.
- A reviewer may still call Theorem 1 "optimal search theory applied to beams". The paper's defence is (3) + (4) + the measured check.

## 5. Numerical check: results

Run 2026-12-20 (`d4_check.py`, 10 s; output in `d4_check.txt`). Synthetic single path, plus SIMULATED DeepMIMO beams from G0-c.

### Verdicts against the pre-registered rules

| Rule | Result |
|---|---|
| **Kill rule** (best practical search ≤ 3× bound, synthetic) | **FAIL.** Model-free ratio is 2.7–3.4 (just over 3 at N = 16 and 32). With a model the ratio is 3–44, because the model bound stays at about 1 reading whatever σ is. |
| **P4** (no search beats the bound) | **PASS.** The bound held in every synthetic and DeepMIMO case (18 DeepMIMO towers × regimes). It is valid but loose. |
| **P1** (model-free cost grows about with N) | **Partly.** Best search reads 14.9 → 23.9 → 37.5 (synthetic) and about 14 → 23 → 39 (DeepMIMO). That is 1.6× per doubling, below the predicted 2×, because adaptive climbing uses power feedback. |
| **P2** (fixed angular error ⇒ fraction saved independent of N) | **FALSE.** The fraction saved *shrinks* as beams narrow, in both synthetic and DeepMIMO. Calibrated list / best search at σ = 5° is 0.54 → 0.67 → 0.88 (synthetic) and 0.49 → 0.67 → 0.82 (DeepMIMO). At σ = 10° the list loses to search at every N. |

**As stated, D4 is killed by its own rule.**

### Why (diagnosis, so the next version is not a guess)

1. **The bound is loose by construction.** It sums the masses of the t largest windows. Windows overlap (about 9 beams each), so the same predictive mass is counted many times. A valid and much tighter bound is the predictive mass of the best region of total width t × (window width), which for a unimodal predictive is a central interval.
2. **The bound ignores the refinement cost.** Touching the main lobe is not hitting the 1 dB set (about 3 beams). With noisy reads, some further readings are always needed.
3. **The calibrated list does not use power feedback.** Its cost grows with σ / beam spacing, which is linear in N. Adaptive search grows slower (1.6×). That is why P2 fails: a list with fixed angular error loses ground as beams narrow.

### What this teaches (useful, reportable findings)

- **F1 (design rule).** At narrow beams, a model only beats adaptive search if its angular error shrinks with the beamwidth. Required accuracy at 256 beams for a ≥ 30% saving with a list: σ ≲ 2–3° (ratio 0.30–0.35 at 2°). This is a concrete accuracy target for G2's map model.
- **F2 (method).** Paper 2's method should be **model-guided adaptive search**: read where the model points, then climb on measured power, with conformal calibration of the stopping or list length. It should not be a pure list.
  - This agrees with the G0-c finding that coarse-first search breaks.
  - It agrees with D26 (model-first).
- **F3.** Synthetic single-path and DeepMIMO agree closely on every trend. A simple local-information model captures the city data, which supports a theory built on A1.

### Next version (D4′), to be pre-registered before any new check

1. **Bound:** the union-measure form F_X(t) ≤ sup over sets of width t·w of the predictive mass, plus a refinement term (at least 1 + reads to resolve the 1 dB set inside a main lobe under read noise).
2. **Achievability:** model-guided window reading plus climbing, calibrated by conformal stopping. Compare that, not the list, with the bound.
3. **Kill rule unchanged** (≤ 3× on synthetic).

Any rerun is a new test with its own pre-written rule. This result stands as reported.

---

## 6. D4′ pre-registration (written 2026-12-20, before any D4′ code)

### Bound B′ (valid under A1; for each request X with predictive density f_X over the best direction θ*)

- For read j, I_j = set of θ* for which j touches a good beam's main lobe. I^G_j ⊆ I_j = set of θ* for which j is itself good. Both are intervals, computed on a 0.005° grid.
- **Union-measure lemma.** Any t reads made before the first touch cover a θ-set of measure ≤ L_t, the sum of the t largest |I_j|. f_X is unimodal (truncated Gaussian), so the most mass any set of measure L can hold is the highest-density interval of length L. Writing HPD_X(L) for that mass:
  - F_X(t) ≤ HPD_X(L_t) (touch within t reads);
  - H_X(t) ≤ HPD_X(L^G_t), using the t largest |I^G_j| (a blind read lands directly in G).
- **Refinement term.** Success by read t needs either a direct hit among blind reads, or a touch by read t − 1 plus at least one more read. So:
  S_X(t) ≤ min(1, F_X(t), H_X(t) + F_X(t − 1)).
- **B′** = min E[t(X)] subject to E[S_X(t(X))] ≥ 1 − α. Randomized budgets are allowed, so this is solved on the per-request concave hull: take the steepest marginal gains first, globally across requests.
- Model-free version: f is uniform on [−60°, 60°].

### Achievability: guided adaptive search (the method candidate)

1. Probe beams on a grid of stride s centred at the beam nearest the model's θ̂, in the order c0, c0 + s, c0 − s, c0 + 2s, … The model-free version starts at the centre beam.
2. After k probes, hill-climb from the best probe on measured power (±1 neighbours until no improvement).
3. The score is the monotonised k* (smallest k from which success holds for all larger k).
4. k is the conformal quantile on calibration requests.
5. s ∈ {2, 4, 6, 8, 12} is chosen on the calibration half, for the fewest test-free calibration readings.

Reported with n_cal = 3000 (intrinsic cost) and n_cal = 19 (deployment), each over 200 draws.

### Rules (fixed now)

| Rule | Pass condition |
|---|---|
| **Kill rule (unchanged)** | Guided adaptive search (n_cal 3000) ≤ 3 × B′ in **every** synthetic cell: N ∈ {16, 32, 64}, model-free and σ ∈ {1, 2, 5, 10, 20}°. |
| **Validity P4′** | No method (guided, coarse/climb, list) reads fewer than B′ in any synthetic cell, and no model-free method on DeepMIMO beats the model-free B′. |
| **P2′ (reported, not a gate)** | At σ = 5°, the guided/coarse ratio rises by < 0.15 from N = 16 to 64. The list rose by 0.34. |

**Outcome:**
- Kill rule and P4′ both pass → D4′ is kept as the paper's theory candidate, and a full proof follows in G1.
- Either fails → D4 becomes a characterisation section only (plan §7 kill branch), and the venue target moves to TCCN.

## 7. D4′ results (run 2026-12-20, `d4p_check.py`, 135 s; output `d4p_check.txt`)

| Rule (pre-registered in §6) | Result |
|---|---|
| **Kill rule** (guided search ≤ 3 × B′ in every synthetic cell) | **FAIL.** Ratios are 3.1–7.6. The worst cell is N = 64, σ = 20° (7.58); the best is N = 32, σ = 2° (3.10). No cell is ≤ 3. |
| **P4′ validity** (no method beats B′) | **PASS.** This holds in all 18 synthetic cells and all 18 DeepMIMO tower × regime cases. |
| **P2′** (σ = 5°: guided/coarse rises < 0.15 from N = 16 to 64) | **HOLDS.** Guided/coarse goes 0.46 → 0.40 (−0.06), while the list goes 0.54 → 0.82 (+0.29). |

**Outcome as fixed in advance:** D4′ fails the kill rule. D4 becomes a **characterisation section** (a valid but loose lower bound, plus measured scaling), not a theorem contribution, and **the venue target moves to TCCN**.

### Other results (reported; none used to rescue the theory)

- **Guided adaptive search is the better method candidate.** It beats the calibrated list whenever σ ≥ 2° at N ≥ 32: at 256 beams it reads 7.9 vs 13 (σ = 2°), 14.9 vs 31 (σ = 5°) and 26.9 vs 65 (σ = 10°).
  - Its saving over model-free search stays flat as beams narrow (P2′).
  - So narrow beams *do* favour learning when the search uses measured power.
- **Deployment problem found.** With n_cal = 19, the guided search's conformal cutoff is often infinite, which forces a full sweep. Mean readings are then 29–157, against 3.5–52 with large n_cal.
  - Its score k* has a heavy tail, so 19 sweeps cannot certify a finite cutoff.
  - The method needs a bounded or normalised score (as norm_cp) before it can be deployed. This goes into G1's method design.
- **Small calibration slippage.** With n_cal = 3000, guided test misses reach 0.117 at worst (N = 32, σ = 5°). This is likely the effect of choosing the stride on the same calibration half. Final methods must choose the structure on separate data.
- **Exploratory observation (not a test).** The model-free gap shrinks as N grows (6.96 → 4.26 → 3.16), so a scaling-order statement might hold where a constant-factor one does not. It is not pursued without a new pre-registration and the user's decision.
