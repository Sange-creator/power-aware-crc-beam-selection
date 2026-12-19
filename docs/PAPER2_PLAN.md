# Paper 2 strategic plan: many cities to a new city (Pokhara), with a guarantee

Written 2026-12-19 at the user's request ("one big TCCN/TWC paper; train on big cities, enough that a new city like Pokhara does better").
Status: **APPROVED** 2026-12-19 (decision D25); supersedes "letter first" (D23). Letter results kept as fallback. **2026-12-20 G0 result:** headroom PASS, D4/D4′ theory FAIL (kill rule) → reframe branch (D28): theory becomes characterisation, target TCCN unless user decides otherwise.
Every section answers two readers:
- **Reviewer (R):** is it new, correct and fairly tested?
- **Supervisor (S):** is it feasible, scoped, on time, and does it have a fallback?

---

## 1. The paper in one sentence

> **Pretraining a map-aware beam model on many cities lets a tower in a never-seen city search far fewer beams, while a few local sweeps keep the miss rate guaranteed. We prove how many readings any guaranteed search needs, which explains when learning helps (narrow beams, blocked links) and when a fixed coarse search is already enough (wide, oversampled beams, as in real 60 GHz data).**

Three contributions, each needed:

| # | Contribution | Kind | What breaks if it is missing |
|---|---|---|---|
| C1 | **Lower bound (D4)** on beam readings for any search that guarantees miss ≤ α, as a function of beamwidth/oversampling and model uncertainty; calibrated search is within a constant of it | Theory | R: "conformal + beam search is standard; where is the novelty?" |
| C2 | **City-scale pretraining → few-shot calibrated search at an unseen city**, with a scaling curve (how many training cities are enough) and a locked test on Pokhara and other held-out cities | Method + finding (SIMULATED, labelled) | R: "the gain only exists in toy settings" |
| C3 | **Measured anchor:** on real DeepSense towers (and College Ave, one-shot) borrowed calibration is unreliable in both directions, GHCP collapses with few towers, local calibration holds, and coarse search wins exactly where C1 predicts | Finding (MEASURED) | R: "simulation only; no evidence the guarantee or theory survives real data" |

C3 is already done on development towers (L2, `Letter/L2_REPORT.md`). It folds into this paper and is not published separately.

---

## 2. Is planning for "huge cities" good? (answer to the user's question)

**Partly. City size is not the point; the number and variety of tower sites is.**

| Idea | Verdict | Reason (R / S) |
|---|---|---|
| One huge city (e.g. all of New York) | ❌ Weak alone | R: thousands of towers in one street style are highly correlated. The model learns "Manhattan", not "cities". Effective sample size is closer to the number of *distinct layouts* than the number of towers. |
| Many cities, a few dozen towers each, varied layouts | ✅ Core | R: the unit that generalises is the city (layout, building height, street pattern). Diversity is what transfers to Pokhara. |
| Include cities that resemble Pokhara (South Asian, low-rise, irregular, hilly) in **training** | ✅ Needed, but never Pokhara itself | R: "train on US grids, test on Nepal" mixes two shifts. Kathmandu, Lalitpur, Bhaktapur and other irregular cities give the model the right kind of variety. |
| Measure "how many cities are enough" instead of guessing | ✅ Key finding | Scaling curve 5 → 10 → 20 → 40 → 80 training cities, measured on held-out cities. The stopping point **is** the answer to "enough to do better at Pokhara". |
| Big cities for compute reasons | ⚠️ | S: a large city is one big scene; ray tracing cost grows with scene size. Small tiles (≈ 500 m × 500 m around each tower) from many cities cost the same and carry more diversity. |

**Decision proposed:** train on **tiles from many cities** (target 40–80 cities, 10–30 towers each), not on whole huge cities. Hold out whole cities, never towers within a city.

---

## 3. What "Pokhara does better" must mean (so a reviewer accepts it)

Pokhara has **no measured mmWave data** (Nepal has no commercial mmWave network). So the Pokhara result is **simulated** (OSM buildings + heights, labelled), and the paper must say so. It shows the method works under a strong *layout shift*. It does not show real Nepal performance.

The claim is tested as:

