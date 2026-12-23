# E15 protocol: can a published 82-90% top-1 be reconciled with our ceiling?

Written 2026-12-23 before the code. MEASURED, dev scenarios 1, 2, 3, 4, 7 only. Exploratory.

**Threat.** Hashir, Memoona, Kim (IEEE Access 2025, 10.1109/ACCESS.2025.3626953), Table 3, report 82.6-90.3% top-1 with 64 beams. Our ceiling for position-only models is 42-64%. The paper calls the model GPS-based, but section III-D gives an input of size 2 + N per time step, i.e. GPS plus the received power of the N beams. It does not say whether the last step's power (which defines the label) is included, or whether overlapping windows were split at random.

**Test.** One small recurrent network (GRU, 128 units), windows of 20 steps within a drive, label = best beam at the last step. Not a copy of their model. Inputs:
- G: GPS only
- PAST: GPS plus beam powers of all earlier steps, last step's powers set to zero
- NOW: GPS plus beam powers including the last step

Splits, 60/20/20: random windows, and whole drives.

**Predictions**
- T1: G with whole drives is below the upper end of the E11 ceiling in 5 of 5. If not, the ceiling does not hold for GPS sequences and E11 must say so.
- T2: G with random windows stays below 0.75 in 5 of 5. If it reaches 0.80, split leakage alone could explain the published values.
- T3: NOW is higher than G by at least 0.10 in 5 of 5 (random windows).

The ceiling formally covers one recorded position, not a sequence; T1 is therefore a real test. Whatever comes out, we can only say what could explain the published numbers, not what the authors did.
