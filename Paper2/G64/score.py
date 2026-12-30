"""Equal-site G64 comparisons, retaining the original first five site rows."""

import csv
import gzip
import json
from replay import H, P, g37, g40, g48, g63, np

C = g63.C
S = g37.SITES
Q = g63.Q
lines = ["MEASURED exploratory. Old -> corrected. Site 6 and equal-site means."]
tables = {}
rows = []


def load(name):
    return np.load(P / (name + ".npz"))


def compare(key, old, new):
    assert old.shape == new.shape and np.isfinite(new).all()
    tables[key] = new
    tables[key + "_old"] = old

    def fmt(x):
        return " ".join(f"{v:.4f}" for v in x)

    lines.append(
        f"{key:26} C {fmt(old[-1])} -> {fmt(new[-1])} | mean {fmt(old.mean(0))} -> {fmt(new.mean(0))}"
    )


def replace(key, old, towers):
    new = old.copy()
    new[-1] = np.mean(towers, 0)
    compare(key, old, new)


lines.append(
    "Recorded order: miss fraction, readings, rounds, cost at 10 requests and 14 per round"
)
methods = ["variable", "common", "kernel", "net54", "ei84", "count"]
costs = {}
for i, key in enumerate(methods):
    old = load(
        ("G55/order" if i < 3 else ["G57/ordernet", "G57/ordergp", "G48/order"][i - 3])
    )
    for u in (0, 1):

        def drives(z):
            if i < 3:
                a = z[:, :, u, i].mean(0)
                return np.c_[a, np.ones(len(a))]
            return z[:, :, :, u * (2 if i == 5 else 1), :3].mean((0, 1))

        before = g48.six(np.array([drives(old[g]).mean(0) for g in S]))
        after = before.copy()
        towers = []
        for g in C:
            if i == 3:
                z = load("G64/ordernet")[g]
            elif i == 5:
                z = load("G64/rolling0_" + g)["count"]
            else:
                z = load("G64/ordered0_" + g)["tree" if i < 3 else "gp"]
            d = drives(z)
            towers.append(d.mean(0))
            rows.extend((key, u, g, j + 1, *v) for j, v in enumerate(d))
        after[-1] = np.mean(towers, 0)

        def cost(a):
            return np.c_[a, a[:, 1] + 14 * a[:, 2] + 6.4 * u]

        compare(key + str(u), cost(before), cost(after))
        costs[i, u] = cost(after)[:, 3].mean() - 6.4 * u
        lines.append(
            f"  worst miss {after[:, 0].max():.5f} sites <=10% {(after[:, 0] <= 0.1).sum()}"
        )
lines.append(f"Crossover requests {64 / (costs[4, 0] - costs[3, 1]):.4f}")
with gzip.open(H / "results.csv.gz", "wt") as f:
    w = csv.writer(f)
    w.writerow(
        ["method", "renew", "tower", "later_drive", "miss", "readings", "rounds"]
    )
    w.writerows(rows)
print(*lines, sep="\n", flush=True)

