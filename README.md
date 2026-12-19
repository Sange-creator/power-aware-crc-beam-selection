# Power-Aware Conformal Risk Control Under Deployment Shift

Research code for a paper in progress on GPS-aided mmWave beam prediction: when a
predictor moves to a new site, how many beam sweeps are needed, and is a cheap
calibration enough or does the model need retraining?

Agents: read [CLAUDE.md](CLAUDE.md) first. People: start with [PROJECT.md](PROJECT.md) for the research question, latest findings and next experiment. See [SUPERVISOR_REVIEW.md](SUPERVISOR_REVIEW.md) for the earlier review and plan.

## Layout

| Folder | What it holds |
|---|---|
| `Week1/` | Measured-data study of where to take pilot sweeps (DeepSense scenarios 3 and 7). Calibrated GPS; old raw-GPS results in `Week1/raw_gps/`. |
| `Week2/` | Transfer test: train on scenario 1, adapt at scenarios 3, 4, 7. Rules in `PROTOCOL.md`, results in `REPORT.md`. |
| `Week3/` | Multi-site transfer, orientation calibration and fine-tuning. See [results](Week3/REPORT.md). |
| `Week4/` | Variable-length lists with split conformal calibration; cutoff transfer between sites. See [report](Week4/REPORT.md). |
| `Week5/` | Fixed sweep budget split between ranking and calibration; source cutoff vs local cutoff. See [report](Week5/REPORT.md). |
| `Week6/` | Difficulty-aware conformal list lengths. See [report](Week6/REPORT.md). |
| `Week7/` | Hard vs easy miss rates; SCAN-BEST-style weighted calibration. See [report](Week7/REPORT.md). |
| `Week8/` | One-shot confirmation on locked sites (8/9 primary). See [report](Week8/REPORT.md). |
| `Week10/` | Misses on request groups the method does not use (dev sites): hard-request claim dropped. See [report](Week10/REPORT.md). |
| `Week11/` | Per-group calibration by distance from tower: group reliability at a price in list length. See [report](Week11/REPORT.md). |
| `Week13/` | Conformal coarse-to-fine search: guarantee holds, no readings win over model-free search; letter route (D22). See [report](Week13/REPORT.md). |
| `Week12/` | Baselines: APS/RAPS, coarse-to-fine search (wins on readings), ablations. See [report](Week12/REPORT.md). |
| `paper/` | Paper draft (IEEE format), figures from committed results. See [paper/README.md](paper/README.md). |
| `Sim/` | Sionna ray tracing on OpenStreetMap buildings (SIMULATED). Gate 0 and Gate 0b realism checks both failed. See [Sim/README.md](Sim/README.md). |
| `docs/` | Research log, decisions, data register, literature notes. |
| `data/` | Large downloaded datasets such as WAIR-D (not in git). |
| `archive/` | Earlier synthetic studies (Discovery05, D07, selector) and the first roadmap. Kept for reference, not for claims. |

## Data

Measured data comes from the code release of Morais and Alkhateeb, "Position Aided
Beam Prediction in the Real World" (ICC 2023), built on the DeepSense 6G dataset.
It is not stored here. Fetch it once:

    git clone https://github.com/jmoraispk/Position-Beam-Prediction.git Week1/data
    git -C Week1/data checkout a95188eb527b94cc93d83e0b56d0f8cc27ae4dbf

That code and data are licensed CC BY-NC-SA 4.0. Cite the article and the DeepSense 6G dataset.

## Reproduce

    pip install -r requirements.txt
    cd Week1 && python3 measured.py > measured.txt && python3 rescue.py > rescue.txt && python3 check.py > folds.txt && python3 synthetic.py > synthetic.txt
    cd ../Week2 && python3 transfer.py > run.log

Week2 takes about 2.5 minutes on a laptop CPU. Archive scripts run from inside `archive/`.
