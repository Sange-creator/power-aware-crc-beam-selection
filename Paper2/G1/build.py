"""SIMULATED DATA (DeepMIMO v4, 28 GHz). G1-a: build R256 beams and tower-centred map patches.

Everything is expressed in the ARRAY frame: x = boresight (array faces the centroid of served users), y = left.
Run with the Sionna venv (needs deepmimo, shapely):
  Sim/.venv/bin/python Paper2/G1/build.py [extra train city scenario names ...]
Outputs (gitignored, regenerable): Sim/out/deepmimo/<city>/g1_bs<i>_beams.npz
"""
import os
import sys
from pathlib import Path

import numpy as np
try:
    import shapely
except ImportError:  # feasibility.py only needs the constants
    shapely = None

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "Paper2/G0"))
from headroom import array_gain  # noqa: E402

CITIES = {"train": ["city_0_newyork_28", "city_4_phoenix_28", "city_2_chicago_28", "city_3_houston_28",
                    "city_5_philadelphia_28", "city_11_santaclara_28"],
          "val": ["city_9_sanfrancisco_28", "city_13_columbus_28"]}
K, N_ANT, SPAN = 256, 64, (-60.0, 60.0)
PATCH, RES = 128, 2.0
OUT = ROOT / "Sim/out/deepmimo"


def rot(yaw):
    c, s = np.cos(yaw), np.sin(yaw)
    return np.array([[c, -s], [s, c]])  # array frame -> world


def map_patch(scene, tx_xy, yaw):
    """Building height (m) on a PATCH x PATCH grid at RES m, centred on the tower, in the array frame."""
    r = (np.arange(PATCH) - PATCH / 2 + 0.5) * RES
    ax, ay = np.meshgrid(r, r, indexing="ij")  # [i: x boresight, j: y left]
    w = np.stack([ax.ravel(), ay.ravel()], 1) @ rot(yaw).T + tx_xy
    grid = np.zeros(PATCH * PATCH, np.float32)
    nb = 0
    half = PATCH * RES * 0.75
    for obj in scene.objects:
        if obj.label != "buildings":
            continue
        v = np.asarray(obj.vertices)
        if np.abs(v[:, :2] - tx_xy).min(0).max() > half:
            continue
        foot = shapely.convex_hull(shapely.multipoints(v[:, :2]))
        if foot.area < 1:
            continue
        inside = shapely.contains_xy(foot, w[:, 0], w[:, 1])
        if inside.any():
            grid[inside] = np.maximum(grid[inside], float(v[:, 2].max() - v[:, 2].min()))
            nb += 1
    return grid.reshape(PATCH, PATCH), nb


def main():
    os.chdir(ROOT / "data/deepmimo")
    import deepmimo as dm
    todo = {"train": sys.argv[1:]} if len(sys.argv) > 1 else CITIES  # extra train cities (G2 extension)
    for split, cities in todo.items():
        for city in cities:
            (OUT / city).mkdir(parents=True, exist_ok=True)
            macro = dm.load(city)
            for i, d in enumerate(macro):
                tx = np.asarray(d["tx_pos"])[0]
                p = np.asarray(d["power"], float)
                has = ~np.isnan(p).all(1)
                rx = np.asarray(d["rx_pos"])
                yaw = float(np.arctan2(*(rx[has, :2].mean(0) - tx[:2])[::-1]))
                rel_user = (np.arctan2(*(rx[:, :2] - tx[:2]).T[::-1]) - yaw + np.pi) % (2 * np.pi) - np.pi
                keep = has & (np.abs(rel_user) <= np.deg2rad(60))
                p = p[keep]
                ph = np.deg2rad(np.nan_to_num(np.asarray(d["phase"], float)[keep]))
                az = np.deg2rad(np.nan_to_num(np.asarray(d["aod_az"], float)[keep]))
                el = np.deg2rad(np.nan_to_num(np.asarray(d["aod_el"], float)[keep]))
                valid = ~np.isnan(p)
                amp = np.where(valid, np.sqrt(10 ** (np.nan_to_num(p, nan=-300) / 10)), 0) * np.exp(1j * ph)
                rel = (az - yaw + np.pi) % (2 * np.pi) - np.pi
                amp = np.where(np.abs(rel) <= np.pi / 2, amp, 0)
                u = np.sin(rel) * np.sin(el)
                b = np.sin(np.deg2rad(np.linspace(*SPAN, K)))
                P = np.empty((len(p), K), np.float32)
                for k in range(K):
                    P[:, k] = np.abs((amp * array_gain(b[k] - u, N_ANT)).sum(1)) ** 2
                xy = (rx[keep, :2] - tx[:2]) @ rot(yaw)  # world offset -> array frame
                grid, nb = map_patch(d.scene, tx[:2], yaw)
                np.savez_compressed(OUT / city / f"g1_bs{i}_beams.npz", power=P, xy=xy.astype(np.float32),
                                    los=np.asarray(d["los"])[keep], tx_height=float(tx[2]), map=grid, split=split)
                print(f"{split} {city} bs{i}: users {keep.sum()} (of {len(rx)}), buildings in patch {nb}, "
                      f"built-up {(grid > 0).mean():.0%}, user range {np.abs(xy).max(0).round(0)} m", flush=True)


if __name__ == "__main__":
    main()
