"""Final muscle bellies and tendons, one closed mesh per named structure."""

from finger import *

T = load('fit_tendons')
SL = load('fds_slips')
R = load('raw_extrinsic')
I = load('raw_intrinsic')
B = bones()
OUT = {}


def keep(v, f, least=24):
    return clean(v, f, least)


def halves(v, f, t, at=0.5):
    """tendon part, belly part"""
    return cut(v, f, t - at), cut(v, f, at - t)


def whole(v, f):
    v, f = keep(v, f)
    v, f = cap(v, f)
    return v, f


def put(id, layer, *ms):
    v, f = merge([whole(*m) for m in ms])
    OUT[id] = dict(layer=layer, v=v, f=f)


def beyond(F_, v, x, near=30):
    """signed distance past station x of a finger, valid near that finger only"""
    k = F_.k(x)
    d = (v - F_.C[k]) @ F_.U[k]
    return np.where(np.linalg.norm(v - F_.C[k], axis=1) < near + 35, d, -50.0)


# ---- long finger flexors and extensors: one belly, four tendons
for n, name in (('fdp', 'fdp'), ('fds', 'fds'), ('edc', 'edc')):
    v, f, t, lab = T[n]
    tv, tf, tl = cut(v, f, t - 0.5, (lab,))
    bv, bf = cut(v, f, 0.5 - t)
    bl = [(bv, bf)] + ([R['fds_r'][:2]] if n == 'fds' else [])
    put(n + '_m', 'muscle', *bl)
    for i in range(1, 5):
        own = tl[:, i - 1]
        oth = np.delete(tl, i - 1, 1).min(1)
        a, b = cut(tv, tf, oth - own + 1e-4)
        if n == 'fds':
            F_ = Finger(i)
            a, b = cut(a, b, -beyond(F_, a, SL[str(i)]['x0'] - 1))
            a, b = whole(a, b)
            a, b = merge([(a, b)] + SL[str(i)]['slips'])
            OUT[f'fds{i}'] = dict(layer='tendon', v=a, f=b)
        else:
            put(f'{n}{i}', 'tendon', (a, b))


# ---- single tendons
def two(id, *ks, at=0.5, extra=None):
    ten, bel = [], []
    for k in ks:
        a, b = halves(*R[k][:3], at)
        if len(a[1]) > 20:
            ten.append(a)
        if len(b[1]) > 20:
            bel.append(b)
    if extra:
        ten = [extra(*m) for m in ten]
    if ten:
        put(id, 'tendon', *ten)
    if bel:
        put(id + '_m', 'muscle', *bel)


F1, F4 = Finger(1), Finger(4)
two('fpl', 'fpl')
two('fcr', 'fcr')
two('epl', 'epl')
two('epb', 'epb')
two('apl', 'apl')
two('br', 'br')
two('ecrl', 'ecrl')
two('ecrb', 'ecrb')
two('ecu', 'ecu_h', 'ecu_u')
two('edm', 'edm')
two('ei', 'ei', extra=lambda v, f: cut(v, f, -beyond(F1, v, F1.joint[0] + 8)))


# ---- the extra extensors of the index and small fingers lie on the ulnar side of the digitorum slip (the atlas lets them cross at the knuckle)
def ulnar_of(i, move_, stay, gap=2.0, x0=None):
    """rotate tendon `move_` about the finger's axis until it lies just ulnar to tendon `stay`"""
    F_ = Finger(i, start=0.02, soft=4.0)
    a, b = OUT[move_], OUT[stay]
    n = F_.n
    d = np.full(n, np.nan)
    A = lambda q: np.degrees(np.arctan2(q[:, 0], -q[:, 1]))  # 0 dorsal, + radial
    for k in range(n):
        p, q = F_.sec(k, (a['v'], a['f']), 16), F_.sec(k, (b['v'], b['f']), 16)
        if len(p) > 3 and len(q) > 3:
            d[k] = min(0, A(q).min() - gap - A(p).max())
    g = np.where(np.isfinite(d))[0]
    print(
        move_,
        'rotation needed (deg, base to end):',
        np.round(d[g][::6]),
        'over',
        F_.x[g[0]].round(),
        'to',
        F_.x[g[-1]].round(),
        'mm; joint at',
        round(F_.joint[0]),
    )
    d = np.interp(np.arange(n), g, d[g])
    d = np.minimum.accumulate(gsmooth(d, 5)) if d[g[-1]] < -1 else gsmooth(d, 5)
    v = a['v'].copy()
    dd, k = cKDTree(F_.C).query(v)
    m = (dd < 25) & (k > 0)
    w = np.radians(d[k]) * ramp(k * F_.step, 0, 6)
    q = np.stack([((v - F_.C[k]) * F_.R[k]).sum(1), ((v - F_.C[k]) * F_.Q[k]).sum(1)], 1)
    c, s_ = np.cos(w), np.sin(w)
    r2 = q[:, 0] * c - q[:, 1] * s_
    p2 = q[:, 0] * s_ + q[:, 1] * c
    v[m] += ((r2 - q[:, 0])[:, None] * F_.R[k] + (p2 - q[:, 1])[:, None] * F_.Q[k])[m]
    bo = Obst([(L.v, L.f) for L in F_.L])
    v = v + 0
    sd, nn = bo.q(v)
    need = np.clip(0.2 - sd, 0, 2.5)
    if (need > 0.02).any():
        t = cKDTree(v)
        j = np.where(need > 0.02)[0]
        di, jj = cKDTree(v[j]).query(v, k=min(12, len(j)))
        ww = np.exp(-((di / 2.2) ** 2))
        v += (ww[..., None] * (need[j][jj])[..., None] * nn[j][jj]).sum(1) / np.maximum(ww.sum(1), 1)[:, None] * 1.6
    a['v'] = v
    dk = []
    for k in g[::6]:
        p, q = F_.sec(k, (v, a['f']), 16), F_.sec(k, (b['v'], b['f']), 16)
        if len(p) > 3 and len(q) > 3:
            dk.append((A(q).min() - A(p).max()).round(0))
    print('   after: angle between them', dk, 'deepest into bone %.2f' % bo.q(v)[0].min())


