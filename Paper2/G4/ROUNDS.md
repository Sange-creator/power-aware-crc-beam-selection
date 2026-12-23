# G4 design rounds on the dev cities (at most three, PROTOCOL.md). SIMULATED

## Before round 1: why the first RayNet failed (`why.txt`, exploratory)
It memorised the 33 training towers. For users without line of sight its first pick is within 1 dB for 51% at training towers and 7% at dev towers; the loss above the best possible is 0.80 against 2.79. Because the walls identify the tower, it had no reason to use local sweeps (0 against 25 sweeps: no change in training). Without map inputs it does use them (28% train, 25% dev).

## Round 1 (written before training)
Changes, all aimed at memorising:
1. Rotate each training tower by a random number of beams (up to 30 degrees), and stretch its scene by 0.75 to 1.33. Physics says beam choice rotates with the tower and hardly depends on scale.
2. Inputs relative to the tower only (angle and range differences, no absolute coordinates).
3. Hide the whole map for a random quarter of the tower draws; 5% noise on wall distances; dropout; smaller network.
4. The output starts from the local-sweep average, and the network learns a correction.

Two versions: **Ray2** (above) and **Ray2-link**, which also weights each sweep separately per beam: a sweep counts for beam b if that user and the new user stand alike relative to where beam b hits a wall.
