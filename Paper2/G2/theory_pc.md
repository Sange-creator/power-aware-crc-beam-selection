# Product certificate (PC): deployable, fully specified version

Written 2026-12-22. This is a theory note for a later pre-registered protocol (G2-c). It is **not** a G2 result, and it adds no method to G2.

**No real data was read.** No DeepSense, College Ave or DeepMIMO values were used. Every number below is either an exact formula or comes from a **SIMULATED synthetic** tiled-tower model.

**Synthetic model.** Scores are S = clip(⌈exp(μ_j + e_tile + s_j Z)⌉, 1, 64), with:
- μ_j ~ N(2.5, τ²), τ ∈ {0.15, 0.5, 1};
- log-normal tile sizes;
- tile effect SD 0.4;
- N_j ~ U[800, 3000];
- 6 fit sweeps removed by the tile design.

**Scripts.** `/private/tmp/claude-501/s/825986092096/scratchpad/pc/`, files `c1_local.py` … `c7_sharp.py`, `model.py` and `bounds.py`. The scratchpad may be cleared, so the numbers are copied here.

**Notation.**
- β = α + ε, K = number of source towers, n = number of local calibration sweeps, M = 64.
- b_k = P(Bin(n, β) ≤ k−1).
- "k = –" means no local term. Its factor is 1.

## Status

| Item | Status |
|---|---|
| PC-W, the frame (window) theorem, i.i.d. local design matched to the metric | **PROVED** |
| PC-W under SRSWOR of users, with the exact hypergeometric factor | **PROVED** |
| PC-W under the protocol tile design (without replacement, one user per tile), k = 1 | **PROVED** |
| The same tile design, 2 ≤ k ≤ ⌈nβ⌉ | **CONJECTURE** (exact adversarial search found no violation) |
| The same tile design, k > nβ | **FALSE** for the binomial factor (counterexample) |
| Tile design with the user-weighted metric | **INVALID** (synthetic violation 0.20 vs 0.10) |
| Staircase theorem (several pairs, minimum list), exact failure formula | **PROVED**, tight |
| Choosing the pair that minimises the target's list | **INVALID**; the staircase formula is the correction |
| Default rule: a data-free table | **PROVED** valid (any data-free choice is valid) |
| Bounded M, plain non-triviality threshold = c_K(1−β)^n | **PROVED**; this closes the theory.md gap, but the notion is degenerate |
| Bounded M, frontier under the adaptivity class A₀ | **PROVED**, sharp up to a factor of 0.87–0.98 |
| Optimal list length (efficiency) | **OPEN** |
| Clustered towers | **PARTIAL**: exact only for i.i.d. cities with a random tower per city |

## 1. Frame version for the actual pipeline

**Pipeline G′ (the same at every tower j):**
1. Draw 6 fit sweeps with the tile design and build the ranker. This fixes the score S_u of every user.
2. The **frame** F_j is all users minus the 6 fit users.
3. The frame miss is W_j(l) = Σ_{u∈F_j} μ_j(u)·1{S_u > l}, with one of two weightings:
   - user metric: μ = 1/|F_j|;
   - area metric: μ(u) = 1/(T_j·|tile(u) ∩ F_j|), where T_j is the number of non-empty frame tiles.
4. **Sources:** q_j = min{l : W_j(l) ≤ β}. Sources need **no calibration sweeps**.
5. **Target:** n calibration sweeps X_1..X_n from F_t, by a design D matched to μ:
   - (iid-μ): each sweep is an independent μ_t-draw. For the user metric, a uniform user. For the area metric, a uniform frame tile and then a uniform user in it. Repeats are allowed.
   - (wor-user): SRSWOR of users, for the user metric only.
6. **List:** Λ_{r,k} = max(q_(r), X_(n−k+1)), with q_(0) := 1 and X_(0) := 1 (no term).

**Assumptions.**
- **(S):** the K source towers and the target are exchangeable. This is the case for i.i.d. draws from one site law Π, all processed by the same G′.
- **(L):** given the target frame, X is drawn by D.

The binomial factor needs exactly this: **i.i.d. local points from the target frame law μ_t**. Nothing about between-site or spatial structure is needed.

**Theorem PC-W.** Under (S) and (L),

  P(W_t(Λ_{r,k}) > β) ≤ b*_k · (K+1−r)/(K+1),

