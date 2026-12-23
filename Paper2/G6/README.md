# G6: more varied cities (SIMULATED). Status: data on disk, protocol not yet written

- Split fixed before download: [CITIES.md](CITIES.md). All 20 scenes downloaded and zip-tested: `downloads.txt` (bytes, first 16 characters of SHA-256; New York 3.5 GHz was fetched first, 33,510,091 bytes).
- **Frequency check, New York, 28 against 3.5 GHz** (`freq.py`, `freq.txt`): same users and towers. With the same 64-antenna array in wavelengths, the best beam at 3.5 GHz is within 1 dB of the best at 28 GHz for 97 to 100% of visible users and **75 to 92% of blocked users**. Useful for training, not a full replacement. One city only; no pass mark was set beforehand.
- **The new scenes differ from the US ones** (training scenes only; gate scenes were not looked at):

| | US 28 GHz scenes (New York) | 11 of the new scenes | Nairobi, Rangoon, Jakarta |
|---|---|---|---|
| Towers | 3, at 6 m | 1, at 10 m | 3, at 10 m |
| Reflections / scattering | 3 / yes | 4 / **no** | 5 / yes |
| Buildings | hundreds | 74 to 438 | 13, 3, 23 |

- **Main concern: few blocked users with signal.** Without scattering, in Rome 56% of points have a path and 53% are in line of sight, so only 3% are blocked but reachable (Singapore 2%, Prague 2%, Kyoto 18%). Blocked users are where a model can help. These scenes may add less than their number suggests. Rangoon has almost no buildings.
- The five gate cities probably have similar settings. The protocol must say what happens if they contain too few blocked users, before anyone looks.

Next: write the protocol (does adding the 14 scenes help on the dev cities; then one gate on the five closed cities), then run.
