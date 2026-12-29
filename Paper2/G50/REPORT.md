# G50 · Updating the beam order

**MEASURED, exploratory.** The primary check passed at all three development sites. Updating the order reduced readings relative to retaining the initial ranking. The direction of the miss difference varied.

Cells give mean readings and recorded misses. Each policy used its own calibration on the same drives.

| Site | Adaptive | Frozen logits, adaptive stop | Frozen order, one round |
|---|---|---|---|
| 1 | 5.08, 8.74% | 6.72, 8.47% | 11.60, 6.56% |
| 2 | 5.63, 7.40% | 10.54, 8.18% | 18.33, 6.91% |
| 3 | 5.46, 9.41% | 11.51, 9.66% | 20.53, 8.34% |

The first two arms use the same trained model and stopping algorithm. Masking used beams and selecting batches of four still apply when logits are frozen. The test isolates what happens if this trained network loses the ability to reorder. Later observations may then differ from training. A separately trained static policy could do better. The one-round control also changes how service and length are selected, has lower misses and uses multiples of four. Its extra cost cannot all be attributed to feedback.

Run `python3 Paper2/G50/g50.py` with the local G37 traces, measured data and G33 weights. About 80 s on Apple M1. G37 splits 0–19 and training runs 0–2, recorded test weights. The first-round success labels matched exactly and miss scores matched within numerical tolerance. No newly opened sites or tuning. The main six-site table uses 100 splits, so its numbers differ.

[Protocol](PROTOCOL.md) · [Summary](summary.txt) · [Per-position outcomes and weights](results.csv.gz)
