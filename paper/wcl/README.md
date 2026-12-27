# When the Strongest Beam Changes Across Drives
Saange Tamang and Sulav Kandel · IEEE Wireless Communications Letters working draft

Read [main.pdf](main.pdf) for the two-column letter and [review.pdf](review.pdf) for double-spaced review. [NOVELTY.md](NOVELTY.md) explains the remaining scientific risks. [PROTOCOL.md](PROTOCOL.md) distinguishes the initial analysis from follow-up checks. Both use previously explored measured data.

## Reproduce from this directory

Use Python 3.14.7 and Tectonic. Obtain the processed data under its source license. No raw data are bundled.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
git clone https://github.com/jmoraispk/Position-Beam-Prediction.git source-data
git -C source-data checkout a95188eb527b94cc93d83e0b56d0f8cc27ae4dbf
python verify.py source-data/Gathered_data_DEV
python plot.py
tectonic main.tex
tectonic review.tex
```

The verifier checks INPUTS, reruns analyse.py, sensitivity.py and plot.py in temporary storage, compares numerical outputs and checks both LaTeX tables. See verify.log for the local run. This is a same-code replay. Independent replication remains open.

In CSV files site means scenario, M is codebook size, K is probes and tol is tolerance in dB. Zero denotes exact index. results and sensitivity contain split summaries. pairs reports spatial comparisons and influence deletes one sequence at a time. paired reports quantiles and tie fractions across refits. The quantiles describe partition variability and cannot serve as population confidence limits.

## Before uploading

Confirm author order, corresponding author, institutional affiliations, complete postal and email addresses, funding, overlap with other papers and AI disclosure with both authors. Add verified details to authors.tex and acknowledgments. Check citations, obtain both authors' approval, rebuild and recheck the [WCL guidelines](https://www.comsoc.org/publications/journals/ieee-wcl/policies-guidelines). The internal review archive contains audit notes and is separate from the journal uploads.
