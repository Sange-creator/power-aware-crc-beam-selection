# REVIEW_G2c: adversarial review of G2-c (product certificate)

Reviewer role: ICML area chair plus TWC reviewer. My aim was to refute the result. Written 2026-12-22, after the runs.

**Inputs.** PROTOCOL_G2c.md (7162b6f), theory_pc.md, g2c.py, g2c_real.py and their outputs.

**What I did not touch.** I opened no locked or test data: no DeepSense 5/6/8/9, no College Ave, no DeepMIMO test city. I did not edit or commit anything except this file.

**Labels.** The 17 DeepMIMO cities are **SIMULATED**. DeepSense groups A, B and E are **MEASURED** and descriptive only.

**Scratch files** (re-implementation, not project records): `/private/tmp/claude-501/s/825986092096/scratchpad/rev/reimpl.py`, `/private/tmp/claude-501/s/825986092096/scratchpad/rev/evalr.py`.

## Verdict

- **No code bug was found.**
- **The pre-registered C1 FAIL stands.** Under §8 that means no method claim, so the §8 decision is confirmed.
- **The failure is less narrow than the implementer's note suggests.** On the 27 fresh towers, the point estimate of V is above the bound in **17 of 27** non-64 cells. The rule "≤ bound + 2SE" fails in only 2 of them.
  - At ε = 0.05 the excess is not noise. With the local sweep draw averaged out exactly, the frame V is still above the bound: 0.103 vs 0.095 at K16/n9, and 0.082 vs 0.077 at K8/n9.

## 1. Line-by-line check against the protocol and theory_pc.md (g2c.py)

| Item | Finding |
|---|---|
| PC rule | `pc_lambda` computes min over pairs of max(q_(r), X_(n−k+1)), with q_(0) = X_(0) = 1 and k = "–" meaning no local term. `xs[n-k]` is the k-th largest. This matches theory_pc.md §1–2. OK |
| Pair-set semantics | A min over the listed pairs, with the bound taken from the staircase formula: κ̄(R) is the largest k among pairs with r ≤ R, "–" counts as n+1, and a term is 0 when no pair applies. OK |
| Table | All 27 non-64 cells match PROTOCOL §4 exactly. My independent staircase code reproduces every bound I checked: .0671, .0895, .0805, .0895, .0947, .0588, .1000, .0992, .0655, .0772, .0954, .0976. Each "64" cell has no valid single pair. OK |
| Area metric | μ(u) = 1/(T·\|tile ∩ F\|), with T the number of non-empty frame tiles. W(l) = Σ μ·1{S > l}. q_j = min{l : W_j(l) ≤ β} on the frame (all users minus the 6 fit users). OK |
| i.i.d. tile draws | 19 draws: a uniform frame tile with replacement, then a uniform frame user in it. The first n draws are used, so the n-sets are nested, which is fine. OK |
| Sweep users excluded | m_t is the area miss over the frame minus cal[:n]; tiles are re-weighted after exclusion. Fit users are already excluded. OK |
| Sources | Sources are K distinct cities drawn uniformly from the 16 cities other than the target's, then a uniform tower in each. Each source uses its own pipeline draw, independent of the target's. OK |
| Fresh set | FRESH_CITIES is exactly the 9 cities named in §3. Primary cells and the bootstrap are restricted to them (9-city cluster bootstrap, 1000 resamples). OK |
| Leakage | None found. The table is data-free. Target data enter only through the n sweeps; q_t and M8 are used only for diagnostics and reference. M6's prior comes from the I1 sources. |
| M1 / M2 / DU / M3 / M6 | Each matches its §4 definition. Logged deviations 3–7 are reasonable and do not affect any verdict. |
| Data opened | Only `Sim/out/deepmimo/<17 train cities>`. |

**Minor points (none changes a verdict):**
- The noise-floor median is taken over all users, before the no-path users are dropped. This is the same as in g2a.
- The SE resamples target cities only. The 16-city source pool is fixed, so source-city uncertainty is not in the SE, and the SE is optimistic for a super-population claim.

