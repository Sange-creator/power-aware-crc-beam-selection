# Side test: a search that knows the antenna (SIMULATED, development cities only)

Written 2026-12-25, before any code or result of this side test. The owner approved it as a light side test. **No neural network is trained.** The saved model `v1` is used as it is.

## Question
Is the gain of the new model (10.7 readings against 20.4 for the best rival) only the result of knowing how the antenna's beams overlap? If so, a textbook method can do it and the network claim falls.

## The rival, "BeamBayes"
It keeps a belief over the strongest path: its direction (512 directions) and its strength (grid in dB).
1. **Start:** the direction belief comes from the tuned kernel of G11 (25 local sweeps, position, training-city profile). The strength belief comes from nearby local sweeps.
2. **After each reading:** the known pattern of the 64-element antenna says what every beam should show for each direction and strength. Beliefs that do not fit lose weight. A bounded penalty allows for other paths. A second version also explains readings by the path already found, so that a stronger hidden path stays possible.
3. **Next beam:** the unread beam most likely to be within 1 dB of the best.
4. **Stop:** two versions. (a) The belief's own chance that a better beam exists. (b) Boosted trees on the features of KernelStop plus the belief's features, trained on training cities. Both use the same calibrated threshold as the new model.

## Fairness
- Settings are tuned on training towers only. The cut by reading count is chosen on the development cities, the same freedom the new model had.
- Same towers, splits, users, 3 m position error, 25 + 19 sweeps and scoring as in `res_dev_v1b`.
- The design of the rival may be improved after looking at training towers. Every version run on the development cities is reported.

## Decision rule (fixed in `REVIEW.md` before this test)
Mean of the five city means, readings at 25 local sweeps, best version of the rival:
- **Within 10% of the new model (11.8 or less): the claim that the network helps is dropped.** The contribution is then calibrated stopping per user, with the antenna-aware search as the method.
- More than 10% above: the network claim stays alive, and this rival replaces KernelStop as the main rival if it is the best.

Also reported: 0 local sweeps, 0.5 dB reading noise. All results are exploratory development numbers.

## Limits known in advance
It reads the same 256 narrow beams as every other method. Posterior matching with wide beams is not possible with this data interface and is not tested. A weak result only says that this rival, with this tuning effort, is weaker.
