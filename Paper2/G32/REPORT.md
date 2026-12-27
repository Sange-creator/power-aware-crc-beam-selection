# G32: does a stopping threshold copied from other cities keep the 10% limit? (SIMULATED, exploratory)

Run 2026-12-27 after G31, without a protocol, on stored searches. Nothing trained or tuned. The Nepal cities were already used up; this is a description, not a test.

**Answer: no, not tower by tower.** The threshold that gives 10% in the five development cities was copied to the Nepal towers, with no local calibration:

| Setting | Network, mean misses (three runs) | Worst tower | Towers above 12% |
|---|---|---|---|
| no noise, 1 per round | 11.7 to 11.8% | 16.3 to 18.5% | 8 to 10 of 18 |
| 0.5 dB, 4 per round | 11.2 to 11.7% | 16.4 to 18.1% | 8 to 10 of 18 |
| 1 dB, 4 per round | 9.8 to 10.5% | 15.9 to 16.4% | 4 to 7 of 18 |

With 19 local calibration users ([G31](../G31/REPORT.md)) the worst tower was 10.4% (single run, averaged over draws). At other towers the copied threshold is far too careful (2 to 4% misses), which wastes readings. The same spread appears among the development cities, each judged with a threshold from the other four (worst 17 to 22%).

**Reading.** The network carries over to a new city; its threshold does not. That is the part local calibration is needed for. BeamCount shows the same problem, somewhat smaller.

**Limits.** Exploratory and simulated. Only early-stopping errors are counted (the fallback adds at most 0.2 points). The local numbers are averages over calibration draws: one draw of 19 users can still give a tower more than 10%. Extra reading cost was not compared.

Run: `python3 borrow.py` (seconds). Output: `borrow.txt`.
