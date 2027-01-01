# G75 · One variable-size neural model for 34 and 64 beams

SIMULATED only. Written before implementation, training or scoring. Inspecting G33 code and filenames informed the design. No measured data, new maps, downloads, locked sites, changes to earlier experiments or manuscript. Test engineering feasibility and comparative efficiency on existing simulated development cities. No claim about Boston, new hardware, G68 or feedback-dependent search.

## Data and split

Use the cached G33 16-antenna ray-traced channels and its signal, view and tile sampling functions. Use G33 training towers only, excluding Varanasi and the five development cities. The fixed evaluation cities are Nairobi, Prague, Dhaka, San Francisco and Columbus (three towers each). They were used in prior research. Check city disjointness. For each task draw one user per distinct 10 m tile, 25 context, next 19 calibration, then up to 150 evaluation users. Require at least one evaluation user. Skip training tasks with fewer than 45 tiles and report exclusions. Never select a model using development outcomes.

Use all 64 original steering directions over ±45 degrees or the 34 distinct original directions nearest an equally spaced grid including both endpoints. No interpolation, artificial beam powers or zero padding. Record signal once on the parent grid then slice before context processing and labels. The maximum and 1 recorded dB success criterion are relative to available beams. Report loss against the parent peak separately to expose the effect of reduced coverage. This subset is not the Talon codebook.

## Method

Train one shared per-beam neural scorer with permutation-invariant pooling across candidate beams and a variable-length softmax. Inputs use only angle, position and summaries of 25 complete local context sweeps. No query powers before ordering. Train by cross entropy on the strongest beam. Two hidden stages of width 32 with nonlinear activation and pooled features. Three independent initializations (7501, 7502, 7503), each trained on BOTH sizes. AdamW at 0.003, 600 updates alternating 34 and 64, four random training tasks per update with 32 sampled query rows each. No early stopping. Save and hash final checkpoints before evaluation.

Primary policy forms a ranked list per request. The calibration score is cumulative predicted mass strictly before the first beam within 1 dB. Take the 18th smallest of 19 scores. Probe the shortest prefix whose cumulative mass strictly exceeds this threshold, falling back to the full list. Serve the strongest probed beam. This adapts length to each request before probing, without feedback. No claim of a conditional or shifted-risk guarantee.

Compare on the same users against (a) identical neural ranking with common calibrated length, (b) geometric nearest-angle order, (c) a position-weighted context list using squared relative signal, (d) G74 top-frequency list. Each fixed length uses the 18th smallest first acceptable rank in the same calibration set. Report all even if worse. No tuning or post-test changes.

## Checks and reporting

Use 12 paired draws per tower with NumPy seed [7500, tower index in sorted dev names, draw]. Test permutation equivariance, finite outputs, normalization, actual length range, strict boundary ties, and no evaluation-power leakage. Report mean readings, rounds (one list transmission), mean recorded loss, misses above 1 dB and worst city miss rate. Average users within draw then draws and three model seeds, towers within city and cities equally. Save results by tower/draw/seed/size/method and show city results and seed variation. No independent-sample inference from reused draws.

Engineering success requires one unchanged checkpoint per seed handling both widths with tests passing. A separate performance target requires at most 10% mean misses and fewer mean readings than EACH non-neural list at BOTH sizes. Compare adaptive vs common neural length separately. Report failure plainly. Preserve checkpoints and results in G75. Record runtime, versions and deviations. No subsequent stage authorized.
