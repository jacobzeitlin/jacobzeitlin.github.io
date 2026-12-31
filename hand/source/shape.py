"""Modelling tools: bone frames, swept bands, sheets, taut bands over obstacles, offset sheaths."""

from base import *
import trimesh

FN = ['thumb', 'index', 'long', 'ring', 'small']
unit = lambda a: np.asarray(a, float) / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def resample(P, n):
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, P[:, k]) for k in range(P.shape[1])], 1)


def spline(P, n):
    from scipy.interpolate import PchipInterpolator, CubicSpline

    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** 0.5)]
    return resample(CubicSpline(d, P, bc_type='natural')(np.linspace(0, d[-1], n * 6)), n)


def gsmooth(a, s):
    from scipy.ndimage import gaussian_filter1d

    return gaussian_filter1d(np.asarray(a, float), s, axis=0, mode='nearest')


def sweep(P, N, hw, ht, m=14, ends=(1, 1), power=2.4):
    """band along P: half-width hw across, half-thickness ht along N; rounded ends"""
    P = np.asarray(P, float)
    k = len(P)
    T = unit(np.gradient(P, axis=0))
    N = np.asarray(N, float)
    N = np.broadcast_to(N, P.shape)
    N = unit(N - (N * T).sum(1, keepdims=True) * T)
    S = np.cross(T, N)
    hw, ht = np.broadcast_to(hw, k).astype(float).copy(), np.broadcast_to(ht, k).astype(float).copy()
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    c, s = np.sign(c) * np.abs(c) ** (2 / power), np.sign(s) * np.abs(s) ** (2 / power)
    rings = []
    add = []
    for e, i in ((ends[0], 0), (ends[1], -1)):
        r = []
        if e:
            for q in (0.98, 0.85, 0.55):
                r.append((P[i] + (-1 if i == 0 else 1) * T[i] * ht[i] * 1.2 * q, hw[i] * (1 - q**3 * 0.5), ht[i] * np.sqrt(1 - q * q) + 0.02, N[i], S[i]))
        add.append(r)
    seq = add[0] + [(P[i], hw[i], ht[i], N[i], S[i]) for i in range(k)] + add[1][::-1]
    V = np.vstack([p + np.outer(c * w, sn) + np.outer(s * h, n) for p, w, h, n, sn in seq])
    r = len(seq)
    j = np.arange(m)
    jn = np.roll(j, -1)
    F_ = []
    for i in range(r - 1):
        a0, b0 = i * m, (i + 1) * m
        F_ += [np.c_[a0 + j, b0 + j, b0 + jn], np.c_[a0 + j, b0 + jn, a0 + jn]]
    n = len(V)
    V = np.vstack([V, seq[0][0][None], seq[-1][0][None]])
    F_ += [np.c_[np.full(m, n), j, jn], np.c_[np.full(m, n + 1), (r - 1) * m + jn, (r - 1) * m + j]]
    return orient(V, np.vstack(F_))


def sheet(G, t=0.6, edge=1.2, mask=None, up=None):
    """closed slab around a grid of points (rows, cols, 3); thinner toward its free edges"""
    G = np.asarray(G, float)
    r, c = G.shape[:2]
    du = np.gradient(G, axis=0)
    dv = np.gradient(G, axis=1)
    N = unit(np.cross(du, dv))
    if up is not None and (N * up).sum() < 0:
        N = -N
    ij = lambda a, b: a * c + b
    q = np.array([[ij(i, j), ij(i + 1, j), ij(i + 1, j + 1), ij(i, j + 1)] for i in range(r - 1) for j in range(c - 1) if mask is None or mask[i, j]])
    f = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    th = np.full((r, c), t, float) if np.isscalar(t) else np.asarray(t, float)
    if edge:  # taper within `edge` mm of the rim
        P = G.reshape(-1, 3)
        b = np.unique(rim(f))
        d = cKDTree(P[b]).query(P)[0].reshape(r, c)
        th = th * (0.35 + 0.65 * np.sqrt(np.clip(d / edge, 0, 1)))
    A = (G + N * th[..., None] / 2).reshape(-1, 3)
    B = (G - N * th[..., None] / 2).reshape(-1, 3)
    n = len(A)
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    st = set(map(tuple, e.tolist()))
    b = np.array([x for x in e.tolist() if (x[1], x[0]) not in st])
    F_ = np.vstack([f, f[:, ::-1] + n, np.c_[b[:, 1], b[:, 0], b[:, 0] + n], np.c_[b[:, 1], b[:, 0] + n, b[:, 1] + n]])
    return orient(*compact(np.vstack([A, B]), F_))


class Obst:
    """union of obstacles: nearest signed distance and outward normal"""

    def __init__(s, meshes):
        s.S = [m if isinstance(m, Surf) else Surf(*m) for m in meshes]

    def q(s, x):
        d = np.full(len(x), 99.0)
        n = np.zeros_like(x)
        for S in s.S:
            lo, hi = S.v.min(0) - 6, S.v.max(0) + 6
            m = ((x > lo) & (x < hi)).all(1)
            if m.any():
                a, i = S.q(x[m])
                j = np.where(m)[0]
                b = a < d[j]
                d[j[b]] = a[b]
                n[j[b]] = S.n[i[b]]
        return d, n


