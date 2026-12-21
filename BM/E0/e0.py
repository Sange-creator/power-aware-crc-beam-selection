"""E0: corrections re-analysis on MEASURED development data (towers A={1,2}, B={3,4}, E={7}).

Binding protocol: BM/E0/PROTOCOL.md (commit f12bc28), written before this code.
Pipeline = Letter/l2_runs.py (one_per_sequence units, lookup / transfer rankers, 6 fit sweeps, L2 source draws),
with the protocol fixes implemented locally here (Week files are imported, not edited):
  F1 cross-fitting of every source-derived quantity for the transfer ranker (borrowed cutoff, reweighting
     source scores/features, difficulty betas), F2 floor rounding for NORM, F3 2000 splits, F4 two-level bootstrap.
Run: python3 BM/E0/e0.py            (full run; writes results.csv.gz, summary.txt, run.log in BM/E0/)
     python3 BM/E0/e0.py --smoke    (tiny run to scratch-check the code; writes nothing in BM/E0/)
"""
import math
import os
import resource
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "Week3"))
sys.path.insert(0, str(ROOT / "Week6"))
sys.path.insert(0, str(ROOT / "Week7"))
sys.path.insert(0, str(ROOT / "Week10"))
sys.path.insert(0, str(ROOT / "Week12"))
import calibrate  # noqa: E402
import difficulty as w6  # noqa: E402
import shift as w7  # noqa: E402
import baselines as w12  # noqa: E402
from strata import mc  # noqa: E402,F401  (kept for parity with L2; MC SE computed by ratio linearisation below)

# ------------------------------------------------------------------ guard: development scenarios only
ALLOWED = (1, 2, 3, 4, 7)
FORBIDDEN = (5, 6, 8, 9)
assert set(calibrate.LOCKED) == set(FORBIDDEN)
_orig_load = calibrate.load


def guarded_load(i):
    assert i in ALLOWED and i not in FORBIDDEN, f"E0 guard: scenario {i} is not a development scenario"
    return _orig_load(i)


calibrate.load = guarded_load  # pretrain() resolves `load` in calibrate's namespace -> also guarded
w6.load = w7.load = w12.load = guarded_load

SMOKE = "--smoke" in sys.argv
GROUPS = calibrate.GROUPS
assert GROUPS == {"A": (1, 2), "B": (3, 4), "E": (7,)}
ALPHA, F, NS, SEEDS, SOURCE_DRAWS, BOOT = 0.1, 6, (9, 19), 3, 20, 1000
SPLITS_LOOKUP = 12 if SMOKE else 2000
SPLITS_TRANSFER = 12 if SMOKE else int(os.environ.get("E0_TRANSFER_SPLITS", 2000))
PAC_BETA, PAC_DELTA = 0.2, 0.1
BINS = ("<3dB", "3-6dB", ">=6dB")
RANKERS = ("lookup", "transfer")
LIST_METHODS = ("LOC", "PAC", "NORM", "BOR", "RW")
SEARCH_METHODS = {"C4": (4, 2), "C8": (8, 4)}
SEED_BASE = 77_000
ARMS = ("R", "T")
assert w6.ALPHA == ALPHA and w7.ALPHA == ALPHA


def held_of(t):
    return next(g for g, s in GROUPS.items() if t in s)


def split_rng(t, split):
    # Protocol seed: 77_000 + 1000*tower + split. With 2000 splits this integer collides across scenarios
    # (e.g. t=1, split 1500 == t=2, split 500), so the scenario is added as a second entropy word.
    return np.random.default_rng([SEED_BASE + 1000 * t + split, t])


def tune_seed(t, split):
    return SEED_BASE + 1000 * t + split + 1_000_000


# ------------------------------------------------------------------ fixed methods
def pac_max_miss(n, beta=PAC_BETA, delta=PAC_DELTA):
    """Largest m with P(Bin(n, beta) <= m) <= delta, or -1 if none (then the list is all 64)."""
    cdf, best = 0.0, -1
    for m in range(n + 1):
        cdf += math.comb(n, m) * beta**m * (1 - beta) ** (n - m)
        if cdf <= delta:
            best = m
        else:
            break
    return best


