# Letter outline: how predictable is the best beam?

Status 2026-12-23: outline, not a draft. Candidate venue: IEEE Wireless Communications Letters (format and page limit to be checked).

**Working title:** How Predictable Is the Best Beam? A Measured, Model-Free Ceiling for Beam Prediction. (The project title stays with the wider conformal work; the owner decides.)

**One-sentence message:** With narrow, closely spaced beams, repeated measurements disagree on which beam is best, so top-1 accuracy has a low ceiling that can be measured without any model, while the power lost is small when nothing moved.

## Contributions (each must survive review)

1. A ceiling on top-1, sqrt(R2), and a floor on the average size of any set that must contain the named beam, (1-a)^2/R2, both from agreement between repeated passes. The ceiling is the Cover-Hart (1967) nearest-neighbour bound applied across drives and must be credited as such; only the set-size floor and the measurement can be claimed.
2. The measurement: 11 scenarios, 64 to 8 beams, with a frozen repeat on 6.
3. The cause and cost: runner-up gaps, stopped-car sweeps, commercial 5G contrast.
4. A reporting recipe: give the ceiling and the power loss next to top-1.

## Sections, evidence and figures

| Section | Content | Evidence |
|---|---|---|
| I Introduction | Papers compare top-1 differences without knowing the ceiling | arXiv 2205.09054; MILCOM 2024 metrics paper |
| II Ceiling and floor | Two bounds, assumptions, what "same place" means | E11 protocol sections 2 and 6 |
| III Data and protocol | Scenarios, drives, 0.25 m, bootstrap, frozen predictions | E11 |
| IV Results | Fig. 1: ceiling, our model per scenario. Fig. 2: ceiling against number of beams. Table: stopped cars, agreement against dB lost | E11, E12, E14 |
| V Where it applies | Commercial wide beams: 11-23% of reports within 1 dB | E13 |
| VI Recipe and limits | | all |

## Must be said in the paper

- Overlap drives much of it: 0.42-0.64 with 64 beams, 0.65-0.89 with 16.
- The ceiling covers position-only models and includes GPS and clock error.
- Between drives the named beam is within 1 dB only 55-97% of the time; the small loss is for stopped cars.
- One main dataset, one area. Scenarios had been used before. P5 held in 2 of 3.
- Power-based metrics were proposed before us.

## Gaps before drafting

1. Second dataset with repeated sweeps (email to Sacramento waiting for the owner).
2. Citation search on papers citing 2205.09054 and on Bayes error in beam prediction; read 2308.06868 in full.
3. ~~Published split for 2205.09054~~ Checked: random samples, so its scores are a side note only (stop rule applied).
3b. IEEE Access 2025 (Hashir et al.) reports 82-90% with an input that includes beam powers ([E15](../../BM/E15/REPORT.md)). Must be discussed; ask the authors about input and split first.
4. Weak-signal behaviour is untested.

## Stop rules

- A paper that already measures this ceiling is found: stop, or change the message to what it lacks.
- The published network was scored on samples split within drives: keep it only as a labelled side note.
- Second dataset with 60 GHz narrow beams shows agreement above 0.9: limit the claim to DeepSense.
