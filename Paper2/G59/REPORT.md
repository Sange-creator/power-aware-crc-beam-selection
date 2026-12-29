# G59 · Renewal can reverse the cost comparison

**Primary check failed.** None of these ten frozen configurations stayed at or below 10% at every site while costing less than 20.86 at ten requests per drive. The 20.86 budget is a mixed-drive reference, not a paired test.

| Configuration in recorded order | Mean cost | Mean miss | Worst site | Mean without Site 4 |
|---|---:|---:|---:|---:|
| Variable trees, renewed | 25.98 | 19.26% | 50.25% | 13.07% |
| Common trees, renewed | 26.96 | 15.65% | 41.75% | 10.43% |
| Tuned kernel, renewed | 28.48 | 17.42% | 56.25% | 9.65% |
| Network 5+4, renewed | 28.96 | 10.86% | 20.92% | 8.85% |
| GP-EI 8+4, no renewal | 28.01 | 8.90% | 12.25% | 8.23% |
| GP-EI 8+4, renewed | 33.23 | 8.26% | 12.50% | 7.41% |

The renewed network costs 22.559 plus 64/Q, where Q is assumed requests per drive. The unrenewed GP-EI costs 28.012. The former first costs less at integer Q=12. This is an accounting threshold, not an observed traffic threshold. At ten requests, GP-EI has both lower mean cost and lower mean miss. No configuration here has a drift guarantee. The historical fixed grid search, outside the ten configurations, stayed below 10% at all six sites but needs more feedback than a single list.

[All configurations](summary.txt) · [Drive-level summaries](results.csv.gz) · [Protocol](PROTOCOL.md). Reproduce with `python3 Paper2/G59/g59.py` from root, 0.3 s. MEASURED exploratory. Uses corrected G55/G57 outputs only. Time order is drive order, not necessarily clock time. Initial 44 sweeps, CPU time, renewal feedback, switching and scheduling delays are outside the comparison. No new training, tuning, site access or independent confirmation.
