# Agent guide: Power-Aware Conformal Risk Control Under Deployment Shift

Research code and records for a paper on beam selection at a new mmWave site. Read this first, then [PROJECT.md](PROJECT.md).

## The project in five lines

- A base station has 64 beams. From a vehicle's position (and, from now on, the site's building map) a model ranks the beams.
- At a **new site** we may spend only a few **full sweeps** (all 64 powers at one spot).
- The tower tries a **variable-length list** of top beams. The list length is set so the miss rate (no beam within 1 dB of the best) stays at or below a target, e.g. 10%, using **conformal risk control**.
- Questions: keep that guarantee under site shift; keep lists short; split few sweeps between adapting the model and calibrating the list.
- Real measured data (DeepSense) is the final judge. Simulation (Sionna, WAIR-D) gives breadth.

## Rules that must not be broken

1. **Locked sites.** DeepSense scenarios 5, 8, 9 were used once for the approved confirmation (Week 8, 2026-12-19) and are no longer unseen; 6 was opened once for G26 (2026-12-24) and is also no longer unseen. No unread measured site is left on disk. College Ave (32–34) was used once in BM/E4 (2026-12-22) and is also no longer unseen. Scenario 41 was read once in G62 (2026-12-30), same street as sites 1/2, and is used up. Do not tune anything on them. Any new method needs new unseen data to confirm.
2. **Sites, not scenarios.** Scenarios sharing a base station are one site: {1, 2}, {3, 4}, {8, 9}. Never train on one and test on the other as if independent.
3. **Calibrated GPS** (`unit2_loc_cal`) for scenarios 3, 4, 8, 9.
4. **Split by whole sequences** (drives), never random rows.
5. **Write the protocol before the results.** Each experiment folder has `PROTOCOL.md` written before running. Results found after looking are labelled exploratory.
6. **Simulated is always labelled** and never pooled with measured results.
7. **Report failures.** Keep old results; never overwrite a reported number without saying why (see `history/Week1/raw_gps/`).
8. **Records are part of the work.** After any experiment, data change or decision, update the records below in the same session.

## Where things are

| Path | What |
|---|---|
| `PROJECT.md` | Research question, current focus, what we know, next decision |
| `docs/LOG.md` | Dated research log: every run, result, change |
| `docs/DECISIONS.md` | Decisions with reasons and dates |
| `docs/DATA.md` | Every dataset: source, version, licence, location, status |
| `docs/LITERATURE.md` | Related work and how we differ |
| `docs/RESEARCH_PLAN.md` | Reviewer-driven plan from 2026-12-19: directions, gates, phases |
| `docs/PAPER2_PLAN.md` | Proposed big-paper plan (multi-city → Pokhara, D4 theory, measured anchor) |
| `docs/SIM_PLAN.md` | Simulation plan: roles, Gate 0, how many sites, splits |
| `docs/SUPERVISOR_REVIEW.md` | Review and gated plan (2026-12-18) |
| `Paper2/` | Current experiments, `G0` onward; each has PROTOCOL/REPORT, code and outputs |
| `history/` | Earlier work: `Week1`–`Week20`, `BM`, `P0`, `Letter`, reviews. Top-level `BM` and `Week16` are links into it; do not remove them |
| `Sim/` | Sionna ray-tracing pipeline (simulated data) |
| `history/archive/` | Early synthetic studies; reference only, not for claims |
| `.claude/skills/` | Project skills: how to run an experiment, the simulation, and keep records |

## Environments

- Measured-data experiments: system `python3` with numpy, pandas, torch (versions in `requirements.txt`).
- Simulation: `Sim/.venv` (Python 3.12, sionna-rt 2.2.1, mitsuba 3.9.1, trimesh, shapely). Runs on the Apple M1 GPU.
- Machine: Apple M1, 8 GB RAM. No MATLAB.

## Conventions

- Metric: dB loss of the best recommended beam vs the strongest beam (raw ratio, includes noise floor). Also report fraction above 1 dB and list size.
- Each experiment writes `results.csv.gz` (one row per sequence × setting), `summary.txt`, `REPORT.md`.
- Seeds fixed in code. Runtime noted in the report.
- Plain language in reports: say what was run, what came out, what it means, limits.
