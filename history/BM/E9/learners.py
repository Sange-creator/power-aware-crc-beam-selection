"""E9: train the 62 learners (plus the ceiling) and save their reading orders. Rules: BM/E9/PROTOCOL.md.
MEASURED dev towers; the SIM group is pretrained on SIMULATED towers. Scores are saved, nothing is compared here.
Run: python3 BM/E9/learners.py   (jobs already saved are skipped; E9_STEPS and E9_OUT for a smoke run)"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E8"))
sys.path.insert(0, str(HERE.parent / "E3"))
import e8  # noqa: E402  (installs the development-only guard through e1)
from e8 import e1  # noqa: E402

OUT = Path(os.environ.get("E9_OUT", HERE / "scores"))
STEPS = int(os.environ.get("E9_STEPS", 4000))
SEEDS, BATCH, LSPL = (0, 1, 2), 256, 100
PAT = {"8/0": (8, 0), "8/3": (8, 3), "6/1": (6, 1), "10/1": (10, 1)}
GOALS = ("best", "soft", "all")
F = torch.nn.functional


def grid(pat):
    s, o = PAT[pat]
    B = np.arange(o, 64, s)
    return B, np.setdiff1d(np.arange(64), B)


def make_net(d_in, size):
    if size == "2x128":
        return e1.net(d_in)
    nn, L, d = torch.nn, [], d_in
    for _ in range(3):
        L += [nn.Linear(d, 512), nn.ReLU()]
        d = 512
    return nn.Sequential(*L, nn.Linear(512, 64))


# ------------------------------------------------------------------ inputs, targets, augmentation
def rel_db(V):
    return 10 * torch.log10(V / V.max(1, keepdim=True).values)


def peak_pos(PB, B):
    """E8's parabola peak (dB) through the best grid beam and its two grid neighbours, in beam units."""
    D, G, r = 10 * torch.log10(PB), torch.tensor(B), torch.arange(len(PB))
    i = D.argmax(1)
    c, lo, up = D[r, i], D[r, (i - 1).clamp(min=0)], D[r, (i + 1).clamp(max=len(B) - 1)]
    den = lo - 2 * c + up
    inner = (i > 0) & (i < len(B) - 1) & (den < 0)
    return G[i] + torch.where(inner, 0.5 * (lo - up) / torch.where(den < 0, den, -torch.ones_like(den)), torch.zeros_like(den)) * float(B[1] - B[0])


def features(R, B, peak):
    x = rel_db(R[:, B])
    return torch.cat([x, peak_pos(R[:, B], B)[:, None] / 32 - 1], 1) if peak else x


def augment(P, u=None, noise=0.3, mirror=0.5, shift=8):
    """Returns (true powers after the change, noisy readings). See protocol section 2."""
    n = len(P)
    f = P.sort(1).values[:, :16].median(1, keepdim=True).values
    u = torch.rand(n, 1, dtype=P.dtype) * 12 if u is None else u
    Q = torch.minimum(P, f) + (P - f).clamp(min=0) * 10 ** (-u / 10)
    flip = torch.rand(n) < mirror
    Q = torch.where(flip[:, None], Q.flip(1), Q)
    d = torch.randint(-shift, shift + 1, (n, 1))
    j = torch.arange(64)[None] - d
    Q = torch.where((j >= 0) & (j < 64), Q.gather(1, j.clamp(0, 63)), f.expand(n, 64))
    return Q, Q * 10 ** (torch.randn(n, 64, dtype=P.dtype) * noise / 10)


def loss_fn(out, Q, goal):
    if goal == "best":
        return F.cross_entropy(out, Q.argmax(1))
    if goal == "soft":
        t = (Q >= Q.max(1, keepdim=True).values * e8.THR).float()
        return F.cross_entropy(out, t / t.sum(1, keepdim=True))
    return F.mse_loss(out, rel_db(Q).float())


def seq_input(R, M):
    V = torch.where(M, R, torch.zeros_like(R))
    return torch.cat([torch.where(M, rel_db(V.clamp(min=1e-30)), torch.zeros_like(R)), M.to(R.dtype)], 1).float()


def seq_mask(R, B):
    """Grid plus 0-12 random extra beams; for half of the samples the extras are drawn near the best grid beam."""
    n = len(R)
    b = torch.tensor(B)[R[:, B].argmax(1)][:, None]
    near = torch.rand(n, 1) < 0.5
    key = torch.rand(n, 64) * torch.where(near, (torch.arange(64)[None] - b).abs().float(), torch.ones(n, 64))
    key[:, B] = -1.0
    rank = key.argsort(1).argsort(1)
    return rank < len(B) + torch.randint(0, 13, (n, 1))


