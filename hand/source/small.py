"""Joint capsules, the skin ligaments of the fingers (Cleland, Grayson), vincula, checkrein ligaments and other small or variable ligaments."""

from around import *
from hoods import off_bone
from o3 import o3

restore('nerves', 'arteries')
OUT, APO = load('tendons')
B = bones()
O = o3()
E = {}


def put_(id, *ms, layer='ligament', by='model'):
    v, f = merge(list(ms))
    E[id] = dict(layer=layer, v=v, f=f, by=by)


def bone(i, x, ang, lift=0.0):
    """surface of the bones of finger i at station x in one direction from the axis"""
    F_ = FL[i]
    k = F_.k(x)
    q = F_.sec(k, merge([(b.v, b.f) for b in F_.L]), 12)
    t = (np.degrees(np.arctan2(q[:, 0], q[:, 1])) - ang + 180) % 360 - 180
    m = np.abs(t) < 12
    return polar(i, x, ang, (np.hypot(*q[m].T).max() if m.any() else 4.0) + lift)


# ---------- capsules, from Open3DModel, lifted clear of these bones
def split(k):
    v, f = O[k][:2]
    v, f = trimesh.remesh.subdivide(v, f)[:2]
    n, l = comps(len(v), f)
    return [compact(v, f[l[f[:, 0]] == j]) for j in range(n)]


MID = {(j, i): fp(i, joints(i)[a], 0, 0) for i in range(5) for a, j in enumerate(('mcp', 'pip', 'dip') if i else ('mcp', 'ip'))}
allb = Obst([(b[0], b[1]) for b in B.values()] + [(P[k]['v'], P[k]['f']) for k in ids('ses')])
for k, js in (
    ('Articular capsules of metacarpophalangeal joints', ('mcp',)),
    ('Articular capsules of proximal interphalangeal joints', ('pip',)),
    ('Articular capsules of distal interphalangeal joints', ('dip', 'ip')),
):
    for v, f in split(k):
        c = v.mean(0)
        j, i = min((q for q in MID if q[0] in js), key=lambda q: np.linalg.norm(MID[q] - c))
        v = smooth(v, f, 3)
        v = off_bone(v, allb, 0.16, rad=2.0, it=5, cap_=1.6)
        put_(f'cap_{j}_{IX[i]}', (smooth(v, f, 2), f), layer='capsule', by='o3')
v, f = O['Articular capsule of radiocarpal joint'][:2]
v = off_bone(smooth(v, f, 2), allb, 0.32, rad=3.2, it=8, cap_=2.8)
put_('cap_wrist', (smooth(v, f, 1), f), layer='capsule', by='o3')


def sleeve(id, a, b, c, u, back, half, off=1.0, close=2.6, vox=0.5):
    """capsule round the joint between bones a and b: a closed envelope of both ends, `from `back` mm before c to `half` mm beyond it along u"""
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    from skimage.measure import marching_cubes

    S = [Surf(*B[k], step=0.35) for k in (a, b)]
    V = np.vstack([s.p for s in S])
    V = V[np.abs((V - c) @ u) < half + 3]
    lo, hi = V.min(0) - 5, V.max(0) + 5
    X = np.stack(np.meshgrid(*[np.arange(lo[j], hi[j], vox) for j in range(3)], indexing='ij'), -1)
    sh = X.shape[:3]
    X = X.reshape(-1, 3)
    sd = np.minimum(*[s.q(X)[0] for s in S]).reshape(sh)
    A = sd < off + close
    g = np.where(A, close - distance_transform_edt(A, sampling=vox), close + distance_transform_edt(~A, sampling=vox))
    g = gaussian_filter(g, 0.9)
    g = np.maximum(g, (np.maximum((X - c) @ u - half, -(X - c) @ u - back)).reshape(sh))
    g = np.maximum(g, 0.45 - sd)  # hollow: the bones stay outside
    for s in [Surf(*B[k], step=0.35) for k in B if k not in (a, b) and np.linalg.norm(B[k][0].mean(0) - c) < 40]:
        g = np.maximum(g, 0.2 - s.q(X)[0].reshape(sh))
    v, f, _, _ = marching_cubes(np.pad(g, 1, constant_values=3), 0, spacing=(vox,) * 3)
    v, f = orient(*clean(v - vox + lo, f[:, ::-1], 200))
    v, f = decimate(smooth(v, f, 6), f, 1500)
    put_(id, (v, f), layer='capsule')


