# G21 report: most of the drift at Site B is a recording fault (MEASURED, diagnosis, 2026-12-24)

Lookup in drive order, 10% target, misses over later drives.

| Data | Never refreshed | One sweep per drive |
|---|---|---|
| B as recorded | **29.2%** | 10.5% |
| **B with the 6-sample lag of scenario 3 removed** | **15.5%** (still over the limit) | 9.7% |
| Scenario 3 alone, lag removed (27 later drives) | 14.7% (SE 3.1) | 10.8% |
| Scenario 4 alone (47) | 14.2% (SE 2.2) | 10.6% |
| Scenario 8 alone (58) / 9 alone (111) | 8.4% / 6.8% | 6.7% / 6.4% |
| Scenarios 1 / 2 alone (4 / 8) | 4.9% / 7.4% | 4.6% / 7.3% |

- **About 70% of the excess at B (19.2 to 5.5 points above the target) comes from the lag.** We had known of the lag since P0 and did not connect it. The journal draft called the 29% a change of the site; that is withdrawn (E30).
- What is left at B is a smaller miss rate above target, present inside scenario 4 as well, though there within 2 SE.
- At A a constant shift of 3 to 4 m between the sessions improves the map (power of the mapped beam 0.56 to 0.71) but does not lower the never-refreshed misses (11.7 to 12.2%). At H no shift helps.
- So neither sentence we had prepared fits fully: the large effect is a recording fault, and a small one of unknown cause remains.

## Checks
"3+4" built by the new code equals site B of G17. The lag is the one found in P0, from the beams themselves.
