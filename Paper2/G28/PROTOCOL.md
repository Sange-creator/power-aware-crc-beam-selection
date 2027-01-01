> **2026-12-26 clarification.** The monotonicity and perfect-terminal argument below is restricted to noiseless selection. For the updated noisy policy use [SAFE_STOP.md](SAFE_STOP.md) and the [Week20 protocol](../../history/Week20/PROTOCOL.md). Prior plan retained.

# G28 protocol: a search model that learns in many cities and adapts while it searches (SIMULATED)

Written 2026-12-25, before any code or result of this step. The owner asked to return to the point where the project left its goal (after G11) and to try again to reach it.

## Goal
A model trained in other cities finds a beam within 1 dB of the best in an unseen city, with 25 local sweeps, at most 10% misses, and clearly fewer readings than the best rival.

## Why the last model only tied (G11)
All methods up to G27 fix the order of the beams before the first reading, and all users of a tower get the same calibrated length. The only use of the readings is the final climb. So the network could only learn a ranking, and with 25 local sweeps a tuned kernel ranks as well.

## New method
1. **In-context search model.** Input: position, up to 25 local sweeps, and every reading taken so far for this user. Output: which beam to read next, and the chance that the best reading so far is still a miss. Trained over many towers in many cities, each with its own random set of local sweeps.
2. **Calibrated stopping per user.** Stop when the model's miss chance is at or below a threshold. The threshold comes from 19 calibration sweeps at the new site by conformal risk control.

**Why the guarantee holds.** For one user the order of readings does not depend on the threshold. A lower threshold only makes the search longer, and the best reading so far can only improve. So the miss is monotone in the threshold, and with threshold 0 all beams are read and the miss is 0. Conformal risk control then gives a mean miss of at most 10% if calibration and test users are exchangeable, however bad the model is. With 19 sweeps, one calibration miss is allowed: (1 + 1)/20.

## Data
| Role | Cities |
|---|---|
| Training | the 12 Sionna training cities of G9 and the US cities of G4 (DeepMIMO), except development |
| Development (free choice of design, results optimistic) | Nairobi, Prague, Dhaka (Sionna); San Francisco, Columbus (DeepMIMO) |
| Test, once, after freezing | Pokhara (9 towers), Biratnagar (3), Bharatpur (3), Butwal (3) |

The four test cities **were opened before** by other methods (G9 to G11, Week 18). The new model never sees them before its freeze, but the idea came after their results were known. So this is a repeat on used cities, not a fresh confirmation. The locked cities stay locked. For the test the design is retrained on training plus development cities.

## Rivals
- Free search, Hybrid, and the tuned kernel of G11 (safe nested search, one length per tower), unchanged.
- **Sequential classical rival:** the same calibrated stopping per user, but the ranking is updated by a Bayesian vote of local sweeps and training-city profiles that match the readings so far. No network. Its settings are tuned on training towers only. Without this rival we could not say that learning helps.
- Ablations: the new model with one length for all users; the new model blind to the readings.

## Test marks (3 m position error, 25 + 19 sweeps, 40 splits per tower, 10% target)
1. Mean misses over towers at most 10.4%.
2. **Main:** at least 10% fewer readings than the best rival in the mean of the four city means, and the 95% interval over towers above 0.
3. Fewer readings than the best rival in at least 3 of 4 cities.

If mark 2 fails against the sequential classical rival but holds against the kernel, the claim is about searching adaptively, not about the network. All results are reported whatever comes out.

## Also reported
0 and 6 local sweeps; feedback rounds (one reading per round, and batches of 4 per round); 0.5 dB reading noise; spread of misses over towers.
