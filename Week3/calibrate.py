"""Multi-site beam model on bearing and range, calibrated at a new site by yaw and mirror.

Rules are in PROTOCOL.md. Run: python3 calibrate.py
"""
import copy
from pathlib import Path

import numpy as np
import pandas as pd
import torch

torch.set_num_threads(1)
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "Week1/data/Gathered_data_DEV"
K = 8
GROUPS = {"A": (1, 2), "B": (3, 4), "E": (7,)}
LOCKED = (5, 6, 8, 9)
CANDS = [(np.deg2rad(d), s) for s in (1, -1) for d in range(0, 360, 5)]
NOCAL = 0  # index of (yaw 0, no mirror)
BUDGETS = (3, 5, 10, 25)
SEEDS = range(3)


def load(i):
    assert i not in LOCKED, "locked test scenario"

    def get(key):
        return np.load(next(ROOT.glob(f"scenario{i}_{key}_1-*.npy")))

    power = get("unit1_pwr_60ghz")
    seq = get("seq_index").ravel()
    pos = get("unit2_loc_cal" if i in (3, 4) else "unit2_loc")[:, :2]
    bs = get("unit1_loc")[0][:2]
    xy = (pos - bs) * [111320, 111320 * np.cos(np.deg2rad(bs[0]))]  # north, east metres
    return xy, power, seq


def unit(power):
    return power / power.max(1, keepdims=True)


def bearing(xy, cand):
    yaw, mirror = cand
    phi = mirror * (np.arctan2(xy[:, 1], xy[:, 0]) - yaw)
    r = np.linalg.norm(xy, axis=1)
    return np.column_stack([np.cos(phi), np.sin(phi), r / 50]).astype(np.float32)


def net(d_in):
    nn = torch.nn
    return nn.Sequential(nn.Linear(d_in, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 64))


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


def db_loss(power, ids):
    return 10 * np.log10(power.max(1) / np.take_along_axis(power, ids, 1).max(1))


def pilot_score(power, ids):
    """Loss of the list, with the loss of its first beam as a tie-breaker."""
    return db_loss(power, ids) + 1e-3 * db_loss(power, ids[:, :1])


def lookup(xy_p, power_p, xy_q):
    d = np.linalg.norm(xy_q[:, None] - xy_p[None], axis=2)
    return top((1 / (1 + d**2)) @ unit(power_p))


def cand_table(model, xy, power):
    """Rows: samples. Columns: pilot score under each yaw/mirror candidate."""
    x = np.concatenate([bearing(xy, c) for c in CANDS])
    ids = top(predict(model, x)).reshape(len(CANDS), len(xy), K)
    return np.stack([pilot_score(power, ids[c]) for c in range(len(CANDS))], 1)


# ---------------------------------------------------------------- source
def pretrain(sources, seed):
    data = {i: load(i) for i in sources}
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    frame = {i: CANDS[NOCAL] for i in sources}
    model = net(3)

    def fit(ids, steps):
        x = np.concatenate([bearing(data[i][0], frame[i]) for i in ids])
        y = np.concatenate([unit(data[i][1]) for i in ids])
        train(model, x, y, steps, 3e-3)

    fit(sources[:1], 1500)
    for _ in range(3):
        for i in sources[1:]:
            sub = rng.permutation(len(data[i][0]))[:400]
            frame[i] = CANDS[cand_table(model, data[i][0][sub], data[i][1][sub]).mean(0).argmin()]
        fit(sources, 1500)
    fit_db = {i: db_loss(data[i][1], top(predict(model, bearing(data[i][0], frame[i])))).mean() for i in sources}

    xy_model = net(2)
    train(xy_model, np.concatenate([data[i][0] / 30 for i in sources]),
          np.concatenate([unit(data[i][1]) for i in sources]), 6000, 3e-3)
    return model, xy_model, frame, fit_db


# ---------------------------------------------------------------- target
def choose_pilots(policy, z, n, rng):
    if policy == "random":
        return rng.permutation(len(z))[:n]
    used = []
    for v in np.linspace(z.min(), z.max(), n):
        d = np.abs(z - v)
        d[used] = np.inf
        used.append(int(d.argmin()))
    return np.array(used)


