# Draft 4 review · 29 December 2026

Three independent AI reviewers read the same draft, then rescored it twice using their original criteria. These are internal assessments. Each role evaluated a different publication question, so a combined score would be misleading.

| Reviewer | Before | After G49 and G50 | After corrections | Final assessment |
|---|---:|---:|---:|---|
| IEEE TWC editor perspective | 5.9 | 7.1 | 7.4 | Major revision before TWC submission |
| Statistician | 6.6 | 8.4 | 8.8 | Statistically ready as an exploratory study |
| Beam-management engineer | 6.5 | 8.2 | 8.5 | Technically ready for author review as an exploratory benchmark |

## What changed

- **Attribution.** [G50](../../Paper2/G50/REPORT.md) compares the same trained network with and without updates to beam order. Mean readings fell at all three development sites. First-round success flags matched and stop scores agreed within numerical tolerance. The check did not compare beam indices. A separately trained static policy could perform better.
- **Recorded order.** The paper separates the 10% target from a 12% tolerance and reports paired intervals across sites. [G49](../../Paper2/G49/REPORT.md) examines consecutive drives. At Site 2, the renewed network averaged 11.7% misses and reached 25.7% in one ten-drive window.
- **Second review.** The reviewers identified unequal position draw counts. With the fixed search restricted to the first four draws at Site 5, the highest window rate fell from 12.6% to 10.25%. The revised paper reports both. It also distinguishes test-selected benchmark prices from policies covered by the guarantee.
- **Mathematics and engineering.** The paper now gives the certified fallback repetition rule, explains the upper-bound loss under shift, and uses the same zero floor on remaining airtime as the implementation. The one-beam network has the lowest mean reading cost at zero waiting cost. The computing budget and the 1.06 ms measured median preclude a speed claim for this implementation.

## Final rubric breakdown

Each component is scored out of two, in the order shown.

| Role | Criteria | Before | First revision | Final |
|---|---|---|---|---|
| Editor | Novelty, correctness, validation, practical significance, clarity and reproducibility | 1.25 / 1.50 / 1.00 / 0.90 / 1.25 | 1.35 / 1.75 / 1.45 / 1.05 / 1.50 | 1.35 / 1.85 / 1.55 / 1.05 / 1.60 |
| Statistics | Theory, design, uncertainty, claim calibration, auditability | 1.70 / 1.40 / 0.90 / 1.30 / 1.30 | 1.95 / 1.65 / 1.45 / 1.75 / 1.60 | 1.95 / 1.65 / 1.60 / 1.85 / 1.75 |
| Engineering | Implementation, realism, fairness, evidence, clarity | 1.10 / 1.20 / 1.20 / 1.30 / 1.70 | 1.80 / 1.60 / 1.60 / 1.40 / 1.80 | 1.90 / 1.60 / 1.60 / 1.50 / 1.90 |

## Remaining decisions

The strongest evidence still missing for TWC is fresh measured validation, a separately optimized one-round comparator and end-to-end hardware timing. No unused measured site remains in this project. The [paper](main.pdf) retains author confirmation marks. Before release, complete the [checklist](submission/CHECKLIST.md), including companion manuscript status and public availability of the new analyses.
