# Theory audit (read-only), 2026-12-22

**Scope:** `Paper2/G0/D4_SKETCH.md` (+ `d4_check.py`, `d4p_check.py`), `Paper2/G2/theory.md`, `Paper2/G2/theory_pc.md`, `Paper2/G2/LIT_FRONTIER.md`.

**How it was done:**
- Every proof was read step by step.
- Constants and bounds were rechecked with small scripts (system python3).
- The scripts are in `/private/tmp/claude-501/s/825986092096/scratchpad/audit/`: `a1*.py`, `num.py` and `scaled.py`. The scratchpad may be cleared, so the key numbers are copied below.
- No DeepSense, College Ave or DeepMIMO data was opened.
- All numerical evidence is **SIMULATED/synthetic** (the D4 single-path ULA model, or exact formulas).

## Summary in plain words

- **The G2 conformal proofs are correct.** This covers Theorem A, Corollaries A-pop and A-2L, Theorem B, Prop 3.1, Prop 3.2, Theorem 3.3, T4, PC-W, the staircase and the A₀ bound. The ties, +∞ and strict-versus-weak steps are all handled properly, and the constants check out exactly.
- **Two claims are stated too broadly, and one D4 claim is wrong:**
  1. **D4/D4′ "valid but loose lower bound" is false (CRITICAL).** The bound is not valid even in the project's own synthetic model. A plain Bayesian search that uses sidelobe power reads fewer beams than the bound allows, and it still hits more than 94% of the time. Assumption A1 ("a far read carries no information") is false for a ULA. The P4/P4′ "PASS" only means that the searches tested did not use sidelobes.
  2. **The coarse/climb baseline in D4 is weak (MAJOR).** The same Bayesian search, with no model, reads about 4–5× fewer beams than coarse/climb. At N = 64 and σ = 5° it also beats the *model-guided* search. Any "learning pays" ratio in D4 is measured against a weak competitor.
  3. **The "(n, K) frontier is exact / sharp" claim does not hold at M = 64 (MAJOR).** A simple scaled certificate is valid, is non-trivial when quantiles are small, and gets below (1−β)^n/(K+1). The lower bound holds only in the scale-free model, or for the restricted class A₀.
- **Novelty risk (MAJOR for an ML venue).** The product certificate combines two classical facts with conditional independence:
  - the exchangeable rank bound (K+1−r)/(K+1);
  - the Wilks (1941) nonparametric tolerance-limit factor b_k.
  The Ramsey step can be replaced by a simple greedy choice. Wilks / tolerance-interval work must be cited.

## Checks that passed (no action needed)

| Item | Check | Result |
|---|---|---|
| Theorem A | Lemma "L_j(θ) ≤ β ⇔ θ ≥ θ_j"; step 2 strict rank; counting \|A\| ≤ K₂+1−r; exchangeability given D₁ | Correct. Ties and +∞ only help. "K₂ ≥ 9" follows from r ≤ K₂ ⇔ K₂ ≥ (1−δ)/δ. |
| Corollary A′ | E[W] ≤ β + δ(1−β) = 0.28 | Correct |
| A-pop | Massart one-sided DKW needs δ′ ≤ 1/2 (stated); m − W = F_win − F | Correct; η = 0.0547 at N′ = 500, δ′ = 0.05. Valid but not tight (see MINOR below). |
| A-2L | {G(θ̂) > δ} = {θ̂ < q}; P(θ_j < q) < 1−δ on the grid | Correct. 0.9²² = 0.098 and 0.9²¹ = 0.109, so K₂ ≥ 22. |
| Theorem B | CRC with B = 1, oracle θ*, monotone in θ | Correct; non-trivial needs K₂ ≥ 9 |
| Prop 3.1 / PC-W | Failure ⇔ {q_(r) < q_t} ∩ {C ≤ k−1}. The local bound is uniform given P_t (or the frames), so the product is E[1_{E1}·P(E2 \| ·)] ≤ b_k·P(E1). | Correct. This is a conditional-independence product, not a union bound. |
| Counterexamples to A3 | 0.8⁹/2 = 0.067, 0.8⁵/4 = 0.082, 0.8⁵/5 = 0.066 | Correct |
| Minimum-K table | (K+1) ≥ 10·0.8ⁿ | Correct arithmetic (but see THEORY-03 on its meaning at M = 64) |
| Prop 3.2 | Π′ contamination construction; unanimity test; c_K = K^K/(K+1)^{K+1} | Correct. Numerical max of (1−p)p^K equals c_K for K = 1, 2, 4, 21 (0.25, 0.1481, 0.08192, 0.017112). e(K+1)c_K = 1.359, 1.208, 1.113, 1.023. |
| Theorem 3.3 (Ramsey) | Λ does not see s_t, so φ(x, y) = P(Λ(x) < y) → 1 as y → ∞; homogeneous colour is top; target is the largest of K+1 with probability 1/(K+1) | Valid. Ramsey is not needed (see THEORY-04). |
| T4 | Beta(n+1−k, k) tail | 0.8⁹ = 0.1342; n = 19: 0.0829; n = 29: 0.0520. The discrete example 0.75⁹ = 0.075 is correct. |
| Staircase | Failure ⇔ C ≤ κ̄(R)−1; R ≤_st Unif{0..K}; b nondecreasing | Correct. (0,2)+(8,3) at K = 8, n = 19 gives exactly 0.099980 ≤ 0.1 (just inside). (8,1)+(10,3) at K = 16 gives 0.09924. |
| Hypergeometric factor | sup_{N≥700} P(Hyp(N, ⌊βN⌋+1, n) ≤ k−1) vs b_k | Hyp ≤ Bin for every k−1 < nβ checked (β 0.2 and 0.15; n 5, 9, 19). Hyp > Bin only above nβ, as stated. |
| Tile design, k = 1 | Hoeffding convex order on exp(Σ log(1−f_i)) | Correct. g2c.py uses i.i.d. tiles (with replacement), so the k ≥ 2 conjecture is not needed there. |
| A₀ gap factor | (K+1)·τ_{K,63} | 0.984, 0.976, 0.961, 0.930, 0.871 (as stated) |