def pac_cutoff(s_cal):
    """Smallest integer lambda in 1..64 with P(Bin(n,beta) <= #{S_i > lambda}) <= delta; 64 if none."""
    n = len(s_cal)
    m = pac_max_miss(n)
    if m < 0:
        return 64
    lam = int(np.sort(s_cal)[n - m - 1])  # (n-m)-th smallest: exactly <= m calibration scores exceed it
    return min(64, lam)


def loc_cutoff(s_cal):
    q = w6.quantile(s_cal, len(s_cal))
    return 64 if np.isinf(q) else int(q)


def norm_lists(s_cal, d_cal, d_test):
    """F2: exact conformal list for score S/d with integer S: S/d <= q  <=>  S <= floor(q*d)."""
    q = w6.quantile(s_cal / d_cal, len(s_cal))
    if np.isinf(q):
        return np.full(len(d_test), 64)
    return np.minimum(64, np.floor(q * d_test + 1e-9)).astype(int)


def snr_bins(power):
    """Peak-over-floor (dB), floor = the sample's weakest beam. Bin 0: <3, 1: 3-6, 2: >=6."""
    pof = 10 * np.log10(power.max(1) / power.min(1))
    return pof, np.digitize(pof, [3.0, 6.0])


def self_check():
    w6.self_check()
    w7.self_check()
    w12.self_check()
    assert pac_max_miss(9) == -1 and pac_max_miss(19) == 1, (pac_max_miss(9), pac_max_miss(19))
    assert pac_cutoff(np.arange(1, 10)) == 64 and pac_cutoff(np.arange(1, 20)) == 18
    s = np.arange(1, 20)
    assert np.sum(s > pac_cutoff(s)) <= 1
    assert loc_cutoff(np.arange(1, 10)) == 9 and loc_cutoff(np.arange(1, 20)) == 18
    # F2 floor identity: for integer S and d >= 1, S/d <= q  <=>  S <= floor(q*d + 1e-9)
    rng = np.random.default_rng(1)
    S = rng.integers(1, 65, 20000)
    d = np.maximum(1.0, np.exp(rng.normal(1, 1, 20000)))
    for q in (0.37, 1.0, 2.5, 7.1, float(S[0] / d[0])):
        k = np.minimum(64, np.floor(q * d + 1e-9)).astype(int)
        assert np.array_equal(S / d <= q + 1e-12, S <= k), q
    # guard works
    for i in FORBIDDEN:
        try:
            calibrate.load(i)
        except AssertionError:
            pass
        else:
            raise RuntimeError("guard failed")
    # SNR bins
    P = np.ones((3, 64))
    P[0, 0], P[1, 0], P[2, 0] = 1.5, 3.0, 10.0
    assert snr_bins(P)[1].tolist() == [0, 1, 2]
    # bootstrap toy: miss matrix of all 0.1 -> point 0.1
    M = np.zeros((50, 10), np.int8)
    M[:, 0] = 1
    pt, lo, hi = boot_tower([(M, np.ones_like(M, bool))], np.random.default_rng(0), draws=200)
    assert abs(pt - 0.1) < 1e-12 and lo <= 0.1 <= hi


