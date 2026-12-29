# G53 · Preparing reusable context for both searches

**Primary check failed.** With one modeled symbol per reading and no waiting, mean request times were 2.22 ms for the network and 0.14 ms for the list. At 14 symbols of waiting per round, the means were 2.39 and 0.27 ms. Median measured software times were 1.86 and 0.055 ms. This is exploratory M1 software replay with measured inputs.

The list now precomputes transformed context powers, smoothing, geometry, slope, offset and prior. Its query-specific ordering and service remain timed. Each selected prefix matched the reference in order, and the network readings and losses matched G48. The harness is shared with G52 through optional cache and output parameters. The runs occurred at different machine loads. Their difference is not an estimate of a causal speedup from caching. Neither measures radio delays.

Run `python3 Paper2/G53/g53.py` after G51. Runtime 2.7 s after imports. [Protocol](PROTOCOL.md) · [Timing rows](results.csv.gz) · [Summary](summary.txt) · [Environment](run.log)
