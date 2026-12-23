# G6 cities: split fixed 2026-12-23, before any download (SIMULATED)

Source: DeepMIMO v4 city scenes at 3.5 GHz (no other 28 GHz cities exist beyond the 20 US ones). Download of up to 20 cities approved by the user on 2026-12-23. Chosen by name only, for variety of continent and street layout. The frozen registry `Paper2/G1/CITIES.md` is not changed; its locked cities (among them Barcelona, Hong Kong, Seattle, Oklahoma City, Boston, San Francisco B) are left out here at 3.5 GHz too.

| Group | Scenes | Rule |
|---|---|---|
| Frequency check (1) | city_0_newyork_3p5 | Same place as a 28 GHz training city. Compare the two before training on any 3.5 GHz scene |
| Training (14) | city_22_rome, city_24_cairo, city_25_instanbul, city_28_mumbai, city_30_singapore, city_40_prague, city_41_kyoto, city_43_cape_town, city_49_new_delhi, city_52_marrakesh, city_55_madrid, city_89_nairobi, city_93_rangoon, city_101_jakarta | free for development |
| **New gate (5)** | city_34_amsterdam, city_36_bangkok, city_62_santiago, city_63_athens, city_97_chennai | **Closed.** Files are downloaded and checked for integrity only. No beams, maps or statistics before the G6 protocol is committed |

All names end in `_3p5`. A scene that fails to download or load is dropped, not replaced after looking at others.
