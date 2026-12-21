# Paper draft

> **Correction 2026-12-22:** see [docs/ERRATA.md](../docs/ERRATA.md) — E1, E2, E11 (draft efficiency and borrowed-unsafe claims must change before any submission). Numbers below are kept as originally reported.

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
| Simulation (failed gates) | `Sim/gate0/REPORT.md`, `Sim/gate0b/REPORT.md` |

## Open items before submission

- Authors, affiliations, funding; public code link.
- References checked 2026-12-19: all arXiv entries against arXiv API metadata; DeepSense, ICC 2023 and ICLR 2024 venue details from publisher/proceedings pages. Re-check `posthoccp` and `mlwcp` for published versions before submission.
- SCAN-BEST read in full (TeX source): our weighted baseline is the same mechanism (classifier likelihood ratio, test weight at +∞ ≡ threshold α − ω′ for 0/1 loss), applied to our score and GPS features. Its evaluation is one simulated indoor room with LoS-ratio shift, not a new site.
- Decide on a simulation appendix.
- Target venue format and page limit (IEEE TCCN or TWC).
- Consider more unseen measured sites (current confirmation is one independent site).
