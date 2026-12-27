# E3 report: simulation rebuild, and BM-Case1 conformal top-K across 51 simulated towers

**Date:** 2026-12-22.
**Protocol:** [PROTOCOL.md](PROTOCOL.md), committed before code (c53dc3d).
**Data:** **SIMULATED** (DeepMIMO v4, 28 GHz), 17 cities × 3 towers. Nothing here is pooled with measured data.

**Files:**
- [e3_build.py](e3_build.py) and [e3.py](e3.py): code.
- [summary.txt](summary.txt), [results.csv.gz](results.csv.gz) and [towers.csv](towers.csv): results.
- [build_towers.csv](build_towers.csv): per-tower rebuild details.
- [REVIEW.md](REVIEW.md): adversarial check.
  - Beam powers rebuilt independently for 240 users from raw paths.
  - 30 pipeline numbers reproduced exactly.
  - No code bug found.

**Runtime:** build 46 s; run 15.7 min. Peak memory < 1 GB.

## What was run

The simulation was rebuilt with the four audit fixes:
- a real 16-element, 64-beam codebook;
- a better rule for which way each tower faces;
- a per-tower noise floor;
- users with no coverage dropped as outage.

The frozen E1 method was then run at every tower: read every 8th beam, let the network rank the rest, and use conformal K at α = 2%. The network was pretrained on the other 16 cities. Comparisons:
- coarse search (C4, C8);
- fixed top-8;
- a **borrowed** K pooled from the other cities.

There were 200 random splits per tower. A floor sweep and the old pipeline were run as descriptive extras.

## Results (primary setting; means over 51 towers)

| Method | Miss | Readings |
|---|---|---|
| Local conformal (E1 method) | 0.015 (every tower in 0.010–0.020) | 18.0 |
| Borrowed K (other cities) | 0.018 (towers 0.000–0.095) | 17.3 |
| Fixed top-8 | 0.025 | 16 |
| C4 coarse | 0.008 | 20 |
| C8 coarse | 0.077 | 16 |

## Pre-registered verdicts (the checker agrees with all of them)

| ID | Verdict | Plain meaning |
|---|---|---|
| H1 fidelity gate | PASS, at the edge only | The rule passes (2 beams within 1 dB, lower bound 2). But the checker found that our floor reference sits about 35 dB too low (M1). Simulated users have a much clearer peak than the real data: peak/median 21 dB vs 2–7 dB measured. **Treat the simulation as a high-SNR stress test, not DeepSense-like.** |
| H2 (**K5**) | **FAIL, so K5 triggers** | The borrowed K was too loose (> 4% miss) at only 3 of 51 towers; 6 were needed. It fails the same way in all 7 settings, the old pipeline included. **All simulation-based heterogeneity claims are dropped.** |
| H3 | PASS | Local conformal holds at every tower (expected with i.i.d. users). |
| H4 | PASS | At 78% of towers it uses < 20 readings with miss within 2 points of C4. This replicates E1's trade-off. |
| H5 | PASS | At equal 16 readings, the network's ranking beats C8 at 50 of 51 towers. |

## What it means, plainly

1. **The core E1 result replicates in simulation.** A small network reading 8 beams beats coarse search at equal effort almost everywhere (50/51 towers). Conformal K holds the target at every tower, at about 18 readings vs C4's 20.
2. **The "sites differ, so borrowing fails" story no longer has simulation support.**
   - After the fixes, borrowed calibration failed badly at only a few towers (worst 9.5%).
   - The heterogeneity claim now rests only on measured data: E0, where borrowed was 0.137 at tower B and 0.048 at tower E.
3. **The rebuilt simulation is still too clean.**
   - The floor reference was mis-set. Both the protocol and the audit missed it.
   - Fine-tuning on 6 users *hurt* the frozen network: top-1 accuracy fell from 0.59 to 0.22. It was not retuned, as the protocol requires.
   - Both are limitations to report, not to fix by tuning here.

## Limits

- High-SNR simulation only; the < 3 dB bin is empty by construction.
- Users are i.i.d., so there is no drive or order shift.
- The yaw rule made two towers worse (San Francisco bs0, Indianapolis bs0).
- Development use only; the locked test cities were not loaded.

## Consequences for the paper

- **Drop:** simulation-based heterogeneity claims (K5).
- **Keep, as simulated breadth:**
  - model ordering beats coarse refinement at equal readings (50/51 towers);
  - local conformal validity per tower;
  - E1's readings/miss trade-off.
- **Any future simulation work** must re-fit the floor to the right reference, against users within 10 dB of the site's top-5% peak, in a new protocol.
