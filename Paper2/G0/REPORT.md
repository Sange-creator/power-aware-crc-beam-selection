# G0-c report: narrow-beam headroom pilot (SIMULATED)

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E10 (D4 bound withdrawn). Numbers below are kept as originally reported.

Run 2026-12-20, runtime 58 s (both noise settings). Protocol: [PROTOCOL.md](PROTOCOL.md), committed before code (222c595).

- **Data:** SIMULATED: DeepMIMO v4 (Remcom), 28 GHz, New York and Phoenix, 3 towers each. The Phoenix file was downloaded with user approval (36.6 MB).
- **Setup:** α = 10%, 19 calibration sweeps, 100 splits per tower, one user per 10 m tile.

## Result: gate PASS as written, with one flag that changes how we read it

| Regime (beams) | City | Coarse search, calibrated (readings) | Near-perfect model (σ = 2 dB), calibrated list | Headroom | Crude model (σ = 8 dB) list | Realistic site lookup (50 sweeps) list |
|---|---|---|---|---|---|---|
| 64 | New York | 18.5 | 2.8 | 0.85 | 10.7 | 22.6 |
| 64 | Phoenix | 16.7 | 2.6 | 0.84 | 12.0 | 18.1 |
| **128** | New York | 32.1 | 3.4 | **0.89** | 17.9 | 43.9 |
| **128** | Phoenix | 26.6 | 3.3 | **0.87** | 19.3 | 45.9 |
| **256** | New York | 55.6 | 4.0 | **0.93** | 25.1 | 90.1 |
| **256** | Phoenix | 53.5 | 4.2 | **0.92** | 36.0 | 98.8 |

All listed methods hold miss ≤ α + 2 SE (6–10%). Results with a noise floor 15 dB below peak are the same in direction (headroom 0.78–0.89).

**Pre-registered gate:** headroom ≥ 30% at 128 or 256 beams in every city: **PASS** (0.87–0.93).

## The flag: the 64-beam sanity check did not come out "small"

The protocol expected small headroom at 64 beams, as on DeepSense. It is **0.85**. Per the protocol, this must be explained before trusting the narrow-beam numbers.

**Explanation:** the expectation was written wrongly. P0 on real DeepSense data also shows a large *ceiling*. A σ = 2 dB oracle needs 4–7 beams there, against 12–14 for the best coarse search, which is 50–70% headroom (`P0/summary.txt`, lines 60–79).

What failed in P0 was **achievability**: no model within reach of today's rankers (lookup top-1 of 0.23–0.44) came close to the oracle. So simulation and measurement agree in kind. Simulated peaks are somewhat sharper (85% vs 50–70%), likely because there is no measurement noise and there are fewer near-equal beams. This is recorded as a known difference.

## What the pilot really says (reviewer reading)

1. **The ceiling grows with narrow beams; coarse search does not keep up.**
   - Coarse search needs 18 → 32 → 55 readings as beams go 64 → 128 → 256 (about 1.75× per doubling).
   - A near-perfect model stays at 3–4 readings.
   - Even a **crude model (8 dB error)** beats coarse search by 42% / 44% / 55% in New York and by 28% / 27% / 33% in Phoenix.
   - This is the shape D4 must explain: coarse cost scales with the number of beams per beamwidth, model cost with the model's spread.
2. **The realistic position-only model is worse than coarse search, and the gap widens with narrow beams.** Lookup on 50 local sweeps needs 44–99 readings at 128–256 beams.
   - Position alone does not resolve blocked (NLoS) links.
   - So **the whole paper's bet is that a map-aware, multi-city model can get from "lookup" to roughly "8 dB-error oracle" quality.** G2's gate (beat coarse search on validation cities) tests exactly that.
   - This is now the main risk, and it is stated in the plan.
3. **Our Week 13 coarse-first calibrated search breaks at narrow beams.** It falls back to a full sweep for 41–97% of requests at 128–256 beams: refining around the best coarse beam often misses in NLoS.
   - The calibrated **ranked list** works: no fallbacks, miss at target.
   - Paper 2's method should be model-first (list or list-then-refine), not coarse-first.
4. **Blocked (NLoS) users** show the same headroom as all users in the main setting (0.84–0.93).

## Limits

- Two US cities, 6 towers.
- New York tower 0 has only 115 tiles, so few test users per split.
- The oracle is a ceiling, not a model.
- 28 GHz, one simulator.
- The conf_search structure was fixed on New York tower 0.
- The 15 dB-floor NLoS-only Phoenix line is negative because the σ = 2 list missed the α + 2 SE rule there, leaving only the broken coarse-first search.

## Decision for the plan

- **G0-c passes.** Big training has room in the narrow-beam regime.
- Two plan changes follow (recorded in DECISIONS):
  - **(a)** the main risk is achievability, so G1 adds an early **map-model feasibility check** on a few cities before scaling to 40–80;
  - **(b)** the method becomes model-first.
- G0-a (D4 proof sketch) is still open, and is needed for the week-3 gate.
