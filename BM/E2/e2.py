"""E2: conformal K calibrated from censored top-N beam reports, and amortised probe cost.

Binding protocol: BM/E2/PROTOCOL.md (commit 8598c64), written before this code.
MEASURED DeepSense development scenarios 1, 2, 3, 4, 7 only (towers A={1,2}, B={3,4}, E={7}).
Development evidence only. Locked scenarios 5, 6, 8, 9 and College Ave are guarded (raise) and never loaded.

Method under study = E1 primary, frozen: B8 Set-B (every 8th beam), MLP-B ranker (cross-tower pretrain,
6-sweep last-layer fine-tune; seeds 0,1,2 by split; training settings as E1), conformal K, n = 49.
Code paths for loader, guard, ranker, fine-tune, served curve, scores, coarse search, conformal K and the
two-level bootstrap are imported from BM/E1/e1.py (not edited). The split design is copied from e1.designs
with n = 49 only.

Censored score (protocol section 2). Each calibration sweep reports its top-N beams of all 64 (N in 1,2,4)
with differential RSRP d_i = P_best,dB - P_i,dB quantised to bins [m q, (m+1) q) (q = 1, 2 dB; q = 0 is
unquantised). Certified good = reported best beam, plus reported beams with (m+1) q <= x (q = 0: d_i <= x).
S_c = 0 if a Set-B beam is certified, else the 1-based rank (MLP-B order over non-B beams) of the first
certified non-B beam. S_c >= S (full-information E1 score) is checked on every calibration sweep.
Test requests are always evaluated with the full measured powers (miss = served < max * 10^(-x/10)).

Amortised readings (section 3): (1 - p) R + p 64, p = 49 / H, H in 500, 1000, 2000 (primary), 5000.

Run: python3 BM/E2/e2.py            (full run; writes results.csv.gz, summary.txt, run.log in BM/E2/)
     python3 BM/E2/e2.py --smoke    (tiny run; writes nothing in BM/E2/)
"""
import math
import os
import resource
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "BM" / "E1"))
import e1  # noqa: E402  (installs the development-only guard on calibrate.load at import)

calibrate = e1.calibrate
if calibrate.load is not e1.guarded_load:
    raise RuntimeError("E2 guard: E1 guard not installed")

SMOKE = "--smoke" in sys.argv
GROUPS = e1.GROUPS
TOWERS = e1.TOWERS
SEED_BASE = 99_000
F = 6
N_CAL = 49
ALPHAS = (0.10, 0.05, 0.02)
XS = (1, 2, 3)
REPORT_N = (1, 2, 4)
QS = (0, 1, 2)
HS = (500, 1000, 2000, 5000)
H_PRIMARY = 2000
ARMS = ("R", "T")
B = e1.SETB["B8"]
NONB = np.setdiff1d(np.arange(64), B)
M = len(NONB)
MODEL_SEEDS = e1.MODEL_SEEDS
COARSE = {"C4": e1.COARSE["C4"], "C8": e1.COARSE["C8"]}
NOMINAL_READS = {"C4": 20, "C8": 16}
SPLITS = int(os.environ.get("E2_SPLITS", 6 if SMOKE else 1000))
BOOT = 50 if SMOKE else 1000
PRE_STEPS = 300 if SMOKE else 4000  # E1 full-run setting (e1.PRE_STEPS = 4000)
CHUNK = 25
CENS = [f"N{n}q{q}" for n in REPORT_N for q in QS]
METHODS = ["FULL"] + CENS
PRIMARY_C = "N4q2"
COLS = (["n", "reads", "m1", "m2", "m3"] + [f"m{x}_b{b}" for x in XS for b in range(3)]
        + ["n_b0", "n_b1", "n_b2"])
CI = {c: j for j, c in enumerate(COLS)}
BINS = e1.BINS


def parse(meth):
    return int(meth[1]), int(meth[3])


# ------------------------------------------------------------------ censored report
def report_parts(power):
    """Top-4 beam indices of all 64 (descending power) and their differential RSRP in dB (best = 0)."""
    top = np.argsort(-power, axis=1, kind="stable")[:, :max(REPORT_N)]
    pt = np.take_along_axis(power, top, 1)
    d = 10 * np.log10(power.max(1, keepdims=True) / pt)
    return top, d


def certified(d, nrep, q, x):
    """Certified-good mask over the top-max(REPORT_N) report slots, for a top-nrep report at step q dB."""
    c = np.zeros(d.shape, bool)
    c[:, 0] = True  # reported best beam
    if q == 0:
        ok = d <= x
    else:
        m = np.floor(d / q)
        ok = (m + 1) * q <= x
    c[:, 1:nrep] = ok[:, 1:nrep]
    return c


