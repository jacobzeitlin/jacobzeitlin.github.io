"""Small Open3DModel ligaments and sesamoids that fit these bones, plus palmar structures neither source has in the right place."""

import pickle
from hoods import *


def pieces(k, keep=lambda c: True):
    v, f = O[k][:2]
    n, l = comps(len(v), f)
    ps = [compact(v, f[l[f[:, 0]] == i]) for i in range(n)]
    return [m for m in ps if keep(m[0].mean(0))]


if __name__ == '__main__':
    D = digits()
    E = {}
    al = Obst([b for k, b in B.items()])

    def take(id, k, layer='ligament', keep=lambda c: True, gap=None):
        v, f = merge(pieces(k, keep))
        v = off_bone(v, al, gap, cap_=1.6) if gap is not None else v
        E[id] = dict(layer=layer, v=v, f=f, by='o3')

    take('cmc_d', 'Dorsal carpometacarpal ligaments', keep=lambda c: c[0] < 7, gap=0.02)
    take('cmc_p', 'Palmar carpometacarpal ligaments', keep=lambda c: c[0] < 5, gap=0.02)
    take('mc_d', 'Dorsal metacarpal ligaments', keep=lambda c: c[0] < 5, gap=-0.1)
    take('mc_p', 'Palmar metacarpal ligaments', keep=lambda c: c[0] < 0, gap=-0.1)
    take('mc_i', 'Interosseous metacarpal ligaments', keep=lambda c: c[0] < 0)
    for j, m in enumerate(sorted(pieces('Deep transverse metacarpal ligament'), key=lambda m: -m[0][:, 0].mean()), 1):
        E[f'dtml_{j}'] = dict(layer='ligament', v=m[0], f=m[1], by='o3')
    ses = sorted(pieces('Sesamoid bones'), key=lambda m: -m[0][:, 0].mean())
    fr5 = frames()[4][0]
    q = ses[3][0].mean(0) - fr5.c(1 - 6 / fr5.len)
    ses[3] = (
        ses[3][0] + (-3.9 - q @ fr5.r) * fr5.r + (-5.0 - ((ses[3][0].mean(0) - fr5.o) @ fr5.u - fr5.hi)) * fr5.u,
        ses[3][1],
    )  # small finger: into the ulnar side of the volar plate (the source leaves it under the flexor tendons)
    for id, m in zip(('ses_tr', 'ses_tu', 'ses_i', 'ses_s'), ses):
        E[id] = dict(layer='bone', v=off_bone(m[0], al, 0.25, rad=8, cap_=3), f=m[1], by='o3')
        print(id, m[0].mean(0).round(0), 'gap to bone after', al.q(E[id]['v'])[0].min().round(2))
    # ---- palmaris brevis: a thin sheet of uneven slips from the ulnar border of the aponeurosis and retinaculum, hugging the hypothenar muscles, to the skin of the ulnar palm
    hyp = [I[k][:2] for k in ('adm', 'fdm', 'odm')]
    ob = Obst(hyp + [(OUT['tcl']['v'], OUT['tcl']['f']), B['Pisiform bone'], B['Fifth metacarpal bone']])
    ap = APO[0]
    YS = np.arange(-48.5, -21.4, 0.75)
    cols = []
    st = []
    for y in YS:
        m = np.abs(ap[:, 1] - max(y, -44)) < 2
        x0 = np.quantile(ap[m, 0], 0.03) + 2.0
        st.append((x0, ap[m & (ap[:, 0] < x0 + 3), 2].mean() - 0.6))
    st = gsmooth(np.array(st), 3)
    for y, (x0, z0) in zip(YS, st):
        P2 = [slice_pts(*h_, np.array([0, y, 0.0]), np.array([0, 1.0, 0]))[:, [0, 2]] for h_ in hyp]
        body = hull(np.vstack([p for p in P2 if len(p) > 3]))
        o = body.mean(0)
        h = hull(np.vstack([fat(body, 1.1), [[x0, z0]]]))
        a0 = np.degrees(np.arctan2(x0 - o[0], z0 - o[1]))
        cols.append(ray(h, o, np.linspace(a0, -62, 45)))
    G = np.stack(cols, 1)
    G = np.stack([gaussian_filter(G[..., k], (2.4, 3.0), mode='nearest') for k in (0, 1)], -1)
    G = np.stack([G[..., 0], np.broadcast_to(YS, G.shape[:2]), G[..., 1]], -1)
    d, nn = ob.q(G.reshape(-1, 3))
    mm = np.clip(0.75 - d, 0, 1.5).reshape(G.shape[:2])
    mm = np.maximum(mm, gaussian_filter(mm, 2.0))
    G = G + nn.reshape(G.shape) * mm[..., None]
    from scipy.ndimage import map_coordinates

    rng = np.random.default_rng(4)
    ms = []
    ts = []
    n_ = 7
    nu, nc = 34, 7
    wob = lambda a, k=3: a * np.interp(np.linspace(0, k, nu), np.arange(k + 1), rng.uniform(-1, 1, k + 1))
    for j in range(n_):
        u = np.linspace(rng.uniform(0, 0.05), rng.uniform(0.80, 1.0), nu)
        s_ = np.linspace(0, 1, nu)
        y0 = np.linspace(-46.3, -23.6, n_)[j]
        yc = y0 + rng.uniform(-0.7, 0.7) * (s_ - 0.5) + gsmooth(wob(0.35)[:, None], 2)[:, 0]
        w = 3.75 * (1 - 0.45 * np.abs(2 * s_ - 1) ** 4) * (1 + gsmooth(wob(0.1, 5)[:, None], 1.5)[:, 0])
        y = yc[:, None] + w[:, None] * np.linspace(-0.5, 0.5, nc)
        c = [np.broadcast_to(u[:, None] * (G.shape[0] - 1), y.shape), (np.clip(y, YS[0], YS[-1]) - YS[0]) / 0.75]
        Q = np.stack([map_coordinates(G[..., k], c, order=1, mode='nearest') for k in range(3)], -1)
        ms.append(sheet(Q, 0.95, 1.3))
        q = np.broadcast_to((1 - s_ / rng.uniform(0.16, 0.26))[:, None], y.shape).reshape(-1)
        assert len(ms[-1][0]) == 2 * len(q)
        ts.append(np.tile(np.clip(q + 0.35, 0, 1), 2))
    v, f = merge(ms)
    E['pb'] = dict(layer='muscle', v=v, f=f, by='model', t=np.concatenate(ts))

    # ---- transverse palmar ligament (palmar aponeurosis pulley) and natatory ligament, laid over the flexor sheaths
    def across(id, dx, wid, lift, t, n=7):
        cols = []
        for q in np.linspace(-0.5, 0.5, n):
            pts = []
            for i in (1, 2, 3, 4):
                d = D[i]
                x = d.mcp + dx + q * wid
                G = d.wrap(d.sf, 1.35, 58, n=33, sx=2.4)
                u = [0.06, 0.28, 0.5, 0.72] if i == 1 else ([0.28, 0.5, 0.72, 0.94] if i == 4 else [0.3, 0.5, 0.7])
                pts += [p for p in d.sample(G, np.full((1, len(u)), x), np.array([u]))[0]]
            cols.append(gsmooth(spline(np.array(pts), 80), 1.5))
        G = np.stack(cols, 1)
        fl = Obst(
            [(OUT[k]['v'], OUT[k]['f']) for k in OUT if k[:3] in ('fds', 'fdp') and k[-1] in '1234'] + [B[k] for k in B if 'metacarpal' in k or 'Proximal' in k]
        )
        for _ in range(3):
            dd, nn = fl.q(G.reshape(-1, 3))
            m = np.clip(lift - dd, 0, 2).reshape(G.shape[:2])
            m = np.maximum(m, gaussian_filter(m, 1.5))
            G = G + nn.reshape(G.shape) * m[..., None]
        E[id] = dict(layer='sheath', by='model', **dict(zip('vf', sheet(G, t, 1.0))))

    across('tlpa', -10.5, 7.0, 1.2, 0.5)
    across('nat', 14.5, 3.6, 1.2, 0.5)
    print({k: (len(o['f']), len(rim(o['f'])), round(float(al.q(o['v'])[0].min()), 2)) for k, o in E.items()})
    dump('extras', E)
