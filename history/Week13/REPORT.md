# Week 13 report: conformal coarse-to-fine beam search under site shift

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E7. Numbers below are kept as originally reported.

Run 2026-12-19, 338 s. Protocol: [PROTOCOL.md](PROTOCOL.md), approved by the user and committed (a20a633) before any code. MEASURED data, development sites 1, 2, 3, 4, 7 only (development evidence). The smoke run printed shapes and runtime only; its structure choices were masked. No code changes between smoke and full run.

Implementation note: the list size is k(x) = ⌊q̂·d(x)⌋ + 1, not ⌈q̂·d(x)⌉. The two differ only when q̂·d(x) is a whole number; the ⌊·⌋+1 form is the one for which "score ≤ q̂" implies k(x) ≥ k*. This is a correctness detail, decided before the run.

## Pre-registered results (primary cell: 6 fit + 9 calibration sweeps, lookup ranker)

| Hypothesis | Result |
|---|---|
| H1: `conf_search` keeps ≤ 10% misses in every group, ranker and budget | **PASS** |
| H2: ≥ 30% fewer readings than the best source-tuned model-free search | **NOT CONFIRMED (0 of 3 groups)** |
| H3: fewer readings than the hindsight-best model-free search | NOT CONFIRMED (1 of 3) |
| H4: difficulty-aware beats one-size calibration | CONFIRMED (3 of 3; 0.7–1.9 readings fewer) |
| H5: ranker top-k tuned on other sites misses > 10% somewhere | CONFIRMED (A 12.3%, B 11.6%) |

| Group | `conf_search` misses / readings | `free_src` misses / readings | `free_src` structure |
|---|---|---|---|
| A (sites 1–2) | 7.9% / **34.4** | **12.3%** / 12.0 | every 8th beam, ±2 |
| B (sites 3–4) | 8.6% / **25.8** | 9.4% / 14.0 | every 8th, ±3 |
| E (site 7) | 11.7% / **10.2** | 2.8% / 14.0 | every 8th, ±3 |

**Decision rule triggered:** H1 passes, and `conf_search` needs more readings than `free_src` in 2 of 3 groups. Per the protocol, on this hardware a learned, calibrated search does not pay, so we **write the letter (Option 2) and say so**.

## Why our search needed so many readings

In groups A and B, 45% and 27% of test requests fell back to a full 64-beam sweep. The structure chosen on source data (every 8th beam, ±2) sometimes fails even with all 8 coarse beams measured, about 12% of requests. With only 9 calibration sweeps, one such request among the 9 makes the cutoff infinite, and then every test request gets the full sweep. Choosing the structure on large source data ignored this small-sample effect.

## Exploratory (after seeing the result; not pre-registered)

`exploratory_s4.py`, outputs in `exploratory_s4/`. Same code, with the structure grid limited to every 4th beam (full-coverage failure 0–1.5%).

| Group | `conf_search` (every 4th) | Pre-registered `free_src` | Change |
|---|---|---|---|
| A | 9.2% / 12.9 | 12.3% / 12.0 | +7% readings |
| B | 9.2% / 18.2 | 9.4% / 14.0 | +30% |
| E | 11.7% / 10.2 | 2.8% / 14.0 | −27% |

Fallbacks drop to 0–12%. Even so, the calibrated search only roughly matches the best model-free search: better at site 7, worse at sites 3–4. The transfer ranker gives similar numbers (12.9 / 18.2 / 10.9 at 6+9).

## What holds, and what it means

1. **The guarantee holds for searches too.** Calibration on 9 new-site sweeps keeps misses ≤ 10% (within 2 SE) for every group, ranker and budget, and α = 0.05 / 0.2 track as expected.
2. **Tuning on other sites breaks under shift, for searches as well as lists.**
   - Model-free search tuned on source sites misses 12.3% at group A.
   - The ranker's top-k tuned on source misses 11.6–21.8% (lookup and transfer).
   - This extends the Week 5 finding (borrowed list cutoffs fail) to beam *search*. It is the strongest cross-cutting result for the paper.
3. **No efficiency win on this hardware.** The 64-beam codebook of a 16-element array is about 4× oversampled, and requests have 5–18 good beams, so a fixed coarse search is already cheap. Calibration buys validity, not fewer readings.
4. **For the TWC goal.** The measured data cannot show an efficiency gain, because this codebook makes search easy. A TWC-level efficiency claim would need narrower beams (larger arrays), which DeepSense 1–9 and 31–35 do not have. Simulation cannot replace it, because Gates 0 and 0b failed.

## Limits

Development sites only, which were used in earlier weeks. Monte Carlo SEs are optimistic because splits reuse sequences. Group A `conf_search` misses 11.4% at 16+9, within the 2-SE margin. One codebook (64 beams, 16 elements).
