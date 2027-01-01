"""Build pulleys, sheaths, plates, collaterals and sagittal bands for one digit (run for all five in parallel)."""

from digits import *


def lat(b, h, y, side, lift=0.0):
    """point on the side of a bone: h mm along its axis from the base, y mm palmar of the axis"""
    d = side * b.r
    for q in np.linspace(1, 0, 14):  # above, below or past the end of the bone at this level: slide back toward the middle
        hh = h if 0.6 < h < b.len - 0.6 else np.clip(h, 0.6 + (1 - q) * 2.5, b.len - 0.6 - (1 - q) * 2.5)
        c = b.c(hh / b.len) + q * y * b.p
        loc = b.m.ray.intersects_location([c], [d])[0]
        if len(loc):
            return loc[np.argmax((loc - c) @ d)] + d * lift
    q = b.v - b.o
    hh = q @ b.u - b.lo
    yy = (b.v - np.array([b.c(t) for t in np.clip(hh / b.len, 0, 1)])) @ b.p
    w = q @ d
    c = (hh - h) ** 2 + (yy - y) ** 2 + np.where(w > 0.35 * w.max(), 0, 1e3)
    return b.v[c.argmin()] + d * lift  # nearest vertex on that side


def size(b, t):
    """half height (palmar-dorsal) of a bone at fraction t"""
    h = (b.v - b.o) @ b.u
    m = np.abs(h - b.lo - t * b.len) < 1.0
    q = (b.v[m] - b.c(t)) @ b.p
    return (q.max() - q.min()) / 2, (q.max() + q.min()) / 2


from o3 import o3


def sesamoid_angle():
    v, f, _ = o3()['Sesamoid bones']
    n, l = comps(len(v), f)
    c = [compact(v, f[l[f[:, 0]] == j])[0].mean(0) for j in range(n)]
    F_ = D[0].F
    o = []
    for p in c:
        if p[1] < -5:
            k = cKDTree(F_.C).query(p)[1]
            q = F_.to2(k, p[None])[0] - D[0].o[k]
            o.append(np.degrees(np.arctan2(q[0], q[1])))
    return o


OFFS = {}