with
- b*_k = b_k under (iid-μ);
- b*_k = sup_{N ≥ N_min} P(Hyp(N, ⌊βN⌋+1, n) ≤ k−1) under (wor-user).

*Proof.*
1. Failure is equivalent to Λ < q_t, which is equivalent to {q_(r) < q_t} ∩ {C ≤ k−1}, where C = #{i : X_i ≥ q_t}.
2. The event {q_(r) < q_t} is fixed given all frames. Its probability is ≤ (K+1−r)/(K+1) by exchangeability (Theorem A counting; ties only help).
3. Given the frames, C depends only on the target's calibration draw. W_t(q_t−1) > β means the μ_t-mass of {S ≥ q_t} exceeds β. So:
   - under (iid-μ), C ≥_st Bin(n, β⁺);
   - under (wor-user), C ~ Hyp(N, a, n) with a ≥ ⌊βN⌋+1, and the tail is monotone in a.
4. Multiply the two bounds. ∎

The hypergeometric factor is ≤ b_k when k−1 < nβ. It is slightly above b_k otherwise: 0.9166 vs 0.9144 at n = 9, k = 4.

**Protocol tile design** (n distinct tiles, one user each), area metric:
- **k = 1 (PROVED).** P(C = 0) = E∏(1−f_i) over the sampled tiles. By Hoeffding's convex-order theorem applied to exp(Σ log(1−f_i)), this is ≤ (1−ρ)^n ≤ (1−β)^n.
- **k ≥ 2.** An exact DP with adversarial search found no case above b_k for k ≤ ⌈nβ⌉ (CONJECTURE). For k > nβ it found 0.762 > b_3 = 0.738 (n = 9, T = 30 tiles). There the binomial factor is not valid.

**Mismatch warning.** The tile design with the user metric is not covered. On synthetic towers whose big tiles have worse ranks, V = 0.13–0.20 against bounds of 0.067–0.099. Matched designs gave V ≤ bound in every cell checked: 7 cells × 3 designs, 4500 draws each.

**Metric must match the design. Recommendation:** area metric with (iid-tile) for PC, user metric as a secondary analysis with (wor-user).

**Non-sweep user miss.** W_ns(l) ≤ W(l)·N/(N−n). To certify the non-sweep miss at β, run PC at β′ = β(1 − n/N_min).

## 2. Choosing (r, k)

**Staircase theorem (PROVED).** Pick a set P of pairs and output λ = min_{(r,k)∈P} Λ_{r,k}. Define κ̄(R) = the largest k among the pairs in P with r ≤ R, counting "k = –" as k = n+1. Then

  P(fail) ≤ (1/(K+1)) Σ_{R=0}^{K} b*_{κ̄(R)}   (the term is 0 if no pair has r ≤ R).

*Proof.* Failure is equivalent to C ≤ κ̄(R) − 1, where R = #{j : q_j < q_t}. The variable R is stochastically ≤ Uniform{0..K}, and b*_{κ̄(·)} is non-decreasing. ∎

The bound is exact without ties. Monte Carlo matched it to ±0.001 in 5 configurations.

**Minimising the target's list over all individually valid pairs is invalid.** The exact failure is:
- 0.141 at (K = 4, n = 9);
- 0.199 at (16, 9);
- 0.234 at (16, 19).

The staircase formula is the correction. It is tighter than a union bound: 0.199 vs 0.317 at (16, 9).

**Valid ways to choose.**
- (a) Any **data-free** P.
- (b) P chosen only from a prior split I₁ (towers or cities disjoint from the certifying sources and the target), with K = |I₂|. This is worth the split only when K is about 32 or more.

Choosing P from the certifying sources' own values is not covered.

**DEFAULT RULE (pre-register).** P is taken from the table below, at δ = 0.1, M = 64. The pairs were chosen by minimising the synthetic mean list over τ ∈ {0.15, 0.5, 1}. That choice is data-free, so it is valid.
- "64" means output all beams.
- Cell entries are "pairs | bound | synthetic list".
- If no pair is valid, output M.
- Every default k is ≤ ⌈nβ⌉, so the default is also covered by the tile-design conjecture.

ε = 0.1 (β = 0.2):

