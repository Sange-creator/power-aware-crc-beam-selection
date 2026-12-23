"""SIMULATED (DeepMIMO, 28 GHz). Why did the G1 map model fail? Data checks on TRAIN towers only.
1 map orientation (does map-based visibility match the ray tracer's LoS flag?), 2 map extent, 3 pointing at the user, 4 coverage."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Sim/out/deepmimo"
K, RES, PATCH = 256, 2.0, 128
BEAM = np.sin(np.deg2rad(np.linspace(-60, 60, K)))
VAL = ("city_9_", "city_13_")


def height(m, x, y):
    i, j = np.floor(x / RES + PATCH / 2).astype(int), np.floor(y / RES + PATCH / 2).astype(int)
    ok = (i >= 0) & (i < PATCH) & (j >= 0) & (j < PATCH)
    return np.where(ok, m[np.clip(i, 0, PATCH - 1), np.clip(j, 0, PATCH - 1)], 0)


def visible(m, xy, h, flip=1, hu=1.5, n=64):
    f = (np.arange(n) + .5) / n
    z = h + (hu - h) * f
    return (height(m, xy[:, :1] * f, flip * xy[:, 1:] * f) < z).all(1)


def one(f):
    z = np.load(f)
    P, xy, los, h, m = z["power"], z["xy"], z["los"] == 1, float(z["tx_height"]), z["map"]
    pk = P.max(1)
    cov = pk > np.median(pk) * 10 ** -2.5
    r = np.hypot(*xy.T)
    ins = (np.abs(xy) < PATCH * RES / 2).all(1)
    u = xy[:, 1] / np.sqrt(r ** 2 + (h - 1.5) ** 2)
    g = np.abs(BEAM[None] - u[:, None]).argmin(1)
    e = np.abs(g - P.argmax(1)) * 120 / (K - 1)
    v, vf = visible(m, xy, h), visible(m, xy, h, -1)
    a = lambda q: f"{np.median(q):.1f}/{np.percentile(q, 90):.0f}" if len(q) else "-"  # noqa: E731
    return (f"{f.parent.name[5:-3]:16s} {f.name[3:6]} n {len(P):6d} h {h:4.1f} LoS {los.mean():.2f} covered {cov.mean():.2f} inside map {ins.mean():.2f} range p90 {np.percentile(r, 90):4.0f} m"
            f" | visible=LoS {(v == los)[ins].mean():.2f} flipped {(vf == los)[ins].mean():.2f} | point-at-user error deg LoS {a(e[los & cov])} NLoS {a(e[~los & cov])}",
            [los.mean(), cov.mean(), ins.mean(), (v == los)[ins].mean(), (vf == los)[ins].mean(), np.median(e[los & cov]) if (los & cov).any() else np.nan, np.median(e[~los & cov])])


if __name__ == "__main__":
    F = [f for f in sorted(OUT.glob("*/g1_bs*_beams.npz")) if not any(v in str(f) for v in VAL)]
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(one, F))
    L = [r[0] for r in R] + ["mean: LoS %.2f covered %.2f inside map %.2f visible=LoS %.2f flipped %.2f error LoS %.1f NLoS %.1f" % tuple(np.nanmean([r[1] for r in R], 0))]
    Path(__file__).with_name("diagnose.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))
