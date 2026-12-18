# Paper draft

`main.tex` (IEEEtran journal), `refs.bib`, figures in `figs/` built by `figures.py` from committed results.

Build, from the project root:

    python3 paper/figures.py
    cd paper && tectonic main.tex

## Every number's source

| Section | Source |
|---|---|
| Borrowed vs local cutoff, budget split | `Week5/REPORT.md`, `Week5/results.csv.gz` |
| Difficulty-aware lists | `Week6/REPORT.md` |
| Hard requests, weighted baseline | `Week7/REPORT.md` |
| Held-out confirmation | `Week8/REPORT.md`, `Week8/results.csv.gz` |
| Simulation (failed gate) | `Sim/gate0/REPORT.md` |

## Open items before submission

- Authors, affiliations, funding; public code link.
- Verify every reference marked VERIFY in `refs.bib` (several are from abstracts or memory).
- Read SCAN-BEST in full; check that our "SCAN-BEST style" baseline matches its weighted CRC, or rename it.
- Decide on a simulation appendix.
- Target venue format and page limit (IEEE TCCN or TWC).
- Consider more unseen measured sites (current confirmation is one independent site).
