# E16 protocol: guaranteed beam lists against the floor for named-beam lists

Written 2026-12-23 before the code (D56). MEASURED DeepSense, 64 beams, position-only models, whole drives held out.

## Why
E11 shows that a list which must contain the *named* best beam cannot be short, whatever the model: average size >= (1-a)^2/R2. So the strongest comparison for a power-aware list is not another method but that floor.

D52 ruled out more method contests at towers A, B, E. This differs in two ways: the main comparator is a model-free floor, and the choice made on dev is frozen before the other six scenarios are run. Those six are not unseen (used in Week 8, E4, E11, E12).

## Goals and methods (target 90%, calibrated on held-out drives)
Goal N: the list contains the named beam. Goal P: the list contains a beam within 1 dB of the best.

| Name | Goal | Order of beams and list length |
|---|---|---|
| N-topK | N | fixed length, by probability of being the best |
| N-LAC | N | all beams with probability above a threshold |
| N-APS | N | add beams until total probability passes a threshold |
| P-topK | P | same order as N-topK, fixed length |
| P-named | P | same order, add until total probability passes a threshold |
| P-marg | P | all beams whose chance of being within 1 dB is above a threshold (at least one) |
| **P-cover (ours)** | P | from neighbours in position, each with its set of beams within 1 dB: repeatedly add the beam that covers the most neighbours not yet covered, until the covered share passes a threshold |

P-cover uses the fact that near-equal beams come in groups: a second beam from the same group adds nothing. N-* and P-marg are run with neighbour (kNN) and neural-network (MLP) models; the rest with kNN.
All thresholds use the same split-conformal rule, with calibration samples from held-out drives. Drives make samples dependent, so 90% is a target checked by measurement, not a proven guarantee.

## Procedure
1. Dev (1, 2, 3, 4, 7): 20 random drive splits (50% train, 25% calibration, 25% test). One neighbour count and width per method, the same for all scenarios, chosen by smallest mean size over dev scenarios relative to the best method there.
2. Commit the choice. Run once on 5, 8, 9, 32, 33, 34.

## Predictions for the frozen run
- F1: no goal-N method has a mean size below the floor's lower interval end while covering at least 90% (a check of the floor).
- F2: P-cover's mean size is below the *floor* for named-beam lists in at least 4 of 6.
- F3: P-cover is shorter than the best other goal-P method by at least 5% in at least 4 of 6, with a drive-bootstrap interval excluding zero in at least 3.
- F4: P-cover covers at least 87% in every scenario.

F3 fails: the greedy step is not a contribution and is dropped; the simplest goal-P method is used. F2 fails: we may not say "shorter than any named-beam list could be".

## Amendment after the first dev run, before the freeze (first run kept in `dev_first.txt`)
- The chosen settings lay at the edge of the grid. The grid is widened for **all** methods: 15, 30, 60, 120 neighbours; distance scale 0.5, 1.5, 5 m.
- A simple rival is added, **P-skip1/2/3**: beams by probability of being best, leaving out those within 1, 2 or 3 positions of a beam already listed. If it matches P-cover, the greedy step is not needed. It counts as an "other goal-P method" in F3.
- In F3 the rival is the goal-P method with the smallest mean size *on the test data of that scenario*, which favours the rival.
