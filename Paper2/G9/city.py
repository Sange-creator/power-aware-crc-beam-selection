"""Tile of tiles.csv -> buildings (footprint, true height for the simulation, height the model is told), roads. Metres, centre at (0, 0)."""
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np
import shapely

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
TILES = {r["city"]: r for r in csv.DictReader(open(H / "tiles.csv"))}
WALK = {"primary", "secondary", "tertiary", "residential", "unclassified", "living_street", "pedestrian", "trunk", "service", "footway"}
MAIN = WALK - {"service", "footway"}


def num(s):
    try:
        return float(str(s).replace("m", "").split(";")[0].split()[0])
    except (ValueError, IndexError):
        return None


def load(city):
    """Buildings as (polygon, height or None), roads as (line, kind)."""
    r = TILES[city]
    la, lo = float(r["lat"]), float(r["lon"])
    j = json.load(open(ROOT / f"Sim/osm/g9/{city}.json"))["elements"]
    N = {e["id"]: ((e["lon"] - lo) * 111320 * np.cos(np.deg2rad(la)), (e["lat"] - la) * 110900) for e in j if e["type"] == "node"}
    W = {e["id"]: e for e in j if e["type"] == "way"}
    pts = lambda w: [N[n] for n in w["nodes"] if n in N]  # noqa: E731
    B, R, src = [], [], Counter()

    def add(shell, holes, t):
        z, s = num(t.get("height")), "height"
        if z is None and num(t.get("building:levels")) is not None:
            z, s = 3.2 * num(t["building:levels"]), "levels"
        if z is None:
            s = "none"
        for g in shapely.get_parts(shapely.Polygon(shell, holes).buffer(0)):
            if g.geom_type == "Polygon" and g.area > 6:
                B.append((g, None if z is None else float(np.clip(z, 2.5, 300))))
                src[s] += 1
    for e in j:
        t = e.get("tags", {})
        if e["type"] == "way" and "highway" in t and len(pts(e)) > 1:
            R.append((shapely.LineString(pts(e)), t["highway"]))
        if "building" not in t:
            continue
        if e["type"] == "way" and len(pts(e)) > 3:
            add(pts(e), [], t)
        if e["type"] == "relation":
            m = {q: [pts(W[x["ref"]]) for x in e.get("members", []) if x["type"] == "way" and x["role"] == q and x["ref"] in W] for q in ("outer", "inner")}
            for s in m["outer"]:
                if len(s) > 3:
                    p = shapely.Polygon(s).buffer(0)
                    add(s, [h for h in m["inner"] if len(h) > 3 and p.contains(shapely.Point(h[0]))], t)
    return B, R, src


if __name__ == "__main__":
    import sys
    for c in sys.argv[1:]:
        B, R, s = load(c)
        near = [(g, z) for g, z in B if g.distance(shapely.Point(0, 0)) < 400]
        z = np.array([z for _, z in near if z is not None])
        cov = shapely.union_all([g for g, _ in near]).intersection(shapely.Point(0, 0).buffer(400)).area / (np.pi * 400 ** 2)
        ln = sum(l.intersection(shapely.Point(0, 0).buffer(400)).length for l, k in R if k in MAIN)
        print(f"{c:10s} buildings {len(B)}, within 400 m {len(near)}, height known {len(z) / max(len(near), 1):.0%} (10/50/90%: {np.percentile(z, [10, 50, 90]).round(1) if len(z) else '-'}), built-up {cov:.0%}, main roads {ln / 1000:.1f} km; {dict(s)}")
