# G8 protocol: does the order of the methods survive a change of simulator? (SIMULATED)

Written 2026-12-23 before the model was trained or any method was run on Sionna powers. G7 showed that Sionna and DeepMIMO disagree on the best beam for most blocked users on the same streets. Do our conclusions about methods still hold?

- **Model:** Ray2-gps recipe (G5), trained on the 16 DeepMIMO US cities on disk **without New York**, three seeds, averaged. New York is then an unseen city in both simulators. No Sionna data in training.
- **Test:** New York, three towers, the same user positions (G7), three versions:
  - **S:** Sionna powers, OSM footprints as the map (main);
  - **D:** DeepMIMO powers, map from the DeepMIMO file (as in G4 to G6);
  - **DO:** DeepMIMO powers, OSM map (descriptive: do the simplified outlines matter?).
- Local sweeps and the 19 calibration sweeps come from the same simulator as the test users. Search, floor, cap 43 as in G4. 100 splits per tower. Main setting: 3 m position error, average over 6 and 25 sweeps. Exact positions also reported.

**The order survives in S if both hold:**
1. Hybrid needs at least 10% fewer readings than the model-free search;
2. Ray2 needs at least 5% fewer than the best of Point, Lookup and Hybrid, and fewer at 2 of 3 towers or more.

Miss must stay at most 10% + 2 SE for the methods compared. If 2 already fails in D, the test says nothing about the model across simulators, only about the simple rule.

- Both hold: propose a Sionna-only set of cities. 1 holds, 2 fails: the learned gain is tied to one simulator; propose the simple rule as the main line. 1 fails: stop scaling simulation.

Limits known now: one city, three towers, low houses; New York helped to shape nothing in G5, but it was a training city in G4. No claim about reality.