## THEORY-01 (CRITICAL): the D4/D4′ lower bound is not valid, even on the synthetic model it was built for

**Where:**
- `D4_SKETCH.md:15` (A1);
- `:22` (Lemma 1);
- `:83` and `:153` (P4 and P4′ "PASS");
- `:156` ("a valid but loose lower bound");
- `:100` (F3: "supports a theory built on A1").

**What is wrong:**
- A1 says that a read outside every good beam's main lobe gives no information about where G is.
- For a ULA this is false. The Dirichlet-kernel sidelobe envelope, 1/(N sin²(πx/2)), is a known, decreasing function of the angular offset. In `d4_check.single_path` it sits above the 25 dB floor over most of the span.
- A1 is also stated *marginally*, but Lemma 1 needs the *joint* law of all pre-touch reads to be free of G. Even a correct marginal A1 would not give Lemma 1.

**Evidence (SYNTHETIC, the same model as d4p_check: K = 4N, ±60°, 1 dB log-normal read noise, θ* uniform):**
- The policy: start at the centre beam, keep a grid posterior over θ*, read the beam most likely to be good, and stop when the posterior chance that a good beam has already been read is at least 0.3. 3000–6000 requests per N.

| N | model-free B′ (d4p_check.txt) | Bayesian sidelobe search: mean reads | success | coarse/climb |
|---|---|---|---|---|
| 16 | 4.47 | **3.66** | 0.954 | 14.9 |
| 32 | 7.96 | **5.07** | 0.948 | 23.9 |
| 64 | 14.64 | **7.33** | 0.946 | 37.6 |

- The bound says no policy with P(miss) ≤ 0.10 can average fewer than B′ reads. This policy does, with miss of about 5%.
- So P4′ "PASS" only shows that coarse/climb, guided search and the list never exploit sidelobes.

**What it affects:**
- the §5/§7 verdicts that the bound is "valid";
- the plan to keep D4 as "a valid but loose lower bound" characterisation section (§7);
- F3;
- any paper text citing B or B′ as a lower bound.

**Fix:**
- Withdraw the "valid lower bound" wording.
- A valid bound needs an information-theoretic argument that counts what each noisy read reveals, for example a Fano or noisy-20-questions bound in the style of Tsiligkaridis et al. Or it needs an explicit noise model in which sidelobes really carry no information.
- Alternatively, drop D4 as theory.

## THEORY-02 (MAJOR): the D4 search comparators are far from optimal

**Where:**
- `D4_SKETCH.md:85` (P1);
- `:97–98` (F1, F2);
- `:154` and `:160` (P2′ and the guided-search claims);
- `d4p_check.txt` (coarse/climb 14.9 / 23.9 / 37.6; guided at σ = 5°: 6.9 / 8.3 / 14.9).

**Evidence (SYNTHETIC; table above):**
- The model-free Bayesian search reads 3.7 / 5.1 / 7.3 beams. That is 4–5× fewer than coarse/climb, and it grows about 1.4× per doubling of N.
- At N = 64 it beats the **model-guided** search at σ = 5° (7.3 vs 14.9) and σ = 10° (vs 26.9), and it is about level at σ = 2° (vs 7.9).
- In the single-path model, a σ = 5° position model is therefore worth *less* than physics-aware search with no model at all.

**What it affects:**
- the "guided/coarse = 0.40" saving;
- the F1 design rule "σ ≲ 2–3° for a ≥30% saving";
- the P1 scaling claim (1.6× per doubling).

**Fix:**
- Add a standard physics-aware baseline: hierarchical or compressive beam alignment, or ML/Bayesian sidelobe search.
- Test it on DeepMIMO, where multipath may weaken sidelobe information. Measured towers have only 64 powers, so the test is possible there too.
- **Caveat:** the single-path synthetic model is the most favourable case for sidelobe search.

## THEORY-03 (MAJOR): the "(n, K) frontier is exact / sharp" claim is a scale-free statement; at M = 64 it can be beaten

