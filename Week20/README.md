# Noisy beam selection review kit • SIMULATED

Read REPORT.md, PROTOCOL.md, EXPLORATORY.md and ../Paper2/G28/SAFE_STOP.md together. The measured journal alternative lives separately at paper/journal/revision. Only the paired development simulation is described here.

## CPU verification from the private trace bundle

Use Python 3.14.7, NumPy 2.4.4 and pandas 3.0.2, or install the pinned versions in an isolated environment. From the extracted directory run

    python3 -m pip install -r Week20/requirements.txt
    python3 -B Paper2/G28/test_safe_stop.py
    python3 -B Week20/test_audit.py
    python3 -B Week20/check.py

check.py reads the archived inputs, replays all policies and checks the independent per-user calculations. Running replay.py and mixture.py instead rewrites output summaries in place. No model weights, deserialization of pickles, GPU or network needed for scoring. Derived simulated traces are for local review. Check upstream redistribution terms before public release.

## Rollout regeneration in the source workspace

Requires the original simulator artifacts in Sim/out, v1 checkpoint, BeamCount tree and kernel priors. See Paper2/G28/matched/trace_audit.json for version and input hashes. Only use trusted local checkpoints. No training step. To regenerate all traces, use an isolated copy containing the model and source artifacts without existing matched/*.npz or matched/batch4/*.npz files. The rollout script normally resumes from cached tower files. From the project root run

    python3 -B Paper2/G28/test_matched_rollouts.py
    python3 -B Paper2/G28/matched_rollouts.py
    python3 -B Paper2/G28/matched_rollouts.py --batch 4
    python3 -B Paper2/G28/matched_audit.py
    python3 -B Week20/floor.py
    python3 -B Week20/replay.py
    python3 -B Week20/mixture.py

For a single-tower non-overwriting rollout check use matched_rollouts.py --replay-one. The audit hashes scientific arrays independently of elapsed time. Different hardware may change floating-point ties. Byte hashes of new NPZ files also change with timing metadata. Keep the original manifest and report any differences.

## Table guide

* net is frozen G28 v1, count is BeamCount with its fitted tree stop rule. safe is the primary rule, fixed uses a constant number of search steps per calibration set, legacy is the retired one-scan policy with actual terminal failures counted. These are discrete choices of 256 transmit beams in simulation.
* results.csv.gz contains individual test queries. User IDs are only unique within towers and may recur across splits. Group by sigma, policy, method, city, tower, split, then user. Thresholds can be infinite. bound is an analytic upper bound under the assumptions, never a confidence interval. A missing bound denotes no certificate.
* split.csv, tower.csv, city.csv and overall.csv aggregate with equal weight at each level. P95 is the average of within-split empirical 95th percentiles. terminal_miss and early_miss are joint fractions of all requests. Cost at feedback price c = readings + c times rounds + 11.264. This deliberately charges the same nominal reference acquisition to both policies. It excludes the additional cost of obtaining trusted labels and of running each controller. timings.csv measures full cached rollout generation, including calibration, all 72 prefixes and transfers. It is not online inference latency.
* batch4 contains the paired four-probe sensitivity, and coin files contain only the post-hoc randomized policy analysis. coin_branches.csv records both branches and weights. Aggregate before rounding. Its rank-two row by itself is not guaranteed at 10%.
* Matched noise identifies each request by city, tower, split, row and beam. Terminal random seeds are separate. G4 and G28 assumptions are discussed in the report. Neither these arrays nor the associated proof address transfer to an unseen physical network.

Run python3 -B Week20/figure.py with matplotlib 3.10.9 to regenerate the optional plot. From the project workspace run python3 -B Week20/bundle.py for the private CPU scoring archive. It includes frozen trace inputs and scoring code. The private frozen archive supports new inference rollouts and the floor audit. The original workspace is required for earlier map preprocessing. Compare the unzipped archive to SHA256SUMS using shasum -a 256 -c SHA256SUMS.

## Frozen rollout archive

Week20-frozen.zip is the separate private archive of simulator inputs, executable source, trained weights and manifests. From a trusted extraction of that archive run sh Week20/run.sh in the recorded environment. It includes an input manifest and the full 15 development towers. It excludes measured data, held-out city observations and training corpora. The serialized tree requires a trusted archive and a compatible scikit-learn version. The three scripts for traces, scoring and verification are run in order. The frozen input archive supports inference, not retraining. Do not combine the two archives into one working directory if testing fresh rollout generation.
