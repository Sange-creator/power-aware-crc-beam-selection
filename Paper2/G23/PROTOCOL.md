# G23 protocol: using every sweep for the map and for calibration (MEASURED)

Written 2026-12-24 before any run. Deng et al. (arXiv 2611.07306) build conformal beam sets by leave-one-out calibration. We test that idea with Lookup, since their network needs 120 training tasks we do not have. Lag-corrected data of G22, six used sites, exploratory.

**Leave-one-drive-out Lookup.** All 44 sweeps form the map. The safe length of a sweep is computed with a map without the sweeps of its own drive. Random splits: one sweep of each of the 25 drives counts (r = 24 of 25). Rolling (one sweep per drive): the latest 44 sweeps, all count (r = 41 of 44). A length is used for the new request with the full map. **There is no exact 10% guarantee:** the scores of the new request and of the sweeps are not exchangeable, since their maps differ; a known variant guarantees only 20%.

Compared with split Lookup (G22) at equal cost, in random splits and rolling with one sweep per drive, 100 draws (30 at H when rolling).

**Reading rule.** If it needs at least 5% fewer readings on average and is within 10% + 2 SE at as many sites as split Lookup, the paper names it as the better practical choice, with the missing guarantee said in the same sentence. The main method and tables stay with split calibration in any case. Expectation: 5 to 10% fewer readings, slightly more misses.
