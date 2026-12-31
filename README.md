# Power-Aware Conformal Risk Control Under Deployment Shift

> **Current state (2026-12-30).** We train a beam search in simulated cities and use it at new mmWave sites. Its stopping rule is copied from simulation at a strict level, or set with 19 local sweeps by conformal risk control. Read the [draft paper](paper/unseen/main.pdf) (preprint in preparation, not peer reviewed).
>
> | Test | Result |
> |---|---|
> | MEASURED, six previously used sites, mixed drives | With four beams per round the network read 5.1 beams on average against 6.2 for GP-EI, a 17% saving. Misses averaged 7.9% and 8.7%, respectively. |
> | MEASURED, drives in recorded order | Network misses reached 27.3%. With one new sweep per drive, four of six sites were within 12% for the network and all six for GP-EI, though one GP-EI tower exceeded 12%. The fixed search stayed below 10% at each site without renewal. |
> | MEASURED, loss and timing | On misses the network lost 2.5 recorded dB on average against 1.6 for the fixed search. Its median of 1.1 ms per round on one M1 core exceeds the roughly 0.04 ms budget to beat the one-round list even with free feedback. |
> | MODELED rate, excluding computing | Against the best rival the change ranged from −5.0% to +2.6% when a round cost 14 readings. There was no average lead at 0 or 28. |
> | SIMULATED, four held-out cities, 256 beams, noise-free sweeps | With one beam per round the saving over GP-EI was 17–21% through 0.5 dB noise. With four jointly picked beams the exploratory estimate at 0.5 dB was 12%, uncertain across cities. No clear gain at 1 dB. |
> | Training cities | On the measured sites, three cities did nearly as well as 23. Excluding Tempe made little difference. |
>
> [G49](Paper2/G49/REPORT.md) checks ten consecutive drives. Even with renewal, both learned and Bayesian searches exceeded 12% in some windows at all four eligible sites. [G50](Paper2/G50/REPORT.md) finds that updating beam order reduced readings on each of three development sites.
>
> **Draft 13: 14 pages and a supplement.** Draft 13: new title "Simulation-Trained Neural Beam Search for 5G mmWave: Transfer to Measured Sites With a Strict Stopping Rule" (D125, owner approved). The journal version now has 14 pages, the OJ-COMS limit from 1 February 2027. Controls, fewer sweeps, recorded order by site, time and rate moved to a 4-page supplement. No result changed and no number was dropped. Not scored yet. [Paper](paper/unseen/ojcoms/main.pdf), [supplement](paper/unseen/supplement.pdf).
>
> **Draft 12: reviewed and corrected** ([scores](paper/unseen/REVIEW11.md), [G63](Paper2/G63/REPORT.md)). Three fresh reviewers scored draft 11: 6 and 5.5 of 10 for OJ-COMS (major revision), 4 and 3.5 for TWC (reject), and 7.5 for reproducibility with no wrong number found. Draft 12 answers what needs no new data. Site 6 was replayed with the right beam direction (G63): the saving falls to 17% over GP-EI and 21% over the best list, and one-round lists are now clearly cheaper when a round costs 14 readings. The paper now says that the threshold worked only when strict and that no rule for the level is confirmed. Open: a new measured place.
>
> **Draft 11: frozen test** ([G62](Paper2/G62/REPORT.md)). One frozen test on DeepSense scenario 41, fresh recordings on a used street, 47 m from the tower of Site 1: with the threshold copied at 2% the network missed 3.9% with 6.8 readings and met the primary mark. The 5% level failed (11.8%), 19 local passes gave 12.0%. With the mirrored beam order corrected, a planned side check, 1.4% and 3.7%. A new place is still untested.
>
> **Draft 10: headline corrected** ([G61](Paper2/G61/REPORT.md)). The search trained in simulation works at the six used sites, and so does its stopping threshold if it is set with a margin. Copied at 10% it misses 12.7% (worst site 19.5%). Copied at 5% it misses 5.0% on mixed drives and 9.5% in recorded order (worst 12.2%) with 5.6 readings; at 2%, 2.2% (worst 4.2%) with 8.0. The threshold from 19 local users misses 18.1% in recorded order. The margin has no guarantee and was found after looking: it needs fresh drives. No speed gain.
>
> **Draft 9 (its claim about the threshold is withdrawn).** The search trained in simulation can be reused at a new site (18% fewer readings than a Bayesian search on mixed drives, used sites); its stopping threshold cannot (up to 19.5% misses when copied). A local threshold also ages in recorded order. No speed gain is claimed.
>
> **Draft 7.** With batch sizes chosen in simulation ([G57](Paper2/G57/REPORT.md)) the network ties the tuned one-round list on used sites when a round costs 14 readings (22.5 against 22.7); its primary mark failed. In recorded order it misses 10.9% against 17.4%. Most of that gap is Site 4, with four later drives; without it 8.9% against 9.7%. [What limits it](Paper2/G56/REPORT.md). [Reviews](paper/unseen/REVIEW7.md).
>
> **Draft 6.** A learned one-round list ([G55](Paper2/G55/REPORT.md)) has a lower mean cost on three used sites but misses more in recorded order. [Reviews](paper/unseen/REVIEW6.md). At three development sites the [one-round list tuned separately](Paper2/G51/REPORT.md) beat the network in all 12 modeled rate settings at each site when a round cost 14 readings. The six-site results above used a different list tuned for climbing. [Request timing](Paper2/G52/REPORT.md) and [cached replay](Paper2/G53/REPORT.md) also favored the tuned list. [Fresh AI review](paper/unseen/REVIEW5.md).
>
> These comparisons are exploratory. See the [G48 report](Paper2/G48/REPORT.md), [tables and build instructions](paper/unseen/README.md) and [experiment code](Paper2/). Corrections: [docs/ERRATA.md](docs/ERRATA.md). The measured data are not included; see the data table below for sources and licences. **Sections below are older and kept as a record; where they differ, this box holds.**

