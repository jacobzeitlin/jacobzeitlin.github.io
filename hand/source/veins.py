"""Veins, routed on this hand from published patterns: dorsal arches over each finger that join at the metacarpal heads,
a radial and an ulnar group on the back of the hand with few veins between them, and small palmar veins that drain to the back."""

from around import *

restore('nerves', 'arteries')
OLD = list(TUBE)
FA = [k for k in OLD]


def under(i, xs, angs, r, below=0.9, step=1.6):
    """path just under the skin of finger i: angles at stations xs"""
    x = np.linspace(xs[0], xs[-1], max(4, int(abs(xs[-1] - xs[0]) / step) + 1))
    a = gsmooth(np.interp(x, sorted(xs), np.array(angs)[np.argsort(xs)]), 1.5)
    t = np.array([max(deep(i, x_, a_) - below - r, min(reach(i, x_, a_) + r + 0.15, deep(i, x_, a_) - r - 0.35)) for x_, a_ in zip(x, a)])
    return gsmooth(np.array([polar(i, x_, a_, t_) for x_, a_, t_ in zip(x, a, gsmooth(t, 1.2))]), 0.8)


def rim(y, ang, depth):
    """under the skin of the wrist or forearm at level y: angle 0 palmar, +90 radial, 180 dorsal"""
    s = SKIN[0][np.abs(SKIN[0][:, 1] - y) < 2.5]
    c = np.array([(s[:, 0].min() + s[:, 0].max()) / 2, y, (s[:, 2].min() + s[:, 2].max()) / 2])
    a = np.radians(ang)
    d = np.array([np.sin(a), 0, np.cos(a)])
    l = SKM.ray.intersects_location([c], [d])[0]
    return c + d * (np.linalg.norm(l - c, axis=1).min() - depth)


def vr(id, way, r, tag, free=(), **kw):
    kw.setdefault('skin', 0.75)
    kw.setdefault('a', 2)
    way = [np.asarray(w, float) for w in way]
    put(id, 'vein', route(way, r, free=[*free, *[k for k in TUBE if k.startswith('v_')]], tag=tag, **kw))
    return TUBE[id][-1][0]


# fingers: two veins along the back, joined by arches over the middle and proximal phalanges
END = {}
for i in range(5):
    m, p, d = joints(i)
    e = tuft(i)
    q = d if i else p
    a0 = 152 if i else 150
    R0 = 0.62 if i in (1, 2, 3) else 0.55
    for s in (1, -1):
        xs = [m + 5, m + 0.5 * (p - m), p, 0.5 * (p + q) + (0 if i else 6), q + 2, min(q + 7, e - 5)]
        if not i:
            xs = [m + 5, m + 0.5 * (p - m), p, p + 4]
        an = [128, 146, 140, 148, 142, 128][: len(xs)] if i else [140, 148, 140, 126]
        X = under(i, xs, [s * a for a in an], R0)
        put(f'v_dd_{IX[i]}', 'vein', (X, np.linspace(R0 * 1.15, R0 * 0.55, len(X))))
        END[i, s] = X[0]
    for x, r in ([(m + 0.62 * (p - m), 0.5), (0.5 * (p + d), 0.4), (d + 3.0, 0.3)] if i else [(m + 0.6 * (p - m), 0.45)]):
        A_, B_ = (TUBE[f'v_dd_{IX[i]}'][k][0] for k in (0, 1))
        a_, b_ = (Z[np.linalg.norm(Z - polar(i, x - 3, s * 146, 7), axis=1).argmin()] for Z, s in ((A_, 1), (B_, -1)))
        T_ = np.array([polar(i, x + 2.5 * np.cos(np.radians(t) * 1.3), 180 + t, max(deep(i, x, 180 + t) - 0.9 - r, reach(i, x, 180 + t) + r)) for t in (-24, -12, 0, 12, 24)])
        put(f'v_dd_{IX[i]}', 'vein', (spline(np.vstack([b_, T_, a_]) if np.linalg.norm(T_[0] - a_) > np.linalg.norm(T_[0] - b_) else np.vstack([a_, T_, b_]), 20), np.full(20, r)))

# back of the hand
hd = lambda i: fp(i, joints(i)[0] - 3, 0, 0)
VAL = {}
for i in (1, 2, 3):
    c = (hd(i) + hd(i + 1)) / 2
    VAL[i] = dor(c[0], c[1] - 3, 2.3)
