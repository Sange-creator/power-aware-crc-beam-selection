# G2 scoping: method + theorem packages for few-shot site calibration

Role: method / theory (conformal prediction). Written 2026-12-21. **Scoping note, exploratory.** Every number below is from a **SIMULATED synthetic hierarchical model** (not DeepMIMO, not DeepSense). No locked data was opened, nothing was downloaded, nothing was committed.

## 0. Setting and notation

- Score at a request: S in {1..M} (M = 64; rank of the first beam within 1 dB of the best under a fixed ranker). A list of length lambda misses iff S > lambda.
- Site j has score law P_j; its **site miss curve** is m_j(lambda) = P_j(S > lambda), non-increasing in lambda.
- Population: sites P_1, ..., P_K, P_t are i.i.d. draws from an unknown population Pi (site-level exchangeability). Within a site, points are i.i.d. (in practice: the pilot-sweep design must be the same at source and target, see Section 6).
- Data: K source sites with N_j points each (N_j large); target has n in {0, 5, 9, 19} local sweeps.
- Goals: (G1) marginal E[m_t(lambda_hat)] <= alpha; (G2) **site-PAC**: P(m_t(lambda_hat) > alpha + eps) <= delta, probability over the site draw and all data; (G3) short lists E[lambda_hat].

## 1. The main conceptual finding (frames the paper)

1. **Marginal validity is not the battleground.** Local split conformal is already exactly marginally valid for any population as soon as n >= 1/alpha - 1 = 9. Sources can only help marginally at n < 9, and the site-level price (B/(K+1) in CRC, or K >= 1/alpha - 1 in GHCP) is large. In our sims, local-only beats every source-using marginal method at n >= 9 for K <= 23.
2. **Per-site (training-conditional) validity is where sources pay.** Local conformal at n = 9 has P(site miss > 20%) of 11-15% (matches the real-data SD of about 11%, Beta(1, 9) law). The distribution-free local fix (Vovk 2012 training-conditional, "local-PAC") needs (1 - alpha - eps)^n <= delta, i.e. n >= 11 for (alpha+eps, delta) = (0.2, 0.1), and n >= 15 for 0.15: **at n <= 9 it returns all 64 beams.**
3. With K >= 1/delta - 1 exchangeable source sites, a site-level conformal step on the **local rule's level** makes per-site guarantees non-trivial at n = 0, 5, 9, with lists of 33-47 beams instead of 64 (Package A). This is the most defensible new claim.
4. The knob that decides the regime is the between-site heterogeneity tau relative to what n local points can resolve. Small tau: sources carry almost everything (n barely matters). Large tau: sources only certify; the list is driven by local data and the certification cost.
5. **Real-data implication (kill risk):** DeepSense dev sites give K of about 2-4 real towers, so Package A is trivial on real sources alone (needs K >= 9 for delta = 0.1). It needs simulated towers as the source population, which breaks site exchangeability (sim-to-real). See Section 6.

## 2. Package A (recommended): site-conformal PAC certification of a shrinkage-quantile rule ("SC-PAC")

### Algorithm
Inputs: K source sites, target local sample X_t (size n), (alpha, eps, delta), a grid of levels Theta (here 201 points in [0, 1]).

