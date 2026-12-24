# G26 protocol: scenario 6, opened once, with a design that fits 12 drives (MEASURED)

Written 2026-12-24, before any beam power of scenario 6 is read. The owner approved opening it and repeated the approval after being told that it has only 12 drives. This **replaces the G20 design**, which needs 45 drives. Known before writing: drive numbers and rows per drive only. Decision D77 (leave it unread) is overruled by the owner.

**What 12 drives cannot do:** split calibration with 25 + 19 sweeps, or a test in time order. So this is a test of the saving with leave-one-out calibration, not of the paper's guaranteed method.

## Design
Each drive is the test drive once. The other 11 give 4 sweeps each: **44 sweeps, the budget of the paper.** 100 draws of the sweeps (seed 2600). Test: up to 10 random samples of the test drive, drives weighted equally. Target 10%, 1 dB. With 11 calibration sweeps the length is the largest of the 11 safe lengths.

| Arm | Order | Length |
|---|---|---|
| **Lookup, leave-one-out (primary)** | all 44 sweeps as map | one sweep per drive, each judged with a map without its own drive (G23) |
| **Chosen fixed search (rival)** | picked with all 44 sweeps and the six used sites | the same 11 sweeps |
| Fixed order | bit-reversed, climb | the same 11 sweeps |
| Lookup, split (secondary, has the guarantee) | 24 sweeps of 2 drives | one sweep of each of the 9 others |
| Kernel, leave-one-out (information) | as Lookup | as Lookup |

Positions are used **as recorded** (primary). The lag rule of G22 is then applied; if it asks for a correction, the corrected result is reported as secondary.

## Marks
1. **Safe:** mean miss of Lookup leave-one-out at most 10% + 2 SE over the 12 drives.
2. **Shorter:** at least 10% fewer readings than the chosen fixed search, and the lower end of a 95% bootstrap over drives above zero.

| Result | What the paper says |
|---|---|
| 1 and 2 | "At one fresh site with 12 drives the saving was seen again", in the abstract, with its size |
| 1 only | "not confirmed at the fresh site", in the abstract |
| 1 fails | "failed at the fresh site", in the abstract |

## Rehearsal first
The same code runs on random groups of 12 drives from the six used sites. It shows how often the marks are met there, that is, how much this test can tell. The rehearsal may fix errors in the code but not change the marks. Its result is written here before the opening.

## Lock
After the rehearsal, `LOCK` stores the hashes of this file and the code. The program refuses to read the powers without it, and refuses a second run. **One run.**

## Rehearsal result (2026-12-24, before the opening)
40 random groups of 12 drives per tower, 10 draws. Mark 1 is met in 100% of groups everywhere (misses 3.8 to 6.6%). Both marks are met in 95 to 100% of groups at A, E, F, H, C1 and C2, and in 57% at B. Median savings 13 to 36%. **So a site like the used ones would most likely pass, and a failure would mean something.** The earlier statement in G20 that 12 drives can only give "undecided" holds for the G20 design and not for this one. Marks unchanged. The opening path was dry-run on scenario 5.
