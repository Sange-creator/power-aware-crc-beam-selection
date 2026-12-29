# Measured data screen · 29 December 2026

No additional campaign checked here is verified to meet the frozen vehicle benchmark. Public descriptions only. No new beam powers entered the analysis.

| Candidate | Evidence and disposition |
|---|---|
| [Niigata University, Yokohama](https://radio.eng.niigata-u.ac.jp/datasets/mm-wave/) | 126 stationary receiver points across three areas, dual-band channel sounding. The data table marked downloads as coming soon. No independent vehicle drives. |
| [Sacramento R-BO beam alignment](https://github.com/72784/MMWAVE-Dataset/blob/main/README.md) | Real 60 GHz exhaustive sweeps on a laboratory grid. Useful for an indoor stress test, outside the roadside estimand. |
| [Northeastern FLASH and e-FLASH](https://genesys-lab.org/multimodal-fusion-nextg-v2x-communications) | Promising vehicle sensor data. The linked repository handles could not be verified here. Most useful lead for a separate codebook-transfer study after checking full per-sector powers, timestamps, GPS, fixed tower IDs and drive counts. Do not treat top-sector labels as full sweeps. |
| [V2X-SenseComm](https://fly-winder.github.io/SenseComm/) | Communications channels are ray-traced. Simulation only. |
| [DeepSense reserves](DATA.md) | Scenario 31 is on a previously used road, 35 is too near a used tower under the 100 m screen, and [41 failed the position audit](../Paper2/G42/AUDIT_REPORT.md). No further powers opened. |

## Acquisition priority

Seek a partner with fixed roadside equipment and an existing archive of full sweeps or collect new synchronized measurements. Request a metadata-only inventory before any test labels. Include the beam pattern and scale, raw units, position uncertainty, tower and session identifiers, drive counts, inter-sweep timing and whether repeated powers came from a single scan. Screen for overlap with all earlier sites. Keep one entire geography for a single frozen evaluation. Do not use an indoor grid or synthetic users as a substitute for independent drives.
