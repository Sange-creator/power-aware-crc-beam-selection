---
name: new-experiment
description: Run a new experiment in this beam-selection project the way the project requires - protocol first, locked sites respected, standard outputs, records updated. Use whenever adding a Paper2/GN folder, testing a method, or rerunning an analysis.
---

# Running a new experiment

1. **Read** `CLAUDE.md`, `PROJECT.md`, and the latest `Paper2/GN/REPORT.md`.
2. **Create** `Paper2/GN/` (next number) and write `Paper2/GN/PROTOCOL.md` **before** running anything:
   - question, sites and splits, methods (one marked primary), budgets, metrics,
   - the pass/fail rule (e.g. "beats lookup by 0.3 dB with interval below zero in 2 of 3 groups"),
   - which settings are fixed in advance and where they came from.
3. **Data rules** (never break):
   - loaders refuse scenarios 5, 6, 8, 9 unless the user approved a confirmation run;
   - calibrated GPS for 3, 4, 8, 9; treat {1,2}, {3,4}, {8,9} as one site each;
   - split by whole sequences; pilots only from non-test sequences;
   - simulated data in separate tables, labelled SIMULATED.
4. **Code**: one script per experiment, seeds fixed, reuse loaders from earlier weeks by import, not copy, when possible. Include a small self-check (assert) for the core logic.
5. **Outputs** in `Paper2/GN/`: `results.csv.gz` (one row per sequence × setting), `summary.txt`, any `picks.csv`, `run.log`. Note runtime.
6. **Report** `Paper2/GN/REPORT.md` in plain language: pre-registered result first (pass/fail), main table, what it says, limits, what it means for the paper. Mark anything found after looking as exploratory.
7. **Records** (same session): add a `docs/LOG.md` entry; add a `docs/DECISIONS.md` row if a direction changed; update `PROJECT.md` "What we know"; add the folder to `README.md` layout.
8. Offer to commit. Do not commit unless the user agrees.
