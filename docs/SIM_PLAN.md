# Simulation plan (APPROVED by user 2026-12-18, decision D11)

Purpose: say before generating anything what simulation is for, how much we make, how it is split, and what would make us stop trusting it. Simulated data is always labelled and never pooled with measured results.

## 1. What simulation is for (and not for)

| Role | Why it matters | Needs |
|---|---|---|
| A. Pretrain the map-input ranker on many sites | DeepSense has only 6 distinct sites; a map model cannot learn from 3 training sites | Many diverse sites, realistic enough |
| B. Test the conformal guarantee across many site shifts | A per-site guarantee claim needs a fraction-of-sites estimate; 6 real sites cannot give one | Many held-out sites |
| C. Stress tests (tower height, codebook width, noise floor, NLoS share) | Show where the guarantee breaks | Controlled knobs |
| **Not**: final evidence | Simulation validating simulation is not validation | DeepSense locked sites 5, 6, 8, 9 do this |

"Validate in Pokhara" therefore means **a held-out simulated city**, a geographic-shift test. It is not validation of the method in the real world.

## 2. Gate 0: is the simulator close enough to reality? (do first)

**Result 2026-12-18: FAILED as pre-registered** (see `Sim/gate0/REPORT.md`, decision D13). A fairer Gate 0b (ceiling-relative, leave-one-tower-out; line-of-sight only, not blind) approved in `Sim/gate0b/PROTOCOL.md` (D19) and also **FAILED** 2026-12-19 (`Sim/gate0b/REPORT.md`, D20); no further variants on these routes. Measured cost: about 8 s per 800 positions at depth 3, so 500 sites of 1,000 positions take roughly 1.5 h, not 5–25 h.

Build digital twins of DeepSense **development** sites from OpenStreetMap and the recorded tower GPS:
- Sites 1–2: tower at 33.42035, −111.92915 (Tempe); sites 3–4: 33.41821, −111.92610 (Tempe); site 7: 33.25875, −111.85918 (Chandler).
- Replay the measured car GPS positions in Sionna at 60 GHz with the same 64-beam codebook; unknowns (tower height, array yaw, codebook span) fitted on site 1 only, then frozen.
- Compare per sample with measurement on sites 2, 3, 4, 7.

Pass rule (to confirm before running): simulated best beam within ±2 beams of measured best beam in at least 60% of samples on at least 3 of the 4 sites, and measured power-spread statistics inside the simulated range.
If it fails: simulation is kept for roles B and C only, described as "diversity, not realism", and no claim that sim pretraining transfers is made without DeepSense evidence.

## 3. How much to simulate

The unit of analysis is a **site**: one tower placement and the roads it serves. Positions within a site are not independent; sites are.

| Pool | Sites | Positions per site | Source | Reason for the number |
|---|---|---|---|---|
| Gate 0 twins | 3 towers (5 scenarios) | measured routes | Sionna, Tempe/Chandler OSM | Match DeepSense one to one |
| Pretraining | scaling ladder 10 → 30 → 100 → 300 | about 1,000 road points, 1 m spacing | DeepMIMO 28 GHz cities (60 tower sites) + Sionna 60 GHz | Stop at the rung where DeepSense dev gain stops growing (WAIR-D used 1,000 maps; we test whether far fewer suffice) |
| Development (tuning) | 30 | about 1,000 | Sionna, cities not in pretraining | Choose settings without touching test |
| Held-out test | **150** | about 1,000 | Sionna, held-out cities incl. Pokhara | Fraction of sites meeting a 10% miss target estimated to about ±5% (95% interval, p ≈ 0.9 gives n ≈ 140) |

Total about 300–500 Sionna sites. Pilot speed was about 25 s for 20 positions, mostly scene loading; site cost must be measured before committing (estimate 1–3 min per site on the M1, so roughly 5–25 hours in all, runnable overnight in batches).

Per-site random knobs (domain randomisation, ranges fixed now): tower height 6–12 m; set-back from road 5–20 m; array yaw facing the road ± 20°; noise floor 0 to −6 dB below median strongest beam (from `noise_floor_fit.py`); building height default 6–15 m where OSM has none; material concrete or glass.

## 4. Cities and splits (fixed before generating)

| Split | Cities | Note |
|---|---|---|
| Pretrain | Kathmandu, Lalitpur, Bhaktapur, DeepMIMO US cities | Dense old core plus modern grids |
| Development | Biratnagar, Birgunj (or two DeepMIMO cities not used above) | |
| Held-out test | **Pokhara**, Bharatpur, plus 2 DeepMIMO cities never touched | Different layout and terrain |

Splits are by city, never by tower within a city.

## 5. Tower locations: cell IDs or rules?

- **OpenCelliD** (CC BY-SA 4.0) gives crowd-estimated positions of existing towers, which are sub-6 GHz LTE/4G macro sites with errors of hundreds of metres. Nepal has no commercial 5G or mmWave network yet (trials and spectrum auction pending, 2026).
- mmWave cells are small cells on poles or walls beside roads, which is also how DeepSense was recorded.
- Plan: **primary** placement by rule (poles along roads, randomised as above); **variant** placement at OpenCelliD macro positions as a stress test. Cell IDs add regional realism, not scientific strength.

## 5b. Making Kathmandu streets credible

- Heights: Google Open Buildings 2.5D Temporal (CC BY 4.0 / ODbL; covers Nepal; 2016–2023; stated height error about 1.5 m but little evaluation in the Global South) to replace the 9 m default.
- Materials: Kathmandu brick needs custom 60 GHz parameters from published measurements (ITU brick is undefined at 60 GHz in Sionna).
- Missing objects: trees, vehicles, poles and overhead wires; at least test with random blockers.
- Sensitivity: rerun a subset with heights, materials and reflection depth varied; claims must hold across the range.
- Framing: "train on grid cities, test on irregular old-city streets" is a site-shift test; it is not evidence of real-world performance in Kathmandu.

## 6. Order of work

1. Week 5 on real data (does not need simulation): shift-aware conformal list method on DeepSense dev sites with the existing ranker. This is the paper's core and is not yet built.
2. In parallel: Gate 0 twins. If it fails, decide with the user before scaling.
3. Measure Sionna cost per site; generate pretraining ladder and held-out pools.
4. Map-input ranker: pretrain, test on DeepSense dev sites, then plug into the conformal method.
5. Locked DeepSense test, once a confirmation protocol is approved.
