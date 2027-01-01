# G8 report: the order of the methods survives a change of simulator, after a repair of our calibration (SIMULATED)

> **Corrected 2026-12-24 (E28).** The "corrected calibration" used here (`fixed.py`) was still flawed: with no safe length it read 64 beams instead of 256. Repaired savings against Hybrid in New York, from the [Week 15 audit](../../history/Week15/REPORT.md): about 12.9% (Sionna) and 9.3% (DeepMIMO), instead of 17.9% and 15.7%. Use `Week16/search.py` for new work.


Rules: [PROTOCOL.md](PROTOCOL.md) with amendment 1. Outputs: `gps3.txt`, `exact.txt` (as first written), `misses.txt`, `fixed_*.txt` (corrected). 2026-12-23. The model was trained on 16 DeepMIMO US cities **without New York**.

## Verdict
- **As first written: not passed.** Both conditions on readings held in Sionna's New York, but the misses were over the limit (Hybrid 12.3%, Ray2 11.5%; limit 10.7%).
- **After the correction: passed.** The correction was designed after seeing the first result, so this is a repair, not a blind test.

## Corrected numbers, New York, 3 m position error, average of 6 and 25 sweeps
| | Sionna (S) | DeepMIMO (D) | DeepMIMO powers, OSM map (DO) |
|---|---|---|---|
| Model-free search | 55.5 | 54.1 | 54.1 |
| Point | 49.8 | 50.1 | 50.1 |
| Lookup | 47.2 | 42.1 | 42.1 |
| **Hybrid** (untrained) | 43.6 | 39.4 | 39.3 |
| **Ray2** (learned) | **35.8** | **33.2** | **33.2** |
| Hybrid against model-free (10% needed) | 21.4% | 27.2% | 27.4% |
| Ray2 against Hybrid (5% needed) | **17.9%** | 15.7% | 15.5% |
| Towers with fewer readings | 3 of 3 | 3 of 3 | 3 of 3 |
| Miss, Hybrid / Ray2 (limit 10.7%) | 9.9 / 10.0% | 9.1 / 9.3% | 9.1 / 9.1% |

- Exact positions: Ray2 against Hybrid 17.8% in S, 19.2% in D.
- Without local sweeps Ray2 needs 39.0 readings in S against 49.8 for pointing.
- Trained only on DeepMIMO, the model keeps its gain on Sionna powers, although the two disagree on the best beam for most blocked users (G7).
- The simplified building outlines in the DeepMIMO files make no difference here (D against DO).

## The flaw (ERRATA E27)
Since G4 the model-free search was chosen among several on the calibration sweeps without the conformal correction, and lists longer than 43 were replaced by it on the same sweeps. Neither is covered by the guarantee. Misses in G4 to G6 were mostly 9 to 11%, so it was not noticed. Now each method has one knob. This raises the readings of all methods. The new model-free search is cautious (8% misses), so savings against it look larger; **Hybrid is the fair rival.**

## The G4 gate towers with the corrected calibration (descriptive)
| 25 sweeps, exact positions | San Francisco | Columbus |
|---|---|---|
| Hybrid | 23.9 | 10.4 |
| Ray2 | 21.4 | 8.0 |
| Saving | 10.3% | 23.0% |

Ray2 would now be just over the 10% mark that it missed with 9.6%. **The G4 verdict stays: failed.** Correcting a procedure after seeing the result cannot turn a failure into a pass. At 6 sweeps San Francisco saves 5.1%. With 3 m position error that older model, not trained with errors, saves 0.6% in San Francisco and loses 5.8% in Columbus (6 and 25 sweeps).

## Limits
One city, three towers, low houses, no interval across cities. New York was in the training set of earlier models, though not of this one, and shaped the diagnosis in G4. All simulated; both simulators may be wrong in the same way. For about 13% of splits in New York no list length is valid, and all 64 coarse beams are read.

## Next, by the protocol
Propose a Sionna-only set of cities (Kathmandu, Lalitpur, Bhaktapur and others) with its own unseen gate cities and the corrected calibration fixed from the start.
