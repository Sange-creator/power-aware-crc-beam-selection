# Beam search experiments

[Home](../README.md) · [Research guide](../docs/README.md) · [Methods audit](AUDIT/SYNTHESIS.md) · [Noise stress test](STRESS_G30/REPORT.md)

Start with [G62](G62/REPORT.md) for the frozen recording test, [G63](G63/REPORT.md) for antenna direction, or [G31](G31/REPORT.md) for simulated cities.

Each experiment keeps its original ID. A protocol records the intended test. A report gives the outcome. Check the data source and the date before comparing results across studies.

## Transfer across simulated cities

| ID | Question or topic | Evidence |
| --- | --- | --- |
| [G0](G0/) | Narrow-beam pilot and theory | [Protocol](G0/PROTOCOL.md) · [Report](G0/REPORT.md) |
| [G1](G1/) | Map-based prediction | [Protocol](G1/PROTOCOL.md) · [Report](G1/REPORT.md) |
| [G2](G2/) | Calibration across source towers | [Protocol](G2/PROTOCOL.md) · [Report](G2/REPORT.md) · [Review](G2/REVIEW.md) |
| [G4](G4/) | Testing in a new city | [Protocol](G4/PROTOCOL.md) · [Report](G4/REPORT.md) |
| [G5](G5/) | Position errors | [Protocol](G5/PROTOCOL.md) · [Report](G5/REPORT.md) |
| [G6](G6/) | Additional training cities | [Protocol](G6/PROTOCOL.md) · [Report](G6/REPORT.md) |
| [G7](G7/) | Matching map and channel simulations | [Protocol](G7/PROTOCOL.md) · [Report](G7/REPORT.md) |
| [G8](G8/) | Changing simulators | [Protocol](G8/PROTOCOL.md) · [Report](G8/REPORT.md) |
| [G9](G9/) | Biratnagar simulation | [Protocol](G9/PROTOCOL.md) · [Report](G9/REPORT.md) |
| [G10](G10/) | Pokhara simulation | [Protocol](G10/PROTOCOL.md) · [Report](G10/REPORT.md) |
| [G11](G11/) | Comparison with a tuned kernel | [Protocol](G11/PROTOCOL.md) · [Report](G11/REPORT.md) |

## Calibration on measured drives

| ID | Question or topic | Evidence |
| --- | --- | --- |
| [G12](G12/) | Position-based kernel | [Protocol](G12/PROTOCOL.md) · [Report](G12/REPORT.md) |
| [G13](G13/) | Repeat with frozen settings | [Protocol](G13/PROTOCOL.md) · [Report](G13/REPORT.md) |
| [G14](G14/) | Local and copied thresholds | [Protocol](G14/PROTOCOL.md) · [Report](G14/REPORT.md) |
| [G15](G15/) | Search without position | [Protocol](G15/PROTOCOL.md) · [Report](G15/REPORT.md) |
| [G16](G16/) | Drive order, noise and setup cost | [Protocol](G16/PROTOCOL.md) · [Report](G16/REPORT.md) |
| [G17](G17/) | Refreshing local sweeps | [Protocol](G17/PROTOCOL.md) · [Report](G17/REPORT.md) |
| [G18](G18/) | Lookup components | [Protocol](G18/PROTOCOL.md) · [Report](G18/REPORT.md) |
| [G19](G19/) | Renewal and uncertainty | [Protocol](G19/PROTOCOL.md) · [Report](G19/REPORT.md) |
| [G20](G20/) | Scenario 6 eligibility | [Protocol](G20/PROTOCOL.md) · [Report](G20/REPORT.md) |
| [G21](G21/) | Timing error at Site B | [Protocol](G21/PROTOCOL.md) · [Report](G21/REPORT.md) |
| [G22](G22/) | Results after correcting position lag | [Protocol](G22/PROTOCOL.md) · [Report](G22/REPORT.md) |
| [G23](G23/) | Leaving out one drive | [Protocol](G23/PROTOCOL.md) · [Report](G23/REPORT.md) |
| [G24](G24/) | Alternative renewal schedules | [Protocol](G24/PROTOCOL.md) · [Report](G24/REPORT.md) |
| [G25](G25/) | Reconstructing the headline comparison | [Protocol](G25/PROTOCOL.md) · [Report](G25/REPORT.md) |
| [G26](G26/) | Scenario 6 test | [Protocol](G26/PROTOCOL.md) · [Report](G26/REPORT.md) |
| [G27](G27/) | Link value and learned comparisons | [Protocol](G27/PROTOCOL.md) · [Report](G27/REPORT.md) |

## Neural search and measurement noise

