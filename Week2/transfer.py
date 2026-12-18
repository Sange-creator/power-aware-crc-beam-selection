"""Train a GPS beam predictor on scenario 1, repair it at new sites with few sweeps.

Rules are in PROTOCOL.md. Run: python3 transfer.py
"""
import copy
from pathlib import Path

import numpy as np
import pandas as pd
import torch

torch.set_num_threads(1)
ROOT = Path(__file__).resolve().parent.parent / "Week1/data/Gathered_data_DEV"
OUT = Path(__file__).resolve().parent
B = np.arange(64)
K = 8
SOURCE, SAME_SITE, TARGETS = 1, 2, (3, 4, 7)
ANGLES = np.arange(0, 360, 5)


def load(i):
    def get(key):
        return np.load(next(ROOT.glob(f"scenario{i}_{key}_1-*.npy")))

    power = get("unit1_pwr_60ghz")
    seq = get("seq_index").ravel()
    pos = get("unit2_loc_cal" if i in (3, 4) else "unit2_loc")[:, :2]
    bs = get("unit1_loc")[0][:2]
    xy = (pos - bs) * [111320, 111320 * np.cos(np.deg2rad(bs[0]))]  # north, east
    return xy, power, seq


def features(xy, mode, ref):
    """ref = unlabelled route positions of the site, used only by min-max."""
    if mode == "metres":
        return xy / 30.0
    lo, hi = ref.min(0), ref.max(0)
    return (xy - lo) / (hi - lo) * 2 - 1


def net():
    nn = torch.nn
    return nn.Sequential(nn.Linear(2, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 64))


def train(model, x, y, steps, lr, last_only=False, batch=128):
    params = model[-1].parameters() if last_only else model.parameters()
    opt = torch.optim.Adam(params, lr=lr)
    x, y = torch.tensor(x, dtype=torch.float32), torch.tensor(y, dtype=torch.float32)
    for _ in range(steps):
        idx = torch.randint(len(x), (min(batch, len(x)),))
        opt.zero_grad()
        torch.nn.functional.binary_cross_entropy_with_logits(model(x[idx]), y[idx]).backward()
        opt.step()
    return model


def predict(model, x):
    with torch.no_grad():
        return model(torch.tensor(x, dtype=torch.float32)).numpy()


def top(scores):
    return np.argsort(-scores, axis=1, kind="stable")[:, :K]


def around(centre):
    return np.argsort(np.abs(B - centre[:, None]), axis=1, kind="stable")[:, :K]


def db_loss(power, ids):
    return 10 * np.log10(power.max(1) / np.take_along_axis(power, ids, 1).max(1))


def pilot_score(power, ids):
    """Loss of the list, with the loss of its first beam as a tie-breaker."""
    return db_loss(power, ids) + 1e-3 * db_loss(power, ids[:, :1])


# ---------- index repairs: work on the source model's peak beam ----------
def two_centres(err):
    m = err.mean()
    for _ in range(10):
        low, high = err[err <= m], err[err > m]
        if not len(low) * len(high):
            return m, m
        m = (low.mean() + high.mean()) / 2
    return low.mean(), high.mean()


def repair(name, peak_p, z_p, best_p, peak_q, z_q):
    err = best_p - peak_p
    if name == "shift":
        return around(peak_q + np.median(err))
    if name == "affine":
        a = np.column_stack([peak_p, np.ones_like(peak_p)])
        slope, off = np.linalg.lstsq(a, best_p, rcond=None)[0]
        return around(slope * peak_q + off)
    if name == "linear":
        a = np.column_stack([z_p, np.ones_like(z_p)])
        slope, off = np.linalg.lstsq(a, err, rcond=None)[0]
        return around(peak_q + off + slope * z_q)
    if name == "split":
        low, high = two_centres(err)
        delta = B - peak_q[:, None]
        dist = np.minimum(abs(delta - low), abs(delta - high))
        return np.argsort(dist, axis=1, kind="stable")[:, :K]
    raise ValueError(name)


