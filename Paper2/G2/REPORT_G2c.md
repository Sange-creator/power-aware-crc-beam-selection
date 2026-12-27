# G2-c report: product certificate (PC) for per-site guarantees

> **Correction 2026-12-22:** see [docs/ERRATA.md](../../docs/ERRATA.md) — E3, E8, E9, E12 (PC equals local list in 80–92% of runs; numbers provisional; C5 holds by construction). Numbers below are kept as originally reported.

Date: 2026-12-22. Protocol: [PROTOCOL_G2c.md](PROTOCOL_G2c.md), committed before code (7162b6f).

**Labels:** simulated results are **SIMULATED** (DeepMIMO v4, 28 GHz, 51 towers in 17 cities). Measured results are **MEASURED** (DeepSense development towers, descriptive only).

**Files:**
- Code: [g2c.py](g2c.py), [g2c_real.py](g2c_real.py)
- Summaries: [g2c_summary.txt](g2c_summary.txt), [g2c_real_summary.txt](g2c_real_summary.txt)
- Review: [REVIEW_G2c.md](REVIEW_G2c.md), an adversarial review whose independent reimplementation matched 81,600 rows

**Runtime:** 97 s (simulated) and 10 s (measured) on the M1.

## Pre-registered verdicts (primary: 27 fresh towers, 64 beams, area metric)

| ID | Claim | Verdict |
|---|---|---|
| C1 | PC valid per site in every cell (V ≤ bound + 2SE) | **FAIL**: 2 of 27 cells fail the rule (K4/n9: 0.099 vs 0.098; K16/n9: 0.110 vs 0.109); point estimates are above the bound in 17 of 27 cells |
| C2 | PC non-trivial on the frontier | PASS (≤ 2% all-beam lists) |
| C3 | PC shorter than the other per-site methods | **FAIL** (K16/n9: PC 39.7 vs SC-PAC 38.4) |
| C4 | Per-site guarantee costs ≤ 10 beams with 1–2 towers | PASS (+2.3 and +0.8 beams), but true by construction at n = 9 |
| C5 | Local calibration fails per site at the stricter target | **PASS**: V(M1) = 0.212 at ε = 0.05, n = 9 (target 0.1) |

**Decision (§8): C1 fails, so there is no method claim.** We diagnose, then write a new protocol.

## Main numbers (SIMULATED, fresh towers, n = 9)

| Method | ε = 0.1: V / list | ε = 0.05: V / list |
|---|---|---|
| M1 local conformal (marginal only) | 0.132 / 39.2 | **0.212** / 39.2 |
| PC, K = 1 tower | **0.073** / 41.5 (bound 0.067) | trivial (64) |
| PC, K = 2 | 0.100 / 40.0 (bound 0.089) | 0.081 / 44.4 (bound 0.077) |
| PC, K = 16 | 0.110 / 39.7 (bound 0.095) | 0.111 / 42.0 (bound 0.095) |
| Oracle list | 36.5 | — |

## Diagnosis (exploratory, done after seeing C1 fail)

- **The local half behaves as theory predicts.** Example: P(no local cover) = 0.132 vs 0.134.
- **The excess comes from the source half.**
  - The 9 fresh cities are harder than the cities the sources come from: mean source quantile 25.1 vs 20.9 beams, oracle list 36.5 vs 30.9.
  - So a fresh target ranks above its sources more often than chance allows (0.776 vs 0.706 at K = 16).
  - This breaks the theorem's key assumption: the target must be exchangeable with the sources.
- **When all 51 towers take turns as target** (an exchangeable design), averaged V stays within the bound in every cell checked.
- **Part of the ε = 0.1 failure is noise.** All cells share one sweep draw. Averaging it out puts V at the bound (0.0951 vs 0.0947).
- **The ε = 0.05 excess is real** (0.103 vs 0.095).
- **Whether the fresh cities are truly different is borderline.** A city permutation test gives p = 0.07.

**Plain meaning:**
- Borrowing from other sites, even with a careful guarantee, is only as safe as the assumption that the new site looks like the old ones.
- A modest shift between city groups was enough to push violations above the promised level.
- This is the paper's original theme (deployment shift), and it reappears one level up.

## MEASURED development towers (descriptive; 3 towers, K = 2, n = 9, 200 splits)

| Tower | Method | ε = 0.1: list / splits with miss > 20% | ε = 0.05: list / splits with miss > 15% |
|---|---|---|---|
| A {1,2} | M1 | 34.9 / 0.150 | 34.9 / 0.220 |
| A | PC | 35.7 / 0.105 | 38.9 / 0.035 |
| B {3,4} | M1 | 39.5 / 0.120 | 39.5 / 0.210 |
| B | PC | 39.7 / 0.100 | 41.1 / 0.115 |
| E {7} | M1 | 32.9 / 0.145 | 32.9 / 0.215 |
| E | PC | 34.0 / 0.070 | 38.2 / 0.020 |

**What the measured towers show:**
- On all three real towers, local calibration exceeded the target miss in **12–22%** of splits.
- PC cut that to **2–11.5%** for **0.1–5.3 extra beams**.
- These are per-tower split rates, which the theorem does not bound. The measured pipeline also has no noise floor.
- So this is supporting evidence, not a test.

## What can and cannot be claimed now

**Can claim:**
- **Theory (proved):** the multiplicative frontier, the deployable certificate, the staircase correction, and the lower bound.
- **Local calibration is not safe per site.** Simulated: V = 0.21 at the stricter target. Measured: 12–22% of splits on every development tower.
- **PC was pre-registered and failed narrowly on shifted cities.** The diagnosis is labelled exploratory.

**Cannot claim:** that PC is valid on realistic towers; any efficiency result; the pooled-51 result as confirmation; measured validity.

## Next (needs a new protocol before running)

**G2-d:**
- **Exchangeable design:** leave-one-city-out over all 17 cities.
- **Averaging:** average over sweep draws, so V is estimated without shared-draw noise.
- **Multiple-cell testing:** apply a C1 rule that accounts for many cells.
- **Shift arm:** a pre-declared "shifted-target" arm that measures how much a city-level shift inflates violations.
- **Robust variant:** a version that adds a shift margin (inflate r).

**Confirmation:** one run with frozen code on the locked DeepMIMO test cities, and College Ave. Both need user approval.