## 2. Independent re-implementation

My re-implementation shares no code with g2c.py or g2a.py:
- I wrote my own tiles, fit draw, ranker (argsort ranking), area miss, PC, M1, M2 (direct search), DU, staircase bound and bootstrap.
- Only the seeds were copied, so that the draws are the same.
- Scope: 64 beams, area metric, all 51 towers. Runtime 80 s, peak 0.29 GB.

**Row-level check:** 81,600 rows (PC, M1, M2, DU) match g2c_results.csv.gz with **0 λ mismatches**. The miss values agree within 5e-6, the CSV rounding.

| Cell (fresh 27, 64 beams, area) | g2c_summary | Mine |
|---|---|---|
| M1 n9, ε = .1: V / list | .132 / 39.2 | .132 (SE .008) / 39.2 |
| M1 n9, ε = .05: V | .212 | .212 (.010) |
| PC K1/n9: V / list | .073 / 41.5 | .073 / 41.5 |
| PC K4/n9: V | .099 | .099 (.008) |
| PC K16/n9: V / list | .110 / 39.7 | .110 / 39.7 |
| PC K8/n19: V / list | .084 / 35.3 | .084 / 35.3 |
| PC K16/n0 = DU K16: V / list | .058 / 44.1 | .058 / 44.1 |
| M2 n19, ε = .1: list | 37.8 | 37.8 |
| PC ε = .05 K2/n9: V / list | .081 / 44.4 | .081 / 44.4 |
| PC K4/n9, all 51 pooled: V | .083 | .083 |

I also reproduced the factor decomposition. For fresh targets, P(R ≥ 2) at K4 is .664 against a theory value of .600, and P(C = 0) at n9 is .132 against b_1 = .134.

## 3. Checks of C1–C5 and §8

- **C1 FAIL: confirmed.** K4/n9 gives .099 against bound + 2SE = .097–.098, and K16/n9 gives .110 against .109.
- **C2 PASS: confirmed.** The trivial fraction is ≤ .02 in every cell.
- **C3 FAIL: confirmed.**
  - Part (a) fails: 39.7 is not ≤ 36.4.
  - Part (b) passes, but trivially. At n = 19, PC (0,2), M2 and M1 all output the 2nd-largest sweep score, so they are the same rule for K ≤ 4. Part (b) is not evidence of efficiency.
- **C4 PASS: confirmed** (+2.3 and +0.8 beams). The pass is mechanical: at n = 9, M1 is X_max and PC (1,1) is max(q_(1), X_max), which is always ≥ M1. The result is moot under §8.
- **C5 PASS: confirmed.** .212 > .120.
- **§8 decision.** C1 failed, so: no method claim, diagnose, write a new protocol. **Confirmed.**

**Exploratory diagnosis by the reviewer (added after seeing the results; no pass/fail).** I computed a Rao-Blackwellised frame V: 1{q_(r) < q_t}·(1 − W_t(q_t − 1))^n, which is exact over the local sweep draw.

| Cell | ε = 0.1 | | | ε = 0.05 | | |
|---|---|---|---|---|---|---|
| | RB | empirical | bound | RB | empirical | bound |
| K4/n9 | .0814 | .0985 | .0805 | | | |
| K16/n9 | .0951 | .1096 | .0947 | .1028 | .1111 | .0954 |
| K8/n9 | | | | .0816 | .0956 | .0772 |

- **At ε = 0.1**, the source-rank excess is about 0.001. The C1 failures there are mostly local-draw noise, and one draw is shared across all K, so the cells are strongly correlated.
- **At ε = 0.05**, the source-rank excess is real for these 9 cities.
- **Over all 51 towers** (an exactly exchangeable finite-population design), RB ≤ bound in all 8 cells I checked.
- **Are the fresh cities systematically harder?** Mean q per city is 25.1 for fresh vs 20.9 for G2-a. A city-level permutation test gives one-sided p = .07, driven by Columbus (7.1), Chicago and Philadelphia. So chance and real shift cannot be told apart.
- **Reading.** The guarantee is marginal over the draw of the target city. A fixed group of target cities that is harder than the source pool breaks it, which is the deployment-shift case this paper is about.