| Quantity at Pokhara (and each held-out city) | Compared with | Win condition (fixed before running) |
|---|---|---|
| Miss rate with local calibration (n = 9–19 sweeps per tower) | α = 10% | Fraction of towers with miss ≤ α + 3% is ≥ 85%. Average miss ≤ α + MC error. |
| Mean beam readings per request (calibrated search) | (a) fixed coarse search with the same guarantee, (b) lookup model, (c) model trained on fewer cities, (d) model trained without maps | ≥ 30% fewer readings than the best of (a) and (b), at the same miss guarantee |
| Readings vs C1's bound | Theory | Within a stated constant factor |

"Better" never means "lower miss rate without a guarantee". Every method compared must reach the same α, or its miss rate is reported next to it.

---

## 4. The hard regime (why big training is justified now)

P0 showed no headroom on DeepSense (64 beams, 16 antennas, mostly line of sight): coarse search already costs about 12–20 readings. Big training only pays where beams are **narrow** and links are **blocked**.

| Setting | Value | Why |
|---|---|---|
| Array | ULA 32 and 64 elements (also UPA 8×16 if time allows) | Beamwidth 4× and 8× narrower than DeepSense |
| Codebook | 128 and 256 beams, oversampling 2–4 | Coarse search must cost ≥ 50 readings for learning to matter |
| Frequency | 28 GHz (DeepMIMO native; Sionna set to match) | Pools DeepMIMO with Sionna; 60 GHz kept as a sensitivity run |
| Links | LoS and NLoS (reflections ≤ 3–4, diffraction on) | NLoS is where position alone is ambiguous and the map helps |
| Noise | Per-tower noise floor drawn from the range measured on DeepSense | Same "good beam within 1 dB" rule as the measured part |
| Tower placement | Street-side poles, height 6–12 m, randomised (fixed ranges, see SIM_PLAN §3) | mmWave small cells; matches DeepSense style |

**Kill test G0-c (week 2–3)** is the check that this regime has real headroom (section 8).

---

## 5. Data plan

All simulated data is labelled SIMULATED and never pooled with measured numbers.

### 5.1 Sources

| Source | Cities | Towers | Cost | Role |
|---|---|---|---|---|
| **DeepMIMO v4** (Remcom Wireless InSite; same tool as SCAN-BEST and Tosi et al.) | 20 US cities at 28 GHz (`city_<n>_<city>_28`), about 60 base stations | ~60 | ≈ 32 MB per city, ≈ 0.6 GB total; already have New York | Training **and** a cross-simulator test (train on Sionna, test on DeepMIMO and the reverse) |
| **Sionna RT + OSM** (our pipeline in `Sim/`) | 40–80 cities, world-wide, morphology-stratified (section 5.2) | 10–30 per city, 500 m tiles | Measured: about 1–3 min per tower on the M1 (re-measure in G0) | Main training pool and the held-out test cities |
| **Building heights** | Google Open Buildings 2.5D (covers Nepal, CC BY 4.0) where OSM has none | — | Download per city | Realistic heights for South Asian cities |
| **DeepSense 6G** (MEASURED) | Tempe/Chandler dev towers + College Ave (one-shot) | 3 + 1 | Have dev; College Ave waits for the user's sign-in | C3 and the "oversampled corner" of C1 |

### 5.2 City selection (fixed before any data is generated)

Cities are chosen by **layout class**, not by fame, so a reviewer cannot say we picked easy ones.

| Class | Examples (training) | Held-out examples |
|---|---|---|
| Dense grid, high-rise | New York, Chicago, LA (DeepMIMO), Singapore | San Francisco (DeepMIMO), Hong Kong tile |
| European organic core | Paris, Rome, Prague | Barcelona old town |
| South Asian irregular, low-rise | **Kathmandu, Lalitpur, Bhaktapur**, Varanasi, Dhaka | **Pokhara**, Bharatpur, Butwal |
| Suburban / low density | Tempe, Phoenix suburbs | Chandler-like tile |
| Hilly / terraced | Shimla, Darjeeling | **Pokhara** (lakeside valley) |

Each city is described by measured layout statistics: building density, mean height, street-orientation entropy, mean street width. These statistics let us test whether **distance between cities in layout space predicts how much a model loses**, a cheap, reviewer-friendly explanation of shift.

### 5.3 Splits (locked like the DeepSense sites)

