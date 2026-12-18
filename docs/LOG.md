# Research log

Newest first. One entry per run, result, data change or decision. Each entry: what was done, result in one or two lines, where the files are, what it changed.

## 2026-12-18

### WAIR-D download page checked
- Host: China Academy of Information and Communications Technology (mobileai-dataset.com). One zip, `Wireless_AI_Research_Dataset.zip`, 9.27 GB, dated 2024-04-03. FTP address hidden, likely needs a login.
- No formal licence: page asks users to cite the source and follow Chinese IP law. To confirm publication use by email (mobileaidataset@caict.ac.cn).
- User is downloading. Target location: `data/wair-d/` (gitignored). See `docs/DATA.md`.

### WAIR-D paper read (arXiv 2212.02159)
- 60 GHz included; per-path delay, AoA, AoD and responses stored, so our own 64-beam codebook can be applied. Map image plus scale per environment.
- Scenario 1: 10,000 environments × 5 BS × 30 UEs. Scenario 2: 100 environments × 1 BS × 10,000 UEs. BS 6 m, UE 1.5 m, omni antennas, UEs dropped randomly (not on roads). PyLayers ray tracing. No measurement validation.
- The paper already shows pretraining on 1,000 maps then few-step fine-tuning for beam prediction. So map-based transfer alone is not our novelty (see `docs/DECISIONS.md`).

### Literature: how simulations were built
- DeepMIMO and ViWi (Wireless InSite), WAIR-D (PyLayers on OpenStreetMap, 10,000 environments), Sionna with OpenStreetMap, Tosi et al. (Wireless InSite, 54 gNBs), 3GPP TR 38.843 (statistical TR 38.901 models; map-based hybrid option proposed). Details in `docs/LITERATURE.md`.

### Sionna pilot, Durbar Marg, Kathmandu (SIMULATED)
- Sionna RT 2.2.1 installed in `Sim/.venv`; runs on the M1 GPU (variant `metal_ad_mono_polarized`). ITU brick and ground materials are undefined at 60 GHz; concrete used.
- OpenStreetMap snapshot (2026-12-18T16:17:56Z) of about 1 km around Durbar Marg: 2,162 buildings, 315 roads. 2,046 buildings had no height and were set to 9 m.
- One hypothetical tower beside Durbar Marg facing the road; 20 positions; LoS plus up to 2 reflections; 64 beams from a 16-element ULA over ±60°. About 25 s.
- Geometry check passed (best beam follows car direction; offsets explained by tower height). All positions LoS; half outside the ±60° codebook. Adjacent-beam correlation 0.89 (DeepSense 0.92–0.94); peak/median 9–18 dB depending on assumed noise floor (DeepSense 2–8 dB).
- Files: `Sim/pilot.py`, `Sim/osm/`, `Sim/out/`, `Sim/README.md`.

### Decision: add site map as model input
- GPS alone cannot tell the model where buildings are at a new site, the likely reason transfer failed in Weeks 2–3. See `docs/DECISIONS.md` D6.

### Venue and literature review
- Closest work: SCAN-BEST (IEEE TCCN; conformal risk control, suboptimality guarantee, weighted CRC for shift, simulated), few-shot ICL + conformal (arXiv 2611.07306, simulated), post-hoc conformal (arXiv 2609.26625, simulated), meta-learned weighted CP (arXiv 2501.14566).
- Target: IEEE TCCN or TWC first; NeurIPS only with a theorem. Optional 6-page ICTP 2027 paper (deadline 2027-02-01) from Weeks 2–3, keeping the conformal work separate. See `docs/DECISIONS.md`.

### Title set
- "Power-Aware Conformal Risk Control Under Deployment Shift" (user decision). `PROJECT.md`, `README.md` updated.

### Week 4 pilot (added outside this session; read 2026-12-18)
- Variable-length lists via split conformal on scenarios 3 and 7, 3-sweep lookup ranker. With 19 local calibration sweeps: 8.8% and 9.0% misses (target 10%); lists 39.5 and 31.1 beams. Reusing the other site's cutoff: 20.9% misses at site 3. Files: `Week4/`.

### Week 3: multi-site bearing model with yaw/mirror calibration
- Protocol first (`Week3/PROTOCOL.md`). Leave one site group out over {1,2}, {3,4}, {7}; 3 seeds; about 7 min.
- Pre-registered Gate 1 (beat lookup by 0.3 dB at 10 even sweeps in 2 of 3 groups): **FAILED**.
- Exploratory: calibrate-then-fine-tune beats lookup at 3 sweeps in all groups (−0.37, −0.64, −0.42 dB). Shared-model ceiling with perfect calibration: 1.74 / 1.34 / 0.86 dB. Files: `Week3/`.

### Repo tidy and first commit
- Old synthetic work moved to `archive/`; README, requirements, .gitignore added. Archived scripts rerun to identical outputs. Commit `ed4fb94`, tag `v0-exploration`.

### Supervisor review
- `SUPERVISOR_REVIEW.md`: verdict, 12 reviewer-level problems, thesis options, gated plan.

### Week 2: train on scenario 1, adapt at 3, 4, 7
- Rules in `Week2/PROTOCOL.md`. Frozen source worse than ignoring GPS; fine-tuning ≈ scratch ≈ pilot lookup; only GPS rotation helped (site 4). About 2.5 min. Files: `Week2/`.

### Week 1 GPS fix
- Scenario 3 used raw GPS; authors' code uses calibrated GPS for 3, 4, 8, 9. Fixed and rerun. Gap filling no longer beats even spacing. Old results kept in `Week1/raw_gps/`.

## Before 2026-12-18
- Discovery05, Discovery07 (D07), selector study: synthetic, see `archive/`. Week 1 measured pilot-placement study. Discovery01–04 are missing and must not be cited.
