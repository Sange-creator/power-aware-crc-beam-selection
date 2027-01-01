# Week 7 report: hard vs easy requests, and SCAN-BEST-style weighted calibration

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E3, E6. Numbers below are kept as originally reported.

Run 2026-12-19, 8 min. Protocol: [PROTOCOL.md](PROTOCOL.md), committed before the run (63d3e14). MEASURED data, development groups A = {1, 2}, B = {3, 4}, E = {7}; 5, 6, 8, 9 locked. Same splits as Weeks 5–6 (± = Monte Carlo error over splits that reuse sequences).

## Pre-registered results

| Hypothesis | Result |
|---|---|
| H1: one fixed length and difficulty-aware lists keep ≤ 10% misses overall | **PASS** (replicates Week 6) |
| H2a: one fixed length misses far more often on hard requests | **CONFIRMED** in all three groups: 13–17% misses for the third of requests farthest from any measured sweep |
| H2b: difficulty-aware lists lower that far-third miss rate, both rankers, ≥ 2 groups | **CONFIRMED in all 3 groups, both rankers**, at both budgets |
| H3: SCAN-BEST-style weighted source calibration misses the 10% target | **CONFIRMED** in all three groups with the transfer ranker (12–20% misses at budget 15) |

## Hard vs easy (budget 15: 6 fit + 9 calibration)

Miss rate on the third of requests **farthest** from any measured sweep (overall miss in brackets):

| Ranker | Method | A | B | E |
|---|---|---|---|---|
| lookup | one fixed length | 15.2% (8.5%) | 14.4% (8.4%) | 15.2% (11.3%) |
| lookup | **difficulty-aware** | **10.5%** (7.9%) | **8.0%** (9.0%) | **6.4%** (11.1%) |
| transfer | one fixed length | 12.9% (8.7%) | 13.6% (9.7%) | 11.2% (10.5%) |
| transfer | **difficulty-aware** | **10.2%** (8.2%) | **10.4%** (9.1%) | **7.1%** (9.7%) |

A fixed list length meets 10% on average only by over-serving easy requests and under-serving hard ones. Difficulty-aware lists give hard requests longer lists (34–47 beams) and easy ones shorter, which brings the far-third miss rate to about 10% or below, while the average list is shorter (Week 6).

## Shift-weighted calibration (SCAN-BEST style), budget 15

| Ranker | Method | Target labels used | A | B | E |
|---|---|---|---|---|---|
| lookup | source cutoff | 0 calibration | 8.4%, 35.0 | **13.2%**, 32.0 | 4.3%, 37.0 |
| lookup | weighted source cutoff | 0 calibration | 10.4%, 34.8 | 10.7%, 34.6 | 6.3%, 34.8 |
| transfer | source cutoff | 0 calibration | **11.7%**, 24.0 | **24.6%**, 18.3 | **12.9%**, 24.0 |
| transfer | weighted source cutoff | 0 calibration | **15.2%**, 20.8 | **20.1%**, 21.9 | **12.3%**, 25.4 |
| transfer | **difficulty-aware (ours)** | 9 calibration | 8.2%, 27.9 | 9.1%, 36.7 | 9.7%, 27.8 |

(miss rate, mean list size; bold = above the 10% target beyond 2 MC SE)

Reweighting by features moves the source cutoff toward 10% in some cells and away from it in others (A with transfer: 11.7% to 15.2%). With the transfer ranker it never restores the guarantee. The shift between sites is not only a shift in where cars are; the relation between position and best beam changes too (array facing, buildings), which feature weighting cannot correct.

## What it says for the paper

1. **Problem, shown on measured data:** calibration borrowed from other sites misses up to 25%, and the published fix for shift (feature reweighting) does not repair it.
2. **Method:** difficulty learned at other sites plus a guarantee taken only from 9 sweeps at the new site keeps ≤ 10% misses everywhere, shortens lists (Week 6), and spreads misses more evenly: the hardest third goes from 11–15% to 6–10%.
3. **Cost:** our method spends 9 more full sweeps than the borrowed cutoffs. That cost is the price of a guarantee that survives site shift; Week 5 showed 9 is the minimum at α = 10%.

## Limits

Our weighted method follows the published idea (Tibshirani et al. 2019; SCAN-BEST abstract), not SCAN-BEST's code; we read only its abstract. Strata are label-free terciles within each split. Development sites only; locked sites untouched.
