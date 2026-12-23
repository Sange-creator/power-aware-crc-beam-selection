# G4 report: the unseen-city model works better than any rival, but narrowly fails its gate

SIMULATED (DeepMIMO v4, 28 GHz, 64 antennas, 256 beams; 17 US cities, 51 towers). Rules: [PROTOCOL.md](PROTOCOL.md), rounds: [ROUNDS.md](ROUNDS.md), attacks: [PROTOCOL_ATTACK.md](PROTOCOL_ATTACK.md). Outputs: `s1.txt`, `r2.txt`, `r3.txt`, `s2.txt` (gate), `s3.txt` (cities), `attack_*.txt`. 2026-12-23. No locked city was touched.

## Verdict by the rules fixed before training
| | Needed | San Francisco | Columbus | Result |
|---|---|---|---|---|
| P1 fewer readings than the model-free search | 30% | 51.6% | 76.9% | pass |
| **P2** fewer readings than the best simple rule | 10% in both, 5 of 6 towers | **9.6%** | 23.0% | **fail** (5 of 6 towers met) |
| P3 miss | 10% + 2 SE | 9.2% | 7.1% | pass |
| P4 P2 at 6 sweeps | as P2 | 3.1% | 20.5% | fail |

**The simple rule is the method, and no claim is made that learning helps.** The miss of 0.4 points does not change that.

## Gate numbers: average readings (100 splits per tower, 25 local sweeps, plus 19 for calibration)
| Method | San Francisco | Columbus |
|---|---|---|
| Model-free search | 42.0 | 34.6 |
| Point at the user | 40.4 | 27.2 |
| Lookup in local sweeps | 32.4 | 18.8 |
| **Hybrid: point if the map shows line of sight, else lookup** | 22.5 | 10.4 |
| Ray2 average (learned) | **20.3** | **8.0** |

All six towers together: Ray2 saves 13.9% against Hybrid (95% interval 5.2 to 23.5%, resampling only six towers); at 6 sweeps 8.0% (-0.1 to 19.2%).

## Which model, which method (what was asked)
- **Method now: Hybrid.** No training. It needs a map, user positions and local sweeps.
- **Best model: Ray2**, average of three copies (62,000 weights each). One scorer slides over the beams and sees, per beam, where that beam meets a wall and what is visible from there, plus the local sweeps. It starts from the lookup answer and learns a correction. Towers are randomly rotated and stretched and the map is sometimes hidden in training.
- **Not worth training further:** MapNet and U-Net. Alone they are close to the model-free search (46.4 and 45.7 against 46.6 on the dev cities). Mixed with lookup they reach 29.9 and 28.2, no real gain on Hybrid (28.4).
- **Why models fail here: they memorise the towers.** The first RayNet's first pick was within 1 dB for 51% of blocked users at training towers and 7% at new ones. Longer training made Ray2 worse in new cities (25.6 to 27.8).

## After the gate (descriptive, 40 splits per tower)
**More cities help, and the curve has not levelled off** (25 sweeps; Hybrid 17.4):

| Training cities | 3 | 6 | 10 | 15 | 15, no map |
|---|---|---|---|---|---|
| Readings | 18.1 | 17.8 | 16.3 | **15.2** | 16.1 |

With 3 or 6 cities the model is worse than Hybrid. At 6 sweeps the trend is weak (23.3, 24.4, 23.6, 22.5). One order of cities only. The map saves 5% at 25 sweeps and 3% at 6 here, and 8% and 9% on the dev cities.

**Wrong inputs** (25 sweeps, average readings, change against clean):

| | Clean | GPS error 3 m | GPS error 10 m | 20% of buildings missing | All heights 9 m |
|---|---|---|---|---|---|
| Lookup | 25.7 | 26.1 | 26.7 | 25.7 | 25.7 |
| Hybrid | 17.4 | 20.2 (+16%) | 24.8 (+43%) | 19.9 (+14%) | 17.4 (0%) |
| Ray2 | 15.2 | 20.3 (**+34%**) | 27.0 (+78%) | 15.5 (+2%) | 15.8 (+4%) |

- **A 3 m GPS error removes the whole advantage of the model.** By the fixed rule Ray2 does not survive gps3; Hybrid does. Neither survives gps10. It was never trained with position errors.
- Missing buildings and unknown heights hardly hurt Ray2. Miss stays at or below 10% in all cases, on average over the two cities.

## Limits
1. Simulated only. Our checks of simulation against real streets failed (Gate 0, 0b).
2. San Francisco and Columbus were already used in G1, and now again. **They cannot confirm anything more.**
3. Two test cities, six towers, all in the USA, all 6 m high. The interval over six towers is rough.
4. Three design rounds were chosen on four dev cities; dev numbers are optimistic.
5. San Francisco at tower 1 shows no gain. Without local sweeps the model misses 12.0% there.
6. The 19 calibration sweeps come on top of the 25. No cost is counted for any of the 44.
7. Users with almost no signal are removed, so numbers cannot be compared with G1.
8. One random draw per damage.

## Recommendation
1. Train with position errors of 1 to 5 m, since real GPS has them. Without this the model is not worth deploying.
2. Add many more and more varied cities; this is where the gain comes from.
3. Then a new gate on cities never used, with the same bar, written before training. Locked cities stay locked until that passes.
