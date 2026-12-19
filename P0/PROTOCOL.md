# P0 checks protocol: data quality, robustness, honest error bars, headroom

Written 2026-12-19, before any P0 check code exists. P0 was approved by the user (D23). MEASURED data, development scenarios 1, 2, 3, 4, 7 only. Locked and used scenarios 5, 6, 8, 9 and College Ave are not read. Ranker: `lookup` only (no training, fast). Budget 6 fit + 9 calibration, α = 0.1, 100 splits per scenario, same split seeds as Weeks 5–13 (`one_per_sequence`, seed 1000·t + split).

These are **audits**, not new methods. Each has a fixed reading rule, so that the result cannot be argued after the fact.

## C1. GPS–beam time alignment (the "scenario 3 residual GPS lag" question)

- **Data:** within each sequence, rows in file order (assumed time order; checked in C5).
- **Measure:** bearing of the car from the tower, atan2(east, north). Pair the best-beam index at row t with the position at row t + L, for lags L ∈ {−6, …, +6} samples, within sequences only.
- **Score:** |Spearman ρ| between bearing and best-beam index over all pairs (one monotone mapping per scenario). Lag in metres = L × median distance between consecutive positions in that scenario.
- **Reading rule:**
  - "Lag present" in a scenario if the best L ≠ 0 **and** its |ρ| exceeds the L = 0 value by more than 0.01.
  - The claimed 12.2 m is "supported" for scenario 3 only if the best lag corresponds to 8–16 m in either direction.

## C2. Robustness of the letter's two headline claims to tolerance and noise floor

- **Claims:**
  - (A2) a cutoff borrowed from other site groups misses > α at some new group;
  - (A3) local 9-sweep calibration keeps misses ≤ α.
- **Variants:**
  - good beam = within **1 dB** (main), **0.2 dB**, or **exact best**;
  - each with **raw** power, and with **noise-floor-subtracted** power. The floor is per scenario: the median over samples of each sample's weakest beam power. Subtract it and clip at 1e-12. A tolerance is then applied relative to the strongest floor-subtracted beam.
- **Borrowed cutoff:** the conformal quantile of pooled source-group scores (lookup with 6 fit sweeps, 20 draws per source scenario), as in Week 5.
- **Reading rule (per variant):**
  - A2 holds if the borrowed miss exceeds α + 2 SE in at least 1 of 3 groups.
  - A3 holds if the local miss is ≤ α + 2 SE in all 3 groups.
  - The letter states the claims as robust only if both hold in **all 6 variants**. Otherwise it reports the variants where they fail.

## C3. Honest uncertainty (W7): sequence-level bootstrap

- For the main variant (1 dB, raw):
  1. give each sequence of a target group its average miss over the splits in which it was a test unit (local and borrowed rules separately);
  2. resample sequences with replacement (2,000 draws, seed 0), weighting by test appearances;
  3. report the 95% interval of the group miss rate.
- **Reading rule:** headline numbers in the letter use these intervals, not the Monte Carlo SE. A2/A3 are re-read with the interval: A2 needs the interval's lower end > α in at least 1 group; A3 needs the upper end ≤ α + 0.03 in all groups.

## C4. Headroom: can a better ranker (big model training, D7) pay on this hardware?

- **Rankers:**
  - `lookup`;
  - noisy oracles, with predicted dB = true dB + N(0, σ²), σ ∈ {0.5, 1, 2, 3, 6, 10} dB, seed fixed.
  Report the top-1 accuracy of each (ranker's top beam is good at 1 dB).
- **Output per ranker** (local calibration, 6+9; oracles use the same 9 calibration sweeps):
  - (i) conformal list size (`power_cp`);
  - (ii) conformal search readings with the Week 13 search at structure (4, 1), one k for all (`conf_search_flat`), fallback to 64 when the cutoff is infinite.
- **Reference:** the pre-registered source-tuned model-free search from Week 13 (12.0 / 14.0 / 14.0 readings for groups A / B / E at 6+9).
- **Reading rule (gate for D7):**
  - D7 goes to a pilot only if some noisy oracle whose top-1 accuracy is **at most 15 points above `lookup`'s** (in at least 2 of 3 groups) gives **≥ 20% fewer readings than the reference** in those groups.
  - Otherwise big training is not pursued on this hardware, and D7 moves to the labelled narrow-beam simulation (D4).

## C5. Time order (feasibility of an online / probe study, D3)

- Report:
  - whether `seq_index` is non-decreasing in file order;
  - sequence counts and lengths per scenario;
  - whether rows within a sequence move consistently (median step distance and its spread).
- **Reading rule:** an online replay is "feasible" only if file order is consistent with time (non-decreasing `seq_index` and steady within-sequence steps) in at least 3 scenarios. No timestamps exist, so cross-sequence time order stays an assumption and must be stated.

## Outputs

`P0/checks.py`, `P0/results_c2.csv.gz`, `P0/summary.txt`, `P0/run.log`, `P0/REPORT.md`. Expected runtime: a few minutes.