| K | n = 0 | n = 5 | n = 9 | n = 19 |
|---|---|---|---|---|
| 1 | 64 | 64 | (1,1) \| .067 \| 47 | (0,2) \| .083 \| 42 |
| 2 | 64 | 64 | (1,1) \| .089 \| 45 | (0,2) \| .083 \| 42 |
| 4 | 64 | (4,1) \| .066 \| 50 | (2,1) \| .081 \| 46 | (0,2) \| .083 \| 42 |
| 8 | 64 | (7,1) \| .073 \| 49 | (3,1) \| .089 \| 45 | (0,2)+(8,3) \| .100 \| 39 |
| 16 | (16,–) \| .059 \| 52 | (12,1) \| .096 \| 45 | (5,1) \| .095 \| 44 | (8,1)+(10,3) \| .099 \| 39 |

ε = 0.05 (β = 0.15):

| K | n = 0 | n = 5 | n = 9 | n = 19 |
|---|---|---|---|---|
| 1 | 64 | 64 | 64 | (1,2) \| .099 \| 47 |
| 2 | 64 | 64 | (2,1) \| .077 \| 52 | (0,1)+(2,2) \| .097 \| 45 |
| 4 | 64 | (4,1) \| .089 \| 53 | (3,1) \| .093 \| 50 | (1,1)+(3,2) \| .098 \| 45 |
| 8 | 64 | (7,1) \| .099 \| 52 | (6,1) \| .077 \| 51 | (3,1)+(5,2) \| .098 \| 44 |
| 16 | (16,–) \| .059 \| 57 | (14,1) \| .078 \| 54 | (10,1) \| .095 \| 48 | (7,1)+(9,2) \| .099 \| 45 |

**Fresh-seed validity check (β = 0.2, iid-tile and area metric).** V was 0.051 at (1, 9), 0.071 at (8, 9), 0.071 at (16, 9) and 0.077 at (16, 19). Each is ≤ its bound (SE 0.003–0.004).

## 3. Sharpness at M = 64

- **(i) PROVED.** Restrict to Π on laws with no mass at M. The "unanimity at l₀ = M−1" rule is valid and never trivial when c_K(1−β)^n ≤ δ, and Prop 3.2(b) shows nothing better exists. So the plain threshold is **exactly c_K**. It is reached by a 63-beam list, so the notion is degenerate.
- **(ii) Adaptivity class A₀.** A procedure is in A₀ if Λ ≤ max(max_j q_j, max_i X_i). Every PC or staircase that is not 64 is in A₀.
  - Take Π uniform on Q_s = (1−γ)δ₁ + γδ_s, s ∈ {2..64}.
  - With the target sample all ones, any A₀ rule fails whenever s_t is strictly above every source value.
  - So every valid A₀ rule needs (1−β)^n τ_{K,63} ≤ δ, where τ_{K,N} = N⁻¹ Σ_{i=1}^{N} ((i−1)/N)^K. **PROVED.**
  - PC (K, 1) needs (1−β)^n/(K+1) ≤ δ. The gap factor (K+1)τ is 0.984, 0.976, 0.961, 0.930, 0.871 for K = 1, 2, 4, 8, 16.
  - The minimal n is the same except at K = 4, β = 0.2, where it is 3 vs 4.
  - Monte Carlo on the adversarial Π matched τ(1−γ)^n.
- Sharpness of the list **length** is OPEN.

## 4. Clustered towers (cities)

- **Two-stage population.** The theorem holds for city ~ Π_city i.i.d., then a uniformly random tower within the city.
- **Sources.** Take **one random tower from each of K distinct cities**, none of them the target's city. Fix the seed before looking.
- **What is guaranteed.** This makes the sources and the target i.i.d. from the two-stage law. The guarantee is a frequency over new cities and towers. It is approximate, because the 17 train cities are a convenience set and not random draws.
- **What fails.** Using all 3 towers per city is not covered. Synthetic ICC ≈ 0.9:
  - at n = 0, K = 16: V = 0.074 with clustered sources vs 0.020 with one tower per city (bound 0.059);
  - at n ≥ 5 the local factor hid it (V 0.061–0.076 ≤ bounds), but nothing guarantees that.
- **What K is.** K counts cities. K = 16 needs 17 distinct cities, i.e. leave-one-city-out over 8 + 9 train cities.
