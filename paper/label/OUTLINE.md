# Letter outline, version 2 (2026-12-23, after E12-E16)

Status: **drafted** in `main.tex` (2026-12-23); this outline is kept as history. Candidate venue: IEEE WCL (format to be checked). Project title stays with the wider work; the owner decides.

**Working title:** Do Not Ask for the Best Beam: A Measured Floor on Beam-List Size for Oversampled Codebooks

**Message:** With narrow, closely spaced beams, repeated passes disagree on the best beam. So any list that must contain it has a minimum average length, whatever the model. Lists that accept a beam within 1 dB go below that minimum in most measured scenarios, at 0.1-0.5 dB cost.

## What we claim
1. A floor on the average size of any position-based list that contains the named beam with probability 1-a, (1-a)^2/R2, estimated from pairs of passes, without a model.
2. Its measurement on 11 scenarios, frozen repeat on 6, and its dependence on beam spacing.
3. With 64 beams, power-aware lists fall below the floor in 9 of 11 (post hoc); with 16, only in 4 of 11.
4. The floor is tighter than a Fano-type entropy floor in 33 of 33 simulated cases, and needs only pairs of passes.

## What we credit to others
- Ceiling on top-1 from two samples at one place: Cover and Hart, 1967.
- Entropy bounds on conformal set size: arXiv 2405.02140.
- Beam sets with a near-optimal guarantee: SCAN-BEST 2503.13801; Shafiei et al. 2612.30613; AL-Fadhli et al. (in preparation, public code).
- Power-based metrics: Vuckovic et al., MILCOM 2024.

## Figures
1. Main: list length per scenario. Floor with interval, N-LAC, N-APS, P-named, P-skip1.
2. Floor and ceiling against number of beams (E12).
3. Table: stopped cars, agreement against dB lost (E11, E14).

## Must be said
- Overlap drives much of it: ceiling 0.42-0.64 with 64 beams, 0.65-0.89 with 16; the floor falls to 1.0-1.9. Commercial wide beams: two beams within 1 dB in only 11-23% of reports (E13).
- Position-only, GPS error included, one dataset, scenarios used before.
- Our own covering method failed its frozen test (E16).
- Hashir et al. (IEEE Access 2025) report higher scores with beam powers as input (E15).

## Gaps
1. Second dataset with repeated sweeps (email waiting for the owner).
2. Read SCAN-BEST in full; citation search on 2205.09054; check for any earlier size floor.
3. ~~Pair floor against entropy floor~~ Done (E16b): tighter in 33 of 33 simulated cases, median 77% against 58% of the true size. Still to do: the exact bounds of 2405.02140.
4. ~~16 beams~~ Done, **failed** (E16b): below the floor in 4 of 11. The message is limited to closely spaced beams.

## Stop rules
- An earlier paper has this floor for beams: stop, or change the message to what it lacks.
- Gap 4 failed: the title and message now carry the limit.
