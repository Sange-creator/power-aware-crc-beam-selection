"""Week 8 step 1: one-shot confirmation on locked sites, under PROTOCOL.md (approved, decision D16).

Frozen recipe from Weeks 5-7; functions imported unchanged from Weeks 3, 6, 7.
Audit (audit.txt): primary independent group = {8, 9}; scenario 5 is eligible but 39 m from a
development tower (analysed separately, not part of the confirmation); scenario 6 has 12 sequences
(scarcity case, not loaded).
Run: python3 confirm.py   (run once)
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Week7"))
import shift as w7  # noqa: E402  (adds Week6 and Week3 paths)
import difficulty as w6  # noqa: E402
from calibrate import ROOT, pretrain  # noqa: E402

SOURCES = [1, 2, 3, 4, 7]
TARGETS = {"8/9": (8, 9), "5 (not independent)": (5,)}
PRIMARY_GROUPS = ("8/9",)
ALLOC = [(15, 6, 9), (25, 16, 9)]
SECONDARY_ELIGIBLE = {8, 9}  # >= 30 sequences
FITS = (6, 16)
SPLITS, SEEDS, SOURCE_DRAWS, ALPHA = 200, 3, 20, 0.1
H = (10, 100, 1000)


def load_locked(i):
    """Approved unlock (D16). Same frame as Week 3 `load`: north/east metres from the tower."""
    assert i in (5, 8, 9), "scenario 6 is the scarcity case and is not loaded"
    get = lambda k: np.load(next(ROOT.glob(f"scenario{i}_{k}_1-*.npy")))  # noqa: E731
    power = get("unit1_pwr_60ghz")
    seq = get("seq_index").ravel()
    pos = get("unit2_loc_cal" if i in (8, 9) else "unit2_loc")[:, :2]
    bs = get("unit1_loc")[0][:2]
    xy = (pos - bs) * [111320, 111320 * np.cos(np.deg2rad(bs[0]))]
    return xy, power, seq


def main():
    w6.self_check()
    w7.self_check()
    t0 = time.time()
    data = {i: w6.load(i) for i in SOURCES}
    models, betas, src = {}, {}, {}
    for seed in range(SEEDS):
        model, *_ = pretrain(SOURCES, seed)
        models[seed] = model
        for r in ("lookup", "transfer"):
            for f in FITS:
                Xs, Ss = [], []
                for i, (xy, power, seq) in data.items():
                    for dr in range(SOURCE_DRAWS):
                        pool = w6.one_per_sequence(seq, np.random.default_rng(10_000 * seed + 100 * i + dr))
                        pred = w6.profile(r, model, xy, power, pool[:f], pool, 7 + dr)
                        S, _ = w6.labels(power[pool], pred)
                        Xs.append(w6.features(xy, pool[:f], pool, pred)[f:])
                        Ss.append(S[f:])
                X, S = np.concatenate(Xs), np.concatenate(Ss)
                betas[seed, r, f] = w6.fit_difficulty(X, np.log(S))
                j = int(np.ceil((1 - ALPHA) * (len(S) + 1)))
                src[seed, r, f] = (S, X, int(np.sort(S)[j - 1]))
        print(f"source seed {seed} ready ({time.time() - t0:.0f} s)", flush=True)

    rows = []
    for grp, targets in TARGETS.items():
        for t in targets:
            xy, power, seq = load_locked(t)
            for split in range(SPLITS):
                seed = split % SEEDS
                pool = w6.one_per_sequence(seq, np.random.default_rng(5000 + 1000 * t + split))
                for r in ("lookup", "transfer"):
                    for budget, f, c in ALLOC:
                        if budget == 25 and t not in SECONDARY_ELIGIBLE:
                            continue
                        pred = w6.profile(r, models[seed], xy, power, pool[:f], pool, 200_000 + 1000 * t + split)
                        S, _ = w6.labels(power[pool], pred)
                        X = w6.features(xy, pool[:f], pool, pred)
                        d = w6.diff(X, betas[seed, r, f])
                        sS, sX, s_cut = src[seed, r, f]
                        cal, test = np.arange(f, budget), np.arange(budget, len(pool))
                        k = {}
                        q = w6.quantile(S[cal], c)
                        k["power_cp"] = np.full(len(test), 64 if np.isinf(q) else int(q))
                        q = w6.quantile(S[cal] / d[cal], c)
                        k["norm_cp"] = (np.full(len(test), 64) if np.isinf(q)
                                        else np.minimum(64, np.ceil(q * d[test] - 1e-9)).astype(int))
                        k["source_cp"] = np.full(len(test), s_cut)
                        k["weighted_source_cp"] = w7.weighted_cutoffs(sS, sX[:, 1:], X[f:, 1:], X[test, 1:])
                        k["fixed8"] = np.full(len(test), 8)
                        k["full64"] = np.full(len(test), 64)
                        stratum = np.digitize(X[test, 1], np.quantile(X[test, 1], [1 / 3, 2 / 3]))
                        for m, kk in k.items():
                            miss = S[test] > kk
                            sweeps = f if m in ("source_cp", "weighted_source_cp") else budget
                            far = stratum == 2
                            rows.append([grp, t, split, seed, budget, f, c, r, m, float(miss.mean()),
                                         float(miss[far].mean()) if far.any() else np.nan,
                                         float(kk.mean()), len(test), 64 * sweeps])
            print(f"target {t} done ({time.time() - t0:.0f} s)", flush=True)

    df = pd.DataFrame(rows, columns="group scenario split seed budget fit cal ranker method miss far_miss size n_test "
                                    "sweep_readings".split())
    df.to_csv(HERE / "results.csv.gz", index=False)
    text = summarize(df) + f"\nRuntime {time.time() - t0:.0f} s\n"
    (HERE / "summary.txt").write_text(text)
    print(text)


def mc(v):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v))


def summarize(df):
    g = df.groupby(["group", "split", "budget", "ranker", "method"])[["miss", "far_miss", "size", "sweep_readings"]].mean().reset_index()
    out = ["Per group: miss (MC SE), far-third miss, mean list size. Splits reuse sequences."]
    for (grp, b, r), h in g.groupby(["group", "budget", "ranker"]):
        out.append(f"\n[{grp}] budget {b}, ranker {r}")
        for m, x in h.groupby("method"):
            sw = x.sweep_readings.mean()
            out.append(f"  {m:18s} miss {x.miss.mean():.3f} ({mc(x.miss)[1]:.3f})  far {x.far_miss.mean():.3f}  "
                       f"size {x['size'].mean():5.1f}  readings H=10/100/1000: "
                       + "/".join(f"{sw + h_ * x['size'].mean():.0f}" for h_ in H))
    out.append("\nConfirmation criteria (primary: lookup ranker, budget 15, groups " + str(PRIMARY_GROUPS) + ")")
    for grp in TARGETS:
        x = g[(g.group == grp) & (g.budget == 15)]
        res = {}
        for r in ("lookup", "transfer"):
            y = x[x.ranker == r].pivot_table(index="split", columns="method", values=["miss", "far_miss", "size"])
            m, s = mc(y["miss"]["norm_cp"])
            c1 = m <= ALPHA + 2 * s
            dm, ds = mc(y["size"]["norm_cp"] - y["size"]["power_cp"])
            c2 = dm < -2 * ds
            fm, fs = mc(y["far_miss"]["norm_cp"] - y["far_miss"]["power_cp"])
            c3 = fm < -2 * fs
            c4 = any(mc(y["miss"][mm])[0] > ALPHA + 2 * mc(y["miss"][mm])[1] for mm in ("source_cp", "weighted_source_cp"))
            res[r] = (f"C1 validity {'PASS' if c1 else 'FAIL'} (miss {m:.3f}, SE {s:.3f}); "
                      f"C2 shorter {'PASS' if c2 else 'FAIL'} (size diff {dm:+.1f}, SE {ds:.1f}); "
                      f"C3 hard requests {'PASS' if c3 else 'FAIL'} (far-miss diff {fm:+.3f}, SE {fs:.3f}); "
                      f"C4 problem replicates {'YES' if c4 else 'NO'}; "
                      f"-> {'CONFIRMED' if c1 and c2 and c3 else 'NOT CONFIRMED'}")
        role = "PRIMARY" if grp in PRIMARY_GROUPS else "separate analysis, no confirmation claim"
        out.append(f"  [{grp}] ({role})\n    lookup (primary):   {res['lookup']}\n    transfer (secondary): {res['transfer']}")
    out.append("\nScenario 6: 12 sequences; not loaded. Scarcity case: fewer than 9 calibration sweeps + test units "
               "available, so the method returns all 64 beams by design.")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()