def pos64(order):
    """pos[:, beam] = 0 for Set-B beams, 1-based rank in `order` (positions into NONB) for non-B beams."""
    n = order.shape[0]
    pos = np.zeros((n, 64), np.int64)
    rk = np.empty_like(order)
    np.put_along_axis(rk, order, np.arange(1, M + 1)[None].repeat(n, 0), 1)
    pos[:, NONB] = rk
    return pos


def censored_score(pos, top, cert):
    """S_c = min over certified reported beams of pos (0 if a certified beam is in Set-B)."""
    pt = np.take_along_axis(pos, top, 1)
    return np.where(cert, pt, 10 ** 6).min(1)


def full_score_from_pos(pos, good):
    return np.where(good, pos, 10 ** 6).min(1)


def self_check():
    e1.self_check()  # guard raises for 5,6,8,9,32-34; conf_K; scores; coarse; batched fine-tune; bootstrap
    for i in (5, 6, 8, 9, 32):
        try:
            calibrate.load(i)
        except RuntimeError:
            pass
        else:
            raise RuntimeError("E2 guard failed")
    # quantisation / certification toy: x = 1
    d = np.array([[0.0, 0.3, 0.99, 1.0], [0.0, 1.5, 2.0, 0.0]])
    assert certified(d, 4, 0, 1).tolist() == [[True, True, True, True], [True, False, False, True]]
    assert certified(d, 4, 1, 1).tolist() == [[True, True, True, False], [True, False, False, True]]
    assert certified(d, 4, 2, 1).tolist() == [[True, False, False, False], [True, False, False, False]]
    assert certified(d, 2, 0, 1).tolist() == [[True, True, False, False], [True, False, False, False]]
    assert certified(d, 1, 0, 3).tolist() == [[True, False, False, False]] * 2
    assert certified(d, 4, 2, 2).tolist() == [[True, True, True, True], [True, True, False, True]]
    # S_c on a toy profile: order = ascending index over non-B beams
    P = np.full((2, 64), 0.01)
    P[0, 20], P[0, 3], P[0, 16] = 1.0, 0.9, 0.85  # best non-B 20; 3 within 1 dB (rank 3); B beam 16 at 0.71 dB
    P[1, 30], P[1, 29], P[1, 1] = 1.0, 0.95, 0.5
    order = np.tile(np.arange(M), (2, 1))
    pos = pos64(order)
    assert pos[0, 16] == 0 and pos[0, 1] == 1 and pos[0, 3] == 3 and pos[0, 20] == int(np.flatnonzero(NONB == 20)[0]) + 1
    top, dd = report_parts(P)
    assert top[0, :3].tolist() == [20, 3, 16]
    sc = censored_score(pos, top, certified(dd, 4, 0, 1))
    assert sc.tolist() == [0, pos[1, 29]], sc  # s0: B beam 16 certified -> 0; s1: 29 (0.22 dB) certified, 1 (3 dB) not
    sc = censored_score(pos, top, certified(dd, 1, 0, 1))
    assert sc.tolist() == [pos[0, 20], pos[1, 30]]
    cm = e1.served_curve(P, B, NONB, order)
    thr = P.max(1) * 10 ** -0.1
    S = e1.scores(cm, thr)
    assert np.array_equal(S, full_score_from_pos(pos, P >= thr[:, None]))
    # lemma on random profiles and random orders, every configuration
    rng = np.random.default_rng(5)
    P = rng.random((2000, 64)) ** 4 + 1e-3
    order = np.argsort(rng.random((2000, M)), 1)
    pos = pos64(order)
    cm = e1.served_curve(P, B, NONB, order)
    top, dd = report_parts(P)
    for x in XS:
        thr = P.max(1) * 10 ** (-x / 10)
        S = e1.scores(cm, thr)
        assert np.array_equal(S, full_score_from_pos(pos, P >= thr[:, None]))
        good_top = np.take_along_axis(P, top, 1) >= thr[:, None]
        for meth in CENS:
            nr, q = parse(meth)
            c = certified(dd, nr, q, x)
            assert not (c & ~good_top).any()
            assert (censored_score(pos, top, c) >= S).all()
    # amortised formula
    assert abs(amort(16.0, 2000) - (1 - 49 / 2000) * 16 - 49 / 2000 * 64) < 1e-12


def amort(R, H):
    p = N_CAL / H
    return (1 - p) * R + p * 64