a, b = B['Trapezium bone'][0], B['First metacarpal bone'][0]
u = unit(b.mean(0) - a.mean(0))
d, j = cKDTree(b).query(a)
m = d < np.quantile(d, 0.12)
sleeve('cap_cmc_thumb', 'Trapezium bone', 'First metacarpal bone', (a[m].mean(0) + b[j[m]].mean(0)) / 2, u, 2.4, 6.0)

# ---------- skin ligaments: nerve and artery run between the two
NVP = {}
for i in range(1, 5):
    F_ = FL[i]
    q = []
    for k in TUBE:
        if k in (f'n_pd_{IX[i]}_r', f'n_pd_{IX[i]}_u', f'a_pd_{IX[i]}_r', f'a_pd_{IX[i]}_u') or (i == 1 and k == 'a_radialis_indicis'):
            for X, r in TUBE[k]:
                s = cKDTree(F_.C).query(X)[1]
                e = X - F_.C[s]
                q.append(np.c_[F_.x[s], np.degrees(np.arctan2((e * F_.R[s]).sum(1), (e * F_.Q[s]).sum(1))), np.linalg.norm(e, axis=1) + r])
    NVP[i] = np.vstack(q)


def over(i, x, ang):
    q = NVP[i]
    m = (np.abs(q[:, 0] - x) < 1.6) & (np.abs(q[:, 1] - ang) < 15)
    return q[m, 2].max() if m.any() else 0.0


for i in range(1, 5):
    m, p, d = joints(i)
    C_, G_ = [], []
    for s in (1, -1):
        # Cleland: fans from the sides of the proximal and distal interphalangeal joints to the skin, behind the nerve and artery
        for x0, dr, a, b in ((p - 1.2, -1, 2.6, 10.0), (p + 1.6, 1, 2.6, 10.5), (d - 1.2, -1, 2.2, 7.6), (d + 1.4, 1, 1.8, 6.4)):
            u = np.linspace(0, 1, 8)
            rows = []
            for w in np.linspace(0, 1, 7):
                r = []
                for t in u:
                    x = x0 + dr * ((1 - w) * 2.0 * t + w * (a + (b - a) * t))
                    an = s * (88 + 12 * w)
                    lo, hi = reach(i, x, an, 12) - 0.35, deep(i, x, an) - 0.35
                    r.append(polar(i, x, an, lo + (hi - lo) * w))
                rows.append(r)
            C_.append(sheet(np.array(rows), 0.34, 0.8))
        # Grayson: thin slips from the tendon sheath to the skin in front of the nerve and artery; the two sides meet in a chevron that points to the fingertip
        for lo, hi in ((p - 15.0, p - 3.5), (p + 4.5, d - 3.0)):
            for x in np.arange(lo, hi, 2.3):
                an = np.array([14, 26, 38, 50, 62, 74, 82.0])
                w = (an - an[0]) / (an[-1] - an[0])
                xs = x + 1.6 - 3.2 * w
                t = np.array([max(reach(i, x_, s * a_, 10) + 0.22, over(i, x_, s * a_) + 0.3) for x_, a_ in zip(xs, an)])
                cap_ = np.array([min(deep(i, x_, s * a_) - 0.5, reach(i, x_, s * a_) + 3.2) for x_, a_ in zip(xs, an)])
                t = np.minimum(gsmooth(np.maximum(t, 0), 0.7), cap_)
                t[-1] = cap_[-1]
                X = spline(np.array([polar(i, x_, s * a_, t_) for x_, a_, t_ in zip(xs, an, t)]), 9)
                k = FL[i].k(x)
                G_.append(sweep(X, X - FL[i].C[k], 0.76, 0.15, 4, (0, 0)))
    put_(f'cleland_{IX[i]}', *C_)
    put_(f'grayson_{IX[i]}', *G_)

# ---------- checkrein ligaments: from the proximal corners of the volar plate of the proximal interphalangeal joint back along the proximal phalanx
for i in range(1, 5):
    p = joints(i)[1]
    put_(
        f'checkrein_{IX[i]}',
        *[
            sweep(spline(np.array([bone(i, x, s * a, l) for x, a, l in ((p - 3.4, 40, 0.75), (p - 6.5, 46, 0.6), (p - 10, 50, 0.5), (p - 13, 50, 0.35))]), 12), np.array([bone(i, p - 8, s * 46, 1) - bone(i, p - 8, s * 46, 0)]), np.linspace(0.95, 0.6, 12), 0.38, 8)
            for s in (1, -1)
        ],
    )


