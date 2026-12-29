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

We train a beam search in simulated cities and calibrate when it stops at a new millimeter-wave site. Given 25 context sweeps, if 19 calibration drives and a new drive are exchangeable, the chance of serving a beam more than 1 dB below the best on the scoring scale is at most 10%, averaged over calibration, a new request and policy randomization. We replay six previously used 60 GHz sites with 64 beams. A recorded dB may represent 2 dB of power. A threshold copied from simulation misses up to 19.5%. With local thresholds and mixed drives, the network misses 8.3% on average. In an exploratory comparison with four beams per round, it reads 5.2 beams, 18% fewer than Bayesian search with expected improvement. In recorded order exchangeability is uncertain and misses reach 27%. With one new sweep per drive, observed misses average at most 10% at two sites for the network and three for Bayesian search. A fixed search stays below 10% at all six without renewal. On three development sites, a list tuned for one round beats the network in all 12 modeled rate cases averaged across sites when feedback costs 14 readings per round. Median software time is 0.13 versus 1.92 ms per request on one CPU thread. In four simulated cities outside training, savings depend on noise and batch size.
