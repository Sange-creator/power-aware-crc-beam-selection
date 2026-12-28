# G46: feedback rounds of the best list (MEASURED, recount)

2026-12-29. A correction found by reviewers (E37), not a new experiment: no protocol and no marks. Same splits, settings and calibration as [G37](../G37/REPORT.md); its readings and misses are reproduced exactly.

| List | Readings | Misses | Rounds |
|---|---|---|---|
| With climb to the local peak (the "best list") | 7.1 | 6.7% | **3.3**, not 1 |
| Same list without the climb | 11.0 | 7.8% | 1 |
| Search network, 4 per round (G37) | 5.2 | 8.3% | 1.3 |

The climb reads the neighbours of the strongest beam until the power stops rising. Each step needs the reading before it, so it costs feedback. The network is therefore ahead of the best list in readings and in rounds. Only a list that is truly read at once can be faster, and only when a round costs more than about 19 readings (5 to 36 by site).

Limit: the list without climb keeps the settings tuned with the climb. Run: `python3 rounds.py`, 11 seconds.