def taut(A, B, ob, gap=0.4, rows=None, it=160, pull=0.0, via=None, wide=0.25):
    """grid of points from edge A to edge B (c,3 each): shortest path that stays `gap` outside the obstacles"""
    A, B = np.asarray(A, float), np.asarray(B, float)
    L = np.linalg.norm(A.mean(0) - B.mean(0))
    rows = rows or int(np.clip(L / 1.0, 6, 40))
    t = np.linspace(0, 1, rows)[:, None, None]
    if via is None:
        G = A[None] * (1 - t) + B[None] * t
    else:
        C = np.asarray(via, float)
        C = C if C.ndim == 3 else C[None]
        K = np.concatenate([A[None], C, B[None]])
        G = np.stack([spline(K[:, j], rows) for j in range(A.shape[0])], 1)
    r, c = G.shape[:2]
    for k in range(it):
        a = G[1:-1]
        G[1:-1] = a + 0.5 * ((G[:-2] + G[2:]) / 2 - a)
        if c > 2 and wide:
            a = G[1:-1, 1:-1]
            G[1:-1, 1:-1] = a + wide * ((G[1:-1, :-2] + G[1:-1, 2:]) / 2 - a)
        if ob is not None:
            X = G[1:-1].reshape(-1, 3)
            d, n = ob.q(X)
            m = np.clip(gap - d, 0, 1.5)
            G[1:-1] = (X + n * m[:, None]).reshape(r - 2, c, 3)
    return G


def line(p, q, n):
    t = np.linspace(0, 1, n)[:, None]
    return np.asarray(p, float) * (1 - t) + np.asarray(q, float) * t


class Long:
    """frame of a long bone: t runs 0 (base) to 1 (head); angle 0 palmar, +90 radial, 180 dorsal"""

    def __init__(s, v, f, palm, radial):
        s.v, s.f = v, f
        s.m = trimesh.Trimesh(v, f, process=False)
        c = v.mean(0)
        u = np.linalg.svd(v - c, full_matrices=False)[2][0]
        for _ in range(3):  # axis through section centres
            h = (v - c) @ u
            lo, hi = h.min(), h.max()
            z = np.linspace(lo + 0.12 * (hi - lo), hi - 0.12 * (hi - lo), 14)
            C = np.array([s._mid(v[np.abs(h - q) < 2.2]) for q in z])
            u = np.linalg.svd(C - C.mean(0), full_matrices=False)[2][0]
            if u[1] < 0:
                u = -u
        s.u = u
        s.o = C.mean(0)
        h = (v - s.o) @ u
        s.lo, s.hi = h.min(), h.max()
        s.len = s.hi - s.lo
        s.z = z - (s.o - c) @ u
        s.C = gsmooth(C, 1.0)
        p = np.asarray(palm(s) if callable(palm) else palm, float)
        p = unit(p - p @ u * u)
        s.p = p
        r = np.cross(u, p)
        s.r = r if r @ radial > 0 else -r

    @staticmethod
    def _mid(a):
        return (a.max(0) + a.min(0)) / 2 if len(a) else np.zeros(3)

    def c(s, t):
        h = s.lo + t * s.len
        return (
            np.array([np.interp(h, (s.C - s.o) @ s.u, s.C[:, k]) for k in range(3)])
            if (s.C - s.o).dot(s.u).min() < h < (s.C - s.o).dot(s.u).max()
            else s._ext(h)
        )

    def _ext(s, h):
        q = (s.C - s.o) @ s.u
        i = 0 if h < q.min() else -1
        return s.C[i] + (h - q[i]) * s.u

    def dir(s, a):
        a = np.radians(a)
        return np.cos(a) * s.p + np.sin(a) * s.r

    def pt(s, t, a, lift=0.0, axial=0.0):
        """surface point at fraction t, angle a"""
        o = s.c(t)
        d = unit(s.dir(a) + axial * s.u)
        loc = s.m.ray.intersects_location([o], [d])[0]
        if len(loc) == 0:
            i = np.argmin(np.linalg.norm(s.v - o - d * 5, axis=1))
            return s.v[i] + d * lift
        return loc[np.argmax((loc - o) @ d)] + d * lift


_fr = None


def frames(R=None):
    """Long frames for every metacarpal and phalanx: fr[finger][0..3] = MC, P1, P2 (None for the thumb), P3"""
    global _fr
    if _fr:
        return _fr
    B = bones()
    R = R or load('raw_extrinsic')
    fd = R['fdp']
    fp = R['fpl']
    out = []
    for i in range(5):
        ks = [
            f'{ORD[i].title()} metacarpal bone',
            f'Proximal phalanx of {ORD[i]} finger of hand',
            f'Middle phalanx of {ORD[i]} finger of hand',
            f'Distal phalanx of {ORD[i]} finger of hand',
        ]
        fr = []
        if i:
            own = fd[2 + 1][:, i - 1]
            oth = np.delete(fd[3], i - 1, 1).min(1)
            T = fd[0][own < oth]
        else:
            T = fp[0]
        for j, k in enumerate(ks):
            if k not in B:
                fr.append(None)
                continue
            v, f = B[k]

            def palm(s, T=T, j=j):
                h = (T - s.o) @ s.u
                m = np.abs(h) < s.len * (0.4 if j < 3 else 0.5)
                q = T[m]
                q = q[np.linalg.norm(q - s.o, axis=1) < 30]
                return q.mean(0) - np.mean([s.c(((x - s.o) @ s.u - s.lo) / s.len) for x in q[::25]], 0) if len(q) > 5 else fr[-1].p

            rad = np.array([1.0, 0, 0]) if i else np.array([0.5, -0.3, 0.7])  # the thumb is turned: its radial side faces forward
            fr.append(Long(v, f, palm, rad))
        fr[0] = Long(*B[ks[0]], fr[1].p, fr[1].r)  # flexors converge at the wrist, so the metacarpal borrows the phalanx's palmar direction
        out.append(fr)
    _fr = out
    return out
