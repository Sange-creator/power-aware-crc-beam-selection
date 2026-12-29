# G63: Site 6 with the right beam direction

MEASURED, post hoc, used site. Written 2026-12-30 before the run. Two reviewers of draft 11 asked for it.

**Fault.** At Site 6 (C1, C2) beam numbers run against the slope copied from Sites 1 to 3 (E42), so every search with a direction input was told mirrored directions there.

**Repair.** One rule for all sites: the size of the slope is copied, its sign is the sign of the correlation between best beam and direction in the 25 context sweeps. Check first that the rule changes the sign in every draw at C1 and C2 and in none at the other sites. Turning the sign is the same as mirroring the directions of the site, and it is done that way.

**Played again, everything else as stored** (weights, prices, thresholds, splits, seeds):
1. Mixed drives (G61 `mixed.py`) and recorded order (G61): network and GP-EI, local and copied thresholds.
2. Lists: best list (G46), its recorded order (G22), tuned list, trees (G55, G61). The fixed search uses no direction; checked.
3. Cost at 14 per round: network and GP-EI with the chosen batches (G57).

Not played again: BeamCount, GP-UCB, one beam per round, the ablations and the rate model. Their Site 6 values stay as they were, and the paper says so.

**No marks.** Old and new values are both reported. The new ones go into the main table because the old ones contain a known fault; the old ones stay in the appendix. Nothing is tuned on the outcome.

**Also added, stored traces only:** the local threshold as the smallest of 19 (bound 5%) on scenario 41 and on mixed drives, and the fixed search and best list on scenario 41. These are after the fact and labelled so; the frozen result of G62 does not change.
