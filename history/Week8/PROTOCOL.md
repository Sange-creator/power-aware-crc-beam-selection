# Week 8: confirmation on locked DeepSense sites 5, 6, 8, 9

Written 2026-12-19, before any locked data is loaded. **Status: APPROVED by the user in chat on 2026-12-19 ("Approve and run"), decision D16.** Nothing in scenarios 5, 6, 8, 9 (power, positions, sequence indices or tower coordinates) may be read until the user approves this file in chat and the approval is recorded in `docs/DECISIONS.md`.

## Purpose

One-shot test of the method developed on sites 1, 2, 3, 4, 7 (Weeks 5–7) at sites never used for any choice. Whatever comes out is reported. No retuning, no second run with changed settings, no dropping of sites after seeing results.

## Frozen recipe (from development, no changes allowed)

| Item | Frozen choice | Source |
|---|---|---|
| Source sites | All development scenarios 1, 2, 3, 4, 7 | Weeks 3–7 |
| Transfer ranker | Week 3 `pretrain` on all five source scenarios, 3 seeds, unchanged settings; target yaw/mirror from fit sweeps; last layer fine-tuned 600 steps, lr 0.01 | Weeks 3, 5 |
| Lookup ranker | Distance-weighted lookup, weights 1/(1 + d²) | Weeks 1–5 |
| **Primary ranker** | **lookup** (fewest assumptions; equal list sizes to transfer in Weeks 6–7) | Week 6 |
| List score | First rank with power within 1 dB of the best (power-aware) | Weeks 4–5 |
| **Primary method** | **`norm_cp`**: k(x) = min(64, ⌈q·d(x)⌉), d(x) learned on source scenarios only, q = ⌈0.9(c+1)⌉-th smallest S/d on the target's c calibration sweeps | Week 6 |
| Difficulty model | Least squares of log S on [1, log(1 + distance to nearest fit sweep), log(range + 1), top-1/top-2 dB, normalised entropy]; d = max(1, exp(·)); 20 one-per-sequence draws per source scenario | Week 6 |
| Comparators | `power_cp` (one fixed length), `source_cp` (cutoff from source sites), `weighted_source_cp` (SCAN-BEST style, Week 7 logistic weights), `fixed8`, `full64` | Weeks 5, 7 |
| **Primary budget** | **15 sweeps = 6 fit + 9 calibration** | Week 5 |
| Secondary budget | 25 = 16 fit + 9 calibration | Weeks 5–6 |
| Target | miss rate α = 10% (no listed beam within 1 dB of the best) | — |
| GPS | Calibrated (`unit2_loc_cal`) for 8 and 9; raw for 5 and 6 | Project rule |
| Code | `Week8/confirm.py`, importing Weeks 3, 6, 7 functions unchanged; its git commit hash is recorded before the run | — |

## Step 0: eligibility audit (runs first, after approval; reads metadata only)

- Read sequence indices and tower coordinates of 5, 6, 8, 9 only.
- Site groups: {5}, {6}, {8, 9} (8 and 9 share a tower). Report distance from each locked tower to the development towers; a locked tower within 100 m of a development tower is reported as "not independent" and analysed separately.
- A scenario is eligible for the primary analysis if it has at least 20 sequences (budget 15 + 5 test units), for the secondary analysis at least 30. Scenario 6 had 12 sequence IDs in an earlier audit; if confirmed it is reported only as a **scarcity case**: with fewer than 9 calibration sweeps the method returns the full 64 beams by design, and we report that.
- The audit output is saved and committed before step 1 starts.

## Step 1: evaluation

- 200 random splits per eligible target scenario; one position drawn uniformly per sequence; pool order shared by all methods and allocations (paired comparison); split s uses source seed s mod 3.
- Per split: first f units fit, next c calibrate, the rest test.
- Metrics: miss rate, mean list size, far-third miss rate (terciles of distance to nearest fit sweep among test units), total readings for H = 10, 100, 1000 future requests.
- Group values = mean over the group's scenarios per split; uncertainty = Monte Carlo SE over splits (splits reuse sequences; stated as such).

## Confirmation criteria (primary: lookup ranker, budget 15)

Let G = eligible, independent locked site groups.

- **C1 validity.** `norm_cp` miss ≤ 0.10 + 2 MC SE in every group in G.
- **C2 shorter lists.** `norm_cp` mean list size below `power_cp` by more than 2 MC SE (paired) in a majority of G.
- **C3 hard requests.** `norm_cp` far-third miss below `power_cp` far-third miss by more than 2 MC SE in a majority of G.
- **C4 problem replicates.** `source_cp` or `weighted_source_cp` miss > 0.10 + 2 MC SE in at least one group in G.

The method is **confirmed** if C1, C2 and C3 hold. C4 tests the problem statement, not the method. Transfer ranker and budget 25 are secondary: reported in full, no confirmation claim.

## Reporting rules

- All four criteria reported with numbers, pass or fail, in `Week8/REPORT.md`, in the paper, and in `docs/LOG.md`.
- If C1 fails anywhere, the paper says the guarantee did not hold at that site and investigates why (exchangeability within the site, GPS quality) as exploratory analysis only.
- If fewer than two groups are eligible, the result is described as a single-site confirmation, not a multi-site one.
- Development results are never pooled with confirmation results.

## What this cannot show

Three locked tower sites at most, all from one measurement campaign (DeepSense, Arizona); marginal guarantee only; one measurement period per site, so time drift is not tested.