def evaluate(target, group, seed, model, xy_model):
    xy, power, seq = load(target)
    rows, picks = [], []
    rng = np.random.default_rng(100 + seed)
    for fold, test_seq in enumerate(np.array_split(np.unique(seq), 5)):
        test = np.isin(seq, test_seq)
        a, b, pa, pb = xy[~test], xy[test], power[~test], power[test]
        ua = unit(pa)
        z = (a - a.mean(0)) @ np.linalg.svd(a - a.mean(0), full_matrices=False)[2][0]
        table = cand_table(model, a, pa)
        oracle = int(table.mean(0).argmin())
        cache = {}

        def on_test(c):
            if c not in cache:
                cache[c] = top(predict(model, bearing(b, CANDS[c])))
            return cache[c]

        fixed = {
            "nocal": on_test(NOCAL),
            "oracle_calib": on_test(oracle),
            "xy_frozen": top(predict(xy_model, b / 30)),
            "all_pool_lookup": lookup(a, pa, b),
        }
        for policy in ("uniform", "random"):
            for n in BUDGETS:
                p = choose_pilots(policy, z, n, rng)
                c = int(table[p].mean(0).argmin())
                lists = dict(fixed)
                lists["lookup"] = lookup(a[p], pa[p], b)
                lists["calib"] = on_test(c)

                torch.manual_seed(10000 * seed + 100 * fold + n)
                m = copy.deepcopy(model)
                train(m, bearing(a[p], CANDS[c]), ua[p], 600, 1e-2, last_only=True)
                lists["calib_ft"] = top(predict(m, bearing(b, CANDS[c])))
                m = net(2)
                train(m, a[p] / 30, ua[p], 200, 1e-2)
                lists["scratch"] = top(predict(m, b / 30))
                m = copy.deepcopy(xy_model)
                train(m, a[p] / 30, ua[p], 600, 1e-2)
                lists["xy_ft"] = top(predict(m, b / 30))

                loo_cal, loo_look = [], []
                for j in range(n):
                    keep, one = np.delete(p, j), p[j : j + 1]
                    loo_cal.append(table[one[0], table[keep].mean(0).argmin()])
                    loo_look.append(pilot_score(pa[one], lookup(a[keep], pa[keep], a[one]))[0])
                use_cal = np.mean(loo_cal) < np.mean(loo_look)
                lists["selector"] = lists["calib"] if use_cal else lists["lookup"]

                yaw, mirror = CANDS[c]
                oyaw, omirror = CANDS[oracle]
                yaw_err = abs((np.rad2deg(yaw - oyaw) + 180) % 360 - 180)
                picks.append([target, group, seed, fold, policy, n, np.rad2deg(yaw), mirror,
                              np.rad2deg(oyaw), omirror, yaw_err, mirror == omirror, use_cal])
                for method, ids in lists.items():
                    loss = db_loss(pb, ids)
                    for s in test_seq:
                        k = seq[test] == s
                        rows.append([target, group, seed, fold, s, policy, n, method,
                                     loss[k].mean(), (loss[k] > 1).mean(), (loss[k] == 0).mean()])
    return rows, picks


# ---------------------------------------------------------------- summary
def summarize(df):
    out = []
    per_seq = df.groupby(["group", "target", "seq", "policy", "n", "method"])[["db", "over1", "in8"]].mean()
    tab = per_seq.groupby(["policy", "n", "method", "target"]).db.mean().unstack("target").round(3)
    out.append("Mean dB loss by target scenario\n" + tab.to_string())

    rng = np.random.default_rng(0)
    lines = ["\nPaired difference vs lookup, mean dB [95% interval over sequences]; negative = better than lookup"]
    gate = {}
    u = per_seq.db.unstack("method")
    for (policy, n), h in u.groupby(level=["policy", "n"]):
        for group in GROUPS:
            g = h.xs(group, level="group")
            cells = []
            for m in ("calib", "calib_ft", "selector", "xy_ft", "scratch", "oracle_calib"):
                d = (g[m] - g["lookup"]).to_numpy()
                bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
                lo, hi = np.percentile(bs, [2.5, 97.5])
                cells.append(f"{m} {d.mean():+.2f} [{lo:+.2f},{hi:+.2f}]")
                if m == "calib" and policy == "uniform" and n == 10:
                    gate[group] = d.mean() <= -0.3 and hi < 0
            lines.append(f"{policy:7s} n={n:2d} {group}: " + " | ".join(cells))
    out += lines
    out.append(f"\nGate 1 (calib beats lookup by >=0.3 dB, interval below 0, 10 uniform sweeps): "
               f"{gate} -> {'PASS' if sum(gate.values()) >= 2 else 'FAIL'}")
    return "\n".join(out) + "\n"


def main():
    rows, picks, log = [], [], []
    for seed in SEEDS:
        for held, targets in GROUPS.items():
            sources = [i for g, s in GROUPS.items() if g != held for i in s]
            model, xy_model, frame, fit_db = pretrain(sources, seed)
            log.append(f"seed {seed} held-out {held} sources {sources} "
                       f"frames {{{', '.join(f'{i}: ({np.rad2deg(f[0]):.0f} deg, {f[1]:+d})' for i, f in frame.items())}}} "
                       f"source fit dB {{{', '.join(f'{i}: {v:.3f}' for i, v in fit_db.items())}}}")
            print(log[-1], flush=True)
            for t in targets:
                r, k = evaluate(t, held, seed, model, xy_model)
                rows += r
                picks += k
    df = pd.DataFrame(rows, columns="target group seed fold seq policy n method db over1 in8".split())
    df.to_csv(HERE / "results.csv.gz", index=False)
    pk = pd.DataFrame(picks, columns="target group seed fold policy n yaw mirror oracle_yaw oracle_mirror "
                                     "yaw_err mirror_ok selector_used_calib".split())
    pk.to_csv(HERE / "picks.csv", index=False)
    (HERE / "sources.txt").write_text("\n".join(log) + "\n")
    text = summarize(df)
    calib_check = pk[pk.policy == "uniform"].groupby(["target", "n"]).agg(
        median_yaw_err=("yaw_err", "median"), mirror_ok=("mirror_ok", "mean"),
        selector_calib=("selector_used_calib", "mean")).round(2)
    text += "\nCalibration versus oracle (uniform pilots)\n" + calib_check.to_string() + "\n"
    (HERE / "summary.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