def lookup(xy_p, power_p, xy_q):
    d = np.linalg.norm(xy_q[:, None] - xy_p[None], axis=2)
    norm = power_p / power_p.max(1, keepdims=True)
    return top((1 / (1 + d**2)) @ norm)


def turned(model, x):
    """Source scores for every rotation and mirroring of the input position."""
    out = []
    for mirror in (1, -1):
        for a in np.deg2rad(ANGLES):
            rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
            out.append(top(predict(model, (x * [1, mirror]) @ rot.T)))
    return out


# ---------- source training and source-only setting choice ----------
def fit_sources(seed):
    xy, power, seq = load(SOURCE)
    y = power / power.max(1, keepdims=True)
    ids = np.random.default_rng(seed).permutation(np.unique(seq))
    val = np.isin(seq, ids[: len(ids) // 5])
    models, chosen = {}, {}
    for mode in ("metres", "minmax"):
        x = features(xy, mode, xy)
        torch.manual_seed(seed)
        model, best = net(), (np.inf, None, 0)
        for block in range(1, 31):
            train(model, x[~val], y[~val], 100, 3e-3)
            score = db_loss(power[val], top(predict(model, x[val]))).mean()
            if score < best[0]:
                best = (score, copy.deepcopy(model), block * 100)
        models[mode] = best[1]
        chosen[mode] = {"source_val_db": best[0], "steps": best[2]}
    return models, chosen


def choose_adapt_settings(models):
    """Pick steps and learning rate with 25 pilots on scenario 2 (same base station)."""
    xy, power, _ = load(SAME_SITE)
    y = power / power.max(1, keepdims=True)
    idx = np.random.default_rng(0).permutation(len(xy))
    pilot, test = idx[:25], idx[25:]
    out = {}
    for mode, model in models.items():
        x = features(xy, mode, load(SOURCE)[0] if mode == "metres" else xy)
        for kind in ("last", "full", "scratch"):
            scores = {}
            for steps in (50, 200, 600):
                for lr in (1e-3, 1e-2):
                    torch.manual_seed(0)
                    m = net() if kind == "scratch" else copy.deepcopy(model)
                    train(m, x[pilot], y[pilot], steps, lr, last_only=kind == "last")
                    scores[steps, lr] = db_loss(power[test], top(predict(m, x[test]))).mean()
            out[mode, kind] = min(scores, key=scores.get)
    return out


# ---------- target evaluation ----------
def choose_pilots(policy, z, n, rng):
    if policy == "random":
        return rng.permutation(len(z))[:n]
    used = []
    for v in np.linspace(z.min(), z.max(), n):
        d = np.abs(z - v)
        d[used] = np.inf
        used.append(int(d.argmin()))
    return np.array(used)


CHEAP = ("shift", "affine", "linear", "split")


def evaluate(site, seed, models, settings):
    xy, power, seq = load(site)
    norm = power / power.max(1, keepdims=True)
    rows, picks = [], []
    rng = np.random.default_rng(seed)
    for fold, test_seq in enumerate(np.array_split(np.unique(seq), 5)):
        test = np.isin(seq, test_seq)
        a, b, pa, pb = xy[~test], xy[test], power[~test], power[test]
        axis = np.linalg.svd(a - a.mean(0), full_matrices=False)[2][0]
        za, zb = (a - a.mean(0)) @ axis, (b - a.mean(0)) @ axis
        scale = za.std()
        za, zb = za / scale, zb / scale
        for mode, model in models.items():
            xa, xb = features(a, mode, a), features(b, mode, a)
            peak_a, peak_b = predict(model, xa).argmax(1), predict(model, xb).argmax(1)
            list_a, list_b = top(predict(model, xa)), top(predict(model, xb))
            turn_a, turn_b = turned(model, xa), turned(model, xb)
            table = np.stack([pilot_score(pa, ids) for ids in turn_a], 1)
            for policy in ("uniform", "random"):
                for n in (10, 25):
                    p = choose_pilots(policy, za, n, rng)
                    best_p = pa[p].argmax(1).astype(float)
                    lists = {
                        "frozen": list_b,
                        "frozen_contig": around(peak_b.astype(float)),
                        "rotate": turn_b[table[p].mean(0).argmin()],
                        "lookup": lookup(a[p], pa[p], b),
                        "no_gps": np.tile(top(norm[~test][p].mean(0, keepdims=True)), (len(b), 1)),
                        "all_pool_lookup": lookup(a, pa, b),
                    }
                    for name in CHEAP:
                        lists[name] = repair(name, peak_a[p], za[p], best_p, peak_b, zb)
                    y = norm[~test]
                    for kind in ("last", "full", "scratch"):
                        steps, lr = settings[mode, kind]
                        torch.manual_seed(1000 * seed + fold)
                        m = net() if kind == "scratch" else copy.deepcopy(model)
                        train(m, xa[p], y[p], steps, lr, last_only=kind == "last")
                        lists["ft_" + kind if kind != "scratch" else kind] = top(predict(m, xb))

                    # Selector: leave one pilot out, compare the non-neural repairs.
                    loo = {k: [] for k in ("frozen", "rotate", "lookup", *CHEAP)}
                    for j in range(n):
                        keep, one = p[np.arange(n) != j], p[j : j + 1]
                        held = pa[one]
                        loo["frozen"].append(pilot_score(held, list_a[one])[0])
                        angle = table[keep].mean(0).argmin()
                        loo["rotate"].append(table[one[0], angle])
                        loo["lookup"].append(pilot_score(held, lookup(a[keep], pa[keep], a[one]))[0])
                        for name in CHEAP:
                            ids = repair(name, peak_a[keep], za[keep], pa[keep].argmax(1).astype(float),
                                         peak_a[one], za[one])
                            loo[name].append(pilot_score(held, ids)[0])
                    pick = min(loo, key=lambda k: np.mean(loo[k]))
                    lists["selector"] = lists[pick]
                    picks.append([mode, site, seed, fold, policy, n, pick])

                    for method, ids in lists.items():
                        loss = db_loss(pb, ids)
                        for s in test_seq:
                            m_ = seq[test] == s
                            rows.append([mode, site, seed, fold, s, policy, n, method,
                                         loss[m_].mean(), (loss[m_] > 1).mean()])
    return rows, picks


def main():
    # Self-check: a pure index shift must be recovered exactly.
    peak = np.arange(10, 30, dtype=float)
    ids = repair("shift", peak, peak, peak + 7, peak, peak)
    assert (ids[:, 0] == peak + 7).all()

    rows, picks, log = [], [], []
    for seed in range(3):
        models, chosen = fit_sources(seed)
        settings = choose_adapt_settings(models)
        log.append(f"seed {seed} source {chosen} adapt {settings}")
        print(log[-1], flush=True)
        for site in TARGETS:
            r, k = evaluate(site, seed, models, settings)
            rows += r
            picks += k
            print(f"seed {seed} site {site} done", flush=True)

    df = pd.DataFrame(rows, columns="input site seed fold seq policy n method db over1".split())
    df.to_csv(OUT / "results.csv.gz", index=False)
    pd.DataFrame(picks, columns="input site seed fold policy n pick".split()).to_csv(OUT / "picks.csv", index=False)
    (OUT / "settings.txt").write_text("\n".join(log) + "\n")

    per_seq = df.groupby(["input", "policy", "n", "method", "site", "seq"])[["db", "over1"]].mean()
    table = per_seq.groupby(["input", "policy", "n", "method", "site"]).mean().unstack("site").round(3)
    (OUT / "summary.txt").write_text(table.to_string() + "\n")
    print(table.to_string())


if __name__ == "__main__":
    main()
