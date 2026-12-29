# Zenodo metadata for the 29 December draft

- **Upload type:** Publication, Preprint
- **File:** `paper/unseen/main.pdf` (the final version, no red notes)
- **Title:** Power-Aware Conformal Risk Control Under Deployment Shift: 5G mmWave Beam Search From Simulated Cities to New Sites
- **Authors:** Tamang, Saange; Kandel, Sulav. Affiliation for both: Paschimanchal Campus, Institute of Engineering, Tribhuvan University, Pokhara, Nepal
- **Description** appears below. Check it against the author-approved PDF after any edits.
- **Keywords:** 5G beam management; beam alignment; conformal risk control; distribution shift; millimeter wave; sequential search; simulation-to-real transfer
- **Language:** English
- **Licence:** the owner chooses. Check first which preprint licences the chosen journal accepts.
- **Version note:** Preprint, not peer reviewed

A published record keeps its DOI and its files. Corrections are added as a new version, so press Publish only after both authors have approved the PDF.

## Description

Can a beam search trained in simulated cities be used at a new millimeter-wave site, and does it know there when to stop? We train a neural network in simulation to choose which beams to read and to estimate the chance of a miss, that is, of serving a beam more than 1 dB below the best on the recorded scale. At a new site its weights stay fixed and 25 full sweeps describe the site. We replay recordings of six used 60 GHz sites with 64 beams. The search transfers: with the same calibration it reads 17% fewer beams than a Bayesian search. The stopping threshold transfers only if it is strict. Set for 10% misses in simulation, it gives up to 19.5% at a site; set for 2%, it misses 2.4% on later drives with 7.9 readings. Conformal risk control with 19 local users bounds misses at 10% if drives are exchangeable, but misses 18.0% on later drives. We then froze the method and tested it once on unseen recordings from a used street. The 2% level missed 3.9% and met our 10% mark; the 5% level, which a rule based on simulation alone selects, missed 11.8% and failed. We thus have no confirmed rule for choosing the level, and no guarantee. The search is useful where feedback is almost free: when a round costs 14 readings, lists read in one round cost less. A test at a new place is still open.
