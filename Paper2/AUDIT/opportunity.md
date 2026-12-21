# Audit: new-findings hunt (what could be the paper's headline)

Auditor role: senior reviewer, ICML / IEEE TWC standard. Read-only, 2026-12-22.
No locked data was opened (DeepSense 5, 6, 8, 9; College Ave values; DeepMIMO test cities 16, 17, 19, boston).
Every analysis below is **EXPLORATORY**. It was run from the session scratchpad on committed result files
(`Paper2/G2/g2c_results.csv.gz`, `g2c_real_results.csv.gz`, `Paper2/G1/results.csv.gz`, `Letter/l2_main/per_split.csv.gz`).
Scripts: `/private/tmp/claude-501/s/825986092096/scratchpad/opp/e1.py`, `e1b.py`, `e3.py`, `e4.py`, `e5.py`.
Nothing here is confirmation; each candidate lists what confirmation it needs.

## Ranking (novelty x robustness x venue fit)

| Rank | ID | Candidate headline | Novelty | Robustness | Venue fit |
|---|---|---|---|---|---|
| 1 | OPPORTUNITY-01 | Borrowing does not raise the *average* per-site risk; it **concentrates** it on the hardest sites | medium | **high** (8 of 8 settings, SIMULATED + MEASURED) | TWC / TCCN high; ICML medium |
| 2 | OPPORTUNITY-02 | City-level shift leaks through site-level certificates, in proportion to city hardness | medium-high | moderate | TCCN / TWC; ICML if a shift-robust bound is proved |
| 3 | OPPORTUNITY-03 | At narrow beams, ~19 local sweeps beat six cities of pretraining | medium | low-moderate (2 cities; misses slip) | TWC |
| 4 | OPPORTUNITY-04 | A 9-sweep local cutoff is a *worse estimate* of the site's list than borrowing; validity comes only from conservatism | low-medium | high | supports a shrinkage method |
| 5 | OPPORTUNITY-05 | Within-site time shift (scenario 4) | medium | single scenario | needs confirmation |

Rejected as headlines: the Beta(1, 9) per-site failure of local calibration on its own (a known identity,
see EVALUATION-02); "model-free coarse search beats lists" (hierarchical beam search is classical; keep it
as a required baseline, not a result); noise-floor sensitivity (a defect, see DATA-01 and SIMULATION-1).

---

## OPPORTUNITY-01: same average risk, different victims (risk concentration)

**What the data say (SIMULATED, 51 DeepMIMO towers, 17 cities, n = 9, 50 draws per tower).**
Per-tower violation V_t = share of draws in which that tower's miss exceeds alpha + eps.

| Setting (beams, metric, eps) | Local M1: mean V / worst-5 towers / equal-V test p | Borrowed M3 (K = 16): mean V / worst-5 / p |
|---|---|---|
| 64, area, 0.10 | 0.126 / 0.20 / 0.9 | 0.121 / **0.47** / 2e-80 |
| 64, area, 0.05 | 0.207 / 0.31 / 0.5 | 0.216 / **0.74** / 3e-136 |
| 64, user, 0.10 | 0.122 / 0.19 / 0.6 | 0.130 / **0.50** / 2e-87 |
| 64, user, 0.05 | 0.207 / 0.31 / 0.1 | 0.223 / **0.75** / 2e-130 |
| 256, area, 0.10 | 0.127 / 0.21 / 0.6 | 0.117 / **0.47** / 2e-83 |
| 256, area, 0.05 | 0.224 / 0.32 / 0.2 | 0.218 / **0.74** / 1e-137 |
| 256, user, 0.10 | 0.132 / 0.22 / 0.2 | 0.130 / **0.52** / 8e-94 |
| 256, user, 0.05 | 0.227 / 0.33 / 0.5 | 0.231 / **0.77** / 2e-137 |

- **The averages are the same.** Local and borrowed have nearly equal mean V in every setting.
- **Who carries the risk is not.**
  - Local risk is the same at every tower (chi-square p = 0.1–0.9). Its worst-5 value (about 0.20) is what binomial noise alone gives.
  - Borrowed risk is concentrated (p < 1e-80). Some towers fail in 47–77% of draws; others never fail.
