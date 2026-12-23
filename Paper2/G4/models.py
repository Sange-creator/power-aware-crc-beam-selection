"""SIMULATED. Candidate models for an unseen city (PROTOCOL.md)."""
import os

os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as Fn

from feats import B, BEAM, CITIES, K, N, OUT, PAIR, RES

DEV = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
NC = 25  # most local sweeps a model can take
SIGN = (0,)  # feature channels that change sign under a left-right mirror


def load(city, i):
    z = np.load(OUT / CITIES[city] / f"g4_bs{i}{os.environ.get('G4_DAMAGE', '')}.npz")
    t = {k: z[k] for k in z.files}
    dB = 10 * np.log10(t["P"] / t["P"].max(1, keepdims=True))
    t["Y"] = np.exp(dB / 2)
    t["Y"] = (t["Y"] / t["Y"].sum(1, keepdims=True)).astype(np.float32)
    t["prof"] = 10 ** (np.maximum(dB, -30) / 10).astype(np.float32)
    t["U"] = np.stack([t["r"] / 100, t["ul"], t["vis"] == 0, t["vis"]], 1).astype(np.float32)
    st = np.stack([t["P"], np.pad(t["P"], ((0, 0), (1, 0)), constant_values=-1)[:, :-1], np.pad(t["P"], ((0, 0), (0, 1)), constant_values=-1)[:, 1:]]).argmax(0)
    nx = np.arange(K) + np.array([0, -1, 1])[st]
    for _ in range(8):
        nx = np.take_along_axis(nx, nx, 1)
    t["good"] = (np.take_along_axis(dB, nx, 1) >= -1).astype(np.float32)  # the climb from here ends well
    t["name"] = (city, i)
    return t


class Block(nn.Module):
    def __init__(self, c, d):
        super().__init__()
        self.d = nn.Conv1d(c, c, 7, padding=3 * d, dilation=d, groups=c)
        self.f = nn.Sequential(nn.LayerNorm(c), nn.Linear(c, 2 * c), nn.GELU(), nn.Linear(2 * c, c))

    def forward(self, x):  # query, beam pair, channel
        return x + self.f(self.d(x.transpose(1, 2)).transpose(1, 2))


class RayNet(nn.Module):
    """One scorer slides over the beams. Inputs per beam pair: physical features and local sweeps weighted by distance and learned attention."""

    def __init__(self, c=64, use_map=True, heads=6, nf=13):
        super().__init__()
        self.use_map, self.heads = use_map, heads
        self.att = nn.Sequential(nn.Linear(12, 64), nn.GELU(), nn.Linear(64, 64), nn.GELU(), nn.Linear(64, heads))
        self.inp = nn.Linear(nf + 5 + 4 + 2 * (heads + 3) + 3, c)
        self.body = nn.Sequential(*[Block(c, d) for d in (1, 2, 4, 8, 1, 2, 4, 1)])
        self.out = nn.Sequential(nn.LayerNorm(c), nn.Linear(c, 2))

    def forward(self, b):
        F, U, xy, cU, cxy, cp, m = (b[k] for k in ("F", "U", "xy", "cU", "cxy", "cp", "m"))
        n, dl = len(F), F[..., 0]
        if not self.use_map:
            F = torch.cat([F[..., :1], torch.zeros_like(F[..., 1:])], -1)
            U, cU = U * U.new_tensor([1, 1, 0, 0]), cU * cU.new_tensor([1, 1, 0, 0])
        g = torch.stack([torch.exp(-(dl / s) ** 2) for s in (.01, .04, .15)] + [dl.abs(), torch.exp(-(dl / .02) ** 2) * U[:, None, 2]], -1)
        T, q = len(cxy), n // len(cxy)
        dx = xy.reshape(T, q, 1, 2) - cxy[:, None]
        d2 = (dx ** 2).sum(-1)  # tower, query, sweep
        ka = torch.cat([dx / 50, d2.sqrt()[..., None] / 50, torch.log1p(d2)[..., None] / 5, U.reshape(T, q, 1, 4).expand(-1, -1, NC, -1), cU[:, None].expand(-1, q, -1, -1)], -1)
        big = ((1 - m) * -1e4)[:, None, None]
        near_ = torch.stack([-torch.log1p(d2), -d2 / 200, -d2 / 2000], 2)
        w = torch.cat([self.att(ka).transpose(2, 3) - torch.log1p(d2)[:, :, None], near_], 2)
        has = (m.sum(1) > 0).float()
        w = torch.softmax(w + big, -1) * has[:, None, None, None]
        ctx = torch.einsum("tqhc,tcb->tqhb", w, cp).reshape(n, -1, B, 2).permute(0, 2, 1, 3).reshape(n, B, -1)
        near = torch.where(m[:, None] > 0, d2.sqrt(), 300).min(-1)[0].reshape(n) / 100
        rep = lambda v: v.repeat_interleave(q)  # noqa: E731
        u = torch.cat([U, near[:, None], rep(has)[:, None], rep(m.sum(1))[:, None] / NC], 1)[:, None].expand(-1, B, -1)
        h = self.out(self.body(self.inp(torch.cat([F, g, u, ctx], -1))))
        return h.reshape(n, K)


