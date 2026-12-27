"""Second scoring of the saved traces with plain loops (does not use data64.stop or run64.result), and the list methods at 4 beams per round."""
import math
import numpy as np
import data64 as D

CUT = {"net": .05, "rival": .02}
OLD = {**np.load("../G13/dev.npz"), **np.load("../G13/results.npz")}


def one(ok, p, cut, b, w):
    def score(u, r):
        q = min(max(float(p[u, r]), 1e-6), 1 - 1e-6)
        return math.log(q / (1 - q)) - cut * b * (r + 1)
    low = sorted(min([score(u, r) for r in range(ok.shape[1]) if not ok[u, r]] or [math.inf]) for u in range(19))[1]
    miss = reads = 0.
    for u in range(19, len(ok)):
        r = next((r for r in range(ok.shape[1]) if score(u, r) < low), None)
        miss += w[u - 19] * (r is not None and not ok[u, r])
        reads += w[u - 19] * (64 if r is None else (r + 1) * b)
    return miss, reads


def main():
    out = {}
    for g in ("A", "B", "E", "F", "H", "C1", "C2"):
        src = tuple(x for x in "ABE" if x != g)
        W = [D.measured(g, src, s)[1] for s in range(0, 100, 4)]
        for b in (1, 4):
            for m in ("net", "rival"):
                z = np.load(f"trace_{g}_{m}_{b}_25.npz")
                out[g, b, m] = np.array([[one(z[f"ok{s}"][r], z[f"p{s}"][r], CUT[m], b, w) for s, w in zip(range(0, 100, 4), W)] for r in range(len(z["ok0"]))])
    fast = {}
    import run64
    for (g, b, m), v in out.items():
        W = [D.measured(g, tuple(x for x in "ABE" if x != g), s)[1] for s in range(100)]
        full = run64.result(m, g, b, 25, [CUT[m]], W)[:, 0]
        fast[g, b, m] = full
        assert np.allclose(full[:, ::4, :2], v), (g, b, m)
    print("plain loops agree with run64.result on every 4th split, all sites")
    six = lambda b, m: np.stack([fast[g, b, m] for g in "ABEFH"] + [(fast["C1", b, m] + fast["C2", b, m]) / 2])
    n, r = six(1, "net")[..., 1], six(1, "rival")[:, 0, :, 1]
    d = 1 - n.mean((0, 2)) / r.mean()
    rng = np.random.default_rng(0)
    B = []
    for _ in range(4000):
        i = rng.integers(0, 6, 6)
        B.append(1 - n[i].mean() / r[i].mean())
    print("1 per round: saving by run", d.round(3), "mean", round(1 - n.mean() / r.mean(), 3), "sites redrawn 95%", np.percentile(B, [2.5, 97.5]).round(3))
    print("without B and H", round(1 - n[[0, 2, 3, 5]].mean() / r[[0, 2, 3, 5]].mean(), 3))
    lists = np.stack([OLD[f"{g}_6"][:, 0, 1] for g in "ABEFH"] + [(OLD["C1_6"][:, 0, 1] + OLD["C2_6"][:, 0, 1]) / 2])
    each = {g: OLD[f"{g}_6"][:, 0, 1] for g in ("A", "B", "E", "F", "H", "C1", "C2")}
    print("kernel readings whole numbers per split:", {g: bool(np.allclose(v, v.round())) for g, v in each.items()})
    up = {g: 4 * np.ceil(v / 4 - 1e-9) for g, v in each.items()}
    k4 = [up[g].mean() for g in "ABEFH"] + [(up["C1"].mean() + up["C2"].mean()) / 2]
    print("4 per round by site: net", six(4, "net")[..., 1].mean((1, 2)).round(1), "rival", six(4, "rival")[..., 1].mean((1, 2)).round(1), "kernel list, rounded up to 4", np.round(k4, 1))
    print("means: net", six(4, "net")[..., 1].mean().round(2), "rival", six(4, "rival")[..., 1].mean().round(2), "kernel rounded", round(np.mean(k4), 2), "kernel as is", lists.mean().round(2))


main()
