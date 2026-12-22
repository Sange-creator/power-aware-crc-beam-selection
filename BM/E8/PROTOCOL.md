# E8 protocol: untuned ranker against the best simple search

**Written 2026-12-23, before the code.** Owner go-ahead: "Yes, test it" (Review 3, supervisor step 2).
**Data:** MEASURED dev scenarios 1, 2, 3, 4, 7 (towers A, B, E). **Development evidence only.** Scenarios 5, 6, 8, 9 and College Ave are not loaded.

**Already known when writing this** (Review 3, exploratory, same data): the untuned ranker needs about 12.2 / 10.9 / 18.4 readings at A / B / E, and C5 needs 17. So this is a stricter test on data we have already seen, not a confirmation. The stated expectation is a pass at A and B and a **fail at E**.

## 1. Method under test

**U:** E1's B8 + MLP-B, pretrained on the other two dev towers, with **no local fine-tuning**. Everything else is as in E1: seeds 0–2 by split, 49 calibration sweeps, α = 0.02, x = 1 dB, raw power, conformal K.

Splits come from `e1.designs` (6 fit drives are still set aside, unused, so test sets match E1). 1,000 splits, seed base 145000. Arm R is primary, arm T secondary.

## 2. Simple searches (model-free, no training, no calibration)

All combinations are run and all are kept in the results file:
- grid stride s = 2…16, starting at beam 0 or at the centred offset floor(((63 mod s))/2);
- after the grid, one of:
  - **window:** best ± h, h = 0…s;
  - **side:** nearest k beams, on the side of the second-best grid beam first (`e1.geo_order`), k = 1…12;
  - **interp:** a parabola through the best grid beam and its two grid neighbours, in dB, gives a peak estimate; read the k nearest unread beams, k = 1…12;
  - **halving:** best ± h for h = ceil(s/2), then h halved (rounded up) down to 1, moving to the best beam each time.

Every beam read counts once. The served beam is the best one read.

**Best simple search at a tower** = the fewest mean readings among all searches whose miss is **no higher than U's miss** on the same test sets. It is chosen with full knowledge of that tower. This favours the baseline on purpose.

**Deployable simple search** (secondary) = the one with the fewest readings among those with miss ≤ 0.02 at both *other* towers, then applied to the target.

## 3. Pass rule (arm R, tower level)

Saving = readings of the best simple search − readings of U.

| ID | Statement | Pass if |
|---|---|---|
| **E8-H1 (gate)** | U beats every simple search at every dev tower | saving ≥ 2 at A, B **and** E, and the lower end of its 95% interval is above 0 at each |
| E8-H2 | Validity | U miss ≤ 0.02 + 2·SE at each tower |
| E8-H3 | Holds in drive order | same as H1 in arm T, point estimate only |

Intervals: two-level bootstrap (splits × drives, 2,000 resamples). The best simple search is **chosen again in every resample**.

**Decision, fixed now:**
- H1 passes → write a protocol for new data.
- H1 fails at one tower or more → no general method claim. If it holds at some towers, the open question becomes *when* a network helps.
- H1 fails everywhere → write the negative evaluation paper.

## 4. Descriptive

- Full curves: lowest miss at each reading count for U with fixed K = 0…12, and for simple searches.
- Other grids for U: strides 6, 11 and 16 (11, 6 and 4 beams), conformal K. Not used in the gate.
- Saving per scenario, and per true-SNR bin (< 3, 3–6, ≥ 6 dB) with the tower's K.
- Requests needed to pay back 49 sweeps.

## 5. Post-gate fairness check (added after the gate result, before running it; EXPLORATORY)

The gate failed at all towers and stays failed. The winning searches use shifted grids (stride 6 from index 1, stride 8 from index 3, 0-based), while U used stride 8 from index 0. The network is therefore also tried on grids 6/1, 8/3, 10/1 and 12/3 (stride/start), untuned, with conformal K and with fixed K, on 300 arm R splits. All are reported against the same family of simple searches.
