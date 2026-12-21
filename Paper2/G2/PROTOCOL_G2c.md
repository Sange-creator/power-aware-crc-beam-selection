# G2-c protocol: the product certificate (per-site guarantee from 1–16 source towers + n local sweeps)

Written 2026-12-22, **before any G2-c code**, and committed before running.

**Basis:**
- [theory.md](theory.md) §3: product frontier, proved for scale-free scores.
- [theory_pc.md](theory_pc.md): deployable rule, frame version, default (r, k) table, cluster note.
- [LIT_FRONTIER.md](LIT_FRONTIER.md): novelty is PARTLY KNOWN. The site-rank term is Duchi et al. 2403.16336 Thm 2 and the local term is Vovk 2012. The product and the matching lower bound were not found in prior work.
- [REPORT.md](REPORT.md): G2-a result. SC-PAC is valid but not efficient.

**Data status:**
- The **27 towers of the 9 newly downloaded DeepMIMO cities** have had only file checks. Here they are the fresh evaluation targets.
- The 24 G2-a towers were seen in G2-a. As targets they are descriptive only.
- **SIMULATED results are always labelled and never pooled with MEASURED ones.**

## 1. Claim under test

A per-site guarantee P(m_t > α + ε) ≤ δ at a new tower is possible with **n local sweeps and K source towers together** whenever (1−β)^n/(K+1) ≤ δ, where β = α + ε. At β = 0.2 and δ = 0.1, one source tower plus 9 sweeps is enough.

The product certificate (PC) attains this. The questions are:
1. Does it hold on realistic towers?
2. What does it cost in list length against plain local calibration, which is not valid per site?

## 2. Changes from G2-a (design reasons, fixed before code)

1. **Metric and design match** (theory_pc.md §1). Without this the guarantee fails: in a synthetic check, V = 0.20 against a bound of 0.099.
   - **Primary metric** is the *area miss*. Each 10 m tile gets equal weight, and users within a tile share it equally.
   - **Local calibration sweeps** are i.i.d.: pick a uniform random tile (with replacement), then a uniform random user in it.
   - Fit sweeps are still 6 distinct tiles with one user each.
   - The user-weighted miss is a secondary metric.
2. **Sources** are one random tower from each of K distinct cities other than the target's city. This makes the sources close to i.i.d. sites (theory_pc.md §4). K counts cities.
3. **(r, k) settings** come from the data-free default table in theory_pc.md §2, copied in §4 below. They are not chosen on any target or source data.

## 3. Setting

**Towers and targets (SIMULATED):** 17 DeepMIMO cities × 3 towers = 51.
- **Primary targets:** the 27 towers of Los Angeles, Miami, San Diego, Dallas, Austin, Fort Worth, Charlotte, Indianapolis and Denver.
- **Descriptive targets:** the 24 G2-a towers.
- **Sources:** for each target, R = 50 repetitions × K ∈ {1, 2, 4, 8, 16}. Each repetition draws K distinct cities from the 16 others, uniformly, and then one uniform tower within each.

**Pipeline for every tower (sources and target):**
- 6 fit sweeps (distinct random tiles, one user each), then the lookup ranker (1/(1+d²) vote).
- Score S = rank of the first beam within 1 dB of the best.
- Noise floor 25 dB below the median peak.
- No-path users are dropped.
- 64 beams (max over groups of 4 adjacent beams) is primary; 256 beams is secondary.

