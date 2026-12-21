# G2 theory (T1–T4): per-site guarantees from K source towers and n local sweeps

Written 2026-12-21 under `PROTOCOL.md` §8. Theory only; nothing here reads DeepMIMO or DeepSense data. Every numerical check below uses the **SIMULATED synthetic hierarchical model** of `scoping/method.md` (log-normal ranks, not DeepMIMO), or exact formulas. Check scripts: `/private/tmp/claude-501/s/825986092096/scratchpad/theory/c1_t4.py`, `c2_thmAB.py`, `c3_t3.py`, `c4_product.py`. The scratchpad may be cleared, so the numbers are copied into §6.

## Status at a glance

| Item | Result | Status |
|---|---|---|
| T1 | Theorem A, the SC-PAC per-site guarantee, window version. The exact bound is (K₂+1−r)/(K₂+1) ≤ δ. | **PROVED** |
| T1 | Corollary A-pop, the population version: P(m_t > β+η) ≤ δ+δ′, with η = √(ln(1/δ′)/(2N′)). This needs assumption (P). | **PROVED** |
| T1 | Corollary A-2L, the source-conditional (Meta-PAC-style) version. It needs (1−δ)^{K₂} ≤ δ₂, i.e. K₂ ≥ 22. | **PROVED** |
| T2 | Theorem B, site-CRC: E[W_t] ≤ α. The population version holds with no DKW slack. | **PROVED** |
| T3 | Conjecture A3, as written in the protocol ("K+1 ≥ 1/δ **or** (1−β)^n ≤ δ"). | **REFUTED** (two explicit counterexamples) |
| T3 | The correct frontier is multiplicative. Scale-free: (1−β)^n/(K+1) ≤ δ is achievable, and it is necessary for any procedure that never returns an infinite list. Bounded M: c_K(1−β)^n ≤ δ, with c_K = K^K/(K+1)^{K+1}, is necessary and sufficient for any non-trivial behaviour. | **PROVED** (in the superpopulation model; see the scope notes) |
| T3 | Whether the scale-free threshold stays sharp with bounded M = 64 under uniform non-triviality. | **OPEN** |
| T4 | Local split conformal at a fixed site: miss ~ Beta(n+1−k, k) for continuous scores, so P(m > 0.2) = 0.8⁹ = 0.134 at n = 9. With discrete scores it is ≤ 0.134 and can fall below 0.1. | **PROVED** |

Notation used throughout: β := α + ε (β = 0.2 at the primary setting), M = 64.

---

## 0. Setting and assumptions

**Towers.** A *tower* (site) j is the random object Z_j = (finite user set U_j, beam powers, positions). The user count N_j may differ between towers.

**Fixed pipeline G.** One measurable map G is applied to every tower with independent randomness ξ_j. It:
1. draws 6 fit sweeps by the tile design and builds the lookup ranker. This fixes the score S_u ∈ {1..M} for every user u;
2. draws n calibration sweeps by the tile design, giving the local sample X_j;
3. defines the **window** 𝒲_j as the tower's users that are not sweeps. The window miss is W_j(l) = |{u ∈ 𝒲_j : S_u > l}| / |𝒲_j|.

W_j is non-increasing in l, and W_j(M) = 0, because S ≤ M always.

**Assumptions.**
- **(S) Sites.** The target tower t and the source towers I₁ ∪ I₂ are i.i.d. draws from an unknown population Π. The assignment of source towers to I₁ and I₂ is fixed or random, and independent of all data.
- **(D) Same design.** Sources and target go through the same G (same tile design, same numbers 6 and n, same ranker rule, same window definition). Nothing else is assumed about the design. Spatial correlation and the tile sampling are allowed.
- **(Mon) Monotone family.** For each local sample x, θ ↦ λ_θ(x) is non-decreasing on the grid Θ (201 points in [0, 1]). We set λ_{+∞} := M.
- **(P) Superpopulation.** Used only for population statements and for T3. Users of tower j are i.i.d. from a law P_j on {1..M}. Conditional on P_j and on the local sample, the window scores are i.i.d. P_j. This holds for a simple random sample. It is only approximate for the tile design. The population miss is m_j(l) = P_j(S > l).

