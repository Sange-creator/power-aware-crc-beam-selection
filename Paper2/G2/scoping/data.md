# G2 scoping: can 24 simulated towers support a many-tower site-calibration study? (data feasibility)

**Label: SIMULATED (DeepMIMO v4, Remcom, 28 GHz, 64-element ULA). EXPLORATORY. No protocol was written before this check, so nothing here is a confirmatory result.**
No DeepSense data was opened (no scenario 5, 6, 8 or 9; no College Ave 32-34). Nothing was downloaded. No repo file other than this one was written. Nothing was committed.

Date: 2026-12-21. Author role: data scientist (scoping agent "data").

## What was run

- Input: the 24 tower files `Sim/out/deepmimo/<city>/g1_bs<i>_beams.npz` (8 cities x 3 towers). Format from `Paper2/G1/build.py`: `power` (users x 256 beams, linear), `xy` (array frame, m), `los` (0/1), `split`, `map`, `tx_height`. Users are already limited to those with a path and within +-60 deg of boresight.
- Raw grid counts (for the no-path fraction) from `data/deepmimo/deepmimo_scenarios/<city>/power_t00<i+1>_tx000_r000.mat` (rows with all-NaN power = no path).
- Two beam resolutions: 256 beams as stored, and 64 beams made by grouping 4 adjacent beams and taking the max power (to match the real 64-beam setting).
- Noise floor: added power = median per-user peak x 10^(-25/10), per tower and resolution (as `Paper2/G0/headroom.py`, "main").
- Score: 1-based rank of the first beam within 1 dB of the best (good = P >= max x 10^-0.1). Ties in the ranker broken stably.
- Users with zero power in all beams (all paths behind the array; 0-11% per tower) were **excluded** from scoring: every beam is "good" for them (noise only), so they would make every list look better.
- Sweeps: one random user per 10 m tile, distinct tiles (as in G0). Per draw: 19 fit sweeps (first 6 used for n_fit = 6), the next 19 tiles are local calibration sweeps (first 9 used for n_cal = 9), the rest form the tower's test population (random 3000 users, or all remaining for small towers). R = 40 independent draws per tower.
- Rankers (no training):
  - `pop_all`: best-beam frequency over **all** users of the tower (a "known tower prior" upper reference; ties broken by mean normalised profile).
  - `pop6`, `pop19`: best-beam frequency over the 6 or 19 fit sweeps (ties broken by mean normalised profile of those sweeps).
  - `lookup6`, `lookup19`: 1/(1+d^2)-weighted vote of normalised power profiles of the 6 or 19 fit sweeps (`headroom.lookup`).
- Quantities per (tower, draw, ranker, resolution): population 90% quantile q90 of the score; local split-conformal quantile from n_cal sweeps and its true miss.
- Borrowing (leave-one-tower-out): for a held-out tower and draw, each source tower uses its own ranker with its own sweeps (same draw index). Rules: `pooled` = 90% quantile of the equal-weight mixture of source score distributions (population level, i.e. infinite source data; this is the best case for borrowing); `qoq` = the ceil(0.9(K+1))-th smallest of the K source q90s (GHCP-like conservative rule; all beams if K < 9); `max` = max of source q90s. Miss = P(held-out score > borrowed quantile). Sources: K = 2, 3, 5, 9, 12, 17, 23 random towers (one subset per draw), the 2 same-city towers, 2 random other-city towers, and leave-one-city-out (21).
- Scripts (scratchpad, not in repo): `/private/tmp/claude-501/s/825986092096/scratchpad/g2data/raw_counts.py`, `/private/tmp/claude-501/s/825986092096/scratchpad/g2data/hetero.py`, `/private/tmp/claude-501/s/825986092096/scratchpad/g2data/analyse.py`. Full text output: `/private/tmp/claude-501/s/825986092096/scratchpad/g2data/out/analysis.txt`. Seeds fixed in code.
- Runtime (Apple M1, system python3, numpy/pandas): raw counts 0.2 s; scoring 109 s (24 towers x 2 resolutions x 5 rankers x 40 draws); analysis 5 s. Total about 2 minutes. A protocol-grade run with 200 draws and all users would be about 10-15 minutes.

