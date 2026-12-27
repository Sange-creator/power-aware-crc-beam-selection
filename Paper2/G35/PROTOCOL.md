# G35 protocol: published rivals (SIMULATED and MEASURED, exploratory)

Written 2026-12-27 before any result. The owner approved: "Yes, test it". Gap 1 of the [outline](../../paper/unseen/OUTLINE.md): so far all strong rivals are our own. No download, no new city, no change to our searches: their stored traces (G30, G31, G33) are used as they are.

## Rivals
**1. 2PHT&S**, Wei, Zhong and Tan, arXiv 2210.12625 (algorithm read in the PDF text). Two phases: find the best group of J = 2 ceil(K/N) - 1 = 7 neighbouring beams, then the best of 14 beams (that group and its better neighbour). It stops when a likelihood ratio passes ln(t/risk). It knows nothing about the site. Adapted, always in its favour where we had to choose:
- We hold single-beam powers only, so a group is read through its middle beam (the paper adds the beams of a group up).
- Our noise is equal in dB, so the likelihood ratio is the one for equal variance, and beams within 1 dB of the best count as good. Sampling: every arm once, forced exploration as published, then the leader or its closest challenger, whichever is read less.
- Readings of phase I are reused in phase II.
- Two versions: *as published* (risk 0.05 + 0.05, no calibration) and *calibrated* (phase I as published, phase II stopped by our rule on 19 local users). At most 144 readings, then the common fallback.

The other best-arm paper, 2307.05023, uses a fixed plan and switches many beams on at once; it is not a search of our kind and is only discussed.

**2. GP-UCB**, Bayesian optimisation over beams as in arXiv 2512.00036 (abstract only) and as the rival inside arXiv 2612.12723 (read by a helper), with batches after GP-BUCB. It gets **every help our searches get**: the mean starts from the same kernel average of the 25 local sweeps as BeamCount, its settings are tuned on the simulated training towers, its stop is learned there from the plug-in miss chance (as in 2612.12723) and calibrated on the same 19 users.

## Tuning
Only simulated training towers. GP: random search, the same objective, towers and noise as for BeamCount in G30 (256 beams) and G33 (64 beams), about 10 minutes in all. The cut per reading is chosen on the development cities at the setting in question from (0, .02, .05, .1, .2, .4), which favours the rivals in part B. Then the code is frozen by a pushed commit before parts B2 and C.

## Tests
- **A. MEASURED, 64 beams**, six used sites, 25 + 19 local sweeps, 100 splits, 1 and 4 beams per round, as in [G33](../G33/PROTOCOL.md).
- **B. SIMULATED development, 256 beams**, 15 towers, the five settings of G30, with the calibrated fallback of [STRESS_G30](../STRESS_G30/PROTOCOL.md) for every method. Main: 1 dB, 4 per round.
- **B2. The four Nepal cities**, same settings, after the freeze, once. These cities are spent; nothing is tuned on them.

## Marks
1. Measured, 1 per round: BeamCount-64 and the network (mean of 3 runs) each need at least 10% fewer readings than the best published rival that keeps misses at most 10% + two standard errors at every site.
2. SIMULATED development, main setting: the network needs at least 10% fewer readings than the best published rival, whatever its cut.
3. The same in Nepal.

If a published rival comes within 10%, claims C2 or C4 of the outline are reworded. The result is reported either way.
