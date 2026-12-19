# G1-a report: early map-model feasibility check (SIMULATED)

**Run:** 2026-12-20, 453 s on the M1 (training on the MPS GPU with CPU fallback for one operation).
**Protocol:** [PROTOCOL.md](PROTOCOL.md), committed before code (86bb82b).
**Data:** DeepMIMO v4, 28 GHz, 64-element ULA, 256 beams. Downloads approved by the user: 6 cities, about 192 MB.

## Setup in one paragraph

- **Training data:** 18 towers in 6 US cities (New York, Phoenix, Chicago, Houston, Philadelphia, Santa Clara), 178,644 user positions.
- **Model:** a building-map CNN that samples features along the tower-to-user ray, plus an MLP, giving 256 beam scores. Sizes were 0.29, 1.03 and 3.86 M parameters. The largest was chosen on held-out tiles of the training cities.
- **Comparisons:**
  - a position-only network of the same size class;
  - lookup on 19 extra local sweeps;
  - the best model-free search.
- **Test:** 6 towers in 2 unseen cities (San Francisco A, Columbus), 100 splits each: 6 fit + 19 calibration + up to 300 test, with tiles kept disjoint.

## Result: **NO-GO** under the pre-registered rule

| | Columbus | San Francisco A |
|---|---|---|
| Model-free best search: readings / miss | 31.5 / 8.2% | 39.5 / 10.8% |
| **Map model (fine-tuned) + guided search: readings / miss** | **24.4 / 10.0%** | **37.5 / 12.0%** |
| Saving vs model-free | **23%** (needs 30%) | **5%**, and miss is above α + 2 SE |
| Beats position-only model | yes (28.8) | yes (39.1) |
| Lookup on 19 local sweeps + guided search | **15.4** (51% saving) / 9.1% | 31.0 / 11.4% |
| Map model without fine-tuning: fallback share | 88% | 92% |
| Calibrated list with map model (readings) | 118 | 168 |

- **Gate:** GO needs at least 30% at both cities. WEAK needs at least 15% at both, or at least 30% at one. Neither holds: San Francisco gives 5% with too many misses. Result: **NO-GO**.
- **Pre-registered consequence:** stop scaling, and the decision returns to the user.

## Why (diagnosis)

1. **The model is far from the accuracy needed.**
   - Median direction error of the best beam is 7–40° across the 6 towers, with a 90th percentile of 25–83°.
   - D4 check F1 says about 2–5° is needed at 256 beams.
   - The map clearly helps: held-out loss is 3.36 vs 4.71 for position only, and the error is lower at 5 of 6 towers.
   - But it is not close. Top-1 accuracy is 0–4%.
2. **Local data beats the city-trained model.** Lookup on 19 extra local sweeps saves 51% at Columbus, where the map model saves 23%. At a new tower, a few local measurements are worth more than six cities of pretraining.
3. **Calibration slips when choices are made on the same 19 sweeps.**
   - At San Francisco even the model-free search misses 10.8% (cal-chosen structure).
   - Guided search misses 11.4–12.0% (cal-chosen fallback switch).
   - The protocol's pre-listed fix (a 9 + 10 decision/calibration split) applies to any future method.
4. **Limits of this check:**
   - only 6 training cities, all US;
   - 4,000 training steps;
   - one architecture;
   - the user grid includes many hard NLoS points.
   - A larger effort *might* close part of the gap. Nothing here shows it would close a 3–8× error gap.

## What it means for the paper (reviewer view)

- The "big map model to new city" claim (C2 as planned) is **not supported at this stage**. Scaling to 40 cities on hope would break the plan's own rule.
- These results **are** still consistent and useful:
  - **local calibration and local data win at a new site**, in simulation as on real towers;
  - the map adds information over position;
  - guided search works when the model is good enough (lookup-19 case).
