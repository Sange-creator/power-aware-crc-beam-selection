# Gate 0b report: Sionna twins scored against the measured ceiling

Run 2026-12-19. Protocol: [PROTOCOL.md](PROTOCOL.md), approved by the user and committed (4048da5) before this code was written. SIMULATED beams compared with MEASURED beams, development scenarios 1, 2, 3, 4, 7 only. **Pre-registered but not blind:** it was designed after seeing Gate 0 and its diagnosis.

## What was run

- Same scenes, ray tracer and array model as Gate 0: OSM buildings, Sionna 60 GHz, line of sight plus 3 reflections, up to 400 measured positions per scenario.
- Tower height h and codebook span S were chosen leave-one-tower-out, so each tower was tested with settings picked only on the other two towers' calibration sequences. Yaw and mirror were fitted per scenario on its own calibration sequences (first 30%).
- Each method was scored against the **measured ceiling**: how often the best beam of the nearest measured calibration sample (within 1 m) agrees with this sample's best beam within ±2 beams. R = method agreement ÷ ceiling, pooled per tower.
- Runtime 391 s on the M1. Code `gate0b.py`, output `summary.txt`, `results.csv.gz`, `towers.csv`, `loto_grid.csv`, `run.log`.

## Pre-registered result: **FAIL**

| Tower (scenarios) | Ceiling | Ray-traced | R (95% CI) | Geometry only | R_geo (95% CI) |
|---|---|---|---|---|---|
| Tempe 1–2 | 0.79 | 0.31 | **0.39** (0.30–0.48) | 0.64 | 0.82 (0.73–0.92) |
| Tempe 3–4 | 0.47 | 0.27 | **0.56** (0.39–0.73) | 0.45 | 0.96 (0.83–1.10) |
| Chandler 7 | 0.62 | 0.44 | **0.70** (0.55–0.86) | 0.44 | 0.70 (0.54–0.86) |

The pass rule needed R ≥ 0.90 at 2 of 3 towers and ≥ 0.80 at all 3. Ray tracing reached 0 of 3, so it **fails**. Geometry only also fails: it reaches 0.90 at one tower and falls below 0.80 at Chandler.

The power-aware version (simulated best beam within 1 dB of the measured best, relative to the ceiling) gives the same picture: ray traced 0.23 / 0.54 / 0.77, geometry 0.62 / 0.91 / 0.77.

Per scenario, ray tracing fails badly on 2 and 4 (0.08 and 0.07 against ceilings of 0.67 and 0.43). On 1, 3 and 7 it is close to or equal to geometry. No test position had its line of sight blocked by an OSM building.

## Exploratory diagnosis (after seeing the result)

Files: `diagnose.py` / `diagnose.txt`, `diagnose_yaw.py` / `diagnose_yaw.txt`.

1. **Reflections are not the cause.** The line-of-sight path carries 98–99.6% of the simulated power (median per scenario). Keeping only that path gives the same agreement as all paths (scenario 2: 0.054 vs 0.058; scenario 4: 0.071 vs 0.102).
2. **Ray tracing and geometry pick the same beam when the yaw is right.** On scenario 2 at yaw 2°, they agree within ±2 beams on 99.5% of positions. They differ only for cars outside the ±45° codebook: geometry snaps to the edge beam, while the ray tracer's array pattern picks a sidelobe beam 3–5 places in.
3. **The failures on 2 and 4 are fitting failures.** Their calibration sequences fit poorly at every yaw: the best geometric fit on scenario 2 matches only 0.41 of calibration samples. With such a flat landscape, the ray-traced fit locked onto a wrong mirrored yaw (49° on 2, 150° on 4). That solution scored slightly better on calibration and collapsed on test.
4. **Chandler is a shared shortfall.** Ray tracing and geometry are identical there (0.435), below the measured 0.62. The cause lies in the array, codebook or position model, not in the scene.

## What it means

- As pre-registered: the simulator is **not** certified as realistic, and, per the protocol, **no further gate variants are run on these routes**.
- On these line-of-sight routes, the Sionna twin is at best a line-of-sight geometry model. Its extra machinery (reflections) adds nothing measurable. Its fit is more fragile, because off-codebook directions give spurious yaw solutions.
- Gate 0 and Gate 0b together show that the DeepSense development routes cannot certify a ray tracer. They have no blocked or reflection-dominated positions, and the yaw and mirror of the array are poorly identified from about 30% of sequences.
- Certifying simulation realism would need measured non-line-of-sight data with known array orientation. We have none, so this line is closed.
- For the paper: unchanged. No measured result depends on simulation. Simulation stays a labelled stress-test tool with no realism claim, and the paper can say a pre-registered fidelity check failed.

## Limits

Not blind. OSM heights mostly defaulted to 9 m (Chandler 112 of 112 buildings). No vehicles, trees or poles. Array height, yaw and codebook were undocumented and fitted. At most 400 samples per scenario. The ceiling uses neighbours within 1 m from other sequences, which includes GPS error and beam noise.