| Split | Cities | Rule |
|---|---|---|
| Train | ≈ 70% of cities | Model fitting only |
| Validation | ≈ 10% | Choose model size, stopping, calibration structure |
| **Held-out test** | ≈ 20%, at least 10 cities incl. **Pokhara**, ≥ 150 towers | **Locked.** Generated, hashed and not read until the final run, with the same protocol rules as DeepSense sites 5/8/9 |

Why ≥ 150 test towers: to estimate the fraction of towers meeting the miss target to about ±5% (95%).

---

## 6. Model (the "big training")

| Part | Choice | Why |
|---|---|---|
| Inputs | Position relative to tower; rasterised building map patch (e.g. 128×128 at 2 m) centred on the tower; tower height | The map is what transfers between cities; position alone cannot |
| Architecture | Small CNN/ViT map encoder + MLP head → 128/256 beam scores; 2–10 M parameters | Fits one GPU; a larger model only if the scaling curve says it helps |
| Training | Supervised on simulated beam powers (soft labels from powers), multi-city | Same supervised setting as the field; RL not needed (the guarantee comes from calibration, not reward learning) |
| Few-shot adaptation at a new tower | Fine-tune last layer on the k fit sweeps (as `transfer` now) | Matches our measured method |
| Calibration | Local conformal search (Week 13 method, fixed structure) on n cal sweeps; fallback rule fixed | Same method as measured part |
| Compute | Data and calibration on the Mac; training on Colab or HPC GPU | S: about 10–50 GPU-hours for the whole scaling study (estimate; measured in G1) |

**Baselines (all at the same α):**
- fixed coarse and hierarchical search;
- lookup;
- position-only MLP;
- map model trained on one city;
- borrowed calibration;
- SCAN-BEST-style reweighting;
- GHCP;
- APS/RAPS;
- a bandit beam search (no guarantee; reported for readings only).

---

## 7. Theory (C1 / D4)

**Target statement (to be checked against the literature first).**
- Setup: a beam codebook of N beams with oversampling ρ (beams per main-lobe width), and the model's posterior over the best-beam direction with spread σ.
- Claim: any search that guarantees miss ≤ α needs at least roughly (1 − α) · min(N/ρ, c · σ_eff/θ_beam) readings in expectation.
- A calibrated coarse-to-fine search is within a constant factor of that bound.
- Corollaries:
  1. On wide, oversampled beams (DeepSense), fixed coarse search is near-optimal and learning cannot help much. This matches P0's headroom result.
  2. On narrow beams with a confident model, learning cuts readings by about σ_eff/θ_beam.

**Steps:**
1. Literature check, about 1 week. Hierarchical codebook search bounds, noisy 20-questions / active search lower bounds, beam alignment sample complexity (Hussain & Michelusi; Chiu et al.; and others), and conformal search costs.
2. Proof sketch, checked on synthetic codebooks.
3. Full proof.
4. Check the theory against simulated (128/256 beams) and measured (64 beams) data.

**Kill:** the bound is known, or loose by more than 3× on synthetic data. Then the theory shrinks to a "characterisation" section, and the paper relies on C2 + C3 (TCCN, not TWC).

---

## 8. Phases, gates and timeline (start 2026-12-21)

| Phase | Weeks | Work | Gate (pre-written; go / reframe / stop) |
|---|---|---|---|
| **G0. Kill tests** | 1–3 | (a) D4 literature check + proof sketch. (b) Inventory: DeepMIMO city list and sizes, Sionna cost per tower at 128/256 beams with NLoS, OSM + height coverage for Pokhara and the Nepal cities. (c) **Headroom pilot:** 2 DeepMIMO cities, 128/256 beams. Coarse search vs lookup vs near-perfect (oracle-noise) model, all calibrated. | **Go** if D4 looks new **and** near-perfect model saves ≥ 30% readings over coarse search at ≥ 128 beams. **Reframe** if only one holds. **Stop**: submit the WCL letter (ready from L2) instead. |
| **G1. Data** | 3–6 | Freeze city list and splits (protocol + hash). Generate train/val tiles (Sionna overnight batches + DeepMIMO). Lock the test cities. Proof write-up. | Data protocol committed; test cities hashed and unread; D4 proof checked by synthetic test |
| **G2. Train** | 6–10 | Pretrain on GPU; scaling curve over 5 → 80 cities; ablations (no map, one city, no Nepal-like cities); calibration structure chosen on val | Map model beats lookup and coarse search on **validation** cities with the guarantee holding |
| **G3. Locked tests** | 10–12 | One-shot on held-out cities incl. Pokhara (protocol approved first). Cross-simulator test. DeepSense College Ave one-shot (needs download). | Pre-registered criteria from section 3 |
| **G4. Write** | 12–16 | 12–14 page TWC/TCCN paper; three mock reviews (wireless, ML/conformal, sim-realism); code and data release plan; every figure explainable aloud | Mock reviews have no unanswered major point |

