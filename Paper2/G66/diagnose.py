"""G66: diagnose stored decisions without importing the recording loaders."""
import csv
import gzip
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
P = HERE.parent
LEVELS = (10, 5, 2, 1)
TOWERS = ("A", "B", "E", "F", "H", "C1", "C2")
DRIVES = (37, 99, 37, 4, 194, 8, 6)


def scores(p):
    # G61 score_, four readings per round.
    p = np.clip(p.astype(float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p)) - .05 * 4 * np.arange(1, 13)


def decisions(ok, s, cutoff):
    crossed = s < cutoff
    first = crossed.argmax(-1)
    stopped = crossed.any(-1)
    good = np.take_along_axis(ok, first[..., None], -1)[..., 0]
    return stopped & ~good, np.where(stopped, 4 * (first + 1), 64)


def simulated():
    with np.load(P / "G37/trace_net4_sim.npz") as z:
        tasks = [(z[f"ok{i}"], scores(z[f"p{i}"])) for i in range(180)]
    low = np.concatenate([np.where(ok, np.inf, s).min(-1) for ok, s in tasks], axis=1)
    assert low.shape == (3, 21081)
    cuts = {}
    outcomes = []
    for level in LEVELS:
        rank = int((level / 100) * (low.shape[1] + 1))
        cuts[level] = np.sort(low, axis=1)[:, rank - 1]
        misses = [decisions(ok, s, cuts[level][:, None, None])[0].mean(1) for ok, s in tasks]
        outcomes.append(np.array(misses).reshape(15, 12, 3))
    return cuts, np.stack(outcomes)


def recorded(cuts, ref):
    rows = []
    with np.load(P / "G61/net.npz") as old, np.load(P / "G63/order_net.npz") as fixed:
        for i, (tower, drives) in enumerate(zip(TOWERS, DRIVES)):
            z = fixed if tower in ("C1", "C2") else old
            # Alternating first sweeps and renewal. Discard calibration users and padding.
            ok = z["ok_"+tower][::2, :, 19:]
            s = scores(z["p_"+tower][::2, :, 19:])
            n = z["n_"+tower][::2]
            assert (n > 0).all() and (n <= 10).all()
            weights = (np.arange(10) < n[:, None]) / n[:, None]

            def by_drive(values):
                weighted = (values * weights[:, None, :]).sum(2)
                return weighted.reshape(-1, drives, 3).mean((0, 2))

            plays = {}
            for j, level in enumerate(LEVELS, 1):
                miss, reads = decisions(ok, s, cuts[level][None, :, None, None])
                plays[level] = miss, reads
                np.testing.assert_allclose(
                    [by_drive(x).mean() for x in (miss, reads)],
                    ref[i, j, 0, :2], atol=1e-10, rtol=0)
            a, x = plays[5]
            b, y = plays[2]
            assert (x <= y).all() and np.all((a == b) | (x < y))
            values = [a, b, x, y, x < y, a & ~b, b & ~a,
                      a & ~b & (x == 4), b & ~a & (x == 4)]
            stats = np.column_stack([by_drive(v) for v in values])
            for j, row in enumerate(stats, 1):
                rows.append((tower, j, *row))
    return rows


def rebuild(ref):
    cuts, outcomes = simulated()
    rows = recorded(cuts, ref)
    with gzip.open(HERE / "results.csv.gz", "wt") as f:
        writer = csv.writer(f)
        writer.writerow(["tower", "drive", "miss5", "miss2", "reads5", "reads2",
                         "earlier5", "prevented", "introduced", "prevented_first", "introduced_first"])
        writer.writerows(rows)
    np.savez_compressed(HERE / "simulation.npz", misses=outcomes, cuts=np.stack(list(cuts.values())))


def six(x):
    return np.stack([*x[:5], x[5:].mean(0)])