class MapNet(nn.Module):
    """G1 model with the larger map."""

    def __init__(self, c=64, h=512, rays=16):
        super().__init__()
        self.rays = rays
        self.enc = nn.Sequential(nn.Conv2d(1, c, 5, 2, 2), nn.ReLU(), nn.Conv2d(c, c, 3, 2, 1), nn.ReLU(), nn.Conv2d(c, c, 3, 2, 1), nn.ReLU(), nn.Conv2d(c, c, 3, 1, 1))
        self.body = nn.Sequential(nn.Linear(4 + c * rays, h), nn.ReLU(), nn.Linear(h, h), nn.ReLU(), nn.Linear(h, h), nn.ReLU(), nn.Linear(h, K))

    def forward(self, b):
        xy = b["xy"]
        fm = self.enc(b["maps"])
        T, n = len(fm), len(xy) // len(fm)
        f = torch.linspace(1 / self.rays, 1, self.rays, device=xy.device)
        p = (xy[:, None] * f[None, :, None]).reshape(T, n, self.rays, 2) / (N * RES / 2)
        s = Fn.grid_sample(fm, p.flip(-1), align_corners=False).permute(0, 2, 3, 1).reshape(T * n, -1)
        r = xy.norm(dim=1, keepdim=True)
        return self.body(torch.cat([xy / 100, r / 100, torch.atan2(xy[:, 1:], xy[:, :1]), s], 1))


class UNet(nn.Module):
    """Image network on the tower-centred map with geometry channels, read out at the user's place."""

    def __init__(self, c=32):
        super().__init__()
        cb = lambda a, b, s=1: nn.Sequential(nn.Conv2d(a, b, 3, s, 1), nn.GroupNorm(8, b), nn.GELU(), nn.Conv2d(b, b, 3, 1, 1), nn.GroupNorm(8, b), nn.GELU())  # noqa: E731
        self.d = nn.ModuleList([cb(5, c), cb(c, 2 * c, 2), cb(2 * c, 4 * c, 2), cb(4 * c, 4 * c, 2), cb(4 * c, 4 * c, 2)])
        self.u = nn.ModuleList([cb(8 * c, 4 * c), cb(8 * c, 4 * c), cb(6 * c, 2 * c), cb(3 * c, 2 * c)])
        self.head = nn.Sequential(nn.Linear(2 * c + 4 + 32, 512), nn.GELU(), nn.Linear(512, K))
        r = (torch.arange(128) - 63.5) * 4
        X, Y = torch.meshgrid(r, r, indexing="ij")
        q = (X ** 2 + Y ** 2).sqrt()
        self.register_buffer("geo", torch.stack([q / 100, Y / q, X / q])[None])

    def forward(self, b):
        m = Fn.avg_pool2d(b["maps"], 2)
        x = torch.cat([m, (m > .1).float(), self.geo.expand(len(m), -1, -1, -1)], 1)
        S = []
        for f in self.d:
            x = f(x)
            S.append(x)
        for f, s in zip(self.u, S[-2::-1]):
            x = f(torch.cat([Fn.interpolate(x, scale_factor=2, mode="nearest"), s], 1))
        T, xy = len(m), b["xy"]
        n = len(xy) // T
        s = Fn.grid_sample(x, xy.reshape(T, n, 1, 2).flip(-1) / (N * RES / 2), align_corners=False)[..., 0].permute(0, 2, 1).reshape(T * n, -1)
        a = torch.atan2(xy[:, 1:], xy[:, :1])
        fr = 2. ** torch.arange(8, device=xy.device)
        return self.head(torch.cat([s, b["U"], torch.sin(a * fr), torch.cos(a * fr), torch.sin(xy[:, :1] / 100 * fr), torch.cos(xy[:, :1] / 100 * fr)], 1))


