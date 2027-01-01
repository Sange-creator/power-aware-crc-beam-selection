> **2026-12-23 review:** Read [Week17](../../history/Week17/REPORT.md) before submission. The original letter is preserved. Its fixed-fit intervals and retrospective 8/11 finding require explicit qualification. The alternative drive-level sensitivity has wide split ranges.

# Letter draft: a study of limits

`main.tex`, `refs.bib`; PDF: `main.pdf` (4 pages). Candidate venue: IEEE Wireless Communications Letters. A search summary of its pages gave a 5-page limit and no page charges up to 4 pages; confirm on the site before submitting.

    python3 paper/label/figures.py         # figures and tables, from BM/E11, E12, E16, E17
    python3 paper/label/check_numbers.py   # recomputes most numbers quoted in the text
    cd paper/label && tectonic main.tex

| Part of the letter | Source |
|---|---|
| Ceiling, floor, stopped vehicles | BM/E11 `stage2_*.txt` |
| 16 beams and Fig. 2 | BM/E12 `e12.txt`, BM/E16 `gaps.txt` |
| Lists, Fig. 1, Tables I and III | BM/E17 `results.csv` |
| Table II | BM/E16 `dev.txt`, `frozen.txt` |
| Tightness on simulated labels | BM/E16 `gaps.txt` |
| Commercial 5G | BM/E13 `REPORT.md` |
| 13-beam search | BM/E8 `REPORT.md` |

## Open before submission
1. Authors, affiliations, funding, and the AI-use disclosure IEEE asks for.
2. Whether to release code (the DeepSense data may not be redistributed).
3. Read the published version of SCAN-BEST (only arXiv v1 was read) and the unread parts of Correia et al. and Sason and Verdu.
4. Hashir et al. (IEEE Access 2025) report higher scores with beam powers as input. The draft covers this case without naming the paper, because we have not asked the authors.
5. Tell the AL-Fadhli group, or at least re-check their status, before citing work in preparation.
