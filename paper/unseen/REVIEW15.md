# Draft 15 · Validation of G64 to G75 and of draft 14

2027-01-02. The review of draft 14 worked from stored rows only, so this check goes back to the recordings where it can. No training or tuning. No wrong number was found.

## What was checked

| Result | Check | Outcome |
|---|---|---|
| G65 (0.5 dB) | All method means, worst sites and intervals recomputed from `results.csv.gz` | Same to the printed digit |
| G65, mixed drives | New plain-loop replay from the recordings ([script](validation/replay15.py)) at Site 4 and tower C2: network (10 splits, 3 runs) and list (10 splits), GP-EI (3 splits) | Same to rounding error. The shortcut in `mixed_drives.py` changes nothing |
| G64 (Site 6 direction) | Code read, paper numbers compared with `summary.txt` and `table.npz` | Agree |
| G66 (why 5%) | Draw counts recomputed from `simulation.npz`, its own check rerun | Agree |
| G69, G75 | Their recount scripts rerun | Agree |
| G67, G68, G73, G74 | Reports and protocols read only | No contradiction seen |
| Draft 14 | Changed numbers compared with the stored results, clean checkout built | Agree, 14 and 4 pages |

Not replayed from recordings: the other five towers, recorded order, the 0.5 dB cutoffs from simulation, GP-UCB, BeamCount and the fixed search.

## What draft 14 left out, now added

1. At 0.5 dB the copied 2% network needs 12.0 readings against 12.9 for the fixed search on later drives. Its lead falls from 30 to 7%. Draft 14 reported only the loss against the list.
2. The network was trained to recognize 1 dB misses and the rivals were tuned for them. Nothing was refitted for 0.5 dB, so that test says how the trained method behaves, not what a method trained for 0.5 dB could do.
3. The rule that chose 5% averaged over draws. At 5%, 15 of 180 simulated tasks exceed 10%, at 2% none (G66). Seen only after the frozen test, and labelled so.
4. The abstract and the first finding now say plainly that the list needs fewer readings on average at 0.5 dB.

## What stays out of the paper

- G68/G69: saves 1.4% of readings against the fixed 2% level, SIMULATED, at towers already used for development. Too small to be a contribution.
- G75: SIMULATED. Its adaptive list loses to a common length with the same network. A side topic.
- G73/G74: the Boston recordings never contain a full sweep, so they cannot test the method.

## Judgement

The weakest point is no longer a number. The saving over the best list depends on a 1 dB tolerance on a scale whose unit is not known. The strongest result is the copied 2% threshold: below 10% at all six sites at both tolerances after recalibration, and once on fresh recordings. Drafts 12 to 15 have not been scored by fresh reviewers. A new measured place is still missing.
