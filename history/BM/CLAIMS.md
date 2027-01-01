# Claims ledger after E0–E7 (2026-12-22)

Every claim the paper may make, with its evidence and its limits. Anything not listed here may not be claimed.

- **MEASURED** = DeepSense development scenarios 1, 2, 3, 4, 7 (development evidence), plus Week 8 for scenarios 8/9.
- **CONFIRMATORY** = E4, the one-shot run on College Ave (DeepSense 32–34), one unseen measured site.
- **SIMULATED** = E3, labelled, never pooled with measured data.

> **2026-12-22, Review 3 ([REVIEW3/REVIEW.md](REVIEW3/REVIEW.md)): claims 3 and 4 are SUSPENDED and the draft must not be submitted.** Simple searches never tested before (every 5th beam ± 2) miss 0.1–0.7% at 17 readings at every tower. A plain grid of every 4th beam ties our ranking at 16 readings at College Ave. The 6-sweep fine-tuning in the frozen method raises misses at all dev towers. The evidence is exploratory, but it is enough to stop making these claims.
>
> **2026-12-23, E8 ([E8/REPORT.md](E8/REPORT.md)): the untuned network also failed its gate** at all three dev towers against the best simple search (saving +1.0 / +1.8 / −7.5 readings; 2 needed). Claims 3 and 4 are **withdrawn as general claims**. What remains, on dev only: at 9–12 readings the network is far better at towers A and B, and far worse at E.

> **2026-12-23, E9 and Review 4 ([REVIEW4/REVIEW.md](REVIEW4/REVIEW.md)):** no claim about which method reads fewer beams may be made in general. Networks save 2–3 readings at A and B and none at E, in noise-free replay only. **Best-supported claim now, exploratory:** a list length borrowed from other towers misses the 2% target for 35 of 57 learners at E and 16 of 45 at A (worst 17.9%), while local calibration never missed by more than 2.3%. Three towers, related learners. All miss rates are noise-free replays (ERRATA E23).

> **2026-12-23, E10 ([E10/REPORT.md](E10/REPORT.md)), with 0.2 dB reading noise:** "borrowing is unsafe" is **withdrawn as a general claim**. It fails clearly at one tower only (E: 15 of 24 networks, worst 8.9%). Local calibration stays safe, but at every tower a 13-reading search without training misses less and reads less. **No main claim is left that this data supports.**

## The paper in one sentence

At a new mmWave cell, a small model that reads 8 of 64 beams, with a conformally calibrated top-K, keeps a per-tower miss guarantee under realistic feedback and drive-order shift. It finds a beam within 1 dB far more often than coarse search at equal readings. It does not beat a 20-reading coarse search on reliability, and its saving holds **given a calibrated cell**.

## May claim

| # | Claim | Evidence | Caveat |
|---|---|---|---|
| 1 | Borrowing calibration from other towers gives no per-site control: too loose at one tower, too tight at another — for GPS lists (both rankers) and for BM-Case1 top-K | E0-H1: lookup B 0.137 / E 0.048; transfer A 0.058 / B 0.148. E6-A: BM-Case1 tower E 0.054 (2.7× α), A/B ~42 vs ~15 readings | MEASURED dev, 3 towers; A/B direction partly mechanical at α=0.02 (E6 M2); not supported in simulation (K5). **E4: borrowed K was valid at College Ave** (0.0051 / 0.0013 at ~18.6 readings), so BM-Case1 under-protection rests on tower E alone. Say "no assurance", not "fails" |
| 2 | Local conformal K keeps the miss target per tower | **E4 C-H1 CONFIRMED** (0.0156 / 0.0074), C-H5 PASS; E0-H2, E1-H5 (tower level), E3-H3 (51 simulated towers) | Marginal over calibration draws; block-exchangeable calibration |
| 3 | At equal readings, model ordering after 8 measured beams beats coarse refinement | **E4 C-H2 CONFIRMED** (0.0086 vs 0.0216; 0.0022 vs 0.0125); E1-H3: 0.3–1.4% vs 6–10% at 16 readings (s1–s4); E3-H5: 50/51 simulated towers | Fails at the low-SNR tower (s7). 1 dB miss only: at College Ave coarse search is no worse in mean loss, and floor-subtracted misses tie at CA1 |
| 4 | Trade-off vs coarse4: about 15 readings at 1–2% miss vs 20 readings at about 0% | E1-H1 (4/5), E3-H4 (78% of towers); E4 C-H3 rule passed (15.3 / 16.0 readings) but Holm p 0.0505, **not statistically established** | **Not** a matched-KPI win; holds only for the 4×-oversampled codebook — on a 16-beam codebook no readings gain (E6-C FAIL), only reliability gain |
| 5 | Calibration adapts K per site where a fixed K fails | E1: s7 fixed top-8 misses 5.3%, conformal holds 2.0% | One tower. **At College Ave fixed top-8 missed less than conformal K at about equal readings** (E4), so the value is insurance at hard sites |
| 6 | The guarantee survives drive-order shift for the E1 method | **E4 C-H1** (real time order); E1-H4, E2-H4, E5-H4 | E4 order is within one session (gaps of 25–105 s); no timestamps on dev data |
| 7 | Calibration from censored top-N reports stays valid (conservative by construction) | E2-H1, E2-H5 (lemma, 0 violations in 7.9M); E7-A: still safe with 1–3 dB report noise | Cost: with σ=2 dB report noise lists grow to 40–57 readings (E7) — safe but not cheap; E4 C-H4 FAIL (26.1 / 22.9 amortised) |
| 8 | Marginal coverage hides SNR-dependent misses | E0-H4 (E ≥ 6 dB 0.179, E 3–6 dB 0.152, B ≥ 6 dB 0.123); E5 (E 3–6 dB 0.145 even under Mondrian); E6 floor-subtracted miss 0.024–0.037 | Thin bins |
| 9 | Per-observable-bin (Mondrian) K keeps per-bin miss ≤ α + 0.03 with 19 sweeps | E5-H1, E4 C-H6 | Only via a conservative rule; costs +9–19 readings (E5-H3 FAIL) |
| 10 | The 2% target holds on average over calibration draws; one sample per drive is equally valid at no extra cost | E6-B1, B-H1 | Per-draw P(miss>4%) 5–12% (E4: 8% / 1.5%); floor-subtracted miss above α |

