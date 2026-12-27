"""PROTOCOL.md, addition. python3 ei40.py : GP-EI for every number of local sweeps, then marks against the best of three rivals"""
import json
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import g40

H, P2, NC, SITES = g40.H, g40.P2, g40.NC, g40.SITES
CUT = json.load(open(P2 / "G39/cut64.json"))


def play(a):
    nc, g = a
    sys.path[1:1] = [str(P2 / "G35"), str(P2 / "G39")]
    import ei
    import fit
    prior, (h, m) = fit.world(64)[0], pickle.load(open(P2 / "G39/ei64.pkl", "rb"))
    o = {}
    for j in range(100):
        t = g40.task(g, j, nc)[0]
        Z, ep, x = prior(t)
        ok, F = ei.gp(h, Z, ep, t["V"], t["dB"] >= -1, 0., 48, 4, x)
        o[f"ok{j}"], o[f"p{j}"] = ok[None], m.predict_proba(F.reshape(-1, F.shape[2]))[:, 1].reshape(ok.shape)[None].astype(np.float32)
    np.savez(H / f"trace_ei_{nc}_{g}.npz", **o)


def main():
    assert CUT == json.load(open(P2 / "G35/cut64.json"))["gp"]  # sitejob() uses that file for every rival
    six = lambda v: np.concatenate([v[:5], v[5:].mean(0, keepdims=True)])  # noqa: E731
    J = [(nc, g) for nc in NC for g in SITES]
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(play, J))
        R = list(ex.map(g40.sitejob, [("ei", *x) for x in J]))
    E = np.stack([six(np.stack(R[7 * i:7 * i + 7])) for i in range(4)])
    T = np.load(H / "table.npz")
    L, ix = ["MEASURED, exploratory. GP-EI, 4 per round, added to summary.txt. Readings (misses %)"], np.random.default_rng(0).integers(0, 6, (4000, 6))
    for n, sl in ((19, slice(0, 1)), (9, slice(1, 11))):
        for i, nc in enumerate(NC):
            v = E[i][:, :, :, sl]
            q, p = v.mean((1, 2, 3)), v[..., 0]
            e = p.mean((1, 3)).std(1) / 10
            b = {k: T[k][i][:, :, sl].mean((1, 2))[:, 1] for k in ("net", "gp", "list")} | dict(ei=q[:, 1])
            L.append(f"\n{nc} context + {n} calibration: GP-EI {q[:, 1].mean():.2f} ({100 * q[:, 0].mean():.1f}) sites {q[:, 1].round(1)} misses {(100 * q[:, 0]).round(1)} kept at {(q[:, 0] <= .1 + 2 * e).sum()} of 6; split-sites over 15% {(p > .15).mean():.2f}, over 20% {(p > .2).mean():.2f}")
            L.append("   means " + ", ".join(f"{k} {x.mean():.2f}" for k, x in b.items()))
            r = min(("gp", "ei", "list"), key=lambda k: b[k].mean())
            for k in dict.fromkeys((r, "ei")):
                L.append(f"   network against {k}{' (best rival)' if k == r else ''}: {1 - b['net'].mean() / b[k].mean():+.1%} {np.percentile(1 - b['net'][ix].mean(1) / b[k][ix].mean(1), [2.5, 97.5]).round(3)}, fewer at {(b['net'] < b[k]).sum()} of 6")
    np.savez(H / "table_ei.npz", ei=E)
    (H / "summary_ei.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