**SC-PAC (M6) as protocol §4.**
- The prior (F₀, c) is computed from I₁ only. It is a measurable function of the I₁ data, D₁.
- For j ∈ I₂ ∪ {t}: L_j(θ) := W_j(λ_θ(X_j)), and θ_j := min{θ ∈ Θ : L_j(θ) ≤ β}, or +∞ if no such θ exists.
- Set r = ⌈(1−δ)(K₂+1)⌉. If r > K₂, output M. Otherwise θ̂ = θ_(r), the r-th smallest of {θ_j : j ∈ I₂}, and the output is λ̂ = λ_θ̂(X_t). This is M when θ̂ = +∞.

θ_t is defined for the analysis only. It needs the target's window, which the method never reads.

**Monotonicity lemma.** By (Mon), and because W_t is non-increasing, L_j(θ) is non-increasing in θ. So the set {θ ∈ Θ : L_j(θ) ≤ β} is an upper set of Θ. Hence, for every θ ∈ Θ:

  L_j(θ) ≤ β ⇔ θ ≥ θ_j.

This holds with ties and with θ_j = +∞. The prior choice (moment estimator, clip to [0.5, 1000]) does not matter: for a fixed x, F_post(·) is a CDF in l, and λ_θ = min{l : F_post(l) ≥ θ} is non-decreasing in θ. We set F_post(M) = 1, so λ_θ ≤ M on Θ. When n = 0 (M7), F_post = F₀ and λ_θ does not depend on any local sample.

## 1. T1: Theorem A (SC-PAC, finite-sample per-site guarantee)

**Theorem A (window version).** Assume (S), (D) and (Mon). Then for every Π, every n ≥ 0, every ranker rule, every prior estimator and every grid, almost surely in D₁:

  P( W_t(λ̂) > β | D₁ ) ≤ (K₂+1−r)/(K₂+1) ≤ δ,

where r = ⌈(1−δ)(K₂+1)⌉ ≤ K₂. If r > K₂, the output is M and the probability is 0. The probability is over the I₂ towers, the target tower, and all sweep and pipeline randomness.

