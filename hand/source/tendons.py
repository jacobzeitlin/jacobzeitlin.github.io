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


# ---- order under the extensor retinaculum: in the atlas the first two compartments share one place on the radius, and the thumb's long extensor lies on the index tendon.
# Here the first compartment is on the styloid, the second between it and Lister's tubercle, the third just ulnar to the tubercle.
RAD_ = unit(np.array([1.0, 0, 0]) - RA[0] * RA)
DOR_ = np.cross(RAD_, RA)
DOR_ = DOR_ if DOR_[2] < 0 else -DOR_
_o = np.vstack([B['Radius'][0], B['Ulna'][0]])
_o = _o[np.abs(station(_o) + 6) < 3].mean(0)
_o = _o - station(_o[None])[0] * RA


def slide(id, goal, prox, dist):
    """move a tendon (and its belly) so that its center passes through goal {station: (radial, dorsal)}; no movement beyond stations prox and dist"""
    s0 = np.array(sorted(goal))
    c = np.array([slice_pts(OUT[id]['v'], OUT[id]['f'], _o + s * RA, RA).mean(0) for s in s0]) - _o
    d = np.array([goal[s] for s in s0]) - np.c_[c @ RAD_, c @ DOR_]
    x = np.arange(prox - 10.0, dist + 11.0)
    d = gsmooth(np.stack([np.interp(x, np.r_[prox, s0, dist], np.r_[0, d[:, j], 0]) for j in (0, 1)], 1), 2.5)
    for k in (id, id + '_m'):
        if k in OUT:
            v = OUT[k]['v']
            m = np.stack([np.interp(station(v), x, d[:, j]) for j in (0, 1)], 1)
            OUT[k]['v'] = v + m[:, :1] * RAD_ + m[:, 1:] * DOR_
    print('slide', id, 'by', np.round(np.linalg.norm([np.interp(s0, x, d[:, j]) for j in (0, 1)], axis=0), 1), 'mm at stations', s0)


slide('ecrl', {-18: (23.0, 8.2), -12: (23.2, 8.2), -4: (23.4, 8.3), 0: (23.8, 7.7), 4: (24.4, 6.4)}, -55, 16)
slide('ecrb', {-18: (18.7, 10.6), -12: (18.9, 10.8), -4: (19.2, 10.5), 0: (19.3, 9.7), 4: (19.6, 8.0)}, -55, 16)
slide('apl', {-18: (27.9, 5.4), -12: (29.6, 3.6), -4: (31.0, 1.6), 0: (31.4, 1.0), 4: (31.8, 0.4)}, -50, 14)
slide('epb', {-18: (25.6, 9.6), -12: (27.9, 7.7), -4: (29.7, 5.6), 0: (30.2, 4.9), 4: (30.6, 4.2)}, -50, 12)
slide('epl', {-12: (12.3, 12.6), -8: (12.9, 12.9), -4: (14.2, 13.2)}, -40, 2)
slide('edc1', {-18: (7.4, 14.2), -12: (7.6, 13.3), -4: (9.3, 12.1), 0: (11.0, 11.3)}, -50, 12)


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


# ---- in the carpal tunnel the superficialis tendons of the long and ring fingers lie palmar to those of the index and small fingers
for _i, _u in ((2, 2.7), (3, 2.7)):
    _q = OUT[f'fds{_i}']['v']
    _q[:, 2] += _u * ramp(_q[:, 1], -76, -62) * (1 - ramp(_q[:, 1], -40, -24))


ulnar_of(4, 'edm', 'edc4')
ulnar_of(1, 'ei', 'edc1')


# ---- the extensor of the small finger has two slips in about three hands of four (Yammine 2015): past its compartment the one tendon becomes two bands
def sections(v, ys, tol=1.0):
    """centers of a tendon at heights ys, and the directions across its width and thickness"""
    c, w = [], []
    for y in ys:
        q = v[np.abs(v[:, 1] - y) < tol]
        m = (q.max(0) + q.min(0)) / 2
        a = np.linalg.svd((q - m) * [1, 0, 1], full_matrices=False)[2][0]
        c.append(m)
        w.append(a * (1 if a[0] > 0 else -1))
    return gsmooth(np.array(c), 2.0), unit(gsmooth(np.array(w), 2.5))


_v, _f = OUT['edm']['v'], OUT['edm']['f']
_y = np.arange(-52.0, _v[:, 1].max() - 0.9, 1.2)
_c, _w = sections(_v, _y)
_n = unit(np.cross(_w, np.gradient(_c, axis=0)))
_k = np.linspace(0, 1, len(_y))
_s = 1.3 * ramp(_k, -0.12, 0.1) * (1 - 0.35 * ramp(_k, 0.88, 1.0))
_h = whole(*cut(_v, _f, -50.5 - _v[:, 1]))
OUT['edm']['v'], OUT['edm']['f'] = merge([_h] + [sweep(_c + q * _s[:, None] * _w, _n, 0.98, 0.68, 12) for q in (1, -1)])


# ---- abductor pollicis longus: besides the slip to the first metacarpal, one to the trapezium (found in 90% of wrists, Roush 2005)
_y = np.array([-66.0, -62.0, -58.5])
_c, _w = sections(OUT['apl']['v'], _y)
_t = B['Trapezium bone'][0]
_e = _t[(np.linalg.norm(_t - [15.2, -51.5, -9.5], axis=1)).argmin()]
_p = spline(np.vstack([_c[:2], _c[2] + [-1.0, 0, 0.9], (_c[2] + _e) / 2 + [1.0, 0.4, 0.5], _e]), 22)
OUT['apl']['v'], OUT['apl']['f'] = merge([(OUT['apl']['v'], OUT['apl']['f']), sweep(_p, unit(_p - (_t.mean(0) + [-4, 0, 0])), 1.15, 0.5, 12)])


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
# a flat tendon here too, where it lies on the superficialis tendons: thinned from below, its palmar surface stays
_y = np.arange(-130.0, -50, 2.0)
_h = gsmooth(np.array([PLv[np.abs(PLv[:, 1] - y) < 2][:, 2].max() for y in _y])[:, None], 1.5)[:, 0]
_t = np.maximum(np.interp(PLv[:, 1], _y, _h) - PLv[:, 2], 0)
PLv[:, 2] += 0.48 * _t * ramp(-PLv[:, 1], 56, 62)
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