# ------------------------------------------------------------------ split design (copied from e1.designs, n = 49 only)
def designs(seq_key, seq_list, early, rng, arm):
    pool = np.array(seq_list if arm == "R" else [s for s in seq_list if s in early])
    perm = rng.permutation(pool)
    fit_seqs = perm[:F]
    fit = np.array([rng.choice(np.flatnonzero(seq_key == s)) for s in fit_seqs])
    c = math.ceil(N_CAL / 3)
    cal_seqs = perm[F:F + c]
    picks = [rng.choice(np.flatnonzero(seq_key == s), min(3, int((seq_key == s).sum())), replace=False)
             for s in cal_seqs]
    cand = np.concatenate(picks)
    if len(cand) < N_CAL:
        raise RuntimeError(f"calibration pool too small: {len(cand)} < {N_CAL}")
    cal = rng.choice(cand, N_CAL, replace=False)
    if arm == "R":
        test_seqs = perm[F + c:]
    else:
        test_seqs = np.array([s for s in seq_list if s not in early])
    test = np.flatnonzero(np.isin(seq_key, test_seqs))
    assert not set(seq_key[cal]) & set(test_seqs) and not set(fit_seqs) & set(test_seqs)
    assert not set(fit_seqs) & set(seq_key[cal])
    return fit, cal, test