def build(i):
    d = D[i]
    F_ = d.F
    N = {}
    f = FN[i]
    mcp, pip, dip = d.mcp, d.pip, d.dip
    J = [('mcp', mcp, 0)] + ([('pip', pip, 1), ('dip', dip, 2)] if i else [('ip', pip, 1)])
    L1 = pip - mcp
    L2 = dip - pip
    add = lambda id, layer, m: N.__setitem__(f'{id}_{f}', dict(layer=layer, v=m[0], f=m[1], by='model'))
    TH = float(np.mean(sesamoid_angle())) if i == 0 else 0.0
    N['angle_' + f] = TH
    # ---- fibrous flexor sheath
    def reach(G, x, length):
        """stations of a band `length` mm long on the palmar surface, its middle at station x"""
        X = np.linspace(x - 12, x + 12, 97)
        q = gsmooth(d.sample(G, X[:, None], np.full((97, 1), 0.5))[:, 0], 3)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        s -= np.interp(x, X, s)
        return np.interp(-length / 2, s, X), np.interp(length / 2, s, X)

    G = d.wrap(d.sf, 0.78, 58, n=33, sx=2.4)
    if i:
        # mean lengths: A1 9, A2 16, A3 3, A4 7 to 9 mm.  Over a bent joint the palmar side is shorter than the finger's axis, so A1 and A3 are measured on it
        a2 = (mcp + 0.18 * L1, mcp + 0.55 * L1)
        a4 = (pip + 0.25 * L2, pip + 0.51 * L2)
        add('a1', 'sheath', d.patch(G, *reach(G, mcp - 0.8, 8.6), t=0.65))
        add('a2', 'sheath', d.patch(G, *a2, t=0.75))
        add('a3', 'sheath', d.patch(G, *reach(G, pip, 3.0), t=0.5))
        add('a4', 'sheath', d.patch(G, *a4, t=0.7))
        add('a5', 'sheath', d.patch(G, dip - 2.0, dip + 1.6, t=0.45))
        for n, (x0, x1) in (('c1', (a2[1] + 0.4, pip - 2.6)), ('c2', (pip + 2.2, a4[0] - 0.3)), ('c3', (a4[1] + 0.4, dip - 2.5))):
            w = float(np.clip((x1 - x0) * 0.32, 1.2, 2.2))
            s_ = max(x1 - x0 - w, 1.0)
            m = (x0 + x1) / 2  # two crossing strips
            add(
                n,
                'sheath',
                merge([d.patch(G, m - w / 2, m + w / 2, t=0.42, slope=s_, edge=0.6), d.patch(G, m - w / 2, m + w / 2, t=0.42, slope=-s_, edge=0.6)]),
            )
    else:
        Gt = d.wrap(d.sf, 0.78, 58, n=33, sx=2.4, mid=TH)
        # thumb (Gnanasekaran 2018, 55 thumbs): A1 5 mm long, starting 2 mm proximal to the crease at the joint; variable pulley 8 mm and
        # oblique pulley 16 mm past that crease; A2 6 mm long, starting 3 mm proximal to the distal crease.  marks.py draws the creases to match
        add('a1', 'sheath', d.patch(Gt, *reach(Gt, mcp - 0.9, 5.2), t=0.65))
        add('av', 'sheath', d.patch(G, mcp + 6.0, mcp + 9.8, t=0.45))
        add('ob', 'sheath', d.patch(G, mcp + 13.8, mcp + 19.0, t=0.7, slope=-0.30 * L1))
        add('a2', 'sheath', d.patch(G, pip - 5.0, pip + 1.0, t=0.55))
    # ---- synovial sheath of the digit
    x0, x1 = mcp - 13.0, dip + (1.0 if i else 0.5)
    xs = np.arange(x0, x1 + 0.01, 1.25)
    an = np.linspace(0, 360, 24, endpoint=False)
    Rg = np.full((len(d.x), 24, 2), np.nan)
    oc = np.full((len(d.x), 2), np.nan)
    for k in range(len(d.x)):
        if len(d.sf[k]) > 3:
            h = hull(fat(hull(d.sf[k]), 0.32))
            oc[k] = h.mean(0)
            Rg[k] = ray(h, oc[k], an)
    for a in range(24):
        for j in (0, 1):
            g = np.isfinite(Rg[:, a, j])
            Rg[:, a, j] = np.interp(d.x, d.x[g], Rg[g, a, j])
    Rg = smooth2(Rg, 1.6)
    from scipy.ndimage import map_coordinates

    Q = np.stack([np.stack([np.interp(xs, d.x, Rg[:, a, j]) for j in (0, 1)], 1) for a in range(24)], 1)
    e = np.clip(np.minimum(xs - x0, x1 - xs) / 2.5, 0, 1)
    e = (0.45 + 0.55 * np.sqrt(1 - (1 - e) ** 2))[:, None, None]
    m = Q.mean(1, keepdims=True)
    add('syn', 'sheath', tube(d.lift3(xs, m + (Q - m) * e)))
    # ---- volar plates and collateral ligaments
    for jn, xj, j in J:
        pb, db = F_.L[j], F_.L[j + 1]
        rho, cy = size(pb, 1 - 6.0 / pb.len if j == 0 else 1 - 4.0 / pb.len)
        rb, cb = size(db, min(0.09, 2.5 / db.len))
        th = {0: 1.15, 1: 0.95, 2: 0.75}[j]
        back = {0: 8.5, 1: 8.5, 2: 5.5}[j]
        fwd = {0: 2.6, 1: 2.0, 2: 1.6}[j]
        xs = np.linspace(xj - back, xj + fwd, int((back + fwd) / 0.8) + 1)
        ang = np.linspace(-46, 46, 15) + (TH if (i == 0 and jn == 'mcp') else 0)
        T_ = np.interp(xs, [xj - back, xj - 0.45 * back, xj + fwd], [0.5, 0.85 * th, th])
        A = smooth2(d.bone_at(ang), 2.0)
        A = np.stack([[np.interp(xs, d.x, A[:, a, q]) for q in (0, 1)] for a in range(len(ang))], 0).transpose(2, 0, 1)
        out = A - np.stack([np.interp(xs, d.x, d.o[:, q]) for q in (0, 1)], 1)[:, None]
        A = A + unit(out) * (T_ / 2 + 0.08)[:, None, None]
        mask = np.ones((len(xs) - 1, len(ang) - 1), bool)
        if j == 1 and i:
            mask[xs[:-1] < xj - 0.58 * back] = False
            c = np.arange(len(ang) - 1)
            mask[:, (c < 4) | (c > len(ang) - 6)] = True  # checkrein extensions
        add(f'vp_{jn}', 'ligament', sheet(d.lift3(xs, A), np.repeat(T_[:, None], len(ang), 1), 1.0, mask))
        ob = Obst([(pb.v, pb.f), (db.v, db.f)])
        for side, sn in ((1, 'r'), (-1, 'u')):
            hc = pb.len - rho
            O = np.array([hc - 0.25 * rho, cy - 0.45 * rho])
            P = np.array([pb.len + 0.75 * rb + 0.4, cb + 0.38 * rb])
            if i == 0 and j == 0:  # thumb: centers of the attachments 5.3 mm proximal and 3.4 mm distal to the joint
                O[0], P[0] = pb.len - 5.6, pb.len + 3.7
            dv = unit(P - O)
            nv = np.array([-dv[1], dv[0]])  # along the axis, palmar; nv points palmar-proximal
            nv = nv if nv[1] > 0 else -nv
            at = lambda q, l: lat(pb, q[0], q[1], side, l)
            bt = lambda q, l: lat(db, q[0] - pb.len, q[1], side, l)
            tp = {0: 1.0, 1: 0.8, 2: 0.6}[j]
            Aa = np.array([at(O + w * rho * nv, 0.3) for w in np.linspace(-0.36, 0.30, 7)])
            Bb = np.array([bt(P + w * rb * nv, 0.3) for w in np.linspace(-0.50, 0.40, 7)])
            add(f'{sn}cl_{jn}', 'ligament', sheet(gsmooth(taut(Aa, Bb, ob, tp / 2 + 0.1, rows=14, it=120), 0.6), tp, 0.9))
            ta = {0: 0.6, 1: 0.5, 2: 0.45}[j]
            Aa = np.array([at(O + w * rho * nv - 0.10 * rho * dv, 0.3) for w in np.linspace(0.40, 0.86, 6)])
            sx = np.linspace(xj - 0.02 * back, xj - 0.62 * back, 6)
            eb = d.lift3(
                sx,
                np.stack([[np.interp(sx, d.x, d.bone_at([side * 50 + (TH if (i == 0 and jn == 'mcp') else 0)])[:, 0, q]) for q in (0, 1)]], 0).transpose(
                    2, 0, 1
                ),
            )[:, 0]
            add(f'{sn}acl_{jn}', 'ligament', sheet(gsmooth(taut(Aa, eb, ob, ta / 2 + 0.1, rows=10, it=100), 0.6), ta, 0.8))
    # ---- sagittal bands
    x0, x1 = (mcp - 9.0, mcp + 1.0) if i else (mcp - 6.5, mcp + 1.5)
    ks = np.arange(len(d.x))
    near = (d.x > x0 - 8) & (d.x < x1 + (8 if i else 17))
    eds = {1: np.full(len(d.x), np.nan), -1: np.full(len(d.x), np.nan)}
    H = [None] * len(d.x)
    for k in ks[near]:
        if d.bh[k] is None or len(d.se[k]) < 4:
            continue
        e_ = hull(d.se[k])
        cs = [F_.sec(k, (N[f'{a_}{b_}_mcp_{f}']['v'], N[f'{a_}{b_}_mcp_{f}']['f']), 20) for a_ in 'ru' for b_ in ('cl', 'acl')]
        H[k] = hull(np.vstack([fat(e_, 0.1), fat(d.bh[k], 1.45)] + [fat(q, 0.42) for q in cs if len(q) > 3]))
        dd = e_ - d.o[k]
        a = np.degrees(np.arctan2(dd[:, 0], -dd[:, 1]))
        eds[1][k] = a.max()
        eds[-1][k] = a.min()  # 0 dorsal, + radial
    for side, sn in ((1, 'r'), (-1, 'u')):
        g = np.isfinite(eds[side])
        e_ = gsmooth(np.interp(d.x, d.x[g], eds[side][g]), 1.5)
        G = np.full((len(d.x), 17, 2), np.nan)
        for k in ks[near]:
            if H[k] is None:
                continue
            s0 = 180 - (abs(e_[k]) - 4) if side * e_[k] > 0 else 180 - 2
            G[k] = ray(H[k], d.o[k], side * np.linspace(s0, 47, 17))
        for a in range(17):
            for q in (0, 1):
                gg = np.isfinite(G[:, a, q])
                G[:, a, q] = np.interp(d.x, d.x[gg], G[gg, a, q])
        G = smooth2(G, 2.2, 0.5)
        add(f'{sn}sb', 'tendon', d.patch(G, x0, x1 - (2.7 if i == 0 and side < 0 else 0), t=0.5, nu=17, edge=0.8))
        if i == 0 and side < 0:  # adductor aponeurosis: from the adductor's insertion over the ulnar collateral ligament to the long extensor
            add('adap', 'tendon', d.patch(G, x1 - 2.3, x1 + 7.5, t=0.5, nu=17, edge=0.8))
    return N


