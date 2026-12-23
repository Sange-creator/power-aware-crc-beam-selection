# G12 report: the kernel method on real recordings (MEASURED, development sites, 2026-12-24)

> **Corrected 2026-12-24 ([G13](../G13/REPORT.md)).** The win at site A came from a badly tuned rival: with a first grid of every 4th beam, Point also needs 6.3 readings there. Site A is not evidence for the kernel. The tables below are the original ones.

## Outcome: win at 2 of 3 sites. "It depends on the site", no general claim
25 local sweeps and 19 calibration sweeps, one per drive; target at most 10% misses; 64 beams.

| Mean readings (misses) | Site A (1, 2) | Site B (3, 4) | Site E (7) |
|---|---|---|---|
| **Kernel** | **6.3** (5.3%) | **10.8** (7.6%) | **6.3** (7.1%) |
| Point, calibrated: the rival at all three | 9.2 (5.8%) | 11.6 (9.0%) | 7.5 (8.2%) |
| Lookup, calibrated | 10.3 (7.3%) | 11.8 (7.9%) | 8.0 (8.4%) |
| Model-free, calibrated | 15.0 (6.6%) | 14.9 (6.9%) | 11.8 (3.9%) |
| Simple search picked at the other sites, no sweeps | 11.0 (10.1%) | 12.0 (7.5%) | 12.0 (3.2%) |
| Simple search picked with hindsight | 12.0 (9.3%) | 11.0 (7.3%) | 10.0 (6.5%) |
| Kernel against the rival | **32% fewer: win** | 7% fewer: no win | **15% fewer: win** |
| Range over splits, 2.5 to 97.5% | -7 to 57% | -35 to 36% | -25 to 38% |

With 6 local sweeps the kernel wins only at A (7.0 against 9.4). At B it is slightly worse than Point (12.0 against 11.7), at E slightly better (7.3 against 7.8).

## What it means
- Better than the stated expectation ("little or no gain"). Learning from two sites plus a few local sweeps can shorten the search on measured data.
- **The gain is not dependable.** In single splits the kernel can also be worse at every site. With 18 test drives at A and E, 2 of 3 is weak evidence.
- Site B is hard for all position methods. Its GPS is known to lag (scenario 3, about 6.5 m), and direction explains the best beam poorly in scenario 3. This is a likely reason, not a tested one.
- **The sweeps cost more than they look.** 44 sweeps are 2,816 readings. Against the simple search, which needs none, they are paid back after about 600 requests at A, 2,350 at B and 490 at E.
- Misses stay at or below 10% on average. In single splits they range from 0 to 23% for the kernel: the guarantee is an average over draws of the calibration sweeps.

## Checks
The search equals a separate plain loop in 40 cases on shuffled powers. No drive has two roles in a split. Settings were tuned only on the other two sites and committed before the test.

## Limits
Three development sites used many times; choices such as the search family were made by people who know these data. One recorded sweep is both the reading and the truth. Drives of one site are not independent sites. The ranges are over overlapping splits and are not confidence intervals. The GP and Ray2 were not run here.
