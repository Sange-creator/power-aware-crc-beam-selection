# G9 protocol: train on Sionna cities, test in unseen Biratnagar and Darjeeling (SIMULATED)

Written 2026-12-23, before any signal was traced or model trained for these cities. Seen so far: building counts and height tags of Kathmandu only. Purpose: a fresh test of the claim that G4 missed and G8 passed only after a repair: a learned model needs fewer readings than the best untrained rule in an unseen city.

## Cities
`tiles.csv`: 13 training cities, 2 gate cities (Biratnagar, Darjeeling). Pokhara and the other test cities stay locked. G7 rule kept: Sionna and DeepMIMO cities are not mixed in training.

## Scene, the same rule for every city
- True footprints from OpenStreetMap. **Heights:** tag, or floors x 3.2 m. Buildings without either get a height drawn at random from the known heights of the same tile (pool of all training tiles if fewer than 30 are known). **The model is not told the drawn height:** its map shows 9 m there, as a user of the real map would assume.
- Flat ground, concrete, no scattering from it. 28 GHz and all other ray settings as in G7 part B (scattering coefficient 0.2, up to 3 reflections, one diffraction). Darjeeling and Shimla are hilly in reality; here only their layout is used.
- **Towers:** three per tile, 6 m high, 4 m from the middle of a main road, within 350 m of the tile centre, at least 120 m apart, drawn in random order (seed from the city name). A place is skipped if fewer than 60 outdoor 10 m tiles within 200 m are visible in its 120-degree sector. The sector faces the centre of the visible ground.
- **Users:** 2 m high, outdoors, within 200 m and the sector, at most 3 per 10 m tile. Floor and thinning as in G4.

## Model and rivals
- **Main model:** Ray2, recipe of G5 unchanged (position errors 0, 2, 5 m in training, 2000 steps, three seeds averaged), trained on the 13 Sionna cities. No design choice is made on these cities.
- Rivals: Point, Lookup, Hybrid, model-free search. All with the corrected one-knob calibration of G8 (`fixed.py`), 19 calibration sweeps.
- Descriptive only: the G8 model (16 DeepMIMO cities) run directly on the gate cities; a Ray2 without map input; exact positions.

## Gate, run once, after the models are frozen and committed
Position error 3 m for every method, 25 local sweeps, 100 splits per tower. The same marks as G4:
- **P1:** at least 30% fewer readings than the model-free search in both cities.
- **P2:** at least 10% fewer than the best of Point, Lookup and Hybrid in both cities, and fewer at 5 of 6 towers.
- **P3:** miss at most 10% + 2 SE in both.
- **P4:** P2 also at 6 sweeps.

P1 to P3 pass: a protocol for the locked cities, Pokhara first, goes to the user for approval. P2 fails: Hybrid is the method and no learning claim is made. A gate city with fewer than two usable towers (60 tiles with reachable users) makes the gate inconclusive.

Order: build and trace the training cities, check them, train, freeze, commit; only then build and trace the gate cities with the same code. Code may change after that only to repair crashes, and this is reported.

## Limits known now
Simulated by one program that disagrees with another on blocked users (G7). Heights are mostly guesses in South Asia. Flat ground. Two gate cities, both South Asian. No claim about reality.

## Amendment 1 (2026-12-23, before any training; seen: maps of Kathmandu, Lalitpur, Bhaktapur, Varanasi)
"Too few buildings" (`README.md`) is made exact: a city is dropped if mapped buildings cover less than 15% of the 400 m around the tile centre. Varanasi has 7% (87 buildings in a dense old town: the map is incomplete) and is dropped; the other three have 32 to 39%. The rule also holds for the gate cities; a dropped gate city makes the gate inconclusive.

## Amendment 2 (2026-12-23, after the freeze, before any signal was traced in a gate city)
Darjeeling is dropped by amendment 1: mapped buildings cover 7% of the centre. With Biratnagar alone the gate is inconclusive by the rule above. Seen of Biratnagar: building count, three tower places and the share of visible positions (11 to 20%). No powers, no model output. **Biratnagar is therefore not traced yet.**

Proposed, needs the user's approval for the download: one replacement for Darjeeling, the first city in this fixed order whose map passes the 15% rule and yields three towers: **1. Thimphu** (27.4720, 89.6390), **2. Gangtok** (27.3270, 88.6130), **3. Dharan** (26.8120, 87.2840). Order by likeness to Darjeeling (Himalayan hill town), not by results. None is in the city registry; they are added by this amendment. Models, code, settings and marks stay as frozen. This change is made after one gate city failed the map rule and must be disclosed.

## Amendment 3 (2026-12-23, before any signal was traced in Biratnagar)
The user declined further downloads, so amendment 2 (a replacement for Darjeeling) is withdrawn. The user approved testing in Biratnagar alone. Darjeeling's role in `tiles.csv` becomes `dropped`; models and code stay as frozen.

The two-city gate stays **inconclusive** whatever comes out. The Biratnagar result is reported as a one-city test with these marks at 3 m position error and 25 sweeps: at least 30% fewer readings than the model-free search; at least 10% fewer than the best of Point, Lookup and Hybrid, and fewer at all 3 towers; miss at most 10% + 2 SE. The same comparison at 6 sweeps is reported next to it. (The code's printed P2 and P4 ask for 5 of 6 towers and cannot be true with three; the marks above are read from its numbers.) Exact positions are descriptive. Run once.
