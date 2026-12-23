"""SIMULATED (DeepMIMO 3.5 GHz). Beams and +-256 m maps per sector (PROTOCOL.md). Sim/.venv/bin/python Paper2/G6/prep.py <scene> ..."""
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "G1"))
import build  # noqa: E402

CLOSED = ("amsterdam", "bangkok", "santiago", "athens", "chennai", "barcelona", "hong_kong", "seattle", "oklahoma", "boston", "city_16", "city_35")
os.chdir(build.ROOT / "data/deepmimo")
import deepmimo as dm  # noqa: E402

build.PATCH = 256
BEAM = np.sin(np.deg2rad(np.linspace(*build.SPAN, build.K)))


def cleaned(scene, tx):
    """Amendment 1: no outlines that are huge or contain the tower."""
    o = []
    for b in scene.objects:
        if b.label == "buildings":
            h = shapely.convex_hull(shapely.multipoints(np.asarray(b.vertices)[:, :2]))
            if h.area > 20000 or shapely.contains_xy(h, *tx[:2]):
                continue
        o.append(b)
    return SimpleNamespace(objects=o)


def sector(d, yaw, out, i):
    tx, rx = np.asarray(d["tx_pos"]).reshape(-1, 3)[0], np.asarray(d["rx_pos"])
    p = np.asarray(d["power"], float)
    rel = (np.arctan2(*(rx[:, :2] - tx[:2]).T[::-1]) - yaw + np.pi) % (2 * np.pi) - np.pi
    keep = ~np.isnan(p).all(1) & (np.abs(rel) <= np.deg2rad(60))
    if keep.sum() < 200:
        return print(out.name, i, "too few users", keep.sum(), flush=True)
    p = p[keep]
    ph, az, el = (np.deg2rad(np.nan_to_num(np.asarray(d[k], float)[keep])) for k in ("phase", "aod_az", "aod_el"))
    amp = np.where(np.isnan(p), 0, np.sqrt(10 ** (np.nan_to_num(p, nan=-300) / 10))) * np.exp(1j * ph)
    a = (az - yaw + np.pi) % (2 * np.pi) - np.pi
    amp = np.where(np.abs(a) <= np.pi / 2, amp, 0)
    u = np.sin(a) * np.sin(el)
    P = np.stack([np.abs((amp * build.array_gain(b - u, build.N_ANT)).sum(1)) ** 2 for b in BEAM], 1).astype(np.float32)
    g, nb = build.map_patch(cleaned(d.scene, tx), tx[:2], yaw)
    np.savez(out / f"g1_bs{i}_beams.npz", power=P, xy=((rx[keep, :2] - tx[:2]) @ build.rot(yaw)).astype(np.float32), los=np.asarray(d["los"])[keep], tx_height=float(tx[2]))
    np.save(out / f"g4_bs{i}_map.npy", g.astype(np.float32))
    print(out.name, i, "users", keep.sum(), "buildings", nb, flush=True)


for city in sys.argv[1:]:
    assert not any(x in city for x in CLOSED), city
    out = build.OUT / city
    out.mkdir(parents=True, exist_ok=True)
    m = dm.load(city)
    L = list(m) if type(m).__name__ == "MacroDataset" else [m]
    yaw = []
    for d in L:
        rx, has = np.asarray(d["rx_pos"]), ~np.isnan(np.asarray(d["power"], float)).all(1)
        yaw.append(float(np.arctan2(*(rx[has, :2].mean(0) - np.asarray(d["tx_pos"]).reshape(-1, 3)[0, :2])[::-1])))
    S = [(L[0], yaw[0] + k * 2 * np.pi / 3) for k in range(3)] if len(L) == 1 else list(zip(L, yaw))
    for i, (d, y) in enumerate(S):
        sector(d, y, out, i)
