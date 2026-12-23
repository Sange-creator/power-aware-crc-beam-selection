# G6 protocol: do more varied cities help, and does the model pass a new gate? (SIMULATED)

Written 2026-12-23 before any beam was computed for the new scenes, except New York (frequency check). Seen so far: path share, line-of-sight share, tower and building counts of the 14 training scenes. Nothing of the five closed cities except zip size and file integrity.

## Preparing the new scenes
Same array (64 elements in wavelengths), beams, map and inputs as G4. Scenes with one tower give three sectors: the G1 facing direction (towards the centre of the served users), +120 and +240 degrees. Scenes with three towers keep one sector per tower. Sectors with fewer than 200 users after thinning are dropped. For training, at most 600 users per new sector are kept (memory).

**Amendment 1 (2026-12-23, after preparing the training scenes, before any training).** DeepMIMO stores each building as its convex outline, so courtyards and streets between joined buildings disappear. In Rome and Prague one outline covers the tower itself, and the map called 85 to 100% of visible users blocked. The true shapes are not in the files. Fix, for training and closed scenes alike: (a) outlines larger than 20,000 m2 or containing the tower are left out of the map; (b) a sector is used only if the map gives the right line of sight for at least 85% of its users (US sectors: 80 to 99%). First, unrepaired output: `feats_v1.txt`.

## Stage A: do the 14 scenes help? (dev cities Los Angeles, Dallas, Austin, Denver)
- **A0:** Ray2-gps from G5 (11 US cities). **A1:** the same recipe and number of steps, 11 US cities + 14 new scenes, towers and sectors drawn with equal chance. Three seeds each, averaged.
- Readings averaged over 6 and 25 sweeps and over exact positions and 3 m error; 20 splits per tower.
- **The new scenes help if** A1 needs at least 2% fewer readings than A0 and fewer in at least 3 of 4 cities. One round, no tuning.
- If not: the closed cities stay closed, the result is reported, and no gate is run.

## Stage B: gate on the closed cities (only if stage A passes)
- Final model: same recipe on all 17 US cities (San Francisco and Columbus are used up as checks, so they may train) + 14 new scenes, three seeds, averaged. Frozen and committed before a closed city is opened.
- Amsterdam, Bangkok, Santiago, Athens, Chennai, run once. **Main setting: 25 sweeps, 3 m position error for every method.** 100 splits per sector. Search, calibration (19 sweeps) and cap 43 as in G4.
- **A city counts** if at least two sectors are usable (60 or more 10 m tiles, and the 85% map check of amendment 1) and at least 25% of its kept users are blocked. For visible users pointing is already nearly exact, so an almost fully visible city cannot test a model. Cities that do not count are still reported.
- **Same marks as G4,** on the cities that count: **P1** at least 30% fewer readings than the model-free search in each; **P2** at least 10% fewer than the best of Point, Lookup and Hybrid in each, and fewer in at least 5 of 6 sectors (83%); **P3** miss at most 10% + 2 SE in each; **P4** P2 at 6 sweeps.
- Fewer than three cities count: the gate is **inconclusive**, no claim either way.
- P1 to P3 pass: a protocol for the locked cities is written for the user's approval. P2 fails: Hybrid stays the method and no learning claim is made.

## Limits known now
3.5 GHz, not 28 GHz. Eleven of the 14 training scenes have no scattering, so blocked users with signal are rare. Sectors of one tower are not independent; the city is the unit. The dev cities have shaped the recipe.