**2026-12-23 review:** [review/](review/REPORT.md) contains the referee report, checks and candidate fix. [Week14/](Week14/REPORT.md) quantifies the simulated fallback cost. [Replay](review/README.md).

**New here? Read [the full story in plain words](docs/FULL_STORY.pdf) first.**

Research code and records for a paper in progress on **mmWave beam selection at a new
base-station site when only a few full beam sweeps are allowed**.

> **New collaborator? Start here:** read the plain-language status report
> [docs/STATUS_REPORT.pdf](docs/STATUS_REPORT.pdf) (same text in
> [docs/STATUS_REPORT.md](docs/STATUS_REPORT.md)). It explains what has been done, what
> worked, what failed, and what happens next. Then read [PROJECT.md](PROJECT.md) and the
> rules below.

## The idea in five lines

1. A base station can point its signal in 64 directions (beams). Trying all 64 is slow.
2. From a vehicle's position, a model ranks the beams; the tower tries a short list from the top.
3. The list length is chosen so that the **miss rate** (no tried beam within 1 dB of the best)
   stays at or below a target, e.g. 10%. The tool that gives this guarantee is
   **conformal risk control**.
4. The hard part: at a **new site** the model and the list length learned elsewhere can be wrong,
   and we may measure only a few full sweeps there.
5. Real measured data (DeepSense 6G, 60 GHz) is the final judge. Simulation (DeepMIMO,
   Sionna) gives breadth and is always labelled as simulated.

> **2026-12-22 audit:** several earlier claims are corrected or withdrawn; read [docs/ERRATA.md](docs/ERRATA.md) first.

