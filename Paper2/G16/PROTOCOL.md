# G16 protocol: fewer sweeps, drive order, reading noise (MEASURED)

Written 2026-12-24 before any of these runs. The user asked for continued work without questions ("please run, edit, review, loop"). Gaps 3 and 4 of the [journal outline](../../paper/journal/OUTLINE.md). Six used sites, exploratory; scenario 6 stays closed. Methods and settings as in G15: **Lookup** against the better of the **chosen fixed search** and **Free** at each site (hindsight, in the rival's favour), and the kernel for information.

## Arms
| Arm | What changes against G15 |
|---|---|
| **S, fewer sweeps** | Local sweeps for the order 6, 12 or 25 (always from 6 drives); calibration 9 or 19 drives; also 25 + 39 at sites with at least 15 test drives left (A, B, E, H) |
| **T, drive order** | The first 25 drives by number give the local and calibration sweeps (roles drawn at random, 100 times), all later drives are the test. Order is checked against clock times only at College Ave; elsewhere it is the number in the dataset. Scenario 1 comes before 2, 3 before 4, 8 before 9, 32 before 33 |
| **N, reading noise** | Independent Gaussian noise of 0.2 or 0.5 dB on every reading, in local, calibration and test sweeps. Calibration judges success on its own noisy sweep, as a real base station would. Test misses are judged on the recorded power. One noise draw per recorded sweep |

## Rules
In each arm, over the six sites (C is the mean of its towers):
- **Safe:** Lookup's mean miss is at most 10% + 2 SE at 5 or more sites.
- **Shorter:** Lookup needs at least 10% fewer readings than the rival at 4 or more sites, where the rival itself is within 10% + 2 SE. If no rival is within the limit at a site, Free counts.

An arm that fails either rule is printed in the paper as a limit of the claim. In arm S the smallest budget that passes both rules is reported as the cheapest one seen, not as an optimum.

**Break-even** against the rival is 64 x (all sweeps) / (readings saved per request).

**Expectation, stated:** 9 calibration sweeps stay safe but give longer lists, because the length is then the largest of nine. 6 local sweeps lose part of the gain. Arm T fails at one or more sites, since time order breaks exchangeability. 0.2 dB noise changes little; 0.5 dB raises misses above the target at some sites.

## Limits known now
In arm T the test drives are fixed, so SE over role draws understates the uncertainty. Sites A and B change scenario inside the test set.
