# Week 12 protocol: stronger baselines and ablations

Written 2026-12-19 before any code for this week ran. Development sites 1, 2, 3, 4, 7 only (development evidence). College Ave is not read.

## Why

Internal review point 3 (weak baselines) and point 5 (no ablations). A list of 26 of 64 beams must be compared with (a) other variable-size conformal sets, and (b) beam search that needs no model and no calibration.

## Methods

Same rankers, seeds, source fits and splits as Weeks 7, 10 and 11 (100 splits per scenario). Good beam = within 1 dB of the strongest of all 64. A "reading" = one beam measured for that request.

**Conformal lists (guarantee ≤ α misses at the new site):**
- `power_cp`: one list length (fixed).
- `norm_cp`: ours, difficulty-aware.
- `aps`: adaptive prediction sets (Romano et al. 2020) without randomisation. Beam probabilities p = ranker profile normalised to sum 1; score = probability mass of beams ranked up to and including the first good beam; list = shortest ranked prefix whose mass reaches the cutoff.
- `raps`: APS plus penalty λ·max(0, rank − k_reg) (Angelopoulos et al. 2021). (λ, k_reg) chosen from {0.001, 0.01, 0.1} × {1, 5, 10} to give the shortest lists on **source** sites only, per held-out group, ranker and seed; never tuned on the new site.

**Model-free beam search (no model, no site data, no guarantee):**
- `coarse4`: measure every 4th beam (16 readings), then the 4 beams within ±2 of the best one: 20 readings.
- `coarse8`: every 8th beam (8), then ±1..±4 around the best (8): 16 readings.
- `coarse2`: every 2nd beam (32), then ±1 (2): 34 readings.

**Model-guided local search (no guarantee):**
- `climb`: measure the ranker's top beam and its two neighbours, move to the best, repeat until no neighbour is stronger. Readings vary.

## Ablations (`norm_cp`, 6+9 and 16+9)

- d(x) from one feature at a time: distance to nearest fit sweep only; range only; ranker confidence (top-1/top-2 gap and entropy) only.
- α ∈ {0.05, 0.1, 0.2} for `power_cp` and `norm_cp` at 6+19 (α = 0.05 needs ≥ 19 calibration sweeps).

## Hypotheses (budget 15 = 6+9 unless stated)

- **H1 (validity of new conformal baselines).** `aps` and `raps` miss ≤ 10% within 2 SE in every site group and ranker (sanity).
- **H2 (ours vs APS/RAPS).** `norm_cp` mean list is shorter than both `aps` and `raps` by more than 2 SE in at least 2 of 3 site groups, for both rankers.
- **H3 (model-free search fails the target).** `coarse4` (20 readings) misses more than 10% by over 2 SE in at least 2 of 3 site groups.
- **H4 (readings).** Reported, not tested: miss rate vs mean readings for all methods, at budgets 15 and 25.

## Decision

- If H3 is NOT confirmed (cheap model-free search already meets 10% with about 20 readings), conformal lists of 20–30 beams have no practical advantage; the paper must say so and reframe around guarantees for searches, not list length.
- If H2 fails: ours is not shorter than standard adaptive sets; the paper presents APS/RAPS-with-target-calibration as equally valid and keeps only the cross-site findings.

## Outputs

`Week12/baselines.py`, `results.csv.gz`, `summary.txt`, `REPORT.md`.
