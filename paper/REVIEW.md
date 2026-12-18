# Internal review of paper draft v0 (2026-12-19)

Reviewed as a strict IEEE TCCN/TWC reviewer would. Draft: `paper/main.tex` at commit 511b5f0. Claims were checked against `Week5`–`Week8` reports and code.

## Verdict

| Venue | Score (1–10) | Likely decision now |
|---|---|---|
| IEEE TCCN / TWC (full journal) | **4 / 10** | Reject or major revision |
| IEEE Wireless Communications Letters (4–5 pages) | **5.5 / 10** | Borderline: major revision |
| ICC / Globecom (conference) | **6 / 10** | Borderline accept |
| NeurIPS / ICML | **2 / 10** | Reject (method is a known conformal tool; no new theory) |

**Is it publishable?** Not yet at TCCN/TWC. The evidence is honest and the problem is real, but the method is thin and one result is partly circular. With the fixes under "Must fix" (about 3–5 weeks), a realistic target is **7/10 at TCCN** or a strong letter in WCL.

## What is strong

1. **Real problem, measured evidence.** The failure of borrowed and reweighted calibration at a new site is shown on real 60 GHz data (up to 26% misses at a 10% target). Most conformal beam-selection papers, SCAN-BEST included, test on one simulated room.
2. **Process.** Every hypothesis was pre-registered, the final test was one-shot on a held-out site with frozen code, and failures (Gate 0, window hypothesis) are kept. This is rare in the area and reviewers will value it.
3. **Clear negative result.** Weighted conformal (Tibshirani 2019, as in SCAN-BEST) does not repair site shift because P(best beam | position) changes between sites. This is a useful, citable point.
4. **Correct guarantee.** Validity at the new site does not depend on the source sites.

## Progress

- Point 1 (circular hard-request result): tested in Week 10 (pre-registered). The claim did not survive; dropped from the paper (D18), table of independent groups added, limit stated.
- Point 2 (normalised conformal): cited (Lei et al. 2018, Papadopoulos 2008, APS, RAPS); contribution reframed as the cross-site split.

- Point 3 (baselines), Week 12: ours beats APS/RAPS on list length, but **a 20-reading model-free coarse-to-fine search misses 0–0.2%**, beating every conformal list on readings. The practical claim must be reframed (decision pending).

## Must fix (a reviewer would reject on these)

1. **The hard-request result is partly circular.** "Hardest third" = farthest from any fit sweep (`Week8/confirm.py:96`, feature column 1). The method's difficulty d(x) uses exactly that feature. Reducing misses on a group the method was built to target is expected. **Fix:** report misses on strata the method does not use, e.g. range bins, blocked or low-power samples, top-1/top-2 margin quantiles held out of d(x), or day vs night. Also report a worst-stratum miss rate.
2. **The method is a known tool.** k(x) = ⌈q·d(x)⌉ is locally weighted (normalised) split conformal (Lei et al. 2018; Papadopoulos 2008), with the scale learned on other data. The draft does not cite this line of work. **Fix:** cite it, and position the contribution as (a) the cross-site decomposition (shape from source, scale from target) and (b) the measured evidence, not as a new conformal method.
3. **Baselines are weak.**
   - No adaptive-set baseline from the conformal literature, e.g. APS/RAPS or a CQR-style score on the ranker's scores, which also give variable-size lists.
   - No conditional or Mondrian conformal baseline (per-stratum cutoffs).
   - No beam-search baseline. A list of 26 beams out of 64 is 41% of a full sweep. Reviewers will ask how it compares with hierarchical or sequential search with early stopping, or with stopping inside the list once a beam is "good enough". Without this, the practical gain is unclear.
4. **One independent held-out site, one campaign.** It is stated honestly, but TCCN reviewers will still see one site as weak. **Fix:** College Ave (DeepSense 32–34), now downloading; confirm under a new locked protocol.
5. **Too short for a journal.** At 4 pages it lacks an ablation (which features matter in d(x); d from target-only vs source-only), sensitivity to α and to the 1 dB tolerance, and runtime/overhead accounting.

## Should fix

6. **Uncertainty.** Monte Carlo SE over splits that reuse sequences understates uncertainty. Add a sequence-level bootstrap or report it as "split variability".
7. **Rankers are basic.** Lookup and a small transfer net. Add one strong published position-to-beam model (e.g. the Morais et al. 2023 network) so the result does not depend on a weak ranker.
8. **Metric.** The raw power ratio includes the noise floor, so "within 1 dB" is easier for weak-signal samples. Report SNR-aware loss, or exclude noise-floor samples as a check.
9. **Budget rule is close to trivial.** c* = ⌈1/α⌉ − 1 follows from the order statistic. Present it as a practical rule with its empirical check (5 of 6 cells) rather than as a contribution.
10. **Small overclaims.** "Local calibration stayed at or below 10%": group E-lookup at 6+9 was 11.3% (within 2 SE, but say so). "Hard requests better served": only on the circular stratum (see point 1).
11. **Missing related work.** Normalised/locally weighted conformal; conformal under label shift and conditional shift; multi-source and federated conformal; DeepSense multi-modal beam prediction challenge (cross-location generalisation, scenarios 31–34).

## Minor

- Add authors and a code link; state the licence and how to rebuild the data.
- Fig. 3: say "8/9" in the panel, not only in the caption.
- Simulation paragraph: move to an appendix or cut; as written it raises questions without answering them.
- Define "sweep" and "request" once, early.

## Plan to reach about 7/10 at TCCN

| Step | Effort | Raises |
|---|---|---|
| Non-circular strata and worst-stratum miss (dev sites only; exploratory, then confirmed on College Ave) | 2–3 days | Point 1 |
| Cite and position against normalised conformal; reframe contributions | 1 day | Point 2 |
| Add APS/RAPS, Mondrian and early-stopping beam-search baselines on dev sites | 1 week | Point 3 |
| College Ave confirmation (locked protocol, one shot) | 1 week after download | Point 4 |
| Ablations, α and tolerance sensitivity, sequence bootstrap, strong ranker | 1–2 weeks | Points 5–8 |
| Expand to about 10–12 pages | 1 week | Point 5 |

Order matters: everything new must be developed on sites 1, 2, 3, 4 and 7 and frozen **before** College Ave is read, so College Ave stays a clean test.
