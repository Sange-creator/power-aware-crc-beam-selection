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

A beam search trained in simulated cities can be reused at a new millimeter-wave site, but its stopping threshold cannot. We train a neural network in simulation to choose which beams to read and to estimate when it has found a good one. At a new site its weights stay fixed. It gets 25 full sweeps of the site as input, and 19 more set the threshold at which it stops. If the calibration drives and a new drive are exchangeable, the chance of serving a beam more than 1 dB below the best is at most 10%. We replay recordings of six 60 GHz sites with 64 beams. With drives mixed at random, the search reads 5.2 beams and misses 8.3%; this is 18% fewer beams than a Bayesian search with the same calibration. With the threshold copied from simulation, misses exceed 10% at four sites and reach 19.5%. Local calibration has a limit of its own: with drives in recorded order, misses average 18.1%, and 12.8% with one new sweep per drive. A fixed search that reads 11.3 beams stays below 10% at every site. Fewer readings are not a gain in speed: when a feedback round costs as much as 14 readings, lists read in one round cost the same or less. All six sites were used in our earlier work, so the results are exploratory.
