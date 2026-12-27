# Week 6 report: difficulty-aware list lengths

Run 2026-12-19, 10 min. Protocol: [PROTOCOL.md](PROTOCOL.md), committed before the run (765d229). MEASURED data, development groups A = {1, 2}, B = {3, 4}, E = {7}; 5, 6, 8, 9 locked. Same splits as Week 5 (100 per scenario; ± values are Monte Carlo errors over splits that reuse sequences).

## What was run

Each request gets its own list length: k(x) = ⌈q · d(x)⌉. The difficulty d(x) is learned on the **source sites only** from four label-free features (distance to the nearest fit sweep, range from the tower, ranker confidence, ranker entropy). The scale q is set by split conformal on the new site's own calibration sweeps only, so the 10% guarantee at the new site is the same as for a single fixed length. Also tested: lists as a window of adjacent beams around the top prediction, fixed (`window_cp`) or difficulty-scaled (`norm_window_cp`).

## Pre-registered results

| Hypothesis | Result |
|---|---|
| H1: every method keeps ≤ 10% misses | **PASS** (5.8–11.3% by group, all within 2 MC SE) |
| H2 (primary): `norm_cp` shorter than one fixed length at 6+9 in ≥ 2 groups, both rankers | **CONFIRMED** (groups A and E; no change in B) |
| H3: window lists shorter | **NOT CONFIRMED**; fixed windows are longer in B and E; difficulty-scaled windows help strongly in A only |

Mean list size (beams out of 64) at the new site, miss rate in brackets:

| Budget | Ranker | Rule | A | B | E |
|---|---|---|---|---|---|
| 15 (6+9) | lookup | one fixed length | 35.3 (8.5%) | 38.2 (8.4%) | 30.4 (11.3%) |
| 15 (6+9) | lookup | **difficulty-aware** | **29.6** (7.9%) | 37.9 (9.0%) | **27.0** (11.1%) |
| 15 (6+9) | transfer | one fixed length | 30.8 (8.7%) | 37.0 (9.7%) | 33.5 (10.5%) |
| 15 (6+9) | transfer | **difficulty-aware** | **27.9** (8.2%) | 36.7 (9.1%) | **27.8** (9.7%) |
| 25 (16+9) | lookup | one fixed length | 23.0 (8.3%) | 30.6 (9.4%) | 28.2 (9.3%) |
| 25 (16+9) | lookup | **difficulty-aware** | **18.7** (7.7%) | 30.2 (8.7%) | **23.1** (8.8%) |
| 25 (16+9) | transfer | **difficulty-aware** | **17.5** (8.7%) | 30.6 (9.0%) | **25.4** (8.4%) |

Paired savings against one fixed length (6+9): A −5.7 / −2.9 beams, E −3.4 / −5.8 beams (lookup / transfer), B −0.4 / −0.2 (not significant).

## What it says

1. **Other sites can shorten lists safely.** Learning only *which requests are hard* from other sites, and leaving the guarantee to the new site's own 9 sweeps, saves 3–7 beams per request (10–20%) at two of three sites, with no loss of the 10% guarantee anywhere. Where it does not help (site group B) it costs nothing.
2. **What makes a request hard transfers across sites.** In every model, a request far from the nearest fit sweep needs a longer list, and a request far from the tower a shorter one (exploratory, coefficients in `summary.txt`). Ranker confidence and entropy added little.
3. **Windows of adjacent beams are not a general fix.** Fixed windows are 4–12 beams longer at B and E. A difficulty-scaled window gave the shortest lists seen so far at site group A (23.1 at budget 15, 16.0 at budget 25) but was longer at B.
4. **Best combinations so far:** budget 25 (16 fit + 9 calibration) with difficulty-aware lists gives 17–31 beams with ≤ 10% misses. That is 50–73% fewer beam readings per request than a full sweep.

## Exploratory notes

- The entropy feature was almost constant, so its coefficient was unstable in a smoke test with few draws; with 20 draws per source scenario the full run was stable. A smaller feature set may do as well; not tested.
- Group B (scenarios 3–4) gains nothing from any method. B also had the worst measured nearest-neighbour agreement in Gate 0 (0.41–0.52), suggesting noisy GPS or labels there.

## Limits

Development sites used in Weeks 1–5; guarantee is marginal (hard requests may miss more often than easy ones); one position per sequence; three site groups.

## What it means for the paper

This is the first method result: **a difficulty-aware, power-aware conformal list that borrows structure from other sites but takes its guarantee only from the new site**. It is valid by construction under any site shift (the difficulty model is fixed before target calibration), shortens lists where structure transfers, and degrades gracefully to the plain fixed-length list where it does not. Next: (a) conditional checks (miss rate for near vs far requests); (b) compare against SCAN-BEST-style weighted CRC; (c) freeze the recipe and write the confirmation protocol for locked sites 5, 6, 8, 9.
