# STRESS_G30 protocol: strict stress test of the G30 result (SIMULATED, development)

Written 2026-12-27, before any code or result of this step. No training. The 15 development towers of G30 only; the Nepal cities and all locked cities stay closed. Everything here is development evidence.

## Why
Reading `../G30/summary.txt` shows that at 1 dB with 4 readings per round most of the gap (75.9 against 191.5 readings) comes from how often each method falls back (1.6% against 7.6%) times a price of well over 1,000 readings per fallback. The same thing made the 70% of Week20 shrink to 31% in G29. So the claim must be tested with a cheaper fallback. G30 also assumes clean local sweeps, true labels for calibration and exactly known Gaussian noise.

## Part A. A calibrated fallback
**Rule.** Terminal action T1: one fresh scan of 256 beams, then the 8 strongest are measured 8 more times (fresh) and the one with the largest mean of those 8 is served: 320 readings, whatever the noise. T0: the certified shortlist of G29 with budget d = 0.002.
T1 may fail, so its failure is calibrated together with the search. For calibration user i let e_i = 1 if T1 fails for that user and C_i the smallest score at a step whose served beam is bad. Use the loss max(e_i, 1[C_i < lambda]). It grows with lambda and is never below the true loss. Allow m calibration losses. If sum e_i > m, every user gets T0. Otherwise lambda is the (m - sum e_i + 1)-th smallest C_i among users with e_i = 0, stop at the first score strictly below lambda, and use T1 if there is none.
**Bound.** Order the policies: T0 for all (loss counted 0), then lambda from minus infinity upward with T1. The loss is nondecreasing, and the number of losses is left-continuous in lambda, so the largest policy with at most m losses among n exists and is at most the largest policy with at most m + 1 losses among all n + 1. By exchangeability the mean loss is at most (m + 1)/(n + 1), plus d for T0. With n = 19, m = 0 with chance d/0.05 and m = 1 otherwise, the total is at most 0.10. Outside T0 no noise model is needed.
**No-search rival with the same help:** T1 for all if sum e_i <= m, otherwise T0.

All methods use it: `BeamCount`, BeamCount with noise (`rival`), `v3_0..2`. Saved G30 traces, all five settings, cuts as in G30 (0.1 network, 0.05 rivals), and the rival at its best cut chosen afterwards. 40 redraws of the 19 calibration users per split.

## Part B. Noisy local sweeps and labels (4 per round, 0.5 and 1 dB)
B1: the 25 local sweeps are single noisy scans with the same noise as the search. B2: B1, and in addition the calibration label compares beams by one noisy scan instead of the true powers. Searches are played again.

## Part C. The noise is not what we said (4 per round)
C1: both methods are told 0.5 dB, the truth is 1 dB. C2: both are told 0.5 dB, but readings follow receiver noise: power plus complex Gaussian floor noise averaged over 4 symbols, so weak beams are much noisier than strong ones. Fallback T1 sees the true noise; T0 is computed for the stated noise.

## Marks
1. **The claim survives a cheap fallback:** in the main setting (1 dB, 4 per round, Part A) every network run needs at least 10% fewer readings than the best rival (better of the two at its preset cut), 95% interval above zero.
2. Part A: mean misses at most 10% in all five settings.
3. B1 at 1 dB: every run still at least 10% fewer readings and mean misses at most 10%.
4. B2: mean misses at most 10%. (I expect this to fail.)
5. C1 and C2: mean misses at most 10% with the calibrated fallback, and at least 10% fewer readings.

If mark 1 fails, the 32% to 54% of G30 may no longer be quoted without the fallback price next to it. All results are reported.

## Also reported, without marks
How the readings split into search and fallback; readings until the first good beam (ranking alone, perfect stop); intervals from a t-test on five city means next to the bootstrap; the cost of the 44 sweeps spread over requests.

## Amendment, 2026-12-27, before any table was made
This plan was written as "G31" while another session ran the real G31 (one-time Nepal test) and G32; it was moved here. Seen by then: Part A for one tower (Nairobi 0) as a smoke test of the code.
**Part A2 added:** the same calibrated fallback on the stored G31 searches (18 Nepal towers, 25 local sweeps, five settings). Exploratory: those cities were already read and the G31 result stands as reported. Same mark as mark 1: every run at least 10% fewer readings than the best rival (best version and cut chosen afterwards, as in G31), interval above zero.
