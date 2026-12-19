# G0-c protocol: narrow-beam headroom pilot (SIMULATED)

Written 2026-12-20, before any G0-c code. Plan: `docs/PAPER2_PLAN.md` §8 (approved, D25). All data here is **SIMULATED** (DeepMIMO v4, Remcom Wireless InSite, 28 GHz). It is never pooled with measured results.

## Question

Can a better beam model reduce readings, compared with a fixed coarse search, by enough to justify big training, when beams are narrow and links are often blocked?

P0 answered **no** for the DeepSense regime (16 antennas, 64 beams, mostly line of sight). This pilot asks the same question in the regime the paper targets.

## Data

- **Cities:** `city_0_newyork_28` (on disk) and **one more DeepMIMO city chosen now**: `city_4_phoenix_28`. Phoenix is low-rise and suburban, the opposite of New York; downloading it needs the user's approval (≈ 30 MB). If the download is not approved, the pilot runs on New York only and says so. The gate then needs the New York result alone, and is marked provisional.
- **Sites:**
  - Each base station is one site; New York has 3, each at 6 m height.
  - Users are positions with at least one path. Positions with no path are dropped, and their share is reported.
- **Units:**
  - DeepMIMO users lie on a dense grid, so neighbours are near-duplicates. We therefore group users into 10 m × 10 m tiles and sample at most one user per tile.
  - Fit, calibration and test units come from disjoint tiles: tiles are randomly assigned to fit, calibration or test, and each split draws a different assignment.
- **Beams:**
  - Path powers, phases and departure angles at the tower are combined into a ULA codebook (`Sim/deepmimo_check.py` method).
  - Three regimes, all oversampled 4× over ±60°:

    | Regime | Antennas | Beams | Role |
    |---|---|---|---|
    | R64 | 16 | 64 | DeepSense-like reference |
    | R128 | 32 | 128 | Narrow |
    | R256 | 64 | 256 | Very narrow |

- **Noise floor:** 25 dB below the site's median strongest beam (the current default in `deepmimo_check.py`). A sensitivity check at 15 dB is reported but does not count for the gate.
- **Good beam:** within 1 dB of the strongest, as in the measured work.
- **Array yaw:** the array faces the centroid of the site's users. Fixed rule, not tuned.

## Methods (all calibrated to α = 0.10 on local sweeps)

Budget: n_cal = 19 calibration sweeps per site, plus fit sweeps where a method needs them. Splits: 100 per site; seeds fixed in code.

**Rankers:**
- `lookup6` and `lookup50`: lookup on 6 or 50 fit sweeps. `lookup50` stands in for a good site-trained model.
- `noisy_oracle_σ`: the true beam powers in dB plus Gaussian noise, σ ∈ {0, 2, 4, 8} dB, redrawn per request. This is the ceiling a learned model could reach. Here σ = 2 dB defines **"near-perfect"**.

**Searches:**
- **`coarse_cal` (baseline, no model):** every s-th beam, then ±r around the best one read.
  - Grid: s ∈ {2, 4, 8, 16, 32}, r ∈ {0, 1, 2, 4, 8}.
  - Chosen on the site's own calibration sweeps as the fewest-readings structure whose calibration miss rate is ≤ α. Ties go to fewer readings. If no structure passes, it is a full sweep.
- **`list_cal` (per ranker):** a ranked list with conformal length, score = rank of the first good beam, cutoff = ⌈(1−α)(n+1)⌉-th smallest. Readings = list length.
- **`conf_search` (per ranker):** the Week 13 coarse-to-fine calibrated search, adapted to K beams. Strides are scaled with the number of beams (s ∈ {4, 8, 16} × K/64), and the structure is fixed on New York tower 0 for each regime.

## Readout

For each regime, city and method:
- test miss rate (MC SE over splits);
- mean readings;
- share of requests with full-sweep fallback;
- the same split into LoS and NLoS users.

**Headroom** = 1 − (readings of the best model method with σ = 2 noisy oracle) / (readings of `coarse_cal`). It counts only methods whose test miss is ≤ α + 2 SE.

## Gate (pre-registered; the G0-c part of the Paper 2 gate)

| Outcome | Rule | Decision |
|---|---|---|
| **PASS** | Headroom ≥ 30% at R128 **or** R256, in every city run | Big training is justified (G0-c part of the plan's week-3 gate passes) |
| **PARTIAL** | Headroom ≥ 30% only for NLoS users, or only in one city | Reframe: the paper targets the blocked-link regime; report this honestly |
| **FAIL** | Headroom < 30% at both R128 and R256 everywhere | Big training is not justified. Combined with G0-a (D4), the decision goes back to the user: letter fallback or a narrower paper. |

**Sanity expectation (not a gate):** at R64, headroom should be small, as on DeepSense (P0). If R64 headroom is large, the simulator differs from measured data in a way that must be explained before trusting R128/R256.

**Also reported, not gated:**
- headroom with `lookup50` (a realistic site-trained model);
- how readings grow with the number of beams for `coarse_cal` vs the model methods. This is an early check of D4's shape.

## Limits (stated in advance)

- Two US cities only; 28 GHz; one simulator.
- The noisy oracle is a ceiling, not a trained model.
- The dense user grid is not a drive.
- Tower count is small (3 per city).

This pilot only decides whether to build. It makes no claim for the paper.

## Outputs

`Paper2/G0/headroom.py`, `results.csv.gz`, `summary.txt`, `run.log`, `REPORT.md`.
