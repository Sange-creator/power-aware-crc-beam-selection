# Week 11 protocol: per-group (Mondrian) calibration by distance from the tower

Written 2026-12-19 before any code for this week ran. Development sites 1, 2, 3, 4, 7 only (already seen: development evidence). College Ave is not read.

## Why

Week 10: one list length that meets 10% on average misses up to 20% for some groups (strongest-signal requests, mostly near the tower), and difficulty-aware lists do not fix the worst group. Mondrian conformal calibrates each group separately, which guarantees ≤ α misses **within each group**, but only for groups known before the sweep. Distance from the tower is known from GPS, so it can define the groups.

## Methods (α = 0.1)

Groups: **near / far**, split at the median distance from the tower of all requests in that split's pool at the new site (positions only, no powers: keeps exchangeability).

| Name | Score | Calibration |
|---|---|---|
| `power_cp` | S | one cutoff from all calibration sweeps |
| `norm_cp` | S / d(x) | one cutoff (Week 6 method) |
| `mondrian` | S | one cutoff per group from that group's calibration sweeps; a group with fewer than 9 gets 64 beams |
| `mondrian_norm` | S / d(x) | as `mondrian`, on the normalised score |

Allocations: budget 15 = 6+9; budget 25 = 16+9 and **6+19** (more calibration sweeps so each group can have ≥ 9). Same rankers, seeds, source fits, 100 splits per scenario as Weeks 7 and 10.

## Evaluation groups

- **near / far** (the Mondrian groups: the guarantee should hold here by design)
- signal thirds, off-axis-angle thirds, day / night (as Week 10; not used by any method)
- Worst group = highest miss over all of the above, per split.

## Hypotheses

- **H1 (group validity).** At 6+19, `mondrian` and `mondrian_norm` miss ≤ 10% (within 2 SE) in both near and far, every site group and ranker.
- **H2 (worst group).** At budget 25, the worst-group miss of `mondrian_norm` (6+19) is lower than that of `norm_cp` (16+9) by more than 2 SE in at least 2 of 3 site groups, for both rankers.
- **H3 (cost).** The mean list of `mondrian_norm` (6+19) is no longer than that of `power_cp` (16+9) in at least 2 of 3 site groups for both rankers.

## Decision

- H1 + H2 + H3: per-group calibration becomes the paper's group-wise method and a criterion for College Ave.
- H1 + H2, not H3: report as a trade-off (group reliability costs N beams); the paper states the price.
- Not H2: report that per-group calibration by range does not reach the worst groups (they are not range-defined); the limit stands.
- At budget 15 (6+9), `mondrian` must return 64 beams for nearly every request by construction; this is reported, not tested.

## Outputs

`Week11/mondrian.py`, `results.csv.gz`, `summary.txt`, `REPORT.md`.
