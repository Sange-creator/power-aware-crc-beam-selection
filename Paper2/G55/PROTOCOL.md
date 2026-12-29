# G55 · Size the first batch, return only when needed

Written 2026-12-29 before any code was run. The owner asked for a method that beats the one-round list tuned for one round (G51). This lifts D80 and D93 for this experiment. G54 (another agent's plan, never run) is not used. G51's results informed the design.

## Why the network lost
At a feedback cost of 14 readings per round the network pays 1.35 x 14 for rounds. The list pays 14. A search can only win with close to one round.

## Method
1. **Per-beam model.** Gradient-boosted trees give the chance that a beam is within 1 dB of the best, from the 25 context sweeps and the position. Trained on SIMULATED towers of G33 (24 cities).
2. **First batch.** Beams are taken greedily with the spacing penalty of G36. A second tree model gives the chance that the first k contain no good beam. k is the smallest number for which this chance is below q.
3. **After the readings** a third tree model gives the chance that the strongest read beam is a miss. Serve if its log odds are below the local threshold (second smallest C_i of 19 calibration users, Theorem 1). Otherwise read a second batch (beams scored again with the readings), then stop by the same rule, then read all remaining beams.
4. Spacing, q and the size of the second batch are chosen on the SIMULATED development towers (15 towers, five cities) at the cost: readings + 14 x rounds.

## Versions
- **V1**: trained on simulation only.
- **V2**: simulation plus the other two development sites (whole site left out).
- Ablations, reported whatever they show: one round only with request-dependent length from the same models; one round with one common length from the same ranking.

## Development, MEASURED
Sites A, B, E, the 100 splits of G37 (seed 1301), equal drives, equal sites. V1 or V2, whichever has the lower mean cost at 14, is frozen. At most one revision of features or settings is allowed; it is recorded.

## Frozen run, MEASURED, once
Sites F, H, C1, C2 (used before by older methods, never for tuning; C is the mean of C1 and C2). Same splits and seeds. The rival is the G51 list tuned on A, B and E together, fixed before this run.

**Primary, on F, H, C:** mean cost at 14 lower than the rival's, with fewer than 10% misses on average (+2 standard errors over splits), and lower at at least 2 of 3 sites. "Beats" also needs a higher modeled rate at 14 in all 12 cases of G48 for the three-site mean.
Secondary: costs at 0 and 28, all six sites, computing time per request on one thread, recorded order (G44 design) for the frozen version.
All of it is exploratory: every site was used by earlier work. All failures are reported.

## Amendment 1 (the one allowed revision), written after V1 and V2 on A, B and E
Seen: with request-dependent length and one round, V2 costs 20.2 / 29.7 / 20.9 at A / B / E against 21.5 / 23.6 / 23.4 for the G51 list. The two-round version loses (27.8 on average). At B the learned order is as good as the list's, but it was cut off at 24 beams, so that a hard calibration user forced a full scan.
Revision (V3): order and length model run over all 64 beams. **The main version is now one round with a length per request**; two rounds and the common length stay as ablations. Spacing is chosen for the one-round cost on the SIMULATED development towers. Models are trained as V2. If V3 has a lower mean cost at 14 than the G51 list on A, B, E, it is frozen, fitted once on simulation plus A, B, E, and run once on F, H, C. If not, no frozen run.

## Amendment 2, written after the frozen run and three reviews, before these runs
The two secondary tests that were still open. No model or setting changes. Amendment 1 was written before V3 was run (file time 17:58, results 18:04) but committed only with the freeze.
1. **Recorded order** (windows of G44): trees with own length, trees with common length, G51 list. Arms "never renewed" and "one new sweep per drive". Sites A, B, E use the models and lists that left the site out; F, H, C the frozen ones. Mark, as in G43 and G44: at most 12% misses at 5 of 6 sites.
2. **Computing time**: ranking to served list, trees against list, 300 requests at A, B, E (10 splits, 10 requests), one thread, median of 3. Reported without a mark.
