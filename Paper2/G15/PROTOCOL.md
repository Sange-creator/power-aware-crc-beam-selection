# G15 protocol: rivals without position that use the same 44 local sweeps (MEASURED)

Written 2026-12-24, approved by the user ("Yes, test them"), before any of these rivals was run. Gap 2 of the [journal outline](../../paper/journal/OUTLINE.md). Six used sites, so exploratory; scenario 6 stays closed.

**Question.** Lookup orders the beams with 25 local sweeps and position. The search without position has so far ignored those 25 sweeps. Is the gain of Lookup due to position, or only to local data?

Splits, seeds (1301), target (10%, 1 dB), 19 calibration sweeps, climbing and full-scan fallback as in G13.

## Rivals without position, all with 25 local sweeps for the order and 19 for the length
1. **Local average:** Lookup with position removed: beams ordered by mean normalised power over the 25 sweeps. First grid of every 4th beam as in Lookup (1a), or no grid (1b).
2. **Local cover:** beams added one at a time so that as many as possible of the 25 sweeps have a good beam (within 1 dB after climbing); ties by mean power; when all sweeps are covered, a new round starts.
3. **Chosen fixed search:** of the 925 searches of E8. For each number of readings 1 to 64, the search with the lowest estimated miss is taken; the estimate gives equal weight to the 25 local sweeps and the mean of the other five sites. The 19 sweeps then set the number of readings; a full scan ends the path.
4. **Free**, as before.

**Position rival, for novelty and not for the rule:** 5. **Position cover:** rival 2 with each local sweep weighted by the Lookup weight, a simple version of the idea of Va et al. (2018). It is our adaptation, not a reproduction.

## Decision (stop rule taken from the outline)
At each site the rival is **the best of 1a, 1b, 2, 3 and 4 there**, picked with hindsight, with misses at most 10% + 2 SE. This favours the rivals. For C the mean of the two towers counts.

| Lookup needs at least 10% fewer readings than that rival at | Conclusion |
|---|---|
| 4 or more of 6 sites | C1 stands: position helps beyond local data |
| 3 or fewer | **C1 is dropped; no journal paper in this form** |

Also shown: the kernel against the same rival, and the hindsight fixed search.

**Expectation, stated:** Lookup fails at B. Elsewhere it should win, but local cover may come close where the road spans few beams.

## Not covered
Weighted calibration as in SCAN-BEST concerns copied lengths, and the in-context network of 2611.07306 has no code we know of. Both stay open and are named as such.