| ID | Question or topic | Evidence |
| --- | --- | --- |
| [G28](G28/) | Stopping rules and baselines | [Protocol](G28/PROTOCOL.md) · [Review](G28/REVIEW.md) · [Stopping rule](G28/SAFE_STOP.md) |
| [G29](G29/) | Fallback under noise | [Protocol](G29/PROTOCOL.md) · [Report](G29/REPORT.md) |
| [G30](G30/) | Training a noise-aware search | [Protocol](G30/PROTOCOL.md) · [Report](G30/REPORT.md) |
| [G31](G31/) | Testing four simulated cities | [Protocol](G31/PROTOCOL.md) · [Report](G31/REPORT.md) |
| [G32](G32/) | Transferring a stopping threshold | [Report](G32/REPORT.md) |
| [G33](G33/) | Moving from simulation to measurements | [Protocol](G33/PROTOCOL.md) · [Report](G33/REPORT.md) |
| [G34](G34/) | Search components on measured sites | [Protocol](G34/PROTOCOL.md) · [Report](G34/REPORT.md) |
| [G35](G35/) | Published comparison methods | [Protocol](G35/PROTOCOL.md) · [Report](G35/REPORT.md) |
| [G36](G36/) | Selecting four beams jointly | [Protocol](G36/PROTOCOL.md) · [Report](G36/REPORT.md) |
| [G37](G37/) | Corrected recording alignment | [Protocol](G37/PROTOCOL.md) · [Report](G37/REPORT.md) |
| [G38](G38/) | Removing network components | [Protocol](G38/PROTOCOL.md) · [Report](G38/REPORT.md) |
| [G39](G39/) | Gaussian process expected improvement | [Protocol](G39/PROTOCOL.md) · [Report](G39/REPORT.md) |
| [G40](G40/) | Local sweep budget | [Protocol](G40/PROTOCOL.md) · [Report](G40/REPORT.md) |
| [G41](G41/) | Calibration from noisy readings | [Protocol](G41/PROTOCOL.md) · [Report](G41/REPORT.md) |

## Robustness and feedback costs

| ID | Question or topic | Evidence |
| --- | --- | --- |
| [G42](G42/) | Scenario 41 location audit | [Audit protocol](G42/AUDIT_PROTOCOL.md) · [Audit](G42/AUDIT_REPORT.md) |
| [G43](G43/) | Testing in recorded order | [Protocol](G43/PROTOCOL.md) · [Report](G43/REPORT.md) |
| [G44](G44/) | Renewing sweeps in recorded order | [Protocol](G44/PROTOCOL.md) · [Report](G44/REPORT.md) |
| [G45](G45/) | Number of training cities | [Protocol](G45/PROTOCOL.md) · [Report](G45/REPORT.md) |
| [G46](G46/) | Counting feedback rounds | [Report](G46/REPORT.md) |
| [G47](G47/) | Joint picks in simulated Nepal cities | [Protocol](G47/PROTOCOL.md) · [Report](G47/REPORT.md) |
| [G48](G48/) | Miss cost and computing time | [Protocol](G48/PROTOCOL.md) · [Report](G48/REPORT.md) |
| [G49](G49/) | Consecutive drives with misses | [Protocol](G49/PROTOCOL.md) · [Report](G49/REPORT.md) |
| [G50](G50/) | Updating beam order | [Protocol](G50/PROTOCOL.md) · [Report](G50/REPORT.md) |
| [G51](G51/) | Tuning a single-round list | [Protocol](G51/PROTOCOL.md) · [Report](G51/REPORT.md) |
| [G52](G52/) | Software latency | [Protocol](G52/PROTOCOL.md) · [Report](G52/REPORT.md) |
| [G53](G53/) | Reusing context computations | [Protocol](G53/PROTOCOL.md) · [Report](G53/REPORT.md) |
| [G55](G55/) | Choosing list length per request | [Protocol](G55/PROTOCOL.md) · [Report](G55/REPORT.md) |
| [G56](G56/) | Search limits and review findings | [Protocol](G56/PROTOCOL.md) · [Report](G56/REPORT.md) |
| [G57](G57/) | Batch sizes under feedback costs | [Protocol](G57/PROTOCOL.md) · [Report](G57/REPORT.md) |
| [G58](G58/) | Training for whole batches | [Protocol](G58/PROTOCOL.md) · [Report](G58/REPORT.md) |
| [G59](G59/) | How renewal changes cost | [Protocol](G59/PROTOCOL.md) · [Report](G59/REPORT.md) |
| [G60](G60/) | Whole-profile coverage | [Protocol](G60/PROTOCOL.md) · [Report](G60/REPORT.md) |

## Stopping thresholds and antenna direction

| ID | Question or topic | Evidence |
| --- | --- | --- |
| [G61](G61/) | Thresholds copied from simulation | [Protocol](G61/PROTOCOL.md) · [Report](G61/REPORT.md) |
| [G62](G62/) | Frozen test on scenario 41 | [Protocol](G62/PROTOCOL.md) · [Report](G62/REPORT.md) |
| [G63](G63/) | Site 6 antenna direction | [Protocol](G63/PROTOCOL.md) · [Report](G63/REPORT.md) |
| [G64](G64/) | Additional Site 6 comparisons | [Protocol](G64/PROTOCOL.md) · [Report](G64/REPORT.md) |
| [G65](G65/) | Misses judged at half a recorded dB | [Protocol](G65/PROTOCOL.md) · [Report](G65/REPORT.md) |
| [G66](G66/) | Why the automatic rule chose 5% | [Protocol](G66/PROTOCOL.md) · [Report](G66/REPORT.md) |
| [G67](G67/) | Automatic stop selection, simulated | [Protocol](G67/PROTOCOL.md) · [Report](G67/REPORT.md) |
| [G68](G68/) | Delayed threshold, simulated | [Protocol](G68/PROTOCOL.md) · [Report](G68/REPORT.md) |
| [G69](G69/) | Frozen check on fresh simulated draws | [Protocol](G69/PROTOCOL.md) · [Report](G69/REPORT.md) |

## Changing the number of beams

| ID | Question or topic | Evidence |
| --- | --- | --- |
| [G73](G73/) | Boston FLASH recordings: do they fit? | [Protocol](G73/PROTOCOL.md) · [Report](G73/REPORT.md) |
| [G74](G74/) | Lists for different beam counts | [Protocol](G74/PROTOCOL.md) · [Report](G74/REPORT.md) |
| [G75](G75/) | One network for 34 and 64 beams, simulated | [Protocol](G75/PROTOCOL.md) · [Report](G75/REPORT.md) |
