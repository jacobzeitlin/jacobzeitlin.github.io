"""Nails and fingertips: plate, lunula, germinal and sterile matrix, nail folds, eponychium, hyponychium, pulp septa and the ligaments beside the distal phalanx."""

from finger import *

SKIN = load('skin')['skin']
IX = {1: 'index', 2: 'long', 3: 'ring', 4: 'small', 0: 'thumb'}
# everything in millimetres from the base of the distal phalanx along it:
# root = back edge of the nail and germinal matrix; edge = where the plate leaves the nail fold; free = its free edge past the tuft;
# lun = how much of the germinal matrix shows as the lunula; turn = direction the nail faces, in degrees from straight dorsal
SPEC = {
    0: dict(root=9.8, edge=15.2, free=2.6, lun=2.9, turn=1, t=0.48),
    1: dict(root=6.3, edge=11.0, free=2.2, lun=2.0, turn=-6, t=0.45),
    2: dict(root=4.8, edge=9.6, free=2.3, lun=2.0, turn=5, t=0.45),
    3: dict(root=4.6, edge=9.0, free=2.6, lun=1.7, turn=5, t=0.43),
    4: dict(root=4.4, edge=8.4, free=1.9, lun=1.1, turn=-8, t=0.40),
}
C = dict(
    plate=(236, 200, 186), moon=(247, 236, 228), rim=(246, 240, 226), germ=(186, 104, 150), lunula=(238, 214, 208), bed=(212, 96, 88),
    epo=(243, 219, 170), fold=(214, 156, 124), lat=(205, 143, 112), hypo=(228, 152, 88), septa=(228, 216, 184), lil=(159, 203, 185),
)
E = {}


def slab(A, B):
    """closed body between two grids of points (rows, cols, 3)"""
    r, c = A.shape[:2]
    i, j = np.meshgrid(np.arange(r - 1), np.arange(c - 1), indexing='ij')
    q = np.stack([i * c + j, (i + 1) * c + j, (i + 1) * c + j + 1, i * c + j + 1], -1).reshape(-1, 4)
    f = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    n = r * c
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    s = set(map(tuple, e.tolist()))
    b = np.array([x for x in e.tolist() if (x[1], x[0]) not in s])
    F_ = np.vstack([f, f[:, ::-1] + n, np.c_[b[:, 1], b[:, 0], b[:, 0] + n], np.c_[b[:, 1], b[:, 0] + n, b[:, 1] + n]])
    return orient(np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]), F_)


def part(id, col, *ms, layer='nail', colors=None):
    v, f = merge([m[:2] for m in ms])
    c = np.repeat(np.array(C[col], float)[None], len(v), 0) if colors is None else colors
    E[id] = dict(layer=layer, v=v, f=f, by='model', c=c)


class Tip:
    """the end of one finger: t along the distal phalanx from its base, l toward the thumb side, n dorsal"""

    def __init__(s, i, sv):
        s.i, s.S = i, SPEC[i]
        F_ = Finger(i, stop=1.3)
        b = F_.L[-1]
        c = b.v.mean(0)
        w = np.linalg.svd(b.v - c, full_matrices=False)[2][0]
        k = F_.k(F_.joint[-1] + 8)
        w *= np.sign(w @ F_.U[k])
        a = np.radians(s.S['turn'])
        n = -F_.Q[k] * np.cos(a) + F_.R[k] * np.sin(a)
        n = unit(n - (n @ w) * w)
        l = np.cross(w, n)
        l *= np.sign(l @ F_.R[k])
        s.w, s.n, s.l = w, n, l
        s.o = c + ((b.v - c) @ w).min() * w
        s.b, s.F = b, F_
        s.end = ((b.v - s.o) @ w).max()
        m = np.linalg.norm(sv - c, axis=1) < 26
        g = SKIN[1][m[SKIN[1]].all(1)]
        s.skin = trimesh.Trimesh(sv, g, process=False)
        s.bone = trimesh.Trimesh(b.v, b.f, process=False)

    def loc(s, v):
        d = np.asarray(v) - s.o
        return np.stack([d @ s.w, d @ s.l, d @ s.n], -1)

    def at(s, t, l, n):
        return s.o + np.asarray(t)[..., None] * s.w + np.asarray(l)[..., None] * s.l + np.asarray(n)[..., None] * s.n

    def top(s, m, t, l, side=1):
        """height of the outermost surface of a mesh over (t, l), from the dorsal (1) or palmar (-1) side; nan where there is none"""
        t, l = np.broadcast_arrays(np.asarray(t, float), np.asarray(l, float))
        o = s.at(t, l, np.full(t.shape, 25.0 * side)).reshape(-1, 3)
        p, i, _ = m.ray.intersects_location(o, np.repeat((-side * s.n)[None], len(o), 0))
        h = np.full(len(o), -99.0)
        np.maximum.at(h, i, side * ((p - s.o) @ s.n))
        return np.where(h > -90, side * h, np.nan).reshape(t.shape)


