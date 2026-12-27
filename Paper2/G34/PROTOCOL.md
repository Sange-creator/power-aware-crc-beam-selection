# G34 protocol: which part of the search method matters on measured data (MEASURED, exploratory)

Written 2026-12-27 before running. The owner chose the search method as the story of the unseen-city paper. No training, no download, no new site: only the traces stored by [G33](../G33/REPORT.md) are scored again. All sites were used before, and the G33 results are known, so everything here is exploratory. No setting is chosen from the outcome.

Both searchers of G33 (network, mean of 3 runs, and BeamCount-64), one beam per round and four beams per round, 25 local sweeps, 100 splits, six sites.

1. **Is stopping per user needed?** Same search, but one common number of rounds for all users: calibrated on the same 19 users with the same rank (second largest of "last failing round + 1"). Compared: readings. If stopping per user saves less than 10% on average, it may not be named as a main ingredient.
2. **Is local calibration needed?** The threshold copied from simulation: pooled from the users of the five simulated development cities (every user of the stored simulated traces, rank at 10%, same cut), then used unchanged at the measured sites. If misses stay at most 12% at all six sites for both searchers, the claim "the threshold does not carry over" is not supported on measured data and will be said so.
3. **Time, not readings.** Cost = readings + c x rounds. For each searcher: the c at which it stops beating the kernel list of G13 (sent in one round). Reported for c = 0, 0.5, 1, 2, 4. The cost of the local sweeps is the same for all.

Bootstrap over the six sites for the savings. The two towers of C are averaged.
