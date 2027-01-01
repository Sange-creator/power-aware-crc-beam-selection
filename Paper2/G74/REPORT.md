# G74 · Variable codebook feasibility

**Software feasibility passed for a simple reference method. Boston measurement feasibility failed for the proposed direct test.** No neural weights changed. No real model evaluation, adaptation result or independent validation claim.

## Why changing a dimension is insufficient

G33/net64.py specializes G30/net.py to 64 positions over 90 degrees. The shared code uses angular offsets, adjacent pairs, local neighborhoods and grouped attention. The 34 nominal Talon sector IDs do not provide those angular relationships. Changing a tensor width or inserting zeros would alter what the trained weights see.

## Prototype

[beam_list.py](beam_list.py) accepts arbitrary distinct sector IDs. For each site it ranks sectors by how frequently they win on complete context sweeps. Ties follow declared ID order. With the order fixed, each calibration score is the first rank within tolerance of that sweep's best reading. At n=19 the 10% rule takes the 18th smallest rank. It requests that entire prefix and serves its strongest measured beam. Insufficient calibration defaults to all sectors. A missing calibration sweep scores K conservatively, while missing context or requested measurements stop the procedure. Callers must validate units, ID uniqueness and availability before creating mappings. Explicit zeros must never be assumed valid or invalid by the code alone.

The usual marginal rank argument needs exchangeable calibration and test scores conditional on the fixed order and a full reference sweep. Raising a calibration rank to K cannot shorten the list. This does not recover an unobserved test maximum or establish a guarantee under time shift. Ordinal mode only supports top-beam comparisons. No 1 dB interpretation is assigned to RSSI counts. This baseline calibrates a common length per site, overlaps earlier fixed-list work and does not establish a novel adaptive neural method.

## MEASURED data availability only

From [G73](../G73/REPORT.md), 4,511 raw sweeps across 179 available files cover four UTC dates. Of these, 117 contain all nominal IDs, and every such sweep also contains an undocumented ID. Requiring at least one positive value for each nominal ID, while allowing extras and duplicates, leaves 69 records in 67 files. Even the six files with the most qualifying records contain only eight combined. The proposed setup needs 25 distinct sweeps from six runs. This is a file-level diagnostic. A file need not be an independent run. The 31 missing logs, meaning of zeros, true codebook and RSSI scale remain unresolved.

Do not select only these records and report field performance. Full visibility may correlate with easy channels. A data provider could resolve the codebook, units, timestamps, missing logs and whether any complete independent captures exist. Until then use another campaign for direct validation. No manuscript changes.

## Reproduction

Protocol f1aad5 before analysis. From repository root run `python3 Paper2/G74/audit.py` after G73 raw retrieval. Standard library, deterministic, no random seeds. About 0.4 s locally. Two runs matched [summary.txt](summary.txt). Synthetic checks at K=1,7,34,64 cover membership, ordering, ties, monotone ranking, calibration, tolerance, missing outcomes, probe calls and fallback. No live latency or performance estimates.
