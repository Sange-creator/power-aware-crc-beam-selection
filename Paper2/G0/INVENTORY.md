# G0-a/b: literature check (D4) and inventory, 2026-12-20

## G0-a. Is the D4 lower bound already known? (first pass)

Searches covered:
- beam-alignment measurement lower bounds;
- conformal beam selection;
- noisy 20-questions bounds.

Three papers were read in detail through arXiv.

| Paper | What it has | Overlap with D4 / our paper |
|---|---|---|
| **Deng, Li, Xu, Li, arXiv 2611.07306** (Nov 2026, ISIT 2026 workshop) "Few-Shot Beam Selection for Embodied AI via In-Context Learning and Conformal Prediction" | Leave-one-out conformal beam sets from n = 19 support samples in a new environment. Transformer in-context learning. 128-beam DFT. QuaDRiGa 28 GHz, simulated only. | **Closest competitor to C2** (few-shot, new environment, conformal, 128 beams). No lower bound. Target is the best beam's identity, not power-aware (1 dB). No search or readings cost, no measured data, no site-shift failure analysis. Must be a baseline and must be cited. |
| Sun & Zhou, arXiv 2601.16799 (Jan 2026) | Adaptive beam alignment as noisy 20 questions, with a trained questioner | No coverage guarantee, no lower bound. Beamwidth enters only through a query-dependent noise level. |
| Tsiligkaridis, Sadler, Hero, IEEE T-IT 2014 (arXiv 1306.1922) | Noisy 20 questions. Entropy and capacity bounds: queries ≥ (entropy reduction)/(channel capacity). | Gives the **tool** for a D4 proof (Fano/capacity), but bounds entropy and MSE, not miss probability. No beamwidth or oversampling term. |
| Also seen | Large-deviation miss bounds for hierarchical vs exhaustive search (arXiv 1611.04212). Successive-subtree-elimination PAC alignment (per-arm sample bounds). Chiu, Ronquillo, Javidi (JSAC 2019) hierarchical posterior matching. | Algorithm-specific bounds. None is a bound over *all* searches with an α guarantee in terms of oversampling and model spread. |

**Verdict (first pass):** D4 in our form was **not found**. The ingredients exist (Fano-type, information-per-reading arguments), so the novelty must lie in three things:
1. a miss-probability (α) guarantee rather than entropy;
2. an oversampling/beamwidth term, where good beams form a contiguous run of about ρ beams;
3. a learned, calibrated model prior, with calibrated search matching the bound.

**Risk: medium.** A reviewer could call it "a Fano bound applied to beams". The proof sketch (next) must show a non-obvious term: the interaction between ρ and the model's spread, which predicts the DeepSense "no headroom" result.

Still to do in G0-a:
- read Chiu et al. 2019 and Hussain & Michelusi (beam-alignment throughput/latency bounds) in full;
- write the proof sketch and check it on synthetic codebooks.

## G0-b. Inventory

### DeepMIMO (SIMULATED, Remcom, 28 GHz), checked through `deepmimo.search` (metadata only, nothing downloaded)

- **26 outdoor mmWave scenarios:**
  - 20 US cities (`city_0_newyork_28` … `city_19_oklahoma_28`, two San Francisco tiles);
  - `boston5g_28`;
  - synthetic `o1_28`, `o1b_28`, `o1_60`;
  - indoor `i2_28b`, `i3_60`.
- **All DeepMIMO cities are US.** Layout diversity outside the US (South Asia, Europe) must come from Sionna + OSM.
- **New York (on disk):**
  - 3 base stations at 6 m height;
  - 31,719 user grid points per base station;
  - LoS 11–18%, NLoS 36–37%, **no path 45–53%**.
  - This means rich NLoS, as the hard regime needs. It also means half the grid is empty and must be dropped.
- **Expected scale:** 20 cities × about 3 base stations ≈ 60 sites; about 30 MB per city, ≈ 0.6 GB in total. Each download is asked for first.

### OSM building coverage (Overpass counts, about 4 km boxes)

| City (box) | Buildings | With height or levels tag |
|---|---|---|
| Pokhara (28.195–28.235 N, 83.95–83.99 E; Lakeside/centre) | 22,076 | 235 (1.1%) |
| Kathmandu (27.695–27.720 N, 85.300–85.325 E; core) | 25,940 | 1,327 (5.1%) |
| Bhaktapur (27.665–27.680 N, 85.420–85.440 E) | 11,527 | query failed (server rate limit) |

- **Footprints are good** in all three Nepal cities, so Sionna scenes can be built.
- **Heights are almost absent.** They must come from Google Open Buildings 2.5D (covers Nepal, CC BY 4.0), or be randomised within a stated range with a sensitivity check. A download is needed; ask first.
- **Terrain:** Pokhara is a valley. Our Sionna scenes use flat ground, a stated limitation (plan §9).

### Sionna cost at 128/256 beams

- Beams are formed from paths after ray tracing, so more beams add almost no ray-tracing cost.
- NLoS needs more reflections plus diffraction, which raises the cost per tower.
- To measure in G1 on 2 tiles (Kathmandu, Tempe) before committing to the city count.
