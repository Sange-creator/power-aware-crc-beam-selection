# Project Status Report

**Power-Aware Conformal Risk Control Under Deployment Shift**

Date: 2026-12-20. Written for a new collaborator, in plain language. Every number below
comes from a `REPORT.md` in the experiment folder named next to it (for example `Week8/`,
`Letter/`, `Paper2/G1/`).

## 1. The problem in plain words

A 5G/6G millimetre-wave (mmWave) base station sends its signal as a narrow beam. Our real
data has **64 possible beam directions**. The tower must find a good beam for each car. Trying
all 64 (a **full sweep**) takes time, so we want to try only a few.

- A **model** looks at the car's position and ranks the 64 beams from most to least likely.
- The tower tries the top few beams: a **list**.
- A **miss** means no beam in the list is within **1 dB** of the strongest beam.
- We want misses at or below a target, **α = 10%**, and lists as short as possible.

**Why this is hard:** a model and a list length learned at one site can be wrong at a
**new site** (different buildings, antenna facing a different way). At a new site we can
afford only a few full sweeps: for example 15 to 25.

**Our tool:** *conformal risk control*. You take a few full sweeps at the new site
("calibration"), see how far down the model's ranking the first good beam was, and set the
list length from that. Simple maths then guarantees the miss rate stays at or below 10% on
average, without trusting the model to be right.

**Research questions:**

1. Does the 10% guarantee survive a move to a new site?
2. How short can the lists be?
3. With only a few sweeps, how many should improve the model and how many should calibrate the list?

## 2. Data

| Data | What it is | Real or simulated | Used for |
|---|---|---|---|
| DeepSense 6G scenarios 1–9 | Real cars driving past real 60 GHz towers in Arizona, 64 beams, GPS | **Real** | All main results |
| DeepSense 32–34 (College Ave, Tempe) | New real street, never used | **Real** | Next unseen test (not yet downloaded) |
| DeepMIMO v4 cities | Ray-traced 28 GHz towers in 8 US cities | **Simulated** | Breadth tests at 128/256 beams |
| Sionna + OpenStreetMap | Our own ray tracing of real streets, including Kathmandu | **Simulated** | Realism checks (failed, see section 4) |

**Sites, not scenarios.** Some scenarios share one tower: {1,2}, {3,4}, {8,9}. Each pair counts
as one site.

**How data is split:**

- We split by **whole drives (sequences)**, never by random rows. Random rows would leak:
  neighbouring points of one drive look almost the same.
- **Development sites** (used freely while building methods): groups A = {1,2}, B = {3,4},
  E = {7}.
- **Locked sites:** {8,9} and 5 were opened **once** for the final confirmation (Week 8) and must
  never be tuned on. Scenario 6 is still unread.
- At each test site the budget is **6 sweeps to adapt the model + 9 (or 19) sweeps to
  calibrate the list**. Everything else at that site is test data.
- **Simulated cities** are frozen in a list before any results ([Paper2/G1/CITIES.md](../Paper2/G1/CITIES.md)):
  - 27 training cities;
  - 4 validation cities;
  - 10 test cities, including Pokhara, still locked.

## 3. How we work (and why reviewers should trust it)

- **Protocol first.** Before every experiment we write `PROTOCOL.md`: the hypothesis, the
  method, the pass/fail rule. We commit it to git *before* running. If we find something after
  looking at results, we call it *exploratory*.
- **Kill rules.** Big plans have go/no-go gates written in advance. When a gate fails, we stop,
  even if we hoped otherwise (sections 4.6 and 4.7).
- **Failures are kept.** Old numbers are never overwritten silently.
- **Records:**
  - [LOG.md](LOG.md): every run.
  - [DECISIONS.md](DECISIONS.md): decisions D1–D31 with reasons.
  - [DATA.md](DATA.md): every dataset and its licence.
  - [LITERATURE.md](LITERATURE.md): related work.

## 4. What has happened so far (in order)

### 4.1 Weeks 1–3: can a model trained elsewhere help? (Mostly no)

- **Week 1:** spread the few sweeps along the route; bunching them in one place is worse.
  We also found raw GPS was misleading; calibrated GPS must be used.
