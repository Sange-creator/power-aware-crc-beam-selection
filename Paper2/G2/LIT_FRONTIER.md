# Literature novelty check: the (n, K) product frontier (theory.md §3)

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E12 (scope frontier to scale-free model; cite Wilks 1941). Numbers below are kept as originally reported.

Written 2026-12-22. This is a literature check only. No data was opened (no DeepSense, College Ave or DeepMIMO), nothing was downloaded except paper PDFs and pages, and nothing was committed.

**Claim under test** (theory.md §3):
- Prop 3.1: the certificate Λ_{r,k} = max(q_(r), X_(n−k+1)) has failure ≤ b_k (K+1−r)/(K+1).
- Theorem 3.3: (1−β)^n/(K+1) ≤ δ is necessary for any procedure that is valid and never returns "all beams" (scale-free, Ramsey argument).
- Prop 3.2: with bounded M, the constant c_K = K^K/(K+1)^{K+1}.

**How the check was done.** Full text was read for Duchi et al., Park et al. Meta-PAC, Fisch et al., GHCP (Mallick et al.), Humbert et al. 2024, and Thai & Anh 2026. Search snippets or abstracts were used for the rest, and those are marked *(memory/abstract)*. Quotes are under 15 words.

## Per-paper findings

| Paper | What it proves | Product bound? | Lower bound in (n, K)? | Closest statement |
|---|---|---|---|---|
| **Duchi, Gupta, Jiang, Sharma, arXiv 2403.16336** | Def 1.2 defines (α,δ)-coverage of a whole new environment, which is our window miss. Thm 2 (§2.2): multi-environment split conformal gives it, with upper slack 1/(m(1−γ)+1). Thm 5 (§5, resizing): uses \|L\| labelled test-environment points, but only to rescale scores. Validity is still the site-level rank. §7 extends Vovk's impossibility to environment-conditional coverage. | No. The failure is the site-rank term alone; test points do not multiply in. | No. §7 is about conditional coverage, not a joint (n, K) threshold. | Def 1.2: "covers at least a 1−α fraction" of the new environment (paraphrased). §5: "given access to a limited amount of labeled data from the test environment". |
| **Park, Dobriban, Lee, Bastani, Meta-PAC, NeurIPS 2022** | Def 3 / Thm 1 (§4.1, §4.3): (ε,α,δ)-mPAC, a two-level binomial union. The adaptation set A adapts the score only, and "we use the same parameter" afterwards (§4.2). | No. The local data does not enter the threshold. | No. | §4.2: "only need a few labeled examples from the test distribution". |
| **Fisch, Schuster, Jaakkola, Barzilay, ICML 2021** | Thm 4.3: task-marginal coverage using k target shots plus a meta-quantile correction Λ(β; I_cal). Prop 4.7: (δ,ε) validity over the calibration sample only. | No. | No. | Def 4.1: "hold on average across tasks and their examples". |
| **Mallick, Tchetgen Tchetgen, Dobriban, Lee, GHCP, arXiv 2608.15500 (2026)** | Thm 2.1 (§2.2): marginal coverage of one new test-group point, using o observed test-group points plus donor groups. The upper-bound slack is additive. | No. Its two terms are additive, and the guarantee is marginal, not PAC. | No. | §1.3: "targeting marginal coverage for a new observation from the test group". |
| **Lee, Barber, Willett, hierarchical CP (NeurIPS 2023)** *(memory/abstract)* | HCP / hierarchical jackknife+: marginal coverage of one new point from a new group. | No. | No. | n/a |
| **Dunn, Wasserman, Ramdas, JASA 2022** *(memory)* | Two-layer pooled, subsample and double conformal: marginal coverage for a new group. | No. | No. | n/a |
| **Vovk 2012, arXiv 1209.2673** *(abstract + memory)* | Training-conditional (PAC) validity of inductive CP through a binomial tail. Our local factor b_k = P(Bin(n,β) ≤ k−1) is exactly this, at n points with no sources. | This is the K = 0 factor. | The n-only threshold, implicitly. | n/a (Vovk's binomial training-conditional bound; we did not pin the section number) |
| **Bian & Barber 2023 (EJS)** *(memory)* | Jackknife+ / CV+ can fail training-conditional coverage; positive results only under stability. Single i.i.d. sample. | No. | It is a different impossibility. | n/a |
| **Humbert, Le Bars, Bellet, Arlot, arXiv 2405.12567 / JMLR 2026; ICML 2023** | Thm 10 (§3.2): exact training-conditional law of the quantile-of-quantiles, as a Beta-Beta order statistic. **Homogeneous agents**: data "i.i.d. with the same distribution as the test point" (§2.2). | It is a nested order statistic but uses a single distribution. It is not max(site-rank, local). | No. | §2.2, as quoted. |
| **Lu et al. ICML 2023 (federated CP); Plassier et al. ICML 2023 (label shift)** *(memory)* | Marginal coverage under partial exchangeability or label shift. | No. | No. | n/a |
| **Thai & Anh, arXiv 2610.00236 (Sep 2026), "How many categories are enough?"** | The closest in spirit. Remark 1 (§3.4): a target-only rank floor of 1/(k+1). Prop 3 (§3.7): a category-only lower bound, n ≥ log β / log(1−α) (14/29/59 categories). | **No.** Its two limits are separate, and it combines them with a union bound. | Only separate n-only and K-only limits. | §3.1: extra images "do not increase the number of units". |
| Barber et al. 2021, limits of conditional predictive inference *(memory)* | Impossibility of X-conditional coverage. | No. | No (different setting). | n/a |

**Wireless check: no multi-site conformal beam paper in 2026.**
- Deng et al. arXiv 2611.07306 (Nov 2026): ICL plus CV-conformal, few-shot beam sets. Its abstract gives no sign of cross-site calibration or PAC guarantees.
- SCAN-BEST (2503.13801), "Conformal Calibration" (2504.09310) and CRC for multiuser beamforming (2610.04576) are single-site or online.
- No paper found calibrates a beam list at a new site from K other towers with a per-site guarantee.

## Verdict: PARTLY KNOWN

**Known.** Every ingredient has prior work:
- The site-rank term (K+1−r)/(K+1) is Duchi Thm 2 / HCP / Meta-PAC level 2. **Theorem A is essentially Duchi et al. Thm 2.** theory.md §5 should add this citation.
- The local term b_k is Vovk 2012.
- Taking the max of two one-sided bounds is elementary.

**Not found, believed new:**
1. Multiplying the two failure probabilities, which works because the target's local sample is independent of the site-rank event given P_t.
2. The **matching lower bound** (1−β)^n/(K+1) ≤ δ (Thm 3.3, Ramsey construction).
3. The exact bounded-M constant c_K (Prop 3.2).

The closest paper is Thai & Anh 2026, which gives the two limits separately with a union bound and no product.

**Caveat.** This search was not exhaustive. Lee-Barber-Willett, DWR, Bian-Barber, Lu and Plassier were checked from memory and abstracts, not full text.

**Honest phrasing.** "Building on multi-environment split conformal [Duchi et al. 2024, Thm 2] and training-conditional ICP [Vovk 2012], we show the per-site (n, K) frontier is multiplicative. A certificate combining the source-site rank with a local order statistic is valid when (1−β)^n/(K+1) ≤ δ, and no procedure that always returns a finite list can do better (a Ramsey-type lower bound). Prior work treats the two budgets separately [Park et al. 2022; Thai & Anh 2026] or uses local data only to adapt scores [Duchi et al. §5; Fisch et al. 2021; Mallick et al. 2026]."

**Limits to state in the paper:**
- The achievability uses population source quantiles. A finite-source window version must be proved.
- Prop 3.1 needs i.i.d. local points, so the tile design is not covered.
- Sharpness at M = 64 is OPEN.

**Required citations:** Duchi et al. 2024; Vovk 2012; Park et al. 2022; Fisch et al. 2021; Lee-Barber-Willett 2023; Dunn-Wasserman-Ramdas 2022; Mallick et al. 2026; Humbert et al. 2023/2026; Thai & Anh 2026; Barber et al. 2021.
