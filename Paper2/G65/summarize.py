"""Rebuild sensitivity tables from split and drive outcomes without private inputs."""

import csv, gzip, sys
from pathlib import Path
import numpy as np

H = Path(__file__).resolve().parent
sites = ("A", "B", "E", "F", "H", "C1", "C2")
g63 = np.load(H.parent / "G63/table.npz")
g64 = np.load(H.parent / "G64/table.npz")
methods = ["net4", "ei4", "list", "fixed", "one", "gp4", "net1", "count1", "ei1", "gp1"]
rules = ["local", "strict", "copy10", "copy5", "copy2", "copy1"]


def six(values):
    return np.array([*values[:5], np.mean(values[5:], 0)])


def export():
    target = H / "results.csv.gz"
    temp = target.with_suffix(".partial.gz")
    with gzip.open(temp, "wt") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "method",
                "arm",
                "tower",
                "draw_or_later_drive",
                "rule",
                "original_miss",
                "original_readings",
                "frozen_half_miss",
                "recal_half_miss",
                "recal_readings",
            ]
        )
        for i, k in enumerate(methods):
            for arm in ["mixed", "order"] if i < 4 else ["mixed"]:
                for g in sites:
                    x = np.load(H / f"{k}_{arm}_{g}.npy")
                    if arm == "order":
                        if k in methods[:2]:
                            x = x.reshape(4 if g == "H" else 10, -1, 2, 2, 6, 3).mean(0)
                        else:
                            x = x[:, None]
                    else:
                        x = x[:, None]
                    for j, draw in enumerate(x):
                        for u, armrows in enumerate(draw):
                            for r, (before, after) in enumerate(zip(*armrows)):
                                if r == 1 and arm == "mixed" or u and r:
                                    continue
                                writer.writerow(
                                    [
                                        k,
                                        "renewed" if u else arm,
                                        g,
                                        j,
                                        rules[r],
                                        *before,
                                        *after[:2],
                                    ]
                                )
    temp.replace(target)


def reference(k, arm, rule):
    if k in methods[:2]:
        key = "net" if k == "net4" else "gp"
        r = ["local", "copy10", "copy5", "copy2", "copy1", "strict"].index(rule)
        if arm == "mixed":
            return six(g63[key + "_mixed"][:, r, :2])
        return six(g63[key + "_order"][:, r, int(arm == "renewed"), :2])
    if arm == "order":
        return g63[("best list" if k == "list" else "fixed search") + "_roll0"]
    if k == "fixed":
        return np.load(H.parent / "G48/table.npz")["loss_fixed"][:, [3, 5]]
    if k in ("list", "one"):
        return g64["loss_list" if k == "list" else "loss_oneround"][:, [3, 5]]
    return g64[k + "_local"][:, :2]


def summary():
    groups = {}
    with gzip.open(H / "results.csv.gz", "rt") as f:
        reader = csv.reader(f)
        next(reader)
        for k, arm, g, j, r, *vals in reader:
            group = groups.setdefault((k, arm, r), {x: [] for x in sites})
            assert int(j) == len(group[g])
            group[g].append(list(map(float, vals)))
    lines = [
        "MEASURED exploratory. Six equal sites. Miss percentages, readings.",
        "Method arm rule | 1 dB mean/worst readings | frozen 0.5 mean/worst | recalibrated 0.5 mean/worst readings | recalibrated site misses",
    ]
    tables = {}
    for (k, arm, r), group in groups.items():
        expected = [100] * 7 if arm == "mixed" else [37, 99, 37, 4, 194, 8, 6]
        assert list(map(len, group.values())) == expected
        x = six([np.mean(rows, 0) for rows in group.values()])
        diff = abs(x[:, :2] - reference(k, arm, r))
        if not np.isfinite(x).all() or np.any(diff.max(0) > [0.003, 0.05]):
            raise ValueError((k, arm, r, diff))
        name = " ".join((k, arm, r))
        tables[name] = x

        def miss(i):
            return f"{100 * x[:, i].mean():.2f}/{100 * x[:, i].max():.2f}"

        lines.append(
            f"{name:23} | {miss(0)} {x[:, 1].mean():.2f} | {miss(2)} | {miss(3)} {x[:, 4].mean():.2f} | "
            + " ".join(f"{100 * m:.2f}" for m in x[:, 3])
        )
    for k in ("ei4", "list"):
        a, b = [tables[t + " mixed local"][:, 4] for t in ("net4", k)]
        ix = np.random.default_rng(0).integers(0, 6, (4000, 6))
        interval = np.percentile(100 * (1 - a[ix].mean(1) / b[ix].mean(1)), [2.5, 97.5])
        lines.append(
            f"0.5 network saving vs {k} {100 * (1 - a.mean() / b.mean()):.2f}% [{interval[0]:.2f}, {interval[1]:.2f}]"
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    if "--export" in sys.argv:
        export()
    report = summary()
    if "--verify" in sys.argv:
        if report != (H / "summary.txt").read_text():
            raise SystemExit("G65 summary differs")
        print("G65 summary and 1 dB controls matched")
    else:
        (H / "summary.txt").write_text(report)
        print(report)
