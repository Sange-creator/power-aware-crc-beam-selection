# G13 protocol: frozen repeat of the kernel method on three used real sites (MEASURED)

Written 2026-12-24, approved by the user ("Yes, repeat it"), before any reading of these sites with this method. Seen while planning: numbers of drives only.

**Status of the data.** Scenarios 5, 8, 9 were used in Week 8 and E11, College Ave (32 to 34) in E4 and E11. They are **not unseen**. This method was never run or tuned on them, and nothing is tuned on them now. The result is a **frozen repeat**, not a confirmation. Scenario 6 stays closed.

| Site | Scenarios | Drives |
|---|---|---|
| F | 5 | 29 |
| H | 8, 9 (one base station) | 219 |
| C | College Ave: towers C1 (32, 33) and C2 (34), under 100 m apart, **one site** | 33 and 31 |

## One change against G12, forced by the drive counts
G12 used 25 drives for the local sweeps and 19 for calibration. F, C1 and C2 have too few drives. Here, at every site: **25 local sweeps from 6 drives** (4 or 5 random samples each), 19 calibration sweeps from 19 other drives, the rest test (4 at F, 8 and 6 at C1 and C2). Same cost of 44 sweeps. The settings are tuned again for this design on the development sites A, B, E: each is scored with the prior from the other two, and the best mean over the three wins. The final prior and slope come from all three. The development result of the new design is reported (settings for A, B, E there from the other two sites, as in G12).

Everything else as in G12: 300 kernel settings, 8 search options for Free, Point and Lookup, 100 splits, up to 10 samples per test drive, target 10%, safe search. The simple search is the one of the 925 with the fewest readings among those with at most 10% misses at A, B and E.

## Marks
**Rival** at a site: fewest readings among Free, Point, Lookup and the simple search, with misses at most 10% + 2 SE. **Win:** kernel at least 10% fewer readings than the rival, own misses at most 10% + 2 SE. For C the readings are the mean of the two towers, and the misses must hold at both.

| Wins at F, H, C | What we say |
|---|---|
| 3 | The gain repeats on real sites the method had not seen; a fresh site is still needed |
| 2 | It helps at most sites, not all; reported site by site |
| 0 or 1 | **No dependable gain on real data.** The measured part of the paper then shows the safe calibration, and not a gain of the kernel |

Secondary: H in the G12 design (25 local sweeps from 25 drives). Hindsight search shown, as in G12.

## Order
Tune, commit settings and code with `FROZEN`, then one run. The code refuses F, H and C before that. Repairs after that only for crashes, and reported.

## Limits known now
F has 4 test drives per split, so its result is weak whatever comes out. Random splits mix early and late drives. Splits overlap; ranges are not confidence intervals.
