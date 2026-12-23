"""OpenStreetMap buildings of the New York tile on the DeepMIMO frame. Shift fitted on outlines only (PROTOCOL.md part B)."""
import json
import os
from pathlib import Path

import numpy as np
import shapely

ROOT = Path(__file__).resolve().parents[2]
FIT = Path(__file__).resolve().parent / "osm_shift.json"


def raw(lat0=40.6860, lon0=-73.8436):
    j = json.load(open(ROOT / "Sim/osm/newyork_queens.json"))["elements"]
    N = {e["id"]: ((e["lon"] - lon0) * 111320 * np.cos(np.deg2rad(lat0)), (e["lat"] - lat0) * 110980) for e in j if e["type"] == "node"}
    W = {e["id"]: e for e in j if e["type"] == "way"}
    o = []

    def add(shell, holes, tags):
        p = shapely.Polygon(shell, holes).buffer(0)
        try:
            z = float(str(tags["height"]).split()[0])
        except (KeyError, ValueError):
            try:
                z = 3 * float(tags["building:levels"])
            except (KeyError, ValueError):
                z = 6.
        for g in shapely.get_parts(p):
            if g.geom_type == "Polygon" and g.area > 4:
                o.append((g, z))

    pts = lambda w: [N[n] for n in w["nodes"] if n in N]  # noqa: E731
    for e in j:
        t = e.get("tags", {})
        if "building" not in t:
            continue
        if e["type"] == "way" and len(pts(e)) > 3:
            add(pts(e), [], t)
        if e["type"] == "relation":
            m = {r: [pts(W[x["ref"]]) for x in e["members"] if x["type"] == "way" and x["role"] == r and x["ref"] in W] for r in ("outer", "inner")}
            for s in m["outer"]:
                if len(s) > 3:
                    add(s, [h for h in m["inner"] if len(h) > 3 and shapely.Polygon(s).contains(shapely.Point(h[0]))], t)
    return o


def buildings():
    from shapely.affinity import affine_transform
    f = json.load(open(FIT))
    a, s = np.deg2rad(f["turn_deg"]), f["scale"]
    M = [s * np.cos(a), -s * np.sin(a), s * np.sin(a), s * np.cos(a), f["dx"], f["dy"]]
    B = [(affine_transform(g, M), z) for g, z in raw()]
    return [(g, z) for g, z in B if g.distance(shapely.Point(0, 0)) < 450]


if __name__ == "__main__":
    import sys
    sys.argv = ["x", "trace", "B", "0"]
    import g7
    os.chdir(ROOT / "data/deepmimo")
    import deepmimo as dm
    d = dm.load("city_0_newyork_28")[0]
    A = [(h, z) for h, z in g7.outlines(d) if z > .5]
    O = [(g.convex_hull, z) for g, z in raw()]
    R = 1024
    ax = np.arange(R) - R / 2 + .5
    X, Y = np.meshgrid(ax, ax, indexing="ij")

    def ras(L):
        m = np.zeros((R, R), np.float32)
        for h, _ in L:
            x0, y0, x1, y1 = h.bounds
            i0, i1, j0, j1 = (int(np.clip(v + R / 2, 0, R)) for v in (x0 - 1, x1 + 1, y0 - 1, y1 + 1))
            if i1 > i0 and j1 > j0:
                m[i0:i1, j0:j1] = np.maximum(m[i0:i1, j0:j1], shapely.contains_xy(h, X[i0:i1, j0:j1], Y[i0:i1, j0:j1]))
        return m
    a, o = ras(A), ras(O)
    win = np.zeros_like(a)
    U = shapely.convex_hull(shapely.union_all([h for h, _ in A]))
    win[shapely.contains_xy(U, X, Y)] = 1
    a = (a - a[win > 0].mean()) * win
    c = np.fft.ifft2(np.fft.fft2(a) * np.conj(np.fft.fft2(o - o.mean()))).real
    k = np.array(np.unravel_index(c.argmax(), c.shape))
    k = np.where(k > R / 2, k - R, k)
    srt = np.sort(c.ravel())[::-1]
    print("coarse shift", k, "peak against typical spread", (srt[0] / c.std()).round(1))
    # refine shift, turn and scale on matched building centres
    ca, co = (np.array([[h.centroid.x, h.centroid.y] for h, _ in L]) for L in (A, O))
    za, zo = np.array([z for _, z in A]), np.array([z for _, z in O])
    M, t = np.eye(2), k.astype(float)
    for rad in (12, 6, 3, 2, 2):
        q = co @ M.T + t
        D = np.linalg.norm(ca[:, None] - q[None], axis=2)
        j = D.argmin(1)
        g = D.min(1) < rad
        x, y = co[j[g]], ca[g]
        mx, my = x.mean(0), y.mean(0)
        u, s, vt = np.linalg.svd((y - my).T @ (x - mx))
        r = u @ np.diag([1, np.sign(np.linalg.det(u @ vt))]) @ vt
        sc = np.trace(np.diag(s)) / ((x - mx) ** 2).sum()
        M, t = sc * r, my - sc * r @ mx
        print(f"matched {g.sum()} of {len(A)} buildings within {rad} m; median gap {np.median(D.min(1)[g]):.2f} m; scale {sc:.4f}, turn {np.rad2deg(np.arctan2(r[1, 0], r[0, 0])):.2f} deg")
    e = za[g] - zo[j[g]]
    print("height difference, DeepMIMO minus OSM: 10/50/90%", np.percentile(e, [10, 50, 90]).round(1))
    json.dump(dict(dx=t[0], dy=t[1], scale=sc, turn_deg=float(np.rad2deg(np.arctan2(r[1, 0], r[0, 0]))), matched=int(g.sum()), of=len(A)), open(FIT, "w"), indent=1)
    ht = [(h, z) for h, z in buildings()]
    o2 = ras([(h, z) for h, z in ht])
    a = ras(A)
    w = win > 0
    print("building area: in both / in either", ((a > 0) & (o2 > 0))[w].sum() / ((a > 0) | (o2 > 0))[w].sum())
