# G27 report: uncertainty, link value, learned rivals (MEASURED, exploratory)

Run 2026-12-25 after `PROTOCOL.md` was committed (555b474). Six used sites, lag removed. The main method did not change. Runtime: jackknife 280 s, link 22 s, learned rivals 162 s.

## (a) Uncertainty of the savings: mark met at 6 of 6 sites
| Site | Saving of Lookup | 95% interval |
|---|---|---|
| 1 (A) | 32.8% | 27.6 to 37.6 |
| 2 (B) | 10.8% | 4.5 to 16.6 |
| 3 (E) | 17.9% | 8.6 to 26.3 |
| 4 (F) | 37.0% | 29.1 to 44.1 |
| 5 (H) | 37.1% | 23.7 to 48.1 |
| 6 (C) | 31.0% | 21.3 to 39.4 |

Geometric mean 28.4%. With sites as the random unit: 16.6 to 38.6%. Limits: the intervals cover the drives at a site. At Site 4, leaving out a tenth of 29 drives leaves about one test drive per split. Site 2 uses the repaired recording.

## (b) Link value: small against the fixed search
Modeled rate gain, mean over sites:

| Share of time a full scan takes | Against full scan (0 / 20 dB) | Against chosen fixed (0 / 20 dB) |
|---|---|---|
| 5% | +1.1 / +3.3% | +0.4 / +0.1% |
| 20% | +17.8 / +20.4% | +1.2 / +0.9% |
| 50% | +81.1 / +85.1% | +3.0 / +2.7% |

Lookup has the same mean loss (0.25 against 0.23 dB) but a longer tail (95% point 1.84 against 0.99 dB), and needs 3.3 feedback rounds. **Rounds (`rounds.py`, added after seeing the table, exploratory):** the chosen fixed search needs 2.0. The time advantage of Lookup is gone if a round costs as much as 2.4 readings (1.0 at Site 2, 3.4 at Site 5). **This weakens the practical case and is stated in the abstract.**

## (c) Learned rivals after Morais et al.
| Method | Readings | Misses |
|---|---|---|
| Neighbour vote, list | 17.2 | 8.9% |
| Neighbour vote, grid and climb | 8.2 | 6.8% |
| Network, list | 20.2 | 8.8% |
| Network, grid and climb | 13.5 | 7.2% |
| Lookup (same splits) | 8.0 | |
| Chosen fixed (same splits) | 11.3 | |

As expected for the vote; the network did worse than expected. None beats Lookup by the 5% mark. K = 5 was not tuned.

`example.py` picks the request of the method figure by a rule (first test sample whose climb takes two steps); it is an illustration, not a result.