# ---------- vincula: thin folds that carry vessels from the phalanges to the flexor tendons
def under_tendon(k, i, x, r=0.0, wide=1.2):
    """back surface of a tendon at station x, r mm radial of the axis"""
    q = FL[i].sec(FL[i].k(x), (P[k]['v'], P[k]['f']), 14)
    q = q[np.abs(q[:, 0] - r) < wide] if len(q) else q
    return q[:, 1].min() if len(q) else np.nan


def fold(i, k, r, T_, B_, n=7, t=0.22):
    """triangular fold from stations T_ on the back of tendon k to stations B_ on the bone"""
    A_, C_ = [], []
    for w in np.linspace(0, 1, n):
        xt, xb = T_[0] + (T_[1] - T_[0]) * w, B_[0] + (B_[1] - B_[0]) * w
        z = under_tendon(k, i, xt, r)
        A_.append([xt, z])
        q = FL[i].sec(FL[i].k(xb), merge([(b.v, b.f) for b in FL[i].L]), 12)
        q = q[np.abs(q[:, 0] - r) < 1.5]
        C_.append([xb, q[:, 1].max()])
    A_, C_ = np.array(A_), np.array(C_)
    ok = np.isfinite(A_[:, 1])
    if ok.sum() < 3:
        return None
    A_[:, 1] = np.interp(A_[:, 0] * np.sign(T_[1] - T_[0]), A_[ok, 0] * np.sign(T_[1] - T_[0]), A_[ok, 1])
    pt = lambda x, z: polar(i, x, np.degrees(np.arctan2(r, z)), np.hypot(r, z))
    G = np.array([[pt(*(a * (1 - u) + c * u)) for a, c in zip(A_ + [0, 0.25], C_ - [0, 0.1])] for u in np.linspace(0, 1, 5)])
    return sheet(G, t, 0.4)


for i in range(1, 5):
    m, p, d = joints(i)
    dp, ds = f'fdp_{IX[i]}', f'fds_{IX[i]}'
    fs_ = [
        fold(i, dp, 0.0, (d + 1.0, d - 8.0), (d - 3.5, d - 8.5)),  # short vinculum of the profundus
        fold(i, dp, 0.0, (p - 5.0, p - 9.0), (p - 9.0, p - 13.0), t=0.3),  # long vinculum of the profundus, through the split of the superficialis
        *[fold(i, ds, s * 2.6, (p + 3.0, p - 5.0), (p - 1.0, p - 5.5)) for s in (1, -1)],  # short vincula of the superficialis
        fold(i, ds, 2.2, (m + 14.0, m + 17.5), (m + 9.0, m + 12.0), t=0.3),  # long vinculum of the superficialis
    ]
    print('vincula', IX[i], [x is not None for x in fs_])
    put_(f'vinc_{IX[i]}', *[x for x in fs_ if x is not None], layer='sheath')

# ---------- wrist and forearm
SR, SU = Surf(*B['Radius'], step=0.4), Surf(*B['Ulna'], step=0.4)


def border(y):
    """the two facing borders of radius and ulna at one level"""
    a, b = (s.p[np.abs(s.p[:, 1] - y) < 0.8] for s in (SR, SU))
    d, j = cKDTree(b).query(a)
    k = np.argsort(d)[:6]
    return a[k].mean(0), b[j[k]].mean(0)