# ------------------------------------------------------------------ tower worker
def run_tower(g):
    torch.set_num_threads(1)
    calibrate.load = e1.guarded_load
    t0 = time.time()
    msgs = []

    def log(s):
        msgs.append(f"[tower {g} {time.time() - t0:6.0f} s] {s}")
        print(msgs[-1], flush=True)

    scen = GROUPS[g]
    parts = [calibrate.load(i) for i in scen]
    xy = np.concatenate([p[0] for p in parts])
    power = np.concatenate([p[1] for p in parts]).astype(np.float64)
    scen_of = np.concatenate([np.full(len(p[1]), i) for p, i in zip(parts, scen)])
    sl = np.concatenate([np.full(len(p[1]), j) for j, p in enumerate(parts)])
    raw_seq = np.concatenate([p[2] for p in parts])
    seq_key = scen_of * 10_000 + raw_seq
    seq_list = np.unique(seq_key)
    seq_col = np.searchsorted(seq_list, seq_key)
    Nq = len(seq_list)
    early = set()
    for i in scen:
        s_i = np.unique(seq_key[scen_of == i])
        early |= set(s_i[: int(math.ceil(len(s_i) / 2))].tolist())
    N = len(power)
    pmax = power.max(1)
    thr = {x: pmax * 10 ** (-x / 10) for x in XS}
    good = {x: power >= thr[x][:, None] for x in XS}
    _, binrow = e1.snr_bins(power)
    top, dtop = report_parts(power)
    good_top = {x: np.take_along_axis(power, top, 1) >= thr[x][:, None] for x in XS}
    cert = {(meth, x): certified(dtop, *parse(meth), x) for meth in CENS for x in XS}
    log(f"loaded scenarios {scen}: {N} samples, {Nq} sequences, early half {len(early)} sequences")
    for x in XS:
        log(f"x={x} dB: share of samples with best beam in Set-B {np.isin(power.argmax(1), B).mean():.3f}; "
            "mean certified beams (all samples) " + ", ".join(
                f"{m} {cert[m, x].sum(1).mean():.2f}" for m in CENS) + f"; mean true good beams {good[x].sum(1).mean():.2f}")

    # ranker: MLP-B on B8, cross-tower pretrain (E1 settings), seeds 0,1,2
    src = [i for h, s in GROUPS.items() if h != g for i in s]
    assert not set(src) & set(scen)
    sdata = [calibrate.load(i) for i in src]
    sxy = np.concatenate([d[0] for d in sdata])
    spow = np.concatenate([d[1] for d in sdata])
    sy = spow.argmax(1)
    feats, W0b0 = {}, {}
    Xs = e1.inputs(spow, sxy, B, False)
    Xt = torch.tensor(e1.inputs(power, xy, B, False))
    for sd in MODEL_SEEDS:
        m = e1.pretrain(Xs, sy, sd, steps=PRE_STEPS)
        with torch.no_grad():
            feats[sd] = m[:-1](Xt).numpy()
            acc = float((m(torch.tensor(Xs)).argmax(1).numpy() == sy).mean())
            tacc = float((m(Xt).argmax(1).numpy() == power.argmax(1)).mean())
        W0b0[sd] = (m[-1].weight.detach().T.clone(), m[-1].bias.detach().clone())
        log(f"pretrained B8 MLP-B seed {sd} on {src} ({len(sy)} samples, {PRE_STEPS} steps): source top-1 "
            f"{acc:.3f}, target top-1 before fine-tune {tacc:.3f}")

    coarse = {name: e1.coarse_served(power, s, h) for name, (s, h, _) in COARSE.items()}
    for name, (sv, rd) in coarse.items():
        log(f"coarse {name}: readings mean {rd.mean():.2f} (nominal {NOMINAL_READS[name]})")

    cfgs = []
    for arm in ARMS:
        for meth in METHODS:
            for a in ALPHAS:
                for x in XS:
                    cfgs.append((arm, meth, a, x))
        for name in COARSE:
            cfgs.append((arm, name, -1.0, 1))
    cidx = {c: j for j, c in enumerate(cfgs)}
    nsc = len(scen)
    sums = np.zeros((len(cfgs), SPLITS, nsc, len(COLS)))
    Kval = np.full((len(cfgs), SPLITS), -1, np.int16)
    missq = np.zeros((len(cfgs), SPLITS, Nq), np.int16)
    cntq = {arm: np.zeros((SPLITS, Nq), np.int16) for arm in ARMS}
    # censoring diagnostics per (arm, meth, x): checked, S_c<S violations, cert-not-good violations, S_c>S, sum(S_c-S)
    diag = {(arm, meth, x): np.zeros(5, np.int64) for arm in ARMS for meth in CENS for x in XS}
    fullcheck = {"S_pos_mismatch": 0, "conf_S_eq": 0}
    cert_not_good_all = {(meth, x): int((cert[meth, x] & ~good_top[x]).sum()) for meth in CENS for x in XS}

    des = {}
    for arm in ARMS:
        for s in range(SPLITS):
            rng = np.random.default_rng([SEED_BASE + s, TOWERS.index(g), ARMS.index(arm)])
            des[arm, s] = designs(seq_key, seq_list, early, rng, arm)
    onehot = np.eye(nsc)[sl]
    log(f"designs ready; configs {len(cfgs)}")

    def metric_block(test, served, reads):
        m = [served < thr[x][test] for x in XS]
        reads = np.broadcast_to(reads, served.shape).astype(float)
        bb = [binrow[test] == b for b in range(3)]
        cols = [np.ones_like(served), reads, *m]
        cols += [m[xi] & bb[b] for xi in range(3) for b in range(3)] + bb
        return np.column_stack(cols).astype(float), m

    def record(cfg, s, test, V, own_miss, K):
        j = cidx[cfg]
        sums[j, s] = onehot[test].T @ V
        Kval[j, s] = K
        missq[j, s] = np.bincount(seq_col[test], weights=own_miss, minlength=Nq).astype(np.int16)

    for arm in ARMS:
        for s in range(SPLITS):
            _, cal, test = des[arm, s]
            cntq[arm][s] = np.bincount(seq_col[test], minlength=Nq)
            for name in COARSE:
                sv, rd = coarse[name]
                V, m = metric_block(test, sv[test], rd[test])
                record((arm, name, -1.0, 1), s, test, V, m[0], -1)
    log("coarse baselines recorded")

    for arm in ARMS:
        tr = time.time()
        fits = np.stack([des[arm, s][0] for s in range(SPLITS)])
        seeds = np.array([MODEL_SEEDS[s % 3] for s in range(SPLITS)])
        Wf = np.zeros((SPLITS, 128, 64), np.float32)
        bf = np.zeros((SPLITS, 64), np.float32)
        for sd in MODEL_SEEDS:
            sel = np.flatnonzero(seeds == sd)
            H = feats[sd][fits[sel]]
            y = power[fits[sel]].argmax(-1)
            Wf[sel], bf[sel] = e1.finetune_batched(H, y, *W0b0[sd])
        log(f"arm {arm} fine-tune done ({time.time() - tr:.0f} s)")
        for s in range(SPLITS):
            _, cal, test = des[arm, s]
            lg = feats[MODEL_SEEDS[s % 3]] @ Wf[s] + bf[s]
            order = np.argsort(-lg[:, NONB], axis=1, kind="stable")
            cm = e1.served_curve(power, B, NONB, order)
            pos_c = pos64(order[cal])
            cmt = cm[test]
            cache = {}

            def get(K):
                if K not in cache:
                    cache[K] = metric_block(test, cmt[:, K], len(B) + K)
                return cache[K]

            for x in XS:
                Sx = e1.scores(cm, thr[x])
                S_cal = Sx[cal]
                if not np.array_equal(S_cal, full_score_from_pos(pos_c, good[x][cal])):
                    fullcheck["S_pos_mismatch"] += 1
                scal = {"FULL": S_cal}
                for meth in CENS:
                    c = cert[meth, x][cal]
                    sc = censored_score(pos_c, top[cal], c)
                    dg = diag[arm, meth, x]
                    dg[0] += len(cal)
                    dg[1] += int((sc < S_cal).sum())
                    dg[2] += int((c & ~good_top[x][cal]).sum())
                    dg[3] += int((sc > S_cal).sum())
                    dg[4] += int((sc - S_cal).sum())
                    scal[meth] = sc
                for meth in METHODS:
                    for a in ALPHAS:
                        K = e1.conf_K(scal[meth], a, M)
                        V, m = get(K)
                        own = m[XS.index(x)]
                        if s < 3 and not np.array_equal(own, Sx[test] > K):
                            fullcheck["conf_S_eq"] += 1
                        record((arm, meth, a, x), s, test, V, own, K)
            if (s + 1) % 250 == 0:
                log(f"arm {arm}: {s + 1} splits ({time.time() - tr:.0f} s)")

    stats = {}
    brng = np.random.default_rng([SEED_BASE, TOWERS.index(g), 7])
    for arm, Cn in cntq.items():
        for level in list(scen) + ["tower:" + g]:
            cols = np.flatnonzero(seq_list // 10_000 == level) if not isinstance(level, str) else np.arange(Nq)
            cols = cols[Cn[:, cols].sum(0) > 0]
            Nmat = Cn[:, cols].astype(np.float64)
            C, W = e1.boot_draws(SPLITS, len(cols), brng, BOOT)
            for cfg in cfgs:
                if cfg[0] != arm:
                    continue
                j = cidx[cfg]
                Mm = missq[j][:, cols].astype(np.float64)
                pt, lo, hi = e1.boot(Mm, Nmat, C, W)
                a_, b_ = Mm.sum(1), Nmat.sum(1)
                # pooled mean readings at this level
                if isinstance(level, str):
                    rs = sums[j][:, :, CI["reads"]].sum(1)
                    ns_ = sums[j][:, :, CI["n"]].sum(1)
                else:
                    k = scen.index(level)
                    rs, ns_ = sums[j][:, k, CI["reads"]], sums[j][:, k, CI["n"]]
                stats[level, cfg] = dict(miss=pt, lo=lo, hi=hi, se=e1.ratio_mcse(a_, b_), reads=rs.sum() / ns_.sum(),
                                         K_mean=float(Kval[j].mean()),
                                         p_over=float(np.mean(a_ / b_ > cfg[2] + 0.02)) if cfg[2] > 0 else np.nan)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    log(f"bootstrap done; peak RSS {peak:.2f} GB; checks {fullcheck}")
    return dict(g=g, scen=scen, cfgs=cfgs, sums=sums, K=Kval, stats=stats, msgs=msgs, diag=diag,
                fullcheck=fullcheck, cert_not_good_all=cert_not_good_all, runtime=time.time() - t0, peak=peak,
                nseq=Nq, nsamp=N)


# ------------------------------------------------------------------ main
def main():
    t_start = time.time()
    log_lines = []

    def log(s):
        line = f"[{time.time() - t_start:7.0f} s] {s}"
        print(line, flush=True)
        log_lines.append(line)

    self_check()
    log("self-checks passed (E1 self-checks incl. guard raises for 5,6,8,9,32-34; certification/quantisation toy; "
        "S_c toy; S from served curve == S from rank positions; lemma S_c >= S and certified subset of good on 2000 "
        "random profiles x all configs; amortised formula)")
    log(f"SMOKE={SMOKE}; splits {SPLITS}; bootstrap {BOOT}; pretrain {PRE_STEPS} steps lr {e1.PRE_LR} batch "
        f"{e1.PRE_BATCH}; fine-tune {e1.FT_STEPS} steps lr {e1.FT_LR} full batch; seed base {SEED_BASE}")
    ctx = get_context("spawn")
    res = {}
    with ProcessPoolExecutor(max_workers=3, mp_context=ctx) as ex:
        futs = {g: ex.submit(run_tower, g) for g in TOWERS}
        for g, f in futs.items():
            res[g] = f.result()
            for m in res[g]["msgs"]:
                log_lines.append("   " + m)
            log(f"tower {g} done in {res[g]['runtime']:.0f} s, worker peak RSS {res[g]['peak']:.2f} GB")

    frames = []
    for g, R in res.items():
        cf = pd.DataFrame(R["cfgs"], columns=["arm", "method", "alpha", "x"])
        S = R["sums"]
        nc, ns, nsc, _ = S.shape
        for j, t in enumerate(R["scen"]):
            A = S[:, :, j, :]
            nn = A[..., CI["n"]]
            df = cf.loc[np.repeat(np.arange(nc), ns)].reset_index(drop=True)
            df.insert(0, "scenario", t)
            df.insert(0, "tower", g)
            df["split"] = np.tile(np.arange(ns), nc)
            df["K"] = R["K"].reshape(-1)
            df["n_test"] = nn.reshape(-1).astype(int)
            for c in ("reads", "m1", "m2", "m3"):
                df[c] = (A[..., CI[c]] / np.maximum(nn, 1)).reshape(-1)
            for b in range(3):
                df[f"n_b{b}"] = A[..., CI[f"n_b{b}"]].reshape(-1).astype(int)
                num = np.select([df.x == x for x in XS], [A[..., CI[f"m{x}_b{b}"]].reshape(-1) for x in XS])
                df[f"miss_own_b{b}"] = np.where(df[f"n_b{b}"] > 0, num / np.maximum(df[f"n_b{b}"], 1), np.nan)
            frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df["miss_own"] = np.select([df.x == 1, df.x == 2, df.x == 3], [df.m1, df.m2, df.m3])
    log(f"per-split rows {len(df)}")
    if SMOKE and os.environ.get("E2_SMOKE_CSV"):
        df.to_csv(os.environ["E2_SMOKE_CSV"], index=False, float_format="%.4g")
    if not SMOKE:
        df.to_csv(HERE / "results.csv.gz", index=False, float_format="%.4g")
        mb = (HERE / "results.csv.gz").stat().st_size / 1e6
        log(f"results.csv.gz {mb:.1f} MB")

    text = summarize(df, res)
    peak_parent = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    wsum = sum(r["peak"] for r in res.values())
    runtime = time.time() - t_start
    text += (f"\nRuntime {runtime:.0f} s ({runtime / 60:.1f} min). Peak RSS parent {peak_parent:.2f} GB; worker peaks "
             f"{', '.join(f'{g} {r['peak']:.2f}' for g, r in res.items())} GB (concurrent upper bound "
             f"{peak_parent + wsum:.2f} GB).\n")
    log(f"runtime {runtime:.0f} s; peak parent {peak_parent:.2f} GB; worker peaks sum {wsum:.2f} GB; "
        f"concurrent upper bound {peak_parent + wsum:.2f} GB")
    print(text)
    if not SMOKE:
        (HERE / "summary.txt").write_text(text)
        (HERE / "run.log").write_text("\n".join(log_lines) + "\n")


def pooled_bins(df):
    """Pooled own-x miss per SNR bin and test share per bin, per (scenario, arm, method, alpha, x)."""
    tmp = df[["scenario", "arm", "method", "alpha", "x"]].copy()
    for b in range(3):
        tmp[f"n_b{b}"] = df[f"n_b{b}"]
        tmp[f"o_b{b}"] = (df[f"miss_own_b{b}"] * df[f"n_b{b}"]).fillna(0)
    tmp["w"] = df.n_test
    sm = tmp.groupby(["scenario", "arm", "method", "alpha", "x"], sort=False).sum()
    out = {}
    for idx, row in sm.iterrows():
        out[idx] = {f"own_b{b}": (row[f"o_b{b}"] / row[f"n_b{b}"] if row[f"n_b{b}"] else np.nan) for b in range(3)}
        out[idx].update({f"share_b{b}": row[f"n_b{b}"] / row.w for b in range(3)})
    return out


def summarize(df, res):
    stats = {}
    for R in res.values():
        stats.update(R["stats"])
    scen_all = [t for R in res.values() for t in R["scen"]]

    def st(level, arm="R", meth=PRIMARY_C, a=0.02, x=1):
        return stats[level, (arm, meth, a, x)]

    def co(level, name, arm="R"):
        return stats[level, (arm, name, -1.0, 1)]

    out = ["E2 censored-report calibration and amortised probe cost. MEASURED development data (scenarios 1,2,3,4,7;",
           "towers A={1,2}, B={3,4}, E={7}). DEVELOPMENT EVIDENCE ONLY. Locked 5,6,8,9 and College Ave not loaded.",
           f"Method: E1 primary frozen (B8 Set-B, MLP-B cross-tower pretrain + 6-sweep fine-tune, conformal K, n={N_CAL}).",
           f"Splits {SPLITS} per (tower, arm); seed base {SEED_BASE}; two-level bootstrap {BOOT} draws; alpha {ALPHAS} "
           f"(0.02 primary); x {XS} (1 primary); reports N {REPORT_N} x q {QS} dB; primary censored {PRIMARY_C}.",
           "FULL = full-information E1 score in the same splits. Calibration at tower level; results per scenario.",
           "Miss = served beam more than x dB below the best of 64 (full measured powers at test). Readings = 8 + K.",
           f"Amortised readings = (1 - p) R + p 64, p = {N_CAL}/H; C4 = 20, C8 = 16 at every H.", ""]

    out.append("=== Self-checks / data notes ===")
    tot_viol, tot_cng, tot_chk = 0, 0, 0
    for g, R in res.items():
        out.append(f"  tower {g}: {R['nsamp']} samples, {R['nseq']} sequences; checks {R['fullcheck']}; "
                   f"certified-not-good over ALL samples (all configs, x): {sum(R['cert_not_good_all'].values())}")
        out += ["    " + m.split("] ", 1)[1] for m in R["msgs"] if "pretrained" in m or "coarse " in m or "x=" in m]
        for k, v in R["diag"].items():
            tot_chk += v[0]
            tot_viol += v[1]
            tot_cng += v[2]
    out.append(f"E2-H5 lemma check over all calibration sweeps (towers x arms x splits x N x q x x): checked {tot_chk}, "
               f"S_c < S violations {tot_viol}, certified-but-not-good beams {tot_cng}")
    out.append("\n=== Censoring diagnostics on calibration sweeps (share S_c > S; mean S_c - S), per tower and x ===")
    for g, R in res.items():
        for arm in ARMS:
            for x in XS:
                out.append(f"  tower {g} arm {arm} x{x}: " + "; ".join(
                    f"{m} {R['diag'][arm, m, x][3] / R['diag'][arm, m, x][0]:.3f}/{R['diag'][arm, m, x][4] / R['diag'][arm, m, x][0]:.2f}"
                    for m in CENS))

    def row(level, arm, meth, a=0.02, x=1):
        s = st(level, arm, meth, a, x)
        return (f"miss {s['miss']:.4f} [{s['lo']:.4f},{s['hi']:.4f}] se{s['se']:.4f} | reads {s['reads']:5.2f} | "
                f"K {s['K_mean']:5.2f} | P(split miss>a+.02) {s['p_over']:.3f}")

    for arm in ARMS:
        out.append(f"\n=== Key table arm {arm}, alpha 0.02, x 1 dB: per scenario (two-level 95% CI, MC SE) ===")
        for t in scen_all:
            out.append(f"scenario {t} (tower {e1.tower_of(t)})")
            for meth in METHODS:
                out.append(f"  {meth:5s} {row(t, arm, meth)}")
            for name in COARSE:
                s = co(t, name, arm)
                out.append(f"  {name:5s} miss {s['miss']:.4f} [{s['lo']:.4f},{s['hi']:.4f}] | reads {s['reads']:5.2f}")
        out.append(f"--- tower level (calibration level), arm {arm}, alpha 0.02, x 1 ---")
        for g in res:
            for meth in METHODS:
                out.append(f"  tower {g} {meth:5s} {row('tower:' + g, arm, meth)}")

    out.append("\n=== Compact: miss / mean readings, arm R, alpha 0.02, x 1 ===")
    out.append("  method | " + " | ".join(f"s{t}" for t in scen_all))
    for meth in METHODS:
        out.append(f"  {meth:5s} | " + " | ".join(f"{st(t, 'R', meth)['miss']:.4f}/{st(t, 'R', meth)['reads']:5.2f}"
                                              for t in scen_all))
    for name in COARSE:
        out.append(f"  {name:5s} | " + " | ".join(f"{co(t, name)['miss']:.4f}/{co(t, name)['reads']:5.2f}"
                                              for t in scen_all))

    out.append("\n=== Amortised mean readings per request, arm R, alpha 0.02, x 1: (1-p)R + 64p, p = 49/H ===")
    out.append("  (descriptive amortised miss = (1-p) * operational miss, probes being full sweeps; in brackets)")
    for t in scen_all:
        out.append(f"scenario {t}: C4 20.00 (miss {co(t, 'C4')['miss']:.4f}), C8 16.00 (miss {co(t, 'C8')['miss']:.4f})")
        for meth in METHODS:
            s = st(t, "R", meth)
            out.append(f"  {meth:5s} R {s['reads']:5.2f} | " + " | ".join(
                f"H{H} {amort(s['reads'], H):5.2f} [{(1 - N_CAL / H) * s['miss']:.4f}]" for H in HS))

    # hypotheses
    out.append("\n=== Hypotheses (development evidence; pass rules exactly as PROTOCOL.md section 5) ===")
    bad, det = [], []
    for g in res:
        s = st("tower:" + g)
        b_ = 0.02 + 2 * s["se"]
        ok = s["miss"] <= b_
        det.append(f"tower {g}: miss {s['miss']:.4f} [{s['lo']:.4f},{s['hi']:.4f}] vs bound {b_:.4f} -> {'ok' if ok else 'no'}")
        if not ok:
            bad.append(g)
    out.append(f"E2-H1 censored calibration valid (N4q2, arm R, tower level): {'PASS' if not bad else 'FAIL at ' + ', '.join(bad)}")
    out += ["    " + x for x in det]
    h2, det = 0, []
    for t in scen_all:
        c, f = st(t), st(t, "R", "FULL")
        ok = c["reads"] - f["reads"] <= 2.0
        h2 += ok
        det.append(f"s{t}: reads N4q2 {c['reads']:.2f} - FULL {f['reads']:.2f} = {c['reads'] - f['reads']:.2f} -> {'ok' if ok else 'no'}")
    out.append(f"E2-H2 censoring costs little (<= 2.0 readings in >= 3/5): {'PASS' if h2 >= 3 else 'FAIL'} ({h2}/5)")
    out += ["    " + x for x in det]
    h3, det = 0, []
    for t in scen_all:
        c = st(t)
        am = amort(c["reads"], H_PRIMARY)
        ok = am < 20 and c["miss"] <= 0.03
        h3 += ok
        det.append(f"s{t}: amortised reads (H={H_PRIMARY}) {am:.2f} (<20?), miss {c['miss']:.4f} (<=0.03?) -> {'ok' if ok else 'no'}")
    out.append(f"E2-H3 including probes still cheaper than C4 (>= 3/5): {'PASS' if h3 >= 3 else 'FAIL'} ({h3}/5)")
    out += ["    " + x for x in det]
    bad, det = [], []
    for g in res:
        s = st("tower:" + g, "T")
        ok = s["miss"] <= 0.04
        det.append(f"tower {g}: arm T miss {s['miss']:.4f} [{s['lo']:.4f},{s['hi']:.4f}] reads {s['reads']:.2f} -> {'ok' if ok else 'no'}")
        if not ok:
            bad.append(g)
    out.append(f"E2-H4 order shift (N4q2, arm T, every tower miss <= 0.04): {'PASS' if not bad else 'FAIL at ' + ', '.join(bad)}")
    out += ["    " + x for x in det]
    out.append(f"E2-H5 lemma S_c >= S on 100% of calibration sweeps, every config: "
               f"{'PASS' if tot_viol == 0 and tot_cng == 0 else 'FAIL'} ({tot_viol} violations of {tot_chk}; "
               f"certified-not-good {tot_cng})")
    out.append("  Per-scenario (descriptive) N4q2 arm R miss vs alpha + 2 SE: " + "; ".join(
        f"s{t} {st(t)['miss']:.4f} vs {0.02 + 2 * st(t)['se']:.4f}" for t in scen_all))

    viol = []
    for g, R in res.items():
        for (lv, c), v in R["stats"].items():
            if isinstance(lv, str) and c[0] == "R" and c[2] > 0 and v["miss"] > c[2] + 3 * v["se"] + 0.005:
                viol.append(f"{g} {c[1:]} {v['miss']:.4f}")
    out.append(f"\nSelf-check: arm-R conformal cells at tower level with miss > alpha + 3 SE + 0.005: {len(viol)}"
               + (" -> " + "; ".join(viol[:30]) if viol else ""))

    out.append("\n=== Descriptive grid: miss at own x / mean readings, per scenario ===")
    for arm in ARMS:
        for meth in METHODS:
            for a in ALPHAS:
                for x in XS:
                    out.append(f"  {arm} {meth:5s} a{a:.2f} x{x} | " + " | ".join(
                        f"s{t} {st(t, arm, meth, a, x)['miss']:.4f}/{st(t, arm, meth, a, x)['reads']:5.2f}" for t in scen_all))
        for name in COARSE:
            out.append(f"  {arm} {name:5s} coarse   | " + " | ".join(
                f"s{t} {co(t, name, arm)['miss']:.4f}/{co(t, name, arm)['reads']:5.2f}" for t in scen_all))
    out.append("\n=== Descriptive grid at tower level: miss / readings ===")
    for arm in ARMS:
        for meth in METHODS:
            for a in ALPHAS:
                for x in XS:
                    out.append(f"  {arm} {meth:5s} a{a:.2f} x{x} | " + " | ".join(
                        f"{g} {st('tower:' + g, arm, meth, a, x)['miss']:.4f}/{st('tower:' + g, arm, meth, a, x)['reads']:5.2f}"
                        for g in res))

    out.append("\n=== Amortised readings, all alphas, arm R, x 1 (H 500/1000/2000/5000) ===")
    for t in scen_all:
        for meth in METHODS:
            out.append(f"  s{t} {meth:5s} " + " | ".join(
                f"a{a:.2f} " + "/".join(f"{amort(st(t, 'R', meth, a)['reads'], H):.2f}" for H in HS) for a in ALPHAS))

    PB = pooled_bins(df)
    out.append("\n=== SNR strata (peak-over-floor <3 / 3-6 / >=6 dB): own-x miss per bin (test share), alpha .02 x1 ===")
    for t in scen_all:
        for arm in ARMS:
            for meth in ("FULL", PRIMARY_C, "C4", "C8"):
                a = -1.0 if meth in COARSE else 0.02
                p = PB[(t, arm, meth, a, 1)]
                out.append(f"  s{t} {arm} {meth:5s} | " + " | ".join(
                    f"{BINS[b]}: {p[f'own_b{b}']:.4f} ({p[f'share_b{b}']:.3f})" for b in range(3)))
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()
