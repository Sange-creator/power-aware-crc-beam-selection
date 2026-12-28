# G44 report: renewed sweeps help a lot, but the network still FAILS the time-order mark

MEASURED, exploratory, six used sites, drives in order. [Protocol](PROTOCOL.md) committed before the run. Windows checked: no drive is served with its own or later sweeps; batched and single runs agree; main numbers recomputed separately (`recheck.py`).

| Misses % at A, B, E, F, H, C | Never renewed | One new sweep per drive | Kept (12%) | Readings, renewed |
|---|---|---|---|---|
| **Network, 4 per round** | 20.1 19.8 10.2 27.3 20.3 10.8 | 12.2 11.7 10.9 24.2 8.2 9.8 | 2 -> **4 of 6** | 5.2 |
| GP-EI, 4 per round | 15.8 17.2 11.7 11.3 11.7 11.6 | 10.2 11.4 9.8 9.8 9.4 10.8 | 4 -> 6 of 6 | 6.8 |
| List (G22) | 15.7 20.6 9.3 36.7 8.4 6.9 | 8.2 10.4 7.0 36.3 5.3 6.3 | 3 -> 5 of 6 | 7.0 |
| Lookup (G22) | 11.7 15.5 7.5 21.1 9.3 7.4 | 7.2 9.7 7.4 19.5 6.7 6.8 | 4 -> 5 of 6 | 7.9 |
| Fixed search, no position (G22) | 3.4 5.0 4.1 6.6 8.6 4.6 | 5.2 5.5 5.3 6.5 5.6 4.7 | 6 -> 6 of 6 | 11.3 |

**Mark 1 (network repaired at 5 of 6): FAILED, 4.** Site A misses the limit by 0.2 points (SE 2.4), F by 12 (only 4 later drives, SE 9). The limit was not moved.
**Mark 2 (10% fewer readings than the renewed list): met, 26%.** It does not count without mark 1.
By the rule written before, there is no claim that the network keeps its target over time.

**Other arms, not the marked one.** Renewing only the calibration sweeps keeps 5 of 6 for the network. It was not the primary arm and is not used as a success. A new sweep every 4th drive is too few for the network (2 of 6).

**Seen after the results.** Without renewal, the fewer beams a method reads, the more it misses:
network 4.6 readings / 18.1% misses, list 6.4 / 16.3, GP-EI 6.5 / 13.2, Lookup 7.5 / 12.1, fixed search 11.3 / 5.4 (site means). Five methods on the same sites, so a hypothesis, not a law. Part of it is expected, since reading fewer beams leaves less room for error.

**GP-EI** keeps the 12% limit at 6 of 6 after renewal, but no mark was set for it, three sites are above 10%, and it saves only 2% against the renewed list.

**Price.** Against the renewed fixed search the network saves 6 readings per request, so a sweep of 64 is repaid after about 10 requests. Feedback rounds are not counted.

Limits: order is the drive number, checked against clocks only at C. Sliding windows carry no guarantee under drift. Used sites. Runtime: network 623 s, GP-EI 354 s.
