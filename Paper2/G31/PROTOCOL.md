# G31 protocol: one test of the frozen search network in four unseen cities (SIMULATED)

Written 2026-12-27, before any reading of a result in these cities by this method. The owner approved: "Yes, freeze and test". So far only file names and the number of users per tower were looked at, plus a check that power files with and without position error agree.

## Question
Does the network of [G30](../G30/REPORT.md), trained in other cities, find a beam within 1 dB of the best in cities it has never seen, with at most 10% misses and clearly fewer readings than the best rival?

## What kind of test this is
Pokhara (9 towers), Biratnagar, Bharatpur and Butwal (3 each) were opened before by older methods (G9 to G11, Week 18). This network and BeamCount were never run there, and no setting of them was chosen there. The general idea came after the older results were known. So this is **a one-time test on cities unseen by the method, not a fully fresh confirmation**. All four cities come from one simulator and one country.

## Frozen
- **Network:** the three G30 runs `v3_0`, `v3_1`, `v3_2`, exactly the weights scored on the development cities. Stopping cut 0.1. The G28 plan to retrain on training plus development cities is dropped: a retrained model would be one we have never checked, and the rival would need the same refit.
- **Rivals:** BeamCount and BeamCount with noise, exactly as in G30.
- **Guarantee:** random rank and shortlist fallback of G29, error budget 0.002; without noise rank 2 and a complete scan.
- SHA-256 of weights, tables, code and city files in `FROZEN`, made before the run. `test.py` stops if one differs or if a result already exists.

## Design
Position error 3 m, 8 draws of the local sweeps per tower, 25 local sweeps, 19 calibration and up to 150 other users, each from a different 10 m tile. The calibration users are drawn again 100 times out of the 169 (G30 showed that one draw is too noisy). Same users, noise and draws for all methods. Settings: no noise, 0.5 and 1 dB with 1 reading per round; 0.5 and 1 dB with 4 per round (**main: 1 dB, 4 per round**). The mean is the mean of the four city means. "Network" is the average of the three runs. Every run is also reported alone.

**Best rival:** the BeamCount version and the cut (0, 0.02, 0.05, 0.1, 0.2) with the fewest readings in these test cities, chosen afterwards for each setting. This favours the rival. The network keeps its cut.

## Marks
1. **Misses:** network mean at most 10.0% in the four noisy settings and at most 10.4% without noise, where the bound is exactly 10% and drawing noise remains.
2. **Main:** at 1 dB with 4 per round, at least 10% fewer readings than the best rival; 95% interval above zero (4000 redraws of cities and of towers inside cities); fewer in at least 3 of 4 cities.
3. The same three conditions at 0.5 dB with 4 per round.
4. In the main setting each of the three runs alone needs fewer readings than the best rival.

Verdict **passed** only if all four hold. If mark 2 fails, the claim "a network trained in many cities beats an untrained-network rival in an unseen city" is not made. Every number is reported whatever comes out, and nothing is rerun with changed settings.

## Also reported, without marks
- 0 and 6 local sweeps in the main setting (19 calibration sweeps stay).
- Without noise: the tuned kernel of G11, Hybrid and the free search.
- No search (fallback only); rounds; fallback share; spread of misses over towers.

## Limits known beforehand
Simulation only. The noise is Gaussian with known size and the channel stands still. Local and calibration sweeps are noise-free. Four cities give a wide interval. The savings count readings, not the cost of the local sweeps.

## Rehearsal
`python3 test.py rehearse` plays development towers through the same code and must return the stored G30 searches exactly.

Done before freezing: 12 of 12 searches on two development towers were identical to G30, and the scoring code was run on development searches (18 slots filled with the 15 development towers).
