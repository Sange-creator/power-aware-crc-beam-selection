# G42 step 1: position-only audit of DeepSense scenario 41

Written 2026-12-28, after download and before any value was read. So far seen: file sizes, file names, column names, number of rows (22,500).

**Question.** Can scenario 41 (MEASURED, new tower in Tempe) serve as a one-shot test of the frozen search method?

**Read:** `abs_index`, `timestamp`, `seq_index`, vehicle latitude, longitude and GPS quality, the tower position, and the *names* of the power files.
**Not read:** any best beam, any maximum or minimum power, any power file.

**Pass marks, fixed now**
1. Tower at least 100 m from every tower already used.
2. At least 10 drives besides drive 1. Drive 1 is left out because its first rows are shown on the public page.
3. At least 25 + 19 separate places for local sweeps, on drives that are not test drives, with at least 5 test drives left.
4. At most 5% of rows without a position, and few rows that repeat an older power file (repeated files are counted from their names and dropped).

If a mark fails, scenario 41 is not used as the confirming test, and the reason is recorded.
A pass allows writing the test protocol. It does not allow reading powers.
