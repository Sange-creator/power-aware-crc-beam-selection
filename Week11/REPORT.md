# Week 11 report: per-group (Mondrian) calibration by distance from the tower

Run 2026-12-19, 6 min. Protocol: [PROTOCOL.md](PROTOCOL.md), committed before the full run. MEASURED data, development sites 1, 2, 3, 4, 7 only (development evidence, not confirmation). 100 splits per scenario; ± = Monte Carlo SE over splits that reuse sequences.

## What was run

Requests at the new site are split into **near** and **far** halves by distance from the tower (GPS only). `mondrian` calibrates each half separately; `mondrian_norm` does the same on the difficulty-normalised score. A half with fewer than 9 calibration sweeps gets all 64 beams. The comparison is against one list length (`power_cp`) and difficulty-aware lists (`norm_cp`) at the same total budget.

## Pre-registered results

| Hypothesis | Result |
|---|---|
| H1: at 6+19, per-group misses ≤ 10% in both halves, every site group and ranker | **PASS** (per-half misses 3.4–7.6%) |
| H2: worst-group miss lower than `norm_cp` (16+9) in ≥ 2 site groups, both rankers | **CONFIRMED in all 3 groups, both rankers.** Worst group 16.8–22.7% → 11.0–15.9% |
| H3: lists no longer than `power_cp` (16+9) | **NOT CONFIRMED.** 38.6–45.6 beams vs 19.5–32.4 |

Per the protocol's decision rule (H1 + H2, not H3): **report as a trade-off.**

## Numbers (budget 25, lookup ranker)

| Site group | Method (allocation) | Overall miss | Worst-group miss | Mean list |
|---|---|---|---|---|
| A | one length (16+9) | 8.3% | 22.5% | 23.5 |
| A | difficulty-aware (16+9) | 7.8% | 21.2% | 19.3 |
| A | per-group, normalised (6+19) | 5.7% | 15.9% | 39.1 |
| B | one length (16+9) | 9.0% | 18.6% | 30.8 |
| B | difficulty-aware (16+9) | 8.6% | 16.9% | 29.8 |
| B | per-group, normalised (6+19) | 5.1% | 11.0% | 45.6 |
| E | one length (16+9) | 9.3% | 21.7% | 28.2 |
| E | difficulty-aware (16+9) | 8.8% | 20.2% | 23.1 |
| E | per-group, normalised (6+19) | 4.6% | 12.3% | 40.5 |

Worst group = highest miss over near/far, signal thirds, off-axis-angle thirds and day/night.

## What it means

- **Group reliability can be bought, at a price.** Calibrating near and far separately keeps both halves under 10% and cuts the worst group's miss by 5–9 points. It costs about 10–20 more beams per request (lists of about 40 of 64).
- **Why it costs so much:** with 19 calibration sweeps each half has about 9–10, and the conformal cutoff at that size is the largest calibration score. Overall misses fall to about 5%, well under target, so the lists are over-cautious. More calibration sweeps per group would shorten them.
- **It does not reach every group.** The worst groups are still 11–16% because they are defined by signal strength or angle, not distance, and only the distance groups are guaranteed.
- **At 15 sweeps it is not usable:** every request gets 64 beams, as expected.
- Side finding: difficulty-aware lists move misses to far requests (B far half 13.2% at 6+19), consistent with Week 10.

## For the paper

State the trade-off: one list length gives the shortest lists with an average-only guarantee; per-group calibration gives a guarantee per distance group for about 40 of 64 beams at 25 sweeps. This is development evidence; a College Ave criterion can be added before that data is read.

## Limits

Development sites only; two distance groups only; the worst-group measure uses small groups (about 5–30 requests per split), so it is noisy and biased upward for every method alike.
