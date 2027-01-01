# E4 protocol (DRAFT): one-shot confirmation on College Ave (MEASURED, DeepSense 32–34)

> **Superseded by [PROTOCOL.md](PROTOCOL.md) (final, approved 2026-12-22). Kept for the record.**

**Status: DRAFT, written 2026-12-22. Not approved. Do not run.** Running it needs:
- the owner's explicit approval;
- a final version committed with any E5-dependent hypotheses filled in;
- code frozen and committed before any beam or power value of scenarios 32–34 is read.

**Why College Ave:** it is the last unseen measured campaign ([Paper2/G2/L3_AUDIT.md](../../../Paper2/G2/L3_AUDIT.md)).
- It is ≥ 539 m from every development and locked tower.
- It uses a different testbed (5, not 1).
- Only metadata has been read (blind audit).
- **One shot.** Results are reported whatever they are (kill rule K4). Nothing is retuned on it.

## 1. Sites

| Tower | Scenarios | Note |
|---|---|---|
| CA1 | 32 + 33 | Same mast (5.3 m apart). 33 drives. Night and dusk. |
| CA2 | 34 | 66–68 m from CA1. Views the same street from the opposite end. 31 drives. |

CA2 is < 100 m from CA1, so under the project rule **College Ave counts as one independent site**. CA1 and CA2 are reported separately but are not counted as two sites.

**Timestamps exist**, so arm T uses real time order. That makes it the **primary arm** here.

## 2. Frozen methods (no change after approval)

| ID | Method | Frozen from |
|---|---|---|
| P | B8 + MLP-B + conformal K, α = 0.02, x = 1 dB, n = 49. MLP pretrained on **all dev towers A, B, E** (scenarios 1, 2, 3, 4, 7) with E1 settings; last layer fine-tuned on the target's 6 earliest fit sweeps. | `BM/E1/e1.py` |
| F8 | Same ranker, fixed top-8 (16 readings) | E1 |
| C4, C8 | Coarse search (20 / 16 readings) | E1 |
| CR | P calibrated from censored top-4 reports with 1 dB differential steps (N4q1) instead of full sweeps; amortised over H = 2000 | E2 (exploratory there, **confirmatory here**) |
| M | SNR-Mondrian version of P at α = 0.10, n = 19 | E5. Included as confirmatory **only if** E5-H1 passes; otherwise descriptive. |

**Pre-check (not an outcome; abort if it fails):**
- every sample has 64 finite beam powers;
- the beam index runs 1–64;
- Set-B is the indices {1, 9, …, 57}, as on dev.

If any check fails, stop, report, and do not run the hypotheses.

## 3. Design

**Arm T (primary), revised 2026-12-22 before any College Ave beam data was read:**
- Order each tower's sequences by first timestamp.
- The **first 23 drives** form the early set: 6 fit drives plus 17 calibration drives, giving 49 calibration sweeps at ≤ 3 per drive, as on dev.
- **Test** = every sample of all later drives: 10 at CA1, 8 at CA2.
- Repeat over 200 random draws. Each draw randomises which early drives are fit and which samples are used for calibration.
- *Why the change:* the earlier "earliest 50%" rule gives only 16–17 early drives, fewer than the 23 needed, so it was infeasible.

**Arm R (secondary):** random sequence splits, 1000 splits.

**Seeds:** base 133_000. CIs from the two-level bootstrap (E0).

## 4. Confirmatory hypotheses (each tower CA1, CA2; arm T unless stated)

| ID | Statement | Pass if |
|---|---|---|
| C-H1 | Validity at a new campaign | P miss ≤ 0.02 + 2·SE at both towers |
| C-H2 | Model ordering beats coarse refinement at equal readings | F8 1 dB miss < C8 1 dB miss at both towers |
| C-H3 | Efficiency trade-off | P mean readings < 20 **and** miss ≤ C4 + 0.02 at both towers |
| C-H4 | Cheap calibration from fine reports | CR amortised readings < 20 **and** CR miss ≤ 0.03 at both towers |
| C-H5 | Validity in arm R | P miss ≤ 0.02 + 2·SE at both towers |
| C-H6 | (E5-H1 passed → included; observable-bin control only, reading cost reported) Conditional control | M: every observable bin with ≥ 5% share has miss ≤ 0.13 at both towers |

**Descriptive:**
- 2 and 3 dB KPIs, RSRP loss and SNR strata.
- A borrowed K taken from the dev towers.
- The per-calibration-draw violation rate.

## 4b. Revisions after mock reviews 1–2 (2026-12-22, before any College Ave beam data was read)

- **Confirmatory family = C-H1, C-H2, C-H3.**
  - The pass rules above decide them.
  - We also report one-sided two-level-bootstrap p-values for the three, Holm-adjusted at a family-wise level of 0.05.
  - C-H4, C-H5 and C-H6 are **secondary**. They are reported, but no headline claim rests on them.
- **Report resolution.** C-H4 uses 1 dB differential steps. That is finer than standard 3GPP L1-RSRP reporting (2 dB), so it is labelled a hypothetical fine-report mode.
- **C-H4 expectation (stated before the data):** E7 shows report noise inflates censored K to 40–57 readings on dev, so C-H4 is expected to fail if College Ave reports are noisy; it stays secondary.
- **Co-reported KPI (descriptive).** Miss with the noise floor subtracted, which dev shows is 0.024–0.037 (E6).
- **Per-draw risk (descriptive).** P_draw(miss > 0.04), compared with the dev range of 0.05–0.12.
- **One-sample-per-drive calibration (descriptive only).** The early set has only 17 calibration drives, so n = 17 < 49 and K would be all beams. That is infeasible as a primary.
- **Per-drive weighting (descriptive).** Miss with each test drive weighted equally, alongside the per-request miss.

## 5. Reporting

- Every hypothesis is reported pass or fail, with no re-runs.
- A failure of C-H1 or C-H3 is a headline limitation.
- Outputs go in `BM/E4/`. The REPORT is written the same day.

## 6. Open owner decisions before approval

1. Approve the College Ave one-shot.
2. Status of scenario 6: its metadata was loaded in Week 1 (ERRATA E14). Is it a second confirmation site, or is it retired?
3. Optional: a simulated one-shot on the locked DeepMIMO test cities. This needs a download, and after E3 (K5, too-clean simulation) its value is low. Recommend skipping.
