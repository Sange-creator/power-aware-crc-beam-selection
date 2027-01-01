# Unseen-city paper, draft 15 (2027-01-02)

Draft 15 adds what draft 14 left out about the 0.5 dB test and about the rule that chose 5%. [Validation](REVIEW15.md).

## Unseen-city paper, draft 14 (2026-12-31)

[Validation](REVIEW14.md) covers the remaining [Site 6 corrections](../../Paper2/G64/REPORT.md) and [half-dB sensitivity](../../Paper2/G65/REPORT.md). The [journal manuscript](ojcoms/main.pdf) keeps 1 recorded dB as primary. The [supplement](supplement.pdf) separates rescoring unchanged decisions from recalibration at 0.5 dB.

Run these commands from the repository root. The first three check the historical 32 values, main table and controls, and sensitivity rows respectively. See [reproduction instructions](../../Paper2/G65/REPRODUCE.md) for local replay requirements. Generating figures requires Matplotlib. Building the preprint, journal version and supplement requires Tectonic.

    python3 paper/unseen/checks.py --verify
    python3 Paper2/G65/audit.py
    python3 Paper2/G65/summarize.py --verify
    python3 paper/unseen/figures.py
    python3 paper/unseen/build.py

## Draft 13 (2026-12-30)


Draft 13 has a new title (D125) and 14 pages in the journal version. Controls, recorded order by site, time and rate moved unchanged to [supplement.pdf](supplement.pdf). Build all three PDFs with `python3 paper/unseen/build.py`; it also checks the references between them.

## Draft 12 (2026-12-30)

Draft 12 answers the [reviews of draft 11](REVIEW11.md): Site 6 with the right direction ([G63](../../Paper2/G63/REPORT.md)), thresholds compared at equal strictness, the frozen test reported in full, narrower claims.

## Draft 11 (2026-12-30)

Draft 11 adds the frozen test on scenario 41 ([G62](../../Paper2/G62/REPORT.md); `tab_fresh.tex` from `python3 Paper2/G62/table.py`) and states that the direction input at Site 6 was mirrored (E42).

## Draft 10 (2026-12-29)

Draft 10 withdraws the claim that the stopping threshold cannot be copied ([G61](../../Paper2/G61/REPORT.md), [review of draft 9](REVIEW9.md)). Copied with a margin it works on the six used sites; set with 19 local users it has a bound for mixed drives but misses more in recorded order. `tab_main.tex`, `tab_copy.tex` and `fig_threshold` come from G61.

**Journal version:** `ojcoms/main.pdf` for IEEE OJ-COMS, same text in the official template. It is generated: edit only `main.tex`, then run `python3 paper/unseen/build.py`. The preprint stays `main.pdf`, because the journal template prints the journal's logo and dates.

## Draft 9

Draft 9 cuts the paper to one message: the search can be reused, its stopping threshold cannot. The main text is about five pages with one results table (`tab_main.tex`). That second half is withdrawn. Settings, noisy readings, per-site tables, recorded order, time and rate, simulated cities and further limits are in Appendices A to G. No result was changed or dropped.

`main.tex`, `refs.bib`, PDF `main.pdf`. Plan and claims: [OUTLINE.md](OUTLINE.md).

[Draft 8 review](REVIEW8.md). [G59](../../Paper2/G59/REPORT.md) adds cost accounting for the later batch sizes from stored results. Run `python3 Paper2/G59/g59.py` from root.

[Draft 7 review](REVIEW7.md), [draft 6 review](REVIEW6.md), [draft 5 review](REVIEW5.md) and [G51–G53 reproduction instructions](../../Paper2/G51/REPRODUCE.md). The separately tuned list and timing comparisons cover Sites 1–3 only. The six-site tables retain the original comparator tuned for climbing.

[Draft 4 review](REVIEW4.md). The two new exploratory checks appear in the measured section. [G49](../../Paper2/G49/REPORT.md) computes consecutive-drive windows and a post hoc draw-count check from stored summaries. [G50](../../Paper2/G50/REPORT.md) freezes the initial network ranking on three development sites. Run `python3 Paper2/G49/g49.py` and `python3 Paper2/G50/g50.py` to reproduce their text results. G50 needs the local measured data, model weights and G37 traces. Neither is needed to compile the PDF.

[G48](../../Paper2/G48/REPORT.md) supplies the served-beam loss, modeled rate, timing and BeamCount results in recorded order. The rates exclude computing. The historical G48 results precede the Site 6 correction. Use the G64 results for current comparisons. For a list ranked in advance, use the separate computing and waiting costs in the paper.

Measured numbers come from [G37](../../Paper2/G37/REPORT.md) (scenario 3 repaired), rivals from [G39](../../Paper2/G39/REPORT.md), ablations from [G38](../../Paper2/G38/REPORT.md), fewer local sweeps from [G40](../../Paper2/G40/REPORT.md), recorded order from [G44](../../Paper2/G44/REPORT.md), number of cities from [G45](../../Paper2/G45/REPORT.md), joint picks in Nepal from [G47](../../Paper2/G47/REPORT.md), list rounds from [G46](../../Paper2/G46/rounds.py), other simulated ones from G30 to G32, G35, G36 and STRESS_G30. Sites 1 to 6 are A, B, E, F, H, C in the code. Red marks in the PDF are open points: contact e-mail, funding, AI-use statement.

Batch sizes, adaptive level and reports in steps come from [G57](../../Paper2/G57/REPORT.md), [G56](../../Paper2/G56/REPORT.md) and [G58](../../Paper2/G58/REPORT.md), the learned list from [G55](../../Paper2/G55/REPORT.md).
