"""E3: BM-Case1 conformal top-K across many simulated towers, on the rebuilt simulation (fixes F1-F4).

SIMULATED DATA ONLY (DeepMIMO v4, Remcom, 28 GHz; 17 train/val cities x 3 towers). Never pooled with measured data.
Binding protocol: BM/E3/PROTOCOL.md (commit c53dc3d), written before this code. Method frozen from BM/E1/e1.py
(MLP-B architecture and training settings, conf_K, served_curve/scores, coarse_served, FIXK).

Inputs: Sim/out/deepmimo/<city>/e3_bs<i>.npz from BM/E3/e3_build.py (clean powers, F1+F2) and, for the descriptive
old pipeline only, the existing g1_bs<i>_beams.npz (256 beams from a 64-element array, centroid yaw).
Guard: raises for city_16, city_17, city_19, boston5g or any other name; no DeepSense loader is imported.

Settings (floor = tower median clean peak + f dB, added as power to every beam; coverage = drop users whose clean
peak is below floor + cut dB):
  primary   f = f_t ~ U[-6, 0] (seed 31, per tower), cut 0 dB          <- hypotheses E3-H1..H5
  floor0/-6/-15/-25  f fixed for all towers, cut 0 dB                    (descriptive floor sweep)
  cut5      f = f_t, cut 5 dB                                            (descriptive coverage sensitivity)
  old       g1 max-of-4 over 256 beams (64 elements), f = -25 dB, no cut (descriptive before/after)
Each setting is run end to end (leave-one-city-out pretrain, fine-tune, conformal, comparators).

Run:  python3 BM/E3/e3.py            (system python3: numpy, pandas, torch)
      python3 BM/E3/e3.py --smoke    (tiny run; writes nothing in BM/E3/)
Out:  BM/E3/results.csv.gz, summary.txt, run.log
"""
import math
import os
import resource
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DM = ROOT / "Sim/out/deepmimo"
CITIES = ("city_0_newyork_28", "city_1_losangeles_28", "city_2_chicago_28", "city_3_houston_28",
          "city_4_phoenix_28", "city_5_philadelphia_28", "city_6_miami_28", "city_7_sandiego_28",
          "city_8_dallas_28", "city_9_sanfrancisco_28", "city_10_austin_28", "city_11_santaclara_28",
          "city_12_fortworth_28", "city_13_columbus_28", "city_14_charlotte_28", "city_15_indianapolis_28",
          "city_18_denver_28")
FORBIDDEN = ("city_16", "city_17", "city_19", "boston", "deepsense", "scenario", "college", "gathered")

SMOKE = "--smoke" in sys.argv
SEED_BASE = 111_000
SPLITS = int(os.environ.get("E3_SPLITS", 4 if SMOKE else 200))
F, N_CAL, N_TEST_MAX = 6, 49, 2000
MIN_USERS = 100
ALPHA, X_DB = 0.02, 1
GOOD = 10 ** (-X_DB / 10)
B8 = np.arange(0, 64, 8)
NONB = np.setdiff1d(np.arange(64), B8)
M = len(NONB)
FIXK = 8
COARSE = {"C4": (4, 2), "C8": (8, 4)}
NOMINAL_READS = {"C4": 20, "C8": 16}
MODEL_SEEDS = (0, 1, 2)
PRE_STEPS, PRE_LR, PRE_BATCH = (200 if SMOKE else 4000), 1e-3, 256  # as e1.py
FT_STEPS, FT_LR = 600, 1e-2  # as e1.py
SETTINGS = {"primary": ("e3", None, 0.0), "floor0": ("e3", 0.0, 0.0), "floor-6": ("e3", -6.0, 0.0),
            "floor-15": ("e3", -15.0, 0.0), "floor-25": ("e3", -25.0, 0.0), "cut5": ("e3", None, 5.0),
            "old": ("g1", -25.0, None)}
if SMOKE:
    SETTINGS = {k: SETTINGS[k] for k in ("primary", "old")}
WORKERS = 6
BINS = ("<3dB", "3-6dB", ">=6dB")


# ------------------------------------------------------------------ guard
def guard_path(city, fname):
    low = (city + "/" + fname).lower()
    if any(f in low for f in FORBIDDEN) or city not in CITIES:
        raise RuntimeError(f"E3 guard: {city}/{fname} is not one of the 17 simulated train/val cities")
    p = DM / city / fname
    if p.resolve().parent.parent != DM.resolve():
        raise RuntimeError("E3 guard: path outside Sim/out/deepmimo")
    return p


