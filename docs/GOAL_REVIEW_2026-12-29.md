# Review against the main goal, 2026-12-29

**Goal, in the owner's words:** a model trained on many cities that finds good beams in an unseen city with few local sweeps, under conformal risk control. Every paper decision is judged against this.

**Verdict: the goal stands and is partly reached, in simulation. The paper is not ready. The proposal to turn it into a paper about "stale calibration" is withdrawn: it was drift.** The time-order failure stays in the paper as a stated limit (D103).

## Scoreboard
| Part of the goal | State | Evidence |
|---|---|---|
| Unseen city | **Reached in simulation** (four Nepal cities), one simulator, four cities, one country | [G31](../Paper2/G31/REPORT.md), passed all its marks, against our own BeamCount only |
| Better than the strongest rival | **Partly.** GP-EI came later. Nepal, 1 beam per round: 21% fewer readings without noise, 17% at 0.5 dB, no clear difference at 1 dB. With 4 per round the network **loses** by 24% and 23% there (independent picks; joint picks never run there) | [G39](../Paper2/G39/REPORT.md) |
| Real sites in an **unseen** city | **No** (found after this review): simulated Tempe was a training city, and most measured sites are in Tempe. New towers, not a new city | [E36](ERRATA.md) |
| Trained on **many** cities | **Not tested for this model.** We train on 24 cities and never asked whether 3 would do as well. An older model gained from 3 to 15 cities (18.1 to 15.2 readings, G4); 13 more at 3.5 GHz did not help it (G6) | [G4](../Paper2/G4/REPORT.md), [G6](../Paper2/G6/REPORT.md) |
| **Few** local sweeps | **Weak.** The main numbers use 44. With 21 the measured lead over the best rival is 23%; with 12 or 22 (3 of them for context) there is no clear lead | [G40](../Paper2/G40/REPORT.md) |
| Miss target | Kept if drives are mixed at random; **not** in recorded order (2 of 6 sites, 4 with renewal) | [G43](../Paper2/G43/REPORT.md), [G44](../Paper2/G44/REPORT.md) |
| Real streets | 18% fewer readings than GP-EI at 6 of 6 sites, all used before, sites 1, 4 and 5 are close together | [G39](../Paper2/G39/REPORT.md) |

## 5G or 6G?
**A 5G problem (mmWave, 5G-Advanced) that remains relevant for 6G. Do not sell it as a 6G paper.**
- Our simulations are at 28 GHz, inside 5G band n257 (26.5 to 29.5 GHz). The measurements are at 60 GHz, inside the range of 5G band n263 (57 to 71 GHz), but they are not a 5G signal. [Band table](https://www.wikipedia.org/wiki/Sub-6) (secondary source).
- 64 beams match the 5G limit of 64 broadcast beams in this range. 256 beams go beyond that; they stand for finer beams.
- "DeepSense 6G" is the name of the data set, not proof of a 6G system.
- 6G is being studied in Release 20; first specifications are expected in Release 21 ([overview](https://arxiv.org/pdf/2506.11828)). Bands near 7 GHz are a leading candidate ([3GPP article](https://www.3gpp.org/technologies/ran4-6g-article)). We have no result there.
- Safe sentence: "beam search for 5G mmWave base stations, and for later systems with narrow beams". Release 19 already covers learned beam management, so the topic is timely ([overview](https://arxiv.org/html/2512.03728v3)).

## Three reviewers
**Learning reviewer: weak reject.** The structure of the network does not matter (our own [G38](../Paper2/G38/REPORT.md)). The gain comes from varied training signals. "Many cities" is claimed without a curve. The strongest rival was never faced on fresh cities with the current picks.
**Wireless reviewer: major revision.** Counting readings is not counting time. With four beams per round a feedback report may cost more than the readings saved. Say clearly that this fits a station that judges its own receive beams. One radio type.
**Statistics reviewer: major revision.** Standard conformal risk control, correctly used. The title suggests a guarantee under shift, and there is none. Six used sites, at most four separate places.

## What must be done, in this order
1. **City-count test (no download, no locked city).** Train the 64-beam search again on 3 and 8 of the 24 cities, three runs each with different random choices of cities, same steps. Test on the six used measured sites and the simulated development cities. If fewer cities do as well, "many cities" leaves the claim. About 80 minutes of training. Exploratory.
2. **Lead with few sweeps:** 21 sweeps (12 + 9), not 44, as a main row. The numbers exist (G40); that split was seen after the results and must be labelled so.
3. **Change the title and claim** so they do not promise a guarantee under shift. Owner decides.
4. **Fresh test.** The locked simulated cities have no maps or data on disk, and the owner has ruled out more city downloads. So there is no fresh test, simulated or measured. This caps the venue: a good journal is realistic, a top venue is not, until fresh data exist.

## Not to be done
A new paper topic, new search rules, more rivals beyond those a reviewer will name, or more time-order variants.
