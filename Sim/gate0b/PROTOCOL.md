# Gate 0b: does Sionna match measured beams as well as measurement allows? (SIMULATED vs MEASURED, development sites)

Written 2026-12-19, before any Gate 0b code or result. **Status: APPROVED by the user 2026-12-19 ("Approve and run"), decision D19.** Committed before any Gate 0b code was written or run.

## Why this exists, and what it can and cannot show

Gate 0 (`Sim/gate0/`, 2026-12-18) failed as pre-registered. Its exploratory diagnosis found three faults in the test itself:
1. the ±2-beam bar of 0.60 was above what measured data reaches against itself (0.41–0.68 on the test scenarios);
2. tower height and codebook span were fitted on one scenario, where 2 m and 8 m tied and the tie went the wrong way;
3. the routes are short and line of sight, so reflections never mattered.

Gate 0b fixes 1 and 2. It **cannot fix 3**: no development route exercises reflections.

- If it passes, the most we may say is: *on line-of-sight DeepSense routes at three towers, simulated best beams agree with measurement nearly as well as measurement agrees with itself.* We make **no claim** about non-line-of-sight or reflection realism.
- Simulation keeps its role from `docs/SIM_PLAN.md` either way: a labelled stress test, never pooled with measured results.

**Not blind.** This protocol was designed after seeing Gate 0 and its diagnosis. That diagnosis already showed plain geometry at 8 m, ±45° near the measured ceiling on scenarios 3 and 4. The result must therefore be labelled *pre-registered but not blind*. It is weaker evidence than a gate on unseen data. We do not spend unseen data (College Ave, locked sites) on it: those are reserved for the conformal claim.

## Sites and data

- Development scenarios 1, 2, 3, 4, 7 only. Scenarios 5, 6, 8, 9 stay out; the code asserts this.
- Three towers, each one unit:
  - T12 = {1, 2} (Tempe);
  - T34 = {3, 4} (Tempe, calibrated GPS `unit2_loc_cal`);
  - T7 = {7} (Chandler).
- Same scene build, ray tracer and array model as Gate 0, unchanged:
  - OSM snapshot already in `Sim/osm/`;
  - 60 GHz, line of sight plus up to 3 specular reflections, ITU concrete;
  - 16-element ULA, 64 beams evenly over ±S, yaw ψ, optional mirror;
  - receivers at up to 400 evenly spaced measured positions per scenario, 1.5 m high.
- Split by sequence, as in Gate 0: the first 30% of sequences (by sequence ID) of each scenario are **calibration**; the rest are **test**.

## Unknowns: how they are set (fixed now)

- **Tower height h ∈ {2, 4, 6, 8} m and codebook half-span S ∈ {40, 45, 50, 55, 60}°: shared hardware, fitted leave-one-tower-out.**
  - For each tower X, choose (h, S) on the **calibration** samples of the **other two towers** only.
  - The score is the mean over their scenarios of the ±2-beam agreement, with yaw and mirror refitted per scenario for each (h, S).
  - Tower X is then evaluated with that (h, S). So every tower is tested with height and span it did not help choose.
- **Tie rule (fixed now):** scores equal to 3 decimals are broken by
  1. lower median absolute beam error on the same calibration samples, then
  2. larger h, then
  3. smaller S.
- **Yaw ψ (1° steps) and mirror:** per scenario, fitted on that scenario's calibration samples only, using the Gate 0 `fit_yaw` routine unchanged.
- The ray-traced and geometry-only methods each run this whole fitting procedure separately.

## Measured ceiling (fixed now)

For each test sample:
- find the nearest measured sample by ground distance among **all** calibration-sequence samples of the same scenario (full data, not the 400 subsample);
- if that neighbour is within 1.0 m, the sample is **eligible**, and the ceiling hit is |best beam of neighbour − best beam of sample| ≤ 2;
- ineligible samples are dropped from **every** method's numerator and denominator, so all methods are scored on the same samples.

The number of eligible samples per scenario is reported. A scenario with fewer than 50 eligible test samples is reported but does not count towards the pass rule (its tower then counts on its other scenario).

## Measures (on eligible test samples)

- **A_sim:** fraction with simulated best beam within ±2 of measured best beam.
- **A_geo:** the same for geometry only (beam nearest the line-of-sight direction).
- **A_ceil:** measured nearest-neighbour ceiling, as above.
- **Primary: R = A_sim / A_ceil**, computed per tower by pooling that tower's eligible test samples.

Secondary measures (reported, not gating):
- R_geo = A_geo / A_ceil;
- the **power-aware** version: the simulated best beam is inside the sample's measured within-1-dB set, divided by the same for the neighbour's best beam. This is the paper's own metric;
- per-scenario values of all of the above;
- exact match and median absolute beam error;
- the fraction of test samples with no simulated line-of-sight path, plus A_sim on them if there are at least 30;
- a 95% bootstrap interval for R per tower: 1,000 resamples of test **sequences** within the tower, seed 0.

## Pass rule (fixed now)

Gate 0b **passes** if both hold:
- **R ≥ 0.90 at at least 2 of the 3 towers**, and
- **R ≥ 0.80 at all 3 towers**.

Otherwise it **fails**.

Interpretation, fixed in advance:
- **Passes, and R_geo also meets the same rule:** report that on these routes line-of-sight geometry alone explains the beams. Ray tracing adds no evidence about reflections.
- **Passes and geometry does not:** report that ray tracing adds something beyond geometry, but still only on line-of-sight routes.
- **Fails:** simulation stays as it is now, a labelled stress-test tool with no realism claim. **No further gate variants on these routes.** We do not retry with new bars on the same data.

## What changes in the paper

- **Pass:** one sentence in the simulation paragraph or appendix, with the R values and the line-of-sight-only limit, labelled not blind.
- **Fail:** the existing text stands (simulation not certified).
- Either way, no measured result in the paper depends on Gate 0b.

## Code and outputs

- `Sim/gate0b/gate0b.py`, run with `Sim/.venv/bin/python Sim/gate0b/gate0b.py` from the project root. It imports the scene, trace, beam and yaw-fit functions from `Sim/gate0/gate0.py` unchanged, and changes only the fitting scheme and the measures above.
- Outputs: `results.csv.gz` (one row per scenario × method × fold), `summary.txt`, `run.log`, `REPORT.md`.
- Expected runtime: about 5–10 min on the M1 (Gate 0 took 4 min).
- If a code bug is found after the run, the fix and both results are reported. The pass rule is not changed.
