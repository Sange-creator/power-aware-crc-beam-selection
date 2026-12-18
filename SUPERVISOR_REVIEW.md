# Supervisor review and plan

Written 2026-12-18 after reading archive/ROADMAP.md, Discovery05/07, Week1, Week2 and rerunning Week1 and Week2.

## 1. Verdict

You have a sound instinct and a good small toolkit, but **no paper yet**. There is no manuscript, no multi-site result, and the one real transfer test (Week2) says the model you trained gives no head start at new sites. That is a finding, not a failure, but it changes what paper you can write.

Venue honesty:

- **ICML 2027** (full paper 22 Jan 2027): not realistic. Five weeks, no new ML method, no theory, one dataset family. A wireless-only empirical study is also a poor fit for ICML reviewers.
- **IEEE Transactions on Wireless Communications / Communications / JSAC (Q1):** realistic in about 3 to 4 months if the plan below works.
- **IEEE Wireless Communications Letters (short, Q1):** realistic as a first, safer paper in about 6 to 8 weeks.
- **NeurIPS 2027 or ICML 2028:** only possible if you add a real ML contribution (Section 4, option C). Check the deadline when it is announced.

Nobody can promise acceptance. What you control is the evidence.

## 2. Review: what is solid and what is not

### Solid

- Whole-drive splits and careful leakage thinking (Week1, Week2).
- Reproducible scripts; Week1 and Week2 reruns match.
- You separated "poor coverage" from "bad predictor", which is a real insight.
- The GPS calibration bug was found and fixed instead of hidden.
- Honest limits sections.

### Problems a reviewer will find