**Source quantile:** q_j = min{l : area-miss on tower j's users minus its fit sweeps ≤ β}. The user-weighted version is used for the secondary metric.

**Target data:**
- n ∈ {0, 5, 9, 19} i.i.d. area-design calibration sweeps.
- Target miss m_t = area-miss over users minus all sweeps (the sweep users are excluded).

**Parameters:** α = 0.1; ε ∈ {0.1 (primary), 0.05}; δ = 0.1.

## 4. Methods (all fixed)

| ID | Method | Per-site guarantee? |
|---|---|---|
| PC | Product certificate, default (r, k) from the table below. λ = max(q_(r), X_(n−k+1)), or the min over a pair set using the staircase bound, exactly as theory_pc.md §2. Output 64 where the table says 64 | yes (bound in table) |
| M1 | Local split conformal: ⌈(1−α)(n+1)⌉-th smallest of the n calibration scores (64 if n < 9) | no (marginal) |
| M2 | Local-PAC (Vovk): smallest λ with P(Bin(n, β) ≤ #{X_i > λ}) ≤ δ, else 64 | yes |
| M3 | Borrowed: pooled (1−α) quantile of the source towers' area-weighted scores | no |
| DU | Multi-environment split conformal (Duchi et al. Thm 2), per-site form: r-th smallest q_j with r = ⌈(1−δ)(K+1)⌉, else 64 | yes, but needs K ≥ 9 |
| M6 | SC-PAC (G2-a code, area metric), K = 16 only | yes |
| M8 | Oracle: smallest λ with m_t(λ) ≤ α (reference only) | n/a |

**Default table** (theory_pc.md §2). Each cell gives the pair (r, k) and the failure bound. "64" means all beams, i.e. no non-trivial rule.

| K | ε = 0.1: n = 0 / 5 / 9 / 19 | ε = 0.05: n = 0 / 5 / 9 / 19 |
|---|---|---|
| 1 | 64 / 64 / (1,1) .067 / (0,2) .083 | 64 / 64 / 64 / (1,2) .099 |
| 2 | 64 / 64 / (1,1) .089 / (0,2) .083 | 64 / 64 / (2,1) .077 / (0,1)+(2,2) .097 |
| 4 | 64 / (4,1) .066 / (2,1) .081 / (0,2) .083 | 64 / (4,1) .089 / (3,1) .093 / (1,1)+(3,2) .098 |
| 8 | 64 / (7,1) .073 / (3,1) .089 / (0,2)+(8,3) .100 | 64 / (7,1) .099 / (6,1) .077 / (3,1)+(5,2) .098 |
| 16 | (16,–) .059 / (12,1) .096 / (5,1) .095 / (8,1)+(10,3) .099 | (16,–) .059 / (14,1) .078 / (10,1) .095 / (7,1)+(9,2) .099 |

The exact meaning of the r = 0 and pair-set entries is as in theory_pc.md. If anything is ambiguous, the implementer takes the literal theory_pc.md reading and logs it as a deviation.

## 5. Metrics

Per (method, K, n, ε, metric, beams):
- **V** = P(m_t > β) over targets × repetitions;
- mean miss;
- mean list length;
- fraction of trivial lists (64);
- list / oracle.

**SE:** city-cluster bootstrap over the 9 primary cities (1000 resamples).

## 6. Hypotheses (primary: 27 fresh towers, 64 beams, area metric, lookup ranker, ε = 0.1 unless stated)

| ID | Hypothesis | Pass if |
|---|---|---|
| C1 | PC is valid per site | In every non-trivial cell (both ε): V(PC) ≤ bound(cell) + 2·SE |
| C2 | PC is non-trivial on the frontier | In every non-64 table cell: trivial fraction(PC) ≤ 0.10 |
| C3 | PC beats the other per-site methods | At K = 16, n = 9: list(PC) ≤ min(list(M6), list(DU)) − 2. At n = 19, all K: list(PC) ≤ list(M2) + 1 |
| C4 | The per-site guarantee is cheap with 1–2 towers | At n = 9, K ∈ {1, 2}: mean list(PC) − mean list(M1) ≤ 10 beams |
| C5 | Local marginal calibration fails per site at the stricter target | ε = 0.05, n = 9: V(M1) > δ + 2·SE |

**Descriptive only (no pass/fail):**
- the 24 G2-a towers as targets;
- 256 beams;
- the user-weighted metric;
- M3 borrowed;
- the full K × n tables.

## 7. MEASURED development towers (descriptive only)

- **Data:** DeepSense development groups A = {1,2}, B = {3,4}, E = {7}, with the same loading and calibrated GPS as `Letter/l2_runs.py`. Each group is one tower.
- **Area analogue:** a *sequence* (drive) plays the role of a tile.
  - Area miss = mean over the target's test sequences of the within-sequence miss.
  - Calibration sweeps = i.i.d. (uniform sequence, then uniform sample).
  - Fit = 6 samples from distinct sequences.
- **Setup:** target = each group in turn; sources = the other two groups (K = 2); n = 9; ε ∈ {0.1, 0.05}; 200 splits.
- **Report:** PC and M1 lists, per-split miss distribution, fraction of splits with miss > β.
- **Not claimable:** three towers cannot estimate V across sites, so no validity claim is made from them.
- **Off limits:** locked scenarios 5, 6, 8, 9 and College Ave are not touched.

## 8. Decision rules

| Outcome | Action |
|---|---|
| C1 fails | No method claim. Diagnose, then a new protocol |
| C1 passes, and C3 or C4 passes | Method + theory paper: product frontier, PC, wireless validation. Then plan the one-shot confirmation (DeepMIMO test cities and College Ave, each needs user approval) |
| C1 passes, C3 and C4 fail | Theory paper with a validity demonstration; no efficiency claim |

## 9. Outputs

In `Paper2/G2/`:
- code: `g2c.py` (SIMULATED) and `g2c_real.py` (MEASURED dev);
- results: `g2c_results.csv.gz`, `g2c_real_results.csv.gz`;
- `g2c_summary.txt`, `g2c_run.log`;
- `REPORT_G2c.md`, `REVIEW_G2c.md`.

Seeds are fixed. Runtime is reported.
