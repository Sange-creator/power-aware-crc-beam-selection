# G7 protocol: can our own Sionna city replace a DeepMIMO city? (SIMULATED against SIMULATED)

Written 2026-12-23 before any Sionna run of this scene. The user approved this step and the OpenStreetMap (OSM) download for one shared city. Purpose: decide whether we may build our own 28 GHz training cities (Kathmandu first). This compares two simulators. It says nothing about reality; Gate 0 and 0b against measurements failed.

## Scene
New York `city_0_newyork_28`: three towers at 6 m, users at 2 m on a 1 m grid. It is a training city, so nothing unseen is spent. Users: within +-60 degrees of the G1 facing direction, at most 8 per 10 m tile, reachable or not, the same for both simulators. 64 antennas, 256 beams, both with the G1 array code.

- **Part A, ray tracer only.** Sionna on DeepMIMO's own buildings (convex outlines and heights from the scene file).
- **Part B, our whole chain.** Sionna on OSM building footprints for the same tile, shifted onto the DeepMIMO frame. The shift is fitted on building outlines only, never on signals.

## Sionna settings, taken from the DeepMIMO file
28 GHz; up to 3 reflections; diffraction once; scattering with coefficient 0.2, directive lobe (alpha 4), buildings only; no transmission; concrete (permittivity 5.31, conductivity 0.09) and asphalt ground (5.72, 0.0005); isotropic vertical antennas. Sionna cannot copy everything (for example the order of scattering after reflections, or keeping only the 25 strongest paths); differences are listed in the report. Settings may be changed only to repair errors, and each change is reported. They are not tuned on agreement.

## Measures, per tower, then averaged
"Reachable" as in G4: strongest beam no more than 25 dB below the tower's median.
1. Line of sight: share of users with the same answer.
2. Reachability: share of users with the same answer.
3. Visible users: Sionna's best beam is within 1 dB of the best in DeepMIMO's powers.
4. **Blocked users (reachable in both): the same.** This is where training cities must be right.

For reference on blocked users: DeepMIMO 3.5 GHz against 28 GHz on identical buildings gave 75 to 92%. The simple rules Point and Lookup (25 sweeps) are computed on the same users.

## Pass marks
| | Part A | Part B |
|---|---|---|
| 1 line of sight | 95% | 90% |
| 2 reachability | 80% | 75% |
| 3 visible, within 1 dB | 90% | 85% |
| 4 blocked, within 1 dB | **50%** | **40%** |

In each part, 4 must also beat both simple rules. The 50% and 40% are judgement calls: two correct ray tracers can rank near-equal reflections differently.
- **A and B pass:** build Kathmandu (own protocol).
- **A passes, B fails:** the map chain is the problem; repair it before any city is built.
- **A fails:** Sionna and Wireless InSite differ; no Sionna city is mixed with DeepMIMO training cities. Next would be cities made only with Sionna, a new decision.
- B is not run if the tile cannot be located; then the step is reported as incomplete.

## Repairs of errors (before any full run)
1. 2026-12-23, after a 100-user sample of tower 0 (blocked 0.26) and a check of DeepMIMO's bounce points (`diagnose.py`, `walls.py`, `ground.py`): the file has 48 flat concrete slabs (roads, pavements, 0.3 m high) that scatter; the code had dropped them. They are added. The ground is concrete without scattering, not asphalt as written above.
2. 2026-12-23, same stage: the code allowed 4 mirror reflections; corrected to the 3 written above (a diffraction now counts towards the 3).

## Note before part B is run (2026-12-23)
- `falsewalls.py`: of the blocked users for whom only Sionna finds a mirror reflection, 91% bounce off wall spots that DeepMIMO never used. The outlines in the scene file are not the walls that DeepMIMO traced. **Part A therefore cannot judge the ray tracer.** It is still run and reported with its marks. Part B, with true footprints, now tests tracer and map together; its marks are unchanged.
- `osm.py`: 84 of 93 buildings match within 2 m (median 0.08 m) with equal heights, so DeepMIMO used the same map.
- Extra, descriptive only: **B2** = part B plus the 0.3 m road and pavement slabs of the DeepMIMO file.
