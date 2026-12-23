# Week 18 | External simulation in Bharatpur and Butwal

**Overall result: failed.** The frozen rule required at least 10% fewer readings AND no more than 10% observed misses in each city. A miss means the selected beam is more than 1 dB below the strongest. The comparison uses the same Hybrid ranker. No neural model was trained or tested. This evaluates a search policy under local calibration in two new simulated cities.

|City|Safe coarse reads|Nested reads|Saving|Coarse miss|Nested miss|Decision|
|---|---:|---:|---:|---:|---:|---|
|Bharatpur|30.81|29.07|5.62%|8.57%|8.48%|Fail on savings|
|Butwal|37.32|32.48|12.97%|9.29%|9.21%|Pass|

## Why savings differ
On partitions where coarse calibration required 256 reads, nested search averaged 82.04 readings in Bharatpur (4/300 splits) and 78.26 in Butwal (9/300). In the remaining splits nested cost about 0.60 and 0.51 additional readings respectively. This is a paired accounting breakdown. It does not show that one can choose a method after observing calibration without affecting validity. Four towers saved readings; the two towers without any full fallback lost slightly. The average benefit depends heavily on how often the coarse policy falls back. The 27.7% development saving did not transfer at that magnitude.

Each rule also needs 25 context and 19 independent-role calibration sweeps of 256 readings, 11,264 readings upfront per tower. At 1,000 requests including setup, costs per tower average 42,069 vs 40,337 in Bharatpur and 48,584 vs 43,745 in Butwal. See account.csv for all towers, including 10 and 100 requests. The registered threshold concerns per-request cost excluding setup.

## Population and geometry
|City/tower|Planned|Zero path|Reachable|Eligible tiles|Direct path %|Saving %|Nested miss %|
|---|---:|---:|---:|---:|---:|---:|---:|
|Bharatpur 0|1364|0|1324|433|51.6|10.05|8.24|
|Bharatpur 1|1360|0|1241|412|81.3|−0.59|8.40|
|Bharatpur 2|1276|89|1074|365|11.3|3.54|8.80|
|Butwal 0|1306|417|712|262|24.7|−0.93|9.78|
|Butwal 1|1321|91|1101|369|14.1|22.07|8.63|
|Butwal 2|1297|366|710|254|20.0|11.56|9.22|

Mapped coverage within 400 m was 27.04% and 27.92%. In Bharatpur 1,302/3,161 building footprints had usable height or floor information; in Butwal just 1/6,775. Unknown heights followed the registered local sampling rule in Bharatpur and uniform 6–15 m in Butwal. The algorithm saw 9 m for missing heights. Flat terrain, synthetic tower placement, 28 GHz and assumed materials limit realism. All positive-path locations were in sector. Median direct-path angular error was 0.15–0.22 degrees. Adjacent power correlation was 0.878–0.908. Peak-to-median powers before adding the floor were much sharper than in the measured study. No measured deployment claim.

The simulated reachability threshold is 25 dB below the median positive peak within each tower. Only 3,639/4,000 and 2,523/3,924 planned positions respectively qualified. The miss rates are conditional on eligible tiles, not outage probabilities. Each tower had 100 repeated partitions, each with one user per tile, 25 context, 19 calibration and 100 test tiles, GPS error 2 m per axis. Splits reuse tiles. No independent-city uncertainty or guarantee under arbitrary shift follows. No city substitutions or tuning. Both sites are now spent.

## Audit and reproduction
Frozen sources matched the approved manifest. Maps © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Snapshot queries, dates and digests in bharatpur.json and butwal.json. Simulation packages in environment.txt, scene hashes in scenes.json. The first map check reached Butwal before the download completed; its check was repeated after the file arrived. One valid snapshot per city. Ray tracing and primary evaluation took about 7½ minutes together on Apple M1. Original artifacts remain intact.

In the extracted NepalConfirmation directory install reviewer/requirements.txt in a clean Python environment (tested on Python 3.14.7). Run python3 Week18/replay.py. This verifies hashes and reproduces the search, split rows and cost tables in temporary storage. It uses cached simulated inputs. It does not rerun Sionna. To inspect the geometry and radio pipeline see eligibility.py, trace.py and diagnostics.py. Never replace the original test outputs.
