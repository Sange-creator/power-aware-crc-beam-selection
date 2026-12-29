# G62: one frozen test on scenario 41 (MEASURED)

2026-12-30. [Protocol](PROTOCOL.md), code and hashes were pushed before any power was read. Result: [main.txt](main.txt).

**The primary mark is met.** On recordings that no method of ours had seen, the network with the threshold copied from simulation at the 2% level missed 3.9% of requests, with 6.8 of 64 readings and no calibration sweeps. The 5% level **failed**.

| Mark | Result |
|---|---|
| Primary: copied 2%, at most 10% misses | **met**: 3.9% [3.3, 4.5]; training runs 3.1, 4.0, 4.6 |
| Second: copied 5%, at most 10% | **failed**: 11.8% [10.5, 13.2] |
| Third: copied 2% not above 19 local passes | met: 3.9 against 12.0% |

| First sweeps kept, 23 later passes | Misses (%) | Readings | Rounds |
|---|---|---|---|
| Network, copied 10% | 18.8 | 4.3 | 1.1 |
| Network, copied 5% | 11.8 | 5.0 | 1.3 |
| **Network, copied 2%** | **3.9** | **6.8** | 1.7 |
| Network, 19 local passes | 12.0 | 5.2 | 1.3 |
| GP-EI, copied 2% | 8.6 | 8.7 | 2.2 |
| GP-EI, copied 1% | 5.8 | 10.1 | 2.5 |
| GP-EI, 19 local passes | 10.7 | 11.2 | 2.7 |

Intervals redraw passes. The passes come from three runs of one afternoon, so the true uncertainty is larger.

## Side checks
- **Beam numbers run the other way** (correlation of beam and direction +0.99; the frozen slope is negative). The frozen method was told mirrored directions and still met the primary mark. With the sign turned ([flip.txt](flip.txt)), known from the 25 context sweeps alone: copied 2% misses 1.4% with 5.8 readings, copied 5% 3.7% with 4.6, local 6.7% with 4.4. This was planned but is not the frozen result.
- The same mistake is in all earlier results at Site 6 (E42).
- The lag rule of G22 asks for no repair ([lag.txt](lag.txt)).

## What it does and does not show
It supports the margin on fresh recordings, at a new tower position with new passes. It is **not a new place**: 47 m from the tower of Site 1, same street, same type of radio. The level that works (2%) is stricter than the one a simulation-only rule picked (5%), so how much margin a new site needs is still open. No guarantee, no speed gain.

## Notes
The first GP-EI call stopped before any score, because its worker processes did not know the new site. [one.py](one.py) starts them so that they do; the frozen files are unchanged. Rehearsal on used Site 1 gave the numbers of G61 ([rehearsal.txt](rehearsal.txt)). Run time about 2 minutes. Scenario 41 is now used up.
