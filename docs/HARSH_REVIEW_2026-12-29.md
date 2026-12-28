# Hostile review of our own two papers, 2026-12-29

**Verdict: REJECT the unseen-city paper as it stood yesterday. Do not submit either paper yet.**

## Fatal
1. **We left out a failure we should have expected.** Our journal paper shows that its method misses its target in recorded order. The unseen-city draft had no such test. Run now ([G43](../Paper2/G43/REPORT.md)): target kept at 2 of 6 sites, 25% misses at the worst. The promise "19 local users repair the threshold" is true only for randomly mixed drives.
2. **The title claims the opposite of what holds.** "Conformal risk control under deployment shift" reads as a guarantee under shift. The theorem needs new users to resemble the calibration users. It is standard conformal risk control.
3. **The gain may be worthless in time.** The network wins only if a feedback round costs less than about 5 readings. 3GPP drafts list 14 to 56 symbols for a beam report at 120 kHz. It can pay only where the station judges its own receive beams without a report.

## Serious
4. **The unseen-city model does not clearly win.** SIMULATED, 1 dB noise: a tie with a Bayesian search at best, about a quarter worse in Nepal with 4 beams per round.
5. **The absolute gain is small:** 1.1 readings of 64 against GP-EI, about 1.5 against the list at equal misses, after 2,816 readings spent on the site.
6. **Six sites are not six places** (three on one street), one radio type, all used in dozens of earlier experiments.
7. **Two papers, one dataset, same rival.** The "best list" here is a relative of the method the OJ-COMS paper sells. Paper 2 beats paper 1 before paper 1 is out. Reviewers may call it splitting one study.
8. **Closest learned method not run** (2612.12723).
9. **1 dB may mean 2 dB** at three sites (recording scale). Disclosed, never tested.
10. **Authorship.** The AI-use statement says the tools did nearly all hands-on work. The papers are not ready until both authors can explain and defend each claim. Sulav Kandel's contribution is not recorded anywhere.

## Faults in how the work was run
- Scenario 41 was called a new tower from one printed coordinate, although it carries the street name of used sites.
- The closeness of the sites was known from the Week 8 audit and not stated in either paper until today.
- Statements were being polished while the test in point 1 was missing.

## What stands
The code reproduces. A copied threshold fails; that is solid. On mixed drives the network reads fewer beams than every rival at 6 of 6 sites, also at equal misses. Varied training signals matter for real sites.

## Recommendation
**Withdrawn the same day (D104): see the [review against the goal](GOAL_REVIEW_2026-12-29.md).** The findings above stand; the change of topic below does not.

**Update after [G44](../Paper2/G44/REPORT.md):** renewal lifts the network only to 4 of 6 sites (5 required). So: a study of stale calibration, not a method paper for the network.

One paper, not two: **"calibration goes stale"** as the honest main result, measured, for the list, the Bayesian search and the network, with renewed sweeps as the proposed repair. First test whether renewal repairs the network and GP-EI. If it does not, there is no method paper, only a study of failures.