**Proof.**
1. *Exchangeability.* Given D₁, the prior is fixed. Each θ_j (j ∈ I₂ ∪ {t}) equals h_{D₁}(Z_j, ξ_j) for one measurable h_{D₁}, by (D). By (S), the pairs (Z_j, ξ_j) are i.i.d. and independent of D₁. So the K₂+1 values θ_j are i.i.d. given D₁, and in particular exchangeable. They live in the totally ordered set Θ ∪ {+∞}.
2. *Failure implies a strict rank.* If θ̂ = +∞, then λ̂ = M and W_t(M) = 0, so there is no failure. If θ̂ is finite, failure means L_t(θ̂) > β. By the lemma this is equivalent to θ_t > θ̂ = θ_(r). That in turn is equivalent to at least r of the K₂ source values being strictly below θ_t.
3. *Counting.* For any K₂+1 values v_0..v_{K₂}, let A = {i : #{j : v_j < v_i} ≥ r}. Every i ∈ A has v_i > v_(r), the r-th smallest of all K₂+1 values. At least r indices have value ≤ v_(r), so |A| ≤ K₂+1−r.
4. *Conclusion.* By exchangeability, P(t ∈ A | D₁) = E|A|/(K₂+1) ≤ (K₂+1−r)/(K₂+1). Since r ≥ (1−δ)(K₂+1), this is ≤ δ. ∎

**Remarks.**
- **Ties, discrete scores, the grid and +∞ levels** only lower the failure probability: the strict inequality in step 2 does this. Without ties the bound is attained (§6, check A).
- **Unequal tower sizes are allowed.** N_j is part of Z_j. The method note's assumption (c), equal window sizes, is not needed.
- **The design is unrestricted.** The tile design and spatial correlation are covered, because the guarantee is about the window that the same G produces. Only (D) matters.
- **The split must be blind to the data.** If, for example, the "nicest" towers were put into I₁, step 1 would fail.
- **Fit sweeps.** The source pipeline must remove the 6 fit sweeps from its window exactly as the target does. Suppose instead an implementation keeps them in the source windows ("the rest of that tower's users"). Let W′ be the miss on a window that includes the 6 fit users, and W the miss on the window that excludes them. Then N′W ≤ (N′+6)W′, so W ≤ W′ + 6/N′. The theorem then gives P(W_t > β + 6/N′_t) ≤ δ for the target's non-sweep metric. See Deviations.
- **The guarantee is site-marginal.** It averages over the draw of the I₂ towers. It is not "with high probability over the sources". For that, see Corollary A-2L.
- **Corollary A′ (marginal by-product):** E[W_t(λ̂)] ≤ β + δ(1−β) = 0.28 at the primary setting. This is weak, and Theorem B is the marginal statement.

**Corollary A-pop (population version, DKW).** Assume (P) as well. Let N′_t = |𝒲_t| and δ′ ∈ (0, 1/2]. Then

  P( m_t(λ̂) > β + η_t ) ≤ δ + δ′,  with η_t = √( ln(1/δ′) / (2N′_t) ).

To claim P(m_t > β) ≤ δ + δ′ instead, certify with β − η (step 4 with threshold β − η), where η uses a known lower bound N_min ≤ N′_t. The threshold must be one constant shared by all towers, so the target's own N′_t cannot be used.

*Proof.* Under (P), λ̂ is a function of the sources, X_t and ξ. Given (P_t, X_t), the window scores are i.i.d. P_t and independent of λ̂. Massart's one-sided DKW gives P(sup_l (F_win(l) − F_t(l)) > η) ≤ exp(−2N′η²) = δ′. Here m_t(l) − W_t(l) = F_win(l) − F_t(l), and the bound is uniform in l, so it holds at the data-dependent λ̂. A union bound with Theorem A finishes the proof. ∎

Only the target window has to be bridged to the population. The ln(K₂/δ′) term in `scoping/method.md` is therefore unnecessary. Values:
- δ′ = 0.05: η = 0.055 (N′ = 500), 0.039 (1000), 0.027 (2000), 0.017 (5000).
- δ′ = 0.01: η = 0.068, 0.048, 0.034, 0.021.

**Corollary A-2L (source-conditional, Meta-PAC-style).** Let r₂ be the smallest r with P(Bin(K₂, 1−δ) ≥ r) ≤ δ₂, and use θ̂ = θ_(r₂). Then

  P_{D₂}( P(W_t(λ̂) > β | D₁, D₂) > δ ) ≤ δ₂.

*Proof.* Let G(θ) = P(θ_t > θ | D₁) and q = inf{θ : G(θ) ≤ δ}. The event {G(θ̂) > δ} is {θ̂ < q}, which is {#{j : θ_j < q} ≥ r₂}. Since P(θ_j < q) ≤ 1−δ, that count is stochastically below Bin(K₂, 1−δ). ∎

Being non-trivial needs (1−δ)^{K₂} ≤ δ₂, which means K₂ ≥ 22 at δ = δ₂ = 0.1 (0.9²² = 0.098). At K₂ = 14 or 21 it is trivial. This is the Meta-PAC two-level cost. It is not in the protocol and is reported as a remark.

## 2. T2: Theorem B (site-level CRC, M5)

**Theorem B.** Assume (S), (D) and (Mon). Use the losses L_j(θ) = W_j(λ_θ(X_j)) ∈ [0, 1] on Θ ∪ {+∞}, with L_j(+∞) = 0, and B = 1. Set

  θ̂ = min{ θ ∈ Θ ∪ {+∞} : ( Σ_{j∈I₂} L_j(θ) + B ) / (K₂+1) ≤ α },

with θ̂ = +∞ (output M) if no θ qualifies. Then E[ W_t(λ̂) | D₁ ] ≤ α.

**Proof.**
1. Define the oracle θ* = min{θ : Σ_{j∈I₂∪{t}} L_j(θ)/(K₂+1) ≤ α}. It exists because L(+∞) = 0, and it is a symmetric function of the K₂+1 loss curves.
2. L_t ≤ 1 = B, so the empirical criterion is pointwise at least the oracle one. Hence θ̂ ≥ θ*, and by monotonicity L_t(θ̂) ≤ L_t(θ*).
3. Given D₁ the curves L_j(·) are i.i.d., so E[L_t(θ*)] = E[(K₂+1)⁻¹ Σ_j L_j(θ*)] ≤ α. ∎

**Population version (no slack).** Under (P), E[W_t(λ̂) | λ̂, P_t] = m_t(λ̂). The window is independent of λ̂ given (P_t, X_t), so E[m_t(λ̂)] ≤ α exactly.

**Remarks.**
- Being non-trivial needs B/(K₂+1) ≤ α, i.e. K₂ ≥ 9. At K₂ = 10 (K = 15) the slack 1/11 = 0.091 almost uses up α, so lists are about 64 beams (§6, check B). GHCP and Dunn–Wasserman–Ramdas "one point per group" is the special case n = 0 with L_j an indicator.
- The lower bound E ≥ α − 2/(K₂+1) holds only under continuity, so we do not claim it.

## 3. T3: the (n, K) frontier and conjecture A3

**Model for T3.** Assume (S) and (P). The target has n i.i.d. local points. To make lower bounds strongest, **sources are fully observed**: a procedure sees the laws P_1..P_K. Any finite-data procedure can be simulated from the laws using its own randomness, so lower bounds carry over to finite source data.

A procedure Λ(P_1..P_K, X_1..X_n, ξ) is **β,δ-valid** if P(m_t(Λ) > β) ≤ δ for every Π. Let q_j = min{l : m_j(l) ≤ β}, the site's β-quantile list. Then failure is equivalent to Λ < q_t. Throughout, β = α + ε.

**Literal A3** ("non-trivial with positive probability for some procedure needs K+1 ≥ 1/δ or (1−β)^n ≤ δ"): **refuted** by Propositions 3.1 and 3.2, inside the class of procedures that are symmetric in the sources.

**Proposition 3.1 (product certificate, achievability; PROVED).** For integers 1 ≤ r ≤ K and 0 ≤ k ≤ n, let

  Λ_{r,k} = max( q_(r), X_(n−k+1) ),

where q_(r) is the r-th smallest source quantile, X_(n+1) := −∞ (k = 0), and b_k = P(Bin(n, β) ≤ k−1), with b_0 = 1. Then

  P(fail) ≤ b_k · (K+1−r)/(K+1),

for every Π. So Λ_{r,k} is valid whenever this is ≤ δ. With r = K and k = 1 the condition is (1−β)^n/(K+1) ≤ δ.

*Proof.*
1. Failure means q_t > q_(r) and X_(n−k+1) < q_t.
2. The second event says that at most k−1 of the n local points are ≥ q_t. Each local point is ≥ q_t with probability p = m_t(q_t − 1) > β, by the definition of q_t. So given P_t, the probability is P(Bin(n, p) ≤ k−1) ≤ b_k. This bound holds uniformly, and independently of the sources.
3. P(q_t > q_(r)) ≤ (K+1−r)/(K+1) by the counting step of Theorem A. Combining the two gives the product. ∎

Counterexamples to A3 at δ = 0.1, β = 0.2:
- K = 1, n = 9: 0.134/2 = 0.067. **One source tower makes 9 sweeps enough.** Local-PAC alone needs n ≥ 11.
- K = 3, n = 5: 0.328/4 = 0.082.
- K = 4, n = 5: 0.066.

In every one of these cells A3 predicted triviality.

**Proposition 3.2 (bounded M, sharp existence threshold; PROVED).** Let c_K = max_p (1−p)p^K = K^K/(K+1)^{K+1}, with c_0 = 1. Note c_K = 1/(e(K+1)) · (1 + O(1/K)).

- (a) *Achievability.* Fix l₀ < M and ρ ∈ [0, 1]. Let the **unanimity test** output l₀ with probability ρ if every source has m_j(l₀) ≤ β and max X_i ≤ l₀, and output M otherwise. Its worst-case failure over all Π equals ρ c_K (1−β)^n. The value is approached but not attained.
- (b) *Lower bound.* Every β,δ-valid Λ satisfies, for **every** Π,

  P_Π(Λ < M) ≤ δ / ( c_K (1−β)^n ).

So when c_K(1−β)^n > δ, no valid procedure is non-trivial with probability 1 under any population. By (a), the bound is attained: take Π concentrated on laws supported on {1..l₀}.

*Proof of (b).*
1. Fix γ ∈ (β, 1) and p ∈ (0, 1). Build Π′ as follows: draw P ~ Π; keep it with probability p; otherwise replace it by P′ = (1−γ)P + γδ_M.
2. Every replaced law has m(l) ≥ γ > β for all l < M.
3. Consider the event: all K sources kept, the target replaced, and all n target points drawn from its P-component. Its probability is p^K (1−p)(1−γ)^n. On this event the data have exactly the Π-distribution, and any output < M fails.
4. Hence δ ≥ (1−p)p^K(1−γ)^n P_Π(Λ < M). Maximise over p and let γ ↓ β. ∎

For (a), the failure probability is ρ · (1−p)p^K · E[(1−m_t(l₀))^n | bad] ≤ ρ c_K(1−β)^n, where p = P(m(l₀) ≤ β).

Numbers: c_4 = 0.082, so n = 0 with K = 4 already allows non-trivial lists for some Π. c_1(1−β)^5 = 0.082. These are existence results only. The unanimity test is useless in practice, since it needs a list l₀ fixed in advance.

**Theorem 3.3 (scale-free lower bound; PROVED).** Let scores take values in ℕ with no upper bound, and allow Λ ∈ ℕ ∪ {∞}. Suppose Λ is β,δ-valid and finite almost surely under every finitely supported Π (it never returns "all beams"). Then

  (1−β)^n / (K+1) ≤ δ.

By Proposition 3.1 with (r, k) = (K, 1), this is also sufficient. So the frontier is exactly **n·ln(1/(1−β)) + ln(K+1) ≥ ln(1/δ)**.

*Proof.*
1. *Construction.* Fix γ ∈ (β, 1) and L ∈ ℕ. For s ≥ 2 let Q_s = (1−γ)δ_1 + γδ_s, so that q(Q_s) = s. For sources (Q_{s_1}..Q_{s_K}) and the all-ones target sample 1ⁿ, let φ_σ(x, y) = P_ξ(Λ(Q_{σx}, 1ⁿ, ξ) < y), for each ordering σ of the K sources.
2. *Colouring.* Colour each (K+1)-subset {x_1 < … < x_K < y} of {2, 3, …} by the vector (⌊L·φ_σ(x, y)⌋ ∧ (L−1))_σ. This uses finitely many colours.
3. *Ramsey.* The infinite Ramsey theorem gives an infinite homogeneous set H. Λ is finite a.s. on these configurations, which have positive probability under a finitely supported Π. So φ_σ(x, y) → 1 as y → ∞ along H. Hence the homogeneous colour is the top one: φ_σ ≥ 1 − 1/L on every subset of H.
4. *Failure bound.* Let Π_N be uniform on {Q_s : s ∈ the first N elements of H}. With probability (1/(K+1))(1 − O(K²/N)), the K+1 values s are distinct and s_t is the largest. With probability (1−γ)^n the target sample is 1ⁿ. Then Λ < s_t with probability ≥ 1 − 1/L, and m_t(Λ) ≥ γ > β. So δ ≥ (1 − 1/L)(1−γ)^n(1 − O(K²/N))/(K+1).
5. Let N, L → ∞ and γ ↓ β. ∎

**What this means for the paper.**
- The (n, K) frontier is a **product**, not an "or". Per-site validity is reachable at roughly (K+1)(1−β)^{−n} ≥ 1/δ. At β = 0.2, δ = 0.1 the minimum K is:

| n | 0 | 1 | 3 | 5 | 7 | 9 | 10 | ≥ 11 |
|---|---|---|---|---|---|---|---|---|
| minimum K | 9 | 7 | 5 | 3 | 2 | 1 | 1 | 0 |

- **SC-PAC (Theorem A) is not frontier-optimal.** It needs K₂ ≥ 9, i.e. K ≥ 14 with the 1/3 split, at every n. The reason is that it certifies the joint (site and local-sample) level at the site layer only. It does not multiply in the target's own local-sample failure probability.
- The product certificate Λ_{r,k} is a *new method*. It is **not** part of G2. Adding it would break the protocol rule against new methods (§4). If wanted, it must be pre-registered in a later protocol. An exploratory synthetic check is in §6, check E.

**Scope and limits of T3.**
1. It uses (P), i.i.d. users within a site. For the window version under simple random sampling without replacement, the k = 1 local factor becomes (1 − β(N−n)/N)^n, which is negligible at N ≥ 800. Under the tile design neither local-PAC (M2) nor Λ_{r,k} is exactly covered.
2. Theorem 3.3 needs unbounded scores. With M = 64, the true uniform-non-triviality threshold lies between c_K and 1/(K+1), a factor of at most e(K+1)c_K ≤ 1.36 for K ≥ 1. Whether it is sharp at 1/(K+1) is **OPEN**.
3. No lower bound on *list length* (efficiency) is proved, only on existence.

## 4. T4: why marginal local conformal fails per site

**Proposition T4.** Fix one site with score CDF F, and take n i.i.d. calibration points. Let k = ⌈(1−α)(n+1)⌉ ≤ n and λ = S_(k).
- (i) If F is continuous, the per-site miss m = 1 − F(S_(k)) ~ Beta(n+1−k, k) **at every site**. So E[m] = (n+1−k)/(n+1). At n = 9 (k = 9), m ~ Beta(1, 9): mean 0.100, SD 0.090, and

  P(m > 0.2) = 0.8⁹ = **0.134**, P(m > 0.15) = 0.85⁹ = **0.232**, P(m > 0.1) = 0.9⁹ = 0.387.

  At n = 19: P(m > 0.2) = 0.083. At n = 29: 0.052.
- (ii) If F is discrete, write S_i = F⁻¹(U_i). Then F(S_(k)) ≥ U_(k), so P(m > t) ≤ P(Beta(n+1−k, k) > t). The exact value at k = n is F(x_t − 1)ⁿ, where x_t = min{x : m(x) ≤ t}. It can be far below the continuous value. Example: P(S = 2) = 0.25 and P(S = 1) = 0.75 gives P(m > 0.2) = 0.75⁹ = 0.075 < δ.
- (iii) For n < 9, k > n and the list is M (all beams).

*Proof.* Probability integral transform and the order statistics of uniforms. ∎

**Consequences.**
- The per-site failure of M1 is **not caused by site heterogeneity**. It occurs at every single site, from the randomness of the n points. Sources can therefore help only by supplying information about the target's quantile, which is exactly what Proposition 3.1 does.
- **Warning for H2.** With discrete, tied rank scores, theory gives only V(M1, n=9) ≤ 0.134. On the synthetic log-normal sites (τ = 0.5) the exact per-site value averaged 0.120, ranging from 0.001 to 0.134. H2 (V > 0.1) is likely but not guaranteed. It depends on how much probability mass sits at the 0.8 quantile of the real towers.
- Local-PAC (M2) becomes non-trivial only when (1−β)^n ≤ δ: n ≥ 11 at β = 0.2, n ≥ 15 at β = 0.15, and n ≥ 22 at β = 0.1. These match protocol §1.

## 5. Novelty assessment

| Result | Closest prior work | Assessment |
|---|---|---|
| Theorem A | Fisch et al. ICML 2021 (task-level conformal on a meta-learned quantile, marginal over tasks); Park et al. Meta-PAC NeurIPS 2022 (two-level PAC over tasks); Vovk 2012 (one level) | **Low.** It is the standard conformal rank argument applied to per-site critical levels. The useful points for a wireless paper are design-agnostic exactness (tile sampling, unequal windows, ties), the split prior, and that it holds for any monotone family. |
| Corollary A-2L | Meta-PAC (Park et al.) | **None.** It is essentially Meta-PAC's second level. It is included to show the K₂ ≥ 22 cost. |
| Theorem B | Angelopoulos et al. CRC; Dunn–Wasserman–Ramdas; Lee–Barber–Willett; GHCP (Mallick et al.) | **Low.** It is CRC with sites as the exchangeable units. GHCP and DWR are the n = 0, single-point special case. |
| Prop 3.1, Prop 3.2, Theorem 3.3 (multiplicative frontier with matching lower bounds) | Vovk 2012 (local-only n threshold); Meta-PAC and GHCP (site-only K thresholds); Barber et al. on the limits of distribution-free conditional coverage (different setting) | **Moderate, believed new. Must be checked.** I know of no paper stating the sharp product frontier (1−β)^n/(K+1) ≤ δ with a matching Ramsey lower bound, or the bounded-M constant c_K. This was not verified by a literature search in this session (no web access was used). The product certificate itself is elementary, which is good for correctness but limits its ML-venue weight. |
| Proposition T4 | Vovk 2012; Angelopoulos–Bates tutorial; Shafiei et al. (62.7% resampling result) | **None.** It is textbook. Use it as motivation only. Only the discrete-tie caveat on H2 is specific to this project. |

**Overall.** T1 and T2 are correct but not novel enough to carry a top ML venue. T3 is the theory piece with publishable content (an "(n, K) phase diagram with tight lower bounds"). It also shows that the protocol's headline method, SC-PAC, sits strictly inside the feasible region. A reviewer will see this. So the product certificate (or an SC-PAC/product hybrid) should be pre-registered before any confirmatory claim of "efficiency where nothing else works".

## 6. Numerical checks (SIMULATED synthetic model or exact formulas; all as expected)

- **T4.** Exact values: Beta(1, 9) gives mean 0.1000, SD 0.0905, P(> 0.2) = 0.1342, P(> 0.15) = 0.2316. Monte Carlo with 200 000 draws of continuous scores: 0.1000 / 0.1339 / 0.2308. Discrete synthetic sites (2000 sites, τ = 0.5): per-site P(m > 0.2) had mean 0.120, minimum 0.0008, maximum 0.1342. The tie example gives 0.075. Local-PAC thresholds: n = 11, 15, 22.
- **A. Theorem A.** Monte Carlo with 1500 repetitions per cell, unequal tower sizes N_j ~ U[800, 3000], windows = complement of a simple random sample, the protocol's split, 201-point grid and moment prior. Cells: τ ∈ {0.15, 0.5, 1.0} × K ∈ {9, 15, 21} × n ∈ {0, 5, 9, 19}. V never exceeded bound + 2 SE.
  - K = 15 (bound 0.091): V up to 0.095 ± 0.008. The bound is essentially tight.
  - K = 21 (bound 0.067): V between 0.017 and 0.072 ± 0.007.
  - K = 9 (K₂ = 6): trivial (64 beams), as predicted.
  - λ_θ was monotone in every run.
  - Lists at K = 21, n = 9: 32.6 / 45.3 / 47.7 beams for τ = 0.15 / 0.5 / 1.0.
- **Assumption (S) broken by city clustering** (3 towers per city, city SD 0.8, target from a fresh city): V = 0.127 ± 0.009 against the bound 0.091 at K = 15, n = 0, and 0.104 at n = 9. The theorem does not cover the leave-one-city-out design (see Deviations).
- **B. Theorem B.** E[W_t] ≤ 0.037 in every cell (target α = 0.1). It is conservative, with lists of 45–64 beams.
- **T3.**
  - c_K matches the numerical maximum of (1−p)p^K: 0.25, 0.08192, 0.017112 for K = 1, 4, 21.
  - The worst-case unanimity failure over 2-point Π equals c_K(1−β)^n exactly: 0.0819 at (K, n) = (4, 0) and (1, 5).
  - **Tightness:** under the adversarial scale-free Π of Theorem 3.3 (10⁶ draws), the max-hybrid failure matches (1−β)^n/(K+1):

| (K, n) | (0, 9) | (1, 9) | (3, 5) | (4, 5) | (9, 0) | (2, 5) |
|---|---|---|---|---|---|---|
| Monte Carlo | 0.134 | 0.067 | 0.082 | 0.065 | 0.100 | 0.109 |
| Theory | 0.134 | 0.067 | 0.082 | 0.066 | 0.100 | 0.109 |

  - One-sided DKW in Monte Carlo: exceedance 0.032 and 0.031, against the nominal 0.05.
- **E. Product certificate (EXPLORATORY, synthetic, not a G2 result, chosen pairs fixed in advance).** 2000 repetitions per cell.
  - Every (k, r) pair had V ≤ its bound within 1 SE. The maximum was 0.103 against a bound of 0.098, with SE 0.007.
  - K = 1, n = 9 (local-PAC gives 64 beams): V = 0.058 / 0.067 / 0.042 with lists of 42.3 / 44.8 / 47.4 beams (τ = 0.15 / 0.5 / 1.0).
  - K = 21, n = 9 with (k, r) = (1, 6): lists 41.6 / 42.1 / 40.6. SC-PAC gives 32.6 / 45.3 / 47.7. The product certificate is better at large τ and worse at small τ.
  - Corrected M2 baseline at n = 19: V 0.060 to 0.068, lists 38.9 / 39.6 / 39.7.
  - Caveat: the best pair per cell was chosen after looking. That choice is not valid, and only fixed pairs are.

## Deviations and ambiguities (literal reading taken)

1. **A3 is refuted, not proved.** Under the §8 kill rule this is a valid outcome. The corrected frontier is reported. No protocol hypothesis changes.
2. **λ_{+∞} := M.** The protocol leaves λ undefined when θ̂ = +∞. Outputting M is the only reading under which "If r > K₂, output M" is consistent, and it matches `scoping/method.md` code.
3. **Source window vs target window.** The protocol says the source window is "the rest of that tower's users", while the target metric uses "non-sweep users". Theorem A is exact only if both exclude the same sweeps (6 fit sweeps + n calibration sweeps). If the source windows include the fit sweeps, the guarantee becomes P(W_t > β + 6/N′_t) ≤ δ (§1). **Recommend that `g2a.py` excludes the fit sweeps from source windows.**
4. **The split must be independent of the data.** The protocol does not say how towers are assigned to I₁ and I₂. A random or index-based split is assumed.
5. **Leave-one-city-out is not covered by (S).** Source towers cluster in threes by city, and the target always comes from an unseen city. That breaks exchangeability of (θ_j, θ_t), and the synthetic check shows V can exceed the bound. The pre-listed city-level fix *is* covered if the cities are i.i.d., the pseudo-target is a random tower of each certification city, and the prior uses cities disjoint from the certification cities. With 7 source cities and a ⌊7/3⌋ = 2 / 5 split at δ = 0.2: r = ⌈0.8 · 6⌉ = 5 ≤ 5, with bound 1/6 = 0.167.
6. **The DKW slack** uses ln(1/δ′), not ln(K₂/δ′) as in `scoping/method.md`. This is tighter and correct, since only the target window is bridged.
7. **Method-note assumption (c), equal windows, is dropped.** It is not needed.
8. **Local-PAC (M2) and the tile design.** Vovk's guarantee for M2 assumes i.i.d. local points relative to the evaluated population. Under the tile design with the window metric, it is approximate. SC-PAC (window version) does not have this issue. This is a note for interpreting H3 and H6, not a change.
9. My scratch check initially implemented M2 with the most conservative k. It was corrected to the protocol rule (the smallest admissible λ) and both values are reported. No protocol code is affected.
