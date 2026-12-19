# L1 protocol: final development runs for the IEEE WCL letter (L2)

Written 2026-12-19, before any L2 code. Plan: `docs/RESEARCH_PLAN.md` §9, approved user direction (letter first, L1 → L2 now). MEASURED data, development towers only: A = {1, 2}, B = {3, 4}, E = {7}. Scenarios 5, 6, 8, 9 and College Ave are not read.

**These are final runs on development data that earlier weeks already used.** They consolidate and stress-test known results with honest intervals and new baselines. They are not new independent evidence; that role belongs to College Ave (L4).

## Sites and the K = 2 problem (stated before running)

- **Sites = towers.** Scenarios sharing a tower are never split into separate sites: A = {1, 2} and B = {3, 4} are each one group. The code asserts that a held-out group's scenarios never appear among its sources.
- With one group held out, only **K = 2 source towers** remain.
- **Prediction for GHCP** (Mallick et al., arXiv 2608.15500, Eq. 5), with o = 15 target sweeps and ⌊o/2⌋ = 7: the weight on +∞ is w∞ = (N_donor − o) / ((|S_cal| + 1)(N_donor − 7)).
  - With both source groups larger than o, |S_cal| + 1 = 2, and N_donor ≈ 60–120 units, w∞ ≈ 0.45–0.48 > α = 0.1. **GHCP as published therefore outputs all 64 beams for every request** at K = 2.
  - In general, a non-trivial set needs roughly |S_cal| + 1 ≥ (N − o) / (α(N − 7)) ≈ 1/α, about 10 groups. This is the site-level analogue of the 9-sample minimum. It is a clean theoretical link: **site-level borrowing cannot certify α = 10% from a handful of towers.**
- **GHCP-16 variant:** each source group is randomly subsampled to N = o + 1 = 16 units, a fixed design choice independent of the data (GHCP's assumption A2 holds). Then w∞ = 1/18 ≈ 0.056 ≤ α, so it is finite, valid, and expected to give long lists (the cutoff is about the largest of 17 scores).

## Rankers

- `lookup` (no training).
- `transfer`: pretrained on the 2 source towers, last layer fine-tuned on the target's fit sweeps. This includes the training; 3 seeds as in Weeks 5–13.
- **GHCP is run with `lookup` only.** Its symmetry needs the predictor of each calibration group to be built from that group's first ⌊o/2⌋ units alone, with no global model trained on calibration groups. With K = 2 there is no group left to train a global model (GHCP footnote 1: μ_glob = 0, λ = 1).

## Methods (budget 15 target sweeps; α = 0.1; 100 splits per scenario; same seeds as Weeks 5–13)

**Lists:**
- `local` (power_cp, 6 + 9);
- `local_norm` (norm_cp, ours, 6 + 9);
- `borrowed` (source cutoff, Week 5);
- `reweighted` (SCAN-BEST-style weighted conformal, Week 7);
- `ghcp` (7 local + 8 held-out, lookup);
- `ghcp16` (same, source groups subsampled to 16).

**Searches:**
- `coarse4` (every 4th beam, ±2: 20 readings);
- `free_src` (best model-free structure chosen on sources, Week 13);
- `topk_src` (ranker top-k tuned on sources);
- `conf_search` (Week 13 as pre-registered, full structure grid);
- `conf_search_s4` (Week 13 exploratory variant, stride-4 grid; labelled as a development variant, not a confirmed method).

**Good beam:** within 1 dB of the strongest (main). P0 showed robustness to 0.2 dB, exact best and noise floor.

## Uncertainty

- Monte Carlo SE over splits (as before).
- **Sequence-level bootstrap 95% intervals** (2,000 draws, seed 0): each sequence's miss is pooled over the splits where it was a test unit; sequences are resampled within group.
- Headline numbers in the letter use the bootstrap intervals.

## Hypotheses (pre-registered; development evidence)

- **H1 (local validity).** `local` and `local_norm` have bootstrap upper end ≤ α + 0.03 in every group, for both rankers.
- **H2 (borrowed is unreliable in both directions).** Over the 6 (group, ranker) cells, `borrowed` has at least one cell with bootstrap lower end > α (unsafe) **and** at least one with upper end < α − 0.03 (over-covering).
- **H3 (reweighting does not fix it).** `reweighted` has at least one cell with bootstrap lower end > α.
- **H4 (GHCP degenerates at K = 2).** `ghcp` outputs all 64 beams for ≥ 95% of test requests in every group.
- **H5 (GHCP-16 valid but long).** `ghcp16` bootstrap upper end ≤ α + 0.03 in every group, and its mean list is longer than `local`'s in at least 2 of 3 groups.
- **H6 (search hazard replicates).** `conf_search` falls back to the full sweep (infinite cutoff) for ≥ 20% of requests in at least 1 group with `lookup`.

Reported, not tested:
- readings of all search methods;
- `conf_search_s4`;
- per-split miss distributions.

## Group E flag (P0: local miss 11.3% [10.1, 12.7])

Report the distribution of per-split miss at E for `local` (lookup): mean, SD, share of splits above 10%, and the Monte Carlo SE.

The guarantee is in expectation over random calibration draws. For continuous scores, the miss given one calibration draw of n = 9 is Beta(1, 9)-distributed (mean 0.10, SD ≈ 0.09); discrete rank scores make it conservative. A 100-split average then has SE ≈ 0.01 if splits were independent; they are not (reused sequences).

The letter will show this panel and say plainly that the guarantee is marginal over calibration draws, not a per-site bound.

## Sensitivity: scenario 3 GPS lag (P0: about 6.5 m)

The whole run is repeated with scenario 3's positions re-paired at lag −6 (rows without a partner dropped). Applying this lag value is a pre-specified sensitivity run, not tuning. H1–H3 are re-read on it. The letter reports both runs, and **the main run uses the data as published.**

## Not in L2 (fixed now)

- College Ave checks (codebook/frequency, positions-and-bearing GPS lag) belong to L3, before its protocol locks. No calibration rule is tuned on it.
- APS/RAPS are not rerun (Week 12 results are cited).

## Outputs

`Letter/l2_runs.py`, `Letter/l2_main/` and `Letter/l2_lagfix/` (each with `per_seq.csv.gz`, `per_split.csv.gz`, `summary.txt`, `run.log`), `Letter/L2_REPORT.md`. Expected runtime: 2 × 10–15 min.