## 1. Per-tower table (SIMULATED)

grid = raw DeepMIMO grid points; nopath = fraction of grid with no path at all; users = kept users (path and within +-60 deg); los/nlos/zero = fractions of kept users (zero = no path in front half-plane, excluded from scoring). q columns = median over 40 draws of the population 90% quantile of the score.

| city | bs | grid | nopath | users | los | nlos | zero | q256 pop_all | q256 lookup6 | q256 lookup19 | q64 pop_all | q64 pop6 | q64 lookup6 | q64 lookup19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| newyork | 0 | 31719 | 0.49 | 6014 | 0.19 | 0.81 | 0.00 | 41 | 95 | 54.5 | 14 | 25.5 | 24.5 | 17.5 |
| newyork | 1 | 31719 | 0.53 | 8644 | 0.26 | 0.70 | 0.04 | 61 | 124 | 100 | 20 | 36.5 | 35 | 26 |
| newyork | 2 | 31719 | 0.45 | 9372 | 0.34 | 0.66 | 0.00 | 86 | 114 | 99 | 27 | 39 | 33.5 | 27 |
| santaclara | 0 | 33345 | 0.22 | 18830 | 0.41 | 0.57 | 0.02 | 53 | 96 | 79 | 17 | 29 | 29 | 23 |
| santaclara | 1 | 33345 | 0.20 | 17513 | 0.30 | 0.70 | 0.00 | 81 | 129.5 | 105 | 25 | 38.5 | 36.5 | 28.5 |
| santaclara | 2 | 33345 | 0.22 | 16458 | 0.47 | 0.52 | 0.00 | 100 | 143 | 121 | 29 | 41 | 39 | 35 |
| columbus | 0 | 42720 | 0.75 | 4276 | 0.16 | 0.84 | 0.00 | 10 | 14 | 12 | 3 | 4 | 4 | 4 |
| columbus | 1 | 42720 | 0.72 | 6805 | 0.09 | 0.81 | 0.09 | 18 | 22 | 18 | 6 | 7 | 6 | 5 |
| columbus | 2 | 42720 | 0.65 | 9893 | 0.54 | 0.46 | 0.00 | 55 | 65 | 56 | 14 | 17.5 | 17 | 16 |
| chicago | 0 | 27800 | 0.62 | 9093 | 0.37 | 0.64 | 0.00 | 64 | 105 | 90 | 20 | 29.5 | 27 | 23 |
| chicago | 1 | 27800 | 0.71 | 3533 | 0.35 | 0.65 | 0.00 | 90 | 117.5 | 95.5 | 31 | 37 | 33 | 27.5 |
| chicago | 2 | 27800 | 0.75 | 2101 | 0.44 | 0.56 | 0.00 | 29 | 41 | 40 | 9 | 14 | 14 | 12 |
| houston | 0 | 31108 | 0.38 | 16250 | 0.17 | 0.83 | 0.00 | 44 | 104 | 63.5 | 15 | 27 | 27 | 17.5 |
| houston | 1 | 31108 | 0.21 | 18846 | 0.28 | 0.72 | 0.00 | 73 | 127.5 | 99 | 21 | 36 | 36.5 | 26 |
| houston | 2 | 31108 | 0.20 | 13419 | 0.37 | 0.63 | 0.00 | 105 | 174.5 | 142 | 31 | 54 | 49.5 | 41 |
| phoenix | 0 | 42372 | 0.68 | 6324 | 0.02 | 0.89 | 0.09 | 20 | 120.5 | 64 | 8 | 37.5 | 33 | 15 |
| phoenix | 1 | 42372 | 0.45 | 16897 | 0.35 | 0.65 | 0.00 | 75 | 100.5 | 86 | 22 | 28 | 28 | 23 |
| phoenix | 2 | 42372 | 0.42 | 13679 | 0.40 | 0.61 | 0.00 | 116 | 132.5 | 120.5 | 33 | 40 | 39 | 34 |
| philadelphia | 0 | 39196 | 0.71 | 9765 | 0.32 | 0.57 | 0.11 | 39 | 92.5 | 54 | 13 | 25 | 25.5 | 15 |
| philadelphia | 1 | 39196 | 0.79 | 4195 | 0.47 | 0.53 | 0.00 | 55 | 98.5 | 85 | 16 | 27 | 28 | 22 |
| philadelphia | 2 | 39196 | 0.70 | 6436 | 0.21 | 0.77 | 0.02 | 21 | 29 | 22 | 7 | 9 | 9 | 7 |
| sanfrancisco | 0 | 40376 | 0.50 | 10536 | 0.30 | 0.68 | 0.03 | 51 | 95 | 73 | 18 | 28.5 | 30 | 24 |
| sanfrancisco | 1 | 40376 | 0.48 | 14592 | 0.24 | 0.74 | 0.02 | 71 | 125.5 | 104.5 | 22.5 | 35 | 34 | 28.5 |
| sanfrancisco | 2 | 40376 | 0.47 | 16735 | 0.25 | 0.75 | 0.00 | 79 | 143.5 | 106 | 23 | 47 | 44.5 | 27.5 |

