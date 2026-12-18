# Gate 0: does Sionna reproduce measured DeepSense beams? (SIMULATED vs MEASURED, development sites)

Written 2026-12-18, before any Gate 0 result. Approved plan: `docs/SIM_PLAN.md` §2 (decision D11).

## Why this serves the paper

The simulated sites will pretrain the ranker and test the guarantee across many site shifts. That is only credible if the simulator, given a real street and tower, gives roughly the beams that were measured there.

## Sites

Development only; scenarios 5, 6, 8, 9 stay locked.

| Scenario | Tower GPS (DeepSense `unit1_loc`) | Place |
|---|---|---|
| 1, 2 | 33.42035, −111.92915 | Tempe, AZ |
| 3, 4 | 33.41821, −111.92610 | Tempe, AZ (calibrated GPS) |
| 7 | 33.25875, −111.85918 | Chandler, AZ |

## Scene

- OpenStreetMap buildings within 250 m of each tower (Overpass snapshot saved with timestamp). Heights from `height`, else `building:levels` × 3 m, else 9 m (counts reported).
- ITU concrete for buildings and ground, 0.2 m thick; 60 GHz; line of sight plus up to 3 specular reflections; no diffuse scattering.
- Receivers at the measured car positions (up to 400 per scenario, evenly sampled), 1.5 m high. Isotropic elements in Sionna; our array is applied afterwards: 16-element horizontal ULA, 64 beams evenly spaced over ±S degrees, facing yaw ψ, optional mirror (beam order reversed).

## Unknowns and how they are set (fixed now)

- **Shared, fitted on scenario 1 only, then frozen:** tower height h ∈ {2, 4, 6, 8} m; codebook half-span S ∈ {40, 45, 50, 55, 60}°.
- **Per site (array facing differs by site), fitted on calibration data only:** yaw ψ in 1° steps and mirror, using the first 30% of sequences (by sequence ID) of each scenario. Test data = the other 70%.
- Fit criterion for all: maximise the fraction of samples whose simulated best beam is within ±2 of the measured best beam.

## Measures on test samples

- **Primary:** fraction of test samples with |simulated best beam − measured best beam| ≤ 2.
- Secondary: exact match; median absolute beam error; Pearson correlation of the 64-beam dB profile per sample (after the noise floor from `noise_floor_fit.py`, 0 to −6 dB range reported at both ends); measured power-aware set (beams within 1 dB) containing the simulated best beam.
- Comparator: **geometry only** (beam nearest to the line-of-sight direction, same h, S, ψ, mirror). If ray tracing is no better than geometry here, these routes are geometry-dominated and Gate 0 says little about reflections.

## Pass rule

Gate 0 passes if the primary measure is at least 0.60 on at least 3 of the 4 test scenarios 2, 3, 4, 7. Scenario 2 shares its tower with the fitting scenario 1, so it is reported but is not independent of the shared fit.

If it fails: simulation is used only for diversity and stress tests, described as such; no claim that simulated pretraining is realistic without DeepSense evidence; the user decides before scaling.

## Outputs

`Sim/gate0/results.csv.gz` (per scenario and setting), `summary.txt`, `REPORT.md`, `run.log`; scenes and OSM snapshots in `Sim/osm/` and `Sim/out/gate0/`.

## Limits known in advance

OSM heights mostly defaulted; no trees, vehicles or poles; GPS error of a few metres (about 1–3 beams at 20 m range); codebook and array details of DeepSense are not documented in our files, hence fitted.
