# Cover letter (DRAFT, owner to complete and send)

Dear Editor of the IEEE Open Journal of the Communications Society,

please consider our manuscript "Simulation-Trained Neural Beam Search for 5G mmWave: Transfer to Measured Sites With a Strict Stopping Rule".

We trained a neural beam search in simulated cities and tested it at measured sites. The search transfers. Its stopping threshold worked only when it was strict.

We train a network in simulation, keep its weights fixed, and replay it at six measured 60 GHz sites with 25 local sweeps as input. With the same calibration it reads 17% fewer beams than a Bayesian search. With the threshold set for 10% misses in simulation, it misses the 1 dB target (recorded scale) on more than 10% of requests at four sites, up to 19.5%. Set for 2%, it misses 2.4% on later drives with 7.9 of 64 readings. Nineteen local users give a conformal bound of 10% for exchangeable drives, but on later drives that threshold misses 18.0%.

We then froze the method, published the rules, and tested it once on recordings none of our methods had seen, on a street that three of the six sites share. The 2% level missed 3.9% with 6.8 readings and met the mark of 10% set in advance. The 5% level, which a rule based on simulation alone selects, missed 11.8% and failed. So there is no confirmed rule for choosing the level, and a test at a new place is still open.

We do not claim a faster search. When a feedback round costs 14 readings, lists read in a single round cost less. All timings are from software.

All six sites had been used in our earlier work, and three informed the simulated signal ranges, so the results there are exploratory. We found no public recording of a new place that fits. The main text is about seven pages; the appendices hold the settings, the extension to noisy readings, the simulated cities, and further limits. A separate supplement of four pages holds controls, results by site in recorded order, cost, computing time and rate, including conditions that failed.

Our related manuscript, “Position-Aided Beam Search With a Calibrated Miss Rate: Measured Savings, Failures, and Upkeep,” is in preparation [confirm status]. It studies the savings from position lookup with a search length calibrated per site. Both studies use the same six measured sites, the same 44-sweep budget, the fixed search and kernel list baselines, and tests in recorded order with sweep renewal. Both also simulate Pokhara and Biratnagar. The present paper studies when to stop for each request and evaluates a trained search, its calibrated fallback and Bayesian alternatives. The shared sites provide no independent confirmation of the new method.

Preprint DOI [update before submission]

Saange Tamang (corresponding author) and Sulav Kandel
Paschimanchal Campus, Institute of Engineering, Tribhuvan University, Pokhara, Nepal
[E-mail]
