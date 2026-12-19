# G0-a: D4 proof sketch — the cost of a guaranteed beam search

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

(Appended after running `d4_check.py`.)