def train(P, B, size, goal, aug, seed, peak=False, seq=False, net=None, steps=None):
    """P: float64 powers. Without augmentation this repeats e1.pretrain draw for draw."""
    if net is None:
        torch.manual_seed(seed)
        net = make_net(128 if seq else len(B) + peak, size)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    P = torch.tensor(P)
    X0 = None if aug or seq else torch.tensor(features(P, B, peak).numpy().astype(np.float32))
    for _ in range(steps or STEPS):
        i = torch.randint(len(P), (min(BATCH, len(P)),))
        Q, R = augment(P[i]) if aug else (P[i], P[i])
        x = X0[i] if X0 is not None else seq_input(R, seq_mask(R, B)) if seq else features(R, B, peak).float()
        opt.zero_grad()
        loss_fn(net(x), Q, goal).backward()
        opt.step()
    return net


def order_of(out, nonB):
    return nonB[np.argsort(-out[:, nonB], 1, kind="stable")].astype(np.uint8)


def predict(nets, P, B, peak=False):
    x = features(torch.tensor(P), B, peak).float()
    with torch.no_grad():
        return [n(x).numpy() for n in nets]


def seq_order(nets, P, B):
    R = torch.tensor(P)
    M = torch.zeros(len(P), 64, dtype=torch.bool)
    M[:, B] = True
    out, r = [], torch.arange(len(P))
    with torch.no_grad():
        for _ in range(64 - len(B)):
            y = sum(n(seq_input(R, M)) for n in nets).masked_fill(M, -torch.inf)
            j = y.argmax(1)
            assert not M[r, j].any()
            M[r, j] = True
            out.append(j.numpy())
    return np.stack(out, 1).astype(np.uint8)


# ------------------------------------------------------------------ jobs
def sources(g):
    return np.concatenate([e8.tower(h)[0] for h in e1.TOWERS if h != g])


