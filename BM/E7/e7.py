"""E7: report-error sensitivity of censored calibration (A), pooled multi-site baseline (B), overhead model (C).

Binding protocol: BM/E7/PROTOCOL.md (commit 53edfb0), written before this code.
MEASURED DeepSense development scenarios 1, 2, 3, 4, 7 only (towers A={1,2}, B={3,4}, E={7}).
Development evidence only. Locked scenarios 5, 6, 8, 9 and College Ave are guarded (BM/E1/e1.py guard, raises).

Method = E1 primary, frozen, reused by import (BM/E1/e1.py, BM/E2/e2.py, BM/E6/e6.py; none edited): loader + guard,
MLP-B (B8 inputs, cross-tower pretrain, 6-sweep last-layer fine-tune, seeds 0,1,2 by split), e1.designs(), conf_K,
served_curve, scores, coarse search, two-level bootstrap, MC SE; e2 censored report (top-N, quantised differential
RSRP, certified-good set, S_c); e6 leak-free source scoring helpers. alpha = 0.02, n = 49, 1000 splits, arms R/T,
seed base 155_000.

Part A. Censored top-4 reports with report noise: every one of the 64 measured powers of a calibration sweep gets
independent Gaussian noise sigma * z dB (sigma in 0,1,2,3), z ~ N(0,1) drawn once per (tower, arm, split) from
rng([155000 + s, tower, arm, 3]) and shared by all (sigma, q, x) of that split. The UE ranks the noisy powers,
reports its top 4 with noisy differential RSRP quantised at q in {1, 2} dB; certification and S_c as E2 (on the
noisy report). K = conf_K(S_c). Test requests judged on the true powers at own x in {1, 2}.
Part B. POOL: K = conf_K(target's 49 full-information scores + 98 leak-free source scores (E6-A procedure, re-drawn
with E7 seeds), alpha 0.02). LOCAL = E1 primary (target's 49 scores only).
Part C. Overhead per request, in readings: Set-B readings + top-K readings + 49*64/H probe readings; report bits
N*(7+4) with N = 4. C4, C8 and NR-like (= C4).

Run: python3 BM/E7/e7.py            (full run; writes results.csv.gz, summary.txt, run.log in BM/E7/)
     python3 BM/E7/e7.py --smoke    (tiny run; writes nothing in BM/E7/)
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
sys.path.insert(0, str(ROOT / "BM" / "E2"))
sys.path.insert(0, str(ROOT / "BM" / "E6"))
import e1  # noqa: E402  (installs the development-only guard on calibrate.load at import)
import e2  # noqa: E402
import e6  # noqa: E402

calibrate = e1.calibrate
if calibrate.load is not e1.guarded_load:
    raise RuntimeError("E7 guard: e1 guard not installed")
if e2.e1 is not e1 or e6.e1 is not e1:
    raise RuntimeError("E7: e1 imported twice")

SMOKE = e1.SMOKE
GROUPS = e1.GROUPS
TOWERS = e1.TOWERS
SEED_BASE = 155_000
F = e1.F
ALPHA, N_CAL = 0.02, 49
ARMS = ("R", "T")
SPLITS = int(os.environ.get("E7_SPLITS", 6 if SMOKE else 1000))
MODEL_SEEDS = e1.MODEL_SEEDS
B8 = e1.SETB["B8"]
NONB8 = np.setdiff1d(np.arange(64), B8)
M8 = len(NONB8)  # 56
if not np.array_equal(NONB8, e2.NONB):
    raise RuntimeError("E7: e2 Set-B differs")
SIGMAS = (0, 1, 2, 3)
QS = (1, 2)
XS = (1, 2)
NREP = 4
CENS = [f"N4q{q}s{sg}" for sg in SIGMAS for q in QS]
COARSE = {"C4": e1.COARSE["C4"], "C8": e1.COARSE["C8"]}
HS = (500, 2000, 5000)
BITS_PER_BEAM = 7 + 4
# configurations: (arm, method, x)
CFGS = []
for _arm in ARMS:
    for _x in XS:
        CFGS.append((_arm, "FULL", _x))
        CFGS += [(_arm, m, _x) for m in CENS]
    CFGS.append((_arm, "POOL", 1))
    CFGS += [(_arm, c, 1) for c in COARSE]
CIDX = {c: j for j, c in enumerate(CFGS)}
COLS = ["n", "reads", "m1", "m2"]
AH1 = ("R", "N4q1s2", 1)


def parse(meth):
    return int(meth[3]), int(meth[5:])  # q, sigma


def noisy_score(pw_cal, z, sigma, q, x, pos_c):
    """S_c from a noisy top-4 report. pw_cal: true linear powers of the calibration sweeps (n, 64); z: (n, 64)
    standard normal; noise is sigma*z dB on every beam before ranking/quantising. Returns S_c, top, cert."""
    noisy = pw_cal * 10 ** (sigma * z / 10)
    top, d = e2.report_parts(noisy)
    cert = e2.certified(d, NREP, q, x)
    return e2.censored_score(pos_c, top, cert), top, cert


def overhead(setb, topk, H):
    return setb + topk + N_CAL * 64 / H


def self_check():
    e1.self_check()  # guard raises for 5,6,8,9,32-34; conf_K; scores; coarse; batched fine-tune; bootstrap
    for i in (5, 6, 8, 9):
        try:
            calibrate.load(i)
        except RuntimeError:
            pass
        else:
            raise RuntimeError("E7 guard failed: locked scenario loaded")
    rng = np.random.default_rng(11)
    P = rng.random((500, 64)) ** 4 + 1e-3
    order = np.argsort(rng.random((500, M8)), 1)
    pos = e2.pos64(order)
    cm = e1.served_curve(P, B8, NONB8, order)
    z = rng.standard_normal((500, 64))
    top0, d0 = e2.report_parts(P)
    for x in XS:
        thr = P.max(1) * 10 ** (-x / 10)
        S = e1.scores(cm, thr)
        for q in QS:
            # sigma = 0 reproduces the E2 censored score exactly
            sc0, _, _ = noisy_score(P, z, 0, q, x, pos)
            ref = e2.censored_score(pos, top0, e2.certified(d0, NREP, q, x))
            assert np.array_equal(sc0, ref) and (sc0 >= S).all()
            # sigma > 0: S_c is finite and in 0..M (reported noisy-best beam always certified)
            sc2, top, cert = noisy_score(P, z, 2, q, x, pos)
            assert cert[:, 0].all() and (sc2 >= 0).all() and (sc2 <= M8).all()
    # noise reproducible per split seed
    a = np.random.default_rng([SEED_BASE + 3, 1, 0, 3]).standard_normal((N_CAL, 64))
    b = np.random.default_rng([SEED_BASE + 3, 1, 0, 3]).standard_normal((N_CAL, 64))
    assert np.array_equal(a, b)
    # pooled conformal K at n = 147: ceil(0.98 * 148) = 146th smallest
    assert e1.conf_K(np.arange(1, 148), ALPHA, M8) == 146 and e1.conf_K(np.arange(147), ALPHA, 200) == 145
    assert math.ceil((1 - ALPHA) * 148 - 1e-9) == 146
    assert abs(overhead(8, 4.0, 2000) - (12 + 49 * 64 / 2000)) < 1e-12
    assert NREP * BITS_PER_BEAM == 44


# ------------------------------------------------------------------ tower worker
def run_tower(g):
    torch.set_num_threads(1)
    calibrate.load = e1.guarded_load
    t0 = time.time()
    msgs = []

    def log(s):
        msgs.append(f"[tower {g} {time.time() - t0:6.0f} s] {s}")
        print(msgs[-1], flush=True)

    ti = TOWERS.index(g)
    D = {h: e6.load_tower(h) for h in TOWERS}
    T = D[g]
    scen, power, seq_key, seq_list, seq_col, early = (T[k] for k in ("scen", "power", "seq_key", "seq_list",
                                                                      "seq_col", "early"))
    N, Nq, nsc = len(power), len(seq_list), len(scen)
    pmax = power.max(1)
    thr = {x: pmax * 10 ** (-x / 10) for x in XS}
    log(f"loaded target {scen}: {N} samples, {Nq} sequences, early half {len(early)}")
    others = [h for h in TOWERS if h != g]

    # E1 primary ranker: B8 MLP-B pretrained on the other two towers
    spow = np.concatenate([D[h]["power"] for h in others])
    feats, W0 = e6.pretrain_feats(e1.inputs(spow, None, B8, False), spow.argmax(1),
                                  e1.inputs(power, None, B8, False), 64, log, f"B8 MLP-B on towers {others}")

    # designs: E1 designs() at n = 49 (seed base 155000)
    des = {}
    for arm in ARMS:
        ai = ARMS.index(arm)
        for s in range(SPLITS):
            rng = np.random.default_rng([SEED_BASE + s, ti, ai])
            fit, out = e1.designs(seq_key, T["scen_of"], seq_list, early, rng, arm)
            des[arm, s] = (fit, *out[N_CAL])
    log("designs ready")

    # Part B source scores: E6-A procedure (leak-free), E7 seeds
    bor = np.zeros((SPLITS, 0), int)
    src_info = []
    for s_t in others:
        u = next(h for h in others if h != s_t)
        S_, U_ = D[s_t], D[u]
        sp, upow = S_["power"], U_["power"]
        assert not set(S_["scen"]) & set(scen) and not set(U_["scen"]) & set(scen) and s_t != u
        fs, Ws = e6.pretrain_feats(e1.inputs(upow, None, B8, False), upow.argmax(1), e1.inputs(sp, None, B8, False),
                                   64, log, f"source-scoring B8 MLP-B on tower {u} (for source {s_t})")
        si = TOWERS.index(s_t)
        fits, cals = [], []
        for s in range(SPLITS):
            rng = np.random.default_rng([SEED_BASE + s, ti, 2, si])
            fit, out = e1.designs(S_["seq_key"], S_["scen_of"], S_["seq_list"], S_["early"], rng, "R")
            cal = out[N_CAL][0]
            assert not set(S_["seq_key"][fit]) & set(S_["seq_key"][cal]) and len(cal) == N_CAL
            fits.append(fit)
            cals.append(cal)
        Wf, bf = e6.finetune_splits(fs, Ws, np.stack(fits), sp.argmax(1), 64)
        thr_s = sp.max(1) * 10 ** -0.1
        sc = np.zeros((SPLITS, N_CAL), int)
        for s in range(SPLITS):
            c = cals[s]
            lg = fs[MODEL_SEEDS[s % 3]][c] @ Wf[s] + bf[s]
            order = np.argsort(-lg[:, NONB8], axis=1, kind="stable")
            sc[s] = e1.scores(e1.served_curve(sp[c], B8, NONB8, order), thr_s[c])
        bor = np.concatenate([bor, sc], 1)
        src_info.append(f"source {s_t} (scored by model pretrained on {u}): score mean {sc.mean():.2f}, "
                        f"P(S=0) {(sc == 0).mean():.3f}")
        log(src_info[-1])
    assert bor.shape[1] == 2 * N_CAL

    coarse = {name: e1.coarse_served(power, s_, h_) for name, (s_, h_, _) in COARSE.items()}

    onehot = np.eye(nsc)[np.searchsorted(np.array(scen), T["scen_of"])]
    nc = len(CFGS)
    sums = np.zeros((nc, SPLITS, nsc, len(COLS)))
    Kval = np.full((nc, SPLITS), -1, np.int16)
    missq = np.zeros((nc, SPLITS, Nq), np.int16)
    cntq = {arm: np.zeros((SPLITS, Nq), np.int16) for arm in ARMS}
    # diagnostics per (arm, meth, x): sweeps, S_c<S, sweeps with a certified-not-truly-good beam, S_c>S, sum(S_c-S)
    diag = {(arm, m, x): np.zeros(5, np.int64) for arm in ARMS for m in CENS for x in XS}
    sanity = dict(conf_eq=0, sigma0_lemma_viol=0, pool_n=set())

    def record(cfg, s, test, served, reads, K):
        j = CIDX[cfg]
        m = [served < thr[x][test] for x in XS]
        V = np.column_stack([np.ones(len(test)), np.broadcast_to(reads, served.shape).astype(float), *m])
        sums[j, s] = onehot[test].T @ V
        Kval[j, s] = K
        missq[j, s] = np.bincount(seq_col[test], weights=m[XS.index(cfg[2])], minlength=Nq).astype(np.int16)
        return m

    for arm in ARMS:
        ai = ARMS.index(arm)
        tr = time.time()
        fits = np.stack([des[arm, s][0] for s in range(SPLITS)])
        Wf, bf = e6.finetune_splits(feats, W0, fits, power.argmax(1), 64)
        for s in range(SPLITS):
            fit, cal, test = des[arm, s]
            cntq[arm][s] = np.bincount(seq_col[test], minlength=Nq)
            for name in COARSE:
                sv, rd = coarse[name]
                record((arm, name, 1), s, test, sv[test], rd[test], -1)
            lg = feats[MODEL_SEEDS[s % 3]] @ Wf[s] + bf[s]
            order = np.argsort(-lg[:, NONB8], axis=1, kind="stable")
            cm = e1.served_curve(power, B8, NONB8, order)
            pos_c = e2.pos64(order[cal])
            z = np.random.default_rng([SEED_BASE + s, ti, ai, 3]).standard_normal((len(cal), 64))
            pw_cal = power[cal]
            for x in XS:
                S = e1.scores(cm, thr[x])
                S_cal = S[cal]
                K = e1.conf_K(S_cal, ALPHA, M8)
                m = record((arm, "FULL", x), s, test, cm[test, K], len(B8) + K, K)
                if s < 3 and not np.array_equal(m[XS.index(x)], S[test] > K):
                    sanity["conf_eq"] += 1
                if x == 1:
                    sp_ = np.concatenate([S_cal, bor[s]])
                    sanity["pool_n"].add(len(sp_))
                    K = e1.conf_K(sp_, ALPHA, M8)
                    record((arm, "POOL", 1), s, test, cm[test, K], len(B8) + K, K)
                for meth in CENS:
                    q, sg = parse(meth)
                    sc, top, cert = noisy_score(pw_cal, z, sg, q, x, pos_c)
                    good_top = np.take_along_axis(pw_cal, top, 1) >= thr[x][cal][:, None]
                    dg = diag[arm, meth, x]
                    dg += [len(cal), int((sc < S_cal).sum()), int((cert & ~good_top).any(1).sum()),
                           int((sc > S_cal).sum()), int((sc - S_cal).sum())]
                    if sg == 0 and (sc < S_cal).any():
                        sanity["sigma0_lemma_viol"] += 1
                    K = e1.conf_K(sc, ALPHA, M8)
                    record((arm, meth, x), s, test, cm[test, K], len(B8) + K, K)
            if (s + 1) % 250 == 0:
                log(f"arm {arm}: {s + 1} splits ({time.time() - tr:.0f} s)")
        log(f"arm {arm} done ({time.time() - tr:.0f} s)")

    stats = {}
    brng = np.random.default_rng([SEED_BASE, ti, 7])
    for arm in ARMS:
        Cn = cntq[arm]
        for level in list(scen) + ["tower:" + g]:
            cols = np.flatnonzero(seq_list // 10_000 == level) if not isinstance(level, str) else np.arange(Nq)
            cols = cols[Cn[:, cols].sum(0) > 0]
            Nmat = Cn[:, cols].astype(np.float64)
            C, W = e1.boot_draws(SPLITS, len(cols), brng)
            for cfg in CFGS:
                if cfg[0] != arm:
                    continue
                j = CIDX[cfg]
                Mm = missq[j][:, cols].astype(np.float64)
                pt, lo, hi = e1.boot(Mm, Nmat, C, W)
                a_, b_ = Mm.sum(1), Nmat.sum(1)
                if isinstance(level, str):
                    rs, ns_ = sums[j][:, :, 1].sum(1), sums[j][:, :, 0].sum(1)
                else:
                    k = scen.index(level)
                    rs, ns_ = sums[j][:, k, 1], sums[j][:, k, 0]
                stats[level, cfg] = dict(miss=pt, lo=lo, hi=hi, se=e1.ratio_mcse(a_, b_), reads=rs.sum() / ns_.sum(),
                                         K_mean=float(Kval[j].mean()))
    sanity["pool_n"] = sorted(sanity["pool_n"])
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    log(f"bootstrap done; peak RSS {peak:.2f} GB; sanity {sanity}")
    return dict(g=g, scen=scen, sums=sums, K=Kval, stats=stats, msgs=msgs, diag=diag, sanity=sanity,
                src_info=src_info, runtime=time.time() - t0, peak=peak, nseq=Nq, nsamp=N)


# ------------------------------------------------------------------ main
def main():
    t_start = time.time()
    log_lines = []

    def log(s):
        line = f"[{time.time() - t_start:7.0f} s] {s}"
        print(line, flush=True)
        log_lines.append(line)

    self_check()
    log("self-checks passed (E1 checks incl. guard raises for 5,6,8,9,32-34; explicit guard raise 5,6,8,9; sigma=0 "
        "noisy report == E2 censored score and S_c >= S on 500 random profiles; noisy S_c finite; noise seed "
        "reproducible; pooled conf_K at n=147 is the 146th smallest; overhead formula; 44 report bits)")
    log(f"SMOKE={SMOKE}; splits {SPLITS}; bootstrap {e1.BOOT}; pretrain {e1.PRE_STEPS} steps lr {e1.PRE_LR} batch "
        f"{e1.PRE_BATCH}; fine-tune {e1.FT_STEPS} steps lr {e1.FT_LR}; seed base {SEED_BASE}")
    ctx = get_context("spawn")
    res = {}
    with ProcessPoolExecutor(max_workers=3, mp_context=ctx) as ex:
        futs = {g: ex.submit(run_tower, g) for g in TOWERS}
        for g, f in futs.items():
            res[g] = f.result()
            for m in res[g]["msgs"]:
                log_lines.append("   " + m)
            log(f"tower {g} done in {res[g]['runtime']:.0f} s, worker peak RSS {res[g]['peak']:.2f} GB")

    cf = pd.DataFrame(CFGS, columns=["arm", "method", "x"])
    cf["part"] = np.where(cf.method.isin(CENS), "A", np.where(cf.method == "POOL", "B",
                                                              np.where(cf.method == "FULL", "ref", "coarse")))
    cf["q"] = [parse(m)[0] if m in CENS else -1 for m in cf.method]
    cf["sigma"] = [parse(m)[1] if m in CENS else -1 for m in cf.method]
    frames = []
    for g, R in res.items():
        S = R["sums"]
        nc, ns, nsc, _ = S.shape
        for j, t in enumerate(R["scen"]):
            A = S[:, :, j, :]
            nn = A[..., 0]
            df = cf.loc[np.repeat(np.arange(nc), ns)].reset_index(drop=True)
            df.insert(0, "scenario", t)
            df.insert(0, "tower", g)
            df["split"] = np.tile(np.arange(ns), nc)
            df["K"] = R["K"].reshape(-1)
            df["n_test"] = nn.reshape(-1).astype(int)
            for c in ("reads", "m1", "m2"):
                df[c] = (A[..., COLS.index(c)] / np.maximum(nn, 1)).reshape(-1)
            df["miss_own"] = np.where(df.x == 1, df.m1, df.m2)
            frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    log(f"per-split rows {len(df)}")
    if SMOKE and os.environ.get("E7_SMOKE_CSV"):
        df.to_csv(os.environ["E7_SMOKE_CSV"], index=False, float_format="%.5g")
    if not SMOKE:
        df.to_csv(HERE / "results.csv.gz", index=False, float_format="%.5g")
        log(f"results.csv.gz {(HERE / 'results.csv.gz').stat().st_size / 1e6:.2f} MB")
    text = summarize(res)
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


def summarize(res):
    stats = {}
    for R in res.values():
        stats.update(R["stats"])
    scen_all = [t for R in res.values() for t in R["scen"]]

    def st(level, arm, meth, x=1):
        return stats[level, (arm, meth, x)]

    def cell(s):
        return f"{s['miss']:.4f} [{s['lo']:.4f},{s['hi']:.4f}] se{s['se']:.4f} r{s['reads']:5.2f} K{s['K_mean']:5.2f}"

    out = ["E7 report-error sensitivity (A), pooled multi-site baseline (B), overhead model (C). MEASURED development",
           "data (scenarios 1,2,3,4,7; towers A={1,2}, B={3,4}, E={7}). DEVELOPMENT EVIDENCE ONLY. Locked 5,6,8,9 and",
           "College Ave not loaded (E1 guard, raises).",
           f"Method: E1 primary frozen (B8, MLP-B, alpha {ALPHA}, n {N_CAL}, fit {F}). Splits {SPLITS} per (tower, arm); "
           f"two-level bootstrap {e1.BOOT} draws; seed base {SEED_BASE}. Calibration at tower level.",
           "Miss = served beam more than x dB below the best of 64 (true measured powers). Readings = 8 + K.",
           "Cell format: miss [two-level 95% CI] MC-SE, mean readings, mean K.", ""]
    out.append("=== Data / sanity notes ===")
    for g, R in res.items():
        out.append(f"  tower {g}: {R['nsamp']} samples, {R['nseq']} sequences; sanity {R['sanity']}")
        out += ["    " + x for x in R["src_info"]]
        out += ["    " + m.split("] ", 1)[1] for m in R["msgs"] if "pretrained" in m and "] source " not in m]

    # ---- Part A
    out.append("\n=== Part A diagnostics on calibration sweeps: share S_c < S | share with a certified beam not truly "
               "good | share S_c > S | mean S_c - S ===")
    for g, R in res.items():
        for arm in ARMS:
            for x in XS:
                for meth in CENS:
                    d = R["diag"][arm, meth, x]
                    out.append(f"  tower {g} arm {arm} x{x} {meth:7s}: {d[1] / d[0]:.4f} | {d[2] / d[0]:.4f} | "
                               f"{d[3] / d[0]:.4f} | {d[4] / d[0]:+.2f}  (sweeps {d[0]})")
    for arm in ARMS:
        out.append(f"\n=== Part A tower level, arm {arm} (alpha 0.02) ===")
        for x in XS:
            for g in res:
                out.append(f"  x{x} tower {g} FULL     {cell(st('tower:' + g, arm, 'FULL', x))}")
                for meth in CENS:
                    out.append(f"  x{x} tower {g} {meth:8s} {cell(st('tower:' + g, arm, meth, x))}")
    out.append("\n=== Part A compact, tower level miss / readings (rows sigma, cols q; arm R) ===")
    for x in XS:
        for q in QS:
            out.append(f"  x{x} q{q}: " + " || ".join(
                f"s{sg}: " + " ".join(f"{g} {st('tower:' + g, 'R', f'N4q{q}s{sg}', x)['miss']:.4f}/"
                                      f"{st('tower:' + g, 'R', f'N4q{q}s{sg}', x)['reads']:5.2f}" for g in res)
                for sg in SIGMAS))
        out.append(f"  x{x} FULL: " + " ".join(f"{g} {st('tower:' + g, 'R', 'FULL', x)['miss']:.4f}/"
                                              f"{st('tower:' + g, 'R', 'FULL', x)['reads']:5.2f}" for g in res))
    out.append("\n=== Part A per scenario (descriptive), arm R ===")
    for x in XS:
        for t in scen_all:
            out.append(f"  x{x} s{t} FULL     {cell(st(t, 'R', 'FULL', x))}")
            for meth in CENS:
                out.append(f"  x{x} s{t} {meth:8s} {cell(st(t, 'R', meth, x))}")

    # ---- Part B
    out.append("\n=== Part B: POOL (49 target + 98 leak-free source scores) vs LOCAL (49 target), x 1 ===")
    for arm in ARMS:
        for g in res:
            out.append(f"  {arm} tower {g} LOCAL {cell(st('tower:' + g, arm, 'FULL'))}")
            out.append(f"  {arm} tower {g} POOL  {cell(st('tower:' + g, arm, 'POOL'))}")
        for t in scen_all:
            out.append(f"  {arm} s{t} LOCAL {cell(st(t, arm, 'FULL'))}")
            out.append(f"  {arm} s{t} POOL  {cell(st(t, arm, 'POOL'))}")

    # ---- hypotheses
    out.append("\n=== Hypotheses (development evidence; pass rules exactly as PROTOCOL.md) ===")
    bad, det = [], []
    for g in res:
        s = st("tower:" + g, *AH1[:2], AH1[2])
        b_ = ALPHA + 2 * s["se"]
        ok = s["miss"] <= b_
        det.append(f"tower {g}: N4 q1 x1 sigma 2 miss {s['miss']:.4f} [{s['lo']:.4f},{s['hi']:.4f}] vs bound "
                   f"{b_:.4f} (reads {s['reads']:.2f}) -> {'ok' if ok else 'no'}")
        if not ok:
            bad.append(g)
    out.append(f"A-H1 (N4, q1, x1, sigma 2 dB; arm R; every tower miss <= 0.02 + 2 SE): "
               f"{'PASS' if not bad else 'FAIL at ' + ', '.join(bad)}" +
               ("" if not bad else " -> claim 'censored calibration stays valid' restricted to error-free reports"))
    out += ["    " + x for x in det]
    fails, det = 0, []
    for g in res:
        s = st("tower:" + g, "R", "POOL")
        outside = not (0.01 <= s["miss"] <= 0.03)
        excl = not (s["lo"] <= 0.02 <= s["hi"])
        fails += outside and excl
        det.append(f"tower {g}: POOL miss {s['miss']:.4f} [{s['lo']:.4f},{s['hi']:.4f}] outside [0.01,0.03]: "
                   f"{outside}; CI excludes 0.02: {excl} -> {'POOL fails here' if outside and excl else 'no'}")
    out.append(f"B-H1 (arm R; >= 1 tower with POOL miss outside [0.01,0.03] and CI excluding 0.02): "
               f"{'PASS' if fails >= 1 else 'FAIL'} ({fails}/3 towers)")
    out += ["    " + x for x in det]

    # ---- Part C
    out.append("\n=== Part C: overhead per request, arm R, x 1 (descriptive; no pass rule) ===")
    out.append("  Readings = Set-B + top-K + 49*64/H probe readings (probe term 0 for coarse search). Report = "
               f"N*(7+4) bits per request with N = {NREP} -> {NREP * BITS_PER_BEAM} bits for every scheme (kept in bits:"
               " the protocol gives no bits-to-readings conversion).")
    rows = [("LOCAL (E1, full-info cal)", "FULL", True), ("CENS N4q2 s0 (E2 primary)", "N4q2s0", True),
            ("CENS N4q1 s2 (A-H1 cfg)", "N4q1s2", True), ("POOL", "POOL", True),
            ("C4", "C4", False), ("C8", "C8", False), ("NR-like (= C4)", "C4", False)]
    for t in scen_all:
        out.append(f"  scenario {t} (tower {e6.tower_of(t)}):")
        out.append(f"    {'scheme':28s} {'SetB':>5s} {'topK':>6s} " + " ".join(f"{'probe H' + str(H):>11s}" for H in HS)
                   + " " + " ".join(f"{'total H' + str(H):>11s}" for H in HS) + f" {'bits':>5s} {'miss':>7s}")
        for lab, meth, cal in rows:
            s = st(t, "R", meth)
            setb = 8 if meth not in COARSE else 64 // COARSE[meth][0]
            topk = s["reads"] - setb
            pr = [N_CAL * 64 / H if cal else 0.0 for H in HS]
            tot = [setb + topk + p for p in pr]
            out.append(f"    {lab:28s} {setb:5d} {topk:6.2f} " + " ".join(f"{p:11.2f}" for p in pr) + " "
                       + " ".join(f"{v:11.2f}" for v in tot) + f" {NREP * BITS_PER_BEAM:5d} {s['miss']:7.4f}")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()