> **2026-12-24 (simulated):** a classical kernel method tuned on 12 cities [matches our neural network](Paper2/G11/REPORT.md) in unseen Pokhara (27.5 and 27.7 beam readings; best simple rule 35.2). The [Pokhara test](Paper2/G10/REPORT.md) stays passed after a calibration repair (18.4% fewer than the simple rule), the Biratnagar test does not.

## Older status (2026-12-22)

| Part | State |
|---|---|
| Real-data method and results (Weeks 1–13, P0, Letter L1–L2) | Done. Main finding: calibrating at the new site keeps the 10% guarantee; borrowing calibration from other sites is unsafe (up to 24% misses) or wasteful. |
| One-shot confirmation on locked real site 8/9 (Week 8) | Done: 8.8% misses, lists 26 vs 35 beams. |
| Big simulated multi-city plan (Paper 2: G0, G1) | G0 passed; **G1 map-model check failed (NO-GO)**; scaling stopped. |
| Second unseen real site (College Ave, DeepSense 32–34) | **Done (E4, 2026-12-22):** the 2% miss target held (1.6% / 0.7%) and the ranking beat coarse search at equal readings. See `BM/E4/REPORT.md`. |
| Paper direction | Measured evaluation of conformal beam prediction (3GPP BM-Case1), aimed at IEEE TMLCN. Draft in `paper/bm/`. |

Details and the plan: [docs/STATUS_REPORT.md](docs/STATUS_REPORT.md).

## Project tree

```
.
├── README.md                 ← this file
├── PROJECT.md                ← research question, current focus, next decision
├── CLAUDE.md / AGENTS.md     ← rules for AI coding agents (also good rules for people)
├── SUPERVISOR_REVIEW.md      ← supervisor-style review and gated plan (2026-12-18)
├── requirements.txt          ← Python packages for measured-data experiments
│
├── docs/                     ← the project's memory
│   ├── STATUS_REPORT.md/.pdf ← plain-language status for collaborators (start here)
│   ├── build_status_pdf.py   ← rebuilds the PDF from the markdown
│   ├── LOG.md                ← dated research log: every run and result
│   ├── DECISIONS.md          ← decisions D1–D31 with reasons and dates
│   ├── DATA.md               ← every dataset: source, licence, location, status
│   ├── LITERATURE.md         ← related work and how we differ
│   ├── RESEARCH_PLAN.md      ← reviewer-driven plan (2026-12-19)
│   ├── PAPER2_PLAN.md        ← big-paper plan (multi-city → Pokhara)
│   └── SIM_PLAN.md           ← simulation plan
│
├── Week1/ … Week13/          ← real-data experiments, one folder each
│   ├── PROTOCOL.md           ← written BEFORE running (pre-registration)
│   ├── REPORT.md             ← what was run, what came out, what it means
│   ├── *.py                  ← the code
│   └── results.csv.gz, summary.txt, run.log
│
├── P0/                       ← audit: claim robustness, GPS lag, literature (2026-12-19)
├── Letter/                   ← letter experiments L1 (protocol) and L2 (results)
├── Paper2/
│   ├── G0/                   ← headroom pilot (PASS) and lower-bound theory checks (D4, D4′)
│   └── G1/                   ← frozen city list, map-model feasibility check (NO-GO)
├── Sim/                      ← simulation code (Sionna, DeepMIMO), realism gates 0 and 0b
├── paper/                    ← earlier IEEE draft (main.tex, figures from committed results)
├── archive/                  ← early synthetic studies; reference only, not for claims
└── data/                     ← downloaded datasets (NOT in git; see docs/DATA.md)
```

Experiment folders, briefly:

