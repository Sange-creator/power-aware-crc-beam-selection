---
name: simulation
description: Generate or check simulated beam data for this project with Sionna RT and OpenStreetMap (or WAIR-D). Use when building scenes, ray-tracing sites, converting paths to 64 beam powers, or judging whether simulated data is realistic.
---

# Simulation pipeline

## Environment
- `Sim/.venv` (Python 3.12). Install: `/opt/homebrew/bin/python3.12 -m venv Sim/.venv && Sim/.venv/bin/pip install sionna-rt trimesh shapely mapbox-earcut`.
- Runs on the M1 GPU (Mitsuba variant `metal_ad_mono_polarized`). Python 3.14 has no wheels; use 3.12.
- Sionna 2.x API: `rt.load_scene(xml)`, `scene.frequency`, `rt.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")`, `rt.Transmitter/Receiver(name, position=[x,y,z])`, `rt.PathSolver()(scene, max_depth=, los=, specular_reflection=, diffuse_reflection=, refraction=)`. Paths: `a` (real, imag), `phi_t`, `theta_t`, `valid`, `interactions`.
- ITU materials valid at 60 GHz: concrete, glass, metal, marble, wood, plasterboard. Not brick or ground types.

## Scene from OpenStreetMap
- Query Overpass for `way["building"]` and `way["highway"]` in a small bbox; save the JSON in `Sim/osm/` with its timestamp (attribution: © OpenStreetMap contributors, ODbL).
- Heights: `height` tag, else `building:levels` × 3 m, else a default (record counts of each source).
- Extrude with trimesh, write PLY meshes and a Mitsuba XML with `itu-radio-material`. See `Sim/pilot.py`.

## Paths to beams
- Single isotropic element in Sionna; apply the array and codebook afterwards: horizontal ULA, half-wavelength, 64 beams over ±60° (assumed), facing `yaw`. Steering uses sin(relative azimuth)·sin(theta). Drop paths behind the array. Coherent sum per beam, power = |g|².
- Add a noise floor; set it from DeepSense statistics, not by guess.

## Realism checks (run every time)
- No-path count; LoS best-beam angle vs geometric angle (elevation shrinks the apparent angle near the tower).
- Adjacent-beam correlation (DeepSense 0.92–0.94) and peak/median power (DeepSense 2–8 dB).
- Share of positions inside the codebook span; share of LoS vs NLoS.

## Records
- Every output labelled SIMULATED with a metadata JSON of all assumptions.
- Log the run in `docs/LOG.md`; register new data in `docs/DATA.md`.
