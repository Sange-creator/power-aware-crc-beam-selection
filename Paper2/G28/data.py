"""SIMULATED. Towers, splits and per-user calibrated stopping (PROTOCOL.md)."""
import sys
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent / d) for d in ("G11", "G10", "G9", "G8", "G4")]
import feats  # noqa: E402
import g9  # noqa: E402
import g10  # noqa: E402,F401

K = 256
DEV_CITIES = ("g9_nairobi", "g9_prague", "g9_dhaka", "sanfrancisco", "columbus")
US = tuple(c for c in feats.CITIES if not c.startswith("g") and c not in ("S", "D", "DO"))
SN = tuple(g9.of("train"))
TEST = {"Pokhara": tuple(f"g10_pokhara_{a}" for a in (4, 5, 8)), "Biratnagar": ("g9_biratnagar",), "Bharatpur": ("g18_bharatpur",), "Butwal": ("g18_butwal",)}
MIN = 200


def path(c, i, kind):
    return feats.OUT / feats.CITIES.get(c, c) / f"g4_bs{i}{kind}.npz"


def towers(cities):
    return [(c, i) for c in cities for i in range(3) if path(c, i, "").exists() and len(np.load(path(c, i, ""))["r"]) >= MIN]


def load(c, i, kind="", maps=False):
    z = np.load(path(c, i, kind))
    t = {k: z[k] for k in ("P", "xy", "tile", "los", "vis", "r", "ul") + (("F",) if maps else ())}
    t["dB"] = (10 * np.log10(t["P"] / t["P"].max(1, keepdims=True))).astype(np.float32)
    t["pk"] = (10 * np.log10(t["P"].max(1) / t["P"].min())).astype(np.float32)  # best power over the noise floor
    t["name"] = (c, i)
    return t


def splits(t, seed, n, nt=300):
    """One user per 10 m tile: 25 local sweeps, 19 calibration, up to nt test (same draw as s1.splits)."""
    o = []
    for s in range(n):
        g = np.random.default_rng([seed, s])
        p = g.permutation(len(t["tile"]))
        f = g.permutation(np.unique(t["tile"][p], return_index=True)[1])
        o.append((p[f[:25]], p[f[25:44]], p[f[44:44 + nt]]))
    return o


def require_noiseless(sigma):
    """Prevent a legacy rank from being advertised for single-beam noisy runs."""
    if sigma != 0:
        raise ValueError("Legacy G28 scoring cannot certify a noisy selected beam. "
                         "Run matched_rollouts.py and ../../Week20/replay.py instead.")


if __package__:
    from .historical_score import stop as _single_scan
else:
    from historical_score import stop as _single_scan


def stop(ok, s, n=19, a=.1, full=None):
    """Noiseless single-scan interface only. For noisy runs use safe_stop.py."""
    if full is not None and not np.all(full):
        raise ValueError("Single-scan fallback can fail. Use safe_stop with trusted calibration data.")
    return _single_scan(ok, s, n=n, a=a, full=full)