def build(i, sv):
    T = Tip(i, sv)
    S, n_ = T.S, IX[i]
    free = T.end + S['free']
    mid = (S['edge'] + T.end) / 2
    # half width of the plate, from the width of the finger at the middle of the nail
    q = T.loc(sv)
    q = q[(np.abs(q[:, 0] - mid) < 0.8) & (np.abs(q[:, 1]) < 11) & (np.abs(q[:, 2]) < 14)]
    c0 = (q[:, 1].max() + q[:, 1].min()) / 2
    W = 0.80 * np.ptp(q[:, 1]) / 2
    U = np.linspace(-1, 1, 17)
    edge = lambda u: S['edge'] + 0.34 * W * np.abs(u) ** 2.6  # cuticle line: farthest back in the middle
    root = lambda u: S['root'] + 0.16 * W * np.abs(u) ** 4
    lip = lambda u: free - 0.30 * W * np.abs(u) ** 2.2  # free edge
    moon = lambda u: np.maximum(edge(u) + 0.05, S['edge'] + S['lun'] * (1 - 1.55 * np.abs(u) ** 2.0))
    half = lambda t: W * (0.90 + 0.10 * ramp(t, S['root'], S['edge'] + 2))
    X = lambda u, t: c0 + u * half(t)
    # one smooth plate surface fitted to the skin of the nail bed: gently curved lengthwise, more across
    gt, gu = np.meshgrid(np.linspace(S['edge'] + 1.2, min(free - 1.2, T.end + 0.6), 14), np.linspace(-0.82, 0.82, 17), indexing='ij')
    h = T.top(T.skin, gt, X(gu, gt))
    ok = np.isfinite(h)
    B_ = lambda t, u: np.stack([np.ones_like(t), t - mid, -((t - mid) ** 2), -(u**2), -(u**2) * (t - mid), -(u**4)], -1)
    from scipy.optimize import lsq_linear

    y = h[ok] + 0.10
    co = lsq_linear(np.vstack([B_(gt, gu)[ok], [[0, 0, 40, 0, 0, 0]]]), np.r_[y, 0.0], (np.array([-99, -0.6, 0.0, 0.3, -0.1, 0.0]), np.array([99, 0.25, 0.02, 9, 0.2, 9]))).x
    P_ = lambda t, u: B_(np.asarray(t, float), np.asarray(u, float)) @ co
    # over the bone: the matrix is about 1 mm thick at the root and the bed thickens to 2 or 3 mm at the free edge
    bt = np.linspace(S['root'], T.end - 1, 12)
    hb = T.top(T.bone, bt, c0 + 0 * bt)
    print(f"{n_:6s} plate {2 * W:.1f} wide, {free - S['edge']:.1f} long, root {S['edge'] - S['root']:.1f}; residual {np.std(h[ok] + 0.1 - P_(gt, gu)[ok]):.2f}; plate above bone", np.round(P_(bt, 0 * bt) - S['t'] - hb, 1))
    sh = lambda t, u: T.top(T.skin, t, X(u, t))

    def plate(t, u):
        """top of the plate; the root dips toward the bone and stays under the skin of the fold"""
        z = P_(t, u)
        back = ramp(S['edge'] + 0.6 - t, 0, S['edge'] - S['root'] + 0.6)
        zb = np.fmax(T.top(T.bone, t, X(u, t)) + 1.15 + S['t'], z - 1.1)
        zs = np.nan_to_num(sh(t, u), nan=99.0) - 0.75 + 0.6  # the skin of the fold may rise by 0.6 mm
        z = z + (np.minimum(zb, z) - z) * back * 0.8
        z = np.where(t < edge(u), np.minimum(z, zs + 0.75 * ramp(t, edge(u) - 1.6, edge(u))), z)
        return z

    def grid(a, b, m, us=U):
        r = np.linspace(0, 1, m)[:, None]
        t = a(us) + r * (b(us) - a(us))
        return t, np.broadcast_to(us, t.shape)

    # plate
    t, u = grid(root, lip, 28)
    z = plate(t, u)
    z = np.stack([gsmooth(z[:, j], 1.0) for j in range(z.shape[1])], 1)
    th = S['t'] * (0.35 + 0.65 * ramp(t, root(u), root(u) + 2.0)) * (1 - 0.5 * np.abs(u) ** 6)
    f_plate = (t, u, z, th)
    A, B = T.at(t, X(u, t), z), T.at(t, X(u, t), z - th)
    col = np.array(C['plate'], float) + (np.array(C['moon'], float) - np.array(C['plate'], float)) * (1 - ramp(t, moon(u) - 0.35, moon(u) + 0.35))[..., None]
    col = col + (np.array(C['rim'], float) - col) * ramp(t, lip(u) - 1.7, lip(u) - 1.1)[..., None]
    part(f'nail_plate_{n_}', 'plate', slab(A, B), colors=np.vstack([col.reshape(-1, 3)] * 2))
    from scipy.interpolate import RegularGridInterpolator

    rr = (np.linspace(0, 1, 28), U)
    zi, ti = RegularGridInterpolator(rr, z), RegularGridInterpolator(rr, th)

    def under(t, u):
        """underside of the plate"""
        r = np.clip((t - root(u)) / (lip(u) - root(u)), 0, 1)
        p = np.stack([r, np.clip(u, -1, 1)], -1)
        return zi(p) - ti(p)

    def bed(a, b, m, lo, hi, us):
        """tissue between the plate and the bone from line a to line b; thickness between lo and hi"""
        t, u = grid(a, b, m, us)
        up = under(t, u) - 0.03
        dn = T.top(T.bone, t, X(u, t)) + 0.12
        want = lo + (hi - lo) * ramp(t, S['root'], T.end)
        dn = np.where(np.isfinite(dn), np.clip(dn, up - want, up - 0.35), up - want)
        dn = dn + (up - 0.3 - dn) * np.abs(u) ** 5 * 0.75
        dn = np.stack([gsmooth(dn[:, j], 0.8) for j in range(dn.shape[1])], 1)
        return slab(T.at(t, X(u, t), up), T.at(t, X(u, t), np.minimum(dn, up - 0.12)))

    V = np.linspace(-0.93, 0.93, 17)
    part(f'nail_germ_{n_}', 'germ', bed(lambda u: root(u) - 0.35, lambda u: edge(u) - 0.02, 9, 1.05, 1.6, V))
    part(f'nail_lunula_{n_}', 'lunula', bed(lambda u: edge(u) + 0.02, lambda u: moon(u) - 0.02, 7, 1.1, 1.7, V * 0.99))
    part(f'nail_bed_{n_}', 'bed', bed(moon, lambda u: np.maximum(lip(u) - 2.0, moon(u) + 0.5), 16, 1.2, 2.7, V))
    # hyponychium: the skin sealed to the underside of the free edge
    a, b = (lambda u: np.maximum(lip(u) - 1.97, moon(u) + 0.53)), (lambda u: lip(u) - 0.35)
    t, u = grid(a, b, 6, V)
    up = under(t, u) - 0.03
    r = np.linspace(0, 1, 6)[:, None]
    dn = up - (2.4 - 1.3 * r) * (1 - 0.7 * np.abs(u) ** 4)
    part(f'nail_hypo_{n_}', 'hypo', slab(T.at(t, X(u, t), up), T.at(t + 0.25 * r, X(u, t), dn)))
    # proximal nail fold: a wedge of skin over the root
    t, u = grid(lambda u: root(u) - 2.2, lambda u: edge(u) - 0.75, 11)
    s = np.nan_to_num(sh(t, u), nan=0.0)
    r = np.linspace(0, 1, 11)[:, None]
    p = np.stack([np.clip((t - root(u)) / (lip(u) - root(u)), 0, 1), u], -1)
    z0 = zi(p) + 0.04
    up = np.maximum(s, z0 + 0.7 * ramp(edge(u) - t, 0.3, 1.8) * ramp(t, root(u) - 1.6, root(u))) - 0.06
    up = np.maximum(up, z0 + 0.12 * (t >= root(u)))
    dn = np.where(t < root(u), up - np.maximum(0.25, (up - z0) * np.clip(1 - (root(u) - t) / 2.2, 0, 1) ** 0.7), z0)
    part(f'nail_fold_{n_}', 'fold', slab(T.at(t, X(u, t), up), T.at(t, X(u, t), np.minimum(dn, up - 0.1))))
    # eponychium and cuticle: the thin edge of the fold, sealed to the plate
    t, u = grid(lambda u: edge(u) - 0.73, lambda u: edge(u) + 0.75, 7)
    p = np.stack([np.clip((t - root(u)) / (lip(u) - root(u)), 0, 1), u], -1)
    z0 = zi(p)
    s = np.nan_to_num(sh(t, u), nan=0.0)
    r = np.linspace(0, 1, 7)[:, None]
    up = z0 + 0.05 + np.maximum(np.maximum(s, z0 + 0.3) + 0.12 - z0, 0.2) * (1 - r**1.6)
    part(f'nail_epo_{n_}', 'epo', slab(T.at(t, X(u, t), up), T.at(t, X(u, t), z0 + 0.01)))
    # lateral nail folds: a roll of skin over each side of the plate
    M = []
    for sg in (1, -1):
        t = np.linspace(edge(1.0) - 1.6, lip(1.0) - 0.2, 14)
        x = X(sg * 1.05, t)
        zp = zi(np.stack([np.clip((t - root(1.0)) / (lip(1.0) - root(1.0)), 0, 1), np.full(14, sg * 1.0)], -1))
        k = np.linspace(0, 1, 14)
        w_ = 0.22 + 0.78 * np.sin(np.pi * np.clip(k * 1.02, 0, 1)) ** 0.55
        c = T.at(t, x + sg * 0.28, zp - 0.42)
        nn = T.n * 0.72 + sg * T.l * 0.69
        M.append(sweep(gsmooth(c, 1.0), nn, 1.05 * w_, 0.62 * w_, 12, power=2.0))
    part(f'nail_lat_{n_}', 'lat', *M)
    # lateral interosseous ligaments: from the side of the base of the phalanx to the spine of its tuft, bridging the waist of the bone
    M = []
    bl = T.loc(T.b.v)
    for sg in (1, -1):
        g = lambda a, b: bl[(bl[:, 0] > a) & (bl[:, 0] < b)][(sg * bl[(bl[:, 0] > a) & (bl[:, 0] < b)][:, 1]).argmax()]
        p, q = g(1.0, 4.5), g(T.end - 3.6, T.end - 0.6)
        x = np.linspace(0, 1, 12)[:, None]
        c = p + (q - p) * x + np.array([0, sg * 0.25, 0]) + np.array([0, sg * 0.25, 0]) * np.sin(np.pi * x)
        M.append(sweep(T.at(c[:, 0], c[:, 1], c[:, 2]), sg * T.l, 0.5, 0.2, 8))
    part(f'lil_{n_}', 'lil', *M, layer='ligament')
    # pulp septa: strands from the palmar side of the phalanx to the skin, dividing the pulp fat into small compartments
    M = []
    rng = np.random.default_rng(i + 3)
    ts = np.arange(3.5 if i else 5.0, T.end + 0.5, 2.1)
    for a, t0 in enumerate(ts):
        for j, l0 in enumerate(np.linspace(-0.72, 0.72, 5) + (0.09 if a % 2 else -0.09)):
            hb = T.top(T.bone, t0, c0 * 0 + l0 * 2.2, -1)
            if not np.isfinite(hb):
                continue
            l1, t1 = c0 + l0 * W * 1.2 + rng.normal(0, 0.25), t0 + 1.6 * (t0 / T.end) ** 2 + rng.normal(0, 0.35)
            hs = T.top(T.skin, t1, l1, -1)
            if not np.isfinite(hs) or hs > hb - 1.5:
                continue
            p, q = T.at(t0, l0 * 2.2, hb + 0.15), T.at(t1, l1, hs + 0.45)
            x = np.linspace(0, 1, 7)[:, None]
            c = p + (q - p) * x + np.sin(np.pi * x) * (rng.normal(0, 0.25) * T.w + rng.normal(0, 0.25) * T.l)
            M.append(sweep(c, T.w, np.linspace(0.42, 0.30, 7), 0.11, 6, (0, 0), power=2.2))
    part(f'septa_{n_}', 'septa', *M, layer='ligament')
    return T, dict(edge=edge, lip=lip, X=X, zi=zi, root=root, W=W, c0=c0)


