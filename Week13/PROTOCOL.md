# Week 13 protocol: conformal coarse-to-fine beam search under site shift

Written 2026-12-19, before any Week 13 code exists. **Status: APPROVED by the user 2026-12-19 ("Approve and run"); committed before any Week 13 code was written.** MEASURED data, development sites 1, 2, 3, 4, 7 only (development evidence). College Ave (32–34) and the used or locked scenarios 5, 6, 8, 9 are not read.

## Why

Week 12 showed that a model-free coarse-to-fine search beats every conformal list on readings: every 4th beam, then ±2 around the best, takes 20 readings at 0–0.2% misses. The 64-beam codebook is about 4× oversampled, so lists of 27–38 beams are not useful in practice.

The plan agreed on 2026-12-19 for an IEEE TWC paper moves the guarantee from the list to the **search**. The question is whether a site-calibrated, difficulty-aware search keeps misses ≤ α at a new site **and** needs clearly fewer readings than the best model-free search.

An exploratory check in Week 12 (`Week12/exploratory_coarse_cp.py`, one stride, fixed radius, no difficulty) reached 13–17 readings at 2–4% misses. The bar below is set against a stronger baseline than that check used.

## Definitions (fixed now)

- **Good beam:** within 1 dB of the strongest of all 64 measured beams. **Miss:** the best measured beam of a search is not good. **Reading:** one beam measured for one request.
- **Search with structure (s, r) and list size k:**
  1. The coarse grid is beams 0, s, 2s, … (K = 64/s beams).
  2. Measure the k coarse beams the ranker scores highest.
  3. Take the strongest measured beam b.
  4. Measure every beam within ±r of b that is not yet measured.
  5. Readings = k + number of new refinement beams. The search returns the strongest measured beam.
- **Structure grid:** s ∈ {4, 8, 16}, r ∈ {1, …, s/2}. That is 2 + 4 + 8 = 14 structures.
- **Fallback:** if calibration gives an infinite cutoff, the search for that request is a full 64-beam sweep (64 readings, no miss).

## Methods

Same rankers (`lookup`, `transfer`), seeds, splits (100 per scenario, one sample per sequence), budgets (6+9, 16+9, 6+19) and leave-one-group-out source/target roles as Weeks 6–12. Groups: A = {1, 2}, B = {3, 4}, E = {7}.

**Ours, `conf_search` (guarantee ≤ α at the new site).**
1. **Monotone score.** For each sample and structure, the search outcome depends only on k. Let k* be the smallest k such that the search succeeds for **every** k′ ≥ k, up to K; k* = ∞ if it fails at K. This monotonised score bounds the true miss: a request with k(x) ≥ k* never misses.
2. **Difficulty d(x).** Same features and least-squares fit as Week 6 (log1p distance to nearest fit sweep, log range, top-1/top-2 gap, entropy). The target is log k*, with ∞ replaced by log K. It is fitted on **source groups only**, using their own simulated fit sweeps as in Week 6.
3. **Calibration.** Nonconformity score = smallest q with ⌈q·d(x)⌉ ≥ k*, i.e. (k* − 1)/d(x), or ∞. q̂ is the ⌈(1−α)(n+1)⌉-th smallest calibration score (n = target calibration sweeps). The test request uses k(x) = min(K, ⌈q̂·d(x)⌉), or the full sweep if q̂ = ∞.
4. **Structure (s, r)** is chosen per held-out group, ranker and allocation on **source groups only**. Run steps 1–3 on the source groups' samples (d and q̂ from source, at the same α) and take the structure with the fewest mean readings. Target data never enters this choice.

**Validity (to be stated as Proposition 2 in the paper).** With (s, r, d) fixed from source data, target calibration and test requests exchangeable, and the score monotone in q, split conformal gives P(miss) ≤ P(score_test > q̂) ≤ α. This holds for any n ≥ ⌈1/α⌉ − 1 = 9 at α = 0.1, under any source–target shift. Below that, the cutoff is infinite and the fallback costs 64 readings.

