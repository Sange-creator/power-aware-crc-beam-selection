# G33 protocol: the search network on measured sites (trained SIMULATED, tested MEASURED, exploratory)

Written 2026-12-27, before any training or result of this step. The owner approved: "Yes, train and try". This is gap 1 of the [outline](../../paper/unseen/OUTLINE.md). No download. No locked city is read; the Nepal towers of G31 are not used.

**Status of the evidence.** All six measured sites were used by earlier methods, so whatever comes out is exploratory. The network has never seen measured data: it is trained on simulated cities only, frozen, and then run.

## Question
Does a search network trained only in simulated cities find a beam within 1 dB of the best at measured sites, with at most 10% misses and fewer readings than the best rival?

## Looked at before writing (development sites A, B, E only)
Number of beams within 1 dB, strength of the best beam over the lowest recorded value (median 12.5, 4.9 and 3.1 dB), the mean pattern around the best beam, and a fit of a 16-antenna pattern to the strongest samples. The recorded values fit **amplitude** (exponent 0.5) better than power at all three sites; at E the error is 0.5 dB against 2.9 dB. A 90 degree codebook fits best. So the simulation must cover weak signals and compressed values. Not known before: whether DeepSense documents this. If the values are amplitudes, 1 dB in the recorded ratio is 2 dB in power. The project's metric (recorded ratio) is kept.

## Simulated training data
- 16 antennas, 64 beams evenly from -45 to 45 degrees, from the ray-traced paths on disk: US cities (DeepMIMO) and the training cities of G9 (Sionna, traced again because paths were not stored). Users within 50 degrees.
- Development cities Nairobi, Prague, Dhaka, San Francisco, Columbus are held out as before and serve as a simulated check.
- Signal model, drawn anew for every training tower: recorded value = (power + floor x (1 + e))^g. Exponent g = 0.5 for half the draws, otherwise even from 0.4 to 1. The floor lies 3 to 30 dB (in power) under the tower's median best beam. e: normal, spread even from 0 to 0.1.
- Distances are scaled by 0.12 to 1.25, because measured cars pass at 10 to 40 m. Position error is added after scaling: 0 to 5 m as before for a scale near 1, 0 to 1.5 m otherwise. Mirror and turn as in G30. (turn up to 10 beams).
- Added before training: the direction of a car is told with a slope error (8% standard deviation) and an offset error (2 degrees) per tower, because at a measured site both are estimated. Floor told to every method = lowest value in the local sweeps (without sweeps: the true floor). In half the draws only users in line of sight are used, if a tower has at least 60 such places: at the development sites the best beam lies nearer to the pointing direction (3 to 6 beams) than in the simulation (11).

## Network
Search network of [G30](../G30/net.py) with 64 beams. Noise level input 0 and no added noise: a recorded sweep is both reading and truth, as in G13. 14,000 steps, seeds 0, 1, 2, weights of the last step, no choice between seeds.

## Measured test
Design of [G13](../G13/PROTOCOL.md): 25 local sweeps from 6 drives, 19 calibration drives with one sample each, the other drives test (at most 10 samples each, drives weigh equally), 100 splits, sites A, B, E, F, H and C (two towers, averaged). Beam direction of a car = pointing formula of G13: slope from the source sites (A, B, E without the site itself), offset from the 25 local sweeps. Floor = lowest value in the 25 local sweeps. Stop: score = logit(miss chance) - cut x readings, threshold = second smallest failing score of the 19 calibration users; without a stop, all 64 beams are read (64 minus nothing is refunded: the full scan counts 64 in total, since earlier readings are reused at zero noise).
**Order:** A, B, E are run first. If the code has an obvious fault (for example a mirrored angle), it is repaired there and the repair is listed. Then code and weights are frozen (hashes) and F, H, C are run **once**.

## Rivals
1. The calibrated one-length methods of G13 with their frozen settings: kernel, Lookup, Point, model-free. They were tuned on measured sites, which the network was not.
2. **BeamCount-64:** Bayesian belief with counted statistics and a learned stop per user (no network), rebuilt for 64 beams on the same simulated training towers and the same signal model; tuned and fitted there.
3. The fixed simple search without calibration, for information.

The cut per reading is chosen for the network and for BeamCount-64 on the five simulated development cities from 0, 0.02, 0.05, 0.1, 0.2, 0.4.

## Marks
1. Mean misses at most 10% plus two standard errors at every site, for each run of the network.
2. **Main:** averaged over the six sites, every run needs at least 10% fewer readings than the best single rival (lowest average over the six sites among the rivals 1 and 2 that keep mark 1).
3. Fewer readings than that rival at 4 or more of the 6 sites.
4. Simulated check: fewer readings than BeamCount-64 in the development cities.

If mark 2 fails, the unseen-city paper may not claim a gain on measured data. The outcome is reported either way. Also reported, without marks: the best rival at each site chosen afterwards, F, H, C alone, 4 beams per round, rounds, and the network without local sweeps.

## Repair before the freeze (2026-12-27, after A, B, E)
In the secondary run without local sweeps the floor of the measured site was not subtracted, so all readings were 0 and nearly every search ended in a full scan. Now facing and floor always come from the 25 local sweeps, also when the sweeps themselves are withheld. The runs with 25 local sweeps do not change (form subtracts the same floor). Nothing else was changed after seeing A, B, E: no cut, weight or setting.