# ------------------------------------------------------------------ source side (parent process)
def source_prep(log):
    """Models and source-derived quantities. Target model: pretrained on both source groups (as L2).
    F1: source scores of group g (transfer) come from a model pretrained on the other source group only."""
    full, single, trained_on = {}, {}, {}
    seeds = range(1 if SMOKE else SEEDS)
    for seed in seeds:
        for g, scen in GROUPS.items():
            single[g, seed], *_ = calibrate.pretrain(list(scen), seed)
            trained_on[("single", g, seed)] = set(scen)
        for held in GROUPS:
            sources = [i for g, s in GROUPS.items() if g != held for i in s]
            full[held, seed], *_ = calibrate.pretrain(sources, seed)
            trained_on[("full", held, seed)] = set(sources)
            assert not set(sources) & set(GROUPS[held])
    data = {i: calibrate.load(i) for i in ALLOWED}
    src = {}
    for held in GROUPS:
        sgroups = [g for g in GROUPS if g != held]
        for seed in seeds:
            for r in RANKERS:
                Xs, Ss = [], []
                for g in sgroups:
                    other = next(h for h in sgroups if h != g)
                    model = single[other, seed]
                    assert not trained_on[("single", other, seed)] & set(GROUPS[g]), "cross-fit leak"
                    assert not trained_on[("single", other, seed)] & set(GROUPS[held]), "target leak"
                    for i in GROUPS[g]:
                        xy, power, seq = data[i]
                        for dr in range(2 if SMOKE else SOURCE_DRAWS):
                            pool = w6.one_per_sequence(seq, np.random.default_rng(10_000 * seed + 100 * i + dr))
                            pred = w6.profile(r, model, xy, power, pool[:F], pool, 7 + dr)
                            S, _ = w6.labels(power[pool], pred)
                            Xs.append(w6.features(xy, pool[:F], pool, pred)[F:])
                            Ss.append(S[F:])
                X, S = np.concatenate(Xs), np.concatenate(Ss)
                beta = w6.fit_difficulty(X, np.log(S))
                j = int(np.ceil((1 - ALPHA) * (len(S) + 1)))
                cut = int(np.sort(S)[j - 1])
                src[held, seed, r] = (S, X, cut, beta)
                log(f"source held {held} seed {seed} {r}: {len(S)} cross-fitted source scores, borrowed cutoff {cut}")
    return full, src


# ------------------------------------------------------------------ target side (worker per scenario)
def run_scenario(t, models, src):
    calibrate.load = guarded_load
    t0 = time.time()
    held = held_of(t)
    xy, power, seq = calibrate.load(t)
    pof, binrow = snr_bins(power)
    c4m, c4r = w12.coarse(power, 4, 2)
    c8m, c8r = w12.coarse(power, 8, 4)
    search = {"C4": (c4m.astype(np.int8), c4r), "C8": (c8m.astype(np.int8), c8r)}
    seqs = np.unique(seq)
    col = {v: j for j, v in enumerate(seqs)}
    N = len(seqs)
    n_early = int(math.ceil(N / 2))
    early_set = set(seqs[:n_early].tolist())  # seq_index order = time order (no time_stamp in dev files)
    n_seeds = len({k[1] for k in src})
    out = {}  # (arm, n) -> dict(rows=..., (ranker, method) -> (miss, size))
    feasible = {}
    for arm in ARMS:
        for n in NS:
            ok = (N - F - n >= 1) if arm == "R" else (n_early >= F + n and N - n_early >= 1)
            feasible[arm, n] = ok
            if ok:
                out[arm, n] = {"rows": np.full((SPLITS_LOOKUP, N), -1, np.int32)}
    for split in range(SPLITS_LOOKUP):
        rng = split_rng(t, split)
        pool_all = w6.one_per_sequence(seq, rng)
        early = [u for u in pool_all if seq[u] in early_set]
        late = [u for u in pool_all if seq[u] not in early_set]
        pools = {"R": pool_all, "T": np.array(early + late)}
        mseed = split % n_seeds
        for arm in ARMS:
            if not any(feasible[arm, n] for n in NS):
                continue
            pool = pools[arm]
            P = power[pool]
            for r in RANKERS:
                if r == "transfer" and split >= SPLITS_TRANSFER:
                    continue
                model = models[mseed] if r == "transfer" else None
                pred = w6.profile(r, model, xy, power, pool[:F], pool, tune_seed(t, split))
                S, _ = w6.labels(P, pred)
                X = w6.features(xy, pool[:F], pool, pred)
                sS, sX, s_cut, beta = src[held, mseed, r]
                d = w6.diff(X, beta)
                for n in NS:
                    if not feasible[arm, n]:
                        continue
                    cal = np.arange(F, F + n)
                    test = np.arange(F + n, len(pool)) if arm == "R" else np.arange(len(early), len(pool))
                    assert not set(cal) & set(test) and cal.max() < len(early if arm == "T" else pool)
                    if arm == "T":
                        assert all(seq[pool[i]] in early_set for i in range(F + n))
                        assert all(seq[pool[i]] not in early_set for i in test)
                    cols = np.array([col[v] for v in seq[pool[test]]])
                    box = out[arm, n]
                    if r == "lookup":
                        box["rows"][split, cols] = pool[test]
                    tgt = np.r_[cal, test]
                    ks = {
                        "LOC": np.full(len(test), loc_cutoff(S[cal])),
                        "PAC": np.full(len(test), pac_cutoff(S[cal])),
                        "NORM": norm_lists(S[cal], d[cal], d[test]),
                        "BOR": np.full(len(test), s_cut),
                        "RW": w7.weighted_cutoffs(sS, sX[:, 1:], X[tgt, 1:], X[test, 1:]),
                    }
                    for m, kk in ks.items():
                        key = (r, m)
                        if key not in box:
                            box[key] = (np.full((SPLITS_LOOKUP, N), -1, np.int8), np.full((SPLITS_LOOKUP, N), -1, np.int16))
                        box[key][0][split, cols] = S[test] > kk
                        box[key][1][split, cols] = kk
        # model-free searches on the lookup-arm test units
        for (arm, n), box in out.items():
            rows_ = box["rows"][split]
            sel = rows_ >= 0
            for m, (mm, rr) in search.items():
                key = ("none", m)
                if key not in box:
                    box[key] = (np.full((SPLITS_LOOKUP, N), -1, np.int8), np.full((SPLITS_LOOKUP, N), -1, np.int16))
                box[key][0][split, sel] = mm[rows_[sel]]
                box[key][1][split, sel] = rr[rows_[sel]]
        if split % 250 == 0:
            print(f"  scenario {t} split {split} ({time.time() - t0:.0f} s)", flush=True)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9  # bytes on macOS
    return t, out, feasible, binrow, pof, power, N, n_early, time.time() - t0, peak


