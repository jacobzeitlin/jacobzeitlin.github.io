"""Routing for vessels and nerves: paths through chosen points that keep clear of everything already placed and stay under the skin."""

from digits import *
from allparts import allparts

P = allparts()
D = digits()
SKIN = load('skin')['skin']
SK = Surf(*SKIN, 0.4)
SKM = trimesh.Trimesh(*SKIN, process=False)
_c = os.path.join(PARTS, 'obst.pkl')
if os.path.exists(_c) and os.path.getmtime(_c) > max(os.path.getmtime(os.path.join(PARTS, n + '.pkl')) for n in ('tendons', 'tidy', 'extras')):
    OBS = load('obst')
else:
    OBS = {}
    for k, o in P.items():
        s = Surf(o['v'], o['f'], 0.45)
        OBS[k] = (s.p.astype('f4'), s.n.astype('f4'))
    dump('obst', OBS)
NAMES = list(OBS)
OP = np.vstack([OBS[k][0] for k in NAMES]).astype(float)
ON = np.vstack([OBS[k][1] for k in NAMES]).astype(float)
SOLID = np.array([P[k]['layer'] in ('muscle', 'bone') for k in NAMES])
OI = np.concatenate([np.full(len(OBS[k][0]), i) for i, k in enumerate(NAMES)])
TUBE = {}  # id -> list of (points, radius)
NV = {}


def ids(*pre):
    """structure ids that start with any of these"""
    return [k for k in NAMES if k.startswith(tuple(pre))]


LAYER = lambda *l: [k for k in NAMES if P[k]['layer'] in l]
BURSA = ids('ub', 'rb', 'syn', 'c1s', 'c2s', 'c3s', 'c4s', 'c5s', 'c6s', 'fcrs')


def tri(ks):
    return trimesh.Trimesh(*merge([(P[k]['v'], P[k]['f']) for k in ks]), process=False)


_t = {}


def hit(ks, x, y, side=1, off=0.0):
    """z of the outermost surface of structures ks at (x, y), seen from the palm (side 1) or the back (-1), lifted by off"""
    key = ks if isinstance(ks, str) else tuple(ks)
    if key not in _t:
        _t[key] = SKM if key == 'skin' else tri([ks] if isinstance(ks, str) else ks)
    l = _t[key].ray.intersects_location([[x, y, 150.0 * side]], [[0, 0, -1.0 * side]])[0]
    if not len(l):
        return np.nan
    return (l[:, 2].max() if side > 0 else l[:, 2].min()) + side * off


def fp(i, x, r, p):
    """finger i, station x along its path, r mm radial and p mm palmar of the bone's centre line"""
    return D[i].lift3(np.array([float(x)]), np.array([[[r, p]]], float))[0, 0]


def fs(i, x, ang, depth=1.2):
    """point under the skin of finger i at station x: angle 0 palmar, +90 radial, 180 dorsal"""
    F_ = D[i].F
    k = F_.k(x)
    a = np.radians(ang)
    d = np.cos(a) * F_.Q[k] + np.sin(a) * F_.R[k]
    l = SKM.ray.intersects_location([F_.C[k]], [d])[0]
    t = np.linalg.norm(l - F_.C[k], axis=1).min() if len(l) else 9.0
    return F_.C[k] + d * (t - depth)


def pal(x, y, depth=1.5):
    return np.array([x, y, hit('skin', x, y, 1, -depth)])


def dor(x, y, depth=1.5):
    return np.array([x, y, hit('skin', x, y, -1, -depth)])


