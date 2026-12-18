# Week 5: splitting a fixed sweep budget between ranking and calibration (measured, development sites)

Written 2026-12-18, before any Week 5 result. Follows `Week4/EVALUATION_PLAN.md` steps 2–5. Development data only.

## Why this serves the paper

The paper claims a guaranteed power-aware miss rate at a new site with few full sweeps. Before proposing a new method we need the measured facts it must beat: (1) does a cutoff carried over from other sites break the 10% target under site shift, (2) how much shorter are power-aware lists than exact-best lists, and (3) with a fixed number of sweeps, is it better to spend them on the ranking or on the cutoff, and does a transferred ranker change that answer.

## Sites and units

- Site groups A = {1, 2}, B = {3, 4}, E = {7}. Leave one group out: the transferred ranker is trained on the other two groups (Week 3 `pretrain`, unchanged). Scenarios 5, 6, 8, 9 locked; loader refuses them.
- Unit = one sequence. One position drawn uniformly per sequence. Sequences per scenario: 29, 33, 52, 72, 62.
- For each target scenario and each of 100 random splits: shuffle sequences once; the first B units are target sweeps (budget B), the rest are test units. Every allocation of the same budget uses the **same** shuffled pool (paired comparison). Splits reuse units, so they are not independent trials.
- Source ranker seeds: 3 (as in Week 3). Split s uses seed s mod 3.

## Budgets and allocations (fit + calibration)

- Primary budget 15: 3+12, 5+10, 6+9.
- Secondary budget 25: 3+22, 6+19, 10+15, 16+9.
- Fit sweeps are the first f units of the pool; calibration sweeps are the next c.

## Rankers (each gives a full order of 64 beams from the fit sweeps)

- `lookup`: distance-weighted average of fit-sweep powers, weights 1/(1+d²) (Weeks 1–4).
- `transfer`: Week 3 bearing model from source groups, yaw and mirror chosen on the fit sweeps, last layer fine-tuned on them (`calib_ft`: 600 steps, lr 0.01). Settings are Week 3's; nothing retuned.

## List-length rules

Score of a sweep under a ranking: the first rank whose beam is within 1 dB of the strongest (power-aware), or the first rank holding the strongest beam (exact-best).

- `power_cp` (primary): k = ceil(0.9(c+1))-th smallest power-aware score among the c calibration sweeps; 64 if that exceeds c.
- `exact_cp`: same with exact-best scores.
- `source_cp`: zero target calibration. The same ranker procedure (same f) run at every source scenario of the other groups, one position per sequence, all source sequences pooled; k = ceil(0.9(m+1))-th smallest power-aware score. For `transfer` at source sites the model has seen those sites (in-sample), which is how a cutoff from the training sites would be set in practice.
- `fixed8`, `full64`: references.

## Metrics per (scenario, split, budget, allocation, ranker, rule)

- Miss: test unit's power-aware score exceeds k (no beam within 1 dB in the list). Failure rate = mean over test units.
- List size k. Readings for H future requests: 64·B + H·k (H = 10, 100, 1000); `source_cp` uses 64·f.
- Reported per scenario and per site group, averaged over splits, with Monte Carlo standard error over splits (labelled as such).

## Hypotheses and decision rules (fixed now)

- **H1 validity.** `power_cp` mean failure ≤ 0.10 + 2 MC SE in every scenario, allocation and ranker with c ≥ 9. A violation is reported as a failure of the setup.
- **H2 shift.** `source_cp` failure > 0.10 + 2 MC SE in at least one site group for at least one ranker. (Expected from Week 4; tests whether the problem is real.)
- **H3 power-aware gain.** `power_cp` mean list size < `exact_cp` mean list size in all three groups, at the primary allocation 5+10 with each ranker.
- **H4 budget split (primary question, no direction assumed).** At budget 15 report, per group and ranker, mean list size for 3+12, 5+10, 6+9 and the paired difference against 5+10 with MC SE. An allocation "wins" in a group if its mean list size is smallest and its paired difference to every other allocation is beyond 2 MC SE.
- **H5 ranker.** Paired list-size difference `transfer` − `lookup` under `power_cp` at each allocation. Week 3's lead (transfer helps at 3 fit sweeps) is confirmed if the difference is negative beyond 2 MC SE at 3+12 in at least 2 of 3 groups.

Anything else seen in the results is exploratory.

## Outputs

`results.csv.gz` (one row per scenario × split × budget × allocation × ranker × rule), `summary.txt`, `REPORT.md`, `run.log`. Seeds fixed in code. Runtime recorded.

## Limits known in advance

Three development groups only; splits reuse sequences; marginal guarantee only (not per split, street or time); calibration exchangeability within a site is assumed, not proven.
