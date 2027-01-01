"""Shared by nerves.py, arteries.py and veins.py: places around a finger."""

from route import *

IX = {1: 'index', 2: 'long', 3: 'ring', 4: 'small', 0: 'thumb'}
SIDE = {1: 'r', -1: 'u'}
FL = [Finger(i, stop=1.3) for i in range(5)]  # finger axes carried on to the fingertip; stations match D[i].F
_all = {}


def outline(i, x):
    """section of everything but skin around finger i at station x: (radial, palmar) points"""
    if i not in _all:
        n = IX[i]
        ks = [k for k in NAMES if k.endswith('_' + n) and k not in ('syn_' + n,) and not k.startswith(('junct', 'dtml', 'edc', 'usb', 'rsb'))]
        _all[i] = merge([(P[k]['v'], P[k]['f']) for k in ks] + [(b.v, b.f) for b in FL[i].L])
    F_ = FL[i]
    return F_.sec(F_.k(x), _all[i], 15)


def lateral(i, s, x, lo, hi):
    q = outline(i, x)
    q = q[(q[:, 1] > lo) & (q[:, 1] < hi)]
    return (s * q[:, 0]).max() if len(q) else 4.0


def side_path(i, s, xs, p, lo, hi, off):
    """points along one side of finger i, `off` outside the deep structures at palmar height p"""
    p = np.broadcast_to(p, len(xs))
    w = np.array([max(lateral(i, s, x + e, lo, hi) for e in (-2, 0, 2)) for x in xs]) + off
    w = gsmooth(w, 1.0)
    return [fp(i, x, s * a, q) for x, a, q in zip(xs, w, p)]


_o = {}


def reach(i, x, ang, half=16):
    """how far the deep structures of finger i extend from its centre in one direction"""
    k = (i, int(round(x)))
    if k not in _o:
        _o[k] = outline(i, float(k[1]))
    q = _o[k]
    if not len(q):
        return 5.0
    t = (np.degrees(np.arctan2(q[:, 0], q[:, 1])) - ang + 180) % 360 - 180
    m = (np.abs(t) < half) & (np.hypot(*q.T) < 13)
    return np.hypot(*q[m].T).max() if m.any() else 5.0


def deep(i, x, ang):
    """depth of the skin from the centre of finger i in one direction"""
    F_ = FL[i]
    k = F_.k(x)
    a = np.radians(ang)
    l = SKM.ray.intersects_location([F_.C[k]], [np.cos(a) * F_.Q[k] + np.sin(a) * F_.R[k]])[0]
    return np.linalg.norm(l - F_.C[k], axis=1).min() if len(l) else 9.0


def polar(i, x, ang, t):
    F_ = FL[i]
    k = F_.k(x)
    a = np.radians(ang)
    return F_.C[k] + t * (np.cos(a) * F_.Q[k] + np.sin(a) * F_.R[k])


def tuft(i):
    """station of the end of the last bone of finger i"""
    F_ = FL[i]
    b = F_.L[-1]
    k = cKDTree(F_.C).query(b.v)[1]
    return F_.x[k].max()


def pulp(i, x, ang, depth):
    d = deep(i, x, ang)
    return polar(i, x, ang, max(min(d - 0.8, reach(i, x, ang) + 0.5), d - depth))


def beside(i, x, ang, off, under=1.8):
    """a point `off` outside the deep structures of finger i, at least `under` below the skin"""
    return polar(i, x, ang, min(reach(i, x, ang) + off, deep(i, x, ang) - under))


