# Journal draft 1 (2026-12-24)

`main.tex`, `refs.bib`, PDF `main.pdf` (4 pages). Proof with notes: `PROOF.md`. Plan and history: `OUTLINE.md`.

    python3 paper/journal/figures.py         # figures and tables from Paper2/G14-G18
    python3 paper/journal/check_numbers.py   # recomputes numbers quoted in the text
    python3 paper/journal/check_theorem.py   # simulation of the theorem on made-up losses
    cd paper/journal && tectonic main.tex

| Part | Source |
|---|---|
| Savings, Table I, Fig. 1 | Paper2/G15 |
| Fewer sweeps, noise, first drive-order test | Paper2/G16 |
| Borrowed lengths | Paper2/G14 |
| Parts of the method, Table II | Paper2/G18 |
| Drift and rolling sweeps, Table III, Fig. 2 | Paper2/G17, G19 |
| Other targets and tolerances | Paper2/G19 |
| Simulated cities | Paper2/G11 |

Sites 1 to 6 in the paper are A, B, E, F, H, C in the code.

## Open before submission
1. A fresh measured site (scenario 6, protocol drafted in Paper2/G20; owner decides).
2. Title, authors, funding, data and code statement, AI-use disclosure (owner).
3. Read SCAN-BEST as published and Barber et al. Theorem 2 word for word; re-check the AL-Fadhli project.
4. The conformal beam sets of SCAN-BEST and Deng et al. were not run as rivals.
5. The cause of the drift is unknown.
6. The other tool's letter work in `paper/label` and `paper/wcl` must not share tables with this paper.
