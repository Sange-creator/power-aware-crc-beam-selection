# G2 code audit (g2a.py, g2c.py, g2c_real.py)

Written 2026-12-22 by a senior-auditor agent. This is a read-only audit: no project file was changed except this one.

**Labels.** DeepMIMO towers are **SIMULATED**. DeepSense dev scenarios 1, 2, 3, 4, 7 are **MEASURED**.

**Data not opened.** No locked or test data was touched: no DeepSense 5/6/8/9, no College Ave, no DeepMIMO city_16/17/19/boston.

**Check scripts** (scratchpad, may be cleared): `/private/tmp/claude-501/s/825986092096/scratchpad/g2code/`
- `repro.py`
- `indep.py`: an independent per-tower pipeline with its own argsort scoring
- `flat.py`
- `bind.py`
- `repvar.py`
- `ds.py`
- `seq.py`

## Verdict in plain words

**No coding bug was found.** I checked every item on the list against the protocol and theory, line by line:
- lookup ranker;
- tie-breaking;
- fit/cal disjointness;
- area weights after excluding sweeps;
- i.i.d. tile draw;
- frames of the source q_j;
- one source per distinct city;
- staircase semantics;
- M2 binomial direction;
- SC-PAC design symmetry;
- DU r index;
- city bootstrap.

I reproduced these numbers independently:

| Quantity | My value | Summary value |
|---|---|---|
| Mean source quantile q(β = 0.2), fresh towers | 25.14 | 25.1 |
| Mean source quantile q(β = 0.2), G2-a towers | 20.86 | 20.9 |
| α-oracle, fresh towers | 36.53 | 36.52 |

From the result files I also reproduced:
- **G2-c:** V(PC K16/n9) = 0.1096; V(M1, ε = .05, n9) = 0.2119; list PC K1/n9 = 41.52.
- **G2-a:** V(M6, n9) = 0.0683; list M1 n9 = 35.76.

The problems are in **what the numbers are compared against** and in **what the simulated population contains**. These are new; the two earlier reviews did not raise them.

## Findings

### G2CODE-1 (MAJOR): the "oracle" is at α, but the per-site methods aim at β = α + ε. "List/oracle" and "oracle 36.5" understate the cost of the per-site guarantee by about 15 beams

**The exact expressions:**
- `g2c.py:202`: `S["orc"][ti, r, ni] = qmin(mc, ALPHA)`
- `g2a.py:292, 339`: `np.flatnonzero(mw[t, r] <= ALPHA + 1e-12)[0] + 1`

PC, M2, M6 and DU certify P(m_t > β) ≤ δ, so the natural reference is the target's own β-quantile, q_t(β).

**Evidence (SIMULATED, fresh 27, 64 beams, area metric):**

