# G5 report: training with position errors repairs most of the GPS weakness (SIMULATED, development cities)

Rule: [PROTOCOL.md](PROTOCOL.md). Outputs: `dev_exact.txt`, `dev_gps3.txt`, `dev_gps10.txt`. 2026-12-23. Average readings over 6 and 25 local sweeps, four dev cities, 20 splits per tower.

| Position error | Hybrid (untrained) | Ray2 (G4) | **Ray2-gps** | Ray2-gps against Hybrid |
|---|---|---|---|---|
| none | 33.0 | 28.6 | 28.7 | 13.0% fewer |
| 3 m | 33.8 | 31.2 | **29.6** | 12.4% fewer |
| 10 m | 36.3 | 35.0 | 33.5 | 7.9% fewer |

**Adopted.** At 3 m: 12.4% fewer than Hybrid (10% needed). With exact positions: 0.5% worse than Ray2 (3% allowed).

Limits: dev cities only, and they were used to design Ray2. The 10% margin is over the average of 6 and 25 sweeps, not each city: some single cells gain little (Denver at 6 sweeps and 3 m: 35.8 against 36.4). No interval was computed. Errors are Gaussian and independent; real GPS errors drift and are correlated. This is not a gate and supports no claim about new cities. Training took about 4 minutes per copy.