# ------------------------------------------------------------------ statistics
def boot_tower(parts, rng, draws=BOOT):
    """F4 two-level bootstrap. parts: list of (miss matrix splits x sequences, valid mask) per scenario.
    Each draw: resample splits with replacement, then resample sequences (crossed: one sequence multiset
    per draw, applied to every resampled split). Scenarios are resampled independently and pooled."""
    num = np.zeros(draws)
    den = np.zeros(draws)
    for M, V in parts:
        Sp, Nq = M.shape
        Mv = np.where(V, M, 0).astype(np.float64)
        Vf = V.astype(np.float64)
        C = np.zeros((draws, Sp))
        W = np.zeros((draws, Nq))
        si = rng.integers(0, Sp, (draws, Sp))
        qi = rng.integers(0, Nq, (draws, Nq))
        for b in range(draws):
            C[b] = np.bincount(si[b], minlength=Sp)
            W[b] = np.bincount(qi[b], minlength=Nq)
        num += ((C @ Mv) * W).sum(1)
        den += ((C @ Vf) * W).sum(1)
    tot_m = sum(np.where(V, M, 0).sum() for M, V in parts)
    tot_v = sum(V.sum() for M, V in parts)
    ok = den > 0
    est = num[ok] / den[ok]
    return tot_m / tot_v, *np.percentile(est, [2.5, 97.5])


def ratio_mcse(parts):
    """Monte Carlo SE (across splits) of the pooled ratio sum(miss)/sum(units), by linearisation."""
    a = [np.where(V, M, 0).sum(1).astype(float) for M, V in parts]
    b = [V.sum(1).astype(float) for M, V in parts]
    R = sum(x.sum() for x in a) / sum(x.sum() for x in b)
    var = sum(len(x) * np.var(x - R * y, ddof=1) for x, y in zip(a, b))
    return float(np.sqrt(var) / sum(y.sum() for y in b))


