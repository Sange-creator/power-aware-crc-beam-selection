# G13 report: frozen repeat of the kernel method on three used real sites (MEASURED, 2026-12-24)

## Outcome: 2 wins of 3. By the table: "it helps at most sites, not all"
**But the kernel's edge over the best simple calibrated rival is not dependable.** With the same design it won at none of the three development sites, and it lost clearly at College Ave.

25 local sweeps from 6 drives, 19 calibration sweeps, target 10%. Mean readings, misses in brackets:

| Site | Kernel | Point | Lookup | Model-free | Simple search | Against the best rival |
|---|---|---|---|---|---|---|
| F (5) | **5.5** (7.6%) | 7.1 | 7.5 | 14.8 | 12.0 (7.6%) | 22% fewer: **win** |
| H (8, 9) | **6.5** (5.6%) | 8.4 | 7.3 | 16.6 | 12.0 (**23.4%, fails**) | 11% fewer: **win** |
| C (College Ave) | 9.0 (8.9 / 7.1%) | 15.2 | **6.6** (7.0 / 4.8%) | 10.9 | 12.0 (1.7 / 1.3%) | 36% more: no win |
| A, development | 6.6 (5.6%) | **6.2** | 8.1 | 13.8 | 11.0 (9.9%) | 7% more: no win |
| B, development | 12.0 (7.7%) | **11.8** | 12.2 | 14.6 | 12.0 (7.4%) | 2% more: no win |
| E, development | **7.1** (6.8%) | 7.8 | 8.5 | 11.8 | 12.0 (3.1%) | 9% fewer: no win |

Secondary, H with 25 local sweeps from 25 drives: 6.9 against 8.0, 14% fewer.

## Correction to G12
The win at site A in G12 (6.3 against 9.2) came from a badly tuned rival. The two tuning sites had chosen a first grid of every 8th beam for Point. With every 4th beam Point also needs 6.3 readings there (`why.py`, after the result). The G12 outcome stays as the protocol gave it, but **site A is not evidence for the kernel**.

## What holds up (exploratory, seen after the result)
- **All calibrated methods keep the target on average at all six sites:** misses 4.5 to 8.9%.
- **A calibrated search that uses position and a few local sweeps beats a calibrated search without them.** Kernel and Lookup each need fewer readings than the model-free search at 6 of 6 sites (17 to 63% and 17 to 56%). Point does so at 5 of 6.
- **A fixed search borrowed from other sites is not safe.** Chosen at A, B and E for at most 10% misses, it misses 23.4% at H.
- Which position method is best changes with the site. The kernel has the lowest average over the six sites (7.8 against 8.4 for Lookup, 9.4 for Point), a small difference.

## Checks
Hashes in `FROZEN` match after the run. The code refused the sites before the freeze. One run, no repair.

## Limits
None of these sites is unseen. F has 4 test drives per split, C1 and C2 have 8 and 6. Splits overlap; the ranges in `summary.txt` cross zero at every site. Forty-four sweeps cost 2,816 readings per tower. One recorded sweep is both reading and truth. Six sites, one measurement campaign family (DeepSense, 60 GHz).