ulnar_of(4, 'edm', 'edc4')
ulnar_of(1, 'ei', 'edc1')


# ---- flexor carpi ulnaris stops at the pisiform; its two slips beyond are the pisohamate and pisometacarpal ligaments
def biggest(v, f, k=1):
    n, l = comps(len(v), f)
    c = np.bincount(l)
    return [compact(v, f[l[f[:, 0]] == i]) for i in np.argsort(-c)[:k]]


_v, _f, _t = R['fcu_h'][:3]
_a, _b = halves(_v, _f, _t, 0.5)
_c, _d = halves(*R['fcu_u'][:3], 0.5)
put('fcu', 'tendon', cut(_a[0], _a[1], -55.0 - _a[0][:, 1]), _c)
if min(len(_b[1]), len(_d[1])) > 20:
    put('fcu_m', 'muscle', _b, _d)
_s = sorted(biggest(*cut(_v, _f, _v[:, 1] + 55.6), 2), key=lambda m: -m[0][:, 0].max())
put('pisohamate', 'ligament', _s[0])
put('pisometacarpal', 'ligament', _s[1])
# ---- transverse carpal ligament; palmaris longus lies on it and fans out into the palmar aponeurosis at its distal edge
_v, _f = stl(MUS['Flexor retinaculum of wrist.r'])
_v, _f = orient(*clean(W(_v), _f))
_v = move(_v)
_v[:, 2] += 1.3 * np.exp(-(((_v[:, 0] + 13) / 10) ** 2)) * (1 - ramp(_v[:, 1], -57, -48))
TCLf = (_v, _f)
# proximal edge lifted to clear the flexor tendons
put('tcl', 'sheath', decimate(_v, _f, 3000))


def shelf(v, base, y0, y1, thick, rad=1.3, lift=0.15):
    """re-seat a flat band on top of a palmar surface, keeping its own relief"""
    tb = cKDTree(base[:, :2])
    tv = cKDTree(v[:, :2])
    zb = np.array([base[i, 2].max() if len(i) else np.nan for i in tb.query_ball_point(v[:, :2], rad)])
    n = tv.query_ball_point(v[:, :2], 1.1)
    lo = np.array([v[i, 2].min() for i in n])
    hi = np.array([v[i, 2].max() for i in n])
    u = (v[:, 2] - lo) / np.maximum(hi - lo, 0.3)
    ok = np.isfinite(zb)
    zb = np.where(ok, zb, 0)
    w = ramp(v[:, 1], y0 - 5, y0) * (1 - ramp(v[:, 1], y1, y1 + 5))
    idx = np.where(ok)[0]
    if len(idx):
        d, j = cKDTree(v[idx, :2]).query(v[:, :2])
        zb = np.where(ok, zb, zb[idx][j])
        w = w * np.where(ok, 1, 1 - ramp(d, 0, 4))
    o = v.copy()
    o[:, 2] = w * np.maximum(zb + lift + u * thick, v[:, 2] * 0 + zb + lift) + (1 - w) * v[:, 2]
    return o


_v, _f = R['pl'][:2]
PLv = shelf(_v, TCLf[0], -59, -42, 1.7)
_p, _q = cut(PLv, _f, -44.5 - PLv[:, 1])
put('pl', 'tendon', decimate(_p, _q, 1600))
_p, _q = cut(PLv, _f, PLv[:, 1] + 45.0)
APO = clean(_p, _q, 60)
for k in [k for k, o in OUT.items() if o['layer'] == 'muscle' and volume(o['v'], o['f']) < 60]:
    print('dropped', k)
    del OUT[k]
if __name__ == '__main__':
    d = {k: Surf(OUT[k]['v'], OUT[k]['f']).q(APO[0])[0] for k in OUT if k[:3] in ('fds', 'fdp', 'fpl')}
    for k in ('lum1', 'lum2', 'lum3', 'lum4', 'fdm', 'adm', 'odm', 'apb', 'fpb_s', 'op', 'adp_o', 'adp_t'):
        d[k] = Surf(*cap(*I[k][:2])).q(APO[0])[0]
    print(
        'aponeurosis',
        APO[0].min(0).round(1),
        APO[0].max(0).round(1),
        'faces',
        len(APO[1]),
        {k: (round(float(x.min()), 1), round(float((x < -0.3).mean() * 100), 1)) for k, x in d.items() if x.min() < 0.3},
    )
    dump('tendons', (OUT, APO))
