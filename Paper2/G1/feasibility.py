"""SIMULATED DATA (DeepMIMO v4, 28 GHz, R256). G1-a early map-model feasibility check.

Rules in PROTOCOL.md (committed before this code, 86bb82b). Beams/maps from build.py.
Run: python3 Paper2/G1/feasibility.py
"""
import os
import sys

os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")  # grid_sample backward is not on MPS yet
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as Fn

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "Paper2/G0"))
import d4_check as d4  # noqa: E402
import headroom as hr  # noqa: E402
from build import CITIES, K, PATCH, RES, SPAN  # noqa: E402

ALPHA, GOOD, NOISE_REL_DB = 0.10, 10 ** -0.1, -25.0
SPLITS, N_FIT, N_CAL, N_TEST = 100, 6, 19, 300
STRIDES = (4, 8, 12, 16, 24)
SIZES = {"S": (32, 256), "M": (64, 512), "L": (128, 1024)}
STEPS, BATCH_T, BATCH_U, LR = 4000, 4, 256, 1e-3
DEV = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
OUT = ROOT / "Sim/out/deepmimo"
BEAM_DEG = np.linspace(*SPAN, K)
torch.manual_seed(0)


# ------------------------------------------------------------------ data
def load_tower(city, i):
    z = np.load(OUT / city / f"g1_bs{i}_beams.npz")
    P = z["power"].astype(np.float64)
    P = P + np.median(P.max(1)) * 10 ** (NOISE_REL_DB / 10)
    return dict(P=P, xy=z["xy"].astype(np.float32), los=z["los"], map=z["map"].astype(np.float32),
                city=city, bs=i, tile=hr.tiles_of(z["xy"]))


def towers(split):
    return [load_tower(c, i) for c in CITIES[split] for i in range(3)]


def target(P):
    dB = 10 * np.log10(P / P.max(1, keepdims=True))
    t = np.exp(dB / 2)
    return (t / t.sum(1, keepdims=True)).astype(np.float32)


# ------------------------------------------------------------------ models
class MapNet(nn.Module):
    def __init__(self, c, h, use_map=True, n_ray=8):
        super().__init__()
        self.use_map, self.n_ray = use_map, n_ray
        if use_map:
            self.enc = nn.Sequential(nn.Conv2d(1, c, 5, 2, 2), nn.ReLU(), nn.Conv2d(c, c, 3, 2, 1), nn.ReLU(),
                                     nn.Conv2d(c, c, 3, 2, 1), nn.ReLU(), nn.Conv2d(c, c, 3, 1, 1))
        d_in = 4 + (c * n_ray if use_map else 0)
        self.body = nn.Sequential(nn.Linear(d_in, h), nn.ReLU(), nn.Linear(h, h), nn.ReLU(), nn.Linear(h, h), nn.ReLU())
        self.head = nn.Linear(h, K)

    def coords(self, xy):
        r = torch.linalg.norm(xy, dim=-1, keepdim=True)
        return torch.cat([xy / 100, r / 100, torch.atan2(xy[..., 1:], xy[..., :1])], -1)

    def features(self, maps, xy):
        """maps: (T, 1, P, P); xy: (T, U, 2) in metres, array frame."""
        f = self.coords(xy)
        if self.use_map:
            fm = self.enc(maps)
            frac = torch.linspace(1 / self.n_ray, 1, self.n_ray, device=xy.device)
            pts = xy[:, :, None, :] * frac[None, None, :, None]           # (T, U, R, 2)
            g = pts / (PATCH * RES / 2)
            g = torch.stack([g[..., 1], g[..., 0]], -1)                   # grid_sample: (x=col=j, y=row=i)
            s = Fn.grid_sample(fm, g, align_corners=False, padding_mode="zeros")  # (T, C, U, R)
            s = s.permute(0, 2, 3, 1).reshape(xy.shape[0], xy.shape[1], -1)
            f = torch.cat([f, s], -1)
        return self.body(f)

    def forward(self, maps, xy):
        return self.head(self.features(maps, xy))


def n_params(m):
    return sum(p.numel() for p in m.parameters())


