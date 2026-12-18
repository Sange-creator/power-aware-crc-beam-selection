# Week 6: difficulty-aware list lengths ("borrow the shape, fit the scale"), measured development sites

Written 2026-12-18, before any Week 6 result. Builds on Week 5 (same splits, same rankers, same allocations).

## Why this serves the paper

Week 5: local power-aware conformal keeps the 10% miss target but lists are 30–40 of 64 beams; a cutoff borrowed from other sites misses up to 26%. The paper needs a method that uses other sites to shorten lists **without** losing the guarantee at the new site.

## What can and cannot be guaranteed (stated before results)

- With c target calibration sweeps and target α = 0.1, split conformal gives a finite cutoff only when c ≥ 9 (= ⌈1/α⌉ − 1). With fewer, no method can promise ≤ 10% misses at an arbitrary new site without assumptions linking sites. So Week 6 does **not** try to go below 9 calibration sweeps.
- What is possible: keep the same 9 (or more) target sweeps but make the list length depend on how hard each request is. If the difficulty function is fixed before target calibration (learned on source sites only), the usual split-conformal argument holds at the target unchanged: miss ≤ α marginally, under exchangeability within the target site. Source sites only shape the lists; they cannot break validity.

## Methods (all calibrated only on target calibration sweeps)

Same Week 5 rankers (`lookup`, `transfer`) and fit sweeps.

- `power_cp` (baseline, Week 5): one list length k for all requests.
- `norm_cp` (**primary**): score s = S / d(x), where S is the power-aware rank score and d(x) a predicted difficulty. q = ⌈0.9(c+1)⌉-th smallest s on calibration sweeps (∞ if c < 9). Per-request list length k(x) = min(64, ⌈q · d(x)⌉).
- `window_cp`: list = beams centred on the ranker's top beam, widening by one beam each side; score = smallest half-width w such that a beam within 1 dB of the best lies in the window; list size 2w + 1 (clipped at the codebook edge, then extended inward). Same conformal cutoff on w.
- `norm_window_cp`: window half-width scaled by d(x), as in `norm_cp`.

## Difficulty function d(x) (fixed now)

- Features, all available at the target without labels: (1) log(1 + distance in metres to the nearest fit sweep), (2) log range from the tower, (3) ranker confidence = 10·log10 of top-1 over top-2 predicted value (lookup: predicted power; transfer: sigmoid output), (4) normalised entropy of the predicted 64-beam profile.
- Model: least squares of log S (or log(w + 1) for windows) on the features plus intercept; d = exp(prediction), floored at 1.
- Trained per held-out group, seed, ranker and fit size on **source scenarios only**, using the Week 5 source draws (20 one-per-sequence draws per source scenario). No target data.

## Splits, allocations, metrics

As Week 5: 100 splits per target scenario, one position per sequence, same pool order and seeds. Allocations: budget 15 (3+12, 5+10, 6+9), budget 25 (6+19, 16+9). Metrics: miss rate (no listed beam within 1 dB of best) and mean list size, per group, with MC SE over splits.

## Hypotheses and decision rules

- **H1 validity.** Every method's mean miss ≤ 0.10 + 2 MC SE in every group, allocation and ranker with c ≥ 9.
- **H2 primary.** At 6+9, `norm_cp` mean list size is smaller than `power_cp` by more than 2 MC SE (paired) in at least 2 of 3 groups, for both rankers.
- **H3.** Same comparison for `window_cp` and `norm_window_cp` against `power_cp` (reported, no claim unless the 2-of-3 rule holds).
- **H4.** Exploratory only: which features matter (coefficients).

## Outputs

`Week6/results.csv.gz`, `summary.txt`, `REPORT.md`, `run.log`. Seeds fixed. Runtime recorded.

## Limits known in advance

Development sites already used in Weeks 1–5; marginal guarantee only (per-request coverage may vary with difficulty); exchangeability within a site assumed; difficulty features may transfer poorly between sites, which would only lengthen lists, not break validity.
