# G52 · Software latency per request

**Primary check failed.** Adding modeled reading time and no waiting to observed software time gave 2.35 ms on average for the four-beam network and 0.32 ms for the tuned one-round list. This does not measure over-the-air latency.

| Method | Median software ms | 95th percentile ms | Mean ms with readings, no waiting | Mean ms with readings and 14 symbols per round |
|---|---:|---:|---:|---:|
| Network | 1.924 | 3.714 | 2.347 | 2.514 |
| Tuned list | 0.132 | 0.509 | 0.318 | 0.443 |
| Network after first choices ready | 0.892 | 2.509 | 1.292 | 1.459 |
| List after first choices ready | 0.00092 | 0.00192 | 0.082 | 0.207 |

The timing workload averaged 5.35 readings and 1.34 rounds for the network, 9.03 readings and one round for the list. It uses the first ten positions of each of ten splits on each of three sites. These 300 requests can repeat vehicles and positions. They are a timing workload, not the drive-weighted G51 performance sample. The network had higher median software time on all 300 pairs in a post hoc check. After precomputation the list largely reduces to finding the maximum of a small in-memory array.

## Measurement boundary

Apple M1, CPU, one PyTorch thread, batch one, network seed 0, one warmup per split then three repetitions per request, alternating which method goes first by position. Take the within-request median before summarizing. Positions, model, context, aligned network inputs, static prior and calibrated thresholds were ready. Software includes ranking and service decisions, accessing recorded values in memory and stopping. The reference list recomputes kernel context transformations. In the sensitivity check the initial ranking or first joint batch is prepared in advance. Modeled time adds one symbol per reading plus the selected wait per round at 112 symbols/ms. No radio, scheduler, physical feedback, acquisition or calibration time was measured. No inference about accelerator performance.

Run `python3 Paper2/G52/g52.py` after [G51](../G51/REPORT.md). About 3 s after imports. All network lengths and losses agreed with stored G48 values within tolerance. List losses agreed with a batch replay. [Protocol](PROTOCOL.md) · [Recorded timings](results.csv.gz) · [Summary](summary.txt) · [Software versions and load](run.log). Timings vary by run.
