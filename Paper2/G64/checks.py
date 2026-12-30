"""Recompute modeled rates and round frequencies from individual plays."""

from replay import H, P, np, g48, g63

z = np.load(H / "table.npz")
base = np.load(P / "G48/table.npz")
lines = []
W = g48.weights()
rates = {}
g48.RHO = (0, 7, 14, 28)
for k in g48.KEYS:
    towers = []
    for g in g48.SITES:
        root = H if g in g63.C and k != "fixed" else P / "G48"
        plays = np.load(root / f"play_{k}_{g}.npz")
        values = []
        for j, w in enumerate(W[g]):
            for v in plays[str(j)].astype(float):
                values.append(
                    np.r_[
                        w @ (v[2] == 1),
                        w @ (v[2] == 2),
                        w @ (v[2] > 2),
                        (g48.rates(v) @ w).ravel(),
                    ]
                )
        towers.append(np.mean(values, 0))
    sites = g48.six(np.array(towers))
    lines.append(f"{k} round shares 1, 2, later {sites[:, :3].mean(0).round(5)}")
    rates[k] = sites[:, 3:].reshape(6, 2, 2, 3, 4)
    ref = base if k == "fixed" else z
    np.testing.assert_allclose(rates[k][..., [0, 2]], ref["rate_" + k], atol=1e-9)
rates["full"] = np.tile(
    np.maximum(1 - np.array(g48.SHARE)[:, None] * (64 + np.array(g48.RHO)) / 64, 0)
    * np.log2(1 + np.array(g48.SNR))[None, :, None, None],
    (6, 2, 1, 1, 1),
)
np.savez_compressed(H / "rate_grid.npz", **rates)
for r, cost in enumerate(g48.RHO):
    best = np.maximum.reduce(
        [a.mean(0)[..., r] for k, a in rates.items() if k != "net4"]
    )
    diff = 100 * (rates["net4"].mean(0)[..., r] / best - 1)
    lines.append(
        f"Round cost {cost}: network leads {(diff > 0).sum()}/12, range {diff.min():.3f} to {diff.max():.3f}%"
    )
for n in (3, 6, 12, 25):
    for cal in (19, 9):
        for suffix in ("_old", ""):
            a = {
                k: z[f"{k}_{n}_{cal}{suffix}"][:, 1].mean()
                for k in ("net", "gp", "ei", "list")
            }
            lines.append(
                f"{n}+{cal} {suffix or 'corrected'} "
                + ", ".join(f"{k} {a[k]:.3f}" for k in sorted(a, key=a.get))
            )
for k in ("variable", "common", "kernel", "net54", "ei84", "count"):
    for u in (0, 1):
        v = z[k + str(u)]
        lines.append(
            f"{k} renew {u} within 12% {(v[:, 0] <= 0.12).sum()} sites, joint pass {v[:, 0].max() <= 0.1 and v[:, 3].mean() < 20.86}"
        )
for k in ("pooled mixed first renewed", "net4_5", "64_c23_5", "64_c3_5", "64_plain_5"):
    lines.append(f"{k} worst {z[k][:, ::2].max(0).round(5)}")
ix = np.random.default_rng(0).integers(0, 6, (4000, 6))
for version, t in [("original", base), ("corrected", z)]:
    ratio = t["rate_net4"][ix].mean(1)[..., 0] / t["rate_list"][ix].mean(1)[..., 0] - 1
    lo, hi = np.percentile(ratio, [2.5, 97.5], axis=0)
    lines.append(
        f"{version} free rounds vs list: intervals below zero {(hi < 0).sum()}, above {(lo > 0).sum()}"
    )
    for name in ("net4", "ei4"):
        rounds = []
        for g in g48.SITES:
            root = H if version == "corrected" and g in g63.C else P / "G48"
            p = np.load(root / f"play_{name}_{g}.npz")
            rounds.append(
                np.mean(
                    [
                        [(v[2] == 1) @ w, (v[2] == 2) @ w, (v[2] > 2) @ w]
                        for j, w in enumerate(W[g])
                        for v in p[str(j)]
                    ],
                    0,
                )
            )
        lines.append(
            f"{version} {name} round fractions {g48.six(np.array(rounds)).mean(0).round(5)}"
        )
for k in ("net", "gp", "ei", "list"):
    np.testing.assert_allclose(
        z[k + "_25_19"][:, :2],
        z[k + "4_local"][:, :2] if k != "list" else z["loss_list"][:, [3, 5]],
        atol=1e-5,
    )
(H / "checks.txt").write_text("\n".join(lines) + "\n")
