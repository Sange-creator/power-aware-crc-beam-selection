# G4 protocol: which model, and which method, for an unseen city? (SIMULATED)

Written 2026-12-23 before any G4 model was trained. The user asked to return to the project's main goal and to choose the model by research and experiments. All data SIMULATED (DeepMIMO v4, 28 GHz, 64 antennas, 256 beams), 17 cities x 3 towers. Locked test cities (Pokhara, city_16, 17, 19, Boston and the rest of the registry) are not touched.

## What the diagnosis showed (`diagnose.txt`, train cities only)
1. 26% of users have line of sight. Pointing at the user gives the exact best beam for them (median error 0.0 degrees), and the map tells line of sight correctly for 98%. The G1 model had top-1 of 0-4%, so it failed even there.
2. The G1 map covered only 128 m each way and missed 18% of users. Its tower-height input was in the protocol but not in the code.
3. For users without line of sight, pointing is off by a median 23 degrees. This is the real problem.
4. About 12% of users have no usable signal (peak more than 25 dB below the tower's median). They count as automatic hits and distort results (ERRATA E9). **They are removed here**, so numbers are not comparable with G1; all baselines are rerun.

## Candidates
| Name | Idea | Source |
|---|---|---|
| Point | rank beams by closeness to the user's direction | geometry |
| Lookup | distance-weighted average of local sweeps | G0/G1 baseline |
| **Hybrid** | point if the map shows line of sight, else lookup | strong simple rival |
| MapNet | G1 model, larger map | ours, 20 Dec |
| U-Net | image network on the tower-centred map with geometry channels, beam scores per place | style of arXiv 2510.17738 |
| **RayNet** | one shared scorer slides over the beams. Each beam sees what lies along its own ray (first wall, mirror direction, what is visible from there) and where the user is relative to it | ours; physics as input |
| RayNet, no map | same without map inputs | ablation |

RayNet also takes local sweeps as extra inputs (weighted by distance and by learned attention), trained with 0 to 25 sweeps at random, so it adapts to a new tower without retraining. This follows in-context calibration of radio maps (arXiv 2612.02118). MapNet and U-Net get local sweeps by mixing their scores with Lookup, with the mixing weight chosen on dev cities.

## Stages
- **S1, choose the model.** Train on 11 cities, compare on 4 dev cities: Los Angeles, Dallas, Austin, Denver (fixed now). Up to three design rounds on these cities are allowed and logged.
- **S2, gate.** Freeze. Train on all 15 cities with 2 seeds. Run once on San Francisco and Columbus (seen in G1 with another model, so not fully unseen).
- **S3, more cities?** Winner trained on 3, 6, 10, 15 cities, tested on the same two. Descriptive.

## Measure
Same search for all: read every 4th beam in the model's order, climb from the best one, stop after k reads, k set by the conformal rule on 19 further local sweeps (target miss 10%; if k passes the cost of the model-free search, use that search). 100 splits per tower by 10 m tile. Local sweeps for the model: 0, 6 or 25, the same for every method.
**Main number: average beam readings per request.** Also miss, rank of the first good beam (90th percentile), top-1 for line of sight and not.

## Gate S2 (fixed now), at 25 local sweeps unless stated
- **P1:** at least 30% fewer readings than the best model-free search in both cities (the G1 bar).
- **P2:** at least 10% fewer readings than the best of Point, Lookup and Hybrid in both cities, and fewer at 5 of 6 towers.
- **P3:** miss at most 10% + 2 SE in both.
- **P4:** at 6 local sweeps, P2 also holds.
P1-P3 pass: the model goes on to more cities and a protocol for locked cities. P1 and P3 pass but P2 fails: the simple rule is the method, and no learning claim is made. P1 fails: stop scaling.
