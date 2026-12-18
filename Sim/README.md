# Simulation (SIMULATED data, never pooled with measured DeepSense results)

## DeepMIMO check (SIMULATED)

`Sim/.venv/bin/python Sim/deepmimo_check.py city_0_newyork_28` loads a DeepMIMO v4 scenario from `data/deepmimo/` (get it with `deepmimo.download`), writes a 1 m building-height map and 64-beam powers per base station to `Sim/out/deepmimo/<scenario>/`, and prints realism checks against DeepSense.

Then `Sim/.venv/bin/python Sim/noise_floor_fit.py city_0_newyork_28` fits the noise floor to DeepSense development scenarios (1, 2, 3, 4, 7 only), after keeping users within 10 dB of strong coverage. Result for New York: floors 0 to −6 dB below the median strongest beam span the measured sites.

## Sionna RT pilot (current)

Setup once, from `Sim/`:

    /opt/homebrew/bin/python3.12 -m venv .venv
    .venv/bin/pip install sionna-rt trimesh shapely mapbox-earcut
    .venv/bin/python pilot.py

`pilot.py` reads the OpenStreetMap snapshot in `osm/` (Durbar Marg area, Kathmandu; (c) OpenStreetMap contributors, ODbL), extrudes 2,162 buildings, places one hypothetical tower beside Durbar Marg facing the road, ray-traces 20 positions at 60 GHz (line of sight plus up to two reflections), and combines the paths into 64 beam powers. Outputs go to `out/`, with every assumption in the metadata file. It runs in about 25 seconds on an M1.

Pilot findings (2026-12-18):
- Geometry check passes: for line-of-sight positions inside the ±60° codebook, the best beam follows the car's direction. The few degrees of offset match the expected effect of the tower being higher than the car.
- 95% of buildings have no height in OpenStreetMap; they were set to 9 m. Results depend on this assumption.
- All 20 positions were line of sight. Durbar Marg is wide and straight, so this site alone gives little multipath variety.
- Half the positions were outside the ±60° codebook because the route was long relative to the tower's distance from the road.
- Adjacent beams correlate 0.89 (DeepSense 0.92–0.94). Peak-to-median power is 9–18 dB depending on the assumed noise floor (DeepSense 2–8 dB), so the noise floor must be set from measured statistics.

## MATLAB alternative (not used)

Everything in this folder is **simulated, not measured**. Never pool it with DeepSense results.

Purpose: a small pilot (one tower, one street, 20 positions) to see whether ray-traced beam powers look realistic enough to use as extra sites. Only scale up if the checks below pass.

## Before you start

1. **Licence.** A MATLAB licence given through a Coursera course is often limited to learning that course. Check its terms before using it for research you will publish. If it does not allow research use, ask your university for a campus licence, or we switch to the free Sionna RT or the DeepMIMO datasets.
2. **Toolbox.** In MATLAB, run `ver`. You need **Communications Toolbox**. If it is missing, ray tracing will not work.
3. **MATLAB Online.** The script uses `siteviewer`, which draws a 3D map. If it fails to open in MATLAB Online, tell me the error.

## Steps

1. Go to openstreetmap.org, find a short segment of a Kathmandu street (for example part of Durbar Marg), click **Export**, choose a small area (a few hundred metres), and download the `.osm` file. Rename it `durbar_marg.osm`.
2. Upload `durbar_marg.osm` and `kathmandu_raytrace.m` to the same MATLAB folder.
3. Open the script and set every value marked `SET`: tower position, array facing (yaw), start and end of the street. The coordinates in the script are placeholders only.
4. Run the script one section at a time (Ctrl+Enter in each `%%` section) and look at each output.
5. Send back `kathmandu_pilot_SIMULATED.csv`, `kathmandu_pilot_SIMULATED_meta.json` and a screenshot of the map with rays.

## Checks the pilot must pass

- Tower and route sit where you expect on the map.
- Few or no positions with zero paths.
- For line-of-sight positions, the best beam direction is within a few degrees of the geometric direction (`best_beam_az` vs `geom_az`). If not, a sign or angle convention is wrong.
- Beam power patterns look broadly like DeepSense: neighbouring beams similar, one clear peak. I will compare this in Python.

## Known assumptions (all recorded in the metadata file)

- 16-element linear array, 64 beams spread over ±60°. The real DeepSense codebook may differ.
- One building material, one reflection, no trees, vehicles or rain.
- OpenStreetMap building heights in Kathmandu are often missing; check what the viewer shows.
- Tower position and facing are hypothetical.

The script was written without access to MATLAB and has **not been run**. Expect to fix small errors on the first run.

## Gate 0b (2026-12-19)

A fairer realism check (`gate0b/`): agreement relative to the measured nearest-neighbour ceiling, with height and span fitted leave-one-tower-out. It **failed** as pre-registered (ray-traced R = 0.39 / 0.56 / 0.70). The routes are all line of sight, so reflections never matter, and ray tracing reduces to geometry with a more fragile yaw fit. No further gate variants on these routes (decision D20).
