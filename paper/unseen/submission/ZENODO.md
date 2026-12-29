# Zenodo metadata for the 29 December draft

- **Upload type:** Publication, Preprint
- **File:** `paper/unseen/main.pdf` (the final version, no red notes)
- **Title:** Train in Simulated Cities, Stop With Local Data: Calibrated Beam Search at New mmWave Sites
- **Authors:** Tamang, Saange; Kandel, Sulav. Affiliation for both: Paschimanchal Campus, Institute of Engineering, Tribhuvan University, Pokhara, Nepal
- **Description** appears below. Check it against the author-approved PDF after any edits.
- **Keywords:** 5G beam management; beam alignment; conformal risk control; distribution shift; millimeter wave; sequential search; simulation-to-real transfer
- **Language:** English
- **Licence:** the owner chooses. Check first which preprint licences the chosen journal accepts.
- **Version note:** Preprint, not peer reviewed

A published record keeps its DOI and its files. Corrections are added as a new version, so press Publish only after both authors have approved the PDF.

## Description

A beam search trained in simulated cities can be reused at a new millimeter-wave site, but its stopping threshold cannot. We give the search 25 full sweeps of the new site as context and use 19 more to calibrate when it stops. If the calibration drives and a new drive are exchangeable, the chance of serving a beam more than 1 dB below the best is at most 10%, averaged over calibration, a new request and policy randomization. We replay recordings of six 60 GHz sites with 64 beams, all used in our earlier work, so the comparisons are exploratory. A threshold copied from simulation misses up to 19.5%; with local thresholds and randomly mixed drives the network misses 8.3% on average. With four beams per round it reads 5.2 beams, 18% fewer than Bayesian search. Fewer readings save time only when feedback rounds are cheap. At 14 readings per round, with batch sizes chosen in simulation, its cost is not clearly different from that of a list tuned for one round; at 28 or more, one round is cheaper. The guarantee does not cover a changing site: in recorded order misses reach 27%. One new sweep per drive helps but does not restore the target at every site. A fixed search that reads 11.3 beams stays below 10% at all six sites without new sweeps. In simulated cities outside training the network saves readings at low noise, with no clear gain at 1 dB noise.
