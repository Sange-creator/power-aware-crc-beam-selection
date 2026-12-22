# Review 3 stress tests: protocol (written before code, 2026-12-22)

**Status: EXPLORATORY.** These tests check objections a strict reviewer would raise. They do not confirm anything. Every scheme below is fixed now and all of them are reported.

**Data:** MEASURED dev scenarios 1, 2, 3, 4, 7. The model-free schemes of part A are also run on College Ave (32–34), which E4 already used. That use is **post hoc and descriptive**: nothing is tuned there and nothing is selected from it. Scenarios 5, 6, 8 and 9 are not loaded.

Miss = served beam more than 1 dB below the best of 64, raw power, as in E1. Every beam read is counted once.

## A. Model-free baselines that were never run

| Name | Rule |
|---|---|
| BIN | Read every 8th beam (8). Then read best ± 4, best ± 2, best ± 1, moving to the best beam after each step. At most 14 readings, no training, no calibration |
| BIN-CLIMB | BIN, then keep reading the neighbours of the best beam until neither is better |
| C5, C6 | Every 5th beam ± 2 (about 17), every 6th beam ± 3 (about 17) |
| C4, C8 | As in E1 |
| TRACK1 | Within a drive: C4 on the first sample; afterwards read the last served beam ± 1 (3 readings). If the served power drops more than 3 dB below the previous sample, run C4 on that sample too |
| TRACK2 | Same with ± 2 (5 readings) |

**What would hurt us:** BIN or BIN-CLIMB at ≤ 15 readings with a miss at or below P's. Then the readings saving needs neither the network nor calibration. TRACK at a few readings with low miss would mean that treating each sample as a separate request makes the problem artificially hard.

## B. Is the network, its pretraining or its tuning needed? (dev, arm R, 200 splits, fixed top 8)

- BASE: pretrained on the other towers, last layer tuned on 6 sweeps (= F8).
- NO-FT: pretrained only.
- FT55: tuned on all 55 local sweeps, no calibration.
- LOCAL55: same network trained from scratch on the 55 local sweeps only.
- KNN55: rank beams by the mean normalised power profile of the 5 nearest of the 55 local sweeps, in Set-B dB space.

## C. Is the measurement sound?

- Number of beams within 1 dB and 3 dB of the peak, by peak power. If the peak gets wider at high power, the receiver may be compressing.
- Repeat noise: spread of the dB change of far-from-peak beams between consecutive samples.
- How often last sample's best beam is still within 1 dB.

## D. Arithmetic checks on reported claims

- Break-even number of requests against C4 when **all 55** local sweeps are counted. E2 and E4 counted only the 49 calibration sweeps.
- Which confirmatory hypotheses imply each other.
