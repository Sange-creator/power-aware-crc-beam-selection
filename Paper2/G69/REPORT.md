# G69 · Frozen check on fresh SIMULATED draws, 2026-12-31

Passed the preregistered simulation test (ce7eff7). Same 15 towers,
new simulated samples and noise. No additional calibration sweeps.

| Rule | Mean misses | Worst trial across three networks | Trials over 10% | Readings |
|---|---:|---:|---:|---:|
| Old automatic (5%) | 4.052% | 14.990% | 10/180 | 5.2292 |
| Fixed 2% | 1.451% | 6.706% | 0/180 | 7.0846 |
| G68 delayed | 1.523% | 6.903% | 0/180 | 6.9867 |

The old selector averaged away hard trials. The new one screens each
training trial and keeps the first four readings at the strict 2% setting.
It relaxes the score cutoff by 0.1 afterward. This trades 0.072 percentage
points more misses for 1.38% fewer readings than fixed 2%. All five cities
saved readings. It costs more than the old rule. No full scans occurred.
The worst individual network result was 8.284% for both strict and delayed.
Two individual runs did exceed 10% during G68 development. No guarantee
for future trials or new places. No measured sites were accessed.

## Reproduce

From the project root with G33 models and simulation files available,
run python3 -u Paper2/G69/check.py in a separate checkout (60.91 seconds
on MPS, torch 2.11.0). Seeds [69,tower,draw] and ordering in PROTOCOL.md.
See summary.txt for city values and results.csv.gz for all paired rows.
Run python3 Paper2/G69/verify.py with the saved traces to recount all
2,160 rows without model inference. All matched.