# ------------------------------------------------------------------ frozen pieces (copied from BM/E1/e1.py)
def conf_K(s_cal, alpha, M):
    """ceil((1-alpha)(n+1))-th smallest calibration score; all remaining beams (M) if n is too small."""
    n = len(s_cal)
    j = int(math.ceil((1 - alpha) * (n + 1) - 1e-9))
    if j > n:
        return M
    return int(np.sort(s_cal)[j - 1])


def served_curve(power, B, nonB, order):
    """cm[:, k] = best power read after Set-B plus the top-k non-B beams in `order`, k = 0..M."""
    maxB = power[:, B].max(1)
    srt = np.take_along_axis(power[:, nonB], order, 1)
    cm = np.maximum.accumulate(np.maximum(srt, maxB[:, None]), axis=1)
    return np.concatenate([maxB[:, None], cm], 1)


def scores(cm, thr):
    """S = number of k with cm[k] < thr = 0 if a Set-B beam is good, else rank of the first good non-B beam."""
    return (cm < thr[:, None]).sum(1)


def coarse_served_loop(P, stride, half):
    """e1.coarse_served (reference, used in the self-check)."""
    idx = np.arange(0, 64, stride)
    served, reads = np.empty(len(P)), np.empty(len(P), int)
    for r, p in enumerate(P):
        b = idx[np.argmax(p[idx])]
        ref = [j for j in range(b - half, b + half + 1) if 0 <= j < 64 and j not in set(idx)]
        meas = np.r_[idx, ref].astype(int)
        served[r] = p[meas[np.argmax(p[meas])]]
        reads[r] = len(meas)
    return served, reads


def coarse_served(P, stride, half):
    """Vectorised e1.coarse_served (checked equal in self_check)."""
    idx = np.arange(0, 64, stride)
    b = idx[np.argmax(P[:, idx], 1)]
    served = P[:, idx].max(1)
    reads = np.full(len(P), len(idx))
    rows = np.arange(len(P))
    for o in range(-half, half + 1):
        j = b + o
        ok = (j >= 0) & (j < 64) & (j % stride != 0)
        jj = np.clip(j, 0, 63)
        served = np.where(ok, np.maximum(served, P[rows, jj]), served)
        reads = reads + ok
    return served, reads


def snr_bins(power):
    pof = 10 * np.log10(power.max(1) / power.min(1))
    return pof, np.digitize(pof, [3.0, 6.0])


