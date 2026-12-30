"""Three CPU workers for the G65 comparison."""

import os

os.environ["OMP_NUM_THREADS"] = "1"
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from experiment import (
    H,
    M,
    Q,
    G,
    S,
    tasks,
    low,
    thresholds,
    save,
    evaluate,
)
import g39, g48, g35
import rest
import torch

torch.set_num_threads(1)
torch.backends.mps.is_available = lambda: False
assert rest.G is G and len(G.site("B")["r"]) == 3042


def ei(t, b):
    return g39.search(64, (t,), t["V"], t["dB"], 0.0, 48, b)


def ucb(t, b):
    pub, prior, h, m = g35.cached(64, lambda: g35.tools(64))
    z, ep, x = prior(t)
    d, f = pub.gp(h, z, ep, t["V"], t["dB"], 0.0, 48, b, x)
    return d, m.predict_proba(f.reshape(-1, f.shape[2]))[:, 1].reshape(d.shape)


def lists(g, arm):
    t = G.site(g)
    fixed_db = 10 * np.log10(rest.served(g))
    fixed_r = rest.Q.fixed(g)[1]
    h = rest.Q.C.SET[g if arm == "mixed" and g in M.M.DEV else "final 6"]["kernel"]
    data = {k: [] for k in ("list", "fixed", "one")}
    draws = 100 if arm == "mixed" or g != "H" else 30
    for j in range(draws):
        if arm == "mixed":
            c, a, e, w = M.M.split6(g, 1301, j)
        else:
            windows = list(rest.K.W.windows(g, j, 0))
            _, c, a, _ = windows[0]
            e = np.concatenate([x[3] for x in windows])
            lengths = np.array([len(x[3]) for x in windows])
            starts = np.cumsum(lengths) - lengths

        def stats(miss, reads, half):
            vals = np.column_stack((miss, reads, half)).astype(float)
            if arm == "mixed":
                return w @ vals
            return np.add.reduceat(vals, starts, axis=0) / lengths[:, None]

        path = np.array(rest.Q.path(g, c))
        q = np.r_[a, e]
        rank = G.ranking(G.kernel(h, rest.Q.C.dev(g), t, c, q), h["stride"])
        power = t["P"][q]
        for tol in (1.0, 0.5):
            bad = (fixed_db[path[:, None], a] < -tol) | (path[:, None] < 0)
            n = rest.Q.quant(np.where(bad, np.arange(1, 64)[:, None], 0).max(0) + 1)
            if n == 64:
                data["fixed"].append(
                    stats(np.zeros(len(e)), np.full(len(e), 64), np.zeros(len(e)))
                )
            else:
                k = path[n - 1]
                d = fixed_db[k, e]
                data["fixed"].append(stats(d < -tol, fixed_r[k, e], d < -0.5))
            for up, key in [(True, "list"), (False, "one")]:
                # Squaring the positive powers preserves ranks and halves the loss tolerance.
                miss, r = G.safe(power if tol == 1 else power**2, t["E"][q], rank, up)
                v = np.take_along_axis(power, rank, 1)
                best = rank[
                    np.arange(len(q))[:, None],
                    np.maximum.accumulate(
                        np.where(v == np.maximum.accumulate(v, 1), np.arange(64), 0), 1
                    ),
                ]
                served = t["E"][q[:, None], best] if up else best
                loss = -t["dB"][q[:, None], served]
                length = rest.Q.quant(
                    np.where(loss[:19] > tol, np.arange(1, 65), 0).max(1) + 1
                )
                d = loss[19:, min(length, 64) - 1]
                assert np.array_equal(miss, d > tol)
                data[key].append(stats(miss, r, d > 0.5))
    for key, vals in data.items():
        if arm == "order":
            by_drive = np.mean(
                np.array(vals).reshape(draws, 2, len(lengths), 3), 0
            ).transpose(1, 0, 2)
            save(key, g, arm, by_drive[:, :, None, :])
        else:
            save(key, g, arm, np.array(vals).reshape(-1, 2, 1, 3))


def job(args):
    name, g, arm = args
    if (H / f"{name}_{arm}_{g}.npy").exists():
        return
    if name == "list":
        return lists(g, arm)
    b = int(name[-1])
    player = {"ei": ei, "gp": ucb}.get(name[:-1]) or g48.beamcount()
    cut = 0.02 if name == "count1" else Q.CUT["gp"]
    limits = np.load(H / "ei4_sim_dev.npy") if name == "ei4" else [[], []]
    values = []
    for t, w in tasks(g, arm):
        d, p = player(t, b)
        values.append(evaluate(d, p, w, b, cut, limits))
    save(name, g, arm, values)


if __name__ == "__main__":
    save(
        "ei4",
        "dev",
        "sim",
        thresholds([low(*ei(t, 4), Q.CUT["gp"]) for t, _ in tasks("dev", "sim")]),
    )
    jobs = [
        (n, g, a)
        for n in ("ei4", "list", "gp4", "ei1", "gp1", "count1")
        for a in (("order", "mixed") if n in ("ei4", "list") else ("mixed",))
        for g in S
    ]
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(job, jobs))