- **The cause is tower hardness.**
  - Per-tower borrowed miss correlates with the tower's oracle list length: r = 0.90–0.96 (e1.py).
  - City-level Spearman between city hardness and V(M3) is 0.78 (eps 0.1) and 0.87 (eps 0.05). For local M1 it is 0.13 and 0.45.
- **MEASURED (dev towers, 100 splits, `Letter/l2_main/per_split.csv.gz`):** the same pattern appears.
  - At tower B with the transfer ranker, **71%** of splits miss more than 20% under the borrowed cutoff, vs **11%** under local.
  - At tower E with lookup, borrowing never fails (0%) but gives longer lists, vs 21% for local.
  - Local per-split misses fit Beta(1, 9): KS p = 0.91 (A), 0.21 (B), 0.03 (E). The E deviation matches DATA-01 (flat profiles).
  - Measured hardness also orders the direction: q_target is B 28.3 > A 23.9 > E 21.4. Borrowed lookup misses are 12.9% > 8.2% > 4.3% (3 towers only).

**Why it matters.**
- This explains EVALUATION-01 instead of contradicting it. Borrowing is fine at most sites, so one held-out site (8/9) passing is expected. The failures fall on the few hard sites.
- It turns "borrowing is unsafe in both directions" into a precise, testable statement: **borrowing converts random per-site risk into systematic risk that falls on the hardest sites, every time.**
- It is a fairness and operations argument (the same towers are always under-served) that a wireless venue will value, and one the marginal guarantee cannot see.

**What confirmation it needs.**
1. A pre-registered test on the locked DeepMIMO test cities with frozen code.
   - Primary statistics: equal-V chi-square, worst-decile V, and Spearman(hardness, V).
   - Directional hypotheses fixed in advance.
2. Fix SIMULATION-1 to -4 first (noise floor, no-coverage users, codebook, array direction). These can inflate tower heterogeneity, which is exactly what this effect depends on.
3. MEASURED: College Ave as an independent site gives only one more tower. It can show the Beta law and the borrowed direction, but not concentration. State that limit.
4. Cite Vovk (2012) for the local pivotality. The novelty is the contrast and the measurement, not the local law.

---

## OPPORTUNITY-02: city-level shift leaks through site-level certificates

**Evidence (SIMULATED, from `g2c_results.csv.gz`, n = 9, 64 beams, area metric; e4.py).**
- Per-city V of the product certificate (PC) rises with city hardness (city oracle list):
  - eps 0.1: Spearman 0.51 (K = 2, p = 0.04) and 0.58 (K = 16, p = 0.015);
  - eps 0.05: 0.70 (p = 0.002) and 0.74 (p = 0.001).
- Local M1 shows no such rise at eps 0.1 (0.13, p = 0.6).
- PC is never worse than local, because PC >= M1 pointwise (EVALUATION-02). Its excess over its own bound is concentrated in hard cities:
  - Charlotte: PC16 V 0.147 at eps 0.1 and 0.213 at eps 0.05, against bounds of about 0.095;
  - Houston: 0.127 and 0.160.
- Easy cities are over-protected: Columbus 0.007, Chicago 0.04.
- Fresh-27 vs G2a-24 (from e1b.py, M3 K = 16):
  - mean list minus oracle: −0.1 vs +5.7 beams;
  - V: 0.142 [city bootstrap 0.104, 0.182] vs 0.097 [0.037, 0.155].

**Why it matters.** This is the paper's own theme (deployment shift) one level up, and it has a clear theory target. A shift-robust certificate needs a bound of the form

V <= frontier bound + (excess rank of the target among its sources)

with the rank shift estimated from a label-free or cheap proxy. A proved, tight version of that bound, with this empirical dose-response curve, is the strongest route to a top venue.

**Robustness limits.**
- The city permutation test gives p = 0.07 (REPORT_G2c).
- There are only 17 cities, and the design was chosen after seeing G2-c (EVALUATION-05).
- Cities are correlated: ICC of the oracle list is 0.55 in G2a-24 but 0.12 in fresh-27. That inconsistency itself needs explaining.

