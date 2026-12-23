"""SIMULATED (DeepMIMO). Larger tower-centred height maps (+-256 m, 2 m cells) for the 17 train/val cities. The +-128 m maps of G1 miss 18% of users.
Run: Sim/.venv/bin/python Paper2/G4/build_maps.py <city> ..."""
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "G1"))
import build  # noqa: E402

LOCKED = ("city_16", "city_17", "city_19", "boston")
os.chdir(build.ROOT / "data/deepmimo")
import deepmimo as dm  # noqa: E402

for city in sys.argv[1:]:
    assert not any(x in city for x in LOCKED), city
    for i, d in enumerate(dm.load(city)):
        old = np.load(build.OUT / city / f"g1_bs{i}_beams.npz")
        tx, rx = np.asarray(d["tx_pos"])[0], np.asarray(d["rx_pos"])
        has = ~np.isnan(np.asarray(d["power"], float)).all(1)
        yaw = float(np.arctan2(*(rx[has, :2].mean(0) - tx[:2])[::-1]))
        build.PATCH = 256
        g, nb = build.map_patch(d.scene, tx[:2], yaw)
        assert np.allclose(g[64:192, 64:192], old["map"]), "orientation or position changed"
        np.save(build.OUT / city / f"g4_bs{i}_map.npy", g.astype(np.float32))
        print(city, i, nb, flush=True)