**Total: about 16 weeks (≈ April 2027)**, with a 4-week buffer to 20 weeks.

**Fallback at every gate:** the WCL letter results (L2) are complete. If G0 fails, we submit the letter within about 3 weeks (the user chose not to publish separately, but this keeps a safety net).

---

## 9. Reviewer threat list (answers planned in advance)

| Threat | Answer in the paper |
|---|---|
| "Pokhara is simulated; no real deployment" | Said plainly. The real-data part (C3) tests the guarantee and the theory's wide-beam corner on measured towers. Pokhara tests layout shift. |
| "Your simulator failed its own realism gate (Gate 0b)" | Gate 0b showed geometry matches when tower yaw is right; the failure was a mirrored-yaw fit. We disclose it. The main simulator is DeepMIMO (Remcom, used by the cited competitors), with Sionna cross-checked against it. Claims hold across both. |
| "Conformal prediction is not new" | C1 is a lower bound for any guaranteed search, plus measured evidence that borrowed calibration fails both ways. The method is a vehicle, not the claim. |
| "Cherry-picked cities" | Cities chosen by layout class before generation; splits hashed; scaling curve shows all city counts |
| "Correlated towers inflate n" | Unit of analysis is the city for tests; bootstrap over cities and towers; ≥ 10 held-out cities |
| "28 GHz sim vs 60 GHz real" | Theory is in beamwidth units, not frequency; 60 GHz sensitivity run; never pooled |
| "Why not RL/bandits?" | Bandit baseline included. They give no per-site miss guarantee; we report their misses and readings. |
| "Guarantee is only marginal" | We show the per-tower miss distribution (Beta(1, n) theory vs observed) and the fraction of towers meeting α |
| "Model too small to be 'big training'" | Scaling curve over cities and model size. We train as big as the data supports and show where gains stop. |
| "No terrain (Pokhara is hilly)" | Stated limitation. Sensitivity with building-height perturbation; terrain only if Sionna scene supports it in G0. |

---

## 10. Supervisor checklist (feasibility)

| Item | Status / plan |
|---|---|
| Compute | M1 for ray tracing (overnight batches); GPU (Colab/HPC) for training. Confirm GPU access in week 1. |
| Storage | DeepMIMO ≈ 0.6 GB; Sionna tiles ≈ 2–10 GB derived beams (compressed); fits the disk. Measure in G0. |
| Licences | DeepMIMO (cite; terms checked), OSM (ODbL), Google Open Buildings (CC BY 4.0), DeepSense (CC BY-NC-SA / NC-ND). All allow research use. |
| Scope control | Only C1–C3. No D2/D3 theory, no OCPQ, no multimodal camera/LiDAR. |
| Records | Every phase: PROTOCOL before results, LOG, DECISIONS, DATA; skills updated. |
| Downloads | Each download (DeepMIMO cities, heights, College Ave) asked for first, with size. |
| Risk of no result | Gates at weeks 3, 6 and 10; letter fallback always available. |

---

## 11. First actions on approval (week 1)

1. **D4 literature check:** 1 web-research pass; written to `docs/LITERATURE.md`.
2. **G0 protocol:** `Paper2/G0/PROTOCOL.md`, with headroom pilot rules and kill thresholds; committed before code.
3. **Inventory script:** list DeepMIMO cities and sizes (no download yet), and OSM building and height coverage for Pokhara, Kathmandu and 3 other cities.
4. **Ask before downloading:** 1 more DeepMIMO city (≈ 32 MB) for the pilot.
5. **College Ave:** still waits for the user's sign-in (needed by G3).