1. **Split sources** into a prior set I_1 (|I_1| = K_1, we used K // 3) and a certification set I_2 (|I_2| = K_2).
2. **Prior from I_1:** pooled CDF F_0(l) = mean_j F_hat_j(l); concentration c by moments at l_0 = pooled (1 - alpha) quantile: c = F_0(1 - F_0) / Var_j F_hat_j(l_0) - 1 (clipped to [0.5, 1000]). This is the Dirichlet-process (DP) posterior: per-site CDF ~ DP(c, F_0).
3. **Rule family** (monotone in theta): F_post(l) = (c F_0(l) + n F_loc(l)) / (c + n); lambda_theta = min{l : F_post(l) >= theta} (lambda = M when theta is above the support). With n = 0 it is the pooled quantile; with c -> 0 it is the local empirical quantile.
4. **Pseudo-targets:** for each j in I_2 draw ONE random local sample of size n from site j with the same design as the target; the rest of site j (N_j - n points) is its deployment window. Compute the window miss L_j(theta) = m_hat_j(lambda_theta(local_j)), and the critical level theta_j = min{theta : L_j(theta) <= alpha + eps} (+infinity if none).
5. **Site-level quantile:** r = ceil((1 - delta)(K_2 + 1)). If r > K_2, output M (all beams). Else theta_hat = r-th smallest theta_j, and output lambda_hat = lambda_theta_hat(X_t) with the same prior.

### Assumptions
(a) Sites i.i.d. from Pi (I_1, I_2, target). (b) Within a site, the n local sweeps and the deployment window are i.i.d. from P_j, with the same sampling design at sources and target. (c) The target's deployment window has the same size N' as the source windows (for the exact version) or we report the population miss with a DKW slack.

### Theorem A (finite-sample site-PAC)
Conditional on I_1, let W_t be the miss rate on the target's deployment window of size N'. Then
P( W_t(lambda_hat) > alpha + eps ) <= delta,
for every population Pi, every n >= 0, every ranker. If instead the claim is about the population miss m_t, replace alpha + eps by alpha + eps - eta in step 4 with eta = sqrt(log(K_2/delta')/(2N')), and the bound becomes delta + delta'.

Proof sketch. Given I_1, the prior (F_0, c) is fixed. For each site in I_2 and the target, theta_j is the same measurable function of (that site's local sample, that site's window, independent randomness). Sites are i.i.d., so (theta_j for j in I_2, theta_t) are exchangeable. Standard conformal quantile argument: P(theta_t <= r-th smallest of the K_2 others) >= r/(K_2 + 1) >= 1 - delta (ties only help). Because lambda_theta is non-decreasing in theta for a fixed local sample, W_t(lambda_theta) is non-increasing in theta; theta_hat >= theta_t implies W_t(lambda_theta_hat) <= alpha + eps. For the population version, union-bound the DKW deviation on the target window. QED. (Correctness is easy; this is the "conformal on the level, not on the score" trick.)

Corollary A' (marginal by-product): on the same event, E[m_t] <= (alpha + eps)(1 - delta) + delta, a weak marginal bound; use Package B for marginal.

Proposition A2 (efficiency, to be proved; sketch). Let theta*(Pi) be the population (1 - delta) quantile of theta_t. Then |theta_hat - theta*| = O_P(K_2^{-1/2}) (DKW over sites), so lambda_hat converges to the oracle-PAC list in the family. If Pi is exactly DP(c, F_0) the DP posterior quantile is the Bayes-optimal family for this loss, so the method is asymptotically the best PAC list given n local points. Under misspecification validity is unaffected; only length suffers.

Lower-bound conjecture A3 (candidate ICML theory piece, NOT proved). Distribution-free (over Pi) site-PAC with a non-trivial list with positive probability requires K + 1 >= 1/delta OR (1 - alpha - eps)^n <= delta. The "if" direction is Theorem A plus Vovk; the "only if" needs an adversarial population in which sources look identical to the target but the target's unseen tail is heavy. If this can be proved it gives a clean (n, K) phase diagram; if it is false, a better hybrid exists, which is also a result.

### Regime where A should win
- vs local-only conformal: A gives a per-site guarantee; local conformal does not (11-22% of sites above 20%/15% miss at n = 9 in sims).
- vs local-PAC (Vovk): wins whenever (1 - alpha - eps)^n > delta (n <= 10 at 0.2/0.1; n <= 14 at 0.15/0.1), where local-PAC is trivial; at n = 19 wins only when tau is small relative to local resolution.
- vs GHCP (n = 0 hierarchical): GHCP needs K >= 1/alpha - 1 and gives only marginal coverage; at large tau its lists are 58-60 beams. A uses local points, so its list shrinks with n.
- vs borrowed/pooled: pooled is unsafe at moderate tau (15-27% of sites above 20% miss) and wasteful at large tau (54-60 beams).
- Needs K_2 >= 1/delta - 1 (K_2 >= 9 at delta = 0.1; K >= 14 with our split, or K >= 9 with the approximate leave-one-site-out variant).

### Numerical sanity check (SIMULATED, synthetic)
Model: S = clip(ceil(exp(mu_j + s_j Z)), 1, 64), mu_j ~ N(2.5, tau^2), s_j ~ U(0.6, 1.0); N_j = 2000; target miss computed exactly from the site pmf; 400 population draws per cell; alpha = 0.1, eps = 0.1, delta = 0.1 (so the PAC target is P(site miss > 0.2) <= 0.1). Entries: mean site miss / P(site miss > 0.2) / mean list (beams of 64). Split variant (exact). SE of the P(...) column is about 0.015.

| tau | K | n | local conformal | local-PAC (Vovk) | pooled | GHCP | **A: SC-PAC** | B: site-CRC |
|---|---|---|---|---|---|---|---|---|
| 0.15 | 23 | 0 | trivial 64 | 64 | .100/.03/35.1 | .082/.06/42.4 | **.111/.06/33.7** | .043/.00/51.2 |
| 0.15 | 23 | 9 | .092/.14/41.9 | 64 | .097/.01/35.0 | .080/.07/42.0 | **.112/.04/33.1** | .038/.00/50.8 |
| 0.15 | 23 | 19 | .093/.07/38.6 | .093/.07/38.6 | .094/.01/35.1 | .074/.06/43.1 | **.115/.05/32.3** | .040/.00/49.6 |
| 0.5 | 23 | 5 | 64 | 64 | .097/**.15**/41.5 | .077/.12/48.5 | **.053/.04/49.6** | .043/.02/52.4 |
| 0.5 | 23 | 9 | .087/**.12**/40.8 | 64 | .096/**.14**/41.6 | .070/.10/49.6 | **.062/.07/46.1** | .042/.02/49.8 |
| 0.5 | 23 | 19 | .088/.07/39.9 | .088/.07/39.9 | .107/**.17**/41.5 | .077/.11/48.9 | **.081/.07/41.8** | .044/.01/48.1 |
| 1.0 | 23 | 5 | 64 | 64 | .066/.11/57.1 | .039/.05/59.4 | **.027/.03/54.1** | .032/.04/51.5 |
| 1.0 | 23 | 9 | .080/**.14**/38.9 | 64 | .071/.13/57.5 | .064/.12/57.7 | **.047/.07/47.3** | .049/.07/45.0 |
| 1.0 | 23 | 19 | .069/.05/38.3 | .069/.05/38.3 | .070/.12/56.6 | .051/.08/58.9 | **.056/.04/40.7** | .036/.01/43.5 |
| 0.5 | 50 | 9 | .087/.12/41.0 | 64 | .100/.14/41.6 | .095/.15/44.4 | **.078/.07/41.4** | .069/.05/42.9 |
| any | 2 or 8 | any | as above | as above | unsafe at tau >= 0.5 | 64 | 64 (needs K_2 >= 9) | 64 |

Tighter PAC (eps = 0.05, i.e. P(site miss > 0.15) <= 0.1), K = 23, split:

| tau | n | local conformal P(>0.15) / list | local-PAC list | pooled P(>0.15) | **A: P(>0.15) / list** |
|---|---|---|---|---|---|
| 0.15 | 9 | .22 / 40.6 | 64 | .13 | **.05 / 39.5** |
| 0.5 | 9 | .21 / 39.8 | 64 | .22 | **.06 / 51.5** |
| 0.5 | 19 | .18 / 39.6 | .03 / 48.6 | .21 | **.05 / 47.6** |
| 1.0 | 19 | .15 / 39.2 | .02 / 45.7 | .14 | **.04 / 46.5** |

Reading:
- **Validity:** A held P(site miss > alpha + eps) <= delta in every one of the 48 + 9 cells (max 0.09 split; the approximate LOO variant reached 0.12 in one cell at K = 50, tau = 0.15, n = 9, within about 1.3 SE but a warning that LOO is not exact).
- **Efficiency:** at n = 5-9, where every distribution-free local per-site method returns 64 beams, A returns 33-54 beams. At n = 19, A matches local-PAC at large tau (40.7 vs 38.3; 46.5 vs 45.7 at eps = 0.05) and beats it clearly at small tau (32.3 vs 38.6).
- **Honest weak spot:** at n = 19 and large tau, sources add little; the gain is concentrated in n < 1/(alpha + eps) territory. That is exactly the deployment budget we care about (9 calibration sweeps), which is good for the story.
- Note on the "mean miss" column: A's marginal miss can exceed alpha (0.11-0.13 at tau = 0.15) because it targets the per-site event at alpha + eps, not the mean. Report both; if a reviewer wants both, run A at (alpha, eps) and B together and take the max list.

## 3. Package B: hierarchical (site-level) conformal risk control ("site-CRC"), marginal

### Algorithm
Same family and pseudo-targets as A. Loss L_j(theta) = window miss of site j at lambda_theta (in [0, 1], non-increasing). theta_hat = min{theta : (sum_{j in I_2} L_j(theta) + B)/(K_2 + 1) <= alpha}, B = 1. Output lambda_theta_hat(X_t).

### Theorem B
Under the assumptions of A, E[W_t(lambda_hat)] <= alpha (expectation over sites, local samples, windows). Proof: CRC (Angelopoulos et al.) applied with sites as the exchangeable units and the site's whole loss curve as the "data point"; monotonicity in theta plus exchangeability of the K_2 + 1 loss curves gives the bound. GHCP / Dunn-Wasserman-Ramdas "one point per group" is the special case n = 0, L_j = indicator on one sampled point.

### Regime
Needs B/(K_2 + 1) <= alpha, i.e. K_2 >= 9. In sims it is valid everywhere (max mean miss 0.074 split) but **conservative** (the +1/(K_2+1) slack is about 6 percentage points at K_2 = 16): lists 43-59 vs local conformal 37-42 at n >= 9. It beats local conformal only at n < 9 (where local is trivial) and beats GHCP at large tau (n = 5, tau = 1: 51.5 vs 59.4). **Conclusion: B is a necessary baseline/corollary, not a headline.** It is useful for the theory section because it shows the marginal problem is "solved by local data at n >= 9" and that hierarchical marginal methods cost K.

## 4. Package C: empirical-Bayes / Beta-binomial local certification + Bonferroni hybrid (robust at small K)

### Algorithm
(i) For each lambda, fit a Beta(a_lambda, b_lambda) to the source site miss rates m_j(lambda) (method of moments). (ii) Given the local count x_lambda = #{S_i > lambda} among n, the posterior is Beta(a + x, b + n - x); choose lambda_EB = min{lambda : P_post(m > alpha + eps) <= delta}. (iii) Robust version: output min(lambda_A at delta/2, lambda_localPAC at delta/2).

### Guarantees
- (ii) alone: Bayes-PAC only if the Beta model is right (no distribution-free claim). With K sources, the EB error in (a, b) is O(K^{-1/2}); with K = 2-3 real towers the plug-in is too noisy to trust. Use it only as a proposal family inside A (then A's Theorem holds unchanged).
- (iii): P(fail) <= delta/2 + delta/2 = delta by a union bound over two valid certificates, for every K. It degrades gracefully to local-PAC at K < 2/delta - 1.

### Sanity check (SIMULATED)
The Bonferroni hybrid kept P(site miss > 0.2) <= 0.06 in every cell, but the price is real: at K <= 8 it is local-PAC at delta/2 (49-50 beams at n = 19 vs 38-40 at delta), and at K = 23, n <= 9 it is often 64. **It only wins at K >= 50 with small tau.** I did not implement the pure Beta-binomial EB rule separately; it would slot in as an alternative family in A.

## 5. Which package to build, and novelty

**Most likely correct and novel enough: Package A**, framed as "per-site guarantees for few-shot calibration at a new tower", with B as the marginal corollary and conjecture A3 as the theory target.

- Correctness: high. Theorem A is a short exchangeability argument; the only delicate points are (1) using the split (or a symmetric) prior so pseudo-targets and target are treated identically, and (2) window vs population miss (DKW slack).
- Novelty: **moderate, and this is the main risk.** Closest prior art I know (verify before writing): Fisch, Schuster, Jaakkola, Barzilay, "Few-shot conformal prediction with auxiliary tasks" (ICML 2021) — meta-conformal across tasks with task-level (delta) guarantees; Park et al., "PAC prediction sets for meta-learning" (NeurIPS 2022) — PAC sets across tasks after few-shot adaptation; Dunn, Wasserman, Ramdas (hierarchical conformal, JASA 2023); Lee, Barber, Willett (hierarchical data, 2023); Vovk 2012 (training-conditional); Angelopoulos et al. (CRC); and the group GHCP paper (Mallick et al., arXiv 2608.15500). A's wrapper is close to Fisch et al. / Park et al. The defensible new parts are: (a) the explicit (n, K, alpha, eps, delta, tau) phase picture, "marginal is free at n >= 1/alpha - 1, per-site is not until n >= log delta / log(1 - alpha - eps)", with a proved lower bound (A3) if we can get it; (b) the DP-shrinkage family with a Bayes-optimality / efficiency result; (c) discrete power-aware risk and the joint budget split (ranking vs calibration sweeps) from Weeks 5-6; (d) a wireless validation on many towers. That is a credible TCCN/TWC paper; ICML needs (a) proved and (b) sharpened.

## 6. What could kill it

1. **Too few real towers.** Real DeepSense dev sites give K of about 2-4. A then needs simulated towers as sources for real targets; sim and real towers are not exchangeable, so Theorem A does not cover the real deployment. Mitigation: present real data as a stress test, report observed per-site miss, and use real towers only within-population (e.g. many drives per tower do not count as sites).
2. **Only 24 simulated towers, and they are clustered** (8 cities x 3 BS). Towers in one city are not independent draws; exchangeability holds at the city level only if the population is "cities". With K_2 >= 9 required at delta = 0.1, leave-one-city-out leaves 7 cities: **too few**. Either sample more towers per city treated as a two-level hierarchy (city -> tower) and prove a nested version, or accept delta = 0.2 (needs K_2 >= 4).
3. **Prior art overlap** (Fisch 2021, Park 2022). If a reviewer sees A as a direct instance, the contribution must rest on the phase diagram, the lower bound and the application.
4. **Sampling design mismatch:** our target sweeps are evenly spaced along drives; pseudo-target subsamples must use the same design (spatially spaced subsamples), not random rows, or exchangeability breaks (spatial correlation inflates the effective n).
5. **Ranker trained on sources:** if the beam ranker is trained using the source towers, the score distributions of sources are in-sample. The ranker must be trained on towers disjoint from I_1, I_2 and the target (a third split), costing more towers.
6. **Weak efficiency at large tau and n = 19:** sources add about 0-2 beams there. If real heterogeneity is large (it was: borrowed calibration missed up to 24-26%), the measured gain may be only in the n <= 9 regime.
7. **Lists are still long (33-54 of 64)** in this synthetic model; the efficiency story depends on a better ranker (G0 headroom), which G1-a said is NO-GO for the map model. The calibration paper should not promise short lists, only "valid per site at a budget where nothing else is".

## 7. Recommended next steps (for a protocol, not run here)

1. Pre-register Package A on the 24 simulated towers (SIMULATED), with the city-level hierarchy explicit, delta in {0.1, 0.2}, eps in {0.05, 0.1}, n in {0, 5, 9, 19}, spatially spaced local sweeps.
2. Attempt the proof of A3 (lower bound); if it holds, it is the ICML-grade piece.
3. Literature check on Fisch et al. 2021 and Park et al. 2022 before committing to the framing.

Code: scratchpad copy at /private/tmp/claude-501/s/825986092096/scratchpad/sitecal.py (may be cleared); a full copy is in the appendix. Runtime: about 4 min for 2 x 48 cells x 400 reps on the M1.

## Appendix: sanity-check code (system python3, numpy, scipy)

```python
"""Synthetic sanity check for few-shot site calibration packages. SIMULATED (synthetic hierarchical model).
Scores S in {1..M}: S = clip(ceil(exp(mu_j + s_j Z)), 1, M), mu_j ~ N(mu0, tau^2), s_j ~ U(0.6,1.0).
Target per-site miss rates computed exactly from the site's pmf.
"""
import numpy as np, sys, math
from math import erf, sqrt, ceil, comb

M = 64; ALPHA = 0.1; EPS = 0.1; DELTA = 0.1; NSRC = 2000
THETAS = np.linspace(0.0, 1.0, 201)  # family index; theta=1 -> will map to full list via cdf<1 guard
LOGB = np.log(np.arange(0, M + 1))  # boundaries: S<=k iff exp(.)<=k

def site_pmf(mu, s):
    from scipy.special import ndtr
    z = (np.log(np.arange(1, M + 1)) - mu) / s
    cdf = ndtr(z); cdf[-1] = 1.0
    return np.diff(np.concatenate([[0.0], cdf]))

def draw_site(rng, mu0, tau):
    mu = rng.normal(mu0, tau); s = rng.uniform(0.6, 1.0)
    return site_pmf(mu, s)

def miss_curve(pmf):
    # m[l] = P(S > l) for l = 1..M  (index l-1)
    return 1.0 - np.cumsum(pmf)

def ecdf(x):
    # F[l-1] = frac(x <= l)
    if len(x) == 0: return np.zeros(M)
    c = np.bincount(x, minlength=M + 1)[1:]
    return np.cumsum(c) / len(x)

def local_conformal(x, a=ALPHA):
    n = len(x); k = ceil((n + 1) * (1 - a))
    return M if k > n else int(np.sort(x)[k - 1])

def local_pac(x, a=ALPHA, eps=EPS, delta=DELTA):
    # Vovk training-conditional: lam=S_(k); miss <= Beta(n-k+1,k) tail -> P(miss>t) = P(Bin(n,t) <= k-1)... use
    # P(F(S_(k)) < 1-t) = P(Bin(n,1-t) >= k). Choose smallest k with that <= delta.
    n = len(x); t = a + eps
    xs = np.sort(x)
    for k in range(1, n + 1):
        p = sum(comb(n, i) * (1 - t) ** i * t ** (n - i) for i in range(k, n + 1))
        if p <= delta: return int(xs[k - 1])
    return M

def shrink_lambda(theta, Floc, n, F0, c):
    # DP posterior-mean CDF; lambda_theta = min{l : Fpost(l) >= theta}; theta grid vector -> lambdas
    Fp = (c * F0 + n * Floc) / (c + n)
    Fp = Fp.copy(); Fp[-1] = 1.0
    idx = np.searchsorted(Fp, theta - 1e-12, side='left')  # first l with Fp>=theta
    return np.minimum(idx + 1, M)

def est_prior(Fsrc):
    F0 = Fsrc.mean(0)
    l0 = int(np.searchsorted(F0, 1 - ALPHA)); l0 = min(l0, M - 2)
    v = Fsrc[:, l0].var(ddof=1) if len(Fsrc) > 1 else 1e-6
    p = F0[l0]
    c = p * (1 - p) / max(v, 1e-6) - 1
    return F0, float(np.clip(c, 0.5, 1000.0))

def site_level_quantiles(crit, delta):
    K = len(crit); r = ceil((1 - delta) * (K + 1))
    return np.inf if r > K else np.sort(crit)[r - 1]

def run(mu0, tau, n, K, reps, seed=0, variant='split'):
    rng = np.random.default_rng(seed)
    out = {k: [] for k in ['local', 'localpac', 'pooled', 'ghcp', 'pacA', 'crcB', 'hybC']}
    for _ in range(reps):
        src_pmf = [draw_site(rng, mu0, tau) for _ in range(K)]
        tgt = draw_site(rng, mu0, tau); m_t = miss_curve(tgt)
        src_x = [rng.choice(np.arange(1, M + 1), size=NSRC, p=p) for p in src_pmf]
        x_t = rng.choice(np.arange(1, M + 1), size=n, p=tgt) if n > 0 else np.array([], int)
        Fsrc = np.array([ecdf(x) for x in src_x])
        rec = lambda key, lam: out[key].append((m_t[lam - 1], lam))
        rec('local', local_conformal(x_t))
        rec('localpac', local_pac(x_t))
        pool = np.concatenate(src_x); rec('pooled', int(np.quantile(pool, 1 - ALPHA, method='higher')))
        one = np.array([rng.choice(x) for x in src_x]); rec('ghcp', local_conformal(one))
        # --- packages A/B: site-level certification of DP-shrinkage family
        if variant == 'split':
            K1 = max(1, K // 3); prior_idx = list(range(K1)); cert_idx = list(range(K1, K))
            F0, c = est_prior(Fsrc[prior_idx])
            priors = {j: (F0, c) for j in cert_idx}; tprior = (F0, c)
        else:  # leave-one-site-out (approximate exchangeability)
            cert_idx = list(range(K)); priors = {}
            for j in cert_idx:
                others = [i for i in range(K) if i != j]
                priors[j] = est_prior(Fsrc[others]) if others else (Fsrc[j] * 0 + np.linspace(0, 1, M), 1.0)
            tprior = est_prior(Fsrc)
        crit, Lcurves = [], []
        for j in cert_idx:
            xj = src_x[j]; perm = rng.permutation(len(xj)); loc = xj[perm[:n]]; hold = xj[perm[n:]]
            mj = 1 - ecdf(hold)  # held-out miss curve (approximates population miss)
            lams = shrink_lambda(THETAS, ecdf(loc), n, *priors[j])
            L = mj[lams - 1]; L[lams == M] = 0.0
            Lcurves.append(L)
            ok = np.where(L <= ALPHA + EPS)[0]
            crit.append(THETAS[ok[0]] if len(ok) else np.inf)
        lam_grid_t = shrink_lambda(THETAS, ecdf(x_t), n, *tprior)
        # A: PAC
        th = site_level_quantiles(np.array(crit), DELTA) if cert_idx else np.inf
        lamA = M if not np.isfinite(th) else int(lam_grid_t[np.searchsorted(THETAS, th)])
        rec('pacA', lamA)
        # B: site-level CRC (marginal), B=1 bound
        if cert_idx:
            Lc = np.array(Lcurves); Kc = len(cert_idx)
            risk = (Lc.sum(0) + 1.0) / (Kc + 1)
            ok = np.where(risk <= ALPHA)[0]
            lamB = M if len(ok) == 0 else int(lam_grid_t[ok[0]])
        else: lamB = M
        rec('crcB', lamB)
        # C: Bonferroni hybrid: A at delta/2 and local PAC at delta/2, take shorter
        thh = site_level_quantiles(np.array(crit), DELTA / 2) if cert_idx else np.inf
        lA2 = M if not np.isfinite(thh) else int(lam_grid_t[np.searchsorted(THETAS, thh)])
        rec('hybC', min(lA2, local_pac(x_t, delta=DELTA / 2)))
    res = {}
    for k, v in out.items():
        a = np.array(v); res[k] = (a[:, 0].mean(), (a[:, 0] > ALPHA + EPS).mean(), a[:, 1].mean())
    return res

if __name__ == '__main__':
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    variant = sys.argv[2] if len(sys.argv) > 2 else 'split'
    print(f'SIMULATED synthetic hierarchical sites; variant={variant}; reps={reps}; alpha={ALPHA} eps={EPS} delta={DELTA}')
    print('cell | method: mean_miss  P(site miss>0.2)  mean_list')
    seed = 1
    for tau in [0.15, 0.5, 1.0]:
        for K in [2, 8, 23, 50]:
            for n in [0, 5, 9, 19]:
                r = run(2.5, tau, n, K, reps, seed=seed, variant=variant); seed += 1
                s = ' '.join(f"{k}:{m:.3f}/{p:.2f}/{l:.1f}" for k, (m, p, l) in r.items())
                print(f'tau={tau} K={K} n={n} | {s}', flush=True)
```