## 4. MEASURED script (g2c_real.py)

- **Blinding is OK.**
  - `calibrate.load` asserts that no locked scenario is loaded, and GROUPS is {1,2}, {3,4}, {7}.
  - Calibrated GPS is used for 3 and 4.
  - College Ave is never referenced.
- **The l2 pipeline is reused faithfully:**
  - the same `calibrate.load`, with no lag fix, matching the l2 main run;
  - `w6.one_per_sequence`[:6] for the fit;
  - the `w6.profile("lookup")` ranker;
  - `w6.labels` scores on raw power.
- **Area analogue.** Sequence = tile; sweeps are i.i.d. (uniform sequence, then uniform sample); m_t excludes fit and sweep samples; q_j is computed on the frame. OK.
- **Caveats:**
  - **Pipeline mismatch.** The simulated pipeline adds a −25 dB noise floor; the measured one uses raw power. The scripts do not share one pipeline.
  - **Per-tower split rates are not the guaranteed quantity.** The 200-split fail rate on one tower estimates P(fail | site), which the theorem does not bound by δ.
    - For any fixed site, the valid conditional statement is P(fail | site) ≤ b_k: .134 at β = .2 and .232 at β = .15. Every measured rate is below these.
    - Calling B's ε = .05 rate (.115 vs .077) a violation would be a mistake. So would citing M1's .12 on B as "above δ", since it is within 1 SE.

## 5. What the paper may and may not claim

**May claim:**
- Theorem PC-W, the staircase formula and the A₀ lower bound, as theory, under stated (S) and (L).
- A matched-design requirement, backed by synthetic evidence.
- That the implementation was reproduced independently.
- A pre-registered negative result: local marginal conformal (M1) is not per-site valid at ε = .05 (V = .21, SIMULATED).
- That PC was pre-registered, tested and **failed** its validity test on 9 held-out simulated cities. The diagnosis (source–target shift and correlated noise) may be reported, labelled exploratory.
- For any fixed site, P(fail) ≤ b_k (a consequence of the proof).

**May not claim:**
- That "PC is valid on realistic towers" or that "1 tower + 9 sweeps suffices" empirically.
- Any efficiency or advantage claim. C3 failed, and C4 is mechanical and moot.
- The all-51 pooled result as confirmation. It is post hoc and includes towers already seen.
- Any measured-data validity.
- That a tower-level "per-site guarantee" is conditional on the site; δ includes the draw of the site.

## 6. Top 3 reviewer risks

**TCCN/TWC:**
1. Validity rests on SIMULATED data and failed there. There are only 3 measured towers.
2. Practical value is small. Lists of about 40 of 64 beams against an oracle of 36.5 give little sweep saving. The area metric with i.i.d. tile sweeps, including repeat visits to the same tile, is an operationally odd design.
3. The simulated and measured scoring pipelines differ (noise floor vs raw power), and the 10 m tile definition is arbitrary.

**ICML:**
1. Novelty. The result is two known factors multiplied: Duchi et al. 2024 Thm 2 and Vovk 2012. The lower bound applies only to a degenerate notion (a 63-beam list at M = 64).
2. Assumption (S), exchangeable sites, cannot be tested, and the paper's own held-out cities violated the bound in 17 of 27 point estimates. A reviewer will call the guarantee fragile under exactly the shift the paper targets.
3. Efficiency is open: no optimality, PC ≥ M1 by construction, and the multiplicity of the C1 test is not handled.

**For the new protocol:**
- Use leave-one-city-out over all cities, with the Rao-Blackwellised V.
- Use a multiplicity-aware C1.
- Report shift-robust variants, for example a margin on the rank factor.
- Confirm on unseen test cities, which needs user approval.
