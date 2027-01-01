# G29 protocol: a cheap fallback for noisy beam search (SIMULATED, exploratory)

Written 2026-12-26, before any code or result of this step. It follows [Week20](../../history/Week20/REPORT.md), which showed that the guarantee under noise needs a fallback that can itself be trusted, and that repeating all 256 beams 7 to 52 times costs too much. No training, no new site. Only the saved traces in `../G28/matched` are read. The idea comes after the Week20 results were known, so everything here is exploratory.

## Idea
After one fresh scan, most beams are far below the top and cannot be the best. Only the few beams near the top need repeating.

**Shortlist fallback.** Noise standard deviation s in dB, K = 256 beams.
1. One fresh scan of all beams. Keep the beams within c of the strongest reading, c = sqrt(2) s z(d1 / (K - 1)).
2. If more than one beam is left, read each kept beam m more times, fresh, with m the smallest number such that (kept - 1) Q(sqrt(m) / (sqrt(2) s)) <= d2. Serve the beam with the largest mean of these m readings.

z is the upper normal quantile, Q the upper normal tail.

**Why it is safe.** Fix the true powers and one true best beam.
- The best beam is dropped in step 1 only if another beam reads more than c above it. Each other beam does so with chance at most d1 / (K - 1), so the total is at most d1.
- Given the kept set, step 2 uses new readings. If the best beam is in the set, a beam more than 1 dB worse wins only if its mean beats the best beam's mean. The chance is at most d2 over the kept beams.
- So a fallback misses with chance at most d1 + d2. The assumptions are those of `SAFE_STOP.md`: steady channel, independent Gaussian errors in dB, known bound on s.

**Use of the error budget.** The random rank of Week20 is kept: d = d1 + d2; early stop with rank 1 of 19 with probability d / 0.05, else rank 2. Total bound 0.10. Fixed here, without a search: d1 = d2 = 0.0025.

## Compared (network v1 and BeamCount, same users, same noise)
1. Week20 primary rule (rank 1, full repeats) and Week20 random rank (full repeats): recomputed by new code as an independent check of the published numbers.
2. Random rank with shortlist fallback.
3. **No search at all:** the shortlist fallback for every request, with the whole 10% budget (d1 = d2 = 0.05). It needs no position, no model and no calibration. A search method that does not beat it is useless.

Noise 0.5 and 1 dB, one reading per round; 0.5 dB also with 4 per round. Same averages as Week20 (split, tower, city). 95% intervals by drawing cities, then towers.

## Marks (development only)
- A: with the shortlist, misses at most 10% on average and readings below the no-search method.
- B: network at least 10% fewer readings than BeamCount and fewer in at least 3 of 5 cities, at each noise level.

The proof is also checked by brute-force simulation of the fallback at true powers from the traces and at hard made-up cases (many beams just over 1 dB below the best).
