"""Verify the draft 14 main table and additional claims with tracked site arrays."""

from pathlib import Path
import numpy as np

H = Path(__file__).resolve().parent
P = H.parent
z = np.load(P / "G63/table.npz")
g64 = np.load(P / "G64/table.npz")


def six(v):
    return np.array([*v[:5], v[5:].mean(0)])


def cells(a):
    if a is None:
        return ["--", "--"]
    return [
        f"{100 * a[:, 0].mean():.1f} ({100 * a[:, 0].max():.1f})",
        f"{a[:, 1].mean():.1f}",
    ]


def check_table():
    rows = {}
    for method, label in [("net", "Network"), ("gp", "GP-EI")]:
        mixed = six(z[method + "_mixed"])
        order = six(z[method + "_order"])
        for i, rule in enumerate(
            [
                "local",
                "copied, 10%",
                "copied, 5%",
                "copied, 2%",
                "copied, 1%",
                "local, strict",
            ]
        ):
            if method == "net" and i == 4:
                continue
            rows[label, rule] = cells(mixed[:, i] if i < 5 else None) + cells(
                order[:, i, 0]
            )
        rows[label, "local, renewed"] = cells(None) + cells(order[:, 0, 1])
    rows["Best list", "local"] = cells(z["lists"][1, :, 0]) + cells(
        z["best list_roll0"]
    )
    rows["Fixed search", "local"] = cells(
        np.load(P / "G48/table.npz")["loss_fixed"][:, [3, 5]]
    ) + cells(z["fixed search_roll0"])
    path = P.parent / "paper/unseen/tab_main.tex"
    for line in path.read_text().splitlines():
        if line.startswith(("Network &", "GP-EI &", "Best list &", "Fixed search &")):
            method, rule, *values = line.rstrip(" \\").replace(r"\%", "%").split(" & ")
            expected = rows.pop((method, rule))
            if values != expected:
                raise ValueError((method, rule, values, expected))
    if rows:
        raise ValueError(rows)


def check_claims():
    for key, expected in [
        ("s41_main_net", [12, 18.8, 11.8, 3.9]),
        ("s41_flip_net", [6.7, 7.6, 3.7, 1.4]),
    ]:
        np.testing.assert_allclose(z[key][:4, 0] * 100, expected, atol=0.05)
    net = z["cost_network, batches for 14"][:, 0]
    other = z["cost_tuned list"][:, 0]
    np.testing.assert_allclose(
        [net.mean(), other.mean(), (net > other).sum()], [22.4, 21.0, 5], atol=0.05
    )
    for key, ref in [
        ("net4", six(z["net_mixed"])[:, 0]),
        ("ei4", six(z["gp_mixed"])[:, 0]),
        ("list", z["lists"][1, :, 0]),
    ]:
        np.testing.assert_allclose(
            g64["loss_" + key][:, [3, 5]], ref[:, :2], atol=0.0001
        )
    for k in ("net4", "ei4"):
        np.testing.assert_allclose(
            g64[k + "_local"][:, :2], g64[k[:-1] + "_25_19"][:, :2], atol=1e-5
        )
    grid = np.load(P / "G64/rate_grid.npz")
    for k in grid.files:
        if k not in ("fixed", "full"):
            np.testing.assert_allclose(grid[k][..., [0, 2]], g64["rate_"+k], atol=1e-9)
    best = np.maximum.reduce([grid[k].mean(0) for k in grid.files if k != "net4"])
    wins = (grid["net4"].mean(0) > best).sum(axis=(0, 1, 2))
    np.testing.assert_array_equal(wins, [0, 9, 10, 0])
    costs = g64["ei840"][:,3].mean() - (g64["net541"][:,3].mean()-6.4)
    np.testing.assert_equal(np.ceil(64/costs), 13)
    print("Verified main table, Scenario 41 summaries, round costs and G64 controls.")


if __name__ == "__main__":
    check_table()
    check_claims()
