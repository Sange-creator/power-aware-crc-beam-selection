# G42 step 1: scenario 41 FAILS as a new-site test

MEASURED data, positions only. **No best beam and no beam power was read.** Rules were written first ([protocol](AUDIT_PROTOCOL.md)); the street overlap check was added after the first output looked wrong.

| Mark | Result |
|---|---|
| 1. Tower at least 100 m from every used tower | **Not met on the evidence.** The public page gives a tower position 697 m from the *closest* car position, with half of the rows beyond 848 m, so that position cannot be right. The cars drove past the used towers: closest car 9 m from tower 8/9, 15 m from 1/2, 16 m from 5; 70% of rows lie within 100 m of tower 1/2 |
| 2. At least 10 drives besides drive 1 | **Failed.** 3 (4 in total) |
| 3. At least 5 test drives left | **Failed.** Only 3 usable drives exist |
| 4. Positions present, repeats dropped | Positions complete. 9% of rows (2,044) repeat an older power file and would be dropped |

**Meaning.** The drives are on the same street as sites 1/2, 5 and 8/9. This is not a new place, so it cannot confirm that the method works at a new site.

**Limits.** The true tower position is in `resources.zip` (881 bytes), which was not downloaded. The tower being near the used ones is inferred from where the cars drove.

**What it could still be.** Fresh recordings on a known street, run once with the frozen method and labelled so. The three usable drives hold 48 north or south passes, but passes inside one drive are not independent drives, so any miss-rate statement would be weak. That needs its own protocol.

Files: `audit.py`, `audit.txt`, `overlap.py`, `overlap.txt`. Runtime: seconds.
