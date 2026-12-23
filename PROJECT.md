> **2026-12-22 audit:** read [docs/ERRATA.md](docs/ERRATA.md) and [Paper2/AUDIT/SYNTHESIS.md](Paper2/AUDIT/SYNTHESIS.md) first; several claims below are corrected.

# Power-Aware Conformal Risk Control Under Deployment Shift

**Current focus** — [Power-aware conformal risk control under deployment shift](Week4/REPORT.md). We now allow the beam list to grow or shrink and study how to split limited sweeps between learning the ranking and calibrating its size. The fixed eight-beam experiments below are the baseline.

**Direction update (2026-12-18)** — The model will see the site's building map, not only GPS. GPS alone cannot tell a model where buildings are at a new site, which is the likely reason transfer failed in Weeks 2–3. Plan: pretrain on many simulated layouts (Sionna ray tracing on OpenStreetMap buildings, including Kathmandu), deploy at real DeepSense sites with a few sweeps, and keep the miss-rate guarantee with conformal risk control. Real measured data remains the final test; simulated results are always labelled and never pooled with measured ones.

**What we are building** is a way to decide how to adapt a GPS-based wireless beam predictor at a new base station when only a few measurements are available.

## The problem in plain language

A base station can point its radio signal in 64 directions, called beams. Given a vehicle’s GPS position, our predictor recommends eight beams to try. At a new site, the antenna may face a different direction and buildings may reflect signals differently. The old recommendations can miss the strongest beam.

One **pilot sweep** measures all 64 beams at one location. If we can afford only three sweeps, should we reuse a model trained elsewhere? If we can afford 10 or 25, is a simple local map already good enough?

## What we compare

| Approach | What changes at the new site |
|---|---|
| Local lookup | Use nearby pilot measurements to recommend beams without training a model. |
| Recalibration | Correct the antenna direction and beam ordering while keeping the model weights fixed. |
| Fine-tuning | Update some existing model weights using the new measurements. |
| Retraining from scratch | Learn a new model using only the new site’s measurements. |

We give each approach the same measurement budget. On separate vehicle sequences, we measure how much signal power we lose by trying the recommended eight beams instead of searching all 64. **Lower loss in dB is better.** Zero means the eight included a strongest beam.

## What we know so far

- [Week 1](Week1/REPORT.md) studied where to collect measurements. Clustering them in one area can leave the rest of the route poorly represented.
- [Week 2](Week2/REPORT.md) found no clear advantage from transferring the single-site model over simple local lookup.
- [Week 3](Week3/REPORT.md) tested a model trained across sites. At 10 evenly spaced sweeps, recalibration alone missed the planned improvement of 0.3 dB over lookup in all three development groups.
- **The promising lead** came at just three evenly spaced sweeps. Recalibration followed by fine-tuning the last layer beat lookup by 0.37–0.64 dB across the three groups. We noticed this after reviewing the results, so it needs independent confirmation.

