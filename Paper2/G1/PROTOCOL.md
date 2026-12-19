# G1 protocol: data build, early map-model feasibility check, method fix (SIMULATED)

Written 2026-12-20, before any G1 code or data. Plan: `docs/PAPER2_PLAN.md` (TCCN target, D29). Cities are frozen in [CITIES.md](CITIES.md).

## G1-a. Early map-model feasibility check (D26): DeepMIMO only, before scaling

**Question.** Can a map-aware model trained on a few cities reach the accuracy guided search needs in an unseen city (2–5° direction error at 256 beams, from D4 check F1)?

| Item | Setting |
|---|---|
| Train cities | 6 DM train cities: New York, Phoenix, Chicago, Houston, Philadelphia, Santa Clara (two dense, two sprawling, one mid-rise, one suburban) |
| Validation cities | DM val: San Francisco A, Columbus |
| Regime | 64-element ULA, 256 beams (R256), 28 GHz, noise floor 25 dB below the median peak (as G0-c) |
| Samples | One user per 10 m tile. Towers as published (3 per city). |
| Inputs | User position relative to the tower; building-height raster 128 × 128 at 2 m centred on the tower (from the DM scene); tower height |
| Model | Small CNN map encoder + MLP head → 256 beam scores. Size chosen on train-city held-out tiles only, from {0.5, 2, 8} M parameters. Trained on the M1 GPU (MPS); Colab only if needed. |
| Loss | Cross-entropy against softmax(beam power dB / 2) |
| Comparison models | Position-only MLP (same data); lookup with 19 local sweeps; model-free best search |
| Local adaptation at each validation tower | None, then last-layer fine-tuning on 6 local fit sweeps (as `transfer`) |
| Splits at a validation tower | 100 random splits: 6 fit + 19 calibration + the rest test, tiles disjoint |

**Methods compared (all at α = 0.10):**
- best model-free search (coarse/climb, G0 code), structure chosen on calibration;
- guided adaptive search with each model (method below);
- calibrated list with each model.

**Gate G1-a (pre-registered):**

| Outcome | Rule | Decision |
|---|---|---|
| **GO** | Map model + guided search reads ≥ 30% fewer beams than best model-free search at **both** validation cities, miss ≤ α + 2 SE, **and** beats the position-only model | Scale data to the full registry (G1-b) |
| **WEAK** | ≥ 15% fewer at both cities, or ≥ 30% at one | Report. Try the pre-listed fixes once: larger map patch (256 × 256), more train cities (all 14 DM train). Then re-gate under the same rule. |
| **NO-GO** | Otherwise | Stop scaling. Decision returns to the user (letter fallback, or a narrower paper on calibration under shift). |

Also reported, not gated:
- the model's angular error of the best beam (median and 90th percentile);
- LoS vs NLoS split;
- top-1 accuracy.

## Method fix: guided adaptive search with a bounded score (from the D4′ finding)

1. **Probe:** beams on a stride-s grid, in the model's order (highest-scoring coarse beams first, not distance from θ̂). The stride is chosen on **train cities**, never on the target tower.
2. **Climb:** from the best probe, steepest ascent on measured power (±1 neighbours).
3. **Score:** k* = probes needed (monotonised), **capped at k_cap**. k_cap is the number of probes at which guided cost equals the model-free search cost, fixed per regime on train cities.
4. **Calibration:** the conformal quantile of the capped score on 19 local sweeps. If the quantile hits the cap, the tower uses the **model-free search** for all requests instead of a full sweep. So cost is never much above model-free search, and the miss guarantee is kept by either branch's own calibration.
5. **Validity note:**
   - The fallback switch is decided on the same calibration sweeps.
   - Test misses will be checked against α + 2 SE.
   - Any miss inflation is reported, not hidden.
   - If inflation appears, a split of the 19 calibration sweeps into a 9 + 10 decision/calibration pair is the pre-listed fix.

## G1-b. Full data build (only after G1-a GO)

1. Measure Sionna cost per tower on 2 tiles (Kathmandu, Tempe): reflections ≤ 4, diffraction on, 28 GHz.
2. Generate train and val cities from CITIES.md. Test cities stay unread (CITIES.md).
3. A data card per city: buildings, tile quality, LoS/NLoS/no-path shares, height source.

## Downloads this needs (asked before each)

| What | Size | When |
|---|---|---|
| DeepMIMO train + val cities for G1-a (Chicago, Houston, Philadelphia, Santa Clara, San Francisco A, Columbus) | about 6 × 35 MB ≈ 210 MB | Now (G1-a) |
| Remaining DeepMIMO train cities (8) | ≈ 280 MB | Only after GO |
| Google Open Buildings 2.5D, Nepal + other SN cities | to be measured | G1-b |
| DeepMIMO test cities | — | Not until G3 |

## Outputs

`Paper2/G1/feasibility.py`, `results.csv.gz`, `summary.txt`, `run.log`, `REPORT.md`.
