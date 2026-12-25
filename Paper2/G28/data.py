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


def stop(ok, s, n=19, a=.1, full=None):
    """ok, s: user x reads so far (1..T): is the best reading good, and the model's miss chance. Users 0..n-1 calibrate.
    Reads beyond T continue to all 256; full: whether that succeeds (always, without noise). Returns miss, readings of the other users and the threshold."""
    T = s.shape[1]
    r = np.minimum.accumulate(s, 1)
    last = np.where(ok, 0, np.arange(1, T + 1)).max(1)  # last failing count, 0 if none
    crit = np.where(last == 0, np.inf, r[np.arange(len(r)), np.maximum(last, 1) - 1])
    crit[last == T] = np.minimum(crit[last == T], r[last == T, -1])
    m = int(np.floor(a * (n + 1))) - 1  # calibration misses allowed
    lam = np.sort(crit[:n])[m]
    go = r[n:] < lam if np.isfinite(lam) else np.ones_like(r[n:], bool)
    k = np.where(go.any(1), go.argmax(1) + 1, 0)
    hit = ok[n:][np.arange(len(k)), np.maximum(k, 1) - 1]
    end = np.zeros(len(k), bool) if full is None else ~full[n:]
    return np.where(k > 0, ~hit, end), np.where(k > 0, k, K), lam
