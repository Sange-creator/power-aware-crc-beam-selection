# G11 protocol: can a tuned classical method do what the network does? (SIMULATED)

Written 2026-12-24, before any classical rival was built or run. Biratnagar and Pokhara are already opened, so this is a **follow-up check and not a fresh test**. The network's numbers there are known.

**Why.** In G9 and G10 the network gains mostly by using the local sweeps well, not from the map. The rivals so far (Point, Lookup, Hybrid) use the sweeps in a simple way.

## Rivals, both given everything the network gets
Position with the same error, whether the map shows line of sight, the same local sweeps, and the 12 training cities to learn from.
- **Kernel:** weighted mean of the sweeps' beam profiles. Weights fall with radial and sideways distance (separate widths) and when the map visibility differs. Profiles can be turned with the user's angle, separately for visible and blocked users, and smoothed over beams. Added to a prior: the mean profile around the user's direction in the training cities, by map visibility and distance.
- **GP:** Gaussian process on the beam powers in dB, same distances and visibility term, same kind of prior as its mean.

**Tuning:** random search with 200 settings per rival on the 36 training towers, scored by the real quantity (readings with the one-knob calibration, 3 m error, 3 splits per tower); the best 15 again with 12 other splits; best mean wins. **Separately for 0, 6 and 25 sweeps**, which favours the rivals: the network is one model for all. The better family at each sweep count, judged on the training cities, is the **classical rival**. Settings are saved and committed before Biratnagar or Pokhara is evaluated with them.

## Comparison
Same towers, splits, calibration and seeds as G9 (seed 5) and G10 (seed 10), 3 m error, 100 splits. Main case: Pokhara, 25 sweeps.

| Ray2 against the classical rival, Pokhara, 25 sweeps | Conclusion |
|---|---|
| At least 10% fewer readings, fewer at 7 of 9 towers, interval over towers above 0 | The network is needed for the gain; the main claim stands |
| Fewer, but one of these fails | Small advantage; the paper's claim is about using local sweeps with a learned prior, and the network is one way to do it |
| Not fewer | The classical method is the method; the claim that a network helps is withdrawn |

Also reported: 0 and 6 sweeps, Biratnagar, both families, misses. If a rival misses more than 10% + 2 SE it is said next to its readings.

G10's verdict stays as it is, whatever comes out.

## Amendment 1 (2026-12-24, before any rival was run in Biratnagar or Pokhara)
**Reason: erratum E28 is right.** `Paper2/G8/fixed.py` reads 64 beams when the calibration finds no safe length (at least 2 of 19 calibration users cannot be served by the search on every 4th beam). The 10% guarantee then needs a full scan of 256. An independent recount gives the same extra cost as Week 14 and Week 15: 20.78 readings per request in Biratnagar, 5.88 in Pokhara, for every method alike.

Changes:
- All methods use the safe search of `Week16/search.py`: infinite cutoff means all 256 beams.
- **Main search: nested** (every 4th beam in the method's order, then the beams between, 256 in all). Also reported: the safe version of the old search (every 4th beam only), which gives the corrected G9 and G10 numbers.
- The rivals are tuned again from the start, on the nested search. The first tuning (25 sweeps only, training cities only) is kept in `before_e28/` and not used.
- Ray2 is not retrained. The network without a map is reported too. Marks and conclusions stay as written, now read from the nested search.
