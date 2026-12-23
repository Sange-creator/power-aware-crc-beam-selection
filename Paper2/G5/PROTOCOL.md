# G5 protocol: does training with position errors repair Ray2? (SIMULATED, development only)

Written 2026-12-23 before training. G4 showed that a 3 m GPS error removes Ray2's advantage over the untrained Hybrid rule. Ray2 never saw position errors in training.

- **Change:** each time a training tower is drawn, its positions are either exact, or carry a Gaussian error of 2 m or 5 m per axis (one third each), for users and local sweeps alike. True powers unchanged. One fixed draw of errors per tower and level. Everything else is the frozen G4 recipe (three seeds, 2000 steps, averaged).
- **Data:** train on the 11 G4 training cities, compare on the 4 dev cities. San Francisco, Columbus and all locked cities are not used.
- **Compared:** Hybrid, Lookup, Ray2 (G4, 11 cities), Ray2-gps. Test inputs: exact, 3 m, 10 m. 20 splits per tower, 0, 6 and 25 sweeps.
- **Adopt Ray2-gps if**, averaged over 6 and 25 sweeps on the dev cities: at 3 m it needs at least 10% fewer readings than Hybrid **and** with exact positions it is at most 3% worse than Ray2. Otherwise the repair has failed and is reported so.
- One round. The dev cities were used to design Ray2, so numbers are optimistic. This is no substitute for a new gate.
