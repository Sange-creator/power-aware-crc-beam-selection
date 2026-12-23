# G4 design rounds on the dev cities (at most three, PROTOCOL.md). SIMULATED

## Before round 1: why the first RayNet failed (`why.txt`, exploratory)
It memorised the 33 training towers. For users without line of sight its first pick is within 1 dB for 51% at training towers and 7% at dev towers; the loss above the best possible is 0.80 against 2.79. Because the walls identify the tower, it had no reason to use local sweeps (0 against 25 sweeps: no change in training). Without map inputs it does use them (28% train, 25% dev).

## Round 1 (written before training)
Changes, all aimed at memorising:
1. Rotate each training tower by a random number of beams (up to 30 degrees), and stretch its scene by 0.75 to 1.33. Physics says beam choice rotates with the tower and hardly depends on scale.
2. Inputs relative to the tower only (angle and range differences, no absolute coordinates).
3. Hide the whole map for a random quarter of the tower draws; 5% noise on wall distances; dropout; smaller network.
4. The output starts from the local-sweep average, and the network learns a correction.

Two versions: **Ray2** (above) and **Ray2-link**, which also weights each sweep separately per beam: a sweep counts for beam b if that user and the new user stand alike relative to where beam b hits a wall.

### Result of round 1 (`s1.txt`, 20 splits per tower)
| Average readings | 0 sweeps | 6 sweeps | 25 sweeps |
|---|---|---|---|
| Best simple rule (Hybrid) | 42.0 | 37.6 | 28.4 |
| First RayNet | 41.4 | 40.2 | 38.8 |
| RayNet, no map | 42.6 | 35.3 | 26.3 |
| U-Net + lookup, best mix | 45.7 | 39.6 | 28.2 |
| MapNet + lookup, best mix | 46.4 | 40.0 | 29.9 |
| **Ray2** | 40.1 | **33.0** | **25.6** |
| Ray2-link | **38.0** | 34.1 | 25.8 |

Ray2 beats the simple rule by 12% and 10% on average, but not in Denver (28.9 against 27.5 at 25 sweeps). The link part adds nothing with sweeps and is dropped. The map helps little once sweeps are used: 26.3 without it, 25.6 with it (different networks, so not a clean ablation).

## Round 2 (written before training)
The search climbs to the nearest peak, so any beam on the slope of a good peak is a right answer. The present loss rewards only the shape around the best beam.
- **Ray2-climb:** loss = minus the log of the total probability on beams from which the climb ends within 1 dB of the best, plus 0.3 times the old loss. 4000 steps.
- **Ray2-long:** old loss, 4000 steps. Control for training length.
- **Ray2-climb-nomap:** clean ablation of the map.

### Result of round 2 (`r2.txt`)
| Average readings | 0 sweeps | 6 sweeps | 25 sweeps |
|---|---|---|---|
| Hybrid | 42.0 | 37.6 | 28.4 |
| Ray2, 2000 steps (round 1) | 40.1 | **33.0** | **25.6** |
| Ray2-long, 4000 steps | 40.7 | 36.5 | 27.8 |
| Ray2-climb, 4000 steps | 39.2 | 34.2 | 27.7 |
| Ray2-climb-nomap, 4000 steps | 42.0 | 36.0 | 26.6 |

Longer training is worse: the training loss keeps falling and the dev cities get worse, so memorising is still the limit. The climb loss is no better at 25 sweeps. At 25 sweeps the version without the map is better than with it at 4000 steps. All of this is one seed each.

## Round 3, the last (written before training)
All at 2000 steps, three seeds each: Ray2, Ray2-climb, Ray2-nomap (old loss). Candidates: the average of the three seeds of Ray2 (**E-ce**), of Ray2-climb (**E-climb**), of Ray2-nomap (**E-nomap**), and of Ray2 and Ray2-climb together (**E-six**). **Choice rule: fewest average readings over 6 and 25 sweeps.** If E-six wins by less than 0.5 the smaller one is taken. Single seeds are shown to see how much is luck.

S2 will train the chosen recipe on 15 cities. Because the choice is now an average of seeds, S2 uses the whole average once instead of "2 seeds"; the gate values stay as fixed.

### Result of round 3 (`r3.txt`)
| Average readings | 0 sweeps | 6 sweeps | 25 sweeps | Mean of 6 and 25 |
|---|---|---|---|---|
| Hybrid | 42.0 | 37.6 | 28.4 | 33.0 |
| **E-ce (three Ray2)** | 38.9 | 32.7 | 24.4 | **28.55** |
| E-climb | 37.9 | 32.7 | 24.8 | 28.75 |
| E-six | 37.6 | 32.5 | 24.5 | 28.5 |
| E-nomap | 42.3 | 36.1 | 26.4 | 31.25 |

- E-six leads by 0.05, under the 0.5 margin, so by the rule **E-ce is chosen**. It saves 13% and 14% against Hybrid on the dev cities (chosen on them, so optimistic). It still loses in Denver at 25 sweeps (28.3 against 27.5).
- **The map helps** in this clean test: 36.1 to 32.7 at 6 sweeps, 26.4 to 24.4 at 25. Every seed with the map beats every seed without it.
- Seeds differ by about 1 reading, less than the gain.

## Frozen for S2 (before training on 15 cities)
Three Ray2 (seeds 0, 1, 2), 2000 steps, 8 towers and 32 users each per step, averaged log-probabilities, cap 43, all as in round 3. One run on San Francisco and Columbus with 100 splits per tower. After the gate, descriptive only: the same without map, and 3, 6 and 10 cities.
