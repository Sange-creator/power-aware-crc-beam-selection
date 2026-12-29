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

A beam search trained in simulated cities can be used at new millimeter-wave sites, and so can its stopping rule if it is set with a margin. We train a neural network in simulation to choose which beams to read and to estimate the chance of a miss, that is, of serving a beam more than 1 dB below the best on the recorded scale. At a new site its weights stay fixed and 25 full sweeps describe the site. We replay recordings of six used 60 GHz sites with 64 beams. A stopping threshold set for 10% misses in simulation gives up to 19.5% at a site. Conformal risk control with 19 more local sweeps bounds misses at 10% if drives are exchangeable and gives 8.3% on mixed drives, but 18.1% in recorded order. There, a threshold copied at a 5% level misses 9.5%, and one at 2% misses 2.2% with 8.0 readings. We then froze the method and tested it once on recordings it had not seen, from a new tower position on a used street. The 2% level missed 3.9% with 6.8 readings and met the mark set in advance; the 5% level missed 11.8% and failed. The margin has no guarantee, and the level a new site needs is unknown. Fewer readings are not a gain in speed: when a feedback round costs 14 readings, lists tuned for one round cost less. Other results are exploratory, and a test at a new place is still open.
