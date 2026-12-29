# Reviews of draft 11 (2026-12-30)

Three independent AI reviewers without access to earlier reviews. Not peer review.

| Reviewer | OJ-COMS | TWC |
|---|---|---|
| Editor, beam management | 6/10, major revision | 4/10, reject |
| Statistician | 5.5/10, major revision | 3.5/10, reject |
| Reproducibility | 7.5/10 for reproducibility; about 900 table entries and 250 numbers in the text checked, none wrong | |

| Finding | Draft 12 |
|---|---|
| False sentence: the direction fault was known before the frozen test | Corrected (E43) |
| Site 6 used mirrored directions | Replayed (G63), both versions shown; some side results not corrected, and listed |
| Local and copied thresholds compared at different strictness | Compared at 10 and 5%; claim changed |
| No confirmed rule for the level | Stated in the abstract, main finding, limits and conclusion |
| The 10% mark was an easy bar; third mark, rivals and runs missing | Section V-D rewritten, rivals added after the fact |
| "Copied at a level" defined in two ways | One definition, simulated misses and thresholds given. One reviewer gave 6,480 simulated users; the stored traces have 21,081 |
| Lists and cost at 14 readings per round | True after G63; use limited to almost free feedback |
| Thresholds not in the public repository | Traces and values added |
| Slope from measured sites only in the appendix | Now in Section V-A |
| Later drives per site, Site 4 | Counts and means without Site 4 added |
| Stale README lines, training details | Fixed |

**Open.** A new measured place (no such data). 17 pages after the additions, with a limit of 14 from 1 February 2027. Both reviewers would change the title, because conformal risk control is the part that fails on later drives. The main tables are not repeated with a 0.5 recorded-dB miss. A few side numbers are not covered by `checks.py`. Draft 12 has not been scored.
