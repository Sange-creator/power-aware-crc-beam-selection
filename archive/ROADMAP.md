# Recalibrating or Retraining a Beam Predictor at a New Site

**Decision to study** — Can a few full sweeps tell us which cheap repair works, and when a neural update earns its cost?

## Mental map

    Old roads → train once → save source predictor and beam codebook
                                     ↓
    New road → 10 full sweeps → compare held-out pilot losses
                    │
                    ├─ Already good → keep the original eight
                    ├─ Smooth drift → shift eight together with position
                    ├─ Two plausible directions → cover both with eight total
                    └─ Unclear → try 15 more sweeps, then compare fine-tuning
                                     ↓
    Lock choice → evaluate on separate drives → report loss, failures and cost

This is the proposed decision tree. Only the two middle repairs have been compared by the new selector. The extra sweeps and neural branch still need testing.

## What one example looks like

At a GPS location the radio scans 64 directions. The predictor recommends eight. If the strongest measured beam is −60 dBm and our best of eight is −62 dBm, we lost 2 dB. Lower is better. A pilot here means one full sweep, so 10 and 25 cost 640 and 1,600 beam readings. The other 56 powers at test time are for offline scoring only. Eight readings instead of 64 does not imply an eightfold end-to-end speedup.

If the source predicts beam 30 and the best beam is 35, the error is +5. If errors alternate between +5 and −5, averaging points back at 30. Keep candidates near 25 and 35 instead. If the error grows steadily with position, move one group with the vehicle. These arguments require physically ordered beam indices. Check angle order and edge behavior before using measured data.

## Evidence ledger

The earlier ChatGPT discussions “Explain Paper Methods and Gaps” and its branch set the title and emphasized small experiments, professor-readable evidence and measured transfer. Discovery02 reportedly compared DeepSense 1→3 and 1→7 with opposite outcomes against fine-tuning. Treat those as development data. The raw passes and Discovery02–04 are absent here. Verify the original method, splits and overlap before citing those results.

Discovery05 uses an equation, random positions and a synthetic two-path channel. All three rerun CSVs matched exactly. The 600 seeds span three experiments, not 600 independent sites. At 25 pilots screening reduced deployments from 800 to 407 with the same 800 successes, but raised mean loss from about 2.6 to 4.51 dB. Screening still fits models.

## New exploratory run

200 additional seeds (2200–2399), six constructed conditions each, 600 disjoint test points per condition. Each cell is mean loss in dB capped per point at 20. Success requires a run mean ≤1 dB.

|Condition, 25 pilots|Frozen|Linear shift|Two centers|Pilot choice|
|---|---:|---:|---:|---:|
|Constant offset|13.732|0.000|0.000|0.000|
|Balanced switching|13.725|11.240|0.003|0.003|
|80/20 switching|13.722|4.156|0.023|0.075|
|Smooth slope|7.051|0.000|5.491|0.000|
|Small shift|0.001|0.000|0.000|0.000|
|Stable|0.000|0.000|0.000|0.000|

Linear fits error versus position. Two centers repeatedly split errors at the midpoint of two group means and rank 64 beams by distance to the nearer center. Pilot choice hides one pilot at a time, fits both repairs on the rest and picks lower mean hidden loss, favoring linear on ties. It uses no test labels for selection. I designed this comparison after inspecting the same seeds, so it needs independent confirmation.

At 10 pilots the selector passed 1,134/1,200 cases. At 25 it passed 1,196. Linear passed 800 at either budget. The warning is the 80/20 case at 10 pilots. Always splitting passed 188/200 versus 140 for selection. If the rare direction occurs independently 20% of the time, a sample of ten misses it entirely about 11% of the time. That alone cannot explain all failures. Audit ties and single rare observations first.

## Implementation order

1. **Stress test first, CPU.** Freeze current code. Log ties, rare counts, and wrong choices. Vary switching probability, separation, noise, clustered pilots and curved drift on unused seeds. Compare against a fixed wide-spaced list, greedy pilot coverage, nearest neighbors and a combined slope plus two-center repair. Drop the selector if a simpler fixed strategy matches it. Never use the simulated condition name as an input.
2. **Measured data audit.** Start with [DeepSense](https://deepsense6g.net/position-aided-beam-prediction/). Record site, pass, time, base station pose, relative GPS, ordered powers, units and codebook. Check missing values, orientation, synchronization, duplicated drives and compatibility. Reserve unseen compatible sites before tuning. Split whole drives into adaptation, independent calibration and test. Random nearby points can leak route information. If only one site is available, claim route transfer only.
3. **Train once.** Reuse a verified source checkpoint if available. Otherwise train a small two-hidden-layer network (64 units each) from relative position to 64 beam scores on source drives only. Save scaler, weights and source validation results. Compare native top eight against contiguous eight around the peak. Use the same source peak for both repairs. Recalibrating a confidence cutoff changes when we intervene, while correcting beam indices changes where we look. Report separately.
4. **Fair comparison.** Give each method the same nested 10/25 target sweeps. Include frozen, constant shift, linear, two centers, local lookup, last-layer update, full fine-tuning and target-only scratch training. Choose learning rates and stopping rules on development roads. A fully labeled target model is a separate reference. Count all trial fits, extra calibration sweeps, wall time and memory. Do not select a method using test results.
5. **Decision gate.** Report paired mean loss, uncapped tail loss, worst site, fraction meeting 1 dB, update count and total cost. Show each site separately and resample whole drives for uncertainty. Compare against the best fixed policy chosen on development data. If neural updates never help, report that boundary. If evidence is inconsistent, narrow the conclusion. Check literature on few-shot adaptation, multi-modal beam lists and transferability before claiming novelty.
6. **Kathmandu simulation in parallel once MATLAB is available.** Pilot a short section of a real road such as Pulchowk Road in Lalitpur, Kathmandu Valley. For Kathmandu city use a segment of Durbar Marg. Save dated OSM geometry with attribution, inspect missing heights, document assumed materials and a hypothetical tower location, height and orientation. Start with 20 positions and one reflection. Use [Site Viewer](https://www.mathworks.com/help/comm/ref/siteviewer.html) and [ray tracing](https://in.mathworks.com/help/comm/ref/rfprop.raytracing.html). Match measured frequency and which end sweeps. For each position combine complex paths with array responses and phase, then project onto 64 codebook vectors and square magnitudes. Avoid counting array gains twice. Check a clear line of sight against geometric angle, flag no-path samples and vary height/material assumptions. Hold out entire streets and towers. Label every output simulated. Never pool with measured results.

## Work split and reproduction

I handle scripts, data checks, run logs, comparisons, plots and drafts. Your review is most useful for confirming physical assumptions and explaining one failure example before we commit to a claim. No GPU purchase is justified for this stage. M1 with 8 GB ran these experiments. Benchmark the small network on CPU first. MATLAB was not found in /Applications. Check toolbox access before scheduling the optional simulation.

Run from this folder with Python, NumPy, pandas and PyTorch. Run python3 split.py followed by python3 select_rule.py. The scripts read the reviewed generator from Discovery05/test.py and depend on its exact formatting. Original reruns are in replay. The two new CSVs contain paired per-seed results.
