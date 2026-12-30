"""Replay calibration fully, then release each test row as soon as all stops are known."""

from experiment import np, H, S, save, score, tasks, evaluate, g36
import torch


@torch.no_grad()
def play(model, x, d, v, b, rule, limit, counts):
    cal = {k: t[:, :19] if k in ("r", "ang") else t for k, t in x.items()}
    read = torch.zeros_like(d[:, :19], dtype=torch.bool)
    loss = []
    prob = []
    for j in range(48 // b + 1):
        z, s, y = model(dict(cal, obs=read.float(), val=v[:, :19] * read))
        if j:
            loss.append(d[:, :19].gather(2, y.argmax(-1, keepdim=True))[..., 0])
            prob.append(torch.sigmoid(s))
        read = g36.choose(torch.softmax(torch.where(read, -1e9, z), -1), read, b, rule)
    D = np.zeros((*d.shape[:2], 48 // b), np.float32)
    P = np.ones_like(D)
    D[:, :19] = torch.stack(loss, -1).cpu().numpy()
    P[:, :19] = torch.stack(prob, -1).cpu().numpy()
    sc = score(D[:, :19], P[:, :19], b, 0.05)
    floor = np.sort(np.where(D[:, :19] < -0.5, sc, np.inf).min(2), axis=1)[:, 1]
    if b == 4:
        floor = np.minimum(floor, np.min(limit))
    # At 0.5 dB each calibration score can only decrease. The second rank bounds both local stops.
    active = [np.arange(19, n) for n in counts]
    read = torch.zeros_like(d, dtype=torch.bool)
    for j in range(48 // b + 1):
        width = max(map(len, active))
        if not width:
            break
        width = min(d.shape[1], max(8, 1 << (width - 1).bit_length()))
        ix = torch.as_tensor(
            np.stack([np.pad(a, (0, width - len(a))) for a in active]), device=d.device
        )
        u = ix[..., None].expand(-1, -1, 64)
        state = read.gather(1, u)
        inputs = x | {k: x[k].gather(1, ix) for k in ("r", "ang")}
        z, s, y = model(dict(inputs, obs=state.float(), val=v.gather(1, u) * state))
        if j:
            pr = torch.sigmoid(s).cpu().numpy()
            db = (
                d.gather(1, u)
                .gather(2, y.argmax(-1, keepdim=True))[..., 0]
                .cpu()
                .numpy()
            )
            odds = np.clip(pr.astype(float), 1e-6, 1 - 1e-6)
            go = np.log(odds / (1 - odds)) - 0.05 * b * j >= floor[:, None]
            for i, a in enumerate(active):
                D[i, a, j - 1] = db[i, : len(a)]
                P[i, a, j - 1] = pr[i, : len(a)]
                active[i] = a[go[i, : len(a)]]
        if j < 48 // b:
            read.scatter_(
                1,
                u,
                g36.choose(
                    torch.softmax(torch.where(state, -1e9, z), -1), state, b, rule
                ),
            )
    return D, P


def run():
    models, pack, _ = g36.world(64)
    for b in (4, 1):
        rule = g36.rule(64) if b == 4 else g36.OLD
        limits = np.load(H / "net4_sim_dev.npy") if b == 4 else [[[], []]] * 3
        for g in S:
            if (H / f"net{b}_mixed_{g}.npy").exists():
                continue
            data = tasks(g, "mixed")
            size = max(len(t["r"]) for t, w in data)
            step = max(1, 3000 // size)
            values = []
            for j in range(0, len(data), step):
                group = data[j : j + step]
                batch = []
                counts = []
                for t, w in group:
                    counts.append(len(t["r"]))
                    ix = np.arange(size) % counts[-1]
                    batch.append(pack(t | {k: t[k][ix] for k in ("r", "a", "V", "dB")}))
                x = {k: torch.cat([a[0][k] for a in batch]) for k in batch[0][0]}
                d, v = [torch.cat([a[i] for a in batch]) for i in (1, 2)]
                runs = []
                for model, limit in zip(models, limits):
                    db, p = play(model, x, d, v, b, rule, limit, counts)
                    runs.append(
                        [
                            evaluate(a[:n], q[:n], w, b, 0.05, limit)
                            for a, q, n, (_, w) in zip(db, p, counts, group)
                        ]
                    )
                values.extend(np.mean(runs, 0))
            save(f"net{b}", g, "mixed", values)


if __name__ == "__main__":
    run()
