# P0 report: literature overlap, data quality, robustness, honest error bars, headroom

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E4, E7. Numbers below are kept as originally reported.

Run 2026-12-19. Protocol: [PROTOCOL.md](PROTOCOL.md), committed (a41985e) before the code. MEASURED data, development scenarios 1, 2, 3, 4, 7 only, `lookup` ranker, 6 fit + 9 calibration sweeps, α = 0.1, 100 splits. Runtime a few seconds. Exploratory follow-ups are labelled.

## 1. Literature overlap (OCPQ, GHCP, semi-bandit online conformal)

Each paper was read in full through its arXiv HTML. Some appendices were read only through summaries (noted in the log).

| Our candidate | Closest paper | What it already covers | What remains specific to beams | Decision |
|---|---|---|---|---|
| **D2**: many sites + few local sweeps | **GHCP** (Mallick, Tchetgen Tchetgen, Dobriban, Lee, arXiv 2608.15500) | Finite-sample coverage for a new group that already has o observations, using K reference groups through a random "donated" group size. Global/local merged predictor. Slack ≈ (1 + E ρ_o)/K. Beats hierarchical CP and within-group split CP at small o. | Rank-type, power-aware scores (GHCP is regression, absolute residual); very small K (2–4 towers), where its slack is large; concept shift between towers | **Drop D2 as theory.** **Add GHCP as a baseline in the letter** (it targets exactly our setting). |
| **D3**: online with sparse full-sweep probes | **OCPQ** (Skalse, Pona, Simeone, Paoletti, arXiv 2608.07139) | Each round: predict a set **or** query, never both. Misses never observed. Oblivious adversary. Coverage ≥ β − O(T^-1/3) with a T^-1/3 query rate. Set-valued truth in an appendix. Images and LLM experiments, no wireless. | In beams a query (full sweep) **also serves** the request, with no miss, at a cost of 64 readings. The objective becomes readings, not coverage. This looks like a modest modification of OCPQ. | **Defer D3.** Not for the letter. A possible later application paper. |
| (D3 feedback model) | Ge, Bastani, Bastani (ICML 2025); Yang, Kim, Park (ICLR 2026) | Semi-bandit: the label is seen when it lies inside the set | Our feedback is weaker: after a partial sweep we never learn whether a better beam exists | Their algorithms do not apply directly. Cite as related. |

**Consequence:** the ML-theory route through D2/D3 is largely taken. Remaining theory candidates are D4 (readings lower bound) and D5 (label-free impossibility, mostly an explanation). This supports the letter-first decision (D23).

## 2. C1: GPS–beam time alignment (pre-registered)

| Scenario | Best lag (samples) | Metres | Spearman at 0 → at best | Lag present? |
|---|---|---|---|---|
| 1 | 0 | 0 | 0.990 | no |
| 2 | −4 | −1.7 | 0.975 → 0.988 | yes (small) |
| **3** | **−6** (window edge) | **−6.5** | **0.800 → 0.956** | **yes (large)** |
| 4 | +1 | +1.3 | 0.951 → 0.964 | yes (small) |
| 7 | −1 | −2.2 | 0.958 → 0.959 | no |

- **Scenario 3 has a real GPS–beam misalignment of about 6.5 m.** Its calibrated GPS lags or leads the beam data by about 6 samples.
- The exploratory window of ±20 samples confirms the optimum at −6 (it is not beyond the edge).
- The "12.2 m" figure: as a one-way lag it is **not supported** (6.5 m). If it meant a ±6.1 m span ("bidirectional"), it is consistent with what we see. The protocol's rule tested the one-way reading.
- Scenario 3 is in group B, which earlier weeks found hardest (Week 6: worst nearest-neighbour agreement). This is a likely cause.

## 3. C2: robustness of the letter's headline claims (pre-registered)

- **A3 (local 9-sweep calibration holds ≤ α + 2 SE) holds in all 3 groups in all 6 variants:** 1 dB / 0.2 dB / exact best, each raw and noise-floor-subtracted. Misses range 8.1–11.3%.
- **A2 (a borrowed cutoff misses > α + 2 SE somewhere) holds in all 6 variants, but only in group B** (11.9–14.5%). In groups A and E the borrowed cutoff over-covers: misses 4.3–8.2%. At group E its lists are longer than local (37 vs 30 beams at 1 dB raw); at group A they are about equal (35 vs 35).
- So by the pre-registered rule the claims are **robust in all 6 variants**. The honest wording, though, is that borrowed cutoffs are **unreliable in both directions**: unsafe at one group, over-covering and wasteful at another, about right at the third. It is not "borrowed always under-covers."

