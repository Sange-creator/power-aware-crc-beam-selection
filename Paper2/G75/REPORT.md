# G75 · One neural ranker for two beam counts

**SIMULATED only.** Both prespecified targets passed. The same weights handled both sizes in each of three training runs. The primary adaptive list reduced readings relative to the most economical non-neural list by 25.13% at 34 and 21.09% at 64, with mean misses below 10%. However, the neural ranking with a common calibrated length used fewer readings and missed less often at both sizes. The evidence supports the ranking, not a benefit from the adaptive length rule.

| Beams | One-round method | Mean readings | Misses | Worst city misses | Mean loss in recorded dB |
|---|---|---:|---:|---:|---:|
|34|Adaptive neural|10.17|9.44%|11.01%|0.420|
|34|Fixed-length neural|9.92|7.83%|9.35%|0.385|
|34|Context kernel|13.58|7.59%|8.84%|0.441|
|34|Nearest angle|17.28|8.49%|9.17%|0.360|
|34|Context frequency|17.32|8.27%|9.09%|0.421|
|64|Adaptive neural|17.48|9.41%|11.41%|0.434|
|64|Fixed-length neural|16.58|8.56%|9.53%|0.417|
|64|Context kernel|22.16|8.29%|10.09%|0.476|
|64|Nearest angle|31.42|9.12%|9.86%|0.383|
|64|Context frequency|26.22|8.36%|9.43%|0.433|

A miss means more than 1 recorded dB below the best available beam. The kernel had fewer misses than either neural method on average. These comparisons use the same calibration target, not matched realized risk. Adaptive misses exceeded 10% in Dhaka and Prague at 34 and Dhaka and Nairobi at 64. Fixed neural stayed below 10% in each city average. Adaptive cost 2.53% and 5.48% more readings than fixed. Across the three seeds, adaptive mean misses ranged from 9.22–9.64% and 9.22–9.57%, respectively.

## What was tested

[Protocol](PROTOCOL.md) 7626d10 preceded training. [Model](model.py), evaluation code and three checkpoints were frozen in 2eea146 before testing. Each scorer uses a shared per-candidate layer and mean and maximum pooling. Candidate features use known steering angles, position and 25 local sweeps. There is no input neuron tied to a sector index. The only size-specific step selects the simulated codebook. Both sizes occurred in training. This does not test a previously unseen count.

Each list is selected before taking measurements. The adaptive method uses predicted probability mass to vary length by user. The fixed neural version uses the same ranking but chooses one length per calibration set. Both calibrate on 19 users. All five methods use one round, serve the strongest probed beam, and exclude setup sweeps from per-request cost.

G33 inputs supplied 71 training towers after excluding chicago_2 for insufficient tiles. Evaluation used 15 towers across five development cities with no training city overlap. Twelve paired draws per tower gave 19,174 evaluation requests per size and seed. Locations can recur across draws. Results average users within draw, draws and seeds, then towers and cities equally. The 34 directions are a rounded subset of the 64-beam grid. This reduced the best achievable signal by 0.0526 recorded dB on average. Adaptive loss relative to the original 64-beam maximum was 0.4728 dB at 34 versus 0.4335 at 64. Lower reading count at 34 does not imply better physical coverage.

No Boston data, locked sites, new field recordings, G68 changes or manuscript changes. The code assumes known pointing directions and complete context and calibration sweeps. Boston's unresolved sector mapping, missing values and signal scale still preclude direct validation. These are existing simulation environments, not a new location result. The fixed-length result is a secondary comparison, not a newly confirmed selector. No protocol changes.

## Reproduction

Use Python 3.14.7, NumPy 2.4.4, PyTorch 2.11.0, CPU with two threads and the G33 cache. From Paper2/G75, run `python3 summarize.py` and `python3 verify.py`. The latter shares task generation and features but independently reconstructs ordering, calibrated lengths and serving decisions. It matched all 5,400 rows. The main run tested permutation equivariance, normalized probabilities, strict ties, budget bounds and invariance of query features to query powers. See [summary](summary.txt), [verification](verify.txt), [split and checksums](frozen.json) and [results](results.csv.gz).

For full reruns use a new sibling folder under Paper2 with copies of model.py, run.py and summarize.py only. Run `python3 run.py train`, then `python3 run.py evaluate`, then `python3 summarize.py`. The original outputs are protected against accidental reruns. Seeds 7501–7503 and evaluation seeds [7500, sorted tower index, draw]. Training 15.87 s, evaluation 2.01 s excluding startup, verification 4.24 s including startup. No paper table changes proposed.
