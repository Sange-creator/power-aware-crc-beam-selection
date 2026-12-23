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

## Amendment 1 (2026-12-23, after the result; written before the corrected run)
As written, the test is **not passed**: both reading conditions hold in S (15.8% and 13.6% at 3 m error), but the miss is over its limit (Hybrid 12.3%, Ray2 11.5%; limit 10.7%). `misses.py`: the model-free search alone misses 10.8%, and 11.3% where it replaces a list. Cause, a flaw in the G4 procedure used since then: (a) the model-free search picks the cheapest of several searches with at most 10% misses on the 19 calibration sweeps, without the conformal correction; (b) the switch "if k > 43, use the model-free search" is decided on the same 19 sweeps. Neither step is covered by the conformal guarantee.

**Corrected procedure, the same for every method:** read every 4th beam in the method's order, climb from the best, stop after k reads; k is the conformal quantile of the 19 sweeps, from 1 to 64. No switch, no choice among searches. The model-free search uses a fixed spread-out order (halving the gaps). If no k is valid, all 64 are read and misses count as they fall. Now each method has one knob and the guarantee holds up to its known limit.

Same users, splits, models and marks. This run was designed after seeing the result, so it is a repair and not a blind test. The G4 gate towers are also rerun this way (descriptive; the G4 verdict stays).
