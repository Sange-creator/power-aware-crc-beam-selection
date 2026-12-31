# G66 · Why the automatic rule chose 5%

2026-12-31. Exploratory diagnosis of stored results. [Protocol](PROTOCOL.md) committed as ddcaec2 before analysis. [Full results](summary.txt).

**The rule checked whether each simulated tower passed on average. A real site could still have a difficult set of later drives.** The selected setting left little room for that change, and the search often stopped after just four beams when more measurements would have helped.

## SIMULATED development

G61 took the largest of 10%, 5%, 2% and 1% for which every tower averaged at most 10% misses. The 10% setting failed at the worst tower (15.91%). The 5% setting passed (8.46%), leaving 1.54 percentage points of room. The 5% label describes how the cutoff was set. It does not cap misses at a new site.

Each tower result averaged 12 simulated draws and three trained networks. At 5%, 15 of 180 draw averages exceeded 10%, reaching 14.88%. At 2%, none did and the maximum was 6.90%. Even when each network was considered separately, the worst tower average at 5% stayed below 9%. The tower averages hid variation between draws. The same tasks supplied the thresholds and the selection check, so this was an in-sample check. The draws are dependent and are not independent deployments.

## MEASURED · Six previously used sites

The corrected 5% setting missed 4.69% on mixed drives and stayed under 10% at each site. On later drives the mean rose to 9.53%. That mean hides four failures, at Sites 1, 4, 5 and 6 (12.22%, 11.08%, 11.45%, 11.18%). The two evaluations change both context and test requests. They cannot isolate the effect of elapsed time.

On the same later requests, going from 5% to 2% continued the search on 51.93% of requests and raised average readings from 5.51 to 7.91. Misses fell to 2.42%, worst site 4.18%. In this replay, continuing prevented 7.11 misses per 100 requests and introduced none. Of that improvement, 5.85 percentage points (82.3%) came from cases where the 5% search stopped after the first four beams. Every site improved. These are equal-site averages.

## MEASURED · Frozen scenario 41

The frozen 5% test missed 11.84%. Beam numbering ran in the opposite direction. In the planned side check with the sign corrected, 5% missed 3.72%. At 2% those results were 3.88% and 1.45%. The direction input therefore changed the pass/fail result on this recording. The frozen result stands. The four failures on corrected sites show that orientation alone cannot explain the wider problem.

This diagnosis explains the selection and the observed early stops. It does not identify a single physical cause of the shift or establish a reliable level for a new place. Scenario 41 covers a familiar street. Site 4 has only four later drives. No new selector was developed.

## Reproduction and handoff

From the repository root, run `python3 Paper2/G66/diagnose.py --verify` with NumPy to check the tracked aggregates. To rebuild them locally run `python3 Paper2/G66/diagnose.py --rebuild` (0.6 seconds, one process). No new random draws. G37 simulation seeds [50, tower, draw] with draws 0–11 and checkpoints 0–2. G61 and G63 recorded windows use [1700, draw], ten draws except four for H. Rebuild inputs are G37/trace_net4_sim.npz, G61/net.npz and G63/order_net.npz under Paper2. Both modes use G63/table.npz and the frozen G62 main and flip summaries.

The simulation archive stores misses by level, tower, draw and checkpoint, plus cutoffs. The CSV contains 385 tower-drive rows. Exclude padding, average users within drive and average over repeated draws and runs. Average drives within tower, then average C1/C2 together for Site 6. Compare the same request and checkpoint before aggregation. The first 19 calibration rows are excluded. All four recorded levels reproduced G63 at each tower within 1e-10. The paired difference matched prevented minus introduced on each drive. A separate pandas aggregation confirmed the six-site means and first-round share.

For independent validation, the relevant passages are the simulation-only level choice, recorded-order comparison and frozen-test direction check. No published number is replaced.
