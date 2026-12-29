# G49 · Misses over ten consecutive drives

**MEASURED, exploratory.** None of the three searches stayed within 12% in every ten-drive window at all four eligible towers. Both adaptive searches breached 12% at all four, even with renewal. The fixed search without renewal breached it at Site 5 alone.

Each cell gives the highest window miss rate and the number of windows above 12%. The last column gives the number of windows tested per policy.

| Site | Network renewed | GP-EI renewed | Fixed without renewal | Windows |
|---|---|---|---|---|
| 1 | 25.3%, 10 | 16.4%, 8 | 4.9%, 0 | 28 |
| 2 | 25.7%, 42 | 22.3%, 36 | 6.7%, 0 | 90 |
| 3 | 13.9%, 8 | 14.3%, 8 | 6.4%, 0 | 28 |
| 5 | 13.9%, 10 | 12.5%, 3 | 12.6%, 6 | 185 |

Site 4 and the two towers of Site 6 had only 4, 8 and 6 later drives. We did not join towers. The windows overlap, longer series offer more opportunities for extremes, and position draws and training seeds are averaged before windowing. A high window rate cannot distinguish a session change from serial variation or sampling noise. These results do not measure the probability of future failure.

Run `python3 Paper2/G49/g49.py` from the project root. Runtime 0.2 s on Apple M1. No new randomness. Whole-series site means matched all 30 corresponding entries in the paper. [Protocol](PROTOCOL.md) · [All policies and window starts](summary.txt) · [Per-drive values](results.csv.gz)

## Reviewer sensitivity after the results

The network and GP-EI used ten draws of positions, four at Site 5. The fixed search used 100, or 30 at Site 5. With only the first ten fixed-search draws (four at Site 5), the maxima were 5.8%, 4.9%, 4.33% and 10.25% in site order. None exceeded 12%. The Site 5 crossing depends on the replay draws. This [check](sensitivity.txt) matches counts only. It does not assume identical positions across methods.