def shell(i, xs, angs, r, lift=0.2, step=1.5, under=0.45):
    """path along finger i just outside everything but the skin: angles (0 palmar, +90 radial, 180 dorsal) at stations xs"""
    x = np.linspace(xs[0], xs[-1], max(4, int(abs(xs[-1] - xs[0]) / step) + 1))
    a = gsmooth(np.interp(x, xs, angs), 2.0)
    n = np.array([[reach(i, x_ + e, a_, 9 + 57 * r / 7) for e in (-2, -1, 0, 1, 2)] for x_, a_ in zip(x, a)]).max(1)
    n = np.maximum(gsmooth(n, 1.6), n - 0.25)
    cap = np.array([deep(i, x_, a_) for x_, a_ in zip(x, a)]) - under - r
    t = np.minimum(n + r + (np.interp(x, xs, lift) if np.ndim(lift) else lift), cap)
    return gsmooth(np.array([polar(i, x_, a_, t_) for x_, a_, t_ in zip(x, a, t)]), 0.7)


def follow(way, S, r, tag, a=3, skip=None, free=None, **kw):
    """routed from way[0] through the points of `way` to the path S, then along S"""
    w = [*way, S[0]]
    La = np.linalg.norm(np.diff(np.array(w, float), axis=0), axis=1).sum()
    Lb = np.linalg.norm(np.diff(S, axis=0), axis=1).sum()
    r = np.atleast_1d(np.asarray(r, float))
    rr = lambda t: np.interp(t, np.linspace(0, 1, len(r)), r) if len(r) > 1 else np.full(np.shape(t), r[0])
    f = La / (La + Lb)
    X, ra = route(w, [rr(0.0), rr(f)], skip=BURSA if skip is None else skip, free=FREE if free is None else free, a=a, tag=tag, **kw)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]
    Y = np.vstack([X[:-1], S])
    R_ = np.r_[ra[:-1], rr(f + (1 - f) * s / s[-1])]
    j = len(X) - 1  # soften the junction only
    Z = gsmooth(Y, 1.8)
    w_ = np.exp(-((np.arange(len(Y)) - j) / 3.0) ** 2)[:, None]
    return Y + (Z - Y) * w_, R_


def joints(i):
    d = D[i]
    return d.mcp, d.pip, d.dip


def digital(i, s, kind, start, lead, r0, x0=None, skip=()):
    """proper digital nerve or artery on side s of finger i; lead = points before the finger.
    The nerve lies beside the flexor sheath; the artery is dorsal and lateral to it. Both are palmar to the side of the bone."""
    m, p, d = joints(i)
    d = d if i else p
    n = kind == 'n'
    x0 = x0 if x0 is not None else m + (9 if n else 12)
    r = np.array([r0, r0 * 0.95, r0 * 0.8, r0 * 0.62])
    xs = np.linspace(x0, d + (4 if n else 3.5), 5)
    # the nerve lies 2.4 mm deep at the crease at the base of the finger (Anthony 2019), so there it stands a little off the flexor sheath
    S = shell(i, xs, s * np.array([54, 53, 51, 50, 46] if n else [74, 74, 74, 73, 68]), r[1], lift=[1.3, 0.8, 0.25, 0.15, 0.15] if n and i else 0.15)
    return follow([*start, *lead], S, r, f'{"nerve" if n else "artery"} {IX[i]} {SIDE[s]}', skin=0.9, skip=[*BURSA, *skip])


FREE = []
TH = ['apb', 'op', 'fpb_s', 'fpb_d']
TUNNEL = ['ub', 'rb', 'fcrs']
A = np.array
wr = LAYER('bone', 'ligament')



def web_nerve(i):
    a, b = fp(i, joints(i)[0], -10.5, 7.0), fp(i + 1, joints(i + 1)[0], 10.5, 7.0)
    return (a + b) / 2


def web_artery(i):
    a, b = fp(i, joints(i)[0] + 9, -10.5, 6.4), fp(i + 1, joints(i + 1)[0] + 9, 10.5, 6.4)
    return (a + b) / 2 + np.array([1.4 if i == 1 else 0, 0, -1.0])


def restore(*names):
    """bring back what earlier steps placed, as obstacles"""
    for n in names:
        o, t = load(n)
        TUBE.update(t)


def finish(name):
    print('\n'.join(LOG))
    dump(name, (NV, {k: TUBE[k] for k in NV}))