def main():
    t_start = time.time()
    log_lines = []

    def log(s):
        line = f"[{time.time() - t_start:7.0f} s] {s}"
        print(line, flush=True)
        log_lines.append(line)

    self_check()
    log("self-checks passed (Week6/7/12 checks, PAC thresholds, floor identity, guard, bins, bootstrap toy)")
    log(f"SMOKE={SMOKE}; splits lookup {SPLITS_LOOKUP}, transfer {SPLITS_TRANSFER}; bootstrap {BOOT}")
    # ---- time-order check (protocol §3 T)
    order_notes = []
    for t in ALLOWED:
        files = sorted(p.name for p in (ROOT / "Week1/data/Gathered_data_DEV").glob(f"scenario{t}_*"))
        has_ts = any("time" in f.lower() for f in files)
        _, _, seq = calibrate.load(t)
        mono = bool(np.all(np.diff(seq) >= 0))
        contig = all(np.all(np.diff(np.flatnonzero(seq == v)) == 1) for v in np.unique(seq))
        note = (f"scenario {t}: time_stamp present={has_ts}; files {len(files)}; seq_index non-decreasing in file "
                f"(row) order={mono}; each sequence contiguous={contig}; {len(np.unique(seq))} sequences -> "
                f"{'time order NOT checkable, seq_index order used' if not has_ts else 'check timestamps'}")
        order_notes.append(note)
        log("time-order " + note)
    # ---- source side
    full, src = source_prep(log)
    log("source side ready")
    # ---- target side, one worker per scenario
    jobs = {}
    ctx = get_context("spawn")
    results = {}
    with ProcessPoolExecutor(max_workers=5, mp_context=ctx) as ex:
        for t in ALLOWED:
            held = held_of(t)
            models = {s: full[held, s] for s in range(len({k[1] for k in src}))}
            sub = {k: v for k, v in src.items() if k[0] == held}
            jobs[t] = ex.submit(run_scenario, t, models, sub)
        for t, fut in jobs.items():
            res = fut.result()
            results[t] = res
            log(f"scenario {t} done in {res[8]:.0f} s (worker peak RSS {res[9]:.2f} GB); feasible {res[2]}")
    # ---- per-split rows
    rows = []
    cells = defaultdict(list)  # (tower, ranker, n, arm, method) -> [(t, miss, size, valid, bin)]
    snr_info = {}
    for t, (_, out, feasible, binrow, pof, power, N, n_early, _, _) in results.items():
        tower = held_of(t)
        floor = power.min(1, keepdims=True)
        good_raw = (power >= power.max(1, keepdims=True) * 10 ** -0.1).sum(1)
        good_sub = ((power - floor) >= (power.max(1, keepdims=True) - floor) * 10 ** -0.1).sum(1)
        snr_info[t] = dict(N=N, n_early=n_early, share=[float((binrow == b).mean()) for b in range(3)],
                           good_raw=(good_raw.mean(), np.median(good_raw)), good_sub=(good_sub.mean(), np.median(good_sub)),
                           pof_med=float(np.median(pof)))
        for (arm, n), box in out.items():
            rows_m = box["rows"]
            for key, val in box.items():
                if key == "rows":
                    continue
                (miss, size), (r, m) = val, key
                nspl = SPLITS_TRANSFER if r == "transfer" else SPLITS_LOOKUP
                miss, size = miss[:nspl], size[:nspl]
                V = miss >= 0
                if r == "lookup" or r == "none":
                    assert np.array_equal(V, rows_m[:nspl] >= 0)
                B = np.where(V, binrow[np.maximum(rows_m[:nspl], 0)], -1)
                if r == "transfer":
                    assert np.array_equal(V, rows_m[:nspl] >= 0), "transfer and lookup test sets differ"
                cells[tower, r, n, arm, m].append((t, miss, size, V, B))
                ntest = V.sum(1)
                for s_ in range(nspl):
                    v = V[s_]
                    rec = [tower, t, r, n, arm, m, s_, float(miss[s_][v].mean()), float(size[s_][v].mean()),
                           float((size[s_][v] >= 64).mean()), int(ntest[s_])]
                    for b in range(3):
                        vb = v & (B[s_] == b)
                        rec += [float(miss[s_][vb].mean()) if vb.any() else np.nan,
                                float(size[s_][vb].mean()) if vb.any() else np.nan, int(vb.sum())]
                    rows.append(rec)
    cols = ["tower", "scenario", "ranker", "n", "arm", "method", "split", "miss", "size", "full", "n_test"]
    for b in ("lt3", "3to6", "ge6"):
        cols += [f"miss_{b}", f"size_{b}", f"n_{b}"]
    df = pd.DataFrame(rows, columns=cols)
    if not SMOKE:
        df.to_csv(HERE / "results.csv.gz", index=False)
    log(f"per-split rows: {len(df)}")
    # ---- aggregate
    brng = np.random.default_rng(SEED_BASE)
    stats = {}

    def agg(key, b=None):
        parts = []
        for (t, miss, size, V, B) in cells[key]:
            Vb = V if b is None else (V & (B == b))
            parts.append((miss, Vb))
        if sum(V.sum() for _, V in parts) == 0:
            return None
        pt, lo, hi = boot_tower(parts, brng)
        se = ratio_mcse(parts)
        sz = sum(np.where(V, s, 0).sum() for (_, _, s, _, _), (_, V) in zip(cells[key], parts)) / sum(V.sum() for _, V in parts)
        full_ = sum(((s >= 64) & V).sum() for (_, _, s, _, _), (_, V) in zip(cells[key], parts)) / sum(V.sum() for _, V in parts)
        per_split = np.concatenate([np.where(V, M, 0).sum(1)[V.any(1)] / V.sum(1)[V.any(1)] for M, V in parts])
        return dict(miss=pt, lo=lo, hi=hi, se=se, size=sz, full=full_, p15=float((per_split > 0.15).mean()),
                    p20=float((per_split > 0.2).mean()), sd=float(per_split.std(ddof=1)), nsplit=len(per_split))

    for key in sorted(cells):
        stats[key] = agg(key)
        for b in range(3):
            stats[key + (b,)] = agg(key, b)
    log("aggregation done")
    # self-check: LOC in arm R is valid by construction (theorem) -> pooled miss must be near/below alpha
    loc_r = [stats[k] for k in stats if len(k) == 5 and k[4] == "LOC" and k[3] == "R"]
    pooled = np.mean([s["miss"] for s in loc_r])
    log(f"self-check: mean LOC miss over arm-R cells = {pooled:.4f}")
    if not SMOKE:
        assert pooled <= ALPHA + 0.01, "LOC arm R averaged miss well above alpha: likely a bug"
        assert all(s["miss"] <= ALPHA + 0.03 for s in loc_r), "a LOC arm-R cell far above alpha: likely a bug"

    _cells_ref.update(cells)
    text = summarize(stats, snr_info, order_notes, results)
    peak_parent = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    peak_child = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1e9
    worker_sum = sum(r[9] for r in results.values())
    runtime = time.time() - t_start
    text += (f"\nRuntime {runtime:.0f} s. Peak RSS parent {peak_parent:.2f} GB, largest worker {peak_child:.2f} GB, "
             f"sum of worker peaks {worker_sum:.2f} GB (upper bound on concurrent use {peak_parent + worker_sum:.2f} GB).\n")
    log(f"runtime {runtime:.0f} s; peak parent {peak_parent:.2f} GB; worker peaks sum {worker_sum:.2f} GB")
    print(text)
    if not SMOKE:
        (HERE / "summary.txt").write_text(text)
        (HERE / "run.log").write_text("\n".join(log_lines) + "\n")