| Quantity | Value |
|---|---|
| Mean q_t(β = 0.2) | 25.1 beams (my code; the summary's diagnostic line agrees) |
| Mean α-oracle | 36.5 beams |
| PC list at n = 9 | 39.7–41.5 |

- So PC lists are **1.58–1.65× their own oracle**. `REPORT_G2c.md` instead reports 1.12–1.19 and "Oracle list 36.5".
- PC K8/n19 has list/oracle = **0.99**: a "certified" list shorter than the "oracle". That is only possible because the two target different levels.
- PC's mean miss is 0.076–0.088, below α. So the (0.2, 0.1) certificate behaves like a marginal rule at about 8% miss.

**G2-a:** M6 at n = 9 gives 37.8 beams, against an α-oracle of 29.7 and a β-oracle of about 20.5 (user metric, same towers).

**Affects:**
- every list/oracle column in summary.txt and g2c_summary.txt;
- REPORT_G2c "Main numbers" (the oracle row);
- the REVIEW_G2c risk "40 of 64 vs oracle 36.5";
- the REVIEW sentence "1.3–2.2× the oracle".

**Fix:** report the β-oracle q_t(β) next to the α-oracle. Define the efficiency metric as list / q_t(β).

### G2CODE-2 (MAJOR): the −25 dB noise floor makes 6–42% of simulated users automatic hits. The measured data have about 0%. The project's own log flags this floor as unrealistic

**The exact expressions:**
- `g2a.py:64` / `g2c.py:159`: `P = P + np.median(P.max(1)) * 10 ** (NOISE_DB / 10)`, with the median taken over **all** users, including the no-path users that are dropped afterwards;
- then `G = P >= pmax * GOOD`.

A user whose raw peak is several dB below the floor has a flat profile. All 64 beams are then "good", so S = 1 under any ranker.

**Evidence:**

| Data | Users with all 64 beams within 1 dB |
|---|---|
| SIMULATED, mean over towers (`indep.py`) | 6.0% fresh, 11.2% G2-a |
| SIMULATED, worst towers | Columbus BS2 42%, Chicago BS2 35%, Philadelphia BS1 34%, Columbus BS1 20%, Santa Clara BS2 21% |
| MEASURED dev | scenarios 1–4: 0–0.5%; scenario 7: 4.2% |

- The median number of good beams in the measured data is 4–6.
- The area mass with S = 1 is 27.5% (fresh) and 34.4% (G2-a).
- Taking the median over all users moves the floor by up to +3.2 dB (San Diego BS2: the median over kept users is 2.07× the median over all users).
- `docs/LOG.md` ("Noise floor matched to DeepSense") already found that a −25 dB floor gives peak/median 17.6–20.8 dB against DeepSense's 2–8 dB and "must be matched to DeepSense before use". G2 still uses it, on full-grid users rather than the LoS road subset.

**Effect:**
- Dropping the flat users raises q(0.2) by +1.4 beams (fresh) and +1.9 beams (G2-a).
- The fresh vs G2-a gap shrinks only from 4.3 to 3.7 beams. So the C1 shift diagnosis survives; this is a robustness check worth reporting.
- Lists and the miss and V numbers in all G2 runs are computed on a population with a city-dependent share of free hits.

**Fix:** pre-register the floor taken from kept users only. Either drop flat users or report the results with and without them. Use the DeepSense-matched floor (0 to −6 dB on LoS users), or say plainly that the simulated population is not realistic.

### G2CODE-3 (MAJOR, methodological): at ε = 0.1, n = 9, PC is the local maximum sweep score (= M1) in 80–92% of runs. The "1 tower + 9 sweeps" certificate is in practice M1 plus a rare source floor

**The expression:** `g2c.py:102`, for k = 1: Λ = max(q_(r), X_(n)). M1 at n = 9 is also X_(9).

**Evidence (`bind.py`, fresh 27):**

| ε | PC equals M1 | Mean extra beams over M1 |
|---|---|---|
| 0.1, K = 1 / 2 / 4 / 8 / 16 | 79.6 / 90.1 / 88.0 / 90.1 / 92.0% of (tower, rep) pairs | 2.30 / 0.77 / 0.85 / 0.57 / 0.47 |
| 0.05 | 61–71% | 2.8–5.2 |

- V falls only from 0.132 (M1) to 0.100–0.110 at K ≥ 2.
- The failing C1 cells (K4/n9, K16/n9) are therefore failures of a rule that is almost identical to M1.

**Affects:**
- the framing of the PC contribution;
- C4 (already noted as mechanical);
- any efficiency or novelty claim at ε = 0.1.

**Fix:** report the binding fraction. Present PC as "local max-of-n, made per-site valid by a source floor". Consider (β, δ) settings where the source term actually binds.

### G2CODE-4 (MINOR): REPORT_G2c overstates the pooled-51 check

REPORT_G2c says that when all 51 towers take turns as target, "averaged V stays within the bound in every cell checked". The empirical pooled V in g2c_summary.txt is **above** the bound in 2 of 27 cells:
- ε = .1, K4/n9: 0.083 vs 0.081;
- ε = .05, K8/n9: 0.078 vs 0.077.

The Rao-Blackwellised check in REVIEW_G2c covered only 8 cells.

**Fix:** reword the claim. Run the RB V on all 27 cells.

### G2CODE-5 (MINOR): in g2c_real a "sequence" is not an area tile

`g2c_real.py:74–104` treats each DeepSense sequence as a tile. Measured on dev groups A, B and E:
- each sequence spans 15–55 m of the route (median 30–38 m), i.e. it is a whole pass, not a 10 m cell;
- sequence lengths range from 3 to 238 samples, so the per-sample weight varies by up to 17× within group E.

The "area miss" on measured data is therefore a per-drive average. It is a different estimand from the simulated area metric, so the measured and simulated PC rows are not comparable in kind.

**Fix:** use spatial 10 m tiles on calibrated GPS for the measured towers too, or report the measured results as "drive-weighted".

## Items checked and found correct (no finding)

- **Lookup ranker** (`g2a.py:100`): the 1/(1+d²) weights over the 6 fit profiles, normalised to their peak.
  - Cal and window users never include fit users.
  - Ties are broken by beam index, identically everywhere. The fast version equals the stable argsort; the self-check passes and my argsort reimplementation reproduces q.
- **Area weights** (`g2c.py:125`): μ = 1/(T·c_tile), recomputed after the sweep users are excluded, and empty tiles are dropped from T. Frame V and non-sweep V agree to ≤ 0.001 (diagnostics).
- **i.i.d. tile draw** (`g2c.py:179–183`): with replacement over frame tiles, then a uniform frame user in the tile.
- **Source windows:** q_j is computed on the frame (users minus the source's own fit sweeps).
- **Sources:** K distinct cities from the 16 cities other than the target's city, then one uniform tower in each (`g2c.py:236–238`).
- **Staircase:** `pc_lambda` takes the min over pairs of max(q_(r), X_(n−k+1)), and `staircase_bound` uses κ̄(R) correctly. By hand: K8/n19 gives (8·0.0829 + 0.2369)/9 = 0.1000.
- **M2 direction:** the smallest λ with P(Bin(n, β) ≤ #{X > λ}) ≤ δ is the correct (Vovk) direction. Validity follows from monotonicity in λ.
- **SC-PAC design symmetry:**
  - g2a: sources use the same tile design, window and prior as the target.
  - g2c: the area design is used, `mc_src` excludes each source's own n sweeps, and the prior comes only from I₁.
- **DU:** r = ⌈0.9(K+1)⌉, giving 16 at K = 16 and a bound of 1/17 = 0.059; V = 0.058.
- **City bootstrap:** the ratio estimator over the 9 resampled cities is correct.
- **Shared draws:** the rep-level shared component is small. sd(rep mean)/√50 is 0.0092 vs 0.0085 expected under independence at K16/n9. The known caveats (sources not resampled, cells correlated) remain.
- **Oracle:** correct as defined (α) but mis-used; see G2CODE-1.

## Recommendations for the G2-d protocol (from these findings)

1. Report the β-oracle q_t(β) and use list / q_t(β).
2. Fix the noise floor: take the median over kept users, report with and without flat users, and preferably match the floor to DeepSense.
3. Report the PC binding fraction (PC ≠ local max).
4. Use spatial tiles for the measured towers.
5. Run the RB V on every cell.
