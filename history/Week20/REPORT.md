# What reliable fallback costs in simulated beam search

**The primary development screen failed.** At 0.5 dB noise, the neural policy used 48.00% more readings than the antenna-aware BeamCount policy under the prespecified safety correction. Both mean miss rates were below the nominal 10% target. Neither the old 48% gain against KernelStop nor the 24.6% noiseless gain against BeamCount establishes a noisy deployment advantage.

## What changed

The goal is to return a single beam within 1 dB of peak true power. One sweep of 256 noisy readings can misidentify the strongest beam. We replayed the fixed v1 checkpoint and the fitted BeamCount tree on identical simulated user splits and observations, with 3 m GPS error. They have the same 25 local reference sweeps, 19 calibration users and test users. The neural model uses bearing and range, while BeamCount also uses map visibility. Both have trusted reference powers. Network and tree slopes were selected earlier using these cities. The test here is development evidence.

For each calibration user, record the smallest stop score at **any** incorrect prefix. Stop only on a strict crossing. This remains valid if a later probe makes the selected beam worse. With 19 calibration users and positive noise, the first order statistic allocates 1/20 to early errors. The remaining 5% is reserved for fresh terminal readings. Each 0.5 dB fallback costs 72 probes plus 7 × 256 independent readings. At 1 dB it costs 72 plus 26 × 256. With no noise, completing the original scan suffices and rank two is used. See [proof and assumptions](../../Paper2/G28/SAFE_STOP.md).

The guarantee concerns a fixed policy and a future request exchangeable with the calibration trajectories. It requires trusted calibration truth and, at fallback, stationary powers and independent raw unclipped Gaussian dB errors with a known upper bound on standard deviation. It does not apply automatically to reused tuning data, device drift, correlated errors, unknown noise or every individual tower. Prefix observations are floor clipped. Terminal means are drawn directly from their exact Gaussian distribution and charged in full.

## SIMULATED development results

<!-- SEQUENTIAL_TABLE -->
| Noise SD | v1 readings | Miss | BeamCount readings | Miss | Neural savings |
|---|---:|---:|---:|---:|---:|
| 0 dB | 10.66 | 8.90% | 14.14 | 10.27% | +24.62% |
| 0.5 dB | 196.10 | 4.61% | 132.50 | 5.08% | -48.00% |
| 1 dB | 3555.60 | 4.41% | 2440.81 | 5.43% | -45.67% |
<!-- end SEQUENTIAL_TABLE -->

![Paired simulated result](primary.png)

The network triggered fallback on 9.39% of requests at 0.5 dB versus 5.79% for BeamCount. Even with slightly fewer feedback rounds, the additional repeated sweeps dominated. Sequential v1 was more expensive in every city. Omitting any one city left a 29.68–66.25% excess cost. The observed tower averages exceeded 10% in zero neural towers and one tree tower. These descriptive rates do not prove conditional safety.

* Under the old single-scan rule, the corresponding 0.5 dB rates were 9.14% and 10.62%. At 1 dB they rose to 10.75% and 11.57%, with terminal errors contributing 2.39 and 2.26 percentage points respectively. Those legacy measurements count actual errors and carry no certificate. Previous unmatched noisy runs are retired.
* Compared with fixed-length stopping on its own adaptive trajectory, v1 reduced the 0.5 dB mean from 422.95 to 196.10 readings. BeamCount fell from 658.90 to 132.51. The value of varying the stopping time is separable from the value of the neural policy.
* Averages are computed within each split and then equally across eight splits, three towers and five cities. Each method and noise setting covers 14,592 test appearances. Some users recur across splits. Counting them as independent would understate uncertainty. No population confidence claim is made.

## Feedback and acquisition

<!-- BATCH_TABLE -->
| 0.5 dB | Probes per round | Reads | Rounds | Miss | Fallback | Cost at 3 per round incl. setup |
|---|---:|---:|---:|---:|---:|---:|
| v1 | 1 | 196.10 | 27.87 | 4.61% | 9.39% | 290.98 |
| BeamCount | 1 | 132.50 | 28.89 | 5.08% | 5.79% | 230.45 |
| v1 | 4 | 232.05 | 8.85 | 4.57% | 11.00% | 269.88 |
| BeamCount | 4 | 216.34 | 9.84 | 5.09% | 9.90% | 257.13 |
<!-- end BATCH_TABLE -->

Four-probe batches reduced v1 feedback from 27.87 to 8.85 rounds, while raising its reading count to 232.05. At three reading durations per round the cheapest of these four options was sequential BeamCount.

The cost columns in overall.csv add a feedback price in reading durations and 11.264 readings per request for a shared 44-sweep acquisition spread over 1,000 requests. This excludes obtaining trusted labels beyond those sweeps, inference on a particular radio, and channel movement. A terminal block counts as a single additional feedback exchange and all of its airtime. Raw timings describe batched simulation of every prefix, including steps past the deployed stopping time. They are unsuitable as device latency.

## Post hoc experiment

The fixed 5% allocation sacrifices an entire calibration rank even when terminal uncertainty could be made very small. [Exploratory rule](EXPLORATORY.md) doubles the number of fresh terminal sweeps and randomly selects rank one or two before the query. Its proof bounds risk averaged over the independent coin. We computed the exact weighted average over both branches on each split. We did not optimize or select the better branch. This idea was formulated after the primary failure and cannot replace that result.

<!-- COIN_TABLE -->
| Noise | Batch | v1 readings | Miss | BeamCount readings | Miss |
|---|---:|---:|---:|---:|---:|
| 0.5 dB | 1 | 14.36 | 9.14% | 44.11 | 10.61% |
| 0.5 dB | 4 | 32.03 | 8.68% | 108.69 | 9.23% |
| 1 dB | 1 | 2815.93 | 8.36% | 2020.73 | 9.33% |
<!-- end COIN_TABLE -->

In the four-probe follow-up both observed rates were below 10%, with 32.03 reads for v1 against 108.69. In the sequential follow-up the comparator exceeded the nominal target. The ordering reversed again at 1 dB. Neither comparison supports a general superiority claim.

A theoretical marginal bound can coexist with empirical means above 10% on reused development data. A 0.5 dB fallback here costs **3,656 total readings**, and at 1 dB it costs **13,384**. Those costs may exceed the time over which the channel is approximately constant. A hard cap would invalidate the proof. No radio implementation or generalization claim is supported.

## Scope and next decision

The 15 towers are simulated. Preprocessing sets a synthetic floor from each tower's median peak and filters out users below that floor before tiling. Across towers, 57.0–94.2% of original samples qualified before the tile cap. G28 uses the full tower's minimum stored power for normalization. It matched the generated floor exactly at 7/15 towers, with a maximum difference below 0.000061 dB. This is an assumption about available scaling and served users. A field trial needs an independently known receiver floor. See floors.csv.

The next evaluation should freeze one rule before independent data are seen, define a sustainable airtime cap and how to account for outages, and include calibration-label cost. A new training campaign, fresh external measurement and hardware validation are outside this replay. Preserve the negative primary result. No new neural training, measured site access or held-out-city testing occurred in this experiment.