**Where:**
- `theory.md:14` (status: "necessary for any procedure that never returns an infinite list");
- `:167` ("the frontier is exactly n·ln(1/(1−β)) + ln(K+1) ≥ ln(1/δ)");
- `:177–181` (minimum-K table);
- `theory_pc.md:35` (A₀ "sharp");
- `REPORT_G2c.md` ("Theory (proved): ... the lower bound");
- `LIT_FRONTIER.md:50` ("no procedure that always returns a finite list can do better").

**What is wrong:**
- With M = 64, every list is finite, so "never returns an infinite list" puts no restriction on the actual problem.
- Theorem 3.3 needs unbounded scores.
- The A₀ result restricts to rules with Λ ≤ max(max q_j, max X_i). That class excludes any rule that inflates past the observed values.

**Counterexample (exact, M = 64):** the scaled certificate Λ_c = min(64, c·max(q_1, X_(n))), with K = 1.
- Failure needs both c·q_1 < q_t and X_(n) < q_t. Given P_t, the second has probability ≤ (1−β)^n.
- The relation "b > c·a" is a strict partial order. By Motzkin–Straus on its comparability graph, max over Π of P(q_t > c·q_1) = (1 − 1/L)/2, where L is the longest chain in {1..64}.
- With c = 2, the chain is 1, 3, 7, 15, 31, 63, so L = 6. Worst failure ≤ (5/12)·0.8⁹ = **0.0559**, against the claimed necessary 0.8⁹/2 = 0.0671.
  - A Monte Carlo run on the chain adversary gave 0.0555.
  - Random search over Π found nothing above 0.378 < 5/12.
- With c = 8: 0.0336.
- At δ = 0.1, K = 1, c = 8 is valid at n = 6 (0.8⁶/4 = 0.066). The table says K = 1 needs n ≥ 9.

**What this means:**
- Scaled rules are non-trivial only when quantiles are small. For c = 2 that means max ≤ 31. For realistic towers, with q around 20–40, they usually give 64.
- So the practical message survives. The claims "exact frontier", "matching lower bound" and "minimum K" do not, as general statements at M = 64.
- At bounded M, the right object is a **validity–list-length trade-off**, which is the efficiency question already marked OPEN.
- Wording: theory.md:14 says c_K(1−β)^n ≤ δ is "necessary and sufficient for any non-trivial behaviour". That is true only for "non-trivial with probability 1 under some Π". Non-triviality with positive probability is always possible (ρ small).

**Fix:**
- Scope the lower bound explicitly: scale-free, or class A₀.
- State the scaled-rule example.
- Do not claim "sharp" or "exact" at M = 64.

## THEORY-04 (MAJOR, novelty risk for ICML): the product frontier is the intersection of two classical tests

**Where:** `theory.md:216`, `LIT_FRONTIER.md:34–50`.

**Assessment:**
- b_k = P(Bin(n, β) ≤ k−1) is exactly the failure probability of the Wilks (1941) one-sided nonparametric tolerance limit: the k-th largest of n draws is a β-content upper limit. Vovk 2012 restates it for conformal prediction.
- (K+1−r)/(K+1) is the classical exceedance probability of an order statistic under exchangeability.
- The product holds because the Wilks bound is uniform over P_t. So the proof is two lines.
- Theorem 3.3's Ramsey step is not needed. Λ cannot see s_t, so φ(x, y) = P(Λ(x) < y) is monotone in y and tends to 1. A greedy sequence (pick the next h above the (1−1/L)-quantile of Λ over all K-subsets already chosen) gives the homogeneous set directly. Calling it "Ramsey-type" makes it sound deeper than it is.
- c_K belongs to a degenerate regime: 63-beam lists, by theory_pc's own account.
- The parts that may be new and useful are:
  - the explicit two-budget (n, K) trade-off;
  - the staircase correction for choosing pairs;
  - the frame/design-matching results (iid-tile with the area metric).

**Fix:**
- Cite Wilks 1941 and the tolerance-region literature, for example Krishnamoorthy & Mathew 2009 and work on tolerance limits for random-effects (one-way) models.
- Cite Learn-then-Test (Angelopoulos et al.) for choosing several (r, k) pairs.
- Present the result as a short, clean lemma inside a wireless paper (TWC/TCCN), not as an ICML theory contribution.
- For the city-shift failure, the standard tool is f-divergence-robust conformal (Cauchois et al., "Robust validation"). It applied at the site-rank level is the principled form of "inflate r", which G2-d plans.

## MINOR

- **THEORY-05 (MINOR), A-pop slack:** DKW is uniform over l, but λ̂ is independent of the target window given P_t. An exact binomial (Clopper–Pearson) bound at the single λ̂ is valid and roughly halves the slack: about 0.021 instead of 0.039 at N′ = 1000, δ′ = 0.05, β = 0.2.
- Not counted as a finding:
  - the tile-design k ≥ 2 conjecture (g2c uses iid tiles);
  - the target-only-from-fresh-cities exchangeability break (already reported in REPORT_G2c).
