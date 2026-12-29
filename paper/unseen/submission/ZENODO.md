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

A beam search trained in simulated cities can be used at new millimeter-wave sites, and so can its stopping rule if it is set with a margin. We train a neural network in simulation to choose which beams to read and to estimate the chance of a miss, that is, of serving a beam more than 1 dB below the best on the recorded scale. At a new site its weights stay fixed and 25 full sweeps describe the site. We replay recordings of six 60 GHz sites with 64 beams. A stopping threshold set for 10% misses in simulation gives 12.7% on average and 19.5% at the worst site. Set for 5%, it gives 5.0% with 5.6 readings. Conformal risk control with 19 more local sweeps bounds misses at 10% and gives 8.3%, but only while drives are mixed at random. In recorded order it misses 18.1%. The copied 5% threshold then misses 9.5%, with up to 12.2% at a site, and one set for 2% misses 2.2%, with up to 4.2%, for 8.0 readings. A Bayesian search needs a stricter level and more readings to hold at every site. The margin carries no guarantee. Fewer readings are also not a gain in speed: when a feedback round costs 14 readings, lists tuned for one round cost less. All six sites were used in our earlier work and the margin was examined after a first claim had failed, so the results are exploratory.