def early_of(sc, key):
    s = set()
    for i in np.unique(sc):
        d = np.unique(key[sc == i])
        s |= set(d[: -(-len(d) // 2)].tolist())
    return s


def sim_power():
    import e3
    T, rng = [], np.random.default_rng(147_000)
    for city in e3.CITIES:
        for bs in range(3):
            z = np.load(e3.guard_path(city, f"e3_bs{bs}.npz"))
            P = e3.setting_power(dict(clean=z["power"], f_t=float(z["f_primary"]), med_peak=float(z["med_peak"])), "primary")[0]
            T.append(P[rng.permutation(len(P))[:500]])
    assert len(T) == 51
    return np.concatenate(T)


def job(a):
    g, group, pat, size = a
    path = OUT / f"{g}_{group}_{pat.replace('/', '-')}_{size}.npz"
    if path.exists():
        return a, 0.0
    t0 = time.time()
    torch.set_num_threads(1)
    P, sc, key = e8.tower(g)
    B, nonB = grid(pat)
    S, D = sources(g), {}
    if group == "CORE":
        for goal in GOALS:
            for aug in (0, 1):
                o = predict([train(S, B, size, goal, aug, s) for s in SEEDS], P, B)
                D[f"{pat} {size} {goal}{' aug' if aug else ''}"] = order_of(sum(o), nonB)
                if (pat, size, goal, aug) == ("8/0", "2x128", "best", 0):
                    for s in SEEDS:
                        D[f"check{s}"] = order_of(o[s], nonB)
    elif group == "SEQ":
        for aug in (0, 1):
            D[f"SEQ {pat}{' aug' if aug else ''}"] = seq_order([train(S, B, size, "all", aug, s, seq=True) for s in SEEDS], P, B)
    elif group == "TREE":
        from sklearn.ensemble import ExtraTreesRegressor
        x, y = features(torch.tensor(S), B, False).numpy(), rel_db(torch.tensor(S)).numpy()
        xt, o = features(torch.tensor(P), B, False).numpy(), 0
        for s in SEEDS:  # 3 x 100 = 300 trees
            o = o + ExtraTreesRegressor(100, min_samples_leaf=3, random_state=s, n_jobs=1).fit(x, y).predict(xt)
        D[f"TREE {pat}"] = order_of(o, nonB)
    elif group == "PEAK":
        D[f"PEAK {pat}"] = order_of(sum(predict([train(S, B, size, "soft", 1, s, peak=True) for s in SEEDS], P, B, True)), nonB)
    elif group == "SIM":
        Z = sim_power()
        nets = [train(S, B, size, "soft", 1, s, net=train(Z, B, size, "soft", 1, s)) for s in SEEDS]
        D[f"SIM {pat}"] = order_of(sum(predict(nets, P, B)), nonB)
    elif group == "CEIL":
        drives = np.unique(key)
        half = np.isin(key, np.random.default_rng([148_000, e1.TOWERS.index(g)]).permutation(drives)[: len(drives) // 2])
        O = np.zeros((len(P), len(nonB)), np.uint8)
        for tr in (half, ~half):
            O[~tr] = order_of(sum(predict([train(P[tr], B, size, "soft", 0, s) for s in SEEDS], P[~tr], B)), nonB)
        D[f"CEIL {pat}"] = O
    elif group == "LOCAL":
        nets = [train(S, B, size, "best", 1, s) for s in SEEDS]
        x = features(torch.tensor(P), B, False).float()
        with torch.no_grad():
            H = [n[:-1](x).numpy() for n in nets]
        drives, thr = np.unique(key), P.max(1) * e8.THR
        col, early, y = np.searchsorted(drives, key), early_of(sc, key), P.argmax(1)
        for arm in e1.ARMS:
            des = [e1.designs(key, None, drives, early, np.random.default_rng([e8.SEED + s, e1.TOWERS.index(g), e1.ARMS.index(arm)]), arm)[1][e8.N]
                   for s in range(LSPL)]
            cal = np.array([c for c, _ in des])
            W = [e1.finetune_batched(h[cal], y[cal], n[-1].weight.T, n[-1].bias) for h, n in zip(H, nets)]
            miss = np.zeros((13, LSPL, len(drives)))
            for s, (_, te) in enumerate(des):
                lg = sum(h[te] @ w[s] + b[s] for h, (w, b) in zip(H, W))
                sco = e1.scores(e1.served_curve(P[te], B, nonB, np.argsort(-lg[:, nonB], 1, kind="stable")), thr[te])
                for k in range(13):
                    miss[k, s] = np.bincount(col[te], sco > k, len(drives))
            D[f"LOCAL {pat} arm{arm}"] = miss
    np.savez_compressed(path, **D)
    return a, time.time() - t0


JOBS = ([(g, "CORE", p, z) for z in ("3x512", "2x128") for p in PAT for g in e1.TOWERS]
        + [(g, q, p, "3x512") for q in ("SIM", "SEQ", "PEAK", "CEIL") for p in ("8/3", "6/1") for g in e1.TOWERS]
        + [(g, "LOCAL", p, "2x128") for p in ("8/3", "6/1") for g in e1.TOWERS]
        + [(g, "TREE", p, "trees") for p in PAT for g in e1.TOWERS])


def self_check():
    e8.self_check()
    P = torch.tensor(e8.tower("E")[0][:200])
    Q, R = augment(P, u=torch.zeros(200, 1, dtype=P.dtype), noise=0, mirror=0, shift=0)
    assert torch.allclose(Q, P, rtol=1e-12) and torch.equal(Q, R)
    for p in PAT:  # the PEAK input gives the same order as E8's interpolation search
        B, nonB = grid(p)
        o = np.argsort(np.abs(nonB[None] - peak_pos(P[:, B], B).numpy()[:, None]), 1, kind="stable")
        assert (o == e8.interp_order(P.numpy(), B, nonB)).mean() > 0.999
        M = seq_mask(P, B)
        assert M[:, B].all() and M.sum(1).min() >= len(B) and M.sum(1).max() <= len(B) + 12
    import e3
    for c, f in (("city_16_x_28", "e3_bs0.npz"), ("boston5g", "x.npz")):
        try:
            e3.guard_path(c, f)
        except Exception:
            continue
        raise RuntimeError("simulated-city guard failed")


if __name__ == "__main__":
    self_check()
    OUT.mkdir(exist_ok=True, parents=True)
    t0 = time.time()
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as ex:
        for f in as_completed([ex.submit(job, a) for a in JOBS]):
            a, dt = f.result()
            print(f"{time.time() - t0:6.0f} s  {'/'.join(a)}  {dt:.0f} s", flush=True)
