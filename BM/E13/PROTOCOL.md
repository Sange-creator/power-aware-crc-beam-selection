# E13 protocol: are the top beams nearly equal in commercial 5G networks?

Written 2026-12-23 before computing any gap. The file layout, a few raw values and how often the serving beam is not the best had already been seen. **Descriptive; no hypothesis is confirmed here.**

**Data:** MEASURED, Northeastern University, Zenodo 15392076 (CC BY 4.0), `rsrp_s_b_top_diff.pkl`, downlink. Values are serving-beam RSRP minus the RSRP of the three strongest other beams (per the authors' scripts and paper). These are wide SSB beams, reported by a moving phone.

**Measure:** gap between the strongest and second strongest beam. If Top_1 >= 0 the serving beam is best and the gap is Top_1. Otherwise the gap is min(0, Top_2) - Top_1.
Reported per deployment: median gap, share below 0.25, 0.5, 1 and 3 dB. The same shares for DeepSense at 64, 32, 16 and 8 beams.

**What it cannot show:** how often a repeated sweep changes its answer. There are no repeated full sweeps or positions in these files, so no ceiling can be computed.

**Reading fixed now:** if at least 20% of reports in at least 4 of 6 deployments have a gap below 1 dB, near-equal top beams are common in commercial networks too. If fewer than 10% in at least 4 of 6, they are not, and E11 applies to narrow, closely spaced beams only. Otherwise mixed.
