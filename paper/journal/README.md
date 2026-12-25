# Journal draft 3 (2026-12-25), for IEEE OJ-COMS

**Changed from draft 2:** 95% intervals, learned rivals, a rate model with feedback rounds, a method figure (`Paper2/G27`).

`main.tex`, `refs.bib`, PDF `main.pdf` (6 pages). Proof with notes: `PROOF.md`. History of the plan: `OUTLINE.md`. Submission files: [submission](submission/CHECKLIST.md).

    python3 paper/journal/figures.py         # figures and tables from Paper2/G17, G22-G27
    python3 paper/journal/check_numbers.py   # recomputes numbers quoted in the text
    python3 paper/journal/check_theorem.py   # simulation of the theorem on made-up losses
    cd paper/journal && tectonic main.tex

**Changed from draft 1:** the 6-sample lag of scenario 3 is removed in all main results, with the recorded version next to them (G21, G22, E30). Savings are now 11 to 37% at six sites instead of 17 to 41% at five. The 29% misses at Site 2 are presented as the effect of a recording fault; 15.5% remain. Tables I and II use 500 splits (G25; 100 splits had given up to 41%). **New: one fresh site, opened once, both marks met (G26, Section VI).** Also new: leave-one-out (G23), other ways to renew (G24), algorithm box, wider related work.

Sites 1 to 6 in the paper are A, B, E, F, H, C in the code. Commands per table: [REPRODUCE](submission/REPRODUCE.md).
