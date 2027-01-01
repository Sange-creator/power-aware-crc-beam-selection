# Week 1 | Recalibrating or Retraining a Beam Predictor at a New Site

## Decision

Before spending the remaining budget on fitting a model, ask whether the first measurements cover the deployment route. Keep uniform spacing as the default comparator. Do not claim that gap filling is superior: with calibrated GPS, even spacing does better on scenario 3 and about the same on scenario 7. The stronger experiment is to separate poor data coverage from failure of the predictor itself.

## Discovery 08 | Measured pilot placement

Using the [Morais and Alkhateeb repository](https://github.com/jmoraispk/Position-Beam-Prediction) we checked 22,828 samples in scenarios 1–9 for aligned dimensions, finite mobile GPS and positive finite 64-beam power. Nine scenarios share six distinct first base coordinates. Avoid treating scenarios with shared coordinates as independent new sites. Only 3 and 7 were evaluated. These were already used in earlier project work.

For each scenario, partition sorted sequence IDs into five groups. Each sequence is scored once per sampling repeat, held entirely outside its pilot pool. Use calibrated GPS for scenario 3 (as the authors' code does) and raw GPS for scenario 7 (no calibrated file), approximate local meters and the principal road axis computed on the pilot pool only. This assumes a catalog of candidate locations, not advance knowledge of their powers. The exercise is offline. Sequence IDs are grouping labels, not verified unique physical drives. No transfer model is used in this diagnostic.

Each sweep observes 64 powers. Normalize each pilot vector by its maximum. At a query position combine vectors with weights 1/(1 + squared distance in meters), keep the eight largest entries, then score with the held-out powers. Loss is 10 log10(strongest power / best recommended power). Average over positions within each sequence, then sequences and 30 starts equally. This raw ratio includes the noise floor and differs from noise-subtracted published metrics. The 1 dB criterion is provisional. The 30 starts do not create additional sites.

| Placement for 10 / 25 sweeps | Scenario 3 mean dB | Scenario 7 mean dB |
|---|---:|---:|
| Clustered | 2.570 / 2.570 | 1.595 / 1.597 |
| Random | 1.512 / 0.873 | 0.944 / 0.640 |
| Evenly spaced | 1.453 / 0.896 | 0.951 / 0.688 |
| Farthest from existing coverage | 1.516 / 0.916 | 0.951 / 0.640 |

## Follow-up | Keep the first ten clustered sweeps fixed

| Next 15 sweeps | Scenario 3 | Scenario 7 |
|---|---:|---:|
| Continue locally | 2.570 | 1.597 |
| Random elsewhere in the remaining pool | 1.116 | 0.735 |
| Even targets across route | **0.940** | **0.703** |
| Repeatedly fill largest distance to prior samples | 1.051 | 0.725 |

Gap filling beats random in all five scenario 3 folds and only two scenario 7 folds. Against even spacing it wins zero and two respectively. See folds.txt. These overlapping training pools are descriptive checks. No significance claim. With gap filling, 32.6% and 25.4% of positions still exceed 1 dB on sequence-averaged rates. A satisfactory mean can hide many poor predictions. The same local sampling disadvantage appears with the nearest-pilot and centered-beam alternatives in rescue.txt. Control for travel and collection time before recommending active collection.

An earlier run used raw GPS for scenario 3 and favored gap filling there (1.257 vs 1.324 dB for even spacing). Those scripts and outputs are kept in raw_gps/.

## Synthetic mechanism check

100 new seeds × 3 shifts × 4 sampling designs × 2 budgets. Same test positions per seed. The Discovery 07 selector chooses a linear correction or two centers using leave-one-out pilot loss. False pass means pilot estimate ≤1 dB but test mean >1 dB. A five-segment rule defers any deployment missing a segment. It rejects every clustered run and half the 10-pilot random designs. It accepts every uniform design, yet at 10 uniform sweeps the abrupt blockage still produces 27 false passes in 100 trials. Coverage alone cannot certify safety.

For smooth curved error at 10 uniform pilots the selector loses 7.723 dB, nearest residual 0.361 and piecewise linear interpolation 0.031. In combined drift and switching even interpolation loses 9.591. This is a reason to include a cheap nonlinear baseline before claiming retraining is needed. The channel is synthetic and capped at 20 dB. See synthetic.txt.

## Literature and limits of the claim

- [Morais and Alkhateeb, ICC 2023](https://arxiv.org/abs/2205.09054) already study real GPS beam prediction and communication metrics. Reproduce a position lookup baseline and check loss sensitivity to the noise floor.
- [TUNE](https://genesys-lab.org/papers/p1676-gu.pdf) studies transfer for beam selection in unseen environments. Include fine-tuning under identical target budgets.
- [Wireless Dataset Similarity](https://arxiv.org/abs/2601.01023) studies predicting cross-dataset transferability. Compare dataset distance with local spatial coverage and held-out repair estimates.
- [Sparse Gain Radio Map Reconstruction](https://arxiv.org/abs/2604.05788) studies uncertainty-guided additional measurements. Adaptive placement alone is insufficient as a novelty claim. Include uncertainty sampling.

This is a targeted review. Open question for confirmation — can a few sweeps distinguish an unrepresentative sample from a predictor that truly needs new weights?

## Week 2 decision protocol

1. Train a small GPS network on scenario 1. Verify array orientation, coordinate normalization, codebook and sequence metadata. Use 3 and 7 only for development. Keep 5, 6 and the 8/9 group untouched for confirmation subject to compatibility. Group 2 with 1 and 4 with 3.
2. Fix first ten sweeps. Compare stopping, another fifteen local, uniform, gap-based and uncertainty-based sweeps. For each budget compare frozen, lookup, residual interpolation, last-layer and full fine-tuning, and target-only training. Log sweeps, travel, trial fits, time and memory separately.
3. Compare decision errors under random versus spatially blocked validation. Evaluate on untouched sequences. Report false approvals, deferrals, paired per-sequence loss, tails and worst site. Estimate uncertainty by whole sequences, with repeat starts averaged first. Keep uniform sampling if the proposed policy cannot beat it consistently. Never infer a need to retrain solely from poor coverage.

## Reproduction

Use Python with NumPy and pandas. From this directory run the following. Skip cloning if data already exists locally. Input files remain in the authors' repository. Follow their license and cite the original article and DeepSense dataset.
 
    git clone https://github.com/jmoraispk/Position-Beam-Prediction.git data
    git -C data checkout a95188eb527b94cc93d83e0b56d0f8cc27ae4dbf
    python3 synthetic.py > synthetic.txt
    python3 measured.py > measured.txt
    python3 rescue.py > rescue.txt
    python3 check.py > folds.txt

The measured scripts regenerate audit.csv and splits.csv identically. CSV labels fill, even, rescue and local mean random addition, even addition, gap filling and continued clustering. over1 is the fraction above 1 dB and hit is the fraction matching maximum power.
