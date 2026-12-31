"""Finger structures modelled on these bones and tendons: pulleys, digital sheaths, volar plates, collateral ligaments, sagittal bands."""

import pickle
from finger import *
from scipy.spatial import ConvexHull
from scipy.ndimage import gaussian_filter

OUT, APO = load('tendons')
B = bones()
NEW = {}
RING = np.stack([np.cos(np.linspace(0, 2 * np.pi, 16, endpoint=False)), np.sin(np.linspace(0, 2 * np.pi, 16, endpoint=False))], 1)


def hull(q):
    return q[ConvexHull(q).vertices]  # counter-clockwise


def fat(q, r):
    return (q[:, None] + r * RING[None]).reshape(-1, 2)


def ray(poly, o, ang):
    """where rays from o leave a convex polygon; angle 0 palmar (+y), +90 radial (+x)"""
    a = np.radians(ang)
    d = np.stack([np.sin(a), np.cos(a)], 1)
    p = poly
    q = np.roll(poly, -1, 0)
    e = q - p
    r = np.full(len(a), np.nan)
    for i in range(len(p)):
        den = d[:, 0] * e[i, 1] - d[:, 1] * e[i, 0]
        w = p[i] - o
        with np.errstate(divide='ignore', invalid='ignore'):
            t = (w[0] * e[i, 1] - w[1] * e[i, 0]) / den
            s = (w[0] * d[:, 1] - w[1] * d[:, 0]) / den
        m = (np.abs(den) > 1e-9) & (s >= -1e-6) & (s <= 1 + 1e-6) & (t > 0)
        r[m] = np.fmax(r[m], t[m])
    return o + r[:, None] * d


