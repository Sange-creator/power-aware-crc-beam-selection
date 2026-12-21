# G2-a report: per-site guarantees from K source towers and n local sweeps

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E3, E9, E12 (G2 numbers provisional: no-coverage users and max-of-4 codebook). Numbers below are kept as originally reported.

Date 2026-12-22. Protocol: [PROTOCOL.md](PROTOCOL.md), committed before code (21d7da4).
All G2-a numbers are **SIMULATED** (DeepMIMO v4, 28 GHz, 24 towers = 8 cities × 3) and are
**development evidence**: a scoping agent had already looked at these towers.

**Files:**
- Code: [g2a.py](g2a.py).
- Numbers: [summary.txt](summary.txt), and [results.csv.gz](results.csv.gz) with one row per tower × repetition × method × setting.
- Proofs: [theory.md](theory.md).
- Adversarial review: [REVIEW.md](REVIEW.md).
- College Ave audit: [L3_AUDIT.md](L3_AUDIT.md).

Runtime: 150 s on the M1, peak memory 3.4 GB.

## What was run

For each tower of a held-out city (leave-one-city-out, 21 source towers), we:
1. drew 6 fit sweeps and n calibration sweeps (n = 0, 5, 9, 19, 29), one per random 10 m tile;
2. ranked beams by local lookup;
3. compared 7 ways of setting the list length, plus an oracle.

This was repeated 50 times per tower. Settings: 64 beams, α = 10%, and a per-site target of
P(site miss > 20%) ≤ 10% (ε = 0.1, δ = 0.1).

## Results (primary setting)

| Method | n = 9: per-site violation V | mean list | n = 29: V | list |
|---|---|---|---|---|
| M1 local split conformal | 0.097 | 35.8 | 0.027 | 32.7 |
| M2 local per-site (Vovk) | trivial (all 64 beams) | 64 | 0.027 | 32.7 |
| M3 borrowed pooled cutoff | 0.104 | 35.4 | 0.104 | 35.4 |
| M4 one point per tower (GHCP-like, **not** the L2 GHCP) | 0.140 | 37.7 | 0.140 | 37.7 |
| M5 site-level CRC | 0.011 | 46.9 | 0.003 | 44.9 |
| **M6 SC-PAC (proposed)** | **0.068** | **37.8** | 0.062 | 31.3 |
| M8 oracle list (reference) | 0 | 29.7 | 0 | 29.7 |

V = fraction of (tower, repetition) pairs where that tower's miss rate exceeded 20%. City-bootstrap
SEs are 0.01–0.04 (see summary.txt).

## Pre-registered verdicts

| H | Claim | Verdict |
|---|---|---|
| H1 | SC-PAC valid per site | **PASS** (V = 0.058–0.068 at every n), but weak: see limits |
| H2 | Local conformal not valid per site at n = 9 | **FAIL**, borderline (0.097 vs 0.1) |
| H3 | SC-PAC shortest among valid methods at n = 5, 9 | **FAIL**: at n = 9, local conformal (35.8) and borrowed (35.4) were shorter and also had V ≤ δ + 2SE |
| H4 | Borrowing fails per site | **FAIL** (0.104; the 2SE band is wide) |
| H5 | Source-count threshold | PASS, but true by construction, so it is not evidence |
| H6 | No loss at n = 19, 29 | **PASS** |

**Decision (protocol §7, row "H3 fails, H1 passes"):** valid but not efficient. **No efficiency
claim** for SC-PAC. The paper becomes a frontier/characterisation paper.

## What it means, plainly

1. **At this per-site target the problem is milder than we expected.**
   - With 9 local sweeps, plain local calibration already kept per-site violations near 10%.
   - Borrowing from 21 other towers was also close to 10% on average.
   - The trouble is concentrated in some cities:
     - Houston and San Francisco: SC-PAC V = 0.15;
     - single towers there: up to 0.36;
     - Chicago and San Francisco: local conformal V = 0.15.
2. **At the stricter target (miss > 15%, ε = 0.05)** local conformal fails clearly (V = 0.177 at n = 9) and so does borrowing (0.18). SC-PAC holds (0.057), at 43.9 beams. This was a pre-listed secondary setting, so it is descriptive only.
3. **SC-PAC is valid but not the best possible rule.** It needs at least 14 source towers to do anything at all.
4. **The new theory result (T3, proved in theory.md) is the main finding of this round.**
   - The true condition for a non-trivial per-site guarantee is a **product**: roughly (1 − α − ε)^n / (K + 1) ≤ δ. It is not "enough local sweeps OR enough towers", as we had conjectured (A3 refuted).
   - So 1 source tower + 9 local sweeps is already enough at (0.2, 0.1), where local data alone needs 11 sweeps and source data alone needs 9 towers.
   - Both directions are proved for scale-free scores; at 64 beams sharpness is still open.
   - Novelty is believed but **not yet checked** against the literature.
5. **Theorems A (SC-PAC) and B (site-CRC) are correct but not new.** They follow known arguments (Vovk; Park et al. Meta-PAC; conformal risk control), and are credited as such.

## Limits (from the adversarial review)

- **Clustered towers break the theorem's assumption.** Theorem A assumes towers are independent draws. These 24 towers sit in 8 correlated cities (ICC 0.58). H1 holds empirically, not by the theorem.
- **Sweeps and misses are weighted differently.** Sweeps are one per tile, but miss is counted per user, and the two differ by up to 4 points. That makes M1 and M2 slightly conservative and weakens M2's formal guarantee.
- **The H1 pass rule (δ + 2SE ≈ 0.14) has low power.** With 8 city clusters the SEs are likely optimistic.
- **Simulated only.** Nothing here is a measured result.

## College Ave L3 audit (MEASURED, blind)

- **Data:** archives intact; 3,235 / 3,981 / 4,439 samples; 64 sequences in total.
- **Towers:** scenarios 32 and 33 share a mast. Tower 34 is about 67 m away on the same street. Every College Ave tower is at least 539 m from every tower in scenarios 1–9, so College Ave is **independent** of all earlier sites.
- **Recommendation:** treat it as **one site** (three sub-scenarios), split by whole sequences.
- **Blinding:** no beam, power or mmWave value was read. `unzip -t` decompressed the mmWave files only to check them; no values were read.

## Next steps (each needs a new protocol before running)

1. **G2-c: product-certificate method.**
   - It is frontier-optimal by T3 and works at K = 1–3, so it can run on real towers (3 development towers).
   - Literature check first: Duchi et al. 2024, Bian & Barber 2023, Lee–Barber–Willett, Park et al.
2. **More towers.** Download the 9 remaining DeepMIMO train cities (about 51 towers) and use city-level certification. This needs user approval.
3. **Confirmation, one-shot with frozen code (needs user approval):**
   - the 4 locked DeepMIMO test cities;
   - College Ave L4.
