# Gate 0 report: Sionna twins of DeepSense development sites

Run 2026-12-18. Protocol: [PROTOCOL.md](PROTOCOL.md), written and committed before the run. SIMULATED beams compared with MEASURED beams. Development scenarios 1, 2, 3, 4, 7 only.

## What was run

- OpenStreetMap buildings within 250 m of the three DeepSense towers (Tempe ×2, Chandler). Heights: 0 tagged, 32 from levels, 161 defaulted to 9 m.
- Sionna RT at 60 GHz, line of sight plus up to 3 reflections, receivers at up to 400 measured car positions per scenario. About 8 s per 800 positions; whole run 4 min.
- Shared tower height and codebook span fitted on scenario 1; array yaw and mirror fitted per scenario on the first 30% of its sequences; tested on the other 70%.

## Pre-registered result: **FAIL**

| Scenario | Role | Ray-traced within ±2 beams | Geometry only | Measured 1-NN ceiling (exploratory) |
|---|---|---|---|---|
| 1 | fit | 0.89 | 0.89 | 0.90 |
| 2 | test (same tower as 1) | 0.07 | 0.42 | 0.68 |
| 3 | test | 0.35 | 0.41 | 0.47 |
| 4 | test | 0.08 | 0.53 | 0.52 |
| 7 | test | 0.43 | 0.45 | 0.62 |

Pass needed ≥ 0.60 on 3 of 4 test scenarios: 0 of 4. Ray tracing (mean 0.23) was worse than plain line-of-sight geometry (0.45).

## Exploratory diagnosis (after seeing the result)

Files: `diagnose.py`, `diagnose.txt`.

1. **Reflections do not matter on these routes.** Line-of-sight-only tracing gives the same agreement as 3 reflections at every scenario. The DeepSense development routes are short (median range 18–23 m) and line of sight, so they cannot test how well reflections are simulated.
2. **The shared fit was not identifiable.** On scenario 1, tower height 2 m with ±50° and 8 m with ±45° scored exactly the same (0.940). The tie went to 2 m. That choice made scenarios 2 and 4 fail badly (yaw fits landed on wrong, mirrored solutions). Geometry, fitted separately, chose 8 m and ±45° and did far better on 2 and 4.
3. **The ±2-beam bar is above what measurement itself achieves.** Using the measured best beam of the nearest measured sample (under 1 m away) from other sequences agrees within ±2 beams only 0.41–0.88 of the time (scenario 3: 0.47, scenario 4: 0.41–0.52). GPS error and beam noise set this ceiling. Geometry is at that ceiling on scenarios 3 and 4 and below it on 2 and 7.

## What it means

- As pre-registered: the simulator is **not** certified as realistic. Following `docs/SIM_PLAN.md`, simulation is for diversity and stress tests only, and no claim that simulated pretraining is realistic is made without DeepSense evidence.
- The failure is mostly about the test, not only the simulator: the bar exceeded the measurement ceiling, two unknowns were not identifiable from one scenario, and these routes cannot exercise reflections. A fairer gate (agreement relative to the measured ceiling, height fixed from DeepSense documentation or fitted on more than one tower) would need a **new protocol written before running**, and would still say nothing about non-line-of-sight realism.
- For the paper: the core conformal claim does not depend on simulation realism; it is tested on measured data. Simulation's role B (many-site stress tests of the guarantee) remains valid as a labelled stress test.

## Limits

OSM heights mostly defaulted; no vehicles, trees, poles; DeepSense codebook and mounting height undocumented in our files; up to 400 samples per scenario; one yaw per scenario.