**Confirmation.**
- G2-d must pre-declare a hardness-gap covariate and the expected monotone relation.
- Then a one-shot run on the 4 locked test cities.
- Measured towers cannot test this: one area, 3 + 1 towers.

---

## OPPORTUNITY-03: local sweeps beat multi-city pretraining at narrow beams (SIMULATED)

**Evidence (`Paper2/G1/results.csv.gz`, 256 beams, 100 splits per tower; e4.py).**
Lookup on 19 local sweeps plus guided search, against the best model-free search:

| Tower | Reading saving (mean; 10th percentile) | Miss model-free -> guided |
|---|---|---|
| Columbus 0 | 60% (27%) | 6.4% -> 7.9% |
| Columbus 1 | 65% (45%) | 8.0% -> 7.8% |
| Columbus 2 | 28% (0%) | 10.1% -> **11.7%** |
| San Francisco 0 | 29% (0%) | 11.1% -> 9.9% |
| San Francisco 1 | 14% (0%) | 11.2% -> 11.7% |
| San Francisco 2 | 17% (0%) | 10.0% -> **12.5%** |

- The fine-tuned map model trained on six cities saves only 5–23%. So at a new tower, local measurements beat pretraining.
- G0 shows the regime boundary. Coarse search cost grows about 1.75x per doubling of beams (18 -> 32 -> 55 readings), while a good ranker stays at 3–4. At 64 beams (measured), coarse4 already reaches 0–0.2% misses with 20 readings.
- So a "codebook-oversampling regime map" is a defensible framing: where learning pays, and where it does not.

**Limits.**
- Misses exceed alpha at 2–3 of 6 towers. This is the calibration-on-selection slip noted in G1.
- Only 2 cities. The guided structure was tuned on training cities.

**Confirmation.**
- A pre-registered run with a 9 + 10 decision/calibration split, fixed structure, and new cities.
- Only after SIMULATION-3 (the codebook) is fixed.

---

## OPPORTUNITY-04: local calibration buys validity, not knowledge of the site

**Evidence (SIMULATED, e1b.py, 64 beams).** Error of the chosen list against the tower's oracle list:

| Method | Fresh-27: bias / RMSE / P(list < oracle) | G2a-24: bias / RMSE |
|---|---|---|
| Local M1, n = 9 | +2.7 / 13.4 / 0.36 | +4.3 / 14.3 |
| Local M1, n = 19 | +1.2 / 9.9 / 0.37 | +2.2 / 10.7 |
| Borrowed M3, K = 16 | −0.1 / **11.4** / 0.47 | +5.7 / 14.9 |
| PC, K = 16 | +3.2 / 12.9 / 0.34 | +5.8 / 14.2 |

- Within one tower, the 9-sweep local list varies with SD 13.8–13.9 beams. That is *larger* than the spread between towers (oracle SD 7.9–11.4).
- So local calibration is valid because it is conservative (the maximum of 9 scores), not because it measures the site.
- This is the quantitative case for a shrinkage or empirical-Bayes list rule with a local validity fallback, the gap EVALUATION-02 says PC does not fill.
- The fair comparison is PC vs a local rule at the **same mean list length**.

---

## OPPORTUNITY-05: shift in time within one site (pointer)

DATA-03 (data audit) reports a time-forward miss of 12.3% (SE 0.3) at scenario 4, against 9.5% with random splits. The other four dev scenarios show no excess.

- If it holds, the deployment-shift story gains a second axis (time) that needs no new site.
- I did not re-run it.
- **Confirmation:** a pre-registered time-forward design on all dev scenarios, with both rankers and several cut points, then College Ave in time order.

## Suggested headline structure (if 01 and 02 confirm)

1. **Theory:**
   - the product frontier (G2-a T3);
   - a shift-sensitivity term for site-level certificates (new, needed).
2. **Empirical law:**
   - borrowing keeps the average risk but concentrates it on hard sites (01);
   - city shift moves certificates off their bound in proportion to hardness (02).
3. **Practice:** a regime map of when learning or calibration pays against coarse search (03), with coarse search as the mandatory baseline.