I0, V2, V3, V4 = dor(hd(1)[0] + 7.5, hd(1)[1] - 6, 2.6), VAL[1], VAL[2], VAL[3]
print('valleys', *[np.round(v) for v in (I0, V2, V3, V4)])
S0 = dor(hd(4)[0] - 6.5, hd(4)[1] - 6, 2.4)
# radial group: index, thumb and the second web, to the cephalic vein
C1 = vr('v_dmv1', [END[1, 1], I0, dor(15.2, 2, 2.4), dor(13.6, -14, 2.4), dor(12.0, -28, 2.4), dor(12.6, -42, 2.4)], [0.8, 1.0, 1.15], 'metacarpal 1')
CE = vr('v_ceph', [C1[-1], rim(-55, 128, 2.4), rim(-66, 118, 2.4), rim(-82, 108, 2.4), rim(-100, 100, 2.4), rim(-118, 92, 2.4), rim(-134, 86, 2.4)], [1.1, 0.95, 0.95, 1.2, 1.3], 'cephalic')
T1 = dor(26.5, -22, 2.2)
for s in (1, -1):
    vr('v_dmv1', [END[0, s], beside(0, 14, 150 * s, 1.0), T1], [0.62, 0.75], f'thumb {s}')
vr('v_dmv1', [T1, dor(20.5, -33, 2.2), C1[-1]], [0.85, 0.95], 'thumb to cephalic')
# second web: one branch each way, which leaves the back of the second and third metacarpal bases almost free of veins
for i, s in ((1, -1), (2, 1)):
    vr('v_dmv2', [END[i, s], V2], [0.7, 0.75], f'web 2 {IX[i]}')
near = lambda X, q: X[np.linalg.norm(X - np.asarray(q, float), axis=1).argmin()]
D2 = vr('v_dmv2', [V2, dor(2.0, 10, 2.3), dor(6.0, -2, 2.3), near(C1, (13.6, -13, -28))], [0.85, 0.9], 'web 2 to radial group')
# ulnar group: third and fourth webs and the small finger, to the basilic vein
for i, s in ((2, -1), (3, 1)):
    vr('v_dmv3', [END[i, s], V3], [0.7, 0.75], f'web 3 {IX[i]}')
for i, s in ((3, -1), (4, 1)):
    vr('v_dmv4', [END[i, s], V4], [0.65, 0.7], f'web 4 {IX[i]}')
D4 = vr('v_dmv4', [V4, dor(-35.5, -2, 2.3), dor(-36.5, -16, 2.3), dor(-37.5, -30, 2.3), dor(-40.0, -44, 2.4)], [0.9, 1.1], 'web 4 to ulnar group')
D3 = vr('v_dmv3', [V3, dor(-18.5, 6, 2.3), dor(-22.0, -8, 2.3), dor(-28.5, -20, 2.3), near(D4, (-37.5, -31, -28))], [0.9, 1.0], 'web 3 to ulnar group')
BA = vr('v_bas', [D4[-1], rim(-55, -122, 2.3), rim(-68, -112, 2.3), rim(-84, -104, 2.4), rim(-102, -98, 2.4), rim(-120, -90, 2.4), rim(-134, -86, 2.4)], [1.05, 0.95, 1.2, 1.3], 'basilic')
vr('v_dmv4', [END[4, -1], S0, dor(-50.5, -8, 2.3), dor(-46.0, -24, 2.3), near(D4, (-39, -39, -28))], [0.65, 0.8], 'small finger, ulnar')
# crossing branches
vr('v_dvn', [near(D2, (2, 10, -26)), dor(-6, 4, 2.2), near(D3, (-19.5, 1, -28))], [0.6, 0.5, 0.6], 'crossing 2 to 3')
vr('v_dvn', [near(D3, (-19, 4, -28)), dor(-28, 1, 2.2), near(D4, (-35.5, -5, -26))], [0.55, 0.45, 0.55], 'crossing 3 to 4')
vr('v_dvn', [near(D4, (-36, -10, -28)), dor(-43, -11, 2.2), near(TUBE['v_dmv4'][-1][0], (-49, -14, -22))], [0.5, 0.45, 0.5], 'crossing 4 to small')
# the constant vein that passes through the first web to the deep veins
vr('v_perf1', [near(C1, (12.4, -24, -28)), (13.4, -28.5, -24), (12.4, -32.5, -17.8)], [0.85, 0.75], 'perforating', skin=None, skip=['dio1'], free=FA, b=3)