if __name__ == '__main__':
    D = digits()
    from multiprocessing import get_context

    with get_context('fork').Pool(4) as p:
        R_ = p.map(build, [2, 1, 3, 4, 0], chunksize=1)
    ALL = {}
    [ALL.update(r) for r in R_]
    print('thumb plate turned by %.0f degrees' % ALL['angle_thumb'])
    [ALL.pop(k) for k in list(ALL) if k.startswith('angle_')]
    dump('dparts', ALL)
    bad = [k for k, o in ALL.items() if len(rim(o['f'])) or not np.isfinite(o['v']).all()]
    print(len(ALL), 'parts', sum(len(o['f']) for o in ALL.values()), 'triangles; not closed or not finite:', bad)
    # contact checks: how far each part goes into the bones and the tendons
    fr = frames()
    for i in range(5):
        bo = Obst([(b.v, b.f) for b in D[i].F.L])
        fl = Obst([(o['v'], o['f']) for o in D[i].flex])
        r = []
        for k, o in ALL.items():
            if k.endswith('_' + FN[i]):
                a = bo.q(o['v'])[0]
                b = fl.q(o['v'])[0]
                r.append(f"{k[:-len(FN[i]) - 1]} {a.min():.1f}/{b.min():.1f}")
        print(FN[i], 'deepest into bone/flexor:', ', '.join(r))