def train(model, data, idx_of, steps=STEPS, seed=0):
    """data: list of towers; idx_of: per-tower index arrays used for training."""
    rng = np.random.default_rng(seed)
    model.to(DEV).train()
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    maps = [torch.tensor(t["map"] / 30)[None, None] for t in data]
    tg = [torch.tensor(target(t["P"])) for t in data]
    for step in range(steps):
        ts = rng.choice(len(data), BATCH_T, replace=False)
        us = [rng.choice(idx_of[t], BATCH_U) for t in ts]
        m = torch.cat([maps[t] for t in ts]).to(DEV)
        xy = torch.stack([torch.tensor(data[t]["xy"][u]) for t, u in zip(ts, us)]).to(DEV)
        y = torch.stack([tg[t][u] for t, u in zip(ts, us)]).to(DEV)
        loss = -(y * Fn.log_softmax(model(m, xy), -1)).sum(-1).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        if step in (0, steps - 1) or step % 1000 == 0:
            print(f"    step {step} loss {loss.item():.3f}", flush=True)
    return model.eval()


@torch.no_grad()
def predict(model, t, idx):
    m = torch.tensor(t["map"] / 30)[None, None].to(DEV)
    xy = torch.tensor(t["xy"][idx])[None].to(DEV)
    feats = model.features(m, xy)[0]
    return model.head(feats).cpu().numpy(), feats.cpu()


@torch.no_grad()
def heldout_ce(model, data, idx_of):
    tot, n = 0.0, 0
    for t, idx in zip(data, idx_of):
        logit, _ = predict(model, t, idx)
        y = target(t["P"][idx])
        ls = logit - np.log(np.exp(logit - logit.max(1, keepdims=True)).sum(1, keepdims=True)) - logit.max(1, keepdims=True)
        tot += -(y * ls).sum()
        n += len(idx)
    return tot / n


def finetune_head(model, feats_fit, P_fit, steps=60):
    """Last-layer fine-tuning on the fit sweeps (as `transfer`)."""
    head = nn.Linear(model.head.in_features, K)
    head.load_state_dict(model.head.state_dict())
    opt = torch.optim.Adam(head.parameters(), lr=1e-3)
    y = torch.tensor(target(P_fit))
    for _ in range(steps):
        loss = -(y * Fn.log_softmax(head(feats_fit), -1)).sum(-1).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return head


# ------------------------------------------------------------------ searches
def guided_rank_table(P, pred, s):
    """Probe stride-s grid beams in the model's order, climb from the best probe. succ/reads (n, M)."""
    n, Kb = P.shape
    C = np.arange(0, Kb, s)
    probes = C[np.argsort(-pred[:, C], 1, kind="stable")]
    M = len(C)
    rows = np.arange(n)
    ends = climb_ends(P)
    good = P >= P.max(1, keepdims=True) * GOOD
    pv = P[rows[:, None], probes]
    best_pos = np.zeros(n, int)
    succ = np.zeros((n, M), bool)
    reads = np.zeros((n, M), int)
    for k in range(M):
        if k:
            best_pos = np.where(pv[:, k] > pv[rows, best_pos], k, best_pos)
        b = probes[rows, best_pos]
        e = ends[rows, b]
        lo = np.maximum(np.minimum(b, e) - 1, 0)
        hi = np.minimum(np.maximum(b, e) + 1, Kb - 1)
        inside = ((probes[:, :k + 1] >= lo[:, None]) & (probes[:, :k + 1] <= hi[:, None])).sum(1)
        reads[:, k] = (k + 1) + (hi - lo + 1) - inside
        succ[:, k] = good[rows, e]
    return succ, reads


def climb_ends(P):
    n, Kb = P.shape
    cur = np.tile(np.arange(Kb), (n, 1))
    rows = np.arange(n)[:, None]
    for _ in range(Kb):
        cand = np.stack([cur, np.clip(cur - 1, 0, Kb - 1), np.clip(cur + 1, 0, Kb - 1)], -1)
        nxt = np.take_along_axis(cand, P[rows[..., None], cand].argmax(-1)[..., None], -1)[..., 0]
        if (nxt == cur).all():
            break
        cur = nxt
    return cur


def free_search(P, cal, test):
    """Model-free best search (coarse/climb, G0 code) chosen on cal; returns miss, reads (per test), structure."""
    miss, rd, st = d4.best_search(P, P, cal, test)
    s, r = st
    sc, rds = d4.search_obs(P[test], P[test], s, 0 if r == "climb" else r, climb=r == "climb")
    return ~sc, rds, st


