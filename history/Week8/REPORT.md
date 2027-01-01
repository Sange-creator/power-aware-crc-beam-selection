# Week 8 report: confirmation on locked DeepSense sites

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E1, E2, E11, E13 (efficiency vs full sweep retracted; borrowed was valid here; one same-campaign tower). Numbers below are kept as originally reported.

Run 2026-12-19, 6 min, once. Protocol: [PROTOCOL.md](PROTOCOL.md), approved by the user (decision D16) before any locked data was read. Eligibility audit (metadata only) committed first (0dc63bb). Code frozen at commit `fcefec3e6e80024625a69d87a057e525f70c6579` (`frozen_commit.txt`) before the run. MEASURED data. 200 splits per scenario (± = Monte Carlo error over splits that reuse sequences).

## Eligibility (step 0)

| Scenario | Sequences | Nearest development tower | Role |
|---|---|---|---|
| 8, 9 (one tower) | 83, 136 | 115 m | **Primary confirmation site** |
| 5 | 29 | 39 m (scenario 1) | Not independent: separate analysis, no claim |
| 6 | 12 | 646 m | Scarcity case, not loaded |

Only one independent eligible site group, so per the protocol this is a **single-site confirmation**.

## Pre-registered result: **CONFIRMED** at sites 8/9 (lookup ranker, 15 sweeps = 6 fit + 9 calibration)

| Criterion | Result |
|---|---|
| C1: misses ≤ 10% | **PASS**: 8.8% (SE 0.4%) |
| C2: shorter lists than one fixed length | **PASS**: 26.4 vs 34.9 beams (−8.5, SE 0.5) |
| C3: hard requests miss less | **PASS**: far-third miss 13.4% vs 19.8% (−6.4 points, SE 0.7) |
| C4: borrowed calibration breaks | **YES**: SCAN-BEST-style weighted cutoff misses 11.8% (SE 0.5%) |

Secondary (transfer ranker, same budget): also confirmed (C1–C3 pass; 22.2 vs 25.2 beams); here the borrowed cutoffs happened to be over-cautious (4.8–7.7% misses, with longer lists for the weighted one).

## Full numbers, sites 8/9

| Budget | Ranker | Method | Misses | Far-third misses | Mean list |
|---|---|---|---|---|---|
| 15 | lookup | top 8 | 39.1% | 69.2% | 8 |
| 15 | lookup | one fixed length | 9.1% | 19.8% | 34.9 |
| 15 | lookup | **difficulty-aware (ours)** | **8.8%** | **13.4%** | **26.4** |
| 15 | lookup | borrowed cutoff | 9.3% | 23.4% | 35.0 |
| 15 | lookup | borrowed, reweighted (SCAN-BEST style) | 11.8% | 29.2% | 33.5 |
| 15 | transfer | **difficulty-aware (ours)** | **8.7%** | **12.9%** | **22.2** |
| 25 | lookup | **difficulty-aware (ours)** | **8.7%** | **13.3%** | **17.7** |
| 25 | transfer | **difficulty-aware (ours)** | **8.2%** | **11.8%** | **16.0** |

At 25 sweeps, difficulty-aware lists need 16–18 of 64 beams per request with ≤ 10% misses: about 72–75% fewer beam readings per request than a full sweep.

## Site 5 (not independent, reported only)

Lookup: 8.3% misses, 29.9 vs 33.9 beams, far-third 9.7% vs 17.9%. Transfer: 9.9% misses, list only 1.1 beams shorter (not significant).

## What it means

- The method chosen on development sites held at a new site never used for any choice: guarantee kept, lists 24% shorter, hard requests better served.
- Hard requests still miss more than 10% (13%), so the evening-out is partial; the guarantee remains an average.
- Borrowed calibration was unsafe in one ranker and over-cautious in the other: shift has no fixed direction, which is why a guarantee from the new site's own sweeps is needed.

## Limits

One independent locked site (8/9) plus one nearby site (5), all from DeepSense in Arizona; no time drift tested; marginal guarantee only. The locked sites are now used: any further change to the method needs new unseen data (a different DeepSense campaign, or new measurements) for a fresh confirmation.
