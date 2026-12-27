# G39 protocol: the expected-improvement rival

Written 2026-12-28 before any tuning or result. The owner asked for the next tasks to run without further questions. This closes the open point in the limits of the [draft](../../paper/unseen/main.tex): our strongest rival picks beams by an upper confidence bound (GP-UCB), but the published work on Bayesian beam search in measured 60 GHz data (arXiv 2512.00036) uses **expected improvement**. No download, no locked city, no change to our own searches. **Exploratory:** all sites and cities were used before.

## Rival: GP-EI
The Gaussian process of [G35](../G35/PROTOCOL.md) with everything it gets there: prior mean from the 25 local sweeps, settings tuned on SIMULATED training towers, learned stop, calibration on the same 19 users. Only the pick rule differs:
- Next beam: largest expected improvement over the best posterior mean among the beams read, with a tuned margin.
- Four per round: picks one after another inside the round, each time as if the beam just picked had returned its expected value ("kriging believer", a published batch form of expected improvement). So only the variance and the value to beat change.

Tuning gets at least the effort that GP-UCB had: 3 random searches of 150 s, then 3 of 100 s around the four best settings, for 64 and for 256 beams each. Then stop trees as in G35. The cut per reading for 64 beams comes from the simulated development towers; for 256 beams the best cut on the tested cities is used, which favours the rival. The settings and trees are frozen by a pushed commit before the Nepal cities (spent, nothing tuned on them) and the measured sites are played.

## Tests
- **MEASURED**, 64 beams, 1 and 4 per round, design and code of [G37](../G37/PROTOCOL.md) (scenario 3 repaired), against the stored network, GP-UCB and the list.
- **SIMULATED**, 256 beams, development cities and the four Nepal cities, five settings of G35, calibrated fallback. Network: joint picks where they were run (development, 4 per round), else as stored.
- Check: the scoring code must return the stored GP-UCB values of G35 and G37.

## What decides
1. The network with 4 per round and joint picks needs at least 10% fewer readings than GP-EI on the measured sites (mean of six), and fewer at 5 or more of 6 sites. If not, the measured claim of the draft is reworded.
2. In simulation there is no mark: the result is reported for every setting.
3. If GP-EI needs fewer readings than GP-UCB in a setting, the paper compares with GP-EI there. The stronger rival is always the one reported.

## Limits known beforehand
Not the published method itself: that one starts from scratch at each place, with 65 readings and 15 more for refining out of 684 beam pairs and no guarantee. Here its pick rule gets the help our searches get.

## Addition before any test, 2026-12-28
After tuning, the best margin (3.8 and 4.0 dB) lies at the edge of the range that was searched (0.01 to 4 dB). To be fair to the rival, one more refining round is run for each beam count, 3 x 100 s, around the four best settings found so far, with no upper limit on the margin. Then trees, cut and freeze as planned.
