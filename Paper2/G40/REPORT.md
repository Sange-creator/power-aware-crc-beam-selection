# G40: how many local sweeps does a new site need? (MEASURED, exploratory)

2026-12-28. [Protocol](PROTOCOL.md) pushed before the results; GP-EI added after the first scoring, by the rule of G39. Six used sites, 64 beams, 4 beams per round, 100 splits. The facing of the array and the noise floor come only from the context sweeps used.

## Readings per request
| Context + calibration sweeps | Total | Network | GP-EI | GP-UCB | Best list | Network against the best rival |
|---|---|---|---|---|---|---|
| 3 + 9 | 12 | 9.3 | 10.1 | 9.8 | 10.1 | 5% fewer [0, 10], unclear |
| 6 + 9 | 15 | 7.7 | 9.2 | 8.9 | 9.4 | 14% fewer [9, 18] |
| 12 + 9 | 21 | **6.6** | 8.6 | 9.0 | 8.7 | 23% fewer [18, 29] |
| 3 + 19 | 22 | 8.5 | 8.5 | 8.3 | 9.3 | 2% more [-7, 3] |
| 6 + 19 | 25 | 7.0 | 7.7 | 7.8 | 8.5 | 10% fewer [3, 16] |
| 12 + 19 | 31 | **5.8** | 7.1 | 7.5 | 7.8 | 18% fewer [11, 26] |
| 25 + 9 | 34 | 5.9 | 7.5 | 8.0 | 8.0 | 22% fewer [17, 28] |
| 25 + 19 | 44 | 5.2 | 6.3 | 6.9 | 7.1 | 18% fewer [14, 24] |

## Marks
1. **Met.** Misses at most 10% plus two standard errors at all six sites in all eight settings (network, site averages 5.6% to 10.9%).
2. **Failed.** At least 10% fewer readings than the best rival in every setting: not with 3 context sweeps (5% fewer, 2% more), and 9.8% with 6 + 19. From 12 context sweeps on it is 18% to 23%.
3. **Failed.** The network with 6 + 9 = 15 sweeps does not beat the list with 44 (7.7 against 7.1).
4. **The price of 9 instead of 19 users:** the share of splits in which a site has more than 20% misses rises from 3% to 4% with 25 context sweeps, from 4% to 7% with 12, and from 9% to 12% with 3.

## What it means
- **The miss rate holds at every budget**; that comes from the calibration, not from the network.
- **The network needs about 12 context sweeps to show its advantage.** With 3 it knows no more about the site than a simple Bayesian search.
- **How to split few sweeps (seen after the results):** about 21 to 25 sweeps are better spent as 12 + 9 than as 6 + 19: 6.6 against 7.0 readings, 5% fewer [2, 9], at 5 of 6 sites, with four sweeps less. For the rivals the opposite holds (GP-UCB 14% more, GP-EI 11% more). So the best split depends on the searcher. It costs a little certainty for single sites.
- **31 sweeps are nearly as good as 44** for the network (5.8 against 5.2 readings), and the network with 31 needs 8% fewer readings than GP-EI with 44 [4, 13], at 6 of 6 sites (seen after the results).

## Checks
25 + 19 returns the values of G37 and G39. The inputs with all 25 sweeps are identical to those of G33 and G37. [recheck.py](recheck.py), plain loops on 20 of the 100 splits, returns the main code's GP-EI values on those splits, and the network first in every setting from 6 context sweeps on. With 3 context sweeps the order of the searches changes with the splits, which fits "no clear difference".

## Limits
Used sites. Settings, cuts and stop models were chosen for 25 context sweeps (rivals) or for varying numbers (network); rivals tuned for 3 or 6 sweeps may do better there. The 100 splits of a site share the same drives.

Files: `summary.txt` (first scoring), `summary_ei.txt` (with GP-EI). About 70 minutes, almost all for the network.