| Folder | Question | Answer in one line |
|---|---|---|
| [G67](Paper2/G67/REPORT.md), [G68](Paper2/G68/REPORT.md), [G69](Paper2/G69/REPORT.md) | Can automatic stopping save readings versus fixed 2%? | SIMULATED only. Delayed relaxation saved 1.38% on fresh draws at existing towers. |
| `Week1` | Where to take pilot sweeps? | Spread them along the route; clustering hurts. |
| `Week2–3` | Does a model trained elsewhere beat local lookup? | Mostly no; small hint at 3 sweeps (exploratory). |
| `Week4–5` | Variable-length conformal lists; how to split sweeps | Local calibration keeps 10%; borrowed cutoff misses up to 26%; 6 fit + 9 cal best. |
| `Week6–7` | Difficulty-aware lists | 3–7 beams shorter, guarantee kept. |
| `Week8` | One-shot test on locked site 8/9 | Confirmed: 8.8% misses, 26 vs 35 beams. |
| `Week9` | Metadata audit script for new DeepSense scenarios 31–35 (no report) | College Ave (32–34) picked as next unseen site (see docs/DATA.md). |
| `Week10–11` | Misses within request groups | Hard-request claim dropped; per-group calibration costs list length. |
| `Week12–13` | Baselines and calibrated search | Model-free coarse search uses fewer readings than any list. |
| `P0` | Audit before new theory | Claims robust; scenario 3 has ~6.5 m GPS lag. |
| `Letter` | Six pre-registered letter claims | Consolidation of earlier results, not independent confirmation (ERRATA E5). |
| `Paper2/G59` | Does any frozen configuration meet both the 20.86 cost budget and 10% at each site at ten requests per drive? | No. [Next strategy](docs/METHOD_STRATEGY.md) |
| `Paper2/G63` | Site 6 with the right beam direction (measured, post hoc) | Thresholds behave as before; rivals gain more than the network |
| `Paper2/G62` | Does the copied margin hold on recordings never used before? (measured, frozen, one run) | Yes at the 2% level, no at 5%. Same street as Site 1 |
| `Paper2/G61` | Can the stopping threshold be copied from simulation? (measured, used sites) | Yes with a margin, for the network. Not at the 10% level |
| `Paper2/G60` | Does choosing beams from whole predicted profiles shorten a one-round list? (simulated) | No. 21% more costly than the G55 trees, stopped |
| `Paper2/G51` | Does adaptive search beat a separately tuned list at 14? | No at all three development sites. |
| `Paper2/G52` and `G53` | Is the network faster in software? | No with either caching setup. |
| `Paper2/G49` | Do site averages hide short runs of misses? | Yes, including after renewal. |
| `Paper2/G50` | Does updating the beam order reduce readings? | Yes on three development sites, with the same trained model. |
| `Paper2/G0` | Is there room to improve at 128/256 beams? | Yes (PASS); theory bound valid but 3–8× loose. |
| `Paper2/G1` | Can a city-map model aim well in an unseen city? | No (7–40° error vs 2–5° needed): NO-GO. |
| `BM/E0–E7` | New formulation (3GPP BM-Case1): read 8 beams, network ranks rest, conformal K | ~15 readings at 1–2% misses; beats coarse search at equal readings, not 20-reading search; see `BM/CLAIMS.md`. |

## Rules everyone follows

1. **Locked sites.** DeepSense scenarios 5, 8, 9 were used once for confirmation; never tune on them. Scenarios 6, 32 to 34 and 41 were also used once. No unread measured site is left.
2. **Sites, not scenarios.** {1,2}, {3,4}, {8,9} share a tower: treat each pair as one site.
3. **Split by whole drives (sequences)**, never random rows.
4. **Protocol before results.** Every experiment folder has a `PROTOCOL.md` committed before the run. Anything found after looking is labelled exploratory.
5. **Simulated results are always labelled** and never pooled with measured results.
6. **Report failures; never silently overwrite a reported number.**
7. **Update the records** (`docs/LOG.md`, `docs/DECISIONS.md`, `docs/DATA.md`, `PROJECT.md`) after every experiment or decision.

## Setup

Measured-data experiments (system Python 3, CPU is enough):

```bash
pip install -r requirements.txt
```

