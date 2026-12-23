# G7 report: our Sionna city matches the map, but not DeepMIMO's beams for blocked users (SIMULATED against SIMULATED)

Rules: [PROTOCOL.md](PROTOCOL.md) with two repairs and a note, all written before the full runs. Outputs: `partA.txt`, `partB.txt`, `partC.txt` (B2), `repeat.txt`, `falsewalls.txt`, `osm.txt`. New York (Queens), three towers, 2026-12-23.

## Verdict: both parts fail, no Kathmandu build under this protocol
| | Part A (outlines from the DeepMIMO file) | Mark | **Part B (true OSM footprints)** | Mark | B2: B + pavements (descriptive) |
|---|---|---|---|---|---|
| Line of sight, same answer | 99.7% | 95% | 99.7% | 90% | 99.7% |
| Reachable, same answer | 89.6% | 80% | 87.2% | 75% | 86.2% |
| Visible users, within 1 dB | **85.7%** | 90% | 90.6% | 85% | 88.9% |
| **Blocked users, within 1 dB** | **20.1%** | 50% | **23.1%** | 40% | 22.3% |

Blocked users by tower in part B: 34.5%, 14.2%, 20.5%. On the same users, copying 25 DeepMIMO sweeps (Lookup) gives 42%, pointing 1%.

## What we learned
1. **The map chain works.** 84 of 93 buildings match OSM within 2 m (median 0.08 m) with equal heights. DeepMIMO was evidently built from this map.
2. **The scene files of DeepMIMO hold simplified outlines, not the traced walls.** At tower 0, 91% of the mirror reflections that only Sionna finds in part A come from wall spots DeepMIMO never used. Part A therefore cannot judge the ray tracer. It also means that our model's map input for the DeepMIMO cities is partly wrong. True footprints could be fetched from OSM.
3. **Not chance.** Sionna with other random numbers agrees with itself for 96.5% of 200 blocked users at tower 0 (different sample, so 40% there against DeepMIMO).
4. **Not solved by simple settings.** On that sample: without diffraction 39.5%; only the 25 strongest paths, as DeepMIMO keeps, 19.5%; both 27.5%.

## What we cannot say
- **Which simulator is closer to reality.** Neither is checked here. Blocked users live on weak scattered paths, and the two programs model scattering differently (ray spacing, order of scattering, 25-path limit).
- Exactly which difference causes the gap.
- Anything about other cities: one tile of low houses.
- Lookup uses DeepMIMO's own measurements, so it is a strong rival by design.

## What this means
- By the rule: no Sionna city is mixed with the DeepMIMO training cities.
- **For the paper:** two respected simulators, given the same streets, disagree on the beam for about three of four blocked users. Any claim about blocked users from one simulator alone, ours included, is weak. Reviewers will ask. A result should hold in both simulators, and in the end in measurements.

## Advice (a new decision for the user)
1. **First, a cheap check with files we have:** run the existing Hybrid rule, Lookup and Ray2 on Sionna's New York. New York is a DeepMIMO training city, so this is descriptive. Does the order of the methods survive a change of simulator?
2. If it does, build a **Sionna-only** set (Kathmandu, Lalitpur, Bhaktapur and other cities) with its own training and test cities, and report both simulators side by side.
3. If it does not, stop scaling simulation and look for measurements with blocked users.
