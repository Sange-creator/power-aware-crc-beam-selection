# Decision record

Each decision: date, what, why, who decided, what would change it. Newest last. Do not delete; supersede with a new entry.

| # | Date | Decision | Why | By | Revisit if |
|---|---|---|---|---|---|
| D1 | 2026-12-18 | Use calibrated GPS (`unit2_loc_cal`) for scenarios 3, 4, 8, 9 | Authors' code does; raw GPS inflated loss | Agent, user approved fix | — |
| D2 | 2026-12-18 | Lock scenarios 5, 6, 8, 9 as final test | Sites 1–4 and 7 already used for development | Agent proposal, kept in PROJECT.md | A written confirmation protocol is approved |
| D3 | 2026-12-18 | Treat {1,2}, {3,4}, {8,9} as single sites | Shared base-station coordinates | Agent | Evidence they are physically different setups |
| D4 | 2026-12-18 | Title: "Power-Aware Conformal Risk Control Under Deployment Shift" | Week 4 direction: variable-length lists with a guaranteed miss rate under site shift | **User** | — |
| D5 | 2026-12-18 | Primary venue: IEEE TCCN or TWC; NeurIPS only if a theorem emerges by about week 10 | Real-data strength fits wireless reviewers; no theory yet | Agent recommendation, user asked about both | Theorem on adapt-vs-calibrate budget or few-label shift guarantee |
| D6 | 2026-12-18 | Add the site building map as model input | GPS alone cannot reveal buildings at a new site; Weeks 2–3 transfer failed | **User** | Map input gives no gain on development sites |
| D7 | 2026-12-18 | Simulation with Sionna RT (free, Python), not MATLAB | MATLAB unavailable (Coursera licence likely course-only); Sionna runs on the M1 | **User** | — |
| D8 | 2026-12-18 | Check and use WAIR-D for many-map pretraining | 10,000 OpenStreetMap environments, 60 GHz, per-path angles, map images | **User** | Licence forbids publication use, or data lacks phase |
| D9 | 2026-12-18 | Novelty claim rests on: guarantee under site shift, sweep-budget split, real measured multi-site test | Map-based transfer (WAIR-D paper) and power-aware CRC under shift (SCAN-BEST) already exist | Agent, from literature | New closer work appears |
| D10 | 2026-12-18 | Simulated results always labelled and never pooled with measured | Sim-to-real gap; reviewers distrust simulation-only claims | Agent, user agreed | — |
| D11 | 2026-12-18 | Simulation plan `docs/SIM_PLAN.md` approved: Gate 0 Tempe/Chandler twins first; pretraining ladder 10/30/100/300 sites; 30 dev; 150 held-out test sites (Pokhara held out); rule-based pole placement, OpenCelliD as variant; Kathmandu credibility steps (heights, brick, blockers, sensitivity) | Sim must serve the guarantee claim, and be checked against measurement before scaling | **User** | Gate 0 fails |
| D12 | 2026-12-18 | Run Week 5 (shift-aware conformal lists on real dev sites) in parallel with Gate 0 | Core contribution not yet built; it needs no simulation | **User** | — |
| D13 | 2026-12-18 | Gate 0 failed as pre-registered: simulation is not claimed realistic; used only as labelled diversity and stress tests. A revised gate (relative to the measured ceiling) needs a new protocol and user approval | Pre-registered rule; diagnosis shows bar above measurement ceiling and reflections untested by LoS routes | Agent, per D11 | User approves Gate 0b |
| D14 | 2026-12-18 | Next core step: a shift-aware calibration method that is valid with fewer than 9 target calibration sweeps and gives shorter lists (Week 6) | Week 5: local conformal valid but lists 30–40 beams; source cutoff unsafe | Agent recommendation, pending user | — |
| D15 | 2026-12-19 | Do not try to go below 9 target calibration sweeps at α = 10%; instead shorten lists with source-learned difficulty and target-only calibration | Below ⌈1/α⌉−1 no method guarantees the target at an arbitrary site; Week 6 shows the difficulty route works (A, E) | User approved Week 6; agent design | A credible assumption linking sites (many sites) is adopted |
| D16 | 2026-12-19 | Confirmation protocol `Week8/PROTOCOL.md` approved; locked scenarios 5, 6, 8, 9 unlocked for one run under it | Recipe frozen from Weeks 5–7 development | **User** ("Approve and run") | — (one-shot) |
| D17 | 2026-12-19 | Locked sites 5, 8, 9 are now used; 6 remains unread. Further method changes need new unseen data for confirmation | One-shot rule of the confirmation protocol | Protocol | New dataset adopted |
| D18 | 2026-12-19 | Drop the claim that difficulty-aware lists serve hard requests better; claim only validity and shorter lists; group-wise reliability is an open limit | Week 10 pre-registered test on groups not used by d(x): no worst-group gain, harm in group B | Week10/REPORT.md | A method passes a pre-registered group-wise test on dev sites |
| D19 | 2026-12-19 | Gate 0b protocol `Sim/gate0b/PROTOCOL.md` approved (ceiling-relative bar, leave-one-tower-out fit); committed before code or run | Gate 0 bar exceeded the measurement ceiling and its height fit was unidentifiable; D13 requires a new approved protocol | **User** ("Approve and run") | — |
