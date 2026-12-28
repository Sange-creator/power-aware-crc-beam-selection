# G37: the measured results without the recording fault (MEASURED, exploratory)

> **Correction E37 (2026-12-29):** the kernel or best list needs 3.3 feedback rounds on average, not one. The round-cost limits against the list in this report are wrong; see [ERRATA](../../docs/ERRATA.md).

2026-12-27. [Protocol](PROTOCOL.md) pushed before any result. G33 to G36 had used scenario 3 (site B) with positions 6 samples (about 6.5 m) out of step with the beams. The fault also shifted the pointing slope used at the other sites. All six used sites were run again with the repair of G22. **These numbers replace the measured numbers of G33 to G36.**

## Outcome: all three marks met
| Mark | Result |
|---|---|
| 1. Copied threshold above 15% misses somewhere, local threshold keeps the target | **met**: network, 4 per round: 19.5% at E, 14% at B and F; with 19 local users 6.3% to 9.1% |
| 2. Network, 4 per round, joint picks: at least 10% below the list and GP-UCB | **met**: 27% [16, 37] below the stronger list, 24% [21, 30] below GP-UCB, 6 of 6 sites |
| 3. Stop per user at least 10% below one common length | **met**: 36% [31, 39] |

| Mean of six sites | As recorded | **Repaired** | Rounds (repaired) |
|---|---|---|---|
| Network, 4 per round, joint picks | 5.7 | **5.2** | 1.3 |
| GP-UCB, 4 per round | 7.3 | **6.9** | 1.7 |
| Network, 1 per round | 4.4 | **3.9** | 3.9 |
| BeamCount-64, 1 per round | 4.5 | **4.1** | 4.1 |
| GP-UCB, 1 per round | 6.2 | **5.7** | 5.7 |
| Kernel list, old settings | 7.8 | **7.1** | 1 |
| Kernel list, settings chosen again on repaired sites | | 8.0 | 1 |

- **What the fault had distorted:** the worst case of the copied threshold. For the network it was 28.4% at B (4 per round, old picks) and is now 19.5% at E. The finding stays, the size shrinks. Worst for the others: BeamCount-64 17.2%, GP-UCB 31.2% (1 per round) and 22.2% (4 per round).
- **The list:** choosing its settings again made it worse, so the paper uses the old settings, the stronger rival. This departs from the protocol, which named the new ones, and makes the result harder for us (27% instead of 35%).
- **Rounds:** the list is cheaper if a round costs more than about 6.4 readings (1.8 to 26 by site). With 1 beam per round the limit is 1.1.
- **Network against BeamCount-64, 1 per round:** 5% [-6, 15]. The failed main mark of G33 stays failed.

## Checks
- The loader gives the same arrays as `../G22/lag.py`.
- [check_lazy.py](check_lazy.py): test users are played only until all stopping rules are decided; same results as full play (site A, 100 splits, difference 0). This shortcut was added during the run, before any result was seen.
- [recheck.py](recheck.py): plain loops on 20 of the 100 splits agree with the table (5.20 and 6.91 against 5.20 and 6.86).

## Limits
All sites used before. The marks were set after the same comparison had been seen on the recorded data, so they test the repair, not the method. One tuned GP-UCB. Run time about 55 minutes.