lines.append("Mixed drives: miss fraction, readings, rounds")
weights = {g: [g37.M.split6(g, 1301, j)[-1] for j in range(100)] for g in C}
for folder in ("G37", "G39", "G38", "G45"):
    table = load(folder + ("/table" if folder == "G37" else "/table64"))
    for k in table.files:
        if k in ("full", "new", "old") or (folder == "G39" and k.startswith("gp")):
            continue
        variant = folder in ("G38", "G45")
        b = 4 if variant else int(k[-1])
        name = "64_" + k if variant else k
        cut = (
            0.02
            if k == "count1"
            else Q.CUT["gp"]
            if k.startswith(("ei", "gp"))
            else 0.05
        )
        sim = {
            "net1": "G33/trace_sim_net_1_25",
            "count1": "G33/trace_sim_rival_1_25",
        }.get(k, folder + "/trace_" + name + "_sim")
        z = load(sim)
        old = table[k] if folder != "G39" else table[k].mean(2)[:, None]
        limits = []
        for r in range(old.shape[1]):
            low = []
            for j in range(len(z.files) // 2):
                shape = (old.shape[1], -1, 48 // b)
                ok, p = [z[f"{v}{j}"].reshape(shape)[r] for v in ("ok", "p")]
                low.extend(
                    np.where(
                        ok, np.inf, g37.logodds(p) - cut * b * np.arange(1, 1 + 48 // b)
                    ).min(1)
                )
            limits.append(Q.level(np.array(low), 0.1))
        towers = []
        for g in C:
            z = load("G64/trace_" + name + "_" + g)
            a = []
            for j, w in enumerate(weights[g]):
                ok, p = z[f"ok{j}"], z[f"p{j}"]
                a.append(
                    [
                        [np.asarray(v) @ w for v in g37.stop3(o, q, cut, b, l)]
                        for o, q, l in zip(ok, p, limits)
                    ]
                )
            towers.append(np.mean(a, 0))
        new = old.copy()
        new[-1] = np.mean(towers, 0)[:, [0, 2] if variant else [0, 1, 2]]
        tables[k + "_runs"] = new
        for j, label in enumerate(
            ["local", "copied"] if variant else ["local", "common", "copied"]
        ):
            compare(k + "_" + label, old[:, :, j].mean(1), new[:, :, j].mean(1))
        if k in ("net4", "ei4"):
            ref = load("G63/table")["net_mixed" if k == "net4" else "gp_mixed"][
                -2:, 0, :2
            ].mean(0)
            diff = abs(new[-1, :, 0, :2].mean(0) - ref)
            lines.append(f"G63 absolute difference {diff}")
            assert diff[0] < 0.003 and diff[1] < 0.05

g40.H = H
for k in ("net", "gp", "ei", "list"):
    old = load("G40/table_ei" if k == "ei" else "G40/table")[k]
    if k == "ei":
        old = old.mean(3)
    for i, n in enumerate(g40.NC):
        towers = []
        for g in C:
            if k == "list":
                v = load(f"G64/budget{n}_{g}")["list"][None]
            else:
                v = g40.sitejob((k, n, g))
            towers.append(v.mean(1))
        for cal, sl in [(19, slice(1)), (9, slice(1, None))]:
            replace(
                f"{k}_{n}_{cal}",
                old[i, :, :, sl].mean((1, 2)),
                [x[:, sl].mean((0, 1)) for x in towers],
            )

lines.append(
    "Loss: mean, weighted 95th percentile, miss contribution, miss fraction, fraction over 3, readings, rounds"
)
base = load("G48/table")
for k in g48.KEYS[:-1]:
    losses = []
    rates = []
    for g in C:
        z = load(f"G64/play_{k}_{g}")
        a = []
        r = []
        for j, w in enumerate(weights[g]):
            for v in z[str(j)].astype(float):
                d = v[0]
                ix = np.argsort(d)
                miss = d > 1 + 1e-9
                a.append(
                    [
                        w @ d,
                        d[ix[np.searchsorted(w[ix].cumsum(), 0.95)]],
                        w @ (d * miss),
                        w @ miss,
                        w @ (d > 3),
                        w @ v[1],
                        w @ v[2],
                    ]
                )
                r.append(g48.rates(v) @ w)
        losses.append(np.mean(a, 0))
        rates.append(np.mean(r, 0))
    replace("loss_" + k, base["loss_" + k], losses)
    if k + "_local" in tables:
        assert np.allclose(
            tables["loss_" + k][-1, [3, 5, 6]], tables[k + "_local"][-1], atol=1e-5
        ), k
    rate = base["rate_" + k].copy()
    rate[-1] = np.mean(rates, 0)
    tables["rate_" + k] = rate
lines.append(
    "Model rate change vs fixed (%), shares 5/20/50, round costs 0 then 14, doubled dB and 0 dB SNR"
)
for k in g48.KEYS[:-1]:
    for version, z in [("old", base), ("new", tables)]:
        v = 100 * (z["rate_" + k].mean(0) / base["rate_fixed"].mean(0) - 1)
        lines.append(f"{k} {version} {v[1, 0].T.flatten().round(2)}")
        lines.append(
            f"  range min {v.min((0, 1)).T.flatten().round(2)} max {v.max((0, 1)).T.flatten().round(2)}"
        )


def calibration(path):
    z = np.load(path)
    return tuple(
        np.stack([z[f"{k}{j}"][:, :19] for j in range(100)]) for k in ("ok", "p")
    )


lines.append("Mixed calibration users, copied 5%: miss fraction and readings")
for k in ["net4", "64_c23", "64_c3", "64_c8", "64_plain", "64_noattn", "64_nomatch"]:
    folder = "G37" if k == "net4" else "G45" if k.startswith("64_c") else "G38"
    prefix = P / folder / f"trace_{k}_sim.npz"
    lam = g63.X.levels(g63.X.curve(prefix, 3, 0.05), 3)[0][0.05]

    def mixed(root, g):
        ok, p = calibration(root / f"trace_{k}_{g}.npz")
        return Q.play(ok, Q.score_(p, 0.05), np.array(lam)[None, :, None, None]).mean(
            (0, 1, 2)
        )

    replace(
        k + "_5",
        g48.six(np.array([mixed(P / folder, g) for g in S])),
        [mixed(H, g) for g in C],
    )


def pooled(corrected):
    scores = {}
    for g in S:
        root = H if corrected and g in C else P / "G37"
        ok, p = calibration(root / f"trace_net4_{g}.npz")
        scores[g] = ok, Q.score_(p, 0.05)
    results = []
    for g in S:
        other = [
            np.where(o, np.inf, s).min(-1)
            for x, (o, s) in scores.items()
            if x not in (C if g in C else (g,))
        ]
        lam = np.array(
            [Q.level(np.concatenate(other)[:, r].ravel(), 0.1) for r in range(3)]
        )[None, :, None, None]
        mix = Q.play(*scores[g], lam).mean((0, 1, 2))
        z = load("G63/order_net" if corrected and g in C else "G61/net")
        w = np.arange(10)[None] < z["n_" + g][:, None]
        v = Q.play(z["ok_" + g][:, :, 19:], Q.score_(z["p_" + g], 0.05)[:, :, 19:], lam)
        ordered = (
            (v * (w / w.sum(1, keepdims=True))[:, None, :, None])
            .sum(2)
            .reshape(-1, 2, 3, 2)
            .mean((0, 2))
        )
        results.append(np.r_[mix, ordered.ravel()])
    return g48.six(np.array(results))


compare("pooled mixed first renewed", pooled(False), pooled(True))
ix = np.random.default_rng(0).integers(0, 6, (4000, 6))
for a, b in [
    ("net1", "count1"),
    ("net1", "ei1"),
    ("net4", "gp4"),
    ("net4", "net4_common"),
    ("c3", "c23"),
    ("c8", "c23"),
    ("c23one", "c23"),
    ("c23", "net4"),
    ("nomatch", "net4"),
    ("noattn", "net4"),
    ("plain", "net4"),
]:
    x = tables[a + "_local"][:, 1]
    y = tables[b if b.endswith("common") else b + "_local"][:, 1]
    ci = np.percentile(100 * (1 - x[ix].mean(1) / y[ix].mean(1)), [2.5, 97.5])
    lines.append(
        f"{a} saving vs {b} {100 * (1 - x.mean() / y.mean()):.2f}% {ci.round(2)} fewer at {(x < y).sum()}"
    )
np.savez_compressed(H / "table.npz", **tables)
(H / "summary.txt").write_text("\n".join(lines) + "\n")
