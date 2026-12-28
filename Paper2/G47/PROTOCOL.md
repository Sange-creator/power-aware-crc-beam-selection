# G47 protocol: joint picks in the four Nepal cities, once (SIMULATED, exploratory)

Written 2026-12-29 before any result of this run.

## A rule of ours is set aside
The protocol of [G36](../G36/PROTOCOL.md) said: joint picks go to the Nepal cities only if they save 10% over GP-UCB at 1 dB in the development cities. That mark failed (a tie), and D93 allowed no more picking rules on used cities. The owner lifted this for **one run** on 2026-12-29 ("Yes, run it once"), after being told that it breaks our rule. The paper must say so, with the result, whatever it is. The cities had been opened before (G11, G18, G31, G35, G39), so nothing here is a confirmation.

## Why
The version that leads at the measured sites (4 beams per round, joint picks) was never run in the unseen cities. With independent picks the network loses there to GP-EI by 24% and 23%.

## What runs
- Networks v3_0 to v3_2 (G30) and the joint-pick rule for 256 beams chosen in G36 on training towers. **Nothing is tuned, trained or chosen here.** Price per reading 0.1 as in G31.
- 18 towers, the users, noise and splits of G31; 4 beams per round; 0.5 and 1 dB; 25 + 19 local sweeps, context and labels without noise.
- Scoring by the code of G39 (calibrated fallback, same redraws). GP-EI and GP-UCB from the stored traces, each with its best price on these cities, which favours them.

## Marks
1. **Main, 0.5 dB:** the mean of the three networks needs at least 10% fewer readings than GP-EI and the 95% interval lies above zero.
2. **1 dB:** the same. Not expected.
3. Misses at most 10% on average in both settings.

If mark 1 fails, the paper does not claim a gain with four beams per round in the unseen cities. A tie is called "no clear difference". No second rule, price or seed is tried.

**Expectation**, from the change that joint picks made in the development cities: about 17 readings against 19.0 at 0.5 dB (near the 10% mark, may fail), about 31 against 30.3 at 1 dB.

## Checks before the run
Old rule through this code gives the stored traces of G31 for tower 0; the scoring returns the stored table of G39 for the independent picks.
