"""City-wise simulation development. Run python3 Paper2/G67/select_level.py."""
import csv
import gzip
import json
import sys
import time
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
P = H.parent
sys.path[1:1] = [str(P / d) for d in ("G66", "G33")]
import diagnose
import data64

CITIES = sorted(data64.DEVC)
LEVELS = (1, 1.5, 2, 2.5, 3, 4, 5, 10)
CONTROL = {"fixed2": (2, 2), "fixed5": (5, 5)}
LOOP = [("common", .075), ("split", .075), ("split_strict", .06)]


def archive():
    with np.load(P / "G37/trace_net4_sim.npz") as z:
        return [(z[f"ok{i}"], diagnose.scores(z[f"p{i}"])) for i in range(180)]


def fit(tasks):
    low = np.concatenate([np.where(ok, np.inf, s).min(2) for ok, s in tasks], 1)
    ordered = np.sort(low, axis=1)
    return {l: ordered[:, int(l/100 * (ordered.shape[1]+1))-1] for l in LEVELS}


def boundaries(cuts, pair):
    if pair == (0, 0):
        return np.full((3, 12), -np.inf)
    first, later = pair
    return np.column_stack([cuts[first]] + [cuts[later]] * 11)


def measure(tasks, limits):
    rows = []
    for ok, scores in tasks:
        miss, readings = diagnose.decisions(ok, scores, limits[:, None, :])
        rows.append(np.stack([miss.mean(1), readings.mean(1), (readings == 64).mean(1)], 1))
    return np.stack(rows)


class Selection:
    def __init__(self, train):
        self.tasks = train
        self.cuts = fit(train)
        self.cache = {}

    def stats(self, pair):
        if pair not in self.cache:
            self.cache[pair] = measure(self.tasks, boundaries(self.cuts, pair)).mean(1)
        return self.cache[pair]

    def legacy(self):
        for l in (10, 5, 2, 1):
            if self.stats((l, l))[:, 0].reshape(-1, 12).mean(1).max() <= .1:
                return l, l
        return 0, 0

    def choose(self, name, guard):
        pairs = [(l, l) for l in LEVELS]
        if name != "common":
            pairs = [(a, b) for a in LEVELS if a <= 2 for b in LEVELS if b >= a]
        feasible = [p for p in pairs if self.stats(p)[:, 0].max() <= guard]
        return min(feasible, key=lambda p: self.stats(p)[:, 1].mean(), default=(0, 0))


def record(writer, name, values):
    for i, draw in enumerate(values):
        for r, metrics in enumerate(draw):
            writer.writerow([name, CITIES[i//36], i//12 % 3, i%12, r, *metrics])


def describe(name, values, baseline):
    miss, reads, fallback = values.mean(1).T
    city = reads.reshape(5, -1).mean(1)
    wins = int((city < baseline - 1e-10).sum())
    saving = 1-city.mean()/baseline.mean()
    passed = bool(miss.max() <= .1 and saving > 0 and wins >= 4)
    print(f"{name}: mean {miss.mean():.3%}, worst draw {miss.max():.3%}, "
          f"over 10% {sum(miss>.1)}/{len(miss)}, individual runs over 10% "
          f"{(values[:,:,0]>.1).sum()}/{values.shape[0]*3}, readings {reads.mean():.4f}, "
          f"full scans {fallback.mean():.2%}, saving {saving:.2%}, cities cheaper {wins}/5")
    return passed


def main():
    start = time.monotonic()
    tasks = archive()
    full = Selection(tasks)
    checks = np.load(P / "G66/simulation.npz")
    assert full.legacy() == (5, 5)
    for i, l in enumerate(diagnose.LEVELS):
        np.testing.assert_allclose(full.cuts[l], checks["cuts"][i])
        np.testing.assert_allclose(full.stats((l,l))[:,0], checks["misses"][i].mean(2).ravel())
    folds = []
    for i in range(5):
        a, b = 36*i, 36*(i+1)
        folds.append((Selection(tasks[:a]+tasks[b:]), tasks[a:b]))
    print("SIMULATED development. Held-out cities:", CITIES)
    frozen = {}
    with gzip.open(H/"results.csv.gz", "wt") as file, (H/"picks.csv").open("w") as pick:
        writer = csv.writer(file)
        writer.writerow(["rule","city","tower","draw","run","miss","readings","fallback"])
        choices = csv.writer(pick, lineterminator="\n")
        choices.writerow(["rule","held_out","first","later"])
        for name, guard in [("fixed2",None),("fixed5",None),("legacy",None), *LOOP]:
            def select(model):
                if guard is not None:
                    return model.choose(name, guard)
                return model.legacy() if name == "legacy" else CONTROL[name]

            parts = []
            for city, (model, test) in zip(CITIES, folds):
                pair = select(model)
                choices.writerow([name, city, *pair])
                parts.append(measure(test, boundaries(model.cuts, pair)))
            values = np.concatenate(parts)
            record(writer, name, values)
            if name == "fixed2":
                baseline = values[:,:,1].mean(1).reshape(5,-1).mean(1)
            passed = describe(name, values, baseline)
            if guard is None or passed:
                pair = select(full)
                choices.writerow([name, "none", *pair])
                frozen[name] = dict(levels=pair, thresholds=boundaries(full.cuts, pair).tolist())
            if guard is not None and passed:
                print("Development PASS", name, "refit", pair)
                (H/"frozen.json").write_text(json.dumps(frozen, indent=2, allow_nan=False)+"\n")
                break
        else:
            print("Development FAIL")
    duration = time.monotonic()-start
    (H/"run.log").write_text(f"python3 Paper2/G67/select_level.py\n{duration:.3f} seconds\n")


if __name__ == "__main__":
    main()
