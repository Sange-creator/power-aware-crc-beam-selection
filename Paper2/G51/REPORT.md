# G51 · A one-round list optimized for one round

**Primary check failed at all three development sites.** At a round cost of 14 readings, the tuned list had lower mean cost at each site. With the original list the network had a slight mean advantage across these three sites. This is an exploratory comparison on measured recordings.

| Site | Original list readings | Tuned list readings | Network readings | Tuned misses | Network misses | Cost at 14, tuned / network | Break-even |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 13.95 | 7.51 | 5.07 | 7.73% | 8.25% | 21.51 / 22.84 | 9.06 |
| 2 | 10.07 | 9.58 | 5.38 | 8.38% | 9.12% | 23.58 / 24.22 | 12.15 |
| 3 | 7.76 | 9.36 | 5.68 | 8.17% | 8.85% | 23.36 / 25.57 | 8.74 |
| Mean | 10.59 | 8.82 | 5.38 | 8.09% | 8.74% | 22.82 / 24.21 | 9.96 |

The tuned list got worse on Site 3 relative to the original list. We retain that result. The mean crossover divides the difference in mean readings by the difference in mean rounds. It describes the original network versus the newly tuned list on these three sites only. The corresponding mean costs of the original list and network were 24.59 and 24.21 at 14. At zero waiting the network still saves readings. All costs here omit computing.

## Modeled rate

Across the same 12 combinations of G48 time shares, SNRs and power scales, the network's change from the tuned list ranged from −1.18% to +2.66% at zero, −2.75% to −0.34% at 14 and −8.12% to −0.73% at 28. The exact values are in [summary.txt](summary.txt). The cases share data. Their count measures sensitivity to assumptions, not independent replication.

In a [post hoc check](check.txt), at 14 the network had lower modeled rate in all 12 cases separately at each site. Mean cost gaps favored the list by 1.33, 0.64 and 2.21 reading equivalents. Split-level 10th and 90th percentiles crossed zero at every site. Neither the split distribution nor these sites give a population confidence interval.

## Reproduction

Run `python3 Paper2/G51/g51.py` with the G37 environment and G48 plays. Runtime 20.5 s on Apple M1. The [protocol](PROTOCOL.md) preceded the run. Selection used only the two other development sites for each evaluation site, including their prior and slope. The candidate pool uses the G12 generator with climbing disabled. Zero-based winners were 145, 145 and 151. Calibration used 19 drives separately from context and test. Equal drive weights within each of 100 splits, three network seeds per split, equal sites. G37 includes the scenario 3 lag repair.

[Per-drive list results](results.csv.gz) and [chosen settings](picks.json) accompany A/B/E.npz. Each array contains split rows (network rows subdivided by seed). Columns are readings, rounds, miss percent, loss, costs at 0/14/28, then rates in nested order of share, SNR, recorded scale and round cost. Run `python3 Paper2/G51/check.py` after G52 to verify the aggregates. The primary numerator and denominator use the same splits but different achieved risk. No locked-site tuning or fresh-site confirmation.

## Conditional uncertainty added after review

Run `python3 Paper2/G51/uncertainty.py` using only A/B/E.npz. After averaging network seeds within split, resample 100 split indices with replacement jointly across sites and arms, 20,000 times with seed 51. The percentile interval for mean network minus tuned cost at 14 is [0.74, 2.07]. The three individual split standard errors are 0.82, 0.45 and 0.47. The site-level cost signs at the first two sites are sensitive to split randomness. All 12 pointwise rate intervals for the three-site mean are below zero. The network's relative rate changes over 36 site and case combinations range from −4.36% to −0.20%. The intervals condition on data, tuning and trained models and measure Monte Carlo variation alone. See [output](uncertainty.txt).
