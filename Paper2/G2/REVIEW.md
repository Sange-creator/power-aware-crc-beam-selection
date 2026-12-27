# G2-a adversarial review (ICML area chair + IEEE TWC reviewer stance)

Written 2026-12-22. Reviewer role: try to refute. Scope: `g2a.py` against `PROTOCOL.md`, `summary.txt`/`results.csv.gz`, `theory.md`, `L3_AUDIT.md`. All G2-a numbers are **SIMULATED** (DeepMIMO v4, 24 towers), development evidence. No DeepSense 5/6/8/9 file and no DeepMIMO test city was opened. Nothing downloaded, committed or pushed. The only file written is this one. Check scripts: `/private/tmp/claude-501/s/825986092096/scratchpad/review/indep.py` and `tilew.py` (scratchpad, may be cleared).

## 0. Verdict in one paragraph

The code does what the protocol says, apart from the deviations the implementer declared. I found no bug, leakage or wrong quantile index. An independent re-implementation matched all 2,520 primary rows it compared exactly. The pre-registered outcome (H1 PASS, H2 FAIL, H3 FAIL, H4 FAIL, H5 PASS, H6 PASS → frontier/characterisation paper, no efficiency claim) stands. Three caveats weaken it: H1 is empirical only, because the leave-one-city-out design is not covered by Theorem A; H5 is true by construction; and H2 is confounded by a mismatch between how sweeps are sampled and how miss is measured. On the theory side, Theorems A and B are correct but not new. The T3 product frontier looks correct and is the only candidate for a top-venue contribution. Its novelty has not been checked, and it shows that the proposed method (SC-PAC) is not frontier-optimal. L3: no blinding violation found.

## 1. Independent verification

| Check | Result |
|---|---|
| Re-implementation from scratch of M1–M6 and M8 (own argsort scoring, own ECDF/λ_θ loop, scipy binomial, own certification and CRC; same RNG streams for draws, split and M4 points), primary setting, reps 0–2, all 24 towers, all n | **2,520 / 2,520 rows identical** (list λ and window miss) |
| Tile design: fit and calibration sweeps are in distinct 10 m tiles | assert held for all 72 tower×rep draws checked |
| Summary means recomputed from `results.csv.gz` | V(M6, n=9) = 0.0683, V(M1, 9) = 0.0967, V(M3) = 0.1042, V(M4) = 0.140; mean lists 37.80 / 35.76 / 35.42 / 37.67, all as in `summary.txt` |
| City-cluster bootstrap SE, own code (2,000 resamples) | M6 n=9: 0.0196 (reported 0.020); M3: 0.0353 (0.036); M1 n=9: 0.0134 (0.013); M4: 0.0348 (0.035) |
| M1 = M2 at n = 19, 29 | confirmed by hand: P(Bin(19, 0.2) ≤ 1) = 0.083 ≤ 0.1 < P(≤ 2) = 0.154, so the 18th order statistic = ⌈0.9·20⌉; P(Bin(29, 0.2) ≤ 2) = 0.052 ≤ 0.1 < P(≤ 3) = 0.140, so the 27th = ⌈0.9·30⌉ |
| r index | K = 21 → K₁ = 7, K₂ = 14, r = ⌈0.9·15⌉ = 14 = K₂, so θ̂ = the **maximum** of the 14 source critical levels; exact bound 1/15 = 0.067 |
| `PROTOCOL.md` unchanged since commit b3cad3a | `git diff HEAD` is empty |