- **Weeks 2–3:** a model trained at other sites did **not** clearly beat a simple *local lookup*
  (use the nearest measured sweep). One hint: at only 3 sweeps, fine-tuning helped by 0.4–0.6 dB.
  We saw it after the fact, so it is labelled exploratory.

**Lesson:** GPS position alone cannot tell a model where the buildings are at a new site.

### 4.2 Weeks 4–7: the core method, variable-length lists with a guarantee

- **Week 5** (pre-registered), budget of 15 sweeps:
  - Local calibration keeps misses ≤ 10%.
  - A cutoff borrowed from other sites misses up to **26%**.
  - Power-aware scoring saves 13–18 beams.
  - The best split is 6 sweeps for the model + 9 for calibration.
  - Lists are still long: 30–40 of 64 beams.
- **Week 6:** *difficulty-aware* lists are 3–7 beams shorter at two of three site groups, with
  the guarantee intact.
- **Week 7:** a "smart reweighting" of borrowed calibration (SCAN-BEST style) still misses 12–20%.

### 4.3 Week 8: one-shot confirmation on a locked real site (passed)

The method was frozen first, then run once on locked site {8,9}:

- **8.8% misses** (target 10%);
- lists **26.4 vs 34.9 beams** compared with the plain method.

This is our strongest real result. It is one site, so we need a second unseen site
(College Ave).

### 4.4 Weeks 10–13: honest limits

- **Week 10:** the claim "better on hard requests" did **not** hold on new groups, so we
  dropped it. We now claim only *validity + shorter lists*.
- **Week 11:** guaranteeing each distance group separately works but costs about 40-beam
  lists. This is a stated trade-off.
- **Week 12:** a simple model-free **coarse-to-fine search** finds a good beam in about 20 readings
  with almost no misses. That beats every list on readings.
- **Week 13:** a calibrated search keeps the guarantee but does not save readings over
  model-free search. Per the pre-set rule, the paper moved to a short letter (decision D22).

### 4.5 P0 audit and Letter L1–L2 (passed)

**P0** checked our claims before any new theory:

- Results are robust to the 1 dB threshold and to the noise floor.
- Scenario 3 has about 6.5 m GPS lag (we test with and without a fix).
- A recent method, GHCP (Mallick et al.), covers part of our planned theory, so it became a
  baseline.

**L2** tested six pre-registered letter claims on the development towers. **All six were
confirmed,** in both the main run and the GPS-lag-fixed run:

- **Borrowed calibration fails in both directions.** It is unsafe (up to 23.9% misses) or
  wasteful (4.3% misses with needlessly long lists).
- **Reweighting** still reaches 19.4% misses.
- **GHCP** with only 2 source towers returns all 64 beams 100% of the time. It needs about 10
  towers to work.
- **Local calibration** holds the 10% target on average. With only 9 calibration sweeps it
  varies a lot from split to split (spread of about 11%), and we report that honestly.

### 4.6 Paper 2, gate G0: is a big simulated multi-city paper worth it? (Passed, with a twist)

**Plan** (approved, decision D25): train a map-aware model on many simulated cities at 128/256
beams, deploy it to an unseen city (Pokhara), add a lower-bound theorem ("D4"), and use the
real data as anchor.

- **Headroom (PASS).** At 256 beams, model-free search needs about 55 readings. A good model
  could need only 3–4. So there is room to win.
- **Theory D4 / D4′ (kill rule FAILED twice).** The bound is mathematically valid but 3–8 times
  looser than reality. Per the pre-set rule, theory becomes a supporting
  "characterisation" section, not the headline. Target venue: IEEE TCCN (decision D29).
- **New method candidate:** *guided adaptive search*. Probe a few beams in the model's order,
  then climb towards stronger power.

### 4.7 Paper 2, gate G1-a: can a map model aim well in an unseen city? (NO-GO)

We trained a map-aware neural network (building map + position, 3.9 M parameters, on the
laptop GPU) on 6 simulated cities. We tested it on 2 held-out cities (Columbus, San Francisco).

| City | Model-free search (readings / misses) | Map model + guided search | Saving | Needed |
|---|---|---|---|---|
| Columbus | 31.5 / 8.2% | 24.4 / 10.0% | 23% | 30% |
| San Francisco | 39.5 / 10.8% | 37.5 / 12.0% | 5% | 30% |

