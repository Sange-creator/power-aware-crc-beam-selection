# Week 10 protocol: do difficulty-aware lists help groups they were not built for?

Written 2026-12-19, before any code for this week was run. Development sites only (1, 2, 3, 4, 7); these were already seen, so results here are **development evidence**, not confirmation. College Ave (DeepSense 32–34) is not read.

## Why

Internal review (`paper/REVIEW.md`, point 1): the "hardest third" in Weeks 7–8 is defined by distance to the nearest fit sweep, which is a feature of the difficulty model d(x). Lower misses there are partly built in. This week asks whether the benefit holds on groups defined by things d(x) does not use.

## Setup (unchanged from Week 7)

Same groups (leave-one-group-out over A={1,2}, B={3,4}, E={7}), rankers (lookup, transfer), difficulty features and fit on sources, budgets 15 (6+9) and 25 (16+9), α = 0.1, 100 splits per scenario, 3 seeds, 20 source draws. Methods: `power_cp` (one fixed length) and `norm_cp` (difficulty-aware).

## Groups (strata) of test requests, per split, terciles within the split's test requests

| Family | Variable | Used by d(x)? |
|---|---|---|
| **signal** | strongest beam power of the request (dB), low / mid / high | No (needs the sweep; evaluation only) |
| **angle** | off-axis angle: absolute bearing from the tower minus the median bearing of that split's test requests | No |
| **light** | scenario-level: day (1, 3, 7) vs night (2, 4) | No |
| range (reference) | distance to tower | **Yes** |
| fit distance (reference, = Week 7) | distance to nearest fit sweep | **Yes** |

Main analysis uses only the three families marked "No". Reference families are reported, labelled as built into d(x).

## Hypotheses (decided before running; all at budget 15 = 6+9 unless stated)

- **H1 (problem exists on independent groups).** `power_cp` misses more than 10% by over 2 MC SE in at least one non-reference stratum in at least 2 of 3 groups, for at least one ranker.
- **H2 (benefit on weak signals).** On the low-signal tercile, `norm_cp` miss is lower than `power_cp` by more than 2 SE in at least 2 of 3 groups, for both rankers.
- **H3 (worst group).** The worst stratum miss over all non-reference strata is lower for `norm_cp` than for `power_cp` (per-split paired difference, more than 2 SE below zero) in at least 2 of 3 groups, for both rankers.
- **H4 (no harm).** No non-reference stratum has `norm_cp` miss above `power_cp` miss by more than 2 SE, in any group, ranker or budget.

## Decision

- If H2 and H3 hold: the paper may say difficulty-aware lists serve hard requests better, defined independently of the method; this becomes a pre-registered criterion for the College Ave confirmation.
- If they fail: the paper drops the "hard requests" claim, keeps only validity plus shorter lists, and says plainly that the improvement was confined to the built-in group.
- If H4 fails: report the harmed group; it becomes a limit in the paper.

## Outputs

`Week10/strata.py`, `results.csv.gz` (one row per group × scenario × split × budget × ranker × method × stratum), `summary.txt`, `REPORT.md`.
