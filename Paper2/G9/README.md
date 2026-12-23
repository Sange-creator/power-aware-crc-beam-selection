# G9: a Sionna-only set of cities (SIMULATED). Status: done, see REPORT.md

`tiles.csv` fixes one tile per city, about 1.4 x 1.7 km around the point given, chosen by name and place only, **before any download** (2026-12-23). Cities and roles come from the frozen registry `Paper2/G1/CITIES.md`. (Later: Varanasi and Darjeeling dropped, maps incomplete; Biratnagar tested alone, amendment 3.) Biratnagar and Darjeeling are the gate cities: files are checked for integrity only until the protocol is committed. Pokhara and the other test cities are not downloaded. A city whose map cannot be fetched or has too few buildings is dropped, not moved.

Maps (c) OpenStreetMap contributors, ODbL.