def summarize(z):
    data = np.load(HERE / "simulation.npz")
    sim = data["misses"]
    means = sim.mean((2, 3))
    worst = means.max(1)
    np.testing.assert_allclose(100 * worst, [15.9, 8.5, 3.7, 2.0], atol=.05)
    chosen = max(l for l, m in zip(LEVELS, worst) if m <= .10)
    assert chosen == 5
    lines = ["SIMULATED development. Percent misses. 15 towers, 12 draws each, 3 checkpoints.",
             "level | mean | worst tower | margin to 10 (points) | draws >10 | worst draw | worst tower per checkpoint | cutoffs"]
    for i, level in enumerate(LEVELS):
        draws = sim[i].mean(2)
        runs = sim[i].mean(1).max(0)
        lines.append(f"{level}% | {100*means[i].mean():.2f} | {100*worst[i]:.2f} | {10-100*worst[i]:+.2f} | "
                     f"{(draws>.10).sum()}/180 | {100*draws.max():.2f} | {np.round(100*runs,2)} | {data['cuts'][i].round(4)}")
    lines += [f"Selected {chosen}%", "", "MEASURED, corrected six sites. Miss percentages.",
              "level | split | mean | worst | sites above 10 | sites 1 through 6 | mean readings"]
    for j, level in enumerate(LEVELS, 1):
        for split, v in [("mixed", z["net_mixed"][:,j]), ("order", z["net_order"][:,j,0])]:
            sites = six(v)
            m = 100*sites[:,0]
            lines.append(f"{level}% | {split} | {m.mean():.2f} | {m.max():.2f} | {(m>10).sum()} | {m.round(2)} | {sites[:,1].mean():.2f}")
    with gzip.open(HERE / "results.csv.gz", "rt") as f:
        raw = np.genfromtxt(f, delimiter=",", names=True, dtype=None, encoding="utf8")
    towers = []
    for i, tower in enumerate(TOWERS):
        v = raw[raw["tower"] == tower]
        np.testing.assert_array_equal(v["drive"], np.arange(1, DRIVES[i]+1))
        x = np.stack([v[k] for k in raw.dtype.names[2:]], axis=1)
        np.testing.assert_allclose(x[:,0]-x[:,1], x[:,5]-x[:,6], atol=1e-12)
        np.testing.assert_allclose(x.mean(0)[:4], z["net_order"][i,2:4,0,:2].T.ravel(), atol=1e-10)
        towers.append(x.mean(0))
    sites = six(np.stack(towers))
    lines += ["", "MEASURED, recorded order, moving from 5% to 2%. Fractions in percent of all requests.",
              "site | extra readings | continued | prevented | introduced | net points | net from first-round stops"]
    for i, v in enumerate([*sites, sites.mean(0)], 1):
        lines.append(f"{i if i<7 else 'mean'} | {v[3]-v[2]:.3f} | {100*v[4]:.2f} | {100*v[5]:.2f} | "
                     f"{100*v[6]:.2f} | {100*(v[0]-v[1]):.2f} | {100*(v[7]-v[8]):.2f}")
    lines += ["", "MEASURED, G62 scenario 41 only. Miss percentage / readings."]
    for tag, filename in [("main","main"), ("flip","flip")]:
        original = (P / f"G62/{filename}.txt").read_text()
        for j, level in [(2,5),(3,2)]:
            m,r = z[f"s41_{tag}_net"][j,:2]
            row = next(t for t in original.splitlines() if t.startswith(f"net copied {level}%") and "first sweeps" in t)
            assert f"misses {100*m:.1f} " in row and f"readings {r:.2f} " in row
            lines.append(f"{tag} {level}% {100*m:.2f} / {r:.2f}")
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    with np.load(P / "G63/table.npz") as reference:
        if "--rebuild" in sys.argv:
            rebuild(reference["net_order"])
        report = summarize(reference)
    output = HERE / "summary.txt"
    if "--verify" in sys.argv:
        if output.read_text() != report:
            raise SystemExit("G66 summary mismatch")
        print("G66 summary and stored controls verified")
    else:
        output.write_text(report)
        print(report, end="")