**Exploratory (after seeing the result):** is group B's failure a GPS artefact of scenario 3?

| Group B variant | Local miss | Borrowed miss |
|---|---|---|
| As in C2 (3 + 4) | 8.6% | 13.8% |
| Scenario 4 only | 9.1% | **12.6%** |
| Scenario 3 lag-corrected (L = −6) | 9.5% | **13.1%** |

The failure survives both, so it is not caused by the GPS lag. Independent support: Week 8's locked site 8/9 (borrowed reweighted cutoff 11.8%) and Week 5 (up to 26% with other rankers and fit sizes).

## 4. C3: honest uncertainty (W7), sequence-level bootstrap (pre-registered)

| Group | Local miss [95% CI] | Borrowed miss [95% CI] | Sequences |
|---|---|---|---|
| A | 8.6% [7.5, 9.6] | 8.2% [7.2, 9.2] | 62 |
| B | 8.6% [7.8, 9.3] | **13.8% [12.8, 14.8]** | 124 |
| E | 11.3% [10.1, 12.7] | 4.3% [3.6, 5.1] | 62 |

A2 holds by interval (B's lower end 12.8% > 10%). A3 holds by the rule (all upper ends ≤ 13%).

- **Flag for the letter:** group E's local miss interval lies slightly *above* 10% (10.1–12.7%). The guarantee is an average over calibration draws. With 9 sweeps and one site (62 sequences), a 1-point excess is within what reused splits can produce, but a reviewer will see it. The letter must show it and explain it, not hide it.
- These intervals replace the Monte Carlo SEs in the letter.

## 5. C4: headroom, the gate for big model training (D7) (pre-registered)

| Group | `lookup` top-1 / search readings | A ranker needs about… | …to beat free search (12/14/14) by 20% |
|---|---|---|---|
| A | 0.27 / 14.7 | top-1 ≈ 0.60–0.75 (σ 2–3 dB) | 8.0–10.5 readings |
| B | 0.23 / 19.2 | top-1 ≈ 0.87 (σ 1 dB) | 11.8 (even then only −16%) |
| E | 0.44 / 12.1 | top-1 ≈ 0.48 (σ 3 dB) | 10.2 |

- **D7 gate: FAIL (1 of 3 groups).** On this hardware a better ranker pays only if its top-1 accuracy rises far beyond the current 0.23–0.44, by 30–60 points.
- A perfect ranker would give 4–10 readings. **Big model training is not pursued on DeepSense 64-beam data.** It moves to the labelled narrow-beam simulation (D4), if D4 survives.

## 6. C5: time order (pre-registered)

- In all 5 scenarios `seq_index` is non-decreasing in file order, and within-sequence steps are steady (median 0.4–2.2 m).
- An online replay is **feasible**, with the stated assumption that sequence order is time order (no timestamps).

## 7. What changes

1. **Letter thesis wording:** "borrowed cutoffs are unreliable in both directions (unsafe in one group, 12.6–13.8%; over-covering and wasteful in another)" replaces "borrowed fails". Locked site 8/9 is the independent support.
2. **Letter baselines:** add **GHCP** (it targets our exact setting) alongside SCAN-BEST-style reweighting.
3. **Error bars:** sequence-level bootstrap intervals throughout.
4. **Data note:** scenario 3 has about 6.5 m GPS–beam misalignment. Report it and show that the conclusions survive correcting or removing it.
5. **Big training (D7):** not on this hardware (gate failed).
6. **Theory:** D2 dropped (GHCP), D3 deferred (OCPQ). D4 is the only theory gate after the letter.
7. **Group E local over-coverage flag:** show it in the letter.

## Files

`checks.py`, `summary.txt`, `run.log`, `results_c2.csv.gz`, `results_c4.csv.gz`; exploratory `exploratory_lag.py` and `exploratory_lag.txt`.
