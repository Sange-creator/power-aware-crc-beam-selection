# G30 protocol: a search model that has learned with noisy readings (SIMULATED, development)

Written 2026-12-26, before any training or result of this step. The owner lifted the training pause ("Yes, train it"). Development cities only. The four Nepal cities and all locked cities stay closed.

## Why
The network of G28 (`v1`) never saw noise. With a cheap trusted fallback ([G29](../G29/REPORT.md)) it needs 17% to 31% fewer readings than BeamCount at 0.5 dB noise and 90% more at 1 dB.

## Changes to the network (`v3`)
1. Trained with reading noise: none for 20% of the towers played, otherwise a standard deviation drawn evenly from 0 to 1.2 dB. The local sweeps are assumed clean (trusted), as in Week20.
2. It is told the noise level. The guarantee needs a known bound on the noise anyway.
3. **It chooses the beam to serve.** Until now the beam with the strongest reading was served. With noise and overlapping beams that is a poor choice. A new output picks the beam from all readings together. The stop output predicts whether this beam is a miss. The proof of `../G28/SAFE_STOP.md` allows any rule for the served beam, because it checks every step and needs no monotonicity.

Same training cities, size and data as `v1`; 14,000 steps. Weights: exponential average at the last step. No choice of step on development cities.

## The rival gets the same help
BeamCount with noise: its counted statistics are blurred with the known noise, its served beam uses its belief as well as the reading, its settings are tuned again with noise and its trees are trained on noisy searches with the noise level as an input. All on training cities only.

## Test
Same 15 development towers, users, splits and noise draws as Week20/G29. Random rank and shortlist fallback of G29 with the error budget fixed now at **d = 0.002** for both methods. Cut by reading count as before: 0.1 network, 0.05 BeamCount (others shown as sensitivity). Noise 0, 0.5 and 1 dB with 1 per round; 0.5 and 1 dB with 4 per round. At 0 dB the old rule applies (rank 2, complete scan). Rivals: BeamCount as before and with noise; the better one counts at each setting. Also `v1` and the no-search fallback.

## Marks
1. Mean misses at most 10% in every setting.
2. **Main:** at 1 dB with 4 per round, at least 10% fewer readings than the best rival, 95% interval above zero, fewer in at least 3 of 5 cities.
3. The same at 0.5 dB with 4 per round.
4. Fewer readings than no search in every setting.
5. Without noise, at most 15% more readings than `v1` (at most 12.3).

If mark 2 fails, the network claim stays limited to low noise. If seed 0 passes marks 2 and 3, seeds 1 and 2 are trained and each is reported. Everything stays development evidence; a fresh test needs a frozen method and the owner's approval.
