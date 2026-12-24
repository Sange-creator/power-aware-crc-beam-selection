# G26 report: the one fresh site confirms the saving (MEASURED, one run, 2026-12-24)

Scenario 6 was opened once, after rules, code and hashes were committed (`e58f804`). 915 rows, 12 drives, 33 to 72 m from the tower. Its tower is at least 539 m from every tower used before.

| Arm | Readings | Misses (target 10%) | 10% guarantee |
|---|---|---|---|
| **Lookup, leave-one-out (primary)** | **5.6** | 3.1% (SE 0.5) | no |
| Lookup, split: 24 map + 9 calibration sweeps | 6.7 | 5.2% (0.6) | yes, in random order |
| Kernel, leave-one-out (information) | 4.5 | 0.2% (0.1) | no |
| Chosen fixed search (rival) | 10.6 | 5.8% (0.9) | no, chosen on the same sweeps |
| Fixed order | 11.6 | 4.9% (1.1) | yes, in random order |

- **Mark 1, safe: met** (3.1%, limit 11.0%).
- **Mark 2, shorter: met** (47% fewer readings than the rival, 95% interval over drives 46 to 48%).
- The split version, whose guarantee is proved, also needs 37% fewer readings than the rival. This comparison was not a mark.
- The lag rule asked for no correction (+3 samples, 2.1 m), so there is only one result.

## Critic's view
1. The saving is larger than at any used site (11 to 37%, split version). The rival is not worse here than elsewhere (10.6 against 9.9 to 12.3), Lookup is better. The cars are farther away (34 to 63 m for the middle 90%), and the best beam changes more slowly along the road: 1.6 beams between samples of different drives within 3 m, against 2.4 to 5.8 at the other towers (`why.txt`). This was looked at after the opening.
2. **One site with 12 similar drives.** The narrow interval covers these drives only, not sites.
3. The design was made after the drive count was known, and it is not the G20 design. The marks were fixed before the powers were read.
4. Not tested here: order in time, rolling sweeps, 19 calibration sweeps.
5. Same dataset family, same city area and same kind of antenna as five of the used sites.

Scenario 6 is now used up. **No measured site on disk is unread any more.**

## Audit after the run (`audit.py`, `audit.txt`)
- Independent code (G25) with new draws: Lookup 5.6 readings, 2.6% misses; fixed order 11.7 readings, 3.7%. The result is not a coding error.
- The best of all 925 fixed searches, picked with full hindsight on this site, needs 10.0 readings for at most 10% misses. With 5.64 readings or fewer, every fixed search misses at least 43%. So the result does not depend on a weak rival.
