# G19 protocol: what a referee will ask next (MEASURED)

Written 2026-12-24 before any of these runs, after a first full draft of the journal paper. Six used sites, exploratory; nothing is selected from the outcome.

1. **Which refresh matters?** G17 windows, one sweep per drive, 30 draws. Four versions: neither refreshed; only calibration (map fixed to the first 25 sweeps); only the map (calibration fixed to drives 7 to 25; new sweeps go straight into the map); both (G17). A repair counts at a site as in G17: Lookup's miss at most 10% + 2 SE over drives. Expectation: calibration alone restores the misses at the price of longer lists, the map alone does not restore them, both are best.
2. **Other targets.** G15 splits, Lookup against the better of chosen fixed search and Free: miss target 5% at 1 dB; tolerance 0.5 dB and 3 dB at 10%. The claim "at least 10% shorter at 4 or more sites" is judged for each. With 19 sweeps a 5% target uses the largest safe length. Expectation: it holds at 3 dB, may fail at 0.5 dB and at 5%.
3. **Interval for the saving in drive order.** G17 results as they are. Later drives are resampled 10,000 times, mean over draws, paired between Lookup and the chosen fixed search with the same refresh. This covers the choice of later drives at the same site, not the choice of sites or of the first 25 drives. Neighbouring drives may be alike, so a block bootstrap with blocks of 5 drives is used.

A setting that fails is printed in the paper.