Line-by-line protocol fidelity (`g2a.py`):
- **M1** (l.140): k = ⌈0.9(n+1)⌉, M if k > n. OK.
- **M2** (l.146): the smallest λ with BinCDF(#{S > λ}; n, 0.2) ≤ δ. OK.
- **M3** (l.255): pooled over all source window scores, weighted by user. Literal; deviation 2.
- **M4** (l.256–260): one point per source tower, then conformal. **This is not `Letter/l2_runs.ghcp_cutoff`** (deviation 1; see MAJOR-5).
- **M5** (l.215): (ΣL + 1)/(K₂ + 1) ≤ α on I₂ only. OK.
- **M6**:
  - split is a data-independent permutation (l.239);
  - prior from I₁ windows only (l.248–250);
  - moment c at the pooled 0.9 quantile, clipped to [0.5, 1000] (l.175);
  - λ_θ on the 201-point grid, with F_post(M) = 1 (l.186);
  - certification on I₂ only: pseudo-target local sample = that tower's own first n calibration sweeps (same tile design, same lookup ranker from its own 6 fit sweeps), window = the same complement as the target's (l.263–267);
  - θ̂ = r-th smallest, +∞ → M (l.206).
  - OK.
- **M7** = M6 at n = 0 with the same split. OK.
- **M8** = smallest λ with window miss ≤ α. OK.
- **Leakage:**
  - The target's window and calibration sweeps never enter any source quantity.
  - The prior towers (I₁) never enter certification.
  - Local sweeps and windows are disjoint for every tower.
  - The fit sweeps are removed from source windows too (fixes theory.md Deviation 3).
- **Population miss** excludes the 6 fit sweeps and all 29 pool sweeps, not just the n used (deviation 3). This is negligible: ≤ 35 users out of ≥ 2,101.

## 2. Issues

### FATAL
None found for the correctness of the G2-a numbers or of the §7 decision.

### MAJOR

**MAJOR-1. Theorem A does not cover the experiment. H1 is empirical evidence only, and validity is uneven across towers.**
- Assumption (S), i.i.d. towers, fails twice: the 24 towers are a fixed finite set, and they are clustered by city. The summary reports ICC(1) = 0.58 (64 beams), 0.56 (256 beams) and 0.55 (popularity).
- With 3 towers per city, the effective number of independent sources is about 21/(1 + 2·0.58) ≈ 10, so the effective K₂ is about 6–7, below the 9 that Theorem A needs.
- The theorist's synthetic check reproduced this: V = 0.127 against a bound of 0.091 under clustering.
- Per held-out city, V(M6, n=9) is 0.15 for both Houston and San Francisco, against δ = 0.1.
- Per tower, the rate over reps reaches **0.36 (Houston BS2)** and **0.32 (San Francisco BS2)**. This is from my recomputation of `results.csv.gz`.
- The guarantee is site-marginal (averaged over random site draws), so this does not refute H1. The paper must still say plainly that the guarantee is *not* "for each tower", and that the LOCO evaluation sits outside the theorem.

**MAJOR-2. The H1 pass rule has little power.**
- δ + 2·SE is 0.127–0.142, so a true V as high as about 0.13 would still "pass" with 8 clusters.
- The point estimates (0.058–0.068) are reassuring. V(M6, n=9) = 0.068 is right at the exact bound 1/15 = 0.067, so there is no slack.
- Report H1 as "consistent with the bound", not "validated".

**MAJOR-3. Sweeps are tile-weighted but the miss is user-weighted. This confounds H2, M2 and H6.**
- Local sweeps are one user per 10 m tile, which is uniform over tiles. The population miss is uniform over users.
- At the user-weighted oracle λ (rep 0, `tilew.py`), the tile-weighted miss differs from the user-weighted miss by −1.7 to **+4.2 pp** (Santa Clara BS1: 0.096 vs 0.137; New York BS1: 0.088 vs 0.128). The mean is +0.8 pp.
- Effects:
  - Local methods calibrate on a harder distribution than they are scored on. This adds to the tie effect in making M1 conservative (mean miss 0.083 vs 0.1).
  - It likely helps explain why H2 failed narrowly (0.097 vs 0.1).
  - Vovk's guarantee for M2 is not formally valid here (theory.md Deviation 8 agrees).
- SC-PAC and site-CRC are unaffected, because sources and target share the design.
- For G2-b, pre-register either simple random sweeps or a tile-weighted metric.

**MAJOR-4. H5 is true by construction.**
- "M6 trivial iff K₂ < 9" and "M4 trivial iff K < 9" follow from r = ⌈0.9(K₂+1)⌉ > K₂ and from the M1 rule. `self_checks()` asserts both before any data is read.
- H5 PASS is a code check, not a finding. It must not be presented as empirical support for a "source-count threshold".
- The informative part of the K-scaling is that V(M6) at K = 15 is 0.084–0.087, close to its exact bound 1/11 = 0.091.

**MAJOR-5. M4 is not GHCP.**
- The protocol says "as implemented in `Letter/l2_runs.py`". The code instead uses the Dunn–Wasserman–Ramdas-style "one random point per group" conformal rule.
- `ghcp_cutoff` weights all points of each group and holds out a j₀ group, so its behaviour, including the K threshold, differs.
- The implementer chose this to keep H5 coherent. It is declared, but the paper must not label M4 "GHCP (Mallick et al.)".
- Verdict impact: none. H3 fails on M1 and M3 alone, and H4 does not involve M4.

**MAJOR-6. The headline method is dominated in theory, and its practical gain is small.**
- T3 (theory.md Prop. 3.1 and Thm 3.3) shows SC-PAC is strictly inside the feasible (n, K) region:
  - SC-PAC needs K ≥ 14 at every n;
  - the elementary product certificate max(q_(r), X_(n−k+1)) needs only K ≥ 1 at n = 9.
- Empirically, M6's lists at n = 9 (37.8 beams) are longer than both
  - pooled borrowing (35.4 beams, V 0.104, no guarantee), and
  - local conformal (35.8 beams, V 0.097, marginal guarantee only).
- The oracle list is 29.7 of 64 beams (46% of the codebook), because the training-free ranker is weak (G1-a NO-GO). So even ideal calibration saves only about half of a full sweep.
- A TWC reviewer will ask what 38 of 64 beams buys over a full sweep. An ICML reviewer will ask why the proposed method is not the frontier-optimal one.

**MAJOR-7. The novelty of the only strong theory piece is unverified.**
- I agree with theory.md that Theorem A, Theorem B, A-2L and T4 have low or no novelty (Fisch 2021, Meta-PAC, CRC, Vovk 2012, DWR, Lee–Barber–Willett).
- Before any claim, the T3 product frontier and its Ramsey lower bound must be checked against at least:
  - multi-environment predictive inference (Duchi et al., 2024; it studies new-environment coverage with lower bounds);
  - training-conditional impossibility results (Bian & Barber, 2023);
  - Lee–Barber–Willett hierarchical lower bounds;
  - PAC prediction sets for meta-learning (Park et al.).
- The product certificate is elementary: two independent valid tests multiplied. Its weight at an ML venue rests on the matching lower bound and the bounded-M constant c_K.

### MINOR

- **MINOR-1. The SE is probably optimistic.**
  - A bootstrap over 8 clusters underestimates variance.
  - Each tower's draw in rep r is both a target row and a source for the other 7 cities' targets, so city clusters are not independent. The bootstrap ignores this.
  - This affects every δ + 2·SE rule. The sign of the effect on H3 and H4 is ambiguous.
- **MINOR-2. H2 sits at the edge.** V(M1, n=9) = 0.097 with SE 0.013 cannot be told apart from 0.1. FAIL by rule stands, but the paper may claim neither "local conformal is invalid per site" nor "valid per site" at ε = 0.1. At ε = 0.05 (descriptive) it is 0.177.
- **MINOR-3. H6 hides a trade-off.** M6 is shorter than M2 at n = 19 and 29 (33.8 vs 33.4, 31.3 vs 32.7), but its V is higher (0.062 vs 0.050 / 0.027) and so is its mean miss (0.084 / 0.094 vs 0.083 / 0.082). It spends the validity margin rather than being more efficient.
- **MINOR-4. M7 naming.** M7 is called "Meta-PAC-style", but it is site-marginal. The true two-level Meta-PAC (Corollary A-2L) is trivial at K₂ = 14.
- **MINOR-5. M3 weighting.** M3 pools by user count, so large towers (Houston, Santa Clara, about 17–19k users) dominate small ones (Chicago BS2, 2.1k). A tower-equal mixture could give a different V(M3), and H4 is borderline (0.104). Literal reading kept; report it as a sensitivity.
- **MINOR-6. Theory: window vs law.**
  - Corollary A-pop and T3 assume (P), i.i.d. users given the site law. The tile design violates this.
  - Prop. 3.1 treats source quantiles q_j as known laws. A window-version statement, with q_j from finite windows, should be written before any use on data.
- **MINOR-7. Theory: wording.**
  - Prop. 3.2(a) says the worst case "equals" ρc_K(1−β)^n and then "approached but not attained". Use "supremum".
  - "The frontier is exactly …" holds only in the scale-free model with never-infinite lists. At M = 64 it is OPEN, as the scope note says. Keep that qualifier in any abstract.
- **MINOR-8. L3 GPS quality wording.** The audit says "fix type 3". The data have fix type 0 on 55 / 63 / 68 non-interpolated rows (1.4–1.7%) and NaN on the interpolated rows (about 9%). This is a small inaccuracy and not a blinding issue.
- **MINOR-9. Missing outputs and records.**
  - `REPORT.md` (protocol §10) is not written.
  - `docs/LOG.md` and `docs/DECISIONS.md` are not updated (CLAUDE.md rule 8). The decision row (§7) needs a dated D-entry.

## 3. Theory review (`theory.md`)

- **Theorem A:** correct.
  - The monotonicity lemma is right.
  - The strict-rank counting, |A| ≤ K₂+1−r, is right.
  - Ties, the grid and +∞ only help.
  - Unequal window sizes and any shared design are covered.
  - The only gap is the one stated: (S) does not hold for the experiment (MAJOR-1).
- **A-pop:** correct under (P), including the one-sided Massart bound, which needs δ′ ≤ 1/2. Dropping ln K₂ is right, since only the target window is bridged.
- **A-2L:** correct (q-argument). K₂ ≥ 22 is right.
- **Theorem B:** correct (standard CRC: θ̂ ≥ θ*, then exchangeability). The population version needs (P).
- **Prop. 3.1:** correct. Given P_t, the local-sample event is independent of the sources, so the product holds. I checked by hand the K = 1, n = 9 counterexample: 0.8⁹/2 = 0.067.
- **Prop. 3.2(b):** correct. The mixture construction keeps the input law equal to Π's on the bad event.
- **Thm 3.3:** correct as far as I can check. With target sample 1ⁿ, Λ does not depend on y, so φ_σ increases to 1 in y. Ramsey gives uniformity over the source configurations. Uniform Π_N on H then gives the bound.
- **A3 refuted:** agreed.
- **Consequence for the paper:** the protocol's own theory deliverable undercuts the protocol's method. This is not a flaw in the review process. It should be stated openly, and any frontier-optimal method needs a new protocol.

## 4. L3 audit (`L3_AUDIT.md`): blinding

**No violation found.**
- `l3_audit.py` reads the CSV header for names only.
- It then reads `usecols=ALLOWED`. The allowed list contains no beam, power or modality column, and a regex assert enforces this.
- `data/deepsense/extract/` contains only the CSVs, the unit 1 and unit 2 GPS text files and `resources/`. There is no mmWave or `pwr` file (checked with `find`).
- Tower positions for 5, 6, 8 and 9 come from `Week8/audit.txt`, so no locked file was opened.
- `unzip -t` decompresses every member, mmWave included, to check CRCs. No values are read or printed, so I do not count this as a read. It should be disclosed as such.
- The zips are user downloads, symlinked from `~/Downloads`.
- The grouping recommendation is sound: one College Ave site, a sequence-level bootstrap, and {32, 33} vs {34} only as a sensitivity check.

## 5. Hypothesis verdicts

| H | Reported | Stands? | Note |
|---|---|---|---|
| H1 | PASS | **Stands (weak)** | V 0.058–0.068 ≤ 0.127–0.142. Empirical only: LOCO is outside Theorem A, and two cities are at 0.15 (MAJOR-1, MAJOR-2) |
| H2 | FAIL | **Stands** | 0.097 vs 0.1, borderline; confounded by the tile vs user weighting (MAJOR-3) |
| H3 | FAIL | **Stands, robust** | It also fails under a stricter "V ≤ δ" reading: at n = 9, M1 (35.8 beams, V 0.097) is shorter than M6 (37.8). Under the strict reading n = 5 would pass |
| H4 | FAIL | **Stands** | 0.104 is barely above δ, let alone δ + 2SE |
| H5 | PASS | **Stands, uninformative** | Tautological (MAJOR-4) |
| H6 | PASS | **Stands** | The trade-off in MINOR-3 should be reported |
| §7 decision | frontier/characterisation, no efficiency claim | **Stands** | |

## 6. What the paper may claim from G2-a (SIMULATED, development)

**May claim:**
1. On 24 simulated towers with leave-one-city-out, SC-PAC's empirical per-site violation rate was 0.058–0.068 at n = 0–29, consistent with its finite-sample bound 1/15. Lists were 31–43 of 64 beams (1.3–2.2× the oracle), where local-PAC returns all 64 at n ≤ 9.
2. Theorem A and Theorem B as correct but known-style results, credited to Fisch et al., Park et al. and the CRC authors.
3. The (n, K) frontier (Prop. 3.1, Prop. 3.2, Thm 3.3) as a theory contribution, *only after* a literature check, with the M = 64 sharpness stated as open.
4. As descriptive findings:
   - local conformal at ε = 0.05 has a per-site violation rate of 0.177 at n = 9;
   - tower score heterogeneity is strongly city-clustered (ICC about 0.56).

**May not claim:**
- efficiency of SC-PAC over pooled borrowing or local conformal;
- that "borrowing fails per site" (H4 failed);
- that "local conformal fails per site at ε = 0.1" (H2 failed);
- H5 as evidence;
- that the per-site guarantee holds per tower or under city clustering;
- any GHCP comparison under that name;
- anything MEASURED: College Ave is audited only, and L4 needs user approval;
- that SC-PAC is optimal. Theory shows it is not.

**For a top venue, what is missing:**
- a frontier-optimal method, pre-registered;
- G2-b confirmation on locked towers;
- a literature-cleared statement of the frontier result;
- a fix for the sweep design vs metric mismatch.

## Deviations (of this review)

1. I verified 3 reps × 24 towers of the primary setting (2,520 rows) rather than the full run. The secondary settings and K-scaling were checked only through summary consistency.
2. The tile vs user weighting check used rep 0 only, at the user-weighted oracle λ.
3. The novelty points rest on my own knowledge. No web search was run; the reference list in MAJOR-7 is what must be checked.
