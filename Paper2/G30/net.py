"""SIMULATED. Search model of ../G28/model.py with a known noise level and an output that chooses the beam to serve (PROTOCOL.md)."""
import os

os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
import numpy as np
import torch
import torch.nn as nn

DEV = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
K, NC = 256, 25
STEP = np.deg2rad(120 / (K - 1))
ANG = torch.linspace(-60, 60, K) * np.pi / 180


class Layer(nn.Module):
    """Self-attention over groups of eight beams, with a learned bias for their distance."""

    def __init__(self, c, h=4, L=32, drop=0.):
        super().__init__()
        self.h, self.dr = h, drop
        self.n1, self.n2 = nn.LayerNorm(c), nn.LayerNorm(c)
        self.qkv, self.o = nn.Linear(c, 3 * c), nn.Linear(c, c)
        self.f = nn.Sequential(nn.Linear(c, 2 * c), nn.GELU(), nn.Dropout(drop), nn.Linear(2 * c, c))
        d = torch.arange(L)[:, None] - torch.arange(L)[None]
        self.register_buffer("ix", d + L - 1, persistent=False)
        self.bias = nn.Parameter(-torch.arange(-L + 1, L).abs()[None].float() * torch.tensor([1., .3, .1, 0.])[:h, None])

    def forward(self, x):
        n, L, c = x.shape
        q, k, v = self.qkv(self.n1(x)).reshape(n, L, 3, self.h, c // self.h).permute(2, 0, 3, 1, 4)
        w = torch.softmax(q @ k.transpose(2, 3) / (c // self.h) ** .5 + self.bias[:, self.ix], -1)
        x = x + self.o((w @ v).transpose(1, 2).reshape(n, L, c))
        return x + self.f(self.n2(x))


class Body(nn.Module):
    """Beam pairs in groups of four (with the neighbouring pairs), attention between groups, back to beam pairs."""

    def __init__(self, c, m, drop, layers=4):
        super().__init__()
        self.i = nn.Linear(8 * c, m)
        self.b = nn.Sequential(*[Layer(m, drop=drop) for _ in range(layers)])
        self.o = nn.Linear(m, 4 * c)
        self.z = nn.Sequential(nn.Linear(c, c), nn.GELU(), nn.Linear(c, c))

    def forward(self, x):  # user, pair, channel
        n, k, c = x.shape
        p = nn.functional.pad(x, (0, 0, 2, 2)).reshape(n, k + 4, c)
        g = torch.cat([p[:, j:j + k:4] for j in range(8)], -1)
        y = self.o(self.b(self.i(g))).reshape(n, k, c)
        return x + y + self.z(x + y)


class Search(nn.Module):
    """b: xy-derived r (T,q), ang (T,q); context cr, cang, cd (T,NC,K dB), cpk, m; state obs (T,q,K) 0/1, val (T,q,K) dB over floor.
    blind: ignores the readings when ranking (ablation)."""

    def __init__(self, c=48, heads=6, drop=.05, blind=False, nf=0):
        super().__init__()
        self.heads, self.blind, self.nf = heads, blind, nf
        self.att = nn.Sequential(nn.Linear(10, 48), nn.GELU(), nn.Linear(48, heads))
        self.sharp = nn.Parameter(torch.linspace(-3, 1, heads))  # how strongly a mismatch with the readings counts
        n = heads + 2
        self.inp = nn.Linear(2 * (2 * n + 2 + 3) + 4 + 10 + nf, c)
        self.body = Body(c, 128, drop)
        self.out = nn.Sequential(nn.LayerNorm(c), nn.Linear(c, 4))
        self.sv = nn.Parameter(torch.zeros(1))  # weight of the reading itself in the choice
        self.w = nn.Parameter(torch.zeros(n))
        self.end = nn.Sequential(nn.Linear(3 * c + 14, 64), nn.GELU(), nn.Linear(64, 1))

    def forward(self, b, F=None):
        r, a, cr, ca, cd, cpk, m = (b[k] for k in ("r", "ang", "cr", "cang", "cd", "cpk", "m"))
        obs, val = b["obs"], b["val"]
        if self.blind:
            obs, val = obs * 0, val * 0
        T, q, _ = obs.shape
        cnt = obs.sum(-1)
        any_ = (cnt > 0).float()
        top = torch.where(obs > 0, val, -99.).max(-1)[0] * any_ + (any_ - 1) * 0
        rel = torch.where(obs > 0, val - top[..., None], 0.)  # dB under the best reading
        dr = (r[:, :, None] - cr[:, None]) / 50
        da = a[:, :, None] - ca[:, None]
        tn = da * torch.minimum(r[:, :, None], cr[:, None]) / 50
        d2 = (dr ** 2 + tn ** 2) * 2500
        has = (m.sum(1) > 0).float()
        # does this sweep agree with the readings so far? both relative to their own best over the read beams
        cv = (cd + cpk[..., None])  # dB over the floor
        n = cnt.clamp(min=1)[:, :, None]
        x = torch.einsum("tqk,tck->tqc", obs, cv)
        xx = torch.einsum("tqk,tck->tqc", obs, cv ** 2)
        y, yy = (obs * val).sum(-1)[:, :, None], (obs * val ** 2).sum(-1)[:, :, None]
        xy = torch.einsum("tqk,tck->tqc", obs * val, cv)
        raw = (xx - 2 * xy + yy) / n
        cen = (raw - ((x - y) / n) ** 2).clamp(min=0)
        e = lambda v: v[:, :, None].expand(-1, -1, NC)  # noqa: E731
        ka = torch.stack([dr.abs(), tn.abs(), da.abs(), torch.log1p(d2) / 5, e(r) / 100, cr[:, None].expand(-1, q, -1) / 100, (raw + .01).sqrt() / 10, (cen + .01).sqrt() / 10, e(torch.log1p(cnt)) / 4, cpk[:, None].expand(-1, q, -1) / 30], -1)
        l = -torch.log1p(d2)
        w = torch.cat([self.att(ka).permute(0, 1, 3, 2) + l[:, :, None] - torch.exp(self.sharp)[:, None] * ((cen + 1).sqrt() - 1)[:, :, None] * torch.log1p(cnt)[:, :, None, None] / 3, torch.stack([l, -d2 / 300], 2)], 2)
        w = torch.softmax(w + ((1 - m) * -1e4)[:, None, None], -1) * has[:, None, None, None]
        lin = torch.exp(cd.clamp(min=-30) * .115)  # power ratio to the half
        C1 = torch.einsum("tqhc,tck->tqkh", w, lin)
        C2 = torch.einsum("tqhc,tck->tqkh", w, (cd >= -1).float())
        P = torch.einsum("tqhc,tc->tqh", w, cpk).mean(-1)
        near = torch.where(m[:, None] > 0, d2.clamp(min=.01).sqrt(), 300.).min(-1)[0]
        dl = a[:, :, None] - ANG.to(a.device)
        g = torch.stack([torch.exp(-(dl / s) ** 2) for s in (.02, .06, .2)] + [dl.abs()], -1)
        gp = g.reshape(T, q, K // 2, 2, 4).mean(3)
        u = torch.stack([r / 100, a, near / 100, has[:, None].expand(-1, q), m.sum(1)[:, None].expand(-1, q) / NC, torch.log1p(cnt) / 4, top / 30, (top - P) / 10 * any_, P / 30, b["noise"][:, None].expand(-1, q)], -1)
        pr = lambda v: v.reshape(T, q, K // 2, -1)  # noqa: E731
        nb = torch.exp(rel * .115) * obs
        X = [pr(C1), pr(C2), pr(obs), pr(rel / 10), pr(nb), pr((obs * (rel >= 0)).float()), pr((val * obs) / 30), gp, u[:, :, None].expand(-1, -1, K // 2, -1)]
        if self.nf:
            X.append(F)
        h = self.inp(torch.cat(X, -1)).reshape(T * q, K // 2, -1)
        h = self.body(h)
        z, y = self.out(h).reshape(T, q, K // 2, 2, 2).unbind(-1)
        z, y = z.reshape(T, q, K), y.reshape(T, q, K)
        z = z + 2 * torch.log((C1 ** 2 * torch.softmax(self.w, 0)).sum(-1) + 1e-3) * has[:, None, None]
        sn = b["noise"][:, None, None]
        y = y + torch.where(obs > 0, rel, -8.) * torch.exp(self.sv[0]) * 2 / (sn + .15) - (1 - obs) * 4
        x = y.detach().argmax(-1, keepdim=True)
        pick = torch.stack([obs.gather(2, x), rel.gather(2, x) / 3, torch.softmax(y.detach(), -1).gather(2, x), (y.detach().topk(2, -1)[0] * torch.tensor([1., -1.], device=y.device)).sum(-1, keepdim=True) / 5], -1)[..., 0, :]
        s = self.end(torch.cat([h[torch.arange(T * q, device=h.device), x.reshape(-1) // 2], h.mean(1), h.amax(1), u.reshape(T * q, -1), pick.reshape(T * q, -1)], -1)).reshape(T, q)
        return z, s, y
