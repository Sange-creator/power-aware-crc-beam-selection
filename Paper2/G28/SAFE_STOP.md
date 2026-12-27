# G28 • A single selected beam under noisy measurements

This analysis supersedes the noiseless monotonicity argument in PROTOCOL.md for the new safe_stop.py replay. The original runs are historical. This is a conditional mathematical claim for a stated model. The simulated development experiments used in policy design are exploratory.

## Endpoint and assumptions

The event of interest is selecting one beam more than 1 dB below the true best power. A list containing the best beam and a noisy scan that picks it are different outcomes. One exhaustive scan can fail. For example, with two beams separated by 1.01 dB, a noise difference of 1.02 dB in favour of the weaker beam causes an error.

* Condition on a fixed policy, its hyperparameters and the context data. For each future user individually the n calibration trajectories and this user's trajectory must be exchangeable, including all search noise. Each trajectory can choose the next probe adaptively from past readings. Its path before thresholding is fixed independently of the calibration threshold. Scores must be finite. The policy receives no true powers of the user it is searching for.
* The calibration labels correctly record whether the beam actually selected at each potential stop meets the 1 dB criterion. G28 can use simulator truth. A single noisy calibration sweep generally cannot supply these labels. A field protocol would need trusted reference measurements, with their cost and uncertainty accounted for.
* For a noisy fallback the true dB powers must stay fixed for the terminal scan. Each additional raw, unclipped measurement has independent zero-mean Gaussian error in dB, with known standard deviation at most sigma, independent of the trigger conditional on true powers. Bias, correlated errors, floor clipping on these fresh observations and changing channels are outside this guarantee. The prefix can use clipped readings. No Gaussian assumption is needed for the prefix.

## Early errors

Let s_it be the score at step t of trajectory i. The procedure stops at the first score strictly below lambda. If none crosses, it takes the terminal action. Write C_i for the minimum score at any step that would select a bad beam, or positive infinity when no such step exists. If a bad beam is selected before fallback then C_new < lambda. This implication uses no monotonicity of the selected beam's true power. Some failures counted in C_i may be unreachable due to earlier crossings. This only makes the procedure more conservative.

With noisy readings, set q = floor((n+1)/20). With noiseless readings set q = floor((n+1)/10). Take lambda as the q-th **smallest** C_i of the n calibration trajectories. If q = 0 take lambda = negative infinity and always fall back. For q > 0, the event C_new < lambda puts the new trajectory among the first q of n+1 in increasing order, even with ties broken uniformly. Exchangeability makes its randomized rank uniform. The probability of an early error is therefore at most q/(n+1). Using a non-strict comparison could invalidate this argument in ties.

## Terminal errors

At zero noise, complete the scan with the remaining unmeasured beams. At positive noise, obtain m entirely fresh sweeps and use the beam with largest empirical mean of its m dB readings. Do not use earlier readings to form these means. Fix one true maximizer. A bad beam can beat it only if the difference of their averaged errors exceeds 1 dB. Conditional on the trigger and true powers, that difference is centered Gaussian with variance at most 2 sigma²/m. Thus the terminal miss probability conditional on invoking it is bounded by

    delta(m) = (K−1) Q(sqrt(m) / (sqrt(2) sigma)),

where Q is the standard normal upper tail and K is the number of beams. The union bound does not require the different comparisons to be independent. Choose the smallest positive integer m such that delta(m) <= 0.05. Set delta = 0 at zero noise.

For the overall marginal risk,

    P(miss) <= q/(n+1) + delta(m) P(fallback)
            <= q/(n+1) + delta(m) <= 0.10.

This does not promise 10% conditional on one fixed calibration sample, for an arbitrary shift, or for a policy chosen after observing its evaluation data. The bound is for a new request drawn under the assumptions above. It is not an empirical confidence interval.

| sigma in dB | q with 19 labels | Fresh sweeps at K = 256 | Terminal readings | Conservative marginal bound |
|---|---:|---:|---:|---:|
| 0 | 2 | 0 | Complete original scan to 256 total | 0.10 |
| 0.5 | 1 | 7 | 1,792 additional | 0.073309 |
| 1 | 1 | 26 | 6,656 additional | 0.089716 |

## Replay and interpretation

The simulator draws a vector of potential terminal sample means for all test rows from the exact Gaussian law. It uses one dedicated seed per split shared across methods, independent of search noise. Evaluating a subset of users then retains identical terminal randomness for matching rows. Every terminal reading is charged even though one simulated sufficient statistic is enough. Seeding matches potential outcomes, and does not make repeated users into independent experimental units.

A terminal scan counts as one further feedback exchange assuming open-loop sweeps with no intermediate feedback. Count its full airtime separately. Search steps count one exchange per batch. A noiseless fallback that has already measured every beam needs no further exchange. The terminal cost can dominate the mean even when rare, and a long scan may violate stationarity. Report triggers, cost, miss rate and cap assumptions. A receiver unable to pay for these repeats cannot claim this bound by truncating them or treating abstention as correct.

Verification uses only synthetic arrays with enumeration, ties, nonmonotone hits, unequal fallback subsets, and a forced terminal failure. Run `python3 -B Paper2/G28/test_safe_stop.py`.
