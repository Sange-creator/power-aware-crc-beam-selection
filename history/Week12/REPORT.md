# Week 12 report: stronger baselines and ablations

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E7. Numbers below are kept as originally reported.

Run 2026-12-19, 5 min. Protocol: [PROTOCOL.md](PROTOCOL.md), committed before the full run. **A 6-split smoke run had already shown the coarse-search result**; hypotheses were not changed. MEASURED data, development sites only (development evidence). 100 splits per scenario.

## Pre-registered results (6+9 sweeps)

| Hypothesis | Result |
|---|---|
| H1: APS and RAPS keep ≤ 10% misses | **PASS** |
| H2: ours shorter than both APS and RAPS in ≥ 2 site groups, both rankers | **CONFIRMED** (A and E: 3.3–8.9 beams shorter; B: no clear difference) |
| H3: model-free coarse search (20 readings) misses > 10% | **NOT CONFIRMED. It misses 0–0.2%.** |

## The key finding: model-free search beats every list

| Method | Readings per request | Misses (A / B / E) | Needs site sweeps? | Guarantee? |
|---|---|---|---|---|
| Every 4th beam, then ±2 around the best (`coarse4`) | **20** | **0.1% / 0.2% / 0.0%** | no | no (empirical) |
| Every 8th beam, then ±4 (`coarse8`) | 16 | 7.0% / 9.1% / 1.8% | no | no |
| Ours, lookup, 6+9 | 29.5 / 37.7 / 27.0 | 7.9% / 8.9% / 11.1% | 15 full sweeps | yes (10%) |
| APS, lookup, 6+9 | 34.4 / 38.2 / 31.3 | 8.2% / 8.4% / 10.7% | 15 | yes |
| One length, lookup, 6+9 | 35.1 / 37.9 / 30.4 | 8.6% / 8.6% / 11.3% | 15 | yes |
| Greedy climb from ranker's top beam | about 5 | 39–55% | 6 | no |

**Why:** the 64-beam codebook of a 16-element array is about 4× oversampled. A request has on average 4.8 (site 1), 5.9 (site 3) and 17.8 (site 7) beams within 1 dB of the best. Every 4th beam alone already hits a good beam 84–98% of the time.

**Per the protocol's decision rule (H3 not confirmed):** conformal lists of 20–40 beams have no practical advantage over a 20-reading coarse-to-fine search on this hardware. The paper must say so and reframe.

## Ablations (`norm_cp`, lookup, 6+9; list size)

| d(x) uses | A | B | E |
|---|---|---|---|
| all features | 29.5 | 37.7 | 27.0 |
| distance to nearest fit sweep only | 30.0 | 36.7 | 31.0 |
| range only | 37.6 | 41.6 | 28.0 |
| ranker confidence only | 39.3 | 38.6 | 31.4 |

Distance to the nearest fit sweep carries most of the gain in A and B; range matters at site 7. α sensitivity (6+19): misses track α (≈ 4–5% at 0.05, 17–20% at 0.2) for both methods; lists 33–44 beams at α = 0.05, 16–28 at 0.2.

## Exploratory (not pre-registered): conformal guarantee on the coarse search

`exploratory_coarse_cp.py`: rank the 16 coarse beams with the lookup ranker, calibrate how many to measure so the true coarse-best is included (fixed-length conformal on 9 sweeps), then refine ±2. Result: **13–17 readings, 1.7–3.8% misses**, vs 20 readings for model-free coarse search. A real but modest saving (15–35%), with a guarantee, at the cost of 15–25 full sweeps for setup. Not tuned; a less strict score should save more.

## What it means for the paper

The claims that survive: (1) calibration borrowed from other sites breaks under site shift, and reweighting does not repair it (measured); (2) taking the guarantee from the new site's own sweeps keeps it valid; (3) source data can shape the list. The claim that conformal lists save many readings does **not** survive against a simple coarse-to-fine search on this oversampled codebook.