def choose_guided(models_preds, data_idx):
    """Stride and k_cap per model, fixed on train-city held-out tiles (protocol)."""
    out = {}
    for name, preds in models_preds.items():
        best = None
        for s in STRIDES:
            rds, free_rd, ks_all = [], [], []
            for (P, idx), pred in zip(data_idx, preds):
                succ, reads = guided_rank_table(P[idx], pred, s)
                ks = hr.kstar(succ)
                q = hr.quantile(ks, ALPHA)
                rds.append(reads[:, int(q) - 1].mean() if np.isfinite(q) else K)
                ks_all.append((succ, reads))
            m = np.mean(rds)
            if best is None or m < best[0]:
                best = (m, s, ks_all)
        _, s, tabs = best
        # k_cap: smallest k at which mean guided reads reach model-free search reads on the same tiles
        free = np.mean([d4.best_search(P[idx], P[idx], idx_half(idx, 0), idx_half(idx, 1))[1] for P, idx in data_idx])
        Mmin = min(t[1].shape[1] for t in tabs)
        mean_reads_k = np.mean([t[1][:, :Mmin].mean(0) for t in tabs], 0)
        over = np.flatnonzero(mean_reads_k >= free)
        k_cap = int(over[0]) if len(over) else Mmin  # probes allowed: 1..k_cap
        out[name] = (s, max(1, k_cap), free)
    return out