def fmt(s):
    if s is None:
        return "n/a"
    return f"{s['miss']:.3f} [{s['lo']:.3f},{s['hi']:.3f}] se{s['se']:.3f} / {s['size']:5.1f} / {s['full']:.2f}"


def summarize(stats, snr_info, order_notes, results):
    T = list(GROUPS)
    out = ["E0 corrections re-analysis. MEASURED development data (scenarios 1,2,3,4,7; towers A={1,2}, B={3,4}, E={7}).",
           "DEVELOPMENT EVIDENCE ONLY (auditors already looked at these data). Locked 5,6,8,9 and College Ave not loaded.",
           f"alpha {ALPHA}; fit {F}; n in {NS}; splits lookup {SPLITS_LOOKUP}, transfer {SPLITS_TRANSFER}; "
           f"two-level bootstrap {BOOT} draws; model seeds {SEEDS}; source draws {SOURCE_DRAWS}.",
           "Fixes: F1 cross-fitted source quantities (transfer), F2 floor NORM, F3 2000 splits, F4 two-level CI.",
           "", "Time order (arm T):"] + ["  " + x for x in order_notes]
    out.append("\nCell format: miss [two-level 95% CI] seMC / mean list size (readings for C4/C8) / share of k=64")
    for arm in ARMS:
        for n in NS:
            out.append(f"\n=== arm {arm}, n = {n} ===")
            for r, methods in (("lookup", LIST_METHODS), ("transfer", LIST_METHODS), ("none", tuple(SEARCH_METHODS))):
                for m in methods:
                    out.append(f"  {r:8s} {m:4s} | " + " | ".join(f"{g}: {fmt(stats.get((g, r, n, arm, m)))}" for g in T))
    out.append("\nPer-split miss distribution (share of splits with miss > 0.15 / > 0.20; per-split SD)")
    for arm in ARMS:
        for n in NS:
            for r in RANKERS:
                for m in LIST_METHODS:
                    cells = [(g, stats.get((g, r, n, arm, m))) for g in T]
                    out.append(f"  {arm} n={n:2d} {r:8s} {m:4s} | " + " | ".join(
                        f"{g}: {s['p15']:.3f}/{s['p20']:.3f} sd{s['sd']:.3f} ({s['nsplit']})" if s else f"{g}: n/a"
                        for g, s in cells))
    out.append("\nSNR strata: per scenario (all rows) share of samples <3 / 3-6 / >=6 dB peak-over-floor "
               "(floor = the sample's weakest beam); beams within 1 dB of best, mean (median), raw vs floor-subtracted")
    for t, s in snr_info.items():
        out.append(f"  scenario {t}: shares {s['share'][0]:.3f}/{s['share'][1]:.3f}/{s['share'][2]:.3f}; median pof "
                   f"{s['pof_med']:.1f} dB; within-1dB raw {s['good_raw'][0]:.1f} ({s['good_raw'][1]:.0f}), "
                   f"floor-subtracted {s['good_sub'][0]:.1f} ({s['good_sub'][1]:.0f}); sequences {s['N']}, early half {s['n_early']}")
    for arm in ARMS:
        for n in NS:
            out.append(f"\nSNR-bin table, arm {arm}, n = {n}: miss [CI] se / size per bin {BINS}")
            for r, methods in (("lookup", LIST_METHODS), ("transfer", LIST_METHODS), ("none", tuple(SEARCH_METHODS))):
                for m in methods:
                    for g in T:
                        if (g, r, n, arm, m) not in stats or stats[g, r, n, arm, m] is None:
                            continue
                        out.append(f"  {r:8s} {m:4s} {g} | " + " | ".join(
                            f"{BINS[b]}: {fmt(stats.get((g, r, n, arm, m, b)))}" for b in range(3)))
    # test-sample bin shares per tower (lookup LOC cell, arm R n=9)
    out.append("\nTest-sample share per bin (arm R, n=9, lookup): " + "; ".join(
        f"{g}: " + "/".join(f"{_bin_share(stats, g, b):.3f}" for b in range(3)) for g in T))

    # ---- hypotheses
    out.append("\nHypotheses (development evidence; pass rules exactly as PROTOCOL.md §5)")
    a = ALPHA
    # H1
    per_r = {}
    for r in RANKERS:
        hits = []
        for g in T:
            s = stats[g, r, 9, "R", "BOR"]
            outside = not (a - 0.02 <= s["miss"] <= a + 0.02)
            excl = s["lo"] > a or s["hi"] < a
            if outside and excl:
                hits.append(f"{g} {s['miss']:.3f} [{s['lo']:.3f},{s['hi']:.3f}]")
        per_r[r] = hits
    both_fail = all(not v for v in per_r.values())
    h1 = all(per_r[r] for r in RANKERS)
    out.append(f"E0-H1 (K2) borrowed lacks per-site control: {'PASS' if h1 else 'FAIL'}; "
               + "; ".join(f"{r}: {v if v else 'none'}" for r, v in per_r.items())
               + (" -> K2 TRIGGERS (drop 'borrowed fails' from headline)" if both_fail else
                  " -> K2 does not trigger" if h1 else " -> only one ranker shows it; K2 does not trigger (not both fail)"))
    # H2
    bad = []
    for g in T:
        for r in RANKERS:
            for n in NS:
                s = stats.get((g, r, n, "R", "LOC"))
                if s and s["miss"] > a + 2 * s["se"]:
                    bad.append(f"{g}/{r}/n{n} {s['miss']:.3f} (bound {a + 2 * s['se']:.3f})")
    out.append(f"E0-H2 LOC marginally valid in arm R: {'PASS' if not bad else 'FAIL ' + '; '.join(bad)}")
    # H3
    bad = []
    for g in T:
        for r in RANKERS:
            s = stats.get((g, r, 9, "T", "LOC"))
            if s is None or s["miss"] > a + 0.02:
                bad.append(f"{g}/{r} " + (f"{s['miss']:.3f} [{s['lo']:.3f},{s['hi']:.3f}]" if s else "n/a"))
    out.append(f"E0-H3 validity survives time order (arm T, n=9): {'PASS' if not bad else 'FAIL; drift at ' + '; '.join(bad)}")
    # H4
    hits, det = [], []
    for g in T:
        s = stats.get((g, "lookup", 9, "R", "LOC", 2))
        if s is None:
            det.append(f"{g}: n/a")
            continue
        det.append(f"{g}: {s['miss']:.3f} [{s['lo']:.3f},{s['hi']:.3f}]")
        if s["miss"] > a + 0.03 and s["lo"] > a:
            hits.append(g)
    out.append(f"E0-H4 SNR-conditional failure (>=6 dB bin, lookup LOC, arm R n=9): {'PASS' if hits else 'FAIL'} "
               f"(towers meeting rule: {hits}; " + "; ".join(det) + ")")
    # H5
    ref = 0.8 ** 9
    bad, det = [], []
    for g in T:
        for r in RANKERS:
            s = stats[g, r, 9, "R", "LOC"]
            det.append(f"{g}/{r} {s['p20']:.3f}")
            if abs(s["p20"] - ref) > 0.04:
                bad.append(f"{g}/{r}")
    out.append(f"E0-H5 per-site spread matches Beta law (P(miss>0.2) within +-0.04 of {ref:.3f}): "
               f"{'PASS' if not bad else 'FAIL at ' + ', '.join(bad)} (" + "; ".join(det) + ")")
    # descriptive
    out.append("\nDescriptive: RW vs BOR (arm R, n=9): " + "; ".join(
        f"{g}/{r}: BOR {stats[g, r, 9, 'R', 'BOR']['miss']:.3f}/{stats[g, r, 9, 'R', 'BOR']['size']:.1f} "
        f"RW {stats[g, r, 9, 'R', 'RW']['miss']:.3f}/{stats[g, r, 9, 'R', 'RW']['size']:.1f}" for r in RANKERS for g in T))
    out.append("Descriptive: coarse search vs lists (arm R, n=9; miss / readings or list size): " + "; ".join(
        f"{g}: C4 {stats[g, 'none', 9, 'R', 'C4']['miss']:.3f}/{stats[g, 'none', 9, 'R', 'C4']['size']:.1f}, "
        f"C8 {stats[g, 'none', 9, 'R', 'C8']['miss']:.3f}/{stats[g, 'none', 9, 'R', 'C8']['size']:.1f}, "
        f"LOC-lookup {stats[g, 'lookup', 9, 'R', 'LOC']['miss']:.3f}/{stats[g, 'lookup', 9, 'R', 'LOC']['size']:.1f}, "
        f"NORM-lookup {stats[g, 'lookup', 9, 'R', 'NORM']['miss']:.3f}/{stats[g, 'lookup', 9, 'R', 'NORM']['size']:.1f}"
        for g in T))
    zero = []
    for g in T:
        for r in RANKERS:
            for n in NS:
                for arm in ARMS:
                    for (t, miss, size, V, B) in _cells_ref.get((g, r, n, arm, "NORM"), []):
                        z = ((size == 0) & V).sum()
                        if z:
                            zero.append(f"{g}/{r}/n{n}/{arm}/s{t}: {z / V.sum():.4f}")
    out.append("NORM lists of length 0 (floor(q*d) = 0; counted as misses): " + ("; ".join(zero) if zero else "none"))
    return "\n".join(out) + "\n"


_cells_ref = {}


def _bin_share(stats, g, b):
    s = _cells_ref.get((g, "lookup", 9, "R", "LOC"))
    if not s:
        return float("nan")
    num = sum(((B == b) & V).sum() for (_, _, _, V, B) in s)
    den = sum(V.sum() for (_, _, _, V, _) in s)
    return num / den


if __name__ == "__main__":
    main()