1. **No single thesis.** The title asks "recalibrate or retrain?" but the strongest findings are about pilot placement and lookup. Pick one claim.
2. **Synthetic studies are circular.** Discovery05/07 build errors (shift, slope, switching) and then show fixes for exactly those shapes work. Real data showed these fixes fail (Week2: shift, affine, linear, two-centre all lose to lookup). Treat the synthetic work as motivation at most, or drop it.
3. **Too few independent sites.** Scenarios share base stations: 1 and 2, 3 and 4, 8 and 9. Week2 had two independent targets. Top venues expect many sites or a second dataset.
4. **Weak source model.** One source site is a weak test of "pretraining". The conclusion "pretraining adds nothing" is only about that source.
5. **Source validation is leaky.** Validation drives share the road with training drives (0.001 dB). The early-stopping point and fine-tune settings are therefore not trustworthy.
6. **Position input is not site-invariant.** Metres from the base station ignore array orientation. Week2 showed rotating the input fixes one site. The model is being blamed for a representation problem.
7. **Choices made after peeking.** Several design choices were made after viewing the same sites. Development sites 3, 4, 7 are now used up. Scenarios 5, 6, 8, 9 are the only clean ones, and my one diagnostic over all scenarios touched them lightly (within-site lookup only, not for any method choice).
8. **Metric.** Raw dB ratio includes the noise floor and is not the community's usual measure. Report top-1 and top-k accuracy and the noise-subtracted loss too.
9. **Statistics.** Three seeds, no multiple-comparison control, bootstrapping over drives is right but drives within a site are not independent of each other in time. Report per-site results first, pooled ones second.
10. **Novelty not established.** Close work exists: fine-tuning with 5% target data on ray-traced sites ([arXiv:2503.14287](https://arxiv.org/abs/2503.14287)), few-shot in-context adaptation from 19 samples on simulated data ([arXiv:2611.07306](https://arxiv.org/abs/2611.07306)), and the real-GPS baseline paper ([arXiv:2205.09054](https://arxiv.org/abs/2205.09054)). I read abstracts and summaries only, so a full literature review is still needed.
11. **Cost claims.** "Eight beams instead of 64" does not mean an eightfold end-to-end speedup. Your pilot cost accounting is good; keep it.
12. **Housekeeping.** Nothing is committed; results exist in zips and folders; Discovery01 to 04 are missing and cannot be cited.

## 3. Choose the thesis

Three candidate theses, from safest to most ambitious:

- **A. Benchmark / measurement paper.** "How well do position-to-beam models transfer across real sites, and how many sweeps are needed?" Many sites, many methods, careful protocol, tail-risk reporting. Fits IEEE TWC, JSAC, Communications Magazine. Valuable even if the answer is "just use lookup".
- **B. Method paper (recommended core).** "Site-invariant representation plus a few-parameter calibration." Express position as range and bearing from the base station, then estimate a small number of site parameters (array yaw, mirroring, bearing offset, maybe range scale) from at most 25 sweeps and feed them to a model pretrained on many sites. Week2 gives evidence this is the right physical lever: rotating the input was the only repair that helped. Beats lookup at low sweep counts, if it works, is a publishable and practical claim.
- **C. ML-flavoured add-on.** "When to adapt" with guarantees: a risk-controlling or conformal rule that decides, from a few sweeps, between keeping the source model, calibrating, or collecting more, with a bound on the chance of exceeding 1 dB. Needs proofs and clear assumptions. This is what could lift it toward an ML venue.

Recommendation: do A's evaluation protocol, B as the method, and add C only if B works and time allows. That gives one paper with a clear arc: *the problem is real, simple baselines are strong, a physics-based calibration beats them, and here is when to trust it.*

## 4. Step-by-step plan, with gates

Weeks are rough and start now.

### Phase 0: Hygiene (week 1)

- Done 2026-12-18: current state committed and tagged `v0-exploration`.
- One repo layout: `data/`, `src/`, `configs/`, `experiments/`, `paper/`. Discovery folders moved into `archive/` (done).
- One command reproduces any table (`make table1`). Fixed seeds, saved configs, versions pinned.
- Experiment log: a table of every run, config and result. Use a tool like Weights & Biases or MLflow, or a simple CSV.
- Write a **pre-registration** file: hypotheses, methods, metrics, site split, decision rules, before running. Week2/PROTOCOL.md is a good start.
- Data audit: confirm calibrated GPS, base station coordinates, codebook and array facing for every scenario; remove the loader's assumptions that are unchecked. Record what is verified and what is assumed.

Deliverable: clean repo and data audit. Gate: a stranger can rerun Week1 and Week2 results in one command.

### Phase 1: Data and splits (weeks 1 to 3)

- Define sites by distinct base station position, not by scenario number.
- Hold out sites, not drives. For example, leave-one-site-out across independent sites, with 5, 6 and one of 8/9 kept as the final locked test and never touched until the end.
- Fix a validation scheme that does not leak (validate on held-out drives from held-out roads inside the training sites).
- Add a second data source so results are not one dataset's quirk. Options to evaluate: more DeepSense 6G scenarios, ray-traced data (for example DeepMIMO or a Kathmandu simulation as in your roadmap), or a measured dataset from another group. Keep simulated and measured results separate and label them.

Deliverable: split definition file, frozen. Gate: at least 5 independent sites or 2 datasets.

### Phase 2: Baselines first (weeks 2 to 4)

Industry rule: build and tune baselines honestly before touching your method.

- Do nothing (frozen), fixed best list, pilot lookup / kNN, scratch network, multi-site pretrained network, fine-tune last layer, fine-tune full, adapter or low-rank update.
- Meta-learning baseline (for example model-agnostic meta-learning) and the in-context transformer idea from the 2026 few-shot paper, adapted to this data.
- Same pilots, same budgets (5, 10, 25 sweeps), same selection rules, tuned only on development sites.
- Record compute and wall time per method.

Deliverable: baseline table with confidence intervals. **Gate 1:** does any pretrained method beat lookup by at least 0.3 dB at 10 sweeps on held-out sites? If no, the honest paper is A (benchmark plus negative result) and goes to a journal or letter. If yes, continue.

### Phase 3: Your method (weeks 4 to 8)

- Representation: range and bearing from the base station; check bearing sign and wraparound.
- Site calibration: estimate yaw, mirroring, offset (and possibly range scaling) from the pilots by minimising pilot loss; add a prior toward zero when pilots are few.
- Pretraining on many sites with random per-site yaw jitter so the model learns to be calibratable (data augmentation by rotation and mirroring).
- Optional: let the model output a beam distribution, not a point, to feed the decision rule.
- Ablations: remove each calibration parameter, remove augmentation, change number of sites, change number of pilots, GPS noise injection, wrong codebook.
- Failure analysis: show five concrete cases where it fails and why.

**Gate 2:** beats the best baseline on held-out sites with paired confidence intervals that exclude zero, at 10 and 25 sweeps, and does not lose badly at any single site. Otherwise report as a benchmark.

### Phase 4: Decision rule and guarantees (weeks 8 to 10, optional)

- A rule that picks keep, calibrate, or measure more using leave-one-out pilot loss.
- Calibrate its risk level on development sites and test on locked sites. Report false approvals, deferrals, and sweeps spent.
- If you can, give a short proof under stated assumptions; otherwise report empirical coverage only and say so.

### Phase 5: Final evaluation (week 10)

- Run once on locked sites with frozen configs. No retuning afterwards.
- Report per-site and pooled results, whole-drive bootstrap, top-1, top-k and dB loss (raw and noise-subtracted), tails (95th percentile, fraction above 1 dB), worst site, and total cost including sweeps.
- Report every method you tried, not only the winners.

### Phase 6: Writing (weeks 9 to 12)

Structure for a Q1 wireless paper: abstract, introduction (problem, gap, three contributions), related work, system model and dataset, method, evaluation protocol, results, ablations, discussion and limits, conclusion. Aim for a figure that tells the story in one view (loss versus number of sweeps for all methods, one panel per site). Write limits openly. Use IEEE templates; the same content can be cut to a letter.

### Phase 7: Release and submission (weeks 12 to 14)

- Public code and configs, a README that reproduces the main figure, dataset licences respected (the Position-Beam-Prediction code is CC BY-NC-SA; cite it and DeepSense properly).
- Preprint on arXiv, then submit.
- Plan a fallback: if Gate 2 fails, submit the benchmark paper to a Letters or Access-type journal and archive the rest.

## 5. Kill and pivot rules

- Gate 1 fails: write the benchmark and negative-result paper.
- Gate 2 fails: same, with calibration as a negative finding.
- A cleaner baseline matches the method: keep the simple one and say so.
- No second dataset available: submit as a letter and say single-dataset.

## 6. Industry habits to adopt now

- Baselines before methods, ablations before claims.
- Configs in files, not in code. Every table traces to a commit and a config.
- Locked test set touched once.
- Weekly written status: what was run, what changed, what was learned, what to do next.
- Review every number twice: reproduce from scratch before it enters the paper.

## 7. Next seven days

1. Commit and tag the current state; create `archive/`.
2. Write a one-page pre-registration for Phase 2 and 3.
3. Build the site table (base station, array facing, codebook) from the data and the DeepSense documentation, flag anything unverified.
4. Reimplement the source network with range and bearing inputs and per-site yaw augmentation; rerun Week2 leaving one site group out at a time over {1, 2}, {3, 4} and {7}. Sites 5, 6, 8, 9 stay locked for the final test (see Week3/).
5. Start a proper literature table (20 to 30 papers, what data, what budget, what baseline).