def dev_(t):
    """Tower arrays on the GPU, made once."""
    if "g" not in t:
        t["g"] = {a: torch.from_numpy(np.asarray(t[a], np.float16 if a == "F" else np.float32)).to(DEV) for a in ("F", "U", "xy", "Y", "good", "prof", "map")}
    return t["g"]


def batch(ts, qs, cs):
    """ts towers, qs query rows per tower (same length), cs rows of local sweeps per tower (at most NC)."""
    G = [dev_(t) for t in ts]
    Q = [torch.from_numpy(np.asarray(q)).to(DEV) for q in qs]
    b = {a: torch.cat([g[a][q] for g, q in zip(G, Q)]).float() for a in ("F", "U", "xy", "Y", "good")}
    C = [torch.from_numpy(np.r_[c, np.zeros(NC - len(c), int)].astype(int)).to(DEV) for c in cs]
    b["m"] = torch.tensor(np.stack([np.arange(NC) < len(c) for c in cs]), dtype=torch.float32, device=DEV)
    for k, a in (("cU", "U"), ("cxy", "xy"), ("cp", "prof")):
        b[k] = torch.stack([g[a][c] for g, c in zip(G, C)]) * b["m"][..., None]
    b["cF"] = torch.stack([g["F"][c] for g, c in zip(G, C)]).float() * b["m"][..., None, None]
    b["maps"] = torch.stack([g["map"] for g in G])[:, None] / 30
    return b


def mirror(b):
    s = torch.ones(b["F"].shape[-1], device=DEV)
    s[list(SIGN)] = -1
    b["good"] = b["good"].flip(1)
    b["F"], b["Y"], b["cp"], b["cF"] = b["F"].flip(1) * s, b["Y"].flip(1), b["cp"].flip(2), b["cF"].flip(2) * s
    f2, fu = torch.tensor([1., -1], device=DEV), torch.tensor([1., -1, 1, 1], device=DEV)
    b["xy"], b["cxy"], b["U"], b["cU"], b["maps"] = b["xy"] * f2, b["cxy"] * f2, b["U"] * fu, b["cU"] * fu, b["maps"].flip(3)
    return b


def train(model, data, steps, seed=0, lr=2e-3, T=4, n=96, log=0):
    rng = np.random.default_rng(seed)
    model.to(DEV).train()
    op = torch.optim.AdamW(model.parameters(), lr, weight_decay=1e-2)
    sc = torch.optim.lr_scheduler.OneCycleLR(op, lr, steps, pct_start=.1)
    run = 0
    for s in range(steps):
        ts = [data[i] for i in rng.choice(len(data), T, replace=False)]
        qs, cs = [], []
        for t in ts:
            p = rng.permutation(len(t["xy"]))
            _, f = np.unique(t["tile"][p], return_index=True)
            c = p[rng.permutation(f)[:rng.choice([0, 6, 25, rng.integers(0, 26)])]]
            r = np.setdiff1d(p, np.flatnonzero(np.isin(t["tile"], t["tile"][c])))
            cs.append(c), qs.append(rng.choice(r if len(r) else p, n))
        b = batch(ts, qs, cs)
        if rng.random() < .5:
            b = mirror(b)
        z = model(b)
        if "k" in b:
            import ray2
            loss = ray2.loss(z, b["Y"], b)
        else:
            loss = -(b["Y"] * Fn.log_softmax(z, -1)).sum(-1).mean()
        op.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1)
        op.step(), sc.step()
        if log and s % log == 0:
            print(s, round(loss.item(), 3), flush=True)
    return model.eval()


@torch.no_grad()
def predict(model, t, q, c):
    return model(batch([t], [q], [c])).cpu().numpy()


if __name__ == "__main__":
    import time
    D = [load("houston", i) for i in range(3)] + [load("newyork", 0)]
    g = np.random.default_rng(0)
    train(RayNet(), D, 3)
    for nm, M in (("RayNet", RayNet()), ("MapNet", MapNet()), ("UNet", UNet())):
        t0 = time.time()
        train(M, D, 30, log=29)
        q, c = np.arange(200), np.arange(300, 325)
        a = predict(M, D[0], q, c)
        e = predict(M, D[0], q[::-1].copy(), c)[::-1]
        DEV.type == 'mps' and torch.mps.synchronize()
        print(nm, sum(p.numel() for p in M.parameters()), f"{(time.time() - t0) / 30:.3f} s per step", np.abs(a - e).max())
