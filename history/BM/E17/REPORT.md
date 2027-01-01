# E17 report: the floor comparison is robust to the matching radius, not to the target or tolerance

MEASURED, 11 scenarios used before, post hoc. Rules: [PROTOCOL.md](PROTOCOL.md). Output: `e17.txt`, `results.csv`. 28 s.

Scenarios (of 11) where the list is below the floor for named-beam lists, whole 95% interval:

| Setting | P-named (lead) | P-skip1 | N-APS (named beam) | N-APS length / P-named length, median (range) |
|---|---|---|---|---|
| Base: 10% miss, 1 dB, r = 0.25 m | 8 | 9 | 0 | 3.1 (2.0-4.7) |
| r = 0.1 m | 8 | 8 | 0 | 3.0 (2.0-4.7) |
| r = 0.5 m | 8 | 9 | 0 | 3.1 (2.0-4.7) |
| 5% miss | **4** | 4 | 0 | 2.8 (2.1-9.1) |
| 20% miss | 11 | 11 | 0 | 3.0 (2.4-5.3) |
| 0.5 dB | **4** | 3 | 0 | 2.1 (1.5-4.6) |
| 2 dB | 10 | 11 | 0 | 4.3 (2.8-7.5) |

- **Radius:** robust by the fixed rule (at least 6 of 11 at both radii).
- **Target and tolerance:** under 6 at 5% and at 0.5 dB, so the letter names both.
- **Code check:** the base setting reproduces E16. A separate plain-loop program (`recheck.py`) gives the same sizes, coverage and ratios for scenario 7.
- **Limits:** one setting changed at a time, frozen neighbour settings, no unseen data.
