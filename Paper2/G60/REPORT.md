# G60 · Whole-profile coverage does not shorten the one-round list

**SIMULATED. 2026-12-29. Gate failed, proposal stopped.** Protocol and code were committed before the run (100 s, four workers). No measured site was opened.

| One round, five held-out cities | Cost at 14 | Readings | Misses |
|---|---|---|---|
| **G55 trees, own length (rival)** | **19.88** | 5.88 | 9.4% |
| G55 trees, common length | 20.37 | 6.37 | 9.2% |
| M: profiles from the context sweeps | 25.61 | 11.61 | 10.9% |
| H: same, weights pulled towards the trees | 23.37 | 9.37 | 8.9% |
| HT: order of H, length from the trees | 24.07 | 10.07 | 9.1% |

The gate asked for 5% less than the trees. The candidate chosen by the protocol costs 21% more. Even the best setting picked with hindsight costs 22.8 to 23.4.

**Reading.** 25 sweeps moved by direction do not hold enough different outcomes. HT keeps the trees' length model and still loses, so the order itself is worse. This is an interpretation; the cause was not tested separately.

**Limits.** This is the simple first version named in `docs/METHOD_STRATEGY.md`, with random shifts and dB noise in place of a residual distribution learned from source towers. A trained generator of profiles was not tried. The towers were used before for tuning, and the trees' own settings were chosen on them. The trees also saw measured sites A, B and E.

Files: `summary.txt`, `results.npz`. Run: `python3 Paper2/G60/g60.py`.
