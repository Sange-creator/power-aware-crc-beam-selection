# Cover letter (DRAFT, owner to complete and send)

Dear Editor,

please consider our manuscript "Train in Simulated Cities, Stop With Local Data: Calibrated Beam Search at New mmWave Sites".

We study when a base station can stop searching for a beam. A network trained in simulated cities chooses four beams at a time. At each new site, 25 local sweeps guide the search and 19 calibrate its stopping rule. Across six measured 60 GHz sites with randomly split drives, the network read 5.2 of 64 beams on average, 18% fewer than the stronger Bayesian baseline, GP-EI. The two searches missed the 1 dB target on 8.3% and 9.5% of requests, respectively.

On three development sites we also held the initial network ranking fixed while continuing to update the stopping and serving decisions. Updating the ranking reduced readings at each site. This exploratory comparison uses the same trained network in both arms.

The most consequential comparison was with a list optimized for a single round. On those same three sites it used more readings, yet at a waiting cost of 14 readings per round it beat the network in every modeled rate case at each site. It also ran faster on one CPU thread, including when we cached reusable inputs for both methods. These timings exclude radio hardware.

The order of the drives changes the practical conclusion. Even with one new sweep per vehicle, the network missed on 24.2% of requests at Site 4. GP-EI missed on 9.8% there. The fixed search stayed below 10% at all six sites without renewal, at a cost of 11.3 readings. The network's savings in readings did not translate into a consistent modeled rate advantage, and our implementation is too slow for deployment.

All six measured sites had been used before, and three informed the simulated signal ranges. We treat these comparisons as exploratory. In four simulated cities held out of training, with noise-free local sweeps and up to 0.5 dB of reading noise, the network used 17% to 21% fewer readings than GP-EI with one beam per round. We ran the four-beam test there once despite a failed prerequisite in the development cities. The estimated saving at 0.5 dB was 12%, with a city-level t interval spanning zero. At 1 dB we found no clear advantage.

Our related manuscript, “Position-Aided Beam Search With a Calibrated Miss Rate: Measured Savings, Failures, and Upkeep,” is in preparation [confirm status]. It studies the savings from position lookup with a search length calibrated per site. Both studies use the same six measured sites, the same 44-sweep budget, the fixed search and kernel list baselines, and tests in recorded order with sweep renewal. Both also simulate Pokhara and Biratnagar. The present paper asks when to stop for each request and evaluates a trained search, its calibrated fallback and Bayesian alternatives. The shared sites provide no independent confirmation of the new method.

Preprint DOI [update before submission]

Saange Tamang (corresponding author) and Sulav Kandel
Paschimanchal Campus, Institute of Engineering, Tribhuvan University, Pokhara, Nepal
[E-mail]