**Why it failed:**

- The model misses the best direction by 7–40° (median); about 2–5° is needed.
- A simple local lookup using 19 local sweeps saved 51% at Columbus. That beat the city model.
- Picking settings on the same 19 sweeps used for calibration nudged misses above 10%. Fix
  for any future method: use separate sweeps (9 + 10).

Per the pre-set rule, **scaling to 40–80 cities was stopped** (decision D31).

## 5. Is it good enough? Honest assessment

| Aspect | Good enough? | Comment |
|---|---|---|
| Real-data finding (local calibration safe, borrowing unsafe) | **Yes** | Confirmed on dev towers and one locked site, many baselines |
| Number of independent real test sites | **Not yet** | Only {8,9}; College Ave would make two |
| Method novelty | **Medium** | Conformal lists are known; the new parts are the shift study, budget split and baselines |
| Theory | **Supporting only** | Valid bound but loose; not a headline |
| Big map model | **No** | Failed its gate |
| Simulation realism | **Not claimed** | Gates 0 and 0b failed; simulation is labelled breadth only |
| Paper text | **Not written** | An older draft exists in `paper/`; it needs rewriting |

## 6. Hardware and run time

- Everything so far ran on **one Apple M1 laptop (8 GB RAM)**.
- Real-data experiments run on the CPU in seconds to minutes.
- The map model trained on the M1 GPU: about 7.5 minutes for the whole G1-a check.
- No cluster is needed for the current directions. A large map model (not recommended now)
  would need a proper GPU (24 GB or more).

## 7. What to do next

**Step 1 (needed for any direction): download College Ave.**

- Sign in at deepsense6g.net and download scenarios 32, 33, 34.
- They go in `data/deepsense/`.
- Then run L3: check the beam codebook and GPS lag using only positions, not beam labels.
- Then run L4: one-shot test with the frozen method, exactly like Week 8.

**Step 2: choose the paper direction (open decision).**

| Option | What it is | Time | Recommendation |
|---|---|---|---|
| A. Letter now | 4–5 page IEEE letter: L2 results + College Ave | About 3 weeks | Safe, fast |
| B. Site-calibration journal paper (TCCN) | Real results + many simulated towers testing *when* borrowing from other sites becomes safe (theory says about 10 towers) + guided search with local data (saved 51%) | About 2–3 months | **Recommended** |
| C. Push the map model further | More cities, bigger model | Unknown | Not recommended (error 3–8× too high) |

Option B needs a new protocol written and committed before any run, as always.

**Step 3: write, then attack our own paper.**

- Write the paper.
- Run three mock reviews.
- Make sure every number traces to a committed report.

## 8. How to collaborate on this repository

1. Read this report, then [PROJECT.md](../PROJECT.md) and [CLAUDE.md](../CLAUDE.md) (the rules).
2. Do not open locked data: DeepSense 5, 6, 8, 9 and the simulated test cities.
3. For a new experiment:
   - Make a folder.
   - Write `PROTOCOL.md` and commit it first.
   - Then write the code and run it.
   - Write `REPORT.md`.
   - Add entries to `docs/LOG.md` and `docs/DECISIONS.md`.
4. Data is not in git. Get it as described in the README and [DATA.md](DATA.md).
5. Keep real and simulated results apart, and label simulated ones.

## 9. Glossary

- **Beam:** one direction the tower can point its signal.
- **Full sweep:** measure all beams at one spot. It is expensive, so we count them.
- **Miss:** no tried beam within 1 dB of the best beam.
- **α (alpha):** target miss rate, here 10%.
- **Conformal calibration:** set the list length from a few local sweeps so misses stay ≤ α.
- **Borrowed calibration:** use a list length learned at other sites. Shown to be unsafe.
- **Local lookup:** recommend beams from the nearest measured sweeps. No training.
- **GHCP:** a recent method that pools calibration across many towers. It needs about 10 or more.
- **Guided search:** try beams in the model's order, then climb towards stronger power.
- **Pre-registration / protocol:** written plan and pass/fail rule, committed before running.
- **TCCN / TWC / WCL:** IEEE journals: Cognitive Communications and Networking, Wireless
  Communications (journals), and Wireless Communications Letters (short papers).
