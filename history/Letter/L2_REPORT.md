# L2 report: final development runs for the letter

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E3, E4, E5, E6, E7 (consolidation not confirmation; CIs under-cover, E local ≈9.3%; transfer source scores in-sample; SNR-conditional failure). Numbers below are kept as originally reported.

Run 2026-12-19: main run 232 s, plus a sensitivity run with scenario 3 lag-corrected. Protocol: [L1_PROTOCOL.md](L1_PROTOCOL.md), committed (7e9198a) before code. MEASURED data, development towers A = {1, 2}, B = {3, 4}, E = {7}. These towers were used in earlier weeks, so this is **consolidation, not independent evidence**; College Ave (L4) is the independent test. Intervals are 95% sequence-level bootstrap. Budget is 15 target sweeps, α = 10%.

## Pre-registered results: all six confirmed, in both runs

| Hypothesis | Main run | Scenario 3 lag-corrected |
|---|---|---|
| H1: local calibration valid (upper ≤ 13%) for both rankers, all towers | **PASS** | **PASS** |
| H2: borrowed cutoffs unsafe somewhere **and** over-covering somewhere | **CONFIRMED**: unsafe A/transfer, B/lookup, B/transfer, E/transfer; over-covering E/lookup | **CONFIRMED**: unsafe B/lookup, B/transfer, E/transfer; over-covering A/transfer, E/lookup |
| H3: SCAN-BEST-style reweighting unsafe somewhere | **CONFIRMED**: A, B, E with transfer | **CONFIRMED**: A/lookup, B/transfer, E/transfer |
| H4: GHCP gives all 64 beams for ≥ 95% of requests (K = 2) | **CONFIRMED**: 100% at every tower | **CONFIRMED** |
| H5: GHCP-16 valid but longer than local in ≥ 2 towers | **CONFIRMED**: 4.7–5.6% misses, 39–41 beams vs 30–38 | **CONFIRMED** |
| H6: Week 13 search falls back to a full sweep ≥ 20% somewhere | **CONFIRMED**: A 45%, B 27% | **CONFIRMED**: A 67%, B 23% |

## Headline table (main run, misses [95% CI] / mean list size)

| Method | Tower A | Tower B | Tower E |
|---|---|---|---|
| **Local, lookup** | 8.6% [7.6, 9.7] / 35 | 8.6% [7.8, 9.4] / 38 | 11.3% [10.0, 12.7] / 30 |
| **Local, transfer** | 8.7% [7.7, 9.8] / 31 | 10.0% [9.2, 10.8] / 37 | 10.5% [9.2, 11.8] / 34 |
| Local difficulty-aware (ours), lookup | 7.9% / 30 | 8.9% / 38 | 11.1% / 27 |
| Borrowed, lookup | 8.2% / 35 | **12.9% [12.0, 13.9]** / 32 | 4.3% [3.6, 5.1] / 37 |
| **Borrowed, transfer** | **11.5% [10.2, 12.8]** / 24 | **23.9% [22.3, 25.4]** / 18 | **12.9% [11.4, 14.4]** / 24 |
| **Reweighted (SCAN-BEST-style), transfer** | **14.8% [13.3, 16.4]** / 21 | **19.4% [18.1, 20.7]** / 22 | **12.3% [10.9, 13.7]** / 25 |
| GHCP (K = 2) | 0% / **64** | 0% / **64** | 0% / **64** |
| GHCP-16 | 4.7% / 39 | 5.3% / 41 | 5.6% / 39 |

| Search (readings) | Tower A | Tower B | Tower E |
|---|---|---|---|
| Every 4th beam ±2 (no model) | 0.1% / 20 | 0.2% / 20 | 0.0% / 20 |
| Best no-model search tuned on other towers | **12.3%** / 12 | 9.4% / 14 | 2.8% / 14 |
| Ranker top-k tuned on other towers, transfer | 10.7% / 10 | **21.8%** / 9 | **11.9%** / 10 |
| Calibrated search (Week 13, as registered), lookup | 7.9% / **34** (45% full sweeps) | 8.6% / 26 (27%) | 11.7% / 10 |
| Calibrated search, stride-4 variant, transfer | 8.0% / 13 | 9.2% / 18 | 10.6% / 11 |

## What it shows

1. **Borrowed calibration is unpredictable in both directions.**
   - The same tower can be unsafe with one ranker and over-cover with another (E: 12.9% with transfer, 4.3% with lookup).
   - Correcting scenario 3's GPS flips tower A/transfer from unsafe (11.5%) to over-covering (4.5%).
   - The direction depends on details a deployer cannot check without local sweeps. That is the core message, and it is harder to attack than "always under-covers."
2. **Reweighting does not fix it.** It is unsafe in 3 of 6 cells (up to 19.4%), as SCAN-BEST-style weighting cannot model a change in the position-to-beam relation.
3. **The principled site-level method collapses at small K, as predicted.** GHCP, built for exactly "new group with a few samples," must output all 64 beams with only 2 source towers: its weight on +∞ is about 0.45, against α = 0.1. Shrinking groups to 16 units makes it valid but longer than plain local calibration. This links site-level borrowing to the number of towers. Roughly **1/α ≈ 10 towers** are needed before site-level calibration can certify α = 10%. Local calibration needs ≈ 1/α **sweeps** instead.
4. **Local calibration with 9 sweeps holds** for both rankers at all towers, and in the lag-corrected run.
5. **Searches inherit the same failure** (source-tuned searches miss up to 21.8%). The calibrated search has an infinite-cutoff hazard with 9 sweeps (45–67% full sweeps at A). On this oversampled codebook, a fixed every-4th search is already cheap and safe (20 readings, ≤ 0.2% misses).

## Group E flag (pre-registered panel)

- Per-split miss at E (local, lookup): mean 11.3% (MC SE 1.1%), SD 11.3%, range 0–44.7%; 43% of splits are above 10%.
- The theory for one calibration draw with continuous scores gives miss ~ Beta(1, 9): mean 10%, SD 9%. The observed spread matches that scale. The 1.3-point excess in the mean is 1.2 MC SE.
- Plain statement for the letter: **the guarantee is marginal over calibration draws.** At a single tower with 62 drives, an average of 11% is within chance. It is not a per-site bound. College Ave re-tests this.

## Limits

- Development towers were seen in earlier weeks.
- Only 3 towers; K = 2 sources per fold.
- GHCP is applied with lookup only (its symmetry rules out a global model trained on calibration groups), and adapted to rank scores. That adaptation is ours.
- Splits reuse sequences, so the bootstrap is the honest interval.
- One hardware type (testbed 1).

## Files

`l2_runs.py`, `l2_main/` and `l2_lagfix/` (`per_seq.csv.gz`, `per_split.csv.gz`, `summary.txt`, `run.log`).