def idx_half(idx, h):
    n = len(idx)
    return np.arange(n // 2) if h == 0 else np.arange(n // 2, n)


def guided_eval(P, pred, cal, test, s, k_cap, free_miss, free_reads):
    succ, reads = guided_rank_table(P, pred, s)
    ks = hr.kstar(succ)
    ks = np.where(ks > k_cap, np.inf, ks)
    q = hr.quantile(ks[cal], ALPHA)
    if np.isfinite(q):
        k = int(q)
        return ~succ[test, k - 1], reads[test, k - 1], 0.0
    return free_miss, free_reads, 1.0


def list_eval(P, pred, cal, test):
    S = hr.first_good_rank(P, pred)
    q = hr.quantile(S[cal], ALPHA)
    if np.isinf(q):
        return np.zeros(len(test), bool), np.full(len(test), K), 1.0
    return S[test] > q, np.full(len(test), q), 0.0


def ang_err(P, pred):
    return np.abs(BEAM_DEG[P.argmax(1)] - BEAM_DEG[pred.argmax(1)])


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    lines = ["G1-a map-model feasibility check. SIMULATED DeepMIMO 28 GHz, 64-element ULA, 256 beams. alpha 0.10."]
    tr, va = towers("train"), towers("val")
    rng = np.random.default_rng(7)
    # train-city tiles: 90% train / 10% held out (by tile)
    tr_idx, ho_idx = [], []
    for t in tr:
        ut = np.unique(t["tile"])
        ho_t = set(rng.choice(ut, max(1, len(ut) // 10), replace=False))
        ho = np.isin(t["tile"], list(ho_t))
        tr_idx.append(np.flatnonzero(~ho))
        ho_sub = np.flatnonzero(ho)
        _, first = np.unique(t["tile"][ho_sub], return_index=True)  # one user per held-out tile
        ho_idx.append(ho_sub[first])
    lines.append(f"Train towers {len(tr)} ({sum(len(i) for i in tr_idx)} users), held-out tiles {sum(len(i) for i in ho_idx)}; "
                 f"val towers {len(va)}")

    # size selection for the map model on train-city held-out tiles
    ce = {}
    for name, (c, h) in SIZES.items():
        print(f"size {name}", flush=True)
        m = train(MapNet(c, h), tr, tr_idx, seed=1)
        ce[name] = (heldout_ce(m, tr, ho_idx), n_params(m), m)
        lines.append(f"  map model {name}: {ce[name][1] / 1e6:.2f} M params, held-out CE {ce[name][0]:.3f} ({time.time() - t0:.0f} s)")
    size = min(ce, key=lambda k: ce[k][0])
    mapnet = ce[size][2]
    c, h = SIZES[size]
    print("position-only", flush=True)
    posnet = train(MapNet(c, h, use_map=False), tr, tr_idx, seed=1)
    lines.append(f"Chosen map model size: {size}; position-only model {n_params(posnet) / 1e6:.2f} M params, "
                 f"held-out CE {heldout_ce(posnet, tr, ho_idx):.3f}")

    # stride and k_cap from train-city held-out tiles
    data_idx = [(t["P"], idx) for t, idx in zip(tr, ho_idx)]
    gsel = choose_guided({"map": [predict(mapnet, t, idx)[0] for t, idx in zip(tr, ho_idx)],
                          "pos": [predict(posnet, t, idx)[0] for t, idx in zip(tr, ho_idx)]}, data_idx)
    lines.append(f"Guided search settings from train cities (stride, k_cap, model-free reads): {gsel}")

    rows = []
    for t in va:
        P, xy = t["P"], t["xy"]
        allidx = np.arange(len(P))
        lg_map, f_map = predict(mapnet, t, allidx)
        lg_pos, _ = predict(posnet, t, allidx)
        e_map, e_pos = ang_err(P, lg_map), ang_err(P, lg_pos)
        nl = t["los"] != 1
        lines.append(f"  val {t['city']} bs{t['bs']}: users {len(P)}, angular error map median {np.median(e_map):.1f} deg "
                     f"(p90 {np.percentile(e_map, 90):.1f}; NLoS median {np.median(e_map[nl]):.1f}), position-only median "
                     f"{np.median(e_pos):.1f} (p90 {np.percentile(e_pos, 90):.1f}); top-1 map {(e_map == 0).mean():.2f} pos {(e_pos == 0).mean():.2f}")
        for sp in range(SPLITS):
            r2 = np.random.default_rng(2_000_000 + 1000 * CITIES["val"].index(t["city"]) + 100 * t["bs"] + sp)
            fit, cal_u, test_u = hr.split_units(t["tile"], r2, N_FIT + 19)
            fit6, fit19 = fit[:N_FIT], fit[:19 + N_FIT][N_FIT:]
            if len(test_u) < 30:
                continue
            idx = np.r_[cal_u, test_u]
            cal, test = np.arange(N_CAL), np.arange(N_CAL, len(idx))
            Pi = P[idx]
            fmiss, frd, _ = free_search(Pi, cal, test)
            preds = {"map": lg_map[idx], "pos": lg_pos[idx]}
            head = finetune_head(mapnet, f_map[fit6], P[fit6])
            with torch.no_grad():
                preds["map_ft"] = head(f_map[idx]).numpy()
            preds["lookup19"] = hr.lookup(xy[fit19], P[fit19], xy[idx])
            tl = t["los"][test_u] != 1

            def add(method, model, miss, reads, fb):
                for sub, msk in (("all", np.ones(len(test), bool)), ("nlos", tl)):
                    if msk.any():
                        rows.append([t["city"], t["bs"], sp, method, model, sub, float(np.mean(miss[msk])),
                                     float(np.mean(reads[msk])), fb, int(msk.sum())])
            add("free_search", "none", fmiss, frd, 0.0)
            for name, pred in preds.items():
                s, kc, _ = gsel["pos" if name in ("pos", "lookup19") else "map"]
                add("guided", name, *guided_eval(Pi, pred, cal, test, s, kc, fmiss, frd))
                add("list", name, *list_eval(Pi, pred, cal, test))
        print(f"val {t['city']} bs{t['bs']} done ({time.time() - t0:.0f} s)", flush=True)

    df = pd.DataFrame(rows, columns="city bs split method model subset miss reads fallback n".split())
    df.to_csv(HERE / "results.csv.gz", index=False)
    lines += summarize(df)
    lines.append(f"\nRuntime {time.time() - t0:.0f} s")
    text = "\n".join(lines) + "\n"
    (HERE / "summary.txt").write_text(text)
    print(text)


def summarize(df):
    out = ["\nResults per validation city (all users; miss / SE / reads / fallback share)"]
    gate = {}
    a = df[df.subset == "all"]
    for city, x in a.groupby("city"):
        t = x.groupby(["method", "model"]).agg(miss=("miss", "mean"), se=("miss", lambda v: v.std() / np.sqrt(len(v))),
                                               reads=("reads", "mean"), fb=("fallback", "mean"))
        out.append(f"\n{city}")
        for (m, mo), v in t.iterrows():
            out.append(f"  {m:12s} {mo:9s} {v.miss:.3f} {v.se:.3f} {v.reads:7.1f} {v.fb:.2f}")
        free = t.loc[("free_search", "none")]
        g = t.loc[("guided", "map_ft")]
        gp = t.loc[("guided", "pos")]
        ok = g.miss <= ALPHA + 2 * g.se
        saving = 1 - g.reads / free.reads
        gate[city] = (saving, ok, g.reads < gp.reads)
        out.append(f"  GATE inputs: map_ft guided saving vs model-free {saving:.2f}; miss ok {ok}; beats position-only {g.reads < gp.reads}")
    go = all(s >= 0.30 and ok and bp for s, ok, bp in gate.values())
    weak = (all(s >= 0.15 and ok for s, ok, _ in gate.values()) or any(s >= 0.30 and ok for s, ok, _ in gate.values()))
    out.append(f"\nG1-a GATE: {'GO' if go else ('WEAK' if weak else 'NO-GO')}  {gate}")
    return out


if __name__ == "__main__":
    main()