ys = np.linspace(-131.4, -86, 24)
e = np.array([border(y) for y in ys])
e = np.stack([gsmooth(e[:, 0], 2), gsmooth(e[:, 1], 2)], 1)
put_('iom', sheet(np.array([e[:, 0] * (1 - t) + e[:, 1] * t for t in np.linspace(0.0, 1.0, 7)]), 0.55, 0.6))
a, b = border(-102)[1], border(-84)[0]  # centers 15% along the ulna and 10% along the radius (Noda 2009)
X = spline(np.array([a + [0.4, 0, -0.4], (a + b) / 2 + [0, 0, -0.7], b + [-0.3, 0, -0.5]]), 14)
put_('dob', sweep(X, np.array([0.1, 0, 1.0]), 1.7, 0.42, 10))
v, f = O['Pisotriquetral ligament'][:2]
put_('pisotriquetral', (off_bone(v, allb, 0.02, cap_=1.2), f), by='o3')
# radioscapholunate ligament (Testut): a soft tuft between the long and short radiolunate ligaments
top = lambda b, x, y, l: np.array([x, y, hit([b], x, y, 1, l)])
g = [[top('Radius', x, -71.2, 0.3) for x in np.linspace(-7.6, -10.8, 6)], None, [np.array([x, -65.8, min(hit(['Scaphoid bone', 'Lunate bone'], x, -65.0, 1, 0.25), -13.5)]) for x in np.linspace(-9.2, -11.8, 6)]]
g[1] = [(p_ + q_) / 2 + [0, 0, 0.1] for p_, q_ in zip(g[0], g[2])]
print('rsl', np.round(g[0][0], 1), np.round(g[2][0], 1))
G = np.array(g, float)
G = np.stack([spline(G[:, j], 9) for j in range(6)], 1)
put_('rsl', sheet(G, 0.9, 0.8))
# palmar carpal ligament: the roof of the ulnar tunnel, from the pisiform and flexor carpi ulnaris over the ulnar artery and nerve to the retinaculum
NU = np.vstack([X for k in ('a_ulnar', 'n_ulnar', 'v_ulnar') if k in TUBE for X, r in TUBE[k]])
rows = []
for y in np.linspace(-62.5, -51.0, 9):
    q = NU[np.abs(NU[:, 1] - y) < 1.5]
    zt = q[:, 2].max() + 1.75
    r0, r1 = q[:, 0].min(), q[:, 0].max()
    le = hit(['Pisiform bone', 'fcu'], r0 - 2.6, y, 1, 0.35)
    ri = hit(['tcl', 'ub', 'fcu', 'fds_ring', 'fds_small'], r1 + 6.0, y, 1, 0.5)
    c = min(hit('skin', (r0 + r1) / 2, y, 1, -1.5), zt)
    W_ = np.array([[r0 - 2.8, y, le if np.isfinite(le) else zt - 1.5], [r0 - 0.6, y, c - 0.25], [(r0 + r1) / 2, y, c], [r1 + 2.2, y, c - 0.4], [r1 + 6.0, y, ri if np.isfinite(ri) else c - 1.5]])
    rows.append(spline(W_, 15))
G = np.array(rows)
G = np.stack([gsmooth(G[:, j], 1.2) for j in range(G.shape[1])], 1)
# a rounded edge toward the retinaculum, narrower toward the pisiform
t_ = np.linspace(-1, 1, len(G))[:, None, None]
c_ = G[len(G) // 2][None]
w_ = np.linspace(0, 1, G.shape[1])[None, :, None]
G = G + (c_ - G) * (0.28 * (1 - w_) + 0.34 * w_**2) * np.abs(t_)
u_ = np.linspace(0, 1, 15)
G = np.array([np.stack([np.interp(u_ * (1 - 0.22 * abs(t) ** 2.5), u_, G[j][:, a]) for a in range(3)], 1) for j, t in enumerate(np.linspace(-1, 1, len(G)))])
put_('pcl', sheet(G, 0.5, 0.8), layer='sheath')


# ---------- first web: the commissural ligaments carry the transverse palmar ligament and the natatory ligament on to the thumb
def strap(id, way, w, t, **kw):
    X, _ = route(way, 0.35, skin=0.9, step=1.5, tag=id, **kw)
    d, k = SK.q(X)
    N_ = gsmooth(SK.n[k], 3)
    put_(id, sweep(X, N_, w, t, 8), layer='sheath')


tl, na = (P[k]['v'][P[k]['v'][:, 0].argsort()[-25:]].mean(0) for k in ('tlpa', 'nat'))
print('radial ends', np.round(tl), np.round(na))
fr = [k for k in TUBE]
strap('commis_p', [tl, (18.5, 6, 0.5), (22.5, -2, 6.0), fp(0, joints(0)[0] + 2, -5.8, 7.2)], np.r_[1.7], 0.28, skip=['tlpa', 'apo', 'adp_t', 'dio1', 'a1_thumb'], free=fr)
strap('commis_d', [na, (23.5, 12, 0.0), (26.0, 4, 6.0), fp(0, joints(0)[0] + 9, -8.0, 4.0)], np.r_[1.5], 0.25, skip=['nat', 'dio1', 'adp_t'], free=fr)

print('\n'.join(LOG))
for k, o in E.items():
    d = SK.q(o['v'])[0].max()
    if d > -0.1:
        print('SKIN', k, round(float(d), 2))
print({k: len(o['f']) for k, o in E.items()})
if __name__ == '__main__':
    dump('small', E)
