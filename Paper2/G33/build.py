"""SIMULATED. Powers of 64 beams from 16 antennas (PROTOCOL.md), kept without a floor. Sim/.venv/bin/python build.py us | sn <city ...>
Writes Sim/out/g33/<city>_<tower>.npz (gitignored, regenerable)."""
import os
import sys
import time
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
sys.path[:0] = [str(H.parent / d) for d in ("G9", "G7", "G4")]
sys.path.append(str(H.parent / "G1"))
import importlib.util  # noqa: E402

sp = importlib.util.spec_from_file_location("build", H.parent / "G1/build.py")  # this file has the same name
B1 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(B1)
sys.modules["build"] = B1
B1.K, B1.N_ANT, B1.SPAN = 64, 16, (-45., 45.)
OUT = ROOT / "Sim/out/g33"
US = "newyork_0 losangeles_1 chicago_2 houston_3 phoenix_4 philadelphia_5 miami_6 sandiego_7 dallas_8 sanfrancisco_9 austin_10 santaclara_11 fortworth_12 columbus_13 charlotte_14 indianapolis_15 denver_18".split()


def save(name, i, P, xy, los, h):
    """At most 8 users per 10 m tile, as in G4."""
    a = np.abs(np.arctan2(xy[:, 1], xy[:, 0]))
    k = np.flatnonzero((P.max(1) > 0) & (a <= np.deg2rad(50)))
    tile = np.unique(np.floor(xy / 10).astype(int), axis=0, return_inverse=True)[1].ravel()
    p = np.random.default_rng(i).permutation(k)
    p = p[np.argsort(tile[p], kind="stable")]
    st = np.flatnonzero(np.r_[True, np.diff(tile[p]) > 0])
    u = p[np.arange(len(p)) - np.repeat(st, np.diff(np.r_[st, len(p)])) < 8]
    np.savez(OUT / f"{name}_{i}.npz", P=P[u].astype(np.float32), xy=xy[u].astype(np.float32), tile=tile[u], los=los[u], h=h)
    print(name, i, len(u), "users", flush=True)


def us():
    os.chdir(ROOT / "data/deepmimo")
    import deepmimo as dm
    import g7
    for c in US:
        n, j = c.split("_")
        if (OUT / f"{n}_2.npz").exists():
            continue
        for i, d in enumerate(dm.load(f"city_{j}_{n}_28")):
            tx, rx = np.asarray(d["tx_pos"]).reshape(-1, 3)[0], np.asarray(d["rx_pos"])
            p = np.asarray(d["power"], float)
            has = ~np.isnan(p).all(1)
            yaw = float(np.arctan2(*(rx[has, :2].mean(0) - tx[:2])[::-1]))
            xy = (rx[:, :2] - tx[:2]) @ B1.rot(yaw)
            k = has & (np.abs(np.arctan2(xy[:, 1], xy[:, 0])) <= np.deg2rad(50))
            g = lambda q: np.deg2rad(np.nan_to_num(np.asarray(d[q], float)[k]))  # noqa: E731
            amp = np.where(np.isnan(p[k]), 0, np.sqrt(10 ** (np.nan_to_num(p[k], nan=-300) / 10))) * np.exp(1j * g("phase"))
            save(n, i, g7.beams(amp, g("aod_az"), g("aod_el"), yaw), xy[k], np.asarray(d["los"])[k] == 1, float(tx[2]))


def sn(cities):
    import build9 as b
    import g7
    import shapely
    for c in cities:
        if (OUT / f"g9_{c}_2.npz").exists() or b.C.TILES[c]["use"] != "train":
            continue
        B, z, T = b.plan(c)
        for i, o in enumerate(T):
            t = time.time()
            near = [(p, h) for (p, _), h in zip(B, z) if p.distance(shapely.Point(*o["tx"][:2])) < 300]
            q = (o["users"] - o["tx"][:2]) @ B1.rot(o["yaw"])
            k = np.abs(np.arctan2(q[:, 1], q[:, 0])) <= np.deg2rad(50)
            P, _, los = g7.trace(g7.scene_of(near, OUT / f"scene/{c}{i}"), o["tx"], o["users"][k], o["yaw"], log=False)
            save(f"g9_{c}", i, P, q[k], los, b.HT)
            print(round(time.time() - t), "s", flush=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    us() if sys.argv[1] == "us" else sn(sys.argv[2:])
