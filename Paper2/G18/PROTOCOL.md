# G18 protocol: which part of Lookup matters, and the ordering rules of Va et al. (MEASURED)

Written 2026-12-24 before any of these variants was run. In G15 a position rival was treated unfairly (no first grid). Here every ordering gets every search option. Six used sites, G15 splits (random) and G17 windows (drive order, one sweep per drive). Exploratory. **The lead method stays Lookup whatever comes out**; nothing is picked from this table.

| Part | Options |
|---|---|
| Neighbours | soft weight 1/(1 + d^2) with d in metres (Lookup); or a 5 m bin around the user as in Va et al. (arXiv 1705.05942), nearest sweep if the bin is empty |
| Order | mean normalised power (Va's AvgPow, Lookup); share of sweeps in which the beam is strongest, then mean power (after Va's MinMisProb) ; share in which it is within 1 dB, then mean power |
| First grid | every 4th beam, or none |
| Climb | yes or no |

All get 25 + 19 sweeps and the same calibrated length. Va et al. set the list length by hand, used about 250 sweeps per 5 m bin and simulated channels, so this is our adaptation with their ordering rules, not a reproduction.

**Reading rule.** The best Va-style variant is the 5 m bin with either of their two orders and any search option, best in hindsight per site. If it is within 5% of Lookup's mean readings, or better, the paper says that the position map is theirs in substance, and that our part is the calibrated length, the upkeep and the measured study. We expect the grid and the climb to matter most, and soft weights to help a little.
