# G62: one frozen test on DeepSense scenario 41 (MEASURED)

Written 2026-12-30, **before any beam power of scenario 41 was read**, apart from the first rows of drive 1 (shown on the public page; drive 1 is left out). The owner approved the single run.

**Question.** G61 found on used recordings that the stopping threshold works when it is copied from simulation with a margin. Does the margin hold on recordings that no method of ours has seen?

**What it can show.** The recordings are fresh. The place is not: the tower (33.419922, -111.929158, from `resources.zip`) is 47 m from the tower of Site 1, 68 m from Site 5 and 85 m from Site 4, on the same street. The passes come from 3 runs of one afternoon and are not independent drives. A pass or a fail is weak evidence, and the paper will say so.

## Data, fixed from positions only
- Runs 2, 3, 4. Rows that repeat an earlier power file are dropped.
- Array: the one that faces the road (east). The page is not consistent about its number. It is the array with the highest median best power over rows within 15 degrees of east in the first six passes.
- Users: rows within 60 degrees of east, 19 to 59 m from the tower. One **pass** is one unbroken stretch of such rows. There are 48 passes (20, 14, 14).
- A power that is not positive is set to the smallest positive power of that array in the first six passes.
- Pairing of positions and powers as published.

## Test
The design of the recorded-order test (G44, G61), with passes in place of drives and the same code: the first 6 passes give 25 context sweeps, the next 19 give one calibration sweep each, and up to 10 rows of each of the last 23 passes are tested. 10 draws, 3 training runs, first sweeps not renewed. Weights, picking rule, prices, thresholds and the slope of beam number against direction are those of G61. Nothing is tuned.

## Marks
- **Primary.** The network with the threshold copied at 2% misses at most 10% of requests (mean over passes).
- **Second.** The same at 5%, the level chosen in simulation.
- **Third.** The network copied at 2% misses no more than the network with 19 local passes.

Reported without marks: 10 and 1%, GP-EI, readings, rounds, a 95% interval from redrawing passes, single runs, all 42 later passes for the copied thresholds, one new sweep per pass, and the result by run.

## Side checks, after the marks
- The sign of the slope. At College Ave (Site 6) beam numbers run the other way, and the frozen method uses the wrong sign there. If the 25 context sweeps show the other sign here, the test is repeated with the sign turned. The marks stay with the frozen version.
- The lag audit of G22. If its rule finds a shift, the repaired result is given as well.

## Afterwards
Every outcome goes into the paper, including the abstract if the primary mark fails. Scenario 41 is then used up.
