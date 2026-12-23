"""Map coverage at the nine grid points (no beams). Sim/.venv/bin/python cover.py"""
import shapely

import g10

C = g10.setup()
d = shapely.Point(0, 0).buffer(400)
for n in g10.NAMES:
    g10.link(C, n, "pokhara.json")
    B, R, s = C.load(n)
    near = [(p, z) for p, z in B if p.distance(shapely.Point(0, 0)) < 400]
    cov = shapely.union_all([p for p, _ in near]).intersection(d).area / d.area
    print(n, C.TILES[n]["lat"], C.TILES[n]["lon"], f"covered {cov:.1%}, {len(near)} buildings, height known {sum(z is not None for _, z in near)}", flush=True)
