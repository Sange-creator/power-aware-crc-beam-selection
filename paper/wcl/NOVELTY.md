# WCL referee audit | 24 December 2026

**Recommendation: major revision of the former letter. The replacement is suitable for co-author review as a measurement study. Its main editorial risk is incremental novelty.** It is separate from the deployment-shift simulation paper. No claim of priority, field deployment or superiority to neural beam search is justified.

## Scope and search trail

Targeted primary-source and citation search using combinations of DeepSense, position, GPS, upper bound, repeated drives, beam ambiguity, best-beam accuracy, power loss, top-k, conformal beam sets, near-optimal beam, variable list size, collision probability, Rényi, and expected conformal set size. Sources include IEEE records, author-hosted PDFs, IFIP, PMLR, arXiv and public artifacts. The following is a claim-level screen, not a systematic review of every indexed paper. Some checks used abstracts or specific method sections. A negative search cannot establish first publication.

| Precedent and review depth | What it already covers | Consequence |
|---|---|---|
| [Morais et al., ICC 2023](https://arxiv.org/abs/2205.09054), methods and results | DeepSense GPS ranking, overlap, accuracy and power loss, within-scenario splits | Use their processed data with explicit acknowledgement. No first GPS study or discovery of label variability. |
| [Vladimirov and Laskov, WMNC 2025](https://opendl.ifip-tc6.org/db/conf/wmnc/wmnc2025/1571178178.pdf), abstract and problem | Position imprecision, task formulation, drift and an observed accuracy plateau | Restrict the analysis to recorded GPS and a matched population. An accuracy plateau does not establish a universal ceiling. |
| [Vuckovic et al., MILCOM 2024](https://lcwnlab.eecs.ucf.edu/wp-content/uploads/2024/11/2024_MILCOM_beamprediction_Katarina_Saba.pdf), metric discussion | Power ratios as evaluation measures | The choice to evaluate power is established. |
| [SCAN-BEST](https://arxiv.org/abs/2503.13801), preprint methods and experiments, [journal DOI](https://doi.org/10.1109/TCCN.2026.3657091) | Near-optimal beam sets, reliability and weighted calibration | No claim to invent risk-controlled beam selection. Sub-6 GHz inputs differ from GPS. Journal text not independently compared line by line. |
| [AL-Fadhli et al.](https://github.com/ROBIN-SENPAI/mmwave-conformal-beam-sets), README | Direct overlap with 1 dB DeepSense top-K and other calibrated sets | Closest implementation. Cite public code only. The repository describes a manuscript in preparation. |
| [Shafiei et al.](https://arxiv.org/abs/2612.30613), abstract | Shared gain-tolerant candidate subsets | Distinguish per-position ranking from a shared offline subset. |
| [Few-shot beam selection](https://arxiv.org/abs/2611.07306), experimental setup | Cross-validation conformal sets for exact best beams under scarce labels | Nine observations are a controlled comparison, not a claimed sample-efficiency improvement. |
| [Cover and Hart](https://doi.org/10.1109/TIT.1967.1053964), classical theory; [Sason and Verdú](https://arxiv.org/abs/1701.01974), list-decoding result | Conditional agreement and classification bounds, list-decoding inequalities | Treat the elementary Cauchy–Schwarz calculation as background. No universal empirical lower bound from approximate matches. |
| [Correia et al., NeurIPS 2024](https://arxiv.org/abs/2405.02140), entropy argument; [Dhillon et al., AISTATS 2024](https://proceedings.mlr.press/v238/dhillon24a.html), expected size | Information limits and conformal set size | The paired tail expression is an application of order statistics. No new theory claim. |

## Contribution that remains

The useful empirical question is how often *the same* ranker, fitted and calibrated on the same drives, produces a shorter list when only the success criterion changes. The data show why a mean alone is misleading. With 16 retained beams, means still fall while a majority of paired lengths tie. With 64 beams, vote ties can strongly inflate the apparent benefit. The study reports both the cross-drive power retained by an exact-label disagreement and the distribution of search budgets. I did not identify a directly identical paired analysis among the checked sources. This is narrower than a new algorithm or general theorem.

## Changes required by the statistical review

- Retired the retrospective 8/11 headline, training-conditional bootstrap intervals and claims that no model can beat the measured floor. The original files and negative analyses remain under paper/label, BM/E16–17 and Week17.
- A matched anchor is not an independent new drive. Recompute neighbor eligibility after deleting a whole sequence from both roles. Use this only to show influence. Neighborhood bias can have either sign.
- Split by drive before fitting, recalibrate every time and use one query per calibration or test drive. Use the same ordering for both targets. The former E17 comparison used different neighbor hyperparameters. Include conservative integer cutoffs, paired changes and the common 1 dB event. No p-values based on repeated splits.
- The radius check and list study target different populations. Do not plug agreement from the matched population into a bound for all test positions. The illustrative bias parameter is unknown.
- A shorter tolerant list is mechanically guaranteed by nesting. Report strict reduction frequency, ties, magnitude, power cost, and the effect of completely re-ranking by power. The latter was added after seeing initial results.
- Limits remain. Five reused scenarios represent three sites; some partitions have six test drives. GPS-calibration dependence, time ordering, raw noise floor and independent sequence interpretation need caution. Decimation changes the reference maximum as well as spacing. The single 16-beam offset is not evidence for all arrays. A separate campaign would materially strengthen generality.

## Pre-submission verdict

A reviewer can still reasonably ask for a second campaign, additional codebook offsets or an explicitly equal-power-budget competitor. The paper makes no efficiency claim against a different algorithm. Do not expand claims without new evidence. Confirm author details, human approval and overlap before upload.
