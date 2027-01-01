# Week 5 report: splitting a fixed sweep budget between ranking and calibration

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E3, E6. Numbers below are kept as originally reported.

Run 2026-12-18, 21 min. Protocol: [PROTOCOL.md](PROTOCOL.md), committed before the run (commit 9c6dcdc). MEASURED data, development groups A = {1, 2}, B = {3, 4}, E = {7}; 5, 6, 8, 9 locked. 100 splits per scenario (splits reuse sequences, so the ± values are Monte Carlo errors, not independent-trial intervals).

## What was run

At each target scenario, a pool of whole sequences (one position each) is split into fit sweeps (to build the beam ranking), calibration sweeps (to set the list length) and test units. Rankers: `lookup` (local distance-weighted) and `transfer` (Week 3 bearing model from the other groups, yaw/mirror calibrated and last layer fine-tuned on the fit sweeps). List-length rules: power-aware split conformal (`power_cp`, primary), exact-best conformal, cutoff from source sites only (`source_cp`), fixed 8, full 64. Target miss rate 10% (miss = no listed beam within 1 dB of the best).

## Pre-registered results

| Hypothesis | Result |
|---|---|
| H1: local `power_cp` keeps miss ≤ 10% everywhere (c ≥ 9) | **PASS**. Group misses 5.1–11.3%, all within 2 MC SE of 10% |
| H2: source-only cutoff breaks the target in ≥ 1 group | **CONFIRMED**. Up to 26% misses (group B, transfer ranker); 12–15% in A; 13–15% in E with transfer. With lookup in E it is over-cautious instead (3–5%) |
| H3: power-aware lists shorter than exact-best lists | **CONFIRMED** in all groups and both rankers: 13–18 fewer beams at 5+10 |
| H4: best split of 15 sweeps | **6 fit + 9 calibration** is shortest in 5 of 6 group × ranker cells (clear in A, B, and E-lookup; E-transfer not clear) |
| H5: transfer ranker shorter than lookup at 3+12 in ≥ 2 groups | **CONFIRMED** (A −3.7, B −3.2 beams); **reversed in E** (+2.7) |

Mean list size, budget 15, `power_cp` (failure in brackets):

| Group | Ranker | 3+12 | 5+10 | 6+9 |
|---|---|---|---|---|
| A | lookup | 41.5 (7.0%) | 37.5 (7.9%) | 35.3 (8.5%) |
| A | transfer | 37.7 (7.5%) | 32.8 (8.7%) | 30.8 (8.7%) |
| B | lookup | 43.2 (6.5%) | 39.7 (7.4%) | 38.2 (8.4%) |
| B | transfer | 40.1 (8.2%) | 39.5 (8.1%) | 37.0 (9.7%) |
| E | lookup | 34.3 (6.8%) | 33.1 (9.1%) | 30.4 (11.3%) |
| E | transfer | 37.0 (6.6%) | 34.9 (9.5%) | 33.5 (10.5%) |

## What it says

1. **The guarantee works locally and breaks when the cutoff is moved between sites.** A cutoff learned at other sites gives up to 2.6× the target miss rate. This is the deployment-shift problem the paper is about, now shown on measured data across three site groups.
2. **Power-aware scoring is worth 13–18 beams** per request against exact-best scoring at the same guarantee.
3. **Spend sweeps on the ranking; keep calibration at the minimum that allows a cutoff.** With α = 10%, 9 calibration sweeps is the smallest number that gives a cutoff below 64. Every extra fit sweep shortened the list. Exploratory at budget 25: 16+9 gave the shortest lists (19.5–32.4 beams).
4. **The transferred ranker helps at two of three groups and hurts at site 7**, consistent with Week 3.
5. **Lists are still long**: 30–40 of 64 beams, about 40–50% fewer readings than a full sweep. With only 9 calibration sweeps the conformal cutoff is the largest of 9 scores, which is very conservative. This is the gap a new method must close.

## Exploratory notes (seen after the run)

- With lookup, the source cutoff is too cautious at E and too loose at A and B: shift can go either way, so no fixed safety margin fixes it.
- Total readings over 1,000 future requests at 5+10: about 34,000–40,600 with `power_cp`, against 64,960 for full sweeps.

## Limits

Three development groups; splits reuse sequences; guarantee is marginal over splits; one position per sequence; settings for the transfer ranker came from Weeks 2–3 on the same development data.

## What it means for the paper

The measured facts the method must beat are now in place: local conformal is valid but needs about 9 target labels and gives long lists; borrowing a cutoff from other sites is unsafe. The next step is a method that uses source sites to shorten lists while staying valid at the new site with fewer than 9 target calibration sweeps. Candidates: (a) site-level conformal treating sites as exchangeable units (needs many sites, hence simulation as a labelled stress test); (b) transfer the score distribution's shape from sources and calibrate only its scale or shift with the few target sweeps, with a finite-sample correction; (c) a sequential test that starts from the source cutoff and widens it as target misses are observed.
