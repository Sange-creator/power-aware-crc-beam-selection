# Week 10 report: do difficulty-aware lists help groups they were not built for?

Run 2026-12-19, 5 min. Protocol: [PROTOCOL.md](PROTOCOL.md), committed before the full run (commit "Week 10: protocol and code ..."). MEASURED data, development sites 1, 2, 3, 4, 7 only (already seen: development evidence, not confirmation). 100 splits per scenario; ± = Monte Carlo SE over splits that reuse sequences.

## Question

Weeks 7–8 found that difficulty-aware lists cut misses on the "hardest third", defined by distance to the nearest fit sweep. That distance is a feature of the difficulty model, so the gain is partly built in (review point 1). Here requests were grouped by things the model does **not** use: strongest-beam power (signal), off-axis angle, and day vs night.

## Pre-registered results (budget 15 = 6 fit + 9 calibration)

| Hypothesis | Result |
|---|---|
| H1: one fixed length misses > 10% on an independent group in ≥ 2 site groups | **CONFIRMED.** Strong-signal third: 20.0% / 20.8% (site 7, lookup/transfer), 13.0% (B, transfer); low off-axis third 15.6% (site 7, lookup) |
| H2: difficulty-aware lowers misses on the weak-signal third | **NOT CONFIRMED.** No change in A and E; **worse in B** (4.9% → 10.5% lookup, 5.4% → 9.4% transfer) |
| H3: difficulty-aware lowers the worst-group miss | **NOT CONFIRMED.** Worst group 16.5–24.0% vs 15.6–24.2%; no difference beyond 2 SE anywhere |
| H4: no independent group harmed | **FAIL.** Site group B, weak and middle signal thirds: +3 to +6 points, both rankers, both budgets |

## What it means

- **The problem is real and independent of our method.** A single list length that meets 10% on average misses 13–21% for some groups defined without the method's features, mostly requests with the strongest signal (close to the tower, where the best beam changes fast with position).
- **Our method does not fix it.** Difficulty-aware lists move misses along the axis they were built on (distance to fit sweeps). On the signal axis they help some cells (B strong-signal 11.0% → 3.6%) and hurt others (B weak-signal 4.9% → 10.5%), and the worst group is no better.
- **Per the protocol's decision rule:** the paper drops the claim that difficulty-aware lists "serve hard requests better". It keeps validity and shorter lists, reports the far-from-sweep result as built in, and reports the harm in B as a limit.
- **What does hold:** shorter lists at the same validity (A 35.3 → 29.6, E 30.4 → 27.0, B unchanged at 15 sweeps, lookup).

## Next step this suggests (not yet tested)

Group-wise validity needs a different tool: calibration per group (Mondrian conformal) on a group known before the sweep, such as range from the tower, or a conditional-coverage method. With only 9 calibration sweeps per site, per-group cutoffs will often fall back to 64 beams, so this is a trade-off to measure, not a free fix. Any such method must be developed here and frozen before College Ave is read.

## Limits

Development sites only; terciles are per split, so the groups are small (about 5–30 requests each per split); signal groups use the measured sweep, so they describe outcomes, not something the system could act on.
