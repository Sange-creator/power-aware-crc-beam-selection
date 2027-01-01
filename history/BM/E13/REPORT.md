# E13 report: near-equal top beams are the exception, not the rule, in commercial 5G

MEASURED, descriptive. Rules: [PROTOCOL.md](PROTOCOL.md). Output: [e13.txt](e13.txt).
Data: Northeastern University, Zenodo 15392076, CC BY 4.0; 7,286 downlink beam reports from 6 deployments (Verizon and AT&T).

| Beams | Median gap, best to second best | Gap below 0.25 dB | Gap below 1 dB |
|---|---|---|---|
| Commercial 5G, wide SSB beams | 2.8-4.0 dB | 3-6% | **11-23%** |
| DeepSense, 8 beams kept | 0.8-3.6 dB | 5-24% | 15-56% |
| DeepSense, 16 beams kept | 0.4-1.8 dB | 8-33% | 30-81% |
| DeepSense, 64 beams | 0.05-0.21 dB | 56-96% | 95-100% |

**Outcome by the rule fixed before computing: mixed.** At least 20% below 1 dB in only 1 of 6 deployments (4 needed); under 10% in 0 of 6.

## What it means

- The strong effect in E11 belongs to narrow, closely spaced beams. In the wide first-stage beams of today's networks the best beam usually stands out, although one report in nine to one in four is within 1 dB.
- Networks also use narrower second-stage (CSI-RS) beams. The authors did not study those, and neither can we here.
- This narrows our claim. It does not replace a second dataset with repeated sweeps.

## Limits

1. No repeated sweeps and no positions, so no ceiling can be computed.
2. DeepSense values are raw power including the noise floor, which shrinks gaps; RSRP is a different quantity, and phones may smooth it. The rows are not like for like.
3. Reports follow each other in time, so they are not independent; no intervals are given. Phones report only when conditions are met.
4. Some raw values had been seen before the rule was written.

The pickles were opened with a loader that blocks code (`safe.py`); the authors' scripts were read, not run.
