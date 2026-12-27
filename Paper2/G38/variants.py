"""Networks and training runs with one part taken out (PROTOCOL.md). python3 variants.py train <64|256> <variant> <seed> [steps]"""
import sys
import types
from pathlib import Path

H = Path(__file__).resolve().parent
P2 = H.parent
CK = P2.parent / "Sim/out/g28_models/g38"
SIZE = (("K, NC = 256, 25", "K, NC = 64, 25"), ("120 / (K - 1)", "90 / (K - 1)"), ("torch.linspace(-60, 60, K)", "torch.linspace(-45, 45, K)"), ("L=32", "L=8"))  # as ../G33/net64.py
FWD = "    def forward(self, b, F=None):\n"
HIDE = (FWD, FWD + '        b = dict(b, noise=b["noise"] * 0)\n')
EDIT = {
    "full": (),
    "nomatch": (("raw = (xx - 2 * xy + yy) / n", "raw = (xx - 2 * xy + yy) * 0"),),  # the centred mismatch then is 0 as well
    "noattn": (("w = torch.softmax(q @ k.transpose(2, 3) / (c // self.h) ** .5 + self.bias[:, self.ix], -1)", "w = torch.eye(L, device=x.device).expand(n, self.h, L, L)"),),
    "plain": (),  # the training signal changes, not the network
    "clean": (HIDE,),
    "withheld": (HIDE,),
    "strongest": (("y = y + torch.where(obs > 0, rel, -8.) * torch.exp(self.sv[0]) * 2 / (sn + .15) - (1 - obs) * 4", "y = torch.where(obs > 0, rel, -8.) * 2 / (sn + .15) - (1 - obs) * 4"),),
}
OF = {64: ("nomatch", "noattn", "plain"), 256: ("clean", "withheld", "strongest")}


def network(K, v):
    s = (P2 / "G30/net.py").read_text()
    for a, b in (SIZE if K == 64 else ()) + EDIT[v]:
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    m = types.ModuleType(f"g38_{K}_{v}")
    exec(compile(s, m.__name__, "exec"), m.__dict__)
    return m.Search, m.DEV


def load(K, v, k):
    import torch
    S, dev = network(K, v)
    f = CK.parent / (f"g33_{k}.pt" if K == 64 else f"v3_{k}.pt") if v == "full" else CK / v / (f"g33_{k}.pt" if K == 64 else f"{v}_{k}.pt")
    m = S()
    m.load_state_dict(torch.load(f, weights_only=True))
    return m.to(dev).eval()


def plain(g):
    """One ideal signal for all towers: power, floor 30 dB under the median best beam, no scaling, 3 m position error, no pointing error."""
    return dict(g=1., n=1e-3, e=0., scale=1., sig=3., slope=1., off=0.)


if __name__ == "__main__":
    K, v, seed, steps = int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int((sys.argv + [14000])[5])
    (CK / v).mkdir(parents=True, exist_ok=True)
    sys.path.insert(1, str(P2 / ("G33" if K == 64 else "G30")))
    if K == 64:
        import train64 as t
        if v == "plain":
            t.D.signal = plain
        t.CK, t.Search = CK / v, network(K, v)[0]
        t.main(seed, steps)
    else:
        import torch
        import train as t
        if v == "clean":
            class Play(t.Play):
                def tower(self, j):
                    super().tower(j)
                    self.sl[j]["noise"] = 0.
                    self.b["noise"][j], self.e[j] = 0, 0

                def users(self, j, at):
                    super().users(j, at)
                    self.e[j] = 0
            t.Play = Play
        t.CK, t.Search = CK / v, network(K, v)[0]
        t.main(v, seed, steps, "dev")
