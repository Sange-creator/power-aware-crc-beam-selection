# Cover letter (DRAFT, owner to complete and send)

Dear Editor of the IEEE Open Journal of the Communications Society,

please consider our manuscript "Power-Aware Conformal Risk Control Under Deployment Shift: 5G mmWave Beam Search From Simulated Cities to New Sites".

The paper has one message: a beam search trained in simulated cities can be used at new sites, and so can its stopping threshold if it is set with a margin.

We train a network in simulation, keep its weights fixed, and replay it at six measured 60 GHz sites with 25 local sweeps as input. With the threshold set for 10% misses in simulation, it misses the 1 dB target (recorded scale) on more than 10% of requests at four sites, up to 19.5%. Set for 5%, it misses 5.0% on randomly mixed drives with 5.6 of 64 readings, and 9.5% in recorded order, up to 12.2% at a site. Set for 2%, it misses 2.2% in recorded order with 8.0 readings.

Nineteen more local sweeps give a conformal bound for mixed drives (8.3% misses, 5.2 readings, 18% fewer than a Bayesian search with the same calibration). In recorded order this threshold misses 18.1%. The margin has no guarantee, and we examined it after an earlier claim, that the threshold cannot be copied, had failed.

We then froze the method, published the rules, and tested it once on recordings none of our methods had seen, on a street that three of the six sites share. The 2% level missed 3.9% with 6.8 readings and met the mark set in advance. The 5% level missed 11.8% and failed. A test at a new place is still open.

We do not claim a faster search. When a feedback round costs 14 readings, lists read in a single round cost less. All timings are from software.

All six sites had been used in our earlier work, and three informed the simulated signal ranges, so the results there are exploratory. We found no public recording of a new place that fits. The main text is about five pages; the appendices hold the settings, the extension to noisy readings, the simulated cities, and the tests that failed.

Our related manuscript, “Position-Aided Beam Search With a Calibrated Miss Rate: Measured Savings, Failures, and Upkeep,” is in preparation [confirm status]. It studies the savings from position lookup with a search length calibrated per site. Both studies use the same six measured sites, the same 44-sweep budget, the fixed search and kernel list baselines, and tests in recorded order with sweep renewal. Both also simulate Pokhara and Biratnagar. The present paper asks when to stop for each request and evaluates a trained search, its calibrated fallback and Bayesian alternatives. The shared sites provide no independent confirmation of the new method.

Preprint DOI [update before submission]

Saange Tamang (corresponding author) and Sulav Kandel
Paschimanchal Campus, Institute of Engineering, Tribhuvan University, Pokhara, Nepal
[E-mail]