Notes:
- Every tower has 2,101-18,846 usable users and at least 48 distinct 10 m tiles (Chicago bs2 is the smallest: 48 tiles, enough for 19 fit + 19 cal sweeps but little test-tile diversity). Raw grids are 20-79% no-path.
- LoS share 2-54%; most towers are NLoS-dominated. q90 correlates more with coverage size (Spearman with #users 0.47-0.55) than with LoS share (0.16-0.43).
- With these training-free rankers lists are long: median q90 is 19-30 of 64 beams (64-beam version) and 58-108 of 256 beams. A trained ranker would shorten lists but the heterogeneity pattern is what matters here.

## 2. Cross-tower spread of q90 (SIMULATED)

Median over draws per tower, then across the 24 towers:

| beams | ranker | min | p25 | median | p75 | max | max/min | CV | median within-tower IQR over draws |
|---|---|---|---|---|---|---|---|---|---|
| 64 | pop_all | 3 | 13.8 | 19 | 23.5 | 33 | 11.0 | 0.45 | 0.1 |
| 64 | pop6 | 4 | 25.4 | 29.3 | 37.8 | 54 | 13.5 | 0.42 | 7.5 |
| 64 | lookup6 | 4 | 25.3 | 29.5 | 35.4 | 49.5 | 12.4 | 0.40 | 8.0 |
| 64 | lookup19 | 4 | 15.8 | 23 | 27.5 | 41 | 10.3 | 0.43 | 5.0 |
| 256 | pop_all | 10 | 40.5 | 58 | 79.5 | 116 | 11.6 | 0.48 | 2.0 |
| 256 | lookup6 | 14 | 94.4 | 104.5 | 126 | 174.5 | 12.5 | 0.40 | 28.1 |
| 256 | lookup19 | 12 | 55.6 | 85.5 | 101.1 | 142 | 11.8 | 0.43 | 20.4 |

Heterogeneity is large and stable across rankers and resolutions: the 90% quantile differs by a factor of 10-16 between the easiest tower (Columbus bs0) and the hardest (Houston bs2), coefficient of variation about 0.4-0.5. With 6 sweeps the ranker itself varies a lot from draw to draw (within-tower IQR of q90 about 8 of 64 beams), so "the tower's quantile" is itself random given the sweeps.

## 3. Local calibration reference (SIMULATED)

Split-conformal with n_cal local sweeps, true miss on the tower's population, over 24 towers x 40 draws:

| beams | ranker | n_cal | mean miss | SD | P(miss > 0.15) | per-tower mean miss range |
|---|---|---|---|---|---|---|
| 64 | lookup6 | 9 | 0.084 | 0.086 | 0.18 | 0.05-0.12 |
| 64 | lookup6 | 19 | 0.083 | 0.061 | 0.13 | 0.06-0.11 |
| 256 | lookup6 | 9 | 0.090 | 0.090 | 0.19 | 0.06-0.13 |
| 256 | lookup6 | 19 | 0.087 | 0.065 | 0.16 | 0.06-0.12 |

Other rankers are within +-0.01. This reproduces the measured-data pattern (valid on average, SD about 9% miss with 9 sweeps; real data had SD about 11%). Per-tower means slightly above 0.10 at a few towers come from spatial correlation of sweeps within tiles and finite draws; worth checking in the protocol run.

## 4. Borrowing from other towers (SIMULATED)

### 4a. Leave-one-tower-out, K = 23 sources (population-level source quantiles; best case for borrowing)

| beams | ranker | rule | mean miss | P(miss > 0.10) | P(miss > 0.15) | worst tower mean miss | towers with mean miss > 0.10 | median list / local q90 |
|---|---|---|---|---|---|---|---|---|
| 64 | pop_all | pooled | 0.097 | 0.49 | 0.25 | 0.25 | 12/24 | 1.06 |
| 64 | lookup6 | pooled | 0.099 | 0.36 | 0.22 | 0.27 | 10/24 | 1.12 |
| 64 | lookup19 | pooled | 0.098 | 0.46 | 0.19 | 0.23 | 10/24 | 1.00 |
| 64 | lookup6 | qoq | 0.032 | 0.08 | 0.04 | 0.11 | 1/24 | 1.73 |
| 64 | lookup6 | max | 0.021 | 0.04 | 0.01 | 0.07 | 0/24 | 1.84 |
| 256 | lookup6 | pooled | 0.101 | 0.42 | 0.23 | 0.26 | 11/24 | 1.07 |
| 256 | lookup6 | qoq | 0.036 | 0.08 | 0.03 | 0.12 | 1/24 | 1.61 |

Meaning: pooled borrowing is valid **on average over towers** (mean miss = 0.10, as exchangeability across towers predicts) but not per tower: 10-13 of 24 towers under-cover, worst towers 22-30% miss (64-beam lookup6: Houston bs2 0.27, San Francisco bs2 0.19, New York bs1 0.18, Santa Clara bs1 0.18, Phoenix bs2 0.18). This matches the measured finding (borrowed calibration up to 24-26% miss). The conservative quantile-of-quantiles rule is nearly per-tower valid (1 tower slightly above 0.10) but lists are 1.6-1.8x the local oracle in the median (mean 2.4-2.7x because easy towers get very inflated lists).

### 4b. K-scaling (random K sources)

64 beams, lookup6:

| K | pooled: mean miss | pooled: towers > 0.10 | pooled: worst tower | qoq: mean miss | qoq: P(miss > 0.10) | qoq: median list / local |
|---|---|---|---|---|---|---|
| 2 | 0.120 | 13 | 0.31 | 0 (all 64 beams) | 0 | 2.13 (trivial) |
| 3 | 0.114 | 12 | 0.27 | 0 (all beams) | 0 | trivial |
| 5 | 0.108 | 12 | 0.28 | 0 (all beams) | 0 | trivial |
| 9 | 0.102 | 10 | 0.26 | 0.037 | 0.095 | 1.67 |
| 12 | 0.101 | 11 | 0.27 | 0.030 | 0.064 | 1.74 |
| 17 | 0.100 | 10 | 0.27 | 0.025 | 0.048 | 1.81 |
| 23 | 0.099 | 10 | 0.27 | 0.032 | 0.080 | 1.73 |

Same picture for pop_all, lookup19 and 256 beams (full tables in the scratchpad `analysis.txt`). Findings:
- Pooled borrowing: mean miss falls from about 0.115-0.12 (K = 2) to 0.10 (K >= 9), but the number of under-covering towers stays at about 10-13 of 24 for every K. More source towers do not fix per-site validity; the gap is heterogeneity, not source sample size.
- Quantile-of-quantiles: trivial (all beams) until K >= 9 (= ceil(1/alpha) - 1), exactly the GHCP threshold, then nearly per-tower valid with lists about 1.6-1.8x local. Between K = 9 and 23 the curve is flat-ish and noisy (one subset per draw; subsets overlap heavily at large K).

### 4c. City clustering

- Variance of log q90 across towers: between-city SD 0.42-0.56, within-city SD 0.42-0.58; one-way F = 1.6-5.1 on (7, 16) df; intraclass correlation 0.17-0.58 (0.5 for sweep-based rankers). Cities cluster moderately: towers in the same city are more alike than random, but within-city spread is as big as between-city spread (e.g. Columbus 4 / 6 / 17 beams; Chicago 27 / 33 / 14).
- Borrowing from the 2 same-city towers is not safer than 2 other-city towers: 64-beam lookup6 mean miss 0.117 vs 0.128, P(miss > 0.15) 0.32 vs 0.32, worst tower 0.35 vs 0.33. Same-city lists are tighter (mean ratio 1.31 vs 1.65), so same-city borrowing is more efficient but not more valid.
- Leave-one-city-out (21 sources) gives the same numbers as leave-one-tower-out (23): 0.101 vs 0.099 mean miss, 10 vs 10 towers above 0.10. So the city itself is not a leakage channel at this scale; tower-level heterogeneity dominates.

## 5. Feasibility verdict

**A K-scaling study with these 24 towers is feasible (cheap: about 2 minutes per full sweep of settings on the M1) and partly informative.**

What it can show well (with a protocol):
1. The headline phenomenon is reproduced in simulation: borrowed calibration is valid only on average over towers; 40-50% of towers under-cover and the worst reach 25-30% miss, independent of K.
2. The K >= 1/alpha - 1 threshold for conservative hierarchical rules (trivial below 9 sources) and the 1.6-1.8x efficiency cost above it.
3. The variance of local-only calibration (SD about 9% miss at n = 9, 6% at n = 19), i.e. the gap a K + n combination should close.
4. A combined method (e.g. source prior + n local sweeps, or reweighting sources by similarity to the local sweeps) can be compared against local-only and borrowed at matched list size.

What it cannot show well:
1. **Per-site (training-conditional) guarantees.** With 24 held-out towers, a "fraction of towers with miss > alpha" has a standard error of about 0.10 at p = 0.5, and with ICC about 0.5 inside 8 cities the effective number of independent towers is only about 24 / (1 + 2 x 0.5) = 12. To check a claim like "P(site miss > alpha + eps) <= delta = 0.1" one needs roughly 100+ held-out towers (to see about 10 expected violators), ideally from 20+ cities.
2. **Large-K behaviour.** Only one K = 23 set exists per held-out tower, and random K subsets for K >= 12 overlap heavily, so the K = 12..23 part of the curve has little independent information. K-scaling up to about 1/alpha = 10 is the informative range; going beyond needs more towers.
3. Tiny towers (Chicago bs2: 48 tiles) limit how many sweeps can be split into fit / cal / test without reusing tiles.

**Extra towers needed:** for the per-site claim, about 60-100+ towers from 20+ environments. Options (each needs the user's approval; none was done here):
- More DeepMIMO v4 city scenarios (same pipeline, `Paper2/G1/build.py`; each city adds 3 towers; download approval required).
- Sionna RT towers on new OSM areas with the existing `Sim/` pipeline (labelled SIMULATED; slower; check realism per the simulation skill).
- Cheap within-dataset augmentation (re-pointing each tower's array to 2-3 boresights, or splitting coverage into angular sectors) can add pseudo-towers, but they are correlated with the parent and must be treated as clusters, not independent sites.

**Recommendation:** write the G2 protocol for K = 2..23 on the 24 towers now (main analysis K <= 12, with K = 17, 23 as descriptive), with towers as the unit, city as a cluster for confidence intervals (city-level bootstrap), 64-beam coarsened as primary and 256 as secondary, zero-power users excluded, and `lookup6` + `pop_all` as training-free rankers. Treat the per-site / training-conditional question as needing an extension to 60-100+ towers before any claim. Real DeepSense dev sites remain the measured anchor; locked sites stay closed.

## Limits

- SIMULATED and EXPLORATORY: settings (tile size, n_fit, rules) were chosen while looking; nothing here is confirmatory.
- "pooled" uses population-level source distributions (best case); real borrowing from n sweeps per source tower would be noisier.
- Rankers are deliberately simple; a trained ranker changes list sizes and may change heterogeneity.
- Zero-power users excluded; including them would lower q90 at 6 towers (the 0-11% with no front-facing path).
- One random source subset per (held-out tower, draw); K-scaling curves for K > 12 are not independent across K.
