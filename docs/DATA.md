# Data register

Every dataset used or planned. Large data stays outside git (`data/`, `Week1/data/`); this file records where it came from so anyone can rebuild it.

## 1. DeepSense 6G scenarios 1–9 (MEASURED)

| Field | Value |
|---|---|
| Source | Code release of Morais and Alkhateeb, "Position Aided Beam Prediction in the Real World" (ICC 2023), built on DeepSense 6G |
| Get it | `git clone https://github.com/jmoraispk/Position-Beam-Prediction.git Week1/data` then `git -C Week1/data checkout a95188eb527b94cc93d83e0b56d0f8cc27ae4dbf` |
| Location | `Week1/data/Gathered_data_DEV/` (.npy files) |
| Licence | CC BY-NC-SA 4.0. Cite the ICC 2023 article and the DeepSense 6G dataset article |
| Contents | Per sample: 64 beam powers at 60 GHz, unit-2 GPS (raw; calibrated for 3, 4, 8, 9), base-station GPS, sequence index. 22,828 samples in total |
| Sites | {1,2} one base station; {3,4} one; 5; 6; 7; {8,9} one |
| Status | 1, 2, 3, 4, 7 used for development. **5, 6, 8, 9 locked** |
| Known issues | Sequence IDs are grouping labels, not verified unique drives. Raw dB metric includes noise floor. Codebook and array facing not documented in our files |

## 2. WAIR-D (SIMULATED, planned)

| Field | Value |
|---|---|
| Source | Huangfu et al., "WAIR-D: Wireless AI Research Dataset", arXiv 2212.02159 (Huawei, Zhejiang University) |
| Download | mobileai-dataset.com (CAICT). `Wireless_AI_Research_Dataset.zip`, 9.27 GB, dated 2024-04-03. Account login likely needed |
| Location | `data/wair-d/` (gitignored). **Download blocked 2026-12-18**: FTP host 106.120.244.219 unreachable from here (ports 21, 22, 990 refused); website works |
| Licence | **Not formally stated.** Page asks to cite the source and follow Chinese IP law. Confirm publication use with mobileaidataset@caict.ac.cn |
| Contents (paper) | Scenario 1: 10,000 environments × 5 BS × 30 UEs; Scenario 2: 100 × 1 BS × 10,000 UEs. Per link: path delays, AoA, AoD, path responses at 2.6/6/28/60/100 GHz (`H_<cf>_G.npy`), `Info.npy`, `Path.npy`, `environment.png` map. BS 6 m, UE 1.5 m, omni. PyLayers on OpenStreetMap, 40+ cities |
| To verify on arrival | File sizes and checksums; whether path responses are complex (phase present); map image resolution and scale; licence text inside the zip/README |
| Planned use | Pretraining on many maps; development tests of few-sweep calibration. Never pooled with measured results |

## 3. OpenStreetMap snapshot, Durbar Marg, Kathmandu (MAP)

| Field | Value |
|---|---|
| Source | Overpass API query, buildings and highways in bbox (27.7060, 85.3130, 27.7160, 85.3230) |
| Snapshot | OSM base timestamp 2026-12-18T16:17:56Z |
| Location | `Sim/osm/kathmandu_durbar_marg.json` (1.6 MB, in git) |
| Licence | © OpenStreetMap contributors, ODbL. Attribution required |
| Notes | 2,164 buildings; only 10 with `height`, 108 with `building:levels` |

## 4. Sionna pilot output (SIMULATED)

| Field | Value |
|---|---|
| Made by | `Sim/pilot.py` (sionna-rt 2.2.1) |
| Location | `Sim/out/` (CSV, metadata JSON, scene meshes) |
| Status | Pilot only, one site, 20 positions. Not for claims |

## 5. DeepMIMO v4 (SIMULATED, candidate)

| Field | Value |
|---|---|
| Source | DeepMIMO (Alkhateeb group, ASU), deepmimo.net; Python package `deepmimo` 4.0.5 |
| Get it | `dm.download('<scenario>')` then `dm.load('<scenario>')` |
| Licence | Software Apache-2.0; scenario data terms not stated. Cite arXiv 1902.06435 |
| Candidates | 20 US city scenarios at 28 GHz (`city_<n>_<city>_28`); 106 city scenarios at 3.5 GHz worldwide; `o1_60` synthetic street at 60 GHz |
| Ray tracer | Remcom Wireless InSite 3.3 |
| Location | `data/deepmimo/deepmimo_scenarios/<scenario>/` (gitignored); derived beams in `Sim/out/deepmimo/` |
| Status | 2026-12-18: `city_0_newyork_28` downloaded (31.9 MB zip, 188 MB unpacked) and checked: phase, angles, delays and building meshes present |
| To verify | Whether 28 GHz is close enough to DeepSense's 60 GHz; noise-floor matching; exact footprints (convex hull used now) |
