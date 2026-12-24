# G17 report: keeping the local sweeps fresh (MEASURED, exploratory method development, 2026-12-24)

> **Note 2026-12-24 (E30):** Site B here includes the 6.5 m recording lag of scenario 3. Repeated without it in G22 (`Paper2/G22/REPORT.md`).

## Outcome: both marks met with one fresh sweep per vehicle
Drives in order, 10% target, latest 25 sweeps in the map and latest 19 for calibration. SE over test drives.

| Site | Lookup misses, never refreshed | Lookup misses, one sweep per drive | Lookup readings, refreshed | Best rival, readings | Saving | Cheaper from |
|---|---|---|---|---|---|---|
| A | 11.7% (SE 1.5) | 7.2% (1.3) | 8.1 | 12.1 | 33% | 16 requests per sweep |
| **B** | **29.2% (1.6)** | **10.5% (1.0)** | 10.0 | 11.5 | 13% | 44 |
| E | 7.5% | 7.4% | 7.9 | 10.0 | 21% | 31 |
| **F** | **21.1% (5.0)** | **19.5% (4.5), over** | 6.9 | 12.0 | – | – |
| H | 9.3% | 6.7% | 7.7 | 11.8 | 34% | 16 |
| C | 7.4% | 6.8% | 7.1 | 10.0 | 29% | 22 |

Within the limit at 5 of 6 sites, and at least 10% shorter at the same five. With a sweep every 2nd drive: 5 and 4 sites. Every 4th drive: 4 and 4. Never: 4 and 4.

## What it means
- **Local sweeps go stale, and a rolling window repairs most of it.** At B misses fall from 29% to about the target.
- **F is not repaired.** It has 4 later drives, so nothing can be concluded either way. We count it as a failure.
- **The chosen fixed search hardly needs refreshing.** It stays at 3 to 9% misses at every site and refresh rate. A site that cannot afford sweeps should use it.
- **Upkeep is a real price.** One sweep costs 64 readings. Lookup is cheaper only if there are at least 16 to 44 requests between two sweeps. The recordings at B have a median of 26 samples per drive, fewer than the 44 needed.

## Limits
Designed after seeing G16, on the same data. There is no finite-sample guarantee under drift; "within the limit" is an observation. The limit of 10% + 2 SE is wide where drives are few (A never refreshed passes with 11.7%). A sliding window is a known idea. H used 30 draws, not 100, to limit the run time (the protocol said 100); its SE is over 194 drives.

## Checks
Windows checked at every site: right sizes, no sweep from the tested or a later drive, map older than calibration. One run, 76 seconds.
