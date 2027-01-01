# Strict review of the project, 2026-12-27

Written as a hostile but fair referee. Checked in the code and by rerunning, not taken from the reports. Scope: the lead method (G28 to G32) line by line; older weeks and the measured journal paper from their reports and errata only. Venue judgements are opinions.

## 1. Verdict

| Paper | Today | What decides it |
|---|---|---|
| **Unseen-city network** (main goal), IEEE TWC or TCCN | **Not yet. I would vote reject and resubmit.** | Nothing measured, no published active-search rival, no ablation |
| The same, ICC or Globecom | Realistic after the ablations and one published rival | |
| The same, NeurIPS or ICML | **No** | Learning to query and stop in context (ICPE) and calibrating a whole policy (BCEA) are published |
| Measured paper, IEEE OJ-COMS | Close; major revision likely | One fresh site with 12 drives; two drafts must be merged; owner items open |

**The main claim held up.** I tried to break it with a cheaper fallback, noisy inputs and wrong noise. It got stronger (section 2).

## 2. New finding of this review ([STRESS_G30](../Paper2/STRESS_G30/REPORT.md), SIMULATED, exploratory)
About two thirds of the readings at 1 dB were not search but an over-careful fallback. Letting the fallback fail, and charging its failures to the same 10% budget during calibration, gives in the four Nepal cities at 1 dB, 4 per round:

| | Network | Best rival | Saving | Misses |
|---|---|---|---|---|
| Rule of G31 (the one-time test) | 95 | 151 | 37% [26, 47] | 8.8% |
| **Calibrated fallback** | **37** | **68** | **45% [41, 49]** | 8.7% |

The three training runs now agree (44% to 47%, before 27% to 45%). The rule needs no noise size except in its rare last resort. This is the best candidate for a method contribution. It is a new use of a known principle, not a new principle.

## 3. Problems, most serious first

### Would sink the paper
1. **Nothing measured for the network.** Earlier sequential networks lost their small gain on measured sites once noise was added (BM/E9). G33 (64 beams, in progress in another session) addresses this. Until then every title, abstract and table must say "simulated".
2. **Calibration labels are taken as true.** New here: with labels from one noisy scan at 1 dB the threshold becomes so strict that 62% of users fall back and the saving is **zero**. Trusted labels at 1 dB cost about 1,100 readings each, about 21,000 per tower, and no result so far counts them. With them and the 25 local sweeps the saving at 1,000 requests per tower is about 32%, not 45%.
3. **All strong rivals are home-made.** BeamCount is good, but a referee will ask for published ones: noisy posterior matching (1812.07722), best-arm identification for beams (2307.05023, found in this review), and the active-sensing transformer (Zhang et al. 2025).
4. **No ablation of the final network.** The network got noise in training, the noise size as input and a served-beam output all at once. Nobody can say which one matters.

### Would cost a major revision
5. **The noise is artificial.** Equal Gaussian error in dB on strong and weak beams. With receiver-type noise the saving falls to 28% to 30%.
6. **Unreachable users are removed.** Users more than 25 dB below the tower's median peak are dropped before anything runs (about 12% in G4). A real network does not know this in advance. Report outage separately.
7. **The four Nepal cities had been opened by older methods**, and they are one country and one simulator. Correctly stated in G31; must be in the abstract.
8. **Few independent units.** Five and four cities. Give each city's number and a t-interval, not only a bootstrap.
9. **The promise is an average** over calibration draws. A single tower with an unlucky draw can miss more than 10%.
10. **Time is not modelled** for this network: feedback delay, moving users during a scan of 320 readings.

### Code and process faults found
| Fault | Effect | Status |
|---|---|---|
| The main result could **not** be rerun from GitHub: weights, fitted rivals, city files and `historical_score.py` were missing, and the frozen hashes of `data.py` and `kstop.py` belonged to edits not committed | An outside check of G31 would fail | Pack and check script made: [reviewer/unseen](../history/reviewer/unseen/README.md). From a fresh clone plus the pack: PASS. Small files committed 2026-12-27. **The pack with the city files still needs a public home** |
| `requirements.txt` lacked scipy and scikit-learn | Clean install fails | Fixed |
| Training is not repeatable from its seed on the Apple GPU | Weights differ after 100 steps | Documented; publish the weights |
| `G30/run.py` silently loads an unfinished `.part` file if the final weights are missing | A half-trained network could be scored without notice | Not changed (frozen file); fix in the next version |
| Two sessions wrote into the same folder; the frozen protocol of G31 was overwritten for about a minute by this review and entered commit 3369d75 | Restored in fdb9d3d, all hashes check | One folder per session; check it is free first |
| The rival's and the network's stopping data come from searches with one reading per round, but the main setting uses four | Neither is trained for the main setting | Same for both, so no bias found; fix in the next training |

**Checked and found right:** no leak of unread beams (rerun, exactly zero); 9 unit tests pass; G30 scores reproduce to the byte; replayed searches are identical; the proof with random rank adds up to 10%; training, development and Nepal cities do not overlap; local, calibration and test users never share a 10 m tile.

## 4. How the model should be trained next
Evidence from the logs: the ranking and stopping losses stop improving at about 3,000 of 14,000 steps in the two runs read. **Longer training of the same network is unlikely to help.** What to change, in order:

1. **Fix the evaluation first:** calibrated fallback, labels with their cost. Otherwise training is steered by the wrong number.
2. **Ablations, one change at a time:** no noise in training; no noise size; strongest reading served; blind to readings. Same steps and seeds.
3. **Train on what is used:** four beams per round, chosen as a set, not the top four one by one.
4. **Noise like a receiver's**, mixed with the present kind. Noise in the local sweeps is not urgent: it cost nothing in the test.
5. **Separate validation cities.** The five development cities have now steered many choices. Take three training cities for validation and leave the development cities alone.
6. **At least five seeds, all reported,** and a curve of saving against number of training cities (5, 10, 15, 25). That curve is the evidence for "learns across cities".
7. **Record for every run:** commit, data hashes, seed, settings, log, weights hash.

## 5. The shortest way to a strong paper
1. Measured test of the same design on the used DeepSense sites (G33), labelled exploratory.
2. Two published rivals and the ablations on development cities.
3. Calibrated fallback written as a theorem, with a literature check on calibrated deferral.
4. Freeze everything, then one run in a **locked** city never opened by any method. Needs the owner's approval.
5. Title and message stay with the goal: a miss-rate guarantee under deployment shift. The network carries over, the threshold must be calibrated locally, and the fallback must be calibrated with it.

**Stop rules.** A published rival within 10%: the claim becomes the calibration, not the network. No gain on measured sites: a simulation paper for a conference or OJ-COMS, and say so.