def net(d_in):
    nn = torch.nn
    return nn.Sequential(nn.Linear(d_in, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU(), nn.Linear(128, 64))


def inputs(power, B):
    PB = power[:, B]
    return (10 * np.log10(PB / PB.max(1, keepdims=True))).astype(np.float32)


def pretrain(X, y, seed, steps=None):
    torch.manual_seed(seed)
    model = net(X.shape[1])
    opt = torch.optim.Adam(model.parameters(), lr=PRE_LR)
    Xt, yt = torch.tensor(X), torch.tensor(y, dtype=torch.long)
    for _ in range(steps or PRE_STEPS):
        idx = torch.randint(len(Xt), (min(PRE_BATCH, len(Xt)),))
        opt.zero_grad()
        torch.nn.functional.cross_entropy(model(Xt[idx]), yt[idx]).backward()
        opt.step()
    return model


def finetune_batched(H, y, W0, b0, steps=FT_STEPS, lr=FT_LR):
    S = H.shape[0]
    W = W0.detach().clone()[None].repeat(S, 1, 1).requires_grad_(True)
    b = b0.detach().clone()[None].repeat(S, 1).requires_grad_(True)
    opt = torch.optim.Adam([W, b], lr=lr)
    Ht, yt = torch.tensor(H), torch.tensor(y, dtype=torch.long)
    for _ in range(steps):
        opt.zero_grad()
        logits = torch.bmm(Ht, W) + b[:, None]
        loss = torch.nn.functional.cross_entropy(logits.reshape(-1, 64), yt.reshape(-1), reduction="none")
        loss.reshape(S, -1).mean(1).sum().backward()
        opt.step()
    return W.detach().numpy(), b.detach().numpy()


# ------------------------------------------------------------------ data
def load_clean():
    """Clean (F1+F2) powers for the 51 towers, plus the old-pipeline 64-beam max-of-4 profiles."""
    T = []
    for ci, city in enumerate(CITIES):
        for bs in range(3):
            z = np.load(guard_path(city, f"e3_bs{bs}.npz"))
            g = np.load(guard_path(city, f"g1_bs{bs}_beams.npz"))
            P256 = g["power"]
            old = P256.reshape(len(P256), 64, 4).max(2).astype(np.float32)
            del P256
            T.append(dict(city=city, ci=ci, bs=bs, ti=ci * 3 + bs, clean=z["power"], f_t=float(z["f_primary"]),
                          med_peak=float(z["med_peak"]), old=old))
    return T


def setting_power(Tw, setting):
    """Raw powers (floor added) of the users kept under `setting`, and the share dropped by the coverage cut."""
    src, f, cut = SETTINGS[setting]
    if src == "g1":  # old pipeline as Paper2/G2/g2a.py: floor from the median over all users, zero-front dropped
        P = Tw["old"].astype(np.float64)
        floor = np.median(P.max(1)) * 10 ** (f / 10)
        keep = P.max(1) > 0
        return P[keep] + floor, float(1 - keep.mean()), 10 * np.log10(P[keep].max(1) / floor)
    P = Tw["clean"].astype(np.float64)
    f = Tw["f_t"] if f is None else f
    floor = Tw["med_peak"] * 10 ** (f / 10)
    peak = P.max(1)
    keep = peak >= floor * 10 ** (cut / 10)
    return P[keep] + floor, float(1 - keep.mean()), 10 * np.log10(np.maximum(peak[keep], 1e-300) / floor)


# ------------------------------------------------------------------ workers
def pretrain_job(path, hold_ci, seed):
    torch.set_num_threads(1)
    z = np.load(path)
    sel = z["city"] != hold_ci
    assert not (z["city"][sel] == hold_ci).any()
    m = pretrain(z["X"][sel], z["y"][sel], seed)
    acc = None
    with torch.no_grad():
        Xs = torch.tensor(z["X"][sel][:20000])
        acc = float((m(Xs).argmax(1).numpy() == z["y"][sel][:20000]).mean())
    return hold_ci, seed, {k: v.clone() for k, v in m.state_dict().items()}, int(sel.sum()), acc


def tower_job(ti, P, states, splits):
    """All splits at one tower: fine-tune MLP-B last layer on 6 fit users, scores for cal and test, per-split metrics
    for CONF, FIXK-8, C4, C8. Returns metrics and score arrays (for borrowed K and H1)."""
    torch.set_num_threads(1)
    t0 = time.time()
    N = len(P)
    pmax = P.max(1)
    thr = pmax * GOOD
    _, binrow = snr_bins(P)
    X = torch.tensor(inputs(P, B8))
    feats, W0b0 = {}, {}
    for sd in MODEL_SEEDS:
        m = net(len(B8))
        m.load_state_dict(states[sd])
        with torch.no_grad():
            feats[sd] = m[:-1](X).numpy()
        W0b0[sd] = (m[-1].weight.detach().T.clone(), m[-1].bias.detach().clone())
    tacc = float((np.argmax(feats[0] @ W0b0[0][0].numpy() + W0b0[0][1].numpy(), 1) == P.argmax(1)).mean())
    coarse = {k: coarse_served(P, *v) for k, v in COARSE.items()}
    cmiss = {k: sv < thr for k, (sv, rd) in coarse.items()}
    nt = min(N_TEST_MAX, N - F - N_CAL)
    des = []
    for s in range(splits):
        rng = np.random.default_rng([SEED_BASE + s, ti])
        perm = rng.permutation(N)
        des.append((perm[:F], perm[F:F + N_CAL], perm[F + N_CAL:F + N_CAL + nt]))
    fits = np.stack([d[0] for d in des])
    seeds = np.array([MODEL_SEEDS[s % 3] for s in range(splits)])
    Wf = np.zeros((splits, 128, 64), np.float32)
    bf = np.zeros((splits, 64), np.float32)
    for sd in MODEL_SEEDS:
        sel = np.flatnonzero(seeds == sd)
        if len(sel):
            Wf[sel], bf[sel] = finetune_batched(feats[sd][fits[sel]], P[fits[sel]].argmax(-1), *W0b0[sd])
    S_cal = np.zeros((splits, N_CAL), np.int8)
    S_test = np.zeros((splits, nt), np.int8)
    B_test = np.zeros((splits, nt), np.int8)
    rows = []
    ftacc = []
    for s, (fit, cal, test) in enumerate(des):
        assert not (set(fit) & set(cal)) and not (set(cal) & set(test)) and not (set(fit) & set(test))
        idx = np.r_[cal, test]
        lg = feats[seeds[s]][idx] @ Wf[s] + bf[s]
        ftacc.append(float((lg.argmax(1)[N_CAL:] == P[test].argmax(1)).mean()))
        order = np.argsort(-lg[:, NONB], axis=1, kind="stable")
        cm = served_curve(P[idx], B8, NONB, order)
        Sx = scores(cm, thr[idx])
        sc, st = Sx[:N_CAL], Sx[N_CAL:]
        S_cal[s], S_test[s], B_test[s] = sc, st, binrow[test]
        K = conf_K(sc, ALPHA, M)
        bb = binrow[test]
        nb = [int((bb == b).sum()) for b in range(3)]

        def add(method, K_, miss, reads):
            rows.append((s, method, K_, float(miss.mean()), float(np.mean(reads)), nt,
                         *[float(miss[bb == b].mean()) if nb[b] else np.nan for b in range(3)], *nb))
        add("CONF", K, st > K, len(B8) + K)
        add("FIXK-8", FIXK, st > FIXK, len(B8) + FIXK)
        for k, (sv, rd) in coarse.items():
            add(k, -1, cmiss[k][test], rd[test])
    info = dict(ti=ti, N=N, runtime=time.time() - t0, tacc_pre=tacc, tacc_ft=float(np.mean(ftacc)),
                coarse_reads={k: float(rd.mean()) for k, (sv, rd) in coarse.items()},
                coarse_nominal={k: float((rd == NOMINAL_READS[k]).mean()) for k, (sv, rd) in coarse.items()},
                peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9)
    return ti, rows, S_cal, S_test, B_test, info


# ------------------------------------------------------------------ self-check
def self_check():
    for c, fn in (("city_16_x_28", "e3_bs0.npz"), ("city_17_seattle_28", "e3_bs0.npz"), ("boston5g", "x.npz"),
                  ("city_19_oklahoma_28", "e3_bs0.npz"), ("city_0_newyork_28", "../../DeepSense/scenario5.npz"),
                  ("foo", "e3_bs0.npz")):
        try:
            guard_path(c, fn)
        except RuntimeError:
            continue
        raise RuntimeError("guard failed")
    assert conf_K(np.arange(1, 50), 0.02, 56) == 49 and conf_K(np.zeros(49, int), 0.02, 56) == 0
    assert conf_K(np.arange(1, 20), 0.02, 56) == 56
    # 49 cal at alpha .02: j = ceil(0.98 * 50) = 49 -> the maximum calibration score
    assert conf_K(np.r_[np.zeros(48, int), 30], 0.02, 56) == 30
    P = np.full((3, 64), 0.1)
    P[0, 16] = 1.0
    P[1, 16], P[1, 20] = 0.5, 1.0
    P[2, 16], P[2, 30], P[2, 21] = 0.6, 1.0, 0.95
    order = np.tile(np.arange(M), (3, 1))
    cm = served_curve(P, B8, NONB, order)
    thr = P.max(1) * GOOD
    S = scores(cm, thr)
    assert S.tolist() == [0, int(np.flatnonzero(NONB == 20)[0]) + 1, int(np.flatnonzero(NONB == 21)[0]) + 1]
    for K in range(M + 1):
        assert np.array_equal(cm[:, K] < thr, S > K)
    rng = np.random.default_rng(0)
    for _ in range(3):
        P = rng.random((500, 64)) ** 4
        for name, (s, h) in COARSE.items():
            a, ra = coarse_served(P, s, h)
            b, rb = coarse_served_loop(P, s, h)
            assert np.array_equal(a, b) and np.array_equal(ra, rb), name
    for name, (s, h) in COARSE.items():
        P2 = np.full((1, 64), 0.1)
        P2[0, 32] = 1.0
        assert coarse_served(P2, s, h)[1][0] == NOMINAL_READS[name]
    torch.manual_seed(0)
    W0, b0 = torch.randn(128, 64) * 0.1, torch.zeros(64)
    H = np.random.default_rng(1).normal(size=(3, 6, 128)).astype(np.float32)
    y = np.random.default_rng(2).integers(0, 64, (3, 6))
    Wb, bb = finetune_batched(H, y, W0, b0, steps=50)
    W1, b1 = finetune_batched(H[1:2], y[1:2], W0, b0, steps=50)
    assert np.allclose(Wb[1], W1[0], atol=1e-5) and np.allclose(bb[1], b1[0], atol=1e-5)


# ------------------------------------------------------------------ one setting
def run_setting(setting, T, ex, tmpdir, log):
    t0 = time.time()
    data, desc = {}, {}
    for Tw in T:
        P, dropped, snr = setting_power(Tw, setting)
        within = (P >= P.max(1, keepdims=True) * GOOD).sum(1)
        pk_med = 10 * np.log10(P.max(1) / np.median(P, 1))
        data[Tw["ti"]] = P.astype(np.float32)
        desc[Tw["ti"]] = dict(kept=len(P), dropped=dropped, within1_med=float(np.median(within)) if len(P) else np.nan,
                              peak_median_db=float(np.median(pk_med)) if len(P) else np.nan,
                              clean_snr_med=float(np.median(snr)) if len(P) else np.nan)
    # pretraining set: every kept user of every tower (all 51 towers; leave-one-city-out in the job)
    X = np.concatenate([inputs(data[t["ti"]], B8) for t in T])
    y = np.concatenate([data[t["ti"]].argmax(1) for t in T])
    cty = np.concatenate([np.full(len(data[t["ti"]]), t["ci"]) for t in T])
    path = Path(tmpdir) / f"pre_{setting}.npz"
    np.savez(path, X=X, y=y, city=cty)
    del X, y
    futs = [ex.submit(pretrain_job, str(path), ci, sd) for ci in range(len(CITIES)) for sd in MODEL_SEEDS]
    states, accs = {}, []
    for fu in futs:
        ci, sd, st, nsrc, acc = fu.result()
        states[ci, sd] = st
        accs.append(acc)
    log(f"[{setting}] pretrained {len(states)} LOCO models ({time.time() - t0:.0f} s); source top-1 mean "
        f"{np.mean(accs):.3f} (min {np.min(accs):.3f}); training users per model ~{nsrc}")
    path.unlink()
    excluded = [t["ti"] for t in T if desc[t["ti"]]["kept"] < MIN_USERS]
    for ti in excluded:
        log(f"[{setting}] EXCLUDED tower {T[ti]['city']} bs{T[ti]['bs']}: {desc[ti]['kept']} kept users < {MIN_USERS}")
    futs = [ex.submit(tower_job, t["ti"], data[t["ti"]], {sd: states[t["ci"], sd] for sd in MODEL_SEEDS}, SPLITS)
            for t in T if t["ti"] not in excluded]
    res, worker_peak = {}, 0.0
    for fu in futs:
        ti, rows, sc, st, bt, info = fu.result()
        res[ti] = (rows, sc, st, bt)
        desc[ti].update(info)
        worker_peak = max(worker_peak, info["peak_rss"])
    log(f"[{setting}] towers evaluated ({time.time() - t0:.0f} s); worker peak RSS {worker_peak:.2f} GB")
    # borrowed K: pooled calibration scores of the other 16 cities' towers in the same split
    city_of = {t["ti"]: t["ci"] for t in T}
    done = sorted(res)
    out = []
    for ti in done:
        rows, sc, st, bt = res[ti]
        others = [u for u in done if city_of[u] != city_of[ti]]
        assert all(T[u]["city"] != T[ti]["city"] for u in others)
        for s in range(SPLITS):
            pool = np.concatenate([res[u][1][s] for u in others])
            Kb = conf_K(pool, ALPHA, M)
            miss = st[s] > Kb
            bb = bt[s]
            nb = [int((bb == b).sum()) for b in range(3)]
            rows.append((s, "BORROW", Kb, float(miss.mean()), float(len(B8) + Kb), st.shape[1],
                         *[float(miss[bb == b].mean()) if nb[b] else np.nan for b in range(3)], *nb))
        Tw = T[ti]
        for r in rows:
            out.append((setting, Tw["city"].split("_")[2], Tw["bs"], ti, *r))
        # H1 rank statistic: 90% quantile of the first-good-rank score S over all test users of all splits
        desc[ti]["S90"] = float(np.quantile(st.astype(float), 0.9, method="higher"))
    return out, desc, excluded, time.time() - t0


# ------------------------------------------------------------------ summary
def tower_table(df, setting):
    g = df[df.setting == setting].copy()
    g["mc"] = g.miss * g.n_test
    a = g.groupby(["city", "bs", "tower", "method"]).agg(mc=("mc", "sum"), n=("n_test", "sum"),
                                                          reads=("reads", "mean"), K=("K", "mean"))
    a["miss"] = a.mc / a.n
    return a.drop(columns="mc").reset_index()


def hyp(tt, desc, lines, setting, primary):
    pv = tt.pivot_table(index="tower", columns="method", values="miss")
    rd = tt.pivot_table(index="tower", columns="method", values="reads")
    nT = len(pv)
    tw = sorted(pv.index)
    within = np.array([desc[t]["within1_med"] for t in tw])
    s90 = np.array([desc[t]["S90"] for t in tw])
    h1a, h1b = float(np.median(within)), float(np.median(s90))
    h1 = (2 <= h1a <= 8) and h1b <= 32
    b = pv["BORROW"]
    hi_, lo_ = float((b > 2 * ALPHA).mean()), float((b < ALPHA / 2).mean())
    h2 = hi_ >= 0.10 and lo_ >= 0.10
    c = pv["CONF"]
    h3m, h3s = float(c.mean()), float((c > ALPHA + 0.01).mean())
    h3 = h3m <= ALPHA + 0.005 and h3s <= 0.10
    h4s = float(((rd["CONF"] < 20) & (c <= pv["C4"] + 0.02)).mean())
    h4 = h4s >= 0.60
    h5s = float((pv["FIXK-8"] < pv["C8"]).mean())
    h5 = h5s >= 0.60
    tag = "" if primary else "  (descriptive; hypotheses are judged on the primary setting only)"
    v = lambda ok: "PASS" if ok else "FAIL"  # noqa: E731
    lines += [f"\n=== Hypotheses on setting '{setting}' ({nT} towers){tag}",
              f"E3-H1 fidelity: median over towers of median #beams within 1 dB = {h1a:.1f} (pass [2, 8]); median "
              f"per-tower 90% first-good-rank (score S, B8 + MLP-B) = {h1b:.1f} (pass <= 32)  -> {v(h1)}",
              f"E3-H2 (K5) borrowed K: share of towers with miss > {2 * ALPHA:.2f} = {hi_:.3f}, with miss < "
              f"{ALPHA / 2:.3f} = {lo_:.3f} (pass both >= 0.10)  -> {v(h2)}{'' if h2 else '  => K5 TRIGGERS' if primary else ''}",
              f"E3-H3 local conformal: mean tower miss = {h3m:.4f} (pass <= {ALPHA + 0.005:.3f}); share of towers "
              f"with miss > {ALPHA + 0.01:.2f} = {h3s:.3f} (pass <= 0.10)  -> {v(h3)}",
              f"E3-H4 efficiency: share of towers with CONF readings < 20 and miss <= miss(C4) + 0.02 = {h4s:.3f} "
              f"(pass >= 0.60)  -> {v(h4)}",
              f"E3-H5 FIXK-8 vs C8: share of towers with lower 1 dB miss = {h5s:.3f} (pass >= 0.60)  -> {v(h5)}"]
    return dict(H1=h1, H2=h2, H3=h3, H4=h4, H5=h5, h1a=h1a, h1b=h1b, h2hi=hi_, h2lo=lo_, h3m=h3m, h3s=h3s,
                h4s=h4s, h5s=h5s)


def summarize(df, descs, excl, runtimes):
    L = ["E3 - BM-Case1 conformal top-K across simulated towers. SIMULATED (DeepMIMO v4, 28 GHz, 17 cities x 3 "
         "towers). Never pooled with measured data.",
         f"alpha {ALPHA}, x {X_DB} dB, n_cal {N_CAL}, fit {F}, test up to {N_TEST_MAX}, splits/tower {SPLITS}, "
         f"Set-B B8, MLP-B (LOCO pretrain x seeds 0-2, last-layer fine-tune on 6), seeds base {SEED_BASE}."]
    verdicts = {}
    for setting in descs:
        tt = tower_table(df, setting)
        verdicts[setting] = hyp(tt, descs[setting], L, setting, setting == "primary")
    # per-setting overview
    L.append("\n=== Overview per setting (means over towers of tower-level values)")
    L.append(f"{'setting':10s} {'towers':>6s} {'excl':>4s} {'dropped':>7s} {'within1':>7s} {'pk/med dB':>9s} "
             f"{'S90':>5s} | {'CONF miss':>9s} {'reads':>6s} | {'BORROW':>7s} {'reads':>6s} | {'FIXK8':>6s} | "
             f"{'C4':>6s} {'reads':>6s} | {'C8':>6s} {'reads':>6s}")
    for setting, D in descs.items():
        tt = tower_table(df, setting)
        pv = tt.pivot_table(index="tower", columns="method", values="miss").mean()
        rd = tt.pivot_table(index="tower", columns="method", values="reads").mean()
        tw = [t for t in D if "S90" in D[t]]
        L.append(f"{setting:10s} {len(tw):6d} {len(excl[setting]):4d} {np.mean([D[t]['dropped'] for t in D]):7.3f} "
                 f"{np.median([D[t]['within1_med'] for t in tw]):7.1f} "
                 f"{np.median([D[t]['peak_median_db'] for t in tw]):9.1f} {np.median([D[t]['S90'] for t in tw]):5.1f} | "
                 f"{pv['CONF']:9.4f} {rd['CONF']:6.1f} | {pv['BORROW']:7.4f} {rd['BORROW']:6.1f} | {pv['FIXK-8']:6.3f} | "
                 f"{pv['C4']:6.3f} {rd['C4']:6.1f} | {pv['C8']:6.3f} {rd['C8']:6.1f}")
    L.append("(within1 and S90 and pk/med are medians over towers; DeepSense dev reference: within1 4-6, peak/median "
             "2.1-7.1 dB)")
    # tower miss distribution
    L.append("\n=== Tower miss distribution (quantiles over towers: min, 10%, 25%, 50%, 75%, 90%, max)")
    for setting in descs:
        tt = tower_table(df, setting)
        pv = tt.pivot_table(index="tower", columns="method", values="miss")
        for m in ("CONF", "BORROW", "FIXK-8", "C4", "C8"):
            q = np.quantile(pv[m], [0, .1, .25, .5, .75, .9, 1])
            L.append(f"  {setting:9s} {m:7s} " + " ".join(f"{v:.4f}" for v in q))
    # per-city table (primary)
    L.append("\n=== Per-city table, primary setting (mean over the city's towers)")
    tt = tower_table(df, "primary")
    pvm = tt.pivot_table(index=["city", "tower"], columns="method", values="miss")
    pvr = tt.pivot_table(index=["city", "tower"], columns="method", values="reads")
    L.append(f"{'city':14s} {'CONF miss':>9s} {'reads':>6s} {'BORROW':>7s} {'reads':>6s} {'FIXK8':>6s} {'C4':>6s} "
             f"{'C8':>6s}")
    for c in pvm.index.get_level_values(0).unique():
        a, r = pvm.loc[c].mean(), pvr.loc[c].mean()
        L.append(f"{c:14s} {a['CONF']:9.4f} {r['CONF']:6.1f} {a['BORROW']:7.4f} {r['BORROW']:6.1f} "
                 f"{a['FIXK-8']:6.3f} {a['C4']:6.3f} {a['C8']:6.3f}")
    # per-tower table (primary)
    L.append("\n=== Per-tower table, primary setting")
    D = descs["primary"]
    L.append(f"{'city':14s} bs {'kept':>6s} {'drop':>5s} {'w1':>4s} {'S90':>4s} {'CONF':>7s} {'K':>5s} {'BORROW':>7s} "
             f"{'Kb':>5s} {'FIXK8':>6s} {'C4':>6s} {'C8':>6s}")
    pk = tt.pivot_table(index="tower", columns="method", values="K")
    pm = tt.pivot_table(index="tower", columns="method", values="miss")
    for t in sorted(pm.index):
        d = D[t]
        c = tt[tt.tower == t].city.iloc[0]
        L.append(f"{c:14s} {t % 3:2d} {d['kept']:6d} {d['dropped']:5.2f} {d['within1_med']:4.0f} {d['S90']:4.0f} "
                 f"{pm.loc[t, 'CONF']:7.4f} {pk.loc[t, 'CONF']:5.1f} {pm.loc[t, 'BORROW']:7.4f} {pk.loc[t, 'BORROW']:5.1f}"
                 f" {pm.loc[t, 'FIXK-8']:6.3f} {pm.loc[t, 'C4']:6.3f} {pm.loc[t, 'C8']:6.3f}")
    # SNR strata (pooled over towers and splits)
    L.append("\n=== SNR strata (peak / weakest beam, as E1): miss pooled over towers x splits, and share of test users")
    for setting in descs:
        g = df[df.setting == setting]
        for m in ("CONF", "BORROW", "FIXK-8", "C4", "C8"):
            x = g[g.method == m]
            parts = []
            for b in range(3):
                n = x[f"n_b{b}"]
                parts.append(f"{BINS[b]} {np.nansum(x[f'miss_b{b}'] * n) / max(n.sum(), 1):.4f} "
                             f"({n.sum() / x.n_test.sum():.2f})")
            L.append(f"  {setting:9s} {m:7s} " + "  ".join(parts))
    # excluded
    L.append("\n=== Excluded towers (< %d kept users)" % MIN_USERS)
    for setting, e in excl.items():
        L.append(f"  {setting}: {len(e)}" + (": " + ", ".join(f"{t}" for t in e) if e else ""))
    L.append("\nRuntime per setting (s): " + ", ".join(f"{k} {v:.0f}" for k, v in runtimes.items()))
    return "\n".join(L) + "\n", verdicts


# ------------------------------------------------------------------ main
def main():
    t_start = time.time()
    lines = []

    def log(s):
        line = f"[{time.time() - t_start:7.0f} s] {s}"
        print(line, flush=True)
        lines.append(line)

    self_check()
    log("self-checks passed (guard raises for 16/17/19/boston/DeepSense/other; conf_K; Set-B score logic and "
        "S>K <=> served<thr; vectorised coarse == e1 loop and nominal reads 20/16; batched fine-tune == single)")
    log(f"SIMULATED only. SMOKE={SMOKE}; splits {SPLITS}; pretrain {PRE_STEPS} steps lr {PRE_LR} batch {PRE_BATCH}; "
        f"fine-tune {FT_STEPS} steps lr {FT_LR}; settings {list(SETTINGS)}; workers {WORKERS}")
    T = load_clean()
    log(f"loaded {len(T)} towers (e3 clean + g1 old)")
    ctx = get_context("spawn")
    out, descs, excl, rts = [], {}, {}, {}
    with tempfile.TemporaryDirectory(dir="/private/tmp/claude-501/s/825986092096/scratchpad"
                                     if Path("/private/tmp/claude-501/s/825986092096/scratchpad").exists()
                                     else None) as tmp, \
            ProcessPoolExecutor(max_workers=WORKERS, mp_context=ctx) as ex:
        for setting in SETTINGS:
            o, d, e, rt = run_setting(setting, T, ex, tmp, log)
            out += o
            descs[setting], excl[setting], rts[setting] = d, e, rt
            log(f"[{setting}] done in {rt:.0f} s; main RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9:.2f} GB")
    df = pd.DataFrame(out, columns=["setting", "city", "bs", "tower", "split", "method", "K", "miss", "reads",
                                    "n_test", "miss_b0", "miss_b1", "miss_b2", "n_b0", "n_b1", "n_b2"])
    text, verdicts = summarize(df, descs, excl, rts)
    tdesc = pd.DataFrame([dict(setting=s, tower=t, **{k: v for k, v in d.items() if not isinstance(v, dict)})
                          for s, D in descs.items() for t, d in D.items()])
    peak_main = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    peak_child = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1e9
    runtime = time.time() - t_start
    text += (f"Total runtime {runtime:.0f} s ({runtime / 60:.1f} min). Peak RSS: main {peak_main:.2f} GB, largest "
             f"worker {peak_child:.2f} GB ({WORKERS} workers).\n")
    log(f"total runtime {runtime:.0f} s; peak RSS main {peak_main:.2f} GB, largest worker {peak_child:.2f} GB")
    print(text)
    if not SMOKE:
        df.to_csv(HERE / "results.csv.gz", index=False, float_format="%.5g")
        tdesc.to_csv(HERE / "towers.csv", index=False, float_format="%.5g")
        (HERE / "summary.txt").write_text(text)
        (HERE / "run.log").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
