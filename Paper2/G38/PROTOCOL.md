# G38 protocol: which parts of the search network matter

Written 2026-12-27, before any training or result of this step (only 200-step test runs with seed 9, to see that the code runs and how fast). The owner approved: "Yes, run them". No download, no locked city, Nepal not used. **Exploratory:** all sites and cities were used before. Nothing here may change the lead method; it only explains it.

## Variants
Each differs from the full network in one point. Same training towers, 14,000 steps, last-step average, no choice of step or seed.

| Name | What is taken out | Beams | Runs |
|---|---|---|---|
| nomatch | Comparing the user's readings with the local sweeps (the attention sees positions only; the readings still enter the network elsewhere) | 64 | 3 |
| noattn | Exchange between distant groups of beams (attention replaced by identity, same number of weights) | 64 | 3 |
| plain | The varied training signal: instead one ideal signal (power, floor 30 dB down, 3 m position error, no compression, scaling or pointing error) | 64 | 3 |
| clean | Noise in training, and the noise input | 256 | 1 |
| withheld | The noise input only; training still noisy | 256 | 1 |
| strongest | The learned choice of the served beam: the strongest reading is served | 256 | 1 |

The full networks are the stored ones: g33_0..2 (64 beams) and v3_0..2 (256 beams).

## Tests
- **64 beams, MEASURED:** design and code of [G37](../G37/PROTOCOL.md) (scenario 3 repaired), six sites, 100 splits, 4 beams per round, joint picks with the rule of G36, cut 0.05. Also the simulated development towers and the threshold copied from them.
- **256 beams, SIMULATED:** design and scoring of [G36](../G36/PROTOCOL.md) (15 development towers, calibrated fallback), 4 per round, joint picks, cut 0.1, noise 1 dB (main) and 0.5 dB. The stored full networks go through the same scoring code and must return the values of G36.
- Every variant is calibrated with the same 19 users, so readings are compared at the same miss target.

## Rule for "this part matters"
At least 10% more readings on average, **and** every run of the variant needs more readings than every run of the full network. Anything else is "no clear effect", also if it is in the expected direction. For 256 beams there is one run per variant, so a result there is a sign and not a proof; if a variant is within 5 points of the 10% line, seeds 1 and 2 are trained before anything is concluded. The other way round is reported too: a variant that needs at least 10% fewer readings by the same rule means the part does harm.

## Limits known beforehand
The pick rule and the cut were chosen for the full network, which favours it. As a check every variant is also scored with its own best cut. Each test takes out one part only, so parts that replace each other can both look useless. Few sites and cities.

## Addition, 2026-12-28, after the first results
At 0.5 dB "withheld" needs 9% more readings, inside the band above, so runs 1 and 2 are trained as the rule asks. Runs 1 and 2 are also trained for "clean" and "strongest". The rule does not ask for that (their effects are far above 10%), but it turns a sign from one run into a result. Nothing else changes.