- [Week 5](Week5/REPORT.md) (pre-registered): with a fixed budget of 15 sweeps, local power-aware conformal lists keep the 10% miss target; a cutoff carried over from other sites misses up to 26%; power-aware scoring saves 13–18 beams; spending 6 sweeps on the ranking and 9 on calibration gives the shortest lists. Lists are still 30–40 of 64 beams.
- [Week 6](Week6/REPORT.md) (pre-registered): difficulty-aware lists (difficulty learned at other sites, guarantee from the new site's 9 sweeps) are 3–7 beams shorter at two of three site groups with the 10% guarantee intact; budget 25 gives 17–31 beams.
- [Week 7](Week7/REPORT.md) (pre-registered): a fixed list length misses 13–17% on the hardest third of requests; difficulty-aware lists bring that to 6–10% in all groups. SCAN-BEST-style feature reweighting of borrowed calibration still misses 12–20%.
- [Gate 0](Sim/gate0/REPORT.md) (pre-registered): Sionna twins of DeepSense development sites failed the realism bar; simulation is used only as a labelled stress test. The fairer [Gate 0b](Sim/gate0b/REPORT.md) (ceiling-relative) also failed: these line-of-sight routes cannot certify a ray tracer, so realism is not claimed.

## Next research decision

**2026-12-23, G5/G6 (SIMULATED):** training with GPS errors [works on the dev cities](Paper2/G5/REPORT.md). 20 more city scenes are on disk, five of them [closed for a new gate](Paper2/G6/README.md). Next: G6 protocol.

**2026-12-23, G4 (main line again, SIMULATED):** [the unseen-city model](Paper2/G4/REPORT.md) beats every rival but missed its gate (9.6% against the untrained Hybrid rule in San Francisco; 10% needed). Hybrid is the method for now. Next: train with GPS errors and many more cities, then a new gate on unused cities.

**2026-12-23, E11 (current lead):** [the best-beam label itself is unreliable](BM/E11/REPORT.md). Two drives at the same spot agree on it 18–41% of the time, which caps every position-only model at 42–64% top-1 and forces large sets for the named beam. Overlapping beams cause much of it: with 16 beams the cap is 65–89% ([E12](BM/E12/REPORT.md)). In commercial 5G with wide beams the best beam usually stands out ([E13](BM/E13/REPORT.md)). The closest papers were checked: power-based metrics are already proposed (MILCOM 2024), a measured ceiling was not found. Latest: power-aware lists are shorter than any named-beam list could be in 9 of 11 scenarios with 64 beams, 4 of 11 with 16 ([E16](BM/E16/REPORT.md)); our own covering method failed and was dropped. Now: [letter draft](paper/label/main.pdf) ([source](paper/label/main.tex), D58), a study of limits; the unseen-city model stays the goal of the later journal paper. [Outline](paper/label/OUTLINE.md); a "sweep again" method was tested and dropped ([E14](BM/E14/REPORT.md)).

**2026-12-19: reviewer-driven [research plan](docs/RESEARCH_PLAN.md); P0 approved, WCL letter is Deliverable 1 (D23)**. [P0 report](P0/REPORT.md): headline claims robust to tolerance/noise floor; borrowed cutoffs unreliable in both directions; big model training gate failed on this hardware; GHCP/OCPQ cover D2/D3; scenario 3 has ≈6.5 m GPS lag. [L2](Letter/L2_REPORT.md): all six letter hypotheses confirmed on dev towers (borrowed unreliable in both directions; GHCP degenerates at K=2). Next: L3 (College Ave audit) when data arrives. **Approved (D25): one big TCCN/TWC paper — [docs/PAPER2_PLAN.md](docs/PAPER2_PLAN.md). Now in G0 (kill tests, weeks 1–3): D4 not found in first literature pass; closest competitor Deng et al. 2611.07306; headroom pilot PASS at 128/256 beams ([Paper2/G0/REPORT.md](Paper2/G0/REPORT.md)); main risk now = can a map model reach near-oracle quality. D4 as first stated failed its kill rule (valid but loose; lists lose ground at narrow beams) — [D4_SKETCH](Paper2/G0/D4_SKETCH.md). D4′ also failed its kill rule (bound valid, 3–8× loose) → per pre-registered rule D4 becomes characterisation and target is TCCN (D28); guided adaptive search is the method candidate but needs a bounded score for 19-sweep calibration. User chose TCCN (D29). **G1 started:** cities frozen ([Paper2/G1/CITIES.md](Paper2/G1/CITIES.md)), feasibility-check protocol written; **G1-a result: NO-GO** ([Paper2/G1/REPORT.md](Paper2/G1/REPORT.md)): map model too inaccurate in unseen cities (7–40° error); scaling stopped (D31). **User decision needed on direction.** → D32 (2026-12-21): site-calibration paper. **G2-a** ([Paper2/G2/REPORT.md](Paper2/G2/REPORT.md)): per-site rule SC-PAC valid but not shorter than local calibration (D33); proved product frontier (1−α−ε)^n/(K+1) ≤ δ is the new theory candidate; College Ave downloaded and audited blind (one independent site). Literature: frontier PARTLY KNOWN (product + lower bound not found). **G2-c** ([REPORT_G2c](Paper2/G2/REPORT_G2c.md)): product certificate failed its pre-registered validity test narrowly on shifted fresh cities (D35); local calibration not per-site safe (SIMULATED V 0.21; MEASURED 12–22% of splits). Then whole-project audit (D36, docs/ERRATA.md) → reformulation adopted (D37): conformal top-K for 3GPP BM-Case1, new work in `BM/`. **E0** ([BM/E0/REPORT.md](BM/E0/REPORT.md)): corrected numbers; borrowed lacks per-site control (K2 not triggered); SNR-conditional and order-shift failures of local calibration; coarse4 dominates lists. **E1** ([BM/E1/REPORT.md](BM/E1/REPORT.md)): 8 measured beams + small NN + conformal K reach 1–2% miss at ~15 readings (coarse 16-reading search 6–10%; 20-reading search ~0%); K1 not triggered; calibration's value is per-site adaptation. **E2** ([BM/E2/REPORT.md](BM/E2/REPORT.md)): calibration from top-N reports stays valid; pre-registered primary was degenerate (our error) and failed cost tests → efficiency claim limited to "given a calibrated cell"; fine-report variant promising but exploratory. **E3** ([BM/E3/REPORT.md](BM/E3/REPORT.md), SIMULATED 51 towers): E1 trade-off and model-beats-coarse replicate; K5 triggered (sim heterogeneity claims dropped); sim still too clean. **E5** ([BM/E5/REPORT.md](BM/E5/REPORT.md)): per-bin control holds but costly at n=19; tower E near-floor failure not fixed. **E4** College Ave one-shot DONE ([BM/E4/REPORT.md](BM/E4/REPORT.md)): validity and ranking gain confirmed; readings trade-off passed but p = 0.0505; phone-report calibration failed; borrowed K was valid there and fixed top-8 beat conformal K. **E6/E7** (reviewer asks): borrowed and pooled K fail at tower E in BM-Case1; guarantee is average-over-draws (per-draw 5–12% > 2α); readings saving needs oversampled codebook and full-sweep calibration (noisy reports → 40–57 readings). Paper draft v1 + 2 mock reviews in `paper/bm/`. **Review 3** ([BM/REVIEW3/REVIEW.md](BM/REVIEW3/REVIEW.md)): DO NOT SUBMIT; simple searches at 14–17 readings remove most of the gain, fine-tuning hurts, untuned ranker looked like the best lead. **E8** ([BM/E8/REPORT.md](BM/E8/REPORT.md)): it failed its gate at all dev towers; a 13-reading interpolation search wins. Next per protocol: negative evaluation paper, outlined in [paper/eval/OUTLINE.md](paper/eval/OUTLINE.md); first gaps are prior work and stronger learners. **E9** ([report](BM/E9/REPORT.md)): "it depends", so that paper is stopped. **Review 4** ([review](BM/REVIEW4/REVIEW.md)): return to the original question, borrowed against local calibration, with reading noise added. **E10** ([report](BM/E10/REPORT.md)): local calibration survives noise, but borrowing is unsafe at one tower only, and a simple search is better at all three. No main claim is left on this data. User decision needed: technical report, or new measured sites.: P0 audit of literature, data, time order and headroom before any new method; candidate theories D1–D5 each gated by novelty and feasibility.

**2026-12-19: CONFIRMED on locked site 8/9** ([Week8 report](Week8/REPORT.md)): 8.8% misses, lists 26.4 vs 34.9 beams, hard-request misses 13.4% vs 19.8% (single independent site). Next: write the paper; optional new unseen data for multi-site confirmation.

**2026-12-19, Week 10:** on groups the method does not use, difficulty-aware lists do not lower worst-group misses (one fixed length misses up to 20% in some groups; ours too). Claim narrowed to validity + shorter lists (D18). **Week 11:** per-group calibration by tower distance cuts worst-group misses (to 11–16%) but needs 6+19 sweeps and about 40-beam lists: a stated trade-off. College Ave (DeepSense 32–34) downloading for a second confirmation site.

**2026-12-19, Week 12 and target (D21):** model-free coarse search (20 readings, about 0% misses) beats every conformal list on readings. Target is now IEEE TWC: a guaranteed coarse-to-fine search ([Week 13 protocol](Week13/PROTOCOL.md), approved), a budget-split theorem, and College Ave as a second real site. If Week 13 does not beat source-tuned model-free search by 30%, fall back to a WCL letter. **[Week 13](Week13/REPORT.md): guarantee holds for searches, but no readings win; the decision rule moves the paper to the letter (D22).** Source-tuned searches miss up to 12–22% at a new site.


Test whether a model trained elsewhere helps most when measurements are scarce, and when local lookup becomes sufficient. Agree on the primary comparison, success threshold and analysis before evaluating new sites. A reliable decision rule remains the goal.

## Records

Research log: [docs/LOG.md](docs/LOG.md). Decisions: [docs/DECISIONS.md](docs/DECISIONS.md). Data: [docs/DATA.md](docs/DATA.md). Related work: [docs/LITERATURE.md](docs/LITERATURE.md). Agent rules: [CLAUDE.md](CLAUDE.md).

## Before changing code or running experiments

1. Read the [current protocol](Week3/PROTOCOL.md) and [results](Week3/REPORT.md). The [README](README.md) covers setup and data sources.
2. Keep DeepSense scenarios **5, 6, 8 and 9 locked** until the confirmation protocol is finalized. Keep sequences separate and group scenarios that share a base station.
3. Preserve prior results and report failed comparisons. Label simulations separately from measured DeepSense data.