# palm: small veins under the skin of the fingers that end in the vein on the natatory ligament, which drains between the metacarpal heads to the back
for i in range(5):
    m, p, d = joints(i)
    e = tuft(i)
    q = d if i else p
    for s in (1, -1):
        xs = [m + (13 if i else 6), 0.5 * (m + p) + 5, p, q, e - 4] if i else [m + 6, 0.5 * (m + p) + 5, p, e - 4]
        an = [34, 30, 36, 34, 40] if i else [34, 30, 36, 40]
        X = under(i, xs, [s * a for a in an], 0.36)
        put(f'v_pd_{IX[i]}', 'vein', (X, np.linspace(0.42, 0.22, len(X))))
        END[i, s, 'p'] = X[0]
    for x in ([m + 0.7 * (p - m), 0.45 * p + 0.55 * d, d + 4] if i else [m + 0.65 * (p - m), p + 5]):
        A_, B_ = (TUBE[f'v_pd_{IX[i]}'][k][0] for k in (0, 1))
        a_, b_ = (Z[np.linalg.norm(Z - polar(i, x, s * 32, 8), axis=1).argmin()] for Z, s in ((A_, 1), (B_, -1)))
        c = polar(i, x + 2, 0, deep(i, x + 2, 0) - 1.2)
        put(f'v_pd_{IX[i]}', 'vein', (spline([a_, c, b_], 12), np.full(12, 0.26)))
N = [END[1, 1, 'p']]
for i in (1, 2, 3):
    a, b = END[i, -1, 'p'], END[i + 1, 1, 'p']
    w = (a + b) / 2
    N += [a, pal(w[0], w[1] - 1.5, 2.4), b]
N += [END[4, -1, 'p']]
NT = vr('v_nat', N, 0.42, 'natatory', skip=['nat'], free=FA, a=0, step=1.2)
for i in (1, 2, 3):
    w = web_artery(i)
    c = near(NT, w)
    v = VAL[i]
    mid = (hd(i) + hd(i + 1)) / 2
    vr('v_ic', [c, w + A([2.2, -0.5, -3.0]), A([w[0] * 0.6 + v[0] * 0.4 + 1.2, w[1] - 6, (w[2] + v[2]) / 2 - 2]), v], [0.6, 0.75, 0.8], f'intercapitular {i}', skin=None, a=2, b=2)
# superficial veins of the palm and the front of the forearm
MA = vr('v_mab', [pal(-9, -20, 1.9), pal(-11.5, -36, 1.9), pal(-15.5, -52, 1.9), rim(-68, -4, 2.2), rim(-90, -6, 2.3), rim(-112, -8, 2.3), rim(-134, -10, 2.3)], [0.5, 0.9, 1.05], 'median antebrachial', skip=['apo', 'pb', 'pl'])
vr('v_spv', [near(MA, (-11, -34, 5)), pal(-20, -24, 1.8), pal(-28, -8, 1.8)], [0.45, 0.35], 'palm, ulnar side', skip=['apo', 'pb'])
vr('v_spv', [near(MA, (-10, -26, 5)), pal(-2, -10, 1.8), pal(3, 4, 1.8)], [0.45, 0.35], 'palm, radial side', skip=['apo'])
vr('v_spv', [near(MA, (-13, -46, 5)), pal(0, -40, 1.8), pal(10, -35, 1.8), pal(17, -27, 1.8)], [0.5, 0.35], 'thenar')
vr('v_spv', [near(MA, (-14, -48, 5)), pal(-26, -42, 1.8), pal(-34, -34, 1.8), pal(-40, -22, 1.8)], [0.5, 0.35], 'hypothenar', skip=['pb', 'apo'])

# deep veins: a pair beside each main artery
def pair(id, art, k, r, tag, cut=(0, None), **kw):
    X, ra = TUBE[art][k]
    X, ra = X[cut[0] : cut[1]], np.asarray(ra)[cut[0] : cut[1]]
    U = unit(np.gradient(gsmooth(X, 3), axis=0))
    N_ = unit(np.cross(U, np.tile([0.0, 0.0, 1.0], (len(X), 1))))
    for s in (1, -1):
        Y = X + s * N_ * (ra + r + 0.12)[:, None]
        put(id, 'vein', route(Y[:: max(1, len(Y) // 14)], r, free=[k_ for k_ in TUBE if k_.startswith('v_')], tag=tag, step=1.5, gap=0.0, skin=0.6, **kw))


pair('v_radial', 'a_radial', 0, 0.55, 'radial pair', skip=['dio1', 'apl', 'epb', 'epl'])
pair('v_ulnar', 'a_ulnar', 0, 0.55, 'ulnar pair', skip=['fds_m', 'fdp_m', 'pq', 'fdp_small', 'apo', 'pb', 'fds_long', 'fcu'])
pair('v_dpva', 'a_dpa', 0, 0.42, 'deep arch pair', skip=['dio1', 'adp_o', 'adp_t', 'pio1', 'dio2', 'dio3', 'pio2', 'odm', 'cmc_p', 'mc_p', 'ub'])
pair('v_spva', 'a_spa', 0, 0.38, 'superficial arch pair', skip=['ub', 'pb', 'apo'])

if __name__ == '__main__':
    finish('veins')