def settle_skin(sv, T, G):
    """keep the skin under the exposed plate, so that it never shows through"""
    q = T.loc(sv)
    t, l, z = q.T
    m = (np.abs(t - T.end / 2) < T.end) & (np.abs(l - G['c0']) < G['W'] * 1.02) & (z > -1)
    m &= np.linalg.norm(sv - T.b.v.mean(0), axis=1) < 24
    j = np.where(m)[0]
    u = np.clip((l[j] - G['c0']) / G['W'], -1, 1)
    r = (t[j] - G['root'](u)) / (G['lip'](u) - G['root'](u))
    k = (t[j] > G['edge'](u) - 0.2) & (r < 1)
    j, u, r = j[k], u[k], r[k]
    goal = G['zi'](np.stack([np.clip(r, 0, 1), u], -1)) - T.S['t'] - 0.1
    over = np.clip(z[j] - goal, 0, 3) * (1 - np.abs(u) ** 8)
    out = sv.copy()
    out[j] -= over[:, None] * T.n
    # and thick enough over the root
    j = np.where(m & (np.abs(l - G['c0']) < G['W'] * 0.98))[0]
    u = np.clip((l[j] - G['c0']) / G['W'], -1, 1)
    e, r0 = G['edge'](u), G['root'](u)
    r = np.clip((t[j] - r0) / (G['lip'](u) - r0), 0, 1)
    rise = np.clip(G['zi'](np.stack([r, u], -1)) + 0.7 * ramp(e - t[j], 0.3, 1.8) - z[j], 0, 1.2) * ramp(t[j], r0 - 1.6, r0) * (t[j] < e) * (z[j] > 0)
    out[j] += rise[:, None] * T.n
    print('   skin raised over the root by up to %.2f mm' % (rise.max() if len(rise) else 0))
    print('   skin lowered under the plate by up to %.2f mm' % (over.max() if len(over) else 0))
    return out


if __name__ == '__main__':
    sv = SKIN[0].copy()
    for i in range(5):
        T, G = build(i, SKIN[0])
        sv = settle_skin(sv, T, G)
    dump('nails', E)
    dump('skin_n', (sv, SKIN[1]))
    print(len(E), sum(len(o['f']) for o in E.values()), {k: len(o['f']) for k, o in E.items() if 'index' in k})