Simulation (Python 3.12 virtual environment `Sim/.venv`, not in git): sionna-rt 2.2.1,
mitsuba 3.9.1, trimesh, shapely; the Paper 2 map model uses torch (runs on an Apple M1 GPU via
MPS, set `PYTORCH_ENABLE_MPS_FALLBACK=1`).

## Data (not in this repository)

| Data | Where to get it | Put it in | Licence |
|---|---|---|---|
| DeepSense 6G scenarios 1–9 (via Morais & Alkhateeb code release) | `git clone https://github.com/jmoraispk/Position-Beam-Prediction.git Week1/data` then `git -C Week1/data checkout a95188eb527b94cc93d83e0b56d0f8cc27ae4dbf` | `Week1/data/` | CC BY-NC-SA 4.0 |
| DeepSense 6G scenarios 32–34 (College Ave) | deepsense6g.net scenario pages (free sign-in) | `data/deepsense/` | CC BY-NC-ND |
| DeepMIMO v4 city scenarios | deepmimo.net | `data/deepmimo/` | see deepmimo.net |
| OpenStreetMap buildings | Overpass API (small extracts are in `Sim/osm/`) | `Sim/osm/` | ODbL |

Full details, versions and status: [docs/DATA.md](docs/DATA.md). Cite DeepSense 6G and the
Morais & Alkhateeb paper ("Position Aided Beam Prediction in the Real World", ICC 2023)
when using these results.

## Reproduce an experiment

Each experiment folder runs on its own, e.g.

```bash
cd Week5 && python3 budget.py
```

The exact command, runtime and seed are in each folder's `REPORT.md`.

- [Nepal geographic project figure](figures/geography/README.md) — real streets with simulated towers.

## E28 follow-up and reviewer kit

- [Week15](Week15/REPORT.md) preserves the original Pokhara GPS3 evaluation and audits affected simulations.
- [Week16](Week16/REPORT.md) contains the corrected search implementation and comparison, with six small development checkpoints.
- [Week17](Week17/REPORT.md) evaluates the measured letter using full drive-level refits.
- [Week18](Week18/PROTOCOL.md) contains the frozen, approval-gated external test.
- [Reviewer replay](reviewer/README.md) and [archive](BeamReview.zip). Rebuild locally with bash reviewer/check.sh using the existing feature caches and Week1 data. Run replay.py inside the extracted folder.

[Week18 result](Week18/REPORT.md) supersedes pending status. [Nepal confirmation replay](NepalConfirmation.zip) reproduces the simulated comparison from cached inputs.

[Week19](Week19/REPORT.md) — out-of-city fallback prediction, matched classical policies, nine checkpoints and [replay package](FallbackReview.zip).


## 2026-12-24 · Measured letter

[Measured WCL letter](paper/wcl/README.md) with the revised manuscript, statistical replay and novelty review.

## 2026-12-26 · Paired reliability audit

[Week20 report](Week20/REPORT.md) · [Scoring and rollout instructions](Week20/README.md) · [Single-beam proof](Paper2/G28/SAFE_STOP.md) · [Measured journal revision](paper/journal/revision/README.md). Keep the simulation separate from the measured draft.

## Rerun the unseen-city result

[reviewer/unseen](reviewer/unseen/README.md) — check hashes, replay and rescore the one-time test G31 from a fresh clone (needs the artefact zip). [Strict review](docs/STRICT_REVIEW.md) and [stress test](Paper2/STRESS_G30/REPORT.md), 2026-12-27.

## Licence

The code is under the [MIT licence](LICENSE). The licence does not cover:

- **Datasets.** DeepSense 6G and DeepMIMO are not ours and keep their own terms.
- **Map data** and files derived from it (`Sim/osm/`, scenes, the simulated arrays in the zip files): © OpenStreetMap contributors, ODbL.
- **Papers and reports** (`paper/`, `docs/`): © the authors. `IEEEoj.cls` belongs to IEEE.
