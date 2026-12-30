# Handover to Codex (2026-12-30)

Read [CLAUDE.md](CLAUDE.md) (rules), then the top of [PROJECT.md](PROJECT.md), then this page.

## Who does what

| Codex | Paper agent |
|---|---|
| Experiments, code, training, data, simulation, reports in `Paper2/` | Drafts the paper: `paper/unseen/` except `figures.py` and `checks.py` |
| `paper/unseen/figures.py`, `paper/unseen/checks.py`, tables and numbers they write | Validates results before they enter the paper: protocol, code, recomputed numbers, claims |
| LOG, DATA and PROJECT entries for its own work | REVIEW files, ERRATA entries for what validation finds, LOG entries for drafts |

Neither edits the other's files. A result enters the paper only after validation. If validation fails, the finding goes back to Codex in writing.

**To hand a result over:** commit `PROTOCOL.md` before the run. Afterwards commit code, `summary.txt` and `REPORT.md` with the exact command, seeds and run time, and name the paper sentences or tables it changes.

## Where the project stands

- Goal: a beam search trained on many cities that works in an unseen place with few local sweeps, with a controlled miss rate. 5G mmWave only.
- Paper: draft 12, for IEEE OJ-COMS, 17 pages in the journal version. Not scored yet. Draft 11 got 6 and 5.5 of 10 (major revision), see [REVIEW11](paper/unseen/REVIEW11.md).
- MEASURED, six used sites, mixed drives, same local calibration: network 5.1 readings of 64, GP-EI 6.2, best list 6.5, fixed search 11.3 ([G63](Paper2/G63/REPORT.md)).
- MEASURED, later drives: the threshold copied at the 2% level misses 2.4% with 7.9 readings; the local 10% threshold misses 18.0%.
- MEASURED, one frozen test on scenario 41: 2% level 3.9% misses (passed), 5% level 11.8% (failed) ([G62](Paper2/G62/REPORT.md)).
- When a feedback round costs 14 readings, one-round lists are cheaper (20.5 to 21.0 against 22.4).
- No rule for choosing the level is confirmed, and there is no guarantee under shift.

## Hard limits from the owner

- No more city downloads, and do not propose extra simulated cities. No download or account without the owner's yes.
- All measured sites on disk are used, scenario 41 too. Never tune on 5, 6, 8, 9, 32 to 34 or 41. Scenario 41 is not a new place.
- Locked simulated cities stay locked: see [CITIES.md](Paper2/G1/CITIES.md). The four Nepal cities are used up.
- One heavy job at a time: M1, 8 GB, at most four workers.
- The repository is public. Do not commit `data/`, `Sim/osm/g9/` or large files in `Sim/out/`. No private contact details.
- Commits carry only the owner's name, with no AI credit lines. Stage only your own paths, never `git add -A`: several untracked files in the folder are leftovers and stay uncommitted.
- Never overwrite a reported number without an entry in [ERRATA.md](docs/ERRATA.md).

## Open technical items

None is approved to run yet; the owner decides.

1. A test at a new measured place. This is the main weakness, and no such data is available now.
2. Results that still use the mirrored direction at Site 6: BeamCount, GP-UCB, one beam per round, fewer sweeps, ablations, chosen batch sizes and one-round lists in recorded order, loss and rate. Listed under "Not corrected" in Appendix C.
3. Main tables repeated with a miss of 0.5 recorded dB, because the recorded values look like amplitudes.
4. A few numbers in the text that `checks.py` does not cover. It also cannot run from a fresh clone, because it needs files that are not in the repository.

Items 2 and 3 reuse old sites, so their results are exploratory.

## Commands

```bash
python3 paper/unseen/figures.py
```

```bash
cd paper/unseen && tectonic main.tex && python3 make_ojcoms.py && cd ojcoms && tectonic main.tex
```

Never edit `paper/unseen/ojcoms/` by hand; `make_ojcoms.py` writes it. Simulation uses `Sim/.venv`; the measured experiments use the system `python3`.
