# OJ-COMS alternative for author review

This folder leaves the original journal draft and submission package unchanged under D83. It contains a stand-alone LaTeX draft with the original tables, figures, references and IEEE class. The eight-page PDF uses the existing measurements and saved summary files. No new measurements, tuning or model training were performed. The text concerns the 64-beam measured manuscript. It does not claim results for G28.

## Corrections and interpretation

* The full-scan proof requires zero terminal loss under the same power vector used for both selection and scoring. The added inequality separates the as-read miss from a recorded-power miss. G16/robust.py calibrates the perturbed loss in the G22 noise experiment, then scores the recorded loss. The latter reaches 10.1% at Site 3. The comparison reports the saved G22 precision of 11.95 versus 14.69 readings, avoiding double rounding.
* Site 2 switches from a 5% excess cost to an 11% saving after label-informed alignment. No independent evidence establishes the cause. Both directions are stated in the abstract.
* The G26 primary design reuses sweeps. Its bootstrap reweights 12 drive summaries with overlapping fits. The 46–48% range is descriptive. The alternative with 24 map and nine calibration sweeps has distinct drives and a marginal guarantee under the stated sampling assumption.
* A rate below the historical 10% plus two standard errors screen can exceed the nominal target. Fixed-role rates without refresh exceed 10% at three sites, and borrowed cutoffs exceed it at two. Neither screen certifies deployment reliability. The jackknife and bootstrap do not address post hoc design choices.
* The cost model distinguishes shared acquisition costs, incremental renewal and latency. The full acquisition payback estimate charges the lookup alone. The 2.4 reading-equivalent feedback break-even assumes equal compute cost. No timing was measured.

## Checks

From this folder, with the original repository and Python environment available, run

    python3 -B check_numbers.py
    python3 -B ../check_theorem.py
    tectonic main.tex

The first script checks 53 numerical phrases against archived outputs, the corrected target violation counts, abstract length, and byte equality of figures, tables and class assets with the parent draft. The second is the original synthetic sanity check, not a proof of noisy validity. Some numbers rely on rounded summaries. The LaTeX build reports vertical box warnings with the IEEE class. Author contact, funding and disclosure approval are still pending. The submission material one directory up belongs to the older draft and must be reconciled before use.
