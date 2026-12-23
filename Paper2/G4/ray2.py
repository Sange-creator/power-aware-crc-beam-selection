"""SIMULATED. Round 1: RayNet built against memorising (ROUNDS.md)."""
import numpy as np
import torch
import torch.nn as nn

from models import B, DEV, NC, Block, K

ANG = torch.linspace(-60, 60, K).reshape(B, 2).mean(1) * np.pi / 180
STEP = np.deg2rad(120 / (K - 1)) * 2  # one beam pair
DIST = [1, 3, 9, 11]


class Ray2(nn.Module):
    def __init__(self, c=48, link=False, heads=4, drop=.1, climb=False, use_map=True):
        super().__init__()
        self.link, self.heads, self.climb, self.use_map = link, heads, climb, use_map
        self.att = nn.Sequential(nn.Linear(11, 48), nn.GELU(), nn.Linear(48, heads))
        if link:
            self.pair = nn.Sequential(nn.Linear(13, 16), nn.GELU(), nn.Linear(16, 2))
        n = heads + 3 + 2 * link
        self.mix = nn.Parameter(torch.zeros(n))
        self.inp = nn.Linear(12 + 5 + 3 + 2 * n + 3 + 1, c)
        self.body = nn.ModuleList([Block(c, d) for d in (1, 2, 4, 8, 1, 2)])
        self.drop = nn.Dropout(drop)
        self.out = nn.Sequential(nn.LayerNorm(c), nn.Linear(c, 2))

    def augment(self, F, U, cF, cU, cp, T, q):
        """One rotation, stretch, map dropout and wall jitter per tower."""
        d = F.device
        s = torch.exp((torch.rand(T, 1, 1, device=d) - .5) * .575)
        jit = torch.exp(.05 * torch.randn(T, 1, B, device=d))
        keep = (torch.rand(T, 1, 1, 1, device=d) > .25).float()
        F, cF = (x.clone() for x in (F, cF))
        for x in (F, cF):
            x[..., DIST] = x[..., DIST] * s[..., None]
            x[..., 1] = x[..., 1] * jit
        F, cF = F * keep, cF * keep
        U, cU = (torch.cat([u[..., :1] * s, u[..., 1:2], u[..., 2:] * keep[..., 0]], -1) for u in (U, cU))
        k = torch.randint(-32, 33, (T,), device=d)
        idx = torch.arange(B, device=d)[None] - k[:, None]
        ok = ((idx >= 0) & (idx < B)).float()
        idx = idx.clamp(0, B - 1)
        g = lambda x: torch.gather(x, 2, idx[:, None, :, None].expand(-1, x.shape[1], -1, x.shape[3])) * ok[:, None, :, None]  # noqa: E731
        return g(F), U, g(cF), cU, g(cp), ok, k

    def forward(self, b):
        T = len(b["cxy"])
        q = len(b["F"]) // T
        F, U = b["F"].reshape(T, q, B, -1), b["U"].reshape(T, q, 4)
        cF, cU, cp, m = b["cF"], b["cU"], b["cp"].reshape(T, NC, B, 2), b["m"]
        if not self.use_map:
            F, cF, U, cU = F * 0, cF * 0, U * U.new_tensor([1, 1, 0, 0]), cU * U.new_tensor([1, 1, 0, 0])
        U, cU = (torch.cat([u[..., :1], torch.arcsin(u[..., 1:2].clamp(-1, 1)), u[..., 2:]], -1) for u in (U, cU))
        ok, k = torch.ones(T, B, device=F.device), torch.zeros(T, device=F.device)
        if self.training:
            F, U, cF, cU, cp, ok, k = self.augment(F, U, cF, cU, cp, T, q)
            b["ok"], b["k"], b["climb"] = ok, k, self.climb
        F, cF = F[..., 1:], cF[..., 1:]
        dl = U[..., 1:2] + k[:, None, None] * STEP - ANG.to(F.device)  # tower, query, beam pair
        g = torch.stack([torch.exp(-(dl / s) ** 2) for s in (.015, .05, .2)] + [dl.abs(), torch.exp(-(dl / .025) ** 2) * U[..., 2:3]], -1)
        rq, rc = U[..., :1] * 100, cU[:, None, :, 0] * 100
        da = U[..., 1:2] - cU[:, None, :, 1]
        rad, tan = rq - rc, da * torch.minimum(rq, rc)
        d2 = rq ** 2 + rc ** 2 - 2 * rq * rc * torch.cos(da)
        d = d2.clamp(min=.01).sqrt()
        e = lambda x: x[:, :, None].expand(-1, -1, NC, -1)  # noqa: E731
        c = lambda x: x[:, None].expand(-1, q, -1, -1)  # noqa: E731
        ka = torch.stack([rad.abs() / 50, tan.abs() / 50, d / 50, torch.log1p(d2) / 5, da.abs()], -1)
        ka = torch.cat([ka, e(U[..., [0, 2, 3]]), c(cU[..., [0, 2, 3]])], -1)
        big = ((1 - m) * -1e4)[:, None, None]
        l = -torch.log1p(d2)
        w = torch.cat([self.att(ka).transpose(2, 3) + l[:, :, None], torch.stack([l, -d2 / 200, -d2 / 2000], 2)], 2)
        has = (m.sum(1) > 0).float()
        w = torch.softmax(w + big, -1)
        C = torch.einsum("tqhc,tcbk->tqbhk", w, cp)
        if self.link:
            x = torch.cat([(F[:, :, None] - cF[:, None]).abs(), (l / 5)[..., None, None].expand(-1, -1, -1, B, 1)], -1)
            v = self.pair(x) + l[..., None, None] + ((1 - m) * -1e4)[:, None, :, None, None]
            C = torch.cat([C, torch.einsum("tqcbh,tcbk->tqbhk", torch.softmax(v, 2), cp)], 3)
        C = C * has[:, None, None, None, None]
        near = torch.where(m[:, None] > 0, d, 300).min(-1)[0] / 100
        u = torch.stack([U[..., 0], U[..., 2], U[..., 3], near, has[:, None].expand(-1, q), m.sum(1)[:, None].expand(-1, q) / NC], -1)
        x = torch.cat([F, g, u[:, :, None].expand(-1, -1, B, -1), C.flatten(3), ok[:, None, :, None].expand(-1, q, -1, 1)], -1)
        h = self.inp(x).reshape(T * q, B, -1)
        for f in self.body:
            h = self.drop(f(h))
        z = self.out(h).reshape(T, q, B, 2)
        base = torch.log((C * torch.softmax(self.mix, 0)[:, None]).sum(3) + 1e-3)
        z = z + 2 * base * has[:, None, None, None]
        z = z + (ok[:, None, :, None] - 1) * 1e4
        return z.reshape(T * q, K)


def loss(z, Y, b):
    """Cross-entropy on the beams that stay in view after the rotation; users who lose their beams count less."""
    T = len(b["k"])
    q = len(Y) // T
    idx = torch.arange(B, device=Y.device)[None] - b["k"][:, None]
    ok = ((idx >= 0) & (idx < B)).float()
    roll = lambda v: (torch.gather(v.reshape(T, q, B, 2), 2, idx.clamp(0, B - 1)[:, None, :, None].expand(-1, q, -1, 2)) * ok[:, None, :, None]).reshape(T * q, K)  # noqa: E731
    y = roll(Y)
    w = y.sum(1)
    lp = torch.log_softmax(z, -1)
    ce = -(torch.where(y > 0, y * lp, 0)).sum() / w.sum().clamp(min=1)
    if not b["climb"]:
        return ce
    g = roll(b["good"])
    has = (g.sum(1) > 0) & (w > .5)  # a user whose good beams left the view teaches nothing
    s = torch.logsumexp(torch.where(g > 0, lp, -1e4), 1)
    return -(s * has).sum() / has.sum().clamp(min=1) + .3 * ce
