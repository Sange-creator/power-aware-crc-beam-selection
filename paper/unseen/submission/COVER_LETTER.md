# Cover letter (DRAFT, owner to complete and send)

Dear Editor,

please consider our manuscript "Train in Simulated Cities, Stop With Local Data: Calibrated Beam Search at New mmWave Sites".

The paper has one message: a beam search trained in simulated cities can be reused at a new site, but its stopping threshold cannot.

We train a network in simulation, keep its weights fixed, and replay it at six measured 60 GHz sites. With 25 local sweeps as input and 19 to set the threshold, it reads 5.2 of 64 beams on randomly mixed drives, 18% fewer than a Bayesian search with the same calibration, and misses the 1 dB target on 8.3% of requests. With the threshold copied from simulation, it misses more than 10% at four of the six sites, up to 19.5%.

Local calibration has a limit that we report in full. With drives in recorded order, misses average 18.1%, and 12.8% with one new sweep per drive. A fixed search that reads 11.3 beams stays below 10% at every site.

We do not claim a faster search. When a feedback round costs 14 readings, lists read in a single round cost about the same or less. All timings are from software.

All six sites had been used in our earlier work, and three informed the simulated signal ranges, so the results are exploratory. We found no unused public recording that fits. The main text is about five pages; the appendices hold the settings, the extension to noisy readings, the simulated cities, and the tests that failed.

Our related manuscript, “Position-Aided Beam Search With a Calibrated Miss Rate: Measured Savings, Failures, and Upkeep,” is in preparation [confirm status]. It studies the savings from position lookup with a search length calibrated per site. Both studies use the same six measured sites, the same 44-sweep budget, the fixed search and kernel list baselines, and tests in recorded order with sweep renewal. Both also simulate Pokhara and Biratnagar. The present paper asks when to stop for each request and evaluates a trained search, its calibrated fallback and Bayesian alternatives. The shared sites provide no independent confirmation of the new method.

Preprint DOI [update before submission]

Saange Tamang (corresponding author) and Sulav Kandel
Paschimanchal Campus, Institute of Engineering, Tribhuvan University, Pokhara, Nepal
[E-mail]