def arc(poly, a, b, n):
    """the part of a convex polygon from point a to point b going round the palmar side (or the side of `via`), n equal steps"""
    P = poly
    k = len(P)
    D = np.vstack([P, P[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]

    def pos(x):
        e = D[1:] - D[:-1]
        t = np.clip(((x - D[:-1]) * e).sum(1) / np.maximum((e**2).sum(1), 1e-12), 0, 1)
        c = D[:-1] + t[:, None] * e
        i = np.linalg.norm(c - x, axis=1).argmin()
        return s[i] + t[i] * (s[i + 1] - s[i])

    u, w = pos(a), pos(b)
    w = w if w > u else w + s[-1]
    q = np.linspace(u, w, n) % s[-1]
    return np.stack([np.interp(q, s, D[:, j]) for j in (0, 1)], 1)


def smooth2(G, sx, sy=0):
    return np.stack([gaussian_filter(G[..., j], (sx, sy), mode='nearest') for j in range(G.shape[-1])], -1)


class Digit:
    """2D sections of bones and tendons along a finger, and smooth surfaces wrapped around them"""

    def __init__(s, i):
        s.i = i
        s.F = F_ = Finger(i, soft=4.0 if i else 8.0)
        s.bs = merge([(b.v, b.f) for b in F_.L])
        s.x = F_.x
        s.mcp, s.pip = F_.joint[:2]
        s.dip = F_.joint[2] if i else F_.joint[1]
        s.flex = [OUT[k] for k in ([f'fdp{i}', f'fds{i}'] if i else ['fpl'])]
        s.ext = [OUT[k] for k in {0: ['epl', 'epb'], 1: ['edc1', 'ei'], 4: ['edc4', 'edm']}.get(i, [f'edc{i}'])]
        s.sb = [F_.sec(k, s.bs) for k in range(F_.n)]
        s.sf = [np.vstack([F_.sec(k, (o['v'], o['f']), 16) for o in s.flex] + [np.zeros((0, 2))]) for k in range(F_.n)]
        s.se = [np.vstack([F_.sec(k, (o['v'], o['f']), 16) for o in s.ext] + [np.zeros((0, 2))]) for k in range(F_.n)]
        s.o = np.array([(q.max(0) + q.min(0)) / 2 if len(q) > 3 else [np.nan] * 2 for q in s.sb])
        s.o = np.stack([gsmooth(np.interp(s.x, s.x[np.isfinite(s.o[:, j])], s.o[np.isfinite(s.o[:, j]), j]), 2) for j in (0, 1)], 1)
        s.bh = [hull(q) if len(q) > 3 else None for q in s.sb]

    def bone_at(s, ang, lift=0.0):
        """points on the bone outline (n stations, angles, 2)"""
        ang = np.atleast_1d(ang).astype(float)
        G = np.full((len(s.x), len(ang), 2), np.nan)
        for k, h in enumerate(s.bh):
            if h is not None:
                G[k] = ray(h, s.o[k], ang)
        for a in range(len(ang)):
            for j in (0, 1):
                g = np.isfinite(G[:, a, j])
                G[:, a, j] = np.interp(s.x, s.x[g], G[g, a, j])
        if lift:
            d = G - s.o[:, None]
            G = G + lift * d / np.linalg.norm(d, axis=2, keepdims=True)
        return G

    def wrap(s, soft, off, ang, extra=None, n=25, sx=2.0, side=1, mid=0.0):
        """surface over tendon sections (offset off) that comes down to the bone outline at +-ang (from palmar, or from dorsal when side=-1)"""
        A = s.bone_at([-ang + mid if side > 0 else 180 + ang, ang + mid if side > 0 else 180 - ang], 0.1)
        G = np.full((len(s.x), n, 2), np.nan)
        for k in range(len(s.x)):
            if len(soft[k]) < 4:
                continue
            q = [fat(hull(soft[k]), off), A[k]] + ([extra[k]] if extra is not None else [])
            h = hull(np.vstack(q))
            G[k] = arc(h, A[k, 1], A[k, 0], n) if side > 0 else arc(h, A[k, 0] if False else A[k, 0], A[k, 1], n)
        for a in range(n):
            for j in (0, 1):
                g = np.isfinite(G[:, a, j])
                G[:, a, j] = np.interp(s.x, s.x[g], G[g, a, j])
        return smooth2(G, sx / s.F.step)

    def lift3(s, xs, Q):
        """2D points Q (len(xs), n, 2) at stations xs -> 3D"""
        F_ = s.F
        ip = lambda A: np.stack([np.interp(xs, s.x, A[:, j]) for j in range(3)], 1)
        C, R, P = ip(F_.C), ip(F_.R), ip(F_.Q)
        return C[:, None] + Q[..., :1] * R[:, None] + Q[..., 1:] * P[:, None]

    def sample(s, G, xs, u):
        """grid points at stations xs (r,c) and fractions u (r,c) across G"""
        from scipy.ndimage import map_coordinates

        xs, u = np.broadcast_arrays(np.asarray(xs, float), np.asarray(u, float))
        c = [xs / s.F.step, u * (G.shape[1] - 1)]
        q = np.stack([map_coordinates(G[..., j], c, order=1, mode='nearest') for j in (0, 1)], -1)
        F_ = s.F
        ip = lambda A: np.stack([np.interp(xs, s.x, A[:, j]) for j in range(3)], -1)
        return ip(F_.C) + q[..., :1] * ip(F_.R) + q[..., 1:] * ip(F_.Q)

    def patch(s, G, x0, x1, u0=0.0, u1=1.0, t=0.6, nu=19, slope=0.0, up=None, edge=1.0):
        """a band of the wrapped surface from station x0 to x1; slope shifts it along the finger from one side to the other"""
        n = max(4, int(round((x1 - x0) / 1.0)) + 1)
        X = np.linspace(x0, x1, n)[:, None]
        U = np.linspace(u0, u1, nu)[None]
        return sheet(s.sample(G, X + slope * (U - 0.5), np.repeat(U, n, 0)), t, edge)


def tube(G3, close=True):
    """closed tube through rings (r, m, 3) with capped ends"""
    r, m = G3.shape[:2]
    V = G3.reshape(-1, 3)
    j = np.arange(m)
    jn = np.roll(j, -1)
    f = np.vstack([np.vstack([np.c_[i * m + j, (i + 1) * m + j, (i + 1) * m + jn], np.c_[i * m + j, (i + 1) * m + jn, i * m + jn]]) for i in range(r - 1)])
    n = len(V)
    V = np.vstack([V, G3[0].mean(0), G3[-1].mean(0)])
    f = np.vstack([f, np.c_[np.full(m, n), j, jn], np.c_[np.full(m, n + 1), (r - 1) * m + jn, (r - 1) * m + j]])
    return orient(V, f)


def add(id, layer, v, f, by='model'):
    NEW[id] = dict(layer=layer, v=v, f=f, by=by)


def digits():
    """all five, cached against the tendon file"""
    c, src = (os.path.join(PARTS, n + '.pkl') for n in ('digits', 'tendons'))
    if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(src):
        return load('digits')
    from multiprocessing import get_context

    frames()
    with get_context('fork').Pool(4) as p:
        D = p.map(Digit, range(5))
    dump('digits', D)
    return D
