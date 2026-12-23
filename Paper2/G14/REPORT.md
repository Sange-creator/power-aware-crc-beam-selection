# G14 report: copied against local calibration on six used real sites (MEASURED, 2026-12-24)

## Outcome: the copied length fails at 1 of 6 sites for Lookup. The claim is dropped as a main claim
The stop rule asked for failure at two or more sites. **"Settings copied from other sites fail" is no longer a main claim, and the title and introduction change.** We had expected failure at B and were unsure about a second site.

Lookup, 10% target. Local uses 19 calibration sweeps at the new site; copied takes the length from the other five sites.

| New site | Local: misses / readings | Copied: misses / readings | Copied, all 44 sweeps in the map | Copied, cautious (longest of five) |
|---|---|---|---|---|
| A | 6.9% / 8.1 | 4.8% / 8.3 | 2.5% / 8.2 | 1.5% / 11.1 |
| **B** | **8.5% / 12.2** | **26.8% / 7.3, fails** | **22.7% / 7.3, fails** | **20.9% / 8.3, fails** |
| E | 7.9% / 8.5 | 7.7% / 8.2 | 3.7% / 8.1 | 3.1% / 11.1 |
| F | 7.3% / 7.5 | 4.3% / 8.2 | 2.0% / 8.1 | 1.6% / 11.1 |
| H | 6.3% / 7.3 | 3.7% / 8.3 | 2.7% / 8.2 | 2.4% / 11.2 |
| C | 5.9% / 6.6 | 2.7% / 8.0 | 1.2% / 8.0 | 1.1% / 10.9 |
| Mean readings | 8.4 | 8.0 | 8.0 | 10.6 |

Other methods, sites where the length fails (of 6):

| | Local | Copied | Copied, 44 in map | Copied, cautious |
|---|---|---|---|---|
| Lookup (lead) | 0 | 1 (B) | 1 (B) | 1 (B) |
| Point | 0 | 2 (B, C at 44.7%) | 2 (B, C) | 1 (C) |
| Kernel | 0 | 2 (B, C at 11.3%) | 1 (B) | 1 (B) |
| Search without position | 0 | 1 (H at 19.6%) | 1 (H) | **0** |

## What it means
- **Copying usually works.** At five of six sites Lookup with a copied length keeps the target and costs about the same number of readings, with no calibration sweeps. Putting the saved sweeps into the map lowers its misses further. A reader is entitled to ask why anyone should calibrate locally.
- **When copying is wrong, it is very wrong:** 26.8% misses at B, above 20% in 95% of the splits. Being cautious did not repair it.
- **For the search without position, cautious copying never failed** and is 5% longer than local calibration (14.5 against 13.7 readings). By the protocol this counts as a real alternative there, though the margin at H is small (9.2%).

Seen afterwards, so exploratory: local calibration failed in 0 of 24 method and site pairs, copying in 6 of 24. The bad site differs by method: B for all three position methods, C for Point and the kernel, H for the search without position. This does not rescue the claim. The lead method was named and the rule fixed before the run.

## Checks
The search equals that of G13 on shuffled powers. The local numbers equal G13 at every split, site and method. The pooled length equals a hand count. One run, 27 seconds.

## Limits
Six sites of one dataset family, all used before. The source sites have the same codebook, which helps copying. B has a known GPS lag, so its failure may be a position error and not a change of site; this was not tested. SE over splits ignores shared drives. F has 4 test drives per split.