**Ablation `conf_search_flat`:** d(x) ≡ 1 (one k for every request), same (s, r) choice.

**Baselines (no target calibration, no guarantee unless stated):**
- `free_src`: model-free search. Measure all K coarse beams, then ±r. Among the 14 structures, take the one with the fewest readings whose miss rate on the **source** groups is ≤ α. This is the fair, deployable model-free competitor.
- `free_all`: every one of the 14 model-free structures, reported. This includes Week 12's `coarse4` (s=4, r=2) and `coarse8` (s=8, r=4).
- `free_oracle`: the model-free structure with the fewest readings whose miss rate on the **target test** samples is ≤ α. It is chosen with hindsight, cannot be deployed, and is reported as an upper bound for model-free search.
- `ranker_topk_src`: the ranker's top-k coarse beams plus ±r with k, s, r all chosen on source only (no target calibration). It shows what calibration on the target buys under shift.
- From Week 12, reported for context and not rerun: `norm_cp`, `power_cp`, `aps`, `climb`.

## Hypotheses (α = 0.1; primary cell = budget 15 (6+9), `lookup`)

- **H1 (validity).** `conf_search` misses ≤ 10% within 2 Monte Carlo SE in every group, for both rankers and all three budgets.
- **H2 (primary: fewer readings).** In the primary cell, `conf_search` uses **at least 30% fewer** mean readings than `free_src`. The difference must exceed 2 SE in at least 2 of 3 groups.
- **H3 (beats hindsight).** In the primary cell, `conf_search` uses fewer mean readings than `free_oracle` by more than 2 SE in at least 2 of 3 groups.
- **H4 (difficulty helps).** In the primary cell, `conf_search` uses fewer readings than `conf_search_flat` by more than 2 SE in at least 2 of 3 groups.
- **H5 (calibration matters under shift).** `ranker_topk_src` misses more than 10% by over 2 SE in at least 1 group, in the primary cell.

Reported, not tested:
- miss rate vs readings for all methods at every budget;
- `transfer` ranker results;
- α ∈ {0.05, 0.2} at 6+19;
- the chosen (s, r) per group;
- the fraction of fallback (full-sweep) requests;
- `free_src` miss rates on the target (model-free search has no guarantee under shift).

**Uncertainty:** Monte Carlo SE over the 100 splits. Splits reuse sequences, so SEs are optimistic, as in earlier weeks.

## Decision rules (fixed now)

- **H1 fails:** stop. There is a bug or the method is invalid; report it and fix it under a new protocol.
- **H1 and H2 pass:** this is the method for the TWC paper. Freeze the code and recipe, then write the College Ave confirmation protocol, run once on unseen data after the location audit.
- **H1 passes, H2 fails, and `conf_search` is still at or below `free_src` readings:** the claim becomes "a guarantee under shift at no extra cost," not "fewer readings." Report it, and decide with the user between TWC with a theory focus and the WCL letter.
- **H1 passes and `conf_search` needs more readings than `free_src`:** on this hardware a learned, calibrated search does not pay. Write the letter (Option 2) and say so.

H3–H5 shape the paper's claims but do not change these routes.

## Process

- A smoke run (2 splits, one group) checks only that the code runs and its self-checks pass. It prints shapes and runtime, **not miss rates or readings**. The full run follows without code changes other than bug fixes, and every bug fix is listed in the report.
- The code has a self-check: (a) the monotone score on a hand-made example; (b) `conf_search` with q̂ = ∞ returns 64 readings and no miss; (c) the search with k = K equals the model-free search.

## Outputs

`Week13/conf_search.py` (imports `Week6/difficulty.py` and `Week12/baselines.py` helpers), `results.csv.gz` (one row per split × group × ranker × allocation × method), `summary.txt`, `run.log`, `REPORT.md`. Expected runtime: 10–20 min.
