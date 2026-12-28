# G47: joint picks in the four Nepal cities, once (SIMULATED, exploratory)

2026-12-29. [Protocol](PROTOCOL.md) pushed before the result. The owner set our earlier rule (G36, D93) aside for this one run. Nothing was trained, tuned or chosen.

| Noise, 4 beams per round | Network, joint picks | GP-EI | GP-UCB | Network, independent picks | Joint against GP-EI |
|---|---|---|---|---|---|
| 0.5 dB | **16.8** (9.4% misses) | 19.0 (9.5%) | 23.0 | 23.7 | **12% fewer [5, 21]**, 15 of 18 towers |
| 1 dB | 30.6 (8.4%) | 30.3 (9.2%) | 33.9 | 37.3 | 1% more [-12, 11], no clear difference |

## Marks
1. **0.5 dB: met** (11.8%, interval above zero).
2. **1 dB: failed**, as expected.
3. Misses at most 10%: met; worst tower 10.0% and 9.2%.

## Meaning
The version that leads at the measured sites also leads in the unseen simulated cities at 0.5 dB noise with noise-free local sweeps. The joint choice is what does it: 29% and 18% fewer readings than independent picks, at 18 of 18 towers. At 1 dB it is level with the best Bayesian search.

## Limits
The cities had been opened before, and the run broke a rule we had written, so this is not a confirmation. One network run (0.5 dB) has 17.0 readings, which alone would be 10.6%; 16.45 and 16.88 for the others. Labels and context sweeps without noise; with noisy ones the lead was no longer clear in the development cities (G41).

## Checks
The old rule through this code gives the stored traces of G31 exactly, and the scoring returns the table of G39 exactly. Rivals are unchanged.
