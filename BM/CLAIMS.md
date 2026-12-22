# Claims ledger after E0–E5 (2026-12-22)

Every claim the paper may make, with its evidence and its limits. Anything not listed here may not be claimed.

- **MEASURED** = DeepSense development scenarios 1, 2, 3, 4, 7 (development evidence), plus Week 8 for scenarios 8/9.
- **SIMULATED** = E3, labelled, never pooled with measured data.

## The paper in one sentence

At a new mmWave cell, a small model that reads 8 of 64 beams, with a conformally calibrated top-K, keeps a per-tower miss guarantee under realistic feedback and drive-order shift. It finds a beam within 1 dB far more often than coarse search at equal readings. It does not beat a 20-reading coarse search on reliability, and its saving holds **given a calibrated cell**.

## May claim

| # | Claim | Evidence | Caveat |
|---|---|---|---|
| 1 | Borrowing calibration from other towers gives no per-site control: too loose at one tower, too tight at another — for GPS lists (both rankers) and for BM-Case1 top-K | E0-H1: lookup B 0.137 / E 0.048; transfer A 0.058 / B 0.148. E6-A: BM-Case1 tower E 0.054 (2.7× α), A/B ~42 vs ~15 readings | MEASURED dev, 3 towers; A/B direction partly mechanical at α=0.02 (E6 M2); not supported in simulation (K5) |
| 2 | Local conformal K keeps the miss target per tower | E0-H2, E1-H5 (tower level), E3-H3 (51 simulated towers) | Marginal over calibration draws; block-exchangeable calibration |
| 3 | At equal readings, model ordering after 8 measured beams beats coarse refinement | E1-H3: 0.3–1.4% vs 6–10% at 16 readings (s1–s4); E3-H5: 50/51 simulated towers | Fails at the low-SNR tower (s7) |
| 4 | Trade-off vs coarse4: about 15 readings at 1–2% miss vs 20 readings at about 0% | E1-H1 (4/5), E3-H4 (78% of towers) | **Not** a matched-KPI win; holds only for the 4×-oversampled codebook — on a 16-beam codebook no readings gain (E6-C FAIL), only reliability gain |
| 5 | Calibration adapts K per site where a fixed K fails | E1: s7 fixed top-8 misses 5.3%, conformal holds 2.0% | One tower |
| 6 | The guarantee survives drive-order shift for the E1 method | E1-H4, E2-H4, E5-H4 | No timestamps on dev data (seq_index order) |
| 7 | Calibration from censored top-N reports stays valid (conservative by construction) | E2-H1, E2-H5 (lemma, 0 violations in 7.9M); E7-A: still safe with 1–3 dB report noise | Cost: with σ=2 dB report noise lists grow to 40–57 readings (E7) — safe but not cheap |
| 8 | Marginal coverage hides SNR-dependent misses | E0-H4 (E ≥ 6 dB 0.179, E 3–6 dB 0.152, B ≥ 6 dB 0.123); E5 (E 3–6 dB 0.145 even under Mondrian); E6 floor-subtracted miss 0.024–0.037 | Thin bins |
| 9 | Per-observable-bin (Mondrian) K keeps per-bin miss ≤ α + 0.03 with 19 sweeps | E5-H1 | Only via a conservative rule; costs +9–19 readings (E5-H3 FAIL) |
| 10 | The 2% target holds on average over calibration draws; one sample per drive is equally valid at no extra cost | E6-B1, B-H1 | Per-draw P(miss>4%) 5–12%; floor-subtracted miss above α |

## May NOT claim

- That calibration from realistic (noisy) reports is cheap (E7-A: 40–57 readings at σ = 2 dB).
- That pooling source sites with local calibration fixes borrowing (E7-B: tower E 0.029, A/B +18–20 readings).
- A readings saving on a non-oversampled codebook (E6-C: 11–14.5 vs 10 readings).
- Per-draw (PAC) control at the 49-sweep budget (E6-B: P(miss > 2α) is 5–12% per draw; PAC needs ≥ 57 sweeps).
- That the method is more efficient than coarse search at matched reliability (E1 M1; ERRATA E1).
- That it is cheaper once calibration probes are counted (E2-H3 FAIL; pre-registered: "given a calibrated cell").
- That calibration from top-4 reports with 1 dB steps is cheap. This is **exploratory** (E2); it is confirmatory only in E4.
- Any simulation-based heterogeneity across sites (K5, E3).
- That the simulation is DeepSense-like: the floor reference was about 35 dB too low (E3 M1).
- True-SNR conditional control, or a fix for tower E's near-floor failure (E5 M3).
- That the data-rate gain is significant (≤ 2.5%, depends on the SNR definition).
- Anything from G2 or the PC theory as a headline. G2 numbers are provisional (ERRATA E9), and the product frontier is supporting theory only.

## Still needed for a journal paper

1. **E4: one-shot College Ave confirmation**, with the frozen E1/E2/E5 methods. The draft is in [E4/PROTOCOL_DRAFT.md](E4/PROTOCOL_DRAFT.md) and needs owner approval.
2. **Scenario 6 decision:** use it as a second confirmation site, or retire it.
3. **Paper text:** rewrite `paper/` around this ledger. Every number must trace to a committed REPORT.

## Venue fit now (honest)

| Venue | Fit |
|---|---|
| IEEE WCL | Short version of claims 1–5 |
| IEEE TMLCN | Claims 1–9 plus E4 |
| IEEE TCCN / TWC | Need E4 to pass and ideally a second independent measured site |
| ICML / NeurIPS | Not a fit |