def route(way, r, skip=(), free=(), gap=0.15, skin=0.8, step=1.0, it=100, ease=2.6, a=0, b=0, tag=''):
    """smooth path through `way`, pushed off every structure except `skip`, off the tubes except `free`; ends stay put.
    a, b: mm at each end where touching is allowed (it joins or enters something there)"""
    way = np.array([w for w in way], float)
    assert np.isfinite(way).all(), (tag, way)
    if skin is not None:  # keep the chosen points themselves under the skin
        for _ in range(3):
            d, i = SK.q(way)
            way = way - SK.n[i] * np.clip(d + np.max(r) + skin + 0.1, 0, 4)[:, None]
    L = np.linalg.norm(np.diff(way, axis=0), axis=1).sum()
    n = max(5, int(L / step))
    X0 = spline(way, n) if len(way) > 2 else line(way[0], way[1], n)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X0, axis=0), axis=1))]
    r_ = np.interp(s / s[-1], np.linspace(0, 1, np.size(r)), np.atleast_1d(r)) if np.size(r) > 1 else np.full(n, float(r))
    lo, hi = X0.min(0) - 7, X0.max(0) + 7
    m = ((OP > lo) & (OP < hi)).all(1)
    if len(skip):
        m &= ~np.isin(OI, [NAMES.index(k) for k in skip])
    op, on, oi = OP[m], ON[m], OI[m]
    T = cKDTree(op) if len(op) else None
    tp = [(p, q, k) for k, l in TUBE.items() if k not in free for p, q in l if ((p > lo) & (p < hi)).all(1).any()]
    if tp:
        TP, TR_ = np.vstack([p for p, q, k in tp]), np.concatenate([q for p, q, k in tp])
        TT = cKDTree(TP)
    w = np.minimum(ramp(s, a * 0.6, a + 0.01) if a else 1, ramp(s[-1] - s, b * 0.6, b + 0.01) if b else 1) * np.ones(n)
    pin = np.minimum(ramp(s, 0, 4), ramp(s[-1] - s, 0, 4))
    D_ = np.zeros_like(X0)

    def push(X):
        G = np.zeros_like(X)
        c = np.full(len(X), 9.0)
        who = np.full(len(X), -1)
        if T is not None:
            d, i = T.query(X)
            sd = np.einsum('ij,ij->i', X - op[i], on[i])
            sg = np.where((sd < 0) & (SOLID[oi[i]] | (d < 2.0)), -1, 1)  # deeper than 2 mm inside a tendon or ligament is not possible
            dd = np.where(d < 0.7, sd, sg * d)
            c = dd - r_
            who = oi[i]
            G += on[i] * np.clip(gap - c, 0, 1.2)[:, None]
        if tp:
            d, i = TT.query(X, k=3)
            for k in range(3):
                e = d[:, k] - TR_[i[:, k]] - r_
                u = unit(X - TP[i[:, k]])
                G += u * np.clip(gap - e, 0, 0.8)[:, None] / 2
                c = np.minimum(c, e)
        if skin is not None:
            d, i = SK.q(X)
            G -= SK.n[i] * np.clip(d + r_ + skin, 0, 1.5)[:, None]
        return G * w[:, None], c, who

    for k in range(it):
        G, _, _ = push(X0 + D_)
        D_ = gsmooth(D_ + 0.6 * G, max(1.3, ease * (1 - k / it))) * pin[:, None]
        if k % 8 == 7:  # keep the points evenly spaced and the path free of kinks
            X = X0 + D_
            Y = gsmooth(X, 0.9)
            D_ = D_ + (Y - X) * pin[:, None]
    X = X0 + D_
    for k in range(6):  # settle: small corrections only, spread along the path
        G, _, _ = push(X)
        X = X + gsmooth(np.clip(G, -0.3, 0.3), 1.6) * 1.2 * pin[:, None]
    Y = gsmooth(X, 1.0)
    X = X + (Y - X) * pin[:, None]
    _, c, who = push(X)
    e = np.minimum(s, s[-1] - s) > min(3.0, s[-1] / 4)
    j = int(np.argmin(np.where((w > 0.5) & e & (X[:, 1] > -131), c, 9)))
    sk = SK.q(X)[0] + r_
    note = f"{tag:26s} L {s[-1]:5.0f} clear {c[j]:5.2f} at {np.round(X[j]).astype(int).tolist()} {NAMES[who[j]] if who[j] >= 0 and T is not None else '-':16s} moved {np.linalg.norm(D_, axis=1).max():4.1f} skin {-sk.max():4.1f}"
    if c[j] < -0.25 or -sk.max() < 0.3:
        note += '  <<<'
    LOG.append(note)
    return X, r_


LOG = []


def tube_mesh(X, r, m=8, flat=None, ends=(1, 1)):
    """round tube; flat=(half width, half thickness factor, normal) for a flattened one"""
    if flat is None:
        m = 6 if np.max(r) < 0.36 else m
        N = np.array([0.31, 0.2, 0.93])
        return sweep(X, N, r, r, m, ends, power=2.0)
    return sweep(X, flat[2], np.asarray(r) * flat[0], np.asarray(r) * flat[1], m, ends, power=2.0)


def put(id, layer, *paths, **kw):
    """store a structure made of one or more routed paths, cut where the forearm ends"""
    paths = [(X[m], np.asarray(r, float)[m]) for X, r in paths for m in [X[:, 1] > -131.6]]
    q = []
    for X, r in paths:
        for _ in range(3):  # nothing may show through the skin
            d, i = SK.q(X)
            X = X - SK.n[i] * np.clip(gsmooth(np.clip(d + r + 0.3, 0, 3), 1.0), 0, 3)[:, None]
        q.append((X, r))
    paths = q
    ms = [tube_mesh(X, r, **kw) for X, r in paths]
    v, f = merge(ms)
    if id in NV:
        v, f = merge([(NV[id]['v'], NV[id]['f']), (v, f)])
    NV[id] = dict(layer=layer, v=v, f=f, by='model')
    TUBE.setdefault(id, []).extend(paths)


def on(id, k=0, t=None, near=None):
    """a point on a stored path: at fraction t, or nearest to a point"""
    X = TUBE[id][k][0]
    if near is not None:
        return X[np.linalg.norm(X - np.asarray(near, float), axis=1).argmin()]
    return X[int(round(t * (len(X) - 1)))]
