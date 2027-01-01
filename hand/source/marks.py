"""Surface landmarks drawn on the skin: creases, reference lines and points that can be felt."""

from around import *

SV = load('skin_n')
S_ = Surf(*SV, 0.3)
M_ = trimesh.Trimesh(*SV, process=False)
B = bones()
NVN, NVT = load('nerves')
ART = load('arteries')[1]
C = dict(crease=(112, 52, 36), line=(24, 92, 168), point=(18, 128, 118), area=(120, 176, 90))
E = {}


def part(id, col, *ms):
    v, f = merge(list(ms))
    E[id] = dict(layer='landmark', v=v, f=f, by='model', c=np.repeat(np.array(C[col], float)[None], len(v), 0))


def palm(x, y, side=1):
    """point of the skin seen from the palm (or the back) at (x, y)"""
    l = M_.ray.intersects_location([[x, y, 150.0 * side]], [[0, 0, -1.0 * side]])[0]
    return l[l[:, 2].argmax() if side > 0 else l[:, 2].argmin()] if len(l) else None


def onskin(X):
    """nearest points of the skin and their normals, smoothed along the path"""
    d, k = S_.q(X)
    n = unit(gsmooth(S_.n[k], 1.5))
    p = X - d[:, None] * n
    return p, n


def ribbon(X, w=0.42, h=0.16, dash=None, taper=True):
    """raised line along the skin; dash = (mark, gap) in mm"""
    X = np.asarray(X, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    out = []
    cuts = [(0, L[-1])]
    if dash:
        n = max(1, round((L[-1] + dash[1]) / sum(dash)))
        u = (L[-1] + dash[1]) / n
        cuts = [(j * u, j * u + u - dash[1]) for j in range(n)]
    for a, b in cuts:
        s = np.linspace(a, b, max(4, int((b - a) / 1.1) + 1))
        P_ = np.stack([np.interp(s, L, X[:, j]) for j in range(3)], 1)
        p, n = onskin(P_)
        q = np.linspace(0, 1, len(s))
        wd = w * (0.35 + 0.65 * np.sin(np.pi * np.clip(q, 0.0, 1)) ** 0.5) if taper and not dash else w
        out.append(sweep(p + n * 0.09, n, wd, h, 8, (1, 1), power=2.0))
    return out


def ring(i, x, slope=0.0, span=82, bow=0.0, n=33):
    """crease across the palmar side of finger i at station x: slope = mm farther along on the thumb side, bow = middle farther along"""
    a = np.linspace(-span, span, n)
    pts, far = [], []
    for q in a:
        s = x + slope * np.sin(np.radians(q)) + bow * np.cos(np.radians(q))
        far.append(deep(i, s, q))
        pts.append(polar(i, s, q, far[-1]))
    far = np.array(far)
    lim = 1.22 * np.median(far[np.abs(a) < 35])  # stop where the finger joins its neighbor or the palm
    lo = hi = n // 2
    while lo > 0 and far[lo - 1] < lim and abs(far[lo - 1] - far[lo]) < 1.2:
        lo -= 1
    while hi < n - 1 and far[hi + 1] < lim and abs(far[hi + 1] - far[hi]) < 1.2:
        hi += 1
    return gsmooth(np.array(pts[lo : hi + 1]), 1.0)


def drape(way, n=70, side=1):
    """smooth curve through points given in the plane of the palm, laid on the skin"""
    w = np.array([p[:2] for p in way], float)
    c = spline(np.c_[w, np.zeros(len(w))], n)[:, :2]
    p = [palm(x, y, side) for x, y in c]
    return np.array([q for q in p if q is not None])


def disc(p, r=2.1, n=None):
    """round marker on the skin nearest to p"""
    d, k = S_.q(np.array([p], float))
    n = S_.n[S_.t.query_ball_point(S_.p[k[0]], 2.5)].mean(0)
    n /= np.linalg.norm(n)
    a = unit(np.cross(n, [0.3, 1, 0.2]))
    b = np.cross(n, a)
    rows = []
    for q in (0.02, 0.5, 0.85, 1.0):
        t = np.linspace(0, 2 * np.pi, 25)
        X = S_.p[k[0]] + r * q * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b)
        dd, kk = S_.q(X)
        rows.append(X - dd[:, None] * S_.n[kk] + n * (0.42 if q < 0.9 else 0.05))
    G = np.array(rows)
    v = np.vstack([G.reshape(-1, 3), S_.p[k[0]] - n * 0.3])
    f = []
    for i in range(3):
        for j in range(24):
            f += [[i * 25 + j, (i + 1) * 25 + j, (i + 1) * 25 + j + 1], [i * 25 + j, (i + 1) * 25 + j + 1, i * 25 + j + 1]]
    f += [[3 * 25 + j + 1, 3 * 25 + j, len(v) - 1] for j in range(24)]
    f = np.array(f)
    u, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True)
    f = inv.ravel()[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return orient(u, f)


# ---------- finger creases (Bugbee 1993): distal 7.5 mm and middle 2.5 mm proximal to their joints, proximal 14 to 20 mm past the knuckle
for i in range(1, 5):
    m, p, d = joints(i)
    n = IX[i]
    part(f'cr_dist_{n}', 'crease', *ribbon(ring(i, d - 7.5, span=78)))
    part(f'cr_mid_{n}', 'crease', *ribbon(ring(i, p - 5.4, span=80, bow=0.3)), *ribbon(ring(i, p - 3.2, span=66, bow=-0.2), 0.3))
    q = {1: 18.5, 2: 19.0, 3: 18.0, 4: 15.5}[i]
    part(f'cr_prox_{n}', 'crease', *ribbon(ring(i, m + q, slope={1: -1.5, 4: 1.5}.get(i, 0), span=74)))
m, p, _ = joints(0)
# thumb: one at the interphalangeal joint, one at the metacarpophalangeal joint and a fainter one over the middle of the proximal phalanx (Gnanasekaran 2018)
part('cr_dist_thumb', 'crease', *ribbon(ring(0, p - 2.0, span=80)))
part('cr_prox_thumb', 'crease', *ribbon(ring(0, m - 1.6, slope=-2.5, span=76)), *ribbon(ring(0, m + 15.5, slope=-1.5, span=60), 0.3))

# ---------- palm creases, by their distance from the metacarpophalangeal joints (Bugbee 1993)
J = lambda i, x, r=0.0: fp(i, joints(i)[0] + x, r, 8.0)
edge = lambda y, s: (lambda v: v[(v[:, 0] * s).argmax()])((lambda q: q[(np.abs(q[:, 1] - y) < 1.0) & (q[:, 0] < 22)])(S_.p))
u0 = edge(J(4, -8.5)[1] - 1, -1)
dpc = [u0 + [1.2, 0, 0], J(4, -9.5, -3), J(3, -10.0), J(2, -8.6, -1), J(2, -2.0, 7.0), (J(1, 9, -9) + J(2, 9, 9)) / 2]
part('cr_dpc', 'crease', *ribbon(drape(dpc), 0.5, 0.17))
r0 = J(1, -6.5, 11.5)
ppc = [r0, J(1, -9.1), J(2, -14.5), J(3, -19.5), J(4, -24.5, 3)]
part('cr_ppc', 'crease', *ribbon(drape(ppc), 0.5, 0.17))
ten = [r0 + [0.6, -0.8, 0], J(1, -11.5, 3), (0.5, 9.0), (-8.0, -8.0), (-11.5, -26.0), (-11.8, -42.0), (-9.5, -55.5)]
part('cr_thenar', 'crease', *ribbon(drape(ten, 90), 0.55, 0.18))

# ---------- wrist creases: the distal one crosses the scaphoid tubercle and the proximal edge of the pisiform
def across(y, dip, xs, w):
    """curve across the front of the wrist"""
    e0, e1 = xs
    x = np.linspace(e0, e1, 9)
    t = (x - (e0 + e1) / 2) / ((e1 - e0) / 2)
    return ribbon(drape(np.c_[x, y - dip * (1 - t**2)], 60), w, 0.17)


sk = lambda y: (S_.p[np.abs(S_.p[:, 1] - y) < 1][:, 0].min() + 2.0, S_.p[np.abs(S_.p[:, 1] - y) < 1][:, 0].max() - 2.5)
part('cr_wrist_dist', 'crease', *across(-56.0, 1.6, sk(-57), 0.55))
part('cr_wrist_prox', 'crease', *across(-66.0, 1.2, sk(-67), 0.45))

# ---------- reference lines
v = B['Hamate bone'][0]
hook = v[v[:, 2].argmax()]
g = np.stack(np.meshgrid(np.arange(10, 60, 0.6), np.arange(-15, 45, 0.6), indexing='ij'), -1)
H = M_.ray.intersects_any(np.c_[g.reshape(-1, 2), np.full(g[..., 0].size, 90.0)], np.tile([0, 0, -1.0], (g[..., 0].size, 1))).reshape(g.shape[:2])
web = next(g[k, j] for j in range(g.shape[1]) for k in np.where(~H[:, j])[0] if H[:k, j].any() and H[k:, j].any())
print('first web apex', web.round(1), 'hook of hamate', hook.round(1))
way = np.linspace(web - [0.8, 0.8], hook[:2], 60)
kap = np.array([palm(*q) for q in way])
part('ln_kaplan', 'line', *ribbon(kap, 0.55, 0.2, (4.2, 1.8)))
AX = {}
for i, n, sd in ((2, 'long', 7.6), (3, 'ring', -7.6)):  # the radial border of the long finger and the ulnar border of the ring finger, carried down the palm
    a, b = J(i, 16, sd)[:2], J(i, 2, sd)[:2]
    d_ = (b - a) / np.linalg.norm(b - a)
    L_ = (a[1] + 54.0) / -d_[1]
    AX[i] = (a, d_)
    part(f'ln_{n}', 'line', *ribbon(np.array([q for q in (palm(*(a + d_ * s)) for s in np.linspace(0, L_, 60)) if q is not None]), 0.45, 0.18, (3.0, 2.0)))


def cross(i):
    a, d_ = AX[i]
    w = hook[:2] - web
    s = np.linalg.solve(np.c_[d_, -w], web - a)
    return a + d_ * s[0]


for i, k in ((2, 'n_rmb'), (3, 'n_ulnar_deep')):
    X = np.vstack([x for x, r in NVT[k]])
    c = cross(i)
    print('hook of the hamate is %.1f mm from the crossing' % np.linalg.norm(hook[:2] - c))
    off = hook[:2] - AX[i][0]
    print('and %.1f mm from the line itself' % abs(off[0] * AX[i][1][1] - off[1] * AX[i][1][0]))
    print('Kaplan line crosses the', IX[i], 'line at', c.round(1), k, 'comes within %.1f mm; starts %.1f mm away' % (np.linalg.norm(X[:, :2] - c, axis=1).min(), np.linalg.norm(X[0, :2] - c)))
for k in ('a_spa', 'a_dpa'):
    X = np.vstack([x for x, r in ART[k]])
    t = X[X[:, 1].argmax()]
    w = (hook[:2] - web) / np.linalg.norm(hook[:2] - web)
    print(k, 'top of the arch lies %.1f mm distal to the Kaplan line' % abs((t[:2] - web) @ [-w[1], w[0]]), t.round(1))

# ---------- points that can be felt
c_ = lambda k: B[k][0]
tip = lambda k, ax, s, m=None: (lambda v: v[(s * v[:, ax]).argmax()])(c_(k) if m is None else c_(k)[m(c_(k))])
part('pt_pisiform', 'point', disc(tip('Pisiform bone', 2, 1) + [0, 0, 8]))
part('pt_hook', 'point', disc(palm(*hook[:2])))
s = tip('Scaphoid bone', 2, 1)
part('pt_scaphoid', 'point', disc(palm(*s[:2])))
t = tip('Trapezium bone', 2, 1, lambda v: v[:, 0] < 8)
part('pt_trapezium', 'point', disc(palm(*t[:2])))
r = tip('Radius', 1, 1)
part('pt_radstyl', 'point', disc(r + [12, 0, 0]))
u = tip('Ulna', 1, 1)
part('pt_ulnstyl', 'point', disc(u + [-6, 0, -8]))
l = tip('Radius', 2, -1, lambda v: (v[:, 1] > -82) & (np.abs(v[:, 0] + 6) < 6))
part('pt_lister', 'point', disc(palm(*l[:2], -1)))
print('scaphoid', s.round(1), 'trapezium', t.round(1), 'radial styloid', r.round(1), 'ulnar styloid', u.round(1), 'Lister', l.round(1))

# ---------- anatomic snuffbox: the hollow between the long extensor and the short extensor and long abductor of the thumb
def track(k, lo, hi, n=14):
    v = P[k]['v']
    ax = unit(np.array([0.62, 0.78, 0.0]))
    t = v @ ax
    return np.array([v[np.abs(t - a) < 1.6].mean(0) for a in np.linspace(lo, hi, n)])


ax = unit(np.array([0.62, 0.78, 0.0]))
lo, hi = r @ ax + 0.5, tip('First metacarpal bone', 1, -1) @ ax + 9.0
A_, B_ = gsmooth(track('epl', lo, hi), 2.0), gsmooth(track('epb', lo, hi), 2.0)
G = np.array([[(a + b) / 2 + (b - a) * w * 0.39 * (0.25 + 0.75 * np.sin(np.pi * q) ** 0.6) for w in np.linspace(-1, 1, 9)] for q, a, b in zip(np.linspace(0, 1, len(A_)), A_, B_)])
o = np.array([-6.0, -58, -12])
X = G.reshape(-1, 3)
dirs = unit(gsmooth(unit(X - o).reshape(G.shape), 2)).reshape(-1, 3)
loc, idx, _ = M_.ray.intersects_location(X, dirs)
Y = X.copy()
best = np.full(len(X), np.inf)
for q, j in zip(loc, idx):
    e = np.linalg.norm(q - X[j])
    if e < best[j]:
        best[j], Y[j] = e, q
Y = Y + dirs * 0.12
print('snuffbox: skin', best[np.isfinite(best)].min().round(1), 'to', best[np.isfinite(best)].max().round(1), 'mm over the hollow; missed', np.isinf(best).sum())
part('ar_snuffbox', 'area', sheet(Y.reshape(G.shape), 0.3, 0.8))

if __name__ == '__main__':
    dump('marks', E)
    print(len(E), sum(len(o['f']) for o in E.values()), {k: len(o['f']) for k, o in E.items()})
