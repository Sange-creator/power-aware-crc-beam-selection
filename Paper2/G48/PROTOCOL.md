# G48 protocol: what a miss costs, computing time, BeamCount in recorded order (MEASURED, exploratory)

Written 2026-12-29 before any run of this folder. All six sites were used before. **Nothing is trained, tuned or selected; no search changes.** The same frozen searches are played again and more is written down. Reason: the unseen-city paper lists two gaps itself ("No loss in rate", computing time not measured), and it recommends BeamCount without a test in recorded order. A referee of a wireless journal will ask for all three.

## (a) Power and rate of the served beam
Design of [G37](../G37/PROTOCOL.md): scenario 3 repaired, 25 + 19 sweeps, the same 100 random splits, the same test weights. Searches: network with 4 beams per round and joint picks (three runs), GP-EI with 4 per round, network, BeamCount and GP-EI with 1 per round, the best list with climb, the one-round list, the chosen fixed search of G22, and a full scan.

Per search and site: mean loss of the served beam in recorded dB, 95th percentile, mean loss among misses only, share worse than 3 dB. Recorded values look like amplitude, so 1 recorded dB may be 2 dB of power; every loss and rate is given for both readings.

Rate model of G27, plus rounds: in one request interval 64 readings would take the share x. Rate = (1 - x (n + rho d) / 64) log2(1 + SNR g), with n readings, d rounds, g the served over the best power, never below zero. x = 5, 20, 50%; SNR of the best beam 0 and 20 dB; rho = 0 and 14 readings per round. Reported against the full scan (charged one round), the fixed search and the best list. It is a model, not measured throughput. The recorded noise floor hides part of the loss at weak sites; this is stated.

**Check before scoring:** misses and readings from the replay equal the stored values of G37, G39 and G46 (largest difference at most 1e-6 for searches without the GPU; at most 0.3 points of misses and 0.05 readings per site for the network). If not, stop and find out why.

**Expected:** mean loss of all calibrated searches below 0.5 recorded dB; the network loses a little more than the fixed search. The gain in rate over the fixed search is small (a few percent) at x = 5 and 20%. **Rule:** the paper prints the rate against the full scan and against the fixed search side by side, also if the second is about zero or negative.

## (b) Computing time
Time per feedback round and user for the network (64 beams, 4 per round), GP-EI and BeamCount, on the CPU of the Apple M1 with one thread, one user at a time, after warm-up; median and 95th percentile of at least 200 rounds; the network also on the GPU. Includes the choice of beams and the stop score, without file loading. No other heavy program runs at the same time. Research code, not optimised, and the paper says so. No mark.

## (c) BeamCount with one beam per round in recorded order
Design, windows, arms and price of [G44](../G44/PROTOCOL.md); only the search differs (frozen BeamCount-64, price 0.02 as in G33). Same limit as there: at most 12% misses, five of six sites, with one new sweep per drive. **Expected:** it fails, because it reads few beams. **Rule:** the result goes into the recorded-order part of the paper whatever it is, and the advice on which search to use is changed if it contradicts it.

## Not done here
No new picking rule, price, threshold or seed. Scenario 41 stays unread. No simulated city is opened.
