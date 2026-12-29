# G61 · Is a local threshold better than a copied one when drives come in order?

MEASURED, exploratory, used sites. Written 2026-12-29 before any run. A reviewer of draft 9 noted that the copied threshold was scored on mixed drives only, while the local one was also scored in recorded order (18.1% misses without renewal, 12.8% with). The headline needs the same comparison in recorded order. No weight, price or search setting changes. Scenario 41 stays closed.

**Replay.** The windows, draws and searches of G44 (network with 4 joint picks, three runs; GP-EI with 4 per round), arms "never" and "every drive". All rounds are stored this time. Check: the local results must equal G44.

**Thresholds compared on the same later drives**
1. Local, never renewed, and local, renewed (as G44).
2. **Copied**: 10% misses on the simulated development towers (as G37), with first and with renewed context.
3. Copied with a stricter simulated level: 5, 2 and 1%.
4. Pooled: 10% misses over the calibration users of the other measured sites (G37 and G39 traces, mixed drives; Sites 1, 4 and 5 share a street, so also without sites of the same street).

**Mixed drives, stored results only.** Items 2 to 4 on the 19 calibration users of all 100 splits, which were played in full.

**Marks, for the network in recorded order**
- A. *Local without renewal beats copied*: lower mean misses over six sites and lower at 4 or more. If it fails, title and abstract may not say that local data fixes the stop in deployment order.
- B. *Renewed local beats copied with the same renewed context*: same rule.
- C. *"Cannot be copied"*: no simulated level (10, 5, 2, 1%) keeps every site at 10% or less on mixed drives with fewer readings than the fixed search (11.3). If some level does, the word "cannot" goes, and that level is reported with its readings.

All are reported whatever they show.

## Amendment 1, written while the replay was running, before any of its results were seen
A second reviewer (statistician) asked for three more checks. Stored results only, no marks.
1. **Simulated spread.** Miss rate of the copied threshold at each of the 15 simulated development towers it was set on. How unusual are the six measured sites among them?
2. **Calibration luck.** Recorded order uses one calibration set per tower. How often does a random mixed split give a six-site mean as high as in recorded order (G37 and G39 splits, one random split per tower, 20,000 draws)? The random splits have more test drives than Site 4, 6 in recorded order, so this understates the spread; the comparison is also given without Site 4.
3. **Equal caution.** Local threshold as the smallest of 19 (bound 5%) in recorded order, with misses and readings, against the fixed search.

## Amendment 2, written after g61.py and extra.py, before the checks below
Seen: mark C failed. A stricter copied threshold holds at every used site, for the network with 5.6 to 8.0 readings. So the claim "the threshold cannot be reused" of drafts 1 to 9 is wrong. The stricter level was picked out of four after looking, so these checks try to break the new reading.
1. **Level chosen in simulation only.** The largest of 10, 5, 2, 1% at which each of the 15 simulated development towers has at most 10% misses (mean of its 12 draws and of the training runs). The same rule for GP-EI. The rule itself is written after seeing the measured results.
2. **Mark D:** with this level and the first sweeps, the network has at most 10% misses at all six sites in recorded order.
3. **Mark E:** there it needs fewer readings than every rival that also holds at all six sites: GP-EI at its own level or a stricter one, the fixed search (11.3), and one-round lists (tuned list, trees) at the shortest common length that holds everywhere, chosen with knowledge of the results, in favor of the lists.
4. Cost at 0 and 14 readings per round for all of them.
5. Other networks, mixed drives: without Tempe (G45), from 3 cities, without varied signals (G38). Each uses its own simulated threshold.
6. Worst single training run, and worst window of ten drives in recorded order.

## Amendment 3, written after Amendment 2's results
Mixed drives were scored on the calibration users, because the stored test users of the network stop at the 10% threshold. The network is played once more on the test users of all 100 splits until the 1% threshold is decided, so that Table I of the paper uses the same users for every column. No new rule. Check: the 10% level and the local threshold must equal G37.