## May NOT claim

- That calibration from realistic (noisy) reports is cheap (E7-A: 40–57 readings at σ = 2 dB).
- That pooling source sites with local calibration fixes borrowing (E7-B: tower E 0.029, A/B +18–20 readings).
- A readings saving on a non-oversampled codebook (E6-C: 11–14.5 vs 10 readings).
- Per-draw (PAC) control at the 49-sweep budget (E6-B: P(miss > 2α) is 5–12% per draw; PAC needs ≥ 57 sweeps).
- That the method is more efficient than coarse search at matched reliability (E1 M1; ERRATA E1).
- That it is cheaper once calibration probes are counted (E2-H3 FAIL; pre-registered: "given a calibrated cell").
- That calibration from top-4 reports with 1 dB steps is cheap. It looked cheap on dev (E2, exploratory) and **failed in E4** (C-H4).
- That borrowed calibration usually fails (E4: valid at College Ave).
- That conformal K beats a fixed top-8 in general (E4: it did not).
- That the ranking lowers mean power loss against coarse search (E4).
- That the readings trade-off (claim 4) is statistically confirmed (E4: p = 0.0505).
- Day-to-day time stability (E4 arm T is within one session).
- Any simulation-based heterogeneity across sites (K5, E3).
- That the simulation is DeepSense-like: the floor reference was about 35 dB too low (E3 M1).
- True-SNR conditional control, or a fix for tower E's near-floor failure (E5 M3).
- That the data-rate gain is significant (≤ 2.5%, depends on the SNR definition).
- Anything from G2 or the PC theory as a headline. G2 numbers are provisional (ERRATA E9), and the product frontier is supporting theory only.

## New lead (E11, 2026-12-23)

- **Label ceiling:** no position-only model can exceed 0.42–0.64 top-1 on DeepSense, and any 90% set for the named beam needs 2.0–4.6 beams on average. With 16 beams the ceiling is 0.65–0.89 and the set floor 1.0–1.9 ([E12](E12/REPORT.md)); always quote both. Not for wide SSB beams in commercial 5G, where only 11–23% of reports have two beams within 1 dB ([E13](E13/REPORT.md)). Frozen repeat held in 6 of 6 scenarios ([E11/REPORT.md](E11/REPORT.md)). Limits: one dataset, oversampled codebook, GPS error included, sites used before for other questions.
- **List floor (E16):** any position-only list containing the named beam needs (1-a)²/R2 beams on average; the like-for-like power-aware list (P-named) was below that in 8 of 11 scenarios with 64 beams (post hoc), 4 of 11 with 16 beams, and 4 of 11 at a 5% miss target or 0.5 dB tolerance (E17). Fixed-length version of the floor: Sason and Verdú 2018. Near-optimal beam sets themselves are prior work.
- **Not claimed:** that models are at the ceiling; a sensor-independent ceiling for driving cars; that nobody has reported this (quick search only).

## Still needed for a journal paper

1. ~~E4: one-shot College Ave confirmation~~ **Done** ([E4/REPORT.md](E4/REPORT.md)). College Ave is no longer unseen.
2. **Scenario 6 decision:** use it as a second confirmation site, or retire it.
3. **Paper text:** rewrite `paper/` around this ledger. Every number must trace to a committed REPORT.

## Venue fit now (honest)

| Venue | Fit |
|---|---|
| IEEE WCL | Short version of claims 1–5 |
| IEEE TMLCN | Claims 1–10 with E4 (done) |
| IEEE TCCN / TWC | E4 passed its rules; a second independent measured site is still wanted |
| ICML / NeurIPS | Not a fit |
