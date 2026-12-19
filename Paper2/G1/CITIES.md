# Paper 2 city registry (frozen 2026-12-20, before any G1 data is generated)

All data from these cities is **SIMULATED** and never pooled with measured results.

- **Unit of split:** the whole city. Every tile and tower of a city stays in the same split.
- **Freezing:** this file is hashed (SHA-256, recorded in `docs/DECISIONS.md` D30). Any later change needs a new dated decision that names the reason.
- **Test cities are locked.** No data is generated or read for them until the G3 protocol is approved, with the same rule as DeepSense sites 5/8/9.

## Simulators

| Code | Simulator | Frequency | Source |
|---|---|---|---|
| DM | DeepMIMO v4 (Remcom Wireless InSite) | 28 GHz | deepmimo.net |
| SN | Sionna RT 2.2.1 + OSM footprints, with heights from OSM tags, else Google Open Buildings 2.5D, else drawn 6–15 m | 28 GHz (60 GHz sensitivity) | our pipeline `Sim/` |

## Registry

| City | Sim | Layout class | Split |
|---|---|---|---|
| New York (city_0) | DM | Dense high-rise grid | train |
| Los Angeles (city_1) | DM | Sprawling mid-rise | train |
| Chicago (city_2) | DM | Dense high-rise grid | train |
| Houston (city_3) | DM | Sprawling low-rise | train |
| Phoenix (city_4) | DM | Sprawling low-rise | train |
| Philadelphia (city_5) | DM | Dense mid-rise grid | train |
| Miami (city_6) | DM | Coastal mid/high-rise | train |
| San Diego (city_7) | DM | Coastal low-rise | train |
| Dallas (city_8) | DM | Sprawling, high-rise core | train |
| San Francisco A (city_9) | DM | Dense hilly grid | **val** |
| Austin (city_10) | DM | Mid-rise | train |
| Santa Clara (city_11) | DM | Suburban low-rise | train |
| Fort Worth (city_12) | DM | Sprawling low-rise | train |
| Columbus (city_13) | DM | Mid-rise | **val** |
| Charlotte (city_14) | DM | Mid-rise, high-rise core | train |
| Indianapolis (city_15) | DM | Low-rise grid | train |
| San Francisco B (city_16) | DM | Dense hilly grid | **test** (locked; same city as val tile A, so it is reported separately as a "same-city" control, never as an unseen city) |
| Seattle (city_17) | DM | Hilly mid/high-rise | **test** (locked) |
| Denver (city_18) | DM | Low-rise grid, high-rise core | train |
| Oklahoma City (city_19) | DM | Sprawling low-rise | **test** (locked) |
| Boston (boston5g_28) | DM | Old irregular core | **test** (locked) |
| Kathmandu | SN | South Asian dense irregular, low/mid-rise | train |
| Lalitpur | SN | South Asian dense irregular | train |
| Bhaktapur | SN | South Asian medieval core | train |
| Biratnagar | SN | South Asian planned/flat | **val** |
| Varanasi | SN | South Asian dense old core | train |
| Dhaka | SN | South Asian very dense | train |
| Shimla | SN | Hilly terraced | train |
| Darjeeling | SN | Hilly terraced | **val** |
| Paris | SN | European dense mid-rise | train |
| Rome | SN | European organic core | train |
| Prague | SN | European organic core | train |
| Singapore | SN | Dense high-rise | train |
| Tokyo | SN | Dense mixed | train |
| Nairobi | SN | African mixed | train |
| Tempe | SN | Suburban (DeepSense area; development only) | train |
| **Pokhara** | SN | South Asian lakeside valley, low-rise | **test (headline, locked)** |
| Bharatpur | SN | South Asian planned/flat | **test** (locked) |
| Butwal | SN | South Asian foothill | **test** (locked) |
| Barcelona (old town) | SN | European organic core | **test** (locked) |
| Hong Kong (tile) | SN | Dense high-rise, hilly | **test** (locked) |
| Lima | SN | Latin American mixed | **test** (locked) |

**Counts:**

| Split | DM cities | SN cities | Total |
|---|---|---|---|
| Train | 14 | 13 | 27 |
| Val | 2 | 2 | 4 |
| Test | 4 (3 unseen + 1 same-city control) | 6 | 10 |

- **Unseen-city tests:** 9 (3 DM + 6 SN), plus the same-city control. The plan's "≥ 10 held-out cities" counts the control. A reviewer may not accept that, so 2 more SN test cities (Kigali, Hanoi) are **reserved**. They are added, without looking at them, if any test city fails its tile-quality check.
- **Scaling ladder** (train subsets 5 → 10 → 20 → 27 cities, then 40+ if gains continue): nested random subsets with seed 2026, both simulators mixed in proportion.
- **Tiles:** 500 m × 500 m around each tower. Towers are placed on street-side poles by rule (`docs/SIM_PLAN.md` §3), 10–30 per SN city. DM towers are as published.
- **Tile-quality check** (applies to all splits, decided without looking at beams): at least 200 buildings in the tile and at least 30% of user grid points with a path. Failing tiles are replaced by the next rule-placed tower.
