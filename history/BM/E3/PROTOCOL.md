# E3 protocol: simulation rebuild, and BM-Case1 conformal top-K across many simulated towers

Written 2026-12-22, **before any E3 code**, and committed before running.

**Plan and sources:**
- Plan: [Paper2/AUDIT/SYNTHESIS.md](../../../Paper2/AUDIT/SYNTHESIS.md) §5 E3, and kill rule K5 (stated there before this protocol).
- Fixes: [Paper2/AUDIT/simulation.md](../../../Paper2/AUDIT/simulation.md) SIMULATION-1 to SIMULATION-4.
- Method: frozen from [BM/E1](../E1/PROTOCOL.md) and `BM/E1/e1.py`.

**All data here is SIMULATED** (DeepMIMO v4, 28 GHz). It is never pooled with measured results.

**Data scope:**
- Cities: the 17 DeepMIMO train or validation cities already on disk (`Sim/out/deepmimo/`, `data/deepmimo/`), 3 towers each, 51 towers.
- Locked test cities (city_16, city_17, city_19, boston5g) are **not** downloaded or loaded, and a guard raises if they are.
- No DeepSense data is loaded.

## 1. Rebuild (fixes)

| Fix | Rule |
|---|---|
| F1 codebook (SIM-3) | 64 beams from a **16-element** half-wavelength ULA, beam directions uniform in sin θ over ±60°, gain via `Paper2/G0/headroom.array_gain(b64 − u, 16)`. Power = Σ over paths of \|path gain × array gain\|², as in `build.py` (power sum). The old max-of-4 over 256 beams is dropped. |
| F2 yaw (SIM-4) | Array boresight = the one of 6 candidate bearings (0°, 60°, …, 300°) maximising total path power from users within ±60° of it. Users are kept within ±60°. Paths with \|rel\| > 90° are zeroed, as before. Report the per-tower behind-array power share before and after. |
| F3 noise floor (SIM-1) | Floor per tower = median clean peak + f dB. **Primary:** f drawn uniformly from [−6, 0] dB per tower (seed 31, fixed per tower). **Sensitivity:** f ∈ {0, −6, −15, −25} for all towers. Floor added as power to every beam, as in G2. |
| F4 coverage (SIM-2) | Drop users whose clean peak is below the floor (clean SNR < 0 dB). These are outage, not hits. **Sensitivity:** 5 dB cut. Report the share dropped per tower. |

Per-tower processing stays within 8 GB RAM. Outputs are regenerable in `Sim/out/deepmimo/<city>/e3_bs<i>.npz` (gitignored).

## 2. Method (frozen from E1)

**Primary method:**
- Set-B = every 8th beam (B8).
- MLP-B ranker. Same architecture and training settings as `e1.py`.
  - Pretrained on all towers of the **other 16 cities** (leave-one-city-out; 17 pretrains × seeds 0–2).
  - Last layer fine-tuned on 6 fit users of the target tower.
- Conformal K at α = 0.02, x = 1 dB, n = 49 calibration users.

**Simulated users:**
- There are no drives, so users are sampled i.i.d. from the tower's kept users.
- Fit, calibration and test users are disjoint.
- Test = up to 2000 remaining users.
- 200 splits per tower. Seeds: base 111_000.

**Comparators:**
- C4 (20 readings) and C8 (16 readings), computed as in E1.
- FIXK-8 (16 readings).
- **Borrowed K:** the K computed from the pooled calibration scores of the other 16 cities' towers, each scored by its own leave-one-city-out model. Up to 49 users per tower; same α.

## 3. Hypotheses and pass rules (primary floor and coverage settings)

| ID | Statement | Pass if |
|---|---|---|
| E3-H1 (fidelity gate) | The rebuilt simulation resembles the measured 64-beam data | Across towers, the median number of beams within 1 dB of the best (raw power) is in [2, 8] (DeepSense dev: 4–6), **and** the median per-tower 90% first-good-rank of B8 + MLP-B is ≤ 32 |
| E3-H2 (**K5**) | Between-tower heterogeneity survives the fixes | Borrowed K gives tower miss > 2α (0.04) at ≥ 10% of towers **and** < α/2 (0.01) at ≥ 10% of towers. If it fails, **K5 triggers**: drop all simulation-based heterogeneity claims. |
| E3-H3 | Local conformal is valid per tower on average | Mean over towers of tower miss ≤ α + 0.005. The share of towers with miss > α + 0.01 is ≤ 10%. |
| E3-H4 | E1's efficiency trade-off replicates in simulation | At ≥ 60% of towers, the primary uses < 20 mean readings with miss ≤ miss(C4) + 0.02 |
| E3-H5 | Model ordering beats coarse refinement at 16 readings | FIXK-8 has lower 1 dB miss than C8 at ≥ 60% of towers |

**Descriptive:**
- Floor sweep, 5 dB coverage cut and behind-array shares.
- The old pipeline (max-of-4, −25 dB, no cut) on the same towers, for a before/after comparison.
- Per-city results, the tower miss distribution and SNR strata.

**Decision rules:**
- **H1 fails:** the simulation is labelled a stress test only and is not used to support measured claims.
- **H2 fails:** K5 triggers.

The paper's measured claims never rest on E3.

## 4. Outputs

In `BM/E3/`:
- `e3_build.py` (Sim venv);
- `e3.py`;
- `results.csv.gz` (< 40 MB);
- `summary.txt`;
- `run.log`;
- `REPORT.md`;
- `REVIEW.md`.

Runtime is reported.
