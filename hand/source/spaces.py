"""Deep spaces of the hand, flexor tendon zones, and the fascia that bounds them: palm septa, septa and deep layer of the extensor retinaculum,
the two thin parts of the flexor retinaculum.  Also the sesamoid of the thumb's interphalangeal joint and the watershed line of the radius.

Spaces and zones are drawn as clear films (app.js): a space is the gap between its walls, held open by a millimeter or two; a zone is a sleeve over the tendons it covers."""

import sys
from around import *
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.interpolate import RegularGridInterpolator as RG
from scipy.spatial import ConvexHull

restore('nerves', 'arteries')
B = bones()
E = {}
V = lambda k: P[k]['v']
SC = {'sp_midpalmar': (84, 142, 214), 'sp_thenar': (226, 134, 78), 'sp_parona': (104, 178, 104), 'sp_dorsal': (184, 112, 190), 'sp_carpal': (214, 92, 104), 'sp_ulnar_1': (232, 200, 84), 'sp_ulnar_2': (236, 156, 66), 'sp_ulnar_3': (160, 196, 84), 'sp_poirier': (236, 96, 170), 'sp_web': (72, 186, 186)}
MC = {i: B[n + ' metacarpal bone'][0] for i, n in enumerate(('First', 'Second', 'Third', 'Fourth', 'Fifth'))}
_sf = {}


def sd(ks, X, far=6.0):
    """signed distance to the nearest of some structures"""
    o = np.full(len(X), far)
    for k in ks:
        if k not in _sf:
            _sf[k] = Surf(V(k), P[k]['f'], 0.5)
        s = _sf[k]
        m = ((X > s.v.min(0) - far) & (X < s.v.max(0) + far)).all(1)
        if m.any():
            o[m] = np.minimum(o[m], s.q(X[m])[0])
    return o


def part(id, layer, *ms, by='model', c=None):
    v, f = merge([m[:2] for m in ms])
    E[id] = dict(layer=layer, v=v, f=f, by=by)
    c = next((a for k, a in SC.items() if id.startswith(k)), c)
    if c is not None:
        E[id]['c'] = np.repeat(np.array(c, float)[None], len(v), 0)


def relief(ks, xs, ys, side, sm=1.5):
    """height (z) of the outermost surface of structures ks over a grid, from the palm (1) or the back (-1); gaps filled from their neighbors. A function of x, y"""
    m = tri(ks)
    gx, gy = np.meshgrid(xs, ys, indexing='ij')
    o = np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, 150.0 * side)]
    p, i, _ = m.ray.intersects_location(o, np.tile([0, 0, -1.0 * side], (len(o), 1)))
    h = np.full(gx.size, -999.0)
    np.maximum.at(h, i, side * p[:, 2])
    h = h.reshape(gx.shape)
    bad = h < -900
    if bad.any():
        j = distance_transform_edt(bad, return_distances=False, return_indices=True)
        h = h[tuple(j)]
    h = side * gaussian_filter(h, sm)
    return RG((xs, ys), h, bounds_error=False, fill_value=None)


def solid(f, lo, hi, vox=0.6, tris=900, blur=0.9):
    """closed surface where f(points) is negative"""
    ax = [np.arange(a, b + vox, vox) for a, b in zip(lo, hi)]
    X = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    g = f(X.reshape(-1, 3)).reshape(X.shape[:3])
    g = gaussian_filter(np.clip(g, -3, 3), blur)
    v, t, _, _ = marching_cubes(np.pad(g, 1, constant_values=3), 0, spacing=(vox,) * 3)
    v = v - vox + np.array([a[0] for a in ax])
    v, t = orient(*clean(v, t[:, ::-1], 150))
    n, l = comps(len(v), t)
    if n > 1:
        t = t[l[t[:, 0]] == np.bincount(l[t[:, 0]]).argmax()]
        v, t = compact(v, t)
    v = smooth(v, t, 8)
    v, t = decimate(v, t, tris)
    return orient(v, t)


mc_line = lambda i, y: np.interp(y, *(lambda v, s: (s, [v[np.abs(v[:, 1] - a) < 2][:, 0].mean() for a in s]))(MC[i], np.linspace(MC[i][:, 1].min() + 2, MC[i][:, 1].max() - 2, 12)))
neck = {i: fp(i, joints(i)[0] - 8, 0, 0) for i in range(1, 5)}
far_y = lambda x: np.interp(x, [neck[i][0] for i in (4, 3, 2, 1)], [neck[i][1] for i in (4, 3, 2, 1)])
GX, GY = np.arange(-54, 26, 1.0), np.arange(-44, 26, 1.0)


def gap(roof, floor, edge, lo, hi, least=1.1, most=4.0, **kw):
    """the space between two surfaces z = roof(x, y) and z = floor(x, y), inside edge(x, y) < 0"""

    def f(X):
        a, b = roof(X[:, :2]) - 0.3, floor(X[:, :2]) + 0.25
        g = np.hypot(*[(floor(X[:, :2] + e) - floor(X[:, :2] - e)) / 2 for e in ([1.0, 0], [0, 1.0])])
        w = np.sqrt(1 + np.minimum(g, 3) ** 2)  # keep the same thickness where the floor is steep
        a = np.clip(a, b + least * w, b + most * w)
        return np.maximum(np.maximum(X[:, 2] - a, b - X[:, 2]) / w, edge(X[:, 0], X[:, 1]))

    return solid(f, lo, hi, **kw)


# ---------- deep spaces of the palm: under the flexor tendons, on the interossei and adductor, on either side of a septum from the third metacarpal
inter = ['pio1', 'pio2', 'pio3', 'dio1', 'dio2', 'dio3', 'dio4', *[n + ' metacarpal bone' for n in ('Second', 'Third', 'Fourth', 'Fifth')]]
flex = ['ub', *[f'{a}_{b}' for a in ('fdp', 'fds') for b in ('index', 'long', 'ring', 'small')], 'lum1', 'lum2', 'lum3', 'lum4']
roof = relief(flex, GX, GY, -1)
floor = relief([*inter, 'adp_t', 'adp_o'], GX, GY, 1)
part('sp_midpalmar', 'space', gap(roof, floor, lambda x, y: np.max([x - mc_line(2, y) + 0.6, mc_line(4, y) + 2.5 - x, y - far_y(x), -33.0 - y], 0), (-48, -34, -24), (4, 18, 6)))
then = relief(['rb', 'fpl', 'fpb_s', 'lum1', 'fdp_index', 'op'], GX, GY, -1)
bord = lambda y: np.interp(y, [-32, -20, -8, 4, 16], [7.0, 13.0, 17.0, 17.5, 15.0])  # where the thenar muscles end and the first web begins
soft = relief([*inter, 'adp_t', 'adp_o'], GX, GY, 1, 3.0)
part('sp_thenar', 'space', gap(then, soft, lambda x, y: np.max([mc_line(2, y) + 0.6 - x, x - bord(y), y - far_y(x), -31.0 - y], 0), (-12, -33, -24), (24, 22, 10)))
# ---------- Parona's space: in the forearm, between the deep flexors and pronator quadratus
FX, FY = np.arange(-50, 14, 1.0), np.arange(-112, -56, 1.0)
r5 = relief(['fdp_index', 'fdp_long', 'fdp_ring', 'fdp_small', 'fdp_m', 'fpl', 'fpl_m'], FX, FY, -1)
f5 = relief(['pq', 'Radius', 'Ulna'], FX, FY, 1)
pq = V('pq')
_ys = np.linspace(pq[:, 1].min() + 2, pq[:, 1].max() - 2, 10)
_lo = [pq[np.abs(pq[:, 1] - a) < 2][:, 0].min() + 2.5 for a in _ys]
_hi = [pq[np.abs(pq[:, 1] - a) < 2][:, 0].max() - 2.5 for a in _ys]
part('sp_parona', 'space', gap(r5, f5, lambda x, y: np.max([np.interp(y, _ys, _lo) - x, x - np.interp(y, _ys, _hi), y + 70.0, pq[:, 1].min() + 3 - y], 0), (-50, -112, -42), (12, -66, -4), most=3.2))
# ---------- dorsal subaponeurotic space: between the extensor tendons and the fascia on the interossei
ext = relief(['edc_index', 'edc_long', 'edc_ring', 'edc_small', 'ei', 'edm', 'junct_index_long', 'junct_long_ring', 'junct_ring_small'], GX, GY, 1, 2.0)
back = relief(inter, GX, GY, -1)


def dorsal(X):
    a, b = back(X[:, :2]) - 0.25, ext(X[:, :2]) + 0.3
    g = np.hypot(*[(back(X[:, :2] + e) - back(X[:, :2] - e)) / 2 for e in ([1.0, 0], [0, 1.0])])
    w = np.sqrt(1 + np.minimum(g, 3) ** 2)
    b = np.clip(b, a - 2.4 * w, a - 1.4 * w)
    x, y = X[:, 0], X[:, 1]
    return np.max([(X[:, 2] - a) / w, (b - X[:, 2]) / w, x - mc_line(1, y) - 2.5, mc_line(4, y) - 2.5 - x, y - far_y(x) + 2, -36.0 - y], 0)


part('sp_dorsal', 'space', solid(dorsal, (-50, -38, -36), (14, 18, -6), vox=0.5, tris=1400))
# ---------- web spaces: the fat between the finger bases, where the common nerve and artery divide
for i in (1, 2, 3):
    m1, m2 = joints(i)[0], joints(i + 1)[0]
    w_ = {1: 6.0, 2: 9.5, 3: 10.0}[i]
    c = (fp(i, m1 + w_, -10.0, 1.0) + fp(i + 1, m2 + w_, 10.0, 1.0)) / 2
    k = FL[i].k(m1 + w_)
    u, q = FL[i].U[k] + FL[i + 1].U[FL[i + 1].k(m2 + w_)], FL[i].Q[k]
    u = unit(u)
    q = unit(q - (q @ u) * u)
    r = np.cross(u, q)
    near_ = [s for s in NAMES if s.endswith((IX[i], IX[i + 1])) and not s.startswith(('edc', 'fdp', 'junct', 'dtml'))] + [f'dtml_{IX[i]}_{IX[i + 1]}', 'nat', 'Proximal phalanx of ' + {1: 'second', 2: 'third', 3: 'fourth'}[i] + ' finger of hand', 'Proximal phalanx of ' + {1: 'third', 2: 'fourth', 3: 'fifth'}[i] + ' finger of hand']
    near_ = [s for s in near_ if s in P]

    def web(X):
        d = X - c
        e = np.sqrt((d @ u / 11.0) ** 2 + (d @ r / 9.0) ** 2 + (d @ q / 11.5) ** 2)
        f = (e - 1) * 9.0
        m = f < 2
        f[m] = np.max([f[m], SK.q(X[m])[0] + 1.6, 0.35 - sd(near_, X[m])], 0)
        return f

    part(f'sp_web_{IX[i]}_{IX[i + 1]}', 'space', solid(web, c - 13, c + 13, tris=700))
# ---------- carpal tunnel: under the flexor retinaculum, on the carpal bones and palmar ligaments; the flexor carpi radialis has its own tunnel
CX, CY = np.arange(-40, 18, 0.8), np.arange(-66, -28, 0.8)
carp = ['Scaphoid bone', 'Lunate bone', 'Triquetrum bone', 'Pisiform bone', 'Trapezium bone', 'Trapezoid bone', 'Capitate bone', 'Hamate bone', 'Third metacarpal bone', 'Second metacarpal bone', 'Fourth metacarpal bone', 'rsc', 'lrl', 'srl', 'uc', 'ul', 'ut', 'sc', 'tqc', 'tqh', 'ch', 'tdc', 'tt', 'cmc_p', 'pisohamate']
under, bed = relief(['tcl'], CX, CY, -1, 0.8), relief(carp, CX, CY, 1, 0.8)
tc = V('tcl')


def tunnel(X):
    x, y = X[:, 0], X[:, 1]
    f = np.max([X[:, 2] - under(X[:, :2]) + 0.2, bed(X[:, :2]) + 0.2 - X[:, 2], tc[:, 1].min() + 0.5 - y, y - np.interp(x, [-24, -14, -4, 4], [-43, -40, -36.5, -35.5]), -28.5 - x, x - 6.5], 0)
    m = f < 1
    f[m] = np.maximum(f[m], 0.15 - sd(['fcrs'], X[m]))
    return f


part('sp_carpal', 'space', solid(tunnel, (-32, -63, -20), (10, -32, 6), tris=1100))
# ---------- ulnar tunnel, by zones (Gross and Gelberman 1985): 1 up to where the nerve divides, 2 round its deep branch, 3 round its superficial branch
path = lambda k, n=0: TUBE[k][n][0]
along = lambda X, a, b: (lambda s: X[(s >= a) & (s <= b)])(np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
UN, UA_ = path('n_ulnar'), path('a_ulnar')
div = UN[-1]


def tube_space(*lines, r=2.7):
    T = cKDTree(np.vstack([np.stack([np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(l)), l[:, j]) for j in range(3)], 1) for l in lines]))

    def f(X):
        d = T.query(X)[0] - r
        m = d < 1
        d[m] = np.max([d[m], SK.q(X[m])[0] + 1.5, 0.15 - sd(['tcl', 'Pisiform bone', 'Hamate bone', 'pisohamate', 'fcu'], X[m])], 0)
        return d

    A = np.vstack(lines)
    return solid(f, A.min(0) - r - 1.5, A.max(0) + r + 1.5, vox=0.5, tris=500)


part('sp_ulnar_1', 'space', tube_space(UN[(UN[:, 1] > -59) & (UN[:, 1] < div[1] - 0.2)], UA_[(UA_[:, 1] > -59) & (UA_[:, 1] < div[1] - 0.2)]))
part('sp_ulnar_2', 'space', tube_space(along(path('n_ulnar_deep'), 1.8, 13), r=2.4))
part('sp_ulnar_3', 'space', tube_space(along(path('n_ulnar_sup'), 1.2, 14), UA_[(UA_[:, 1] > div[1] + 1.2) & (UA_[:, 1] < div[1] + 13)], r=2.4))
# ---------- space of Poirier: the thin part of the palmar capsule over the joint of the lunate and capitate, between the two ligament arches
wl = ['rsc', 'lrl', 'srl', 'uc', 'ul']
bed2 = relief(['Lunate bone', 'Capitate bone', 'Scaphoid bone', 'Hamate bone', 'Triquetrum bone'], CX, CY, 1, 0.8)
_w = tri(wl)


def poirier():
    gx, gy = np.meshgrid(np.arange(-26, 2, 0.4), np.arange(-68, -48, 0.4), indexing='ij')
    o = np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, 90.0)]
    hit_ = _w.ray.intersects_any(o, np.tile([0, 0, -1.0], (len(o), 1))).reshape(gx.shape)
    cap_ = tri(['Lunate bone', 'Capitate bone']).ray.intersects_any(o, np.tile([0, 0, -1.0], (len(o), 1))).reshape(gx.shape)
    from scipy.ndimage import label, binary_erosion

    free = ~hit_ & (np.hypot((gx + 14.0) / 6.5, (gy + 58.0) / 4.6) < 1)
    l, n = label(free)
    k = l[np.hypot(gx + 14.5, gy + 57.5).argmin() // gx.shape[1], np.hypot(gx + 14.5, gy + 57.5).argmin() % gx.shape[1]]
    k = k or np.bincount(l[l > 0]).argmax()
    m = l == k
    d = distance_transform_edt(~m, sampling=0.4) - distance_transform_edt(m, sampling=0.4)
    print('web', [round(volume(E[k]['v'], E[k]['f']) / 1000, 2) for k in E if 'web' in k], 'ml; space of Poirier', m.sum() * 0.16, 'square mm, center', gx[m].mean().round(1), gy[m].mean().round(1))
    return RG((gx[:, 0], gy[0]), gaussian_filter(d, 1.0), bounds_error=False, fill_value=5)


pz = poirier()
part('sp_poirier', 'space', solid(lambda X: np.max([pz(X[:, :2]) + 0.1, X[:, 2] - bed2(X[:, :2]) - 1.3, bed2(X[:, :2]) + 0.2 - X[:, 2]], 0), (-26, -66, -20), (0, -48, 0), vox=0.45, tris=400))

# ---------- zones of the flexor tendons.  Zone 1 in three parts by the A4 pulley (Moiemen and Elliot 2000), zone 2 in four, 2C being the part under A2 (Moriya 2017)
ZC = {'1a': (246, 190, 96), '1b': (240, 160, 84), '1c': (226, 128, 74), '2a': (126, 196, 140), '2b': (84, 176, 168), '2c': (58, 140, 190), '2d': (112, 124, 206), '3': (176, 128, 206), '4': (216, 126, 176), '5': (176, 160, 140)}


def sleeve(d, x0, x1, off=1.95, ang=64):
    G = d.wrap(d.sf, off, ang, n=33, sx=2.4)
    return d.patch(G, x0, x1, t=0.45, nu=17, edge=0.0)


for i in range(1, 5):
    d = D[i]
    m, p, q = joints(i)
    L1, L2 = p - m, q - p
    a2, a4 = (m + 0.18 * L1, m + 0.55 * L1), (p + 0.25 * L2, p + 0.51 * L2)
    cuts = [('1a', q + 1.8, q + 7.5), ('1b', a4[1], q + 1.8), ('1c', sum(a4) / 2, a4[1]), ('2a', p + 5.0, sum(a4) / 2), ('2b', a2[1], p + 5.0), ('2c', *a2), ('2d', m - 13.0, a2[0])]
    for z, x0, x1 in cuts:
        part(f'zn_{z}_{IX[i]}', 'zone', sleeve(d, x0 + 0.15, x1 - 0.15), c=ZC[z])
d = D[0]
m, p, _ = joints(0)
part('zn_t1', 'zone', sleeve(d, p + 0.15, p + 9.0), c=ZC['1b'])
part('zn_t2', 'zone', sleeve(d, m - 3.6, p - 0.15), c=ZC['2c'])
fplv = V('fpl')
_st = lambda X: FL[0].x[cKDTree(FL[0].C).query(X)[1]]
part('zn_t3', 'zone', solid(lambda X: (lambda f: (f.__setitem__(f < 2, np.maximum(f[f < 2], _st(X[f < 2]) - (m - 3.9))), f)[1])(np.maximum(sd(['fpl'], X) - 1.7, -33.0 - X[:, 1])), (-4, -36, -10), (36, 4, 22), vox=0.7, tris=700), c=ZC['3'])


def plate(ks, prox, dist, off, t=0.5, rows=26, cols=23, xs=GX, ys=GY, side=1, sm=1.5, under=()):
    """a sheet over structures ks between two lines given in the plane of the palm"""
    h = relief(ks, xs, ys, side, sm)
    a, b = (np.stack([np.interp(np.linspace(0, 1, cols), np.linspace(0, 1, len(l)), np.array(l, float)[:, j]) for j in (0, 1)], 1) for l in (prox, dist))
    w = np.linspace(0, 1, rows)[:, None, None]
    G = a[None] * (1 - w) + b[None] * w
    z = h(G.reshape(-1, 2)).reshape(rows, cols) + side * off
    for k in under:  # stay beneath these
        o = np.c_[G.reshape(-1, 2), np.full(G.size // 2, -90.0)]
        p, i, _ = tri([k]).ray.intersects_location(o, np.tile([0, 0, 1.0], (len(o), 1)))
        lid = np.full(len(o), 99.0)
        np.minimum.at(lid, i, p[:, 2] - t / 2 - 0.1)
        z = np.minimum(z, lid.reshape(rows, cols))
        z = np.minimum(z, gaussian_filter(z, 0.8))
    return sheet(np.dstack([G, z]), t, 0.0)


start = [fp(i, joints(i)[0] - 13.4, s, 0)[:2] for i, s in ((4, -5.5), (4, 5.0), (3, -5.0), (3, 5.0), (2, -5.0), (2, 5.0), (1, -5.0), (1, 5.5))]
part('zn_3', 'zone', plate([*flex], [(-25, -35.5), (-14, -33.5), (-4, -32.5)], start, 0.9), c=ZC['3'])
part('zn_4', 'zone', plate(['tcl', 'pl'], [(-25.5, -60.0), (-14, -60.6), (-3, -60.6)], [(-25.0, -36.5), (-14, -34.5), (-4, -33.5)], 0.45, xs=CX, ys=CY), c=ZC['4'])
part('zn_5', 'zone', plate(['fds_index', 'fds_long', 'fds_ring', 'fds_small', 'fcr', 'pl', 'fds_m'], [(-38, -104), (-27, -104), (-16, -104)], [(-25.5, -61.2), (-14, -61.8), (-3, -61.8)], 0.6, xs=FX, ys=FY, rows=40), c=ZC['5'])

# ---------- septa of Legueu and Juvara: on each side of the flexor tendons of each finger, from the transverse fibers of the palmar aponeurosis down to the volar plate (Bilderback and Rayan 2004)
for i in range(1, 5):
    d = D[i]
    m = joints(i)[0]
    ms = []
    G = d.wrap(d.sf, 1.35, 58, n=33, sx=2.4)
    for s, back_ in ((1, 15.0), (-1, 12.5)):  # the radial ones are the longer
        xs = np.linspace(m - back_, m + 0.5, 15)
        sec = np.stack([np.stack([np.interp(xs, d.x, G[:, a, j]) for j in (0, 1)], 1) for a in range(33)], 1)
        bone = np.stack([np.interp(xs, d.x, d.bone_at([s * 52])[:, 0, j]) for j in (0, 1)], 1)
        side_ = np.array([(s * q_[:, 0]).max() for q_ in sec]) + 0.15
        side_ = gsmooth(side_[:, None], 2)[:, 0]
        top = np.array([q_[:, 1].max() for q_ in sec]) + 0.1
        t = np.linspace(0, 1, 9)
        deep_ = np.interp(xs, [m - back_, m - back_ + 5, m + 0.5], [0.55, 0.9, 1.0])  # shallow where they begin, down to the volar plate at the joint
        rows = []
        for a in range(len(xs)):
            y = top[a] + (bone[a, 1] + 0.4 - top[a]) * deep_[a] * t
            x = side_[a] + (np.abs(bone[a, 0]) + 0.3 - side_[a]) * np.clip((t - 0.55) / 0.45, 0, 1) ** 1.5 * deep_[a]
            rows.append(np.c_[s * np.maximum(x, side_[a] - 1.2), y])
        ms.append(sheet(d.lift3(xs, gaussian_filter(np.array(rows), (1, 0.6, 0), mode='nearest')), 0.4, 0.8))
    part(f'slj_{IX[i]}', 'fascia', *ms)

# ---------- extensor retinaculum: six septa down to the bone, and a deep layer under the three ulnar compartments (Taleisnik 1984)
er = trimesh.Trimesh(V('er'), P['er']['f'], process=False)
O_ = np.vstack([B['Radius'][0], B['Ulna'][0]])
O_ = O_[np.abs(station(O_) + 6) < 3]
c0 = O_.mean(0)
c0 = c0 - station(c0[None])[0] * RA
e1 = unit(np.array([1.0, 0, 0]) - RA[0] * RA)
e2 = np.cross(e1, RA)
e2 = e2 if e2[2] < 0 else -e2  # dorsal
CO = [['apl', 'epb'], ['ecrl', 'ecrb'], ['epl'], ['edc_index', 'edc_long', 'edc_ring', 'edc_small', 'ei'], ['edm'], ['ecu']]
bm = tri(['Radius', 'Ulna', 'drul', 'tfcc', 'drc', 'Lunate bone', 'Triquetrum bone', 'Scaphoid bone'])


def polar_cut(s):
    """angles covered by each compartment at station s: 0 radial, 90 dorsal, 180 ulnar"""
    o = c0 + s * RA
    r = []
    for c in CO:
        q = np.vstack([slice_pts(V(k), P[k]['f'], o, RA) for k in c]) - o
        if not len(q):
            q = np.vstack([slice_pts(V(k + '_m'), P[k + '_m']['f'], o, RA) for k in c if k + '_m' in P]) - o
        a = np.degrees(np.arctan2(q @ e2, q @ e1))
        r.append((a.min(), a.max()))
    return o, np.array(r)


def out(m, o, a, last=True):
    a = np.radians(a)
    k = np.cos(a) * e1 + np.sin(a) * e2
    l = m.ray.intersects_location([o], [k])[0]
    if not len(l):
        return np.nan, k
    t = (l - o) @ k
    return (t.max() if last else t.min()), k


st_ = np.arange(-20.0, 9.1, 1.0)
cutq = [polar_cut(s) for s in st_]


def ring_(c, o):
    """outline of a compartment's tendons in the plane of section (radial, dorsal), as dense points"""
    q = np.vstack([slice_pts(V(k), P[k]['f'], o, RA) for k in c]) - o
    if len(q) < 4:
        q = np.vstack([slice_pts(V(k + '_m'), P[k + '_m']['f'], o, RA) for k in c if k + '_m' in P]) - o
    q = np.c_[q @ e1, q @ e2]
    h = q[ConvexHull(q).vertices]
    return np.vstack([h + (np.roll(h, -1, 0) - h) * t for t in np.linspace(0, 1, 9)[:-1]])


def hit_from(m, o, x, k):
    l = m.ray.intersects_location([o + x[0] * e1 + x[1] * e2], [k[0] * e1 + k[1] * e2])[0]
    return np.linalg.norm(l - (o + x[0] * e1 + x[1] * e2), axis=1).min() if len(l) else np.nan


ms = []
for j in range(6):
    mid, way = [], []
    for s, (o, r) in zip(st_, cutq):
        if j == 0:  # on the palmar side of the first compartment
            a = np.radians(r[0, 0] - 7)
            k = np.array([np.cos(a), np.sin(a)])
            x = out(bm, o, r[0, 0] - 7)[0]
            mid.append(k * (x + 1.0))
        else:
            A_, B_ = ring_(CO[j - 1], o), ring_(CO[j], o)
            d_, i_ = cKDTree(B_).query(A_)
            n_ = d_.argsort()[:5]
            pa, pb = A_[n_].mean(0), B_[i_[n_]].mean(0)
            w = A_.mean(0) - B_.mean(0) if np.linalg.norm(pb - pa) < 0.3 else pa - pb
            k = unit(np.array([-w[1], w[0]]))
            k = k if k @ (pa + pb) > 0 else -k
            mid.append((pa + pb) / 2)
        way.append(k)
    mid, way = gsmooth(np.array(mid), 1.5), unit(gsmooth(np.array(way), 2.5))
    Gs = []
    for x, k, (o, _) in zip(mid, way, cutq):
        up, dn = hit_from(er, o, x, k), hit_from(bm, o, x, -k)
        if up + dn < 9:  # the retinaculum runs obliquely: each septum is as long as its part of it
            Gs.append([o + (x[0] + k[0] * t) * e1 + (x[1] + k[1] * t) * e2 for t in np.linspace(-dn + 0.05, up + 0.15, 5)])
    print('septum', j + 1, 'rows', len(Gs), 'height', np.round([np.linalg.norm(g[-1] - g[0]) for g in Gs][::4], 1))
    if len(Gs) > 4:
        ms.append(sheet(gaussian_filter(np.array(Gs), (1.0, 0, 0), mode='nearest'), 0.5, 0.0))
part('ers', 'fascia', *ms)
G = []
for s, (o, r) in zip(st_, cutq):
    if not -8.5 < s < 6.5:
        continue
    f = np.linspace((r[2, 1] + r[3, 0]) / 2, r[5, 1] + 4, 25)
    h = np.array([out(bm, o, a)[0] for a in f])
    g = np.isfinite(h)
    h = np.interp(f, f[g], h[g])
    G.append([o + out(bm, o, a)[1] * (t + 0.45) for a, t in zip(f, h)])
part('erd', 'fascia', sheet(gaussian_filter(np.array(G), (1.5, 1.2, 0), mode='nearest'), 0.4, 0.8))

# ---------- flexor retinaculum: the thin part before the transverse carpal ligament and the aponeurosis between the thenar and hypothenar muscles beyond it (Cobb 1993)
P['n_median'] = NV.get('n_median') or load('nerves')[0]['n_median']
part('frp', 'fascia', plate(['fds_index', 'fds_long', 'fds_ring', 'fds_small', 'fcrs', 'n_median', 'tcl'], [(-28.5, -74), (-16, -75), (-1, -76)], [(-26.5, -60.2), (-14, -60.2), (-1, -61)], 0.45, 0.45, xs=FX, ys=FY, rows=16, sm=1.0, under=['pl']))
part('frd', 'fascia', plate(['tcl', 'ub', 'n_median'], [(-22.5, -42.5), (-14, -40.5), (-4, -36.8)], [(-22.0, -32.0), (-14, -30.2), (-5.5, -30.2)], 0.35, 0.45, xs=CX, ys=np.arange(-66, -24, 0.8), rows=12, sm=1.0))

# ---------- sesamoid in the volar plate of the thumb's interphalangeal joint (seen in 75% of hands on tomosynthesis, Koo 2017)
pl = V('vp_ip_thumb')
d = D[0]
ip = joints(0)[1]
c = fp(0, ip - 0.6, 0, 0)
k = FL[0].k(ip - 0.6)
h = ((pl - c) @ FL[0].Q[k])[(np.abs((pl - c) @ FL[0].U[k]) < 1.2) & (np.abs((pl - c) @ FL[0].R[k]) < 1.5)]
c = c + FL[0].Q[k] * (h.max() - 0.35)
s_ = trimesh.creation.icosphere(subdivisions=2)
q = s_.vertices * [2.1, 1.35, 1.0]
part('ses_ip', 'bone', (c + q[:, :1] * FL[0].R[k] + q[:, 1:2] * FL[0].U[k] + q[:, 2:] * FL[0].Q[k], np.array(s_.faces)))

# ---------- watershed line: the ridge where the palmar face of the radius turns toward the joint (Imatani 2012)
pr = unit(np.array([0, 0, 1.0]) - RA[2] * RA)
rm = tri(['Radius'])
W_ = []
for x in np.linspace(-20.5, 4.0, 26):
    ys = np.arange(-86, -62, 0.4)
    l, i, _ = rm.ray.intersects_location(np.c_[np.full(len(ys), x), ys, np.full(len(ys), 90.0)], np.tile([0, 0, -1.0], (len(ys), 1)))
    z = np.full(len(ys), -99.0)
    np.maximum.at(z, i, l[:, 2])
    g = z > -60
    X = np.c_[np.full(g.sum(), x), ys[g], z[g]]
    h = X @ pr
    st = station(X)
    top_ = st > st.max() - 11
    W_.append(X[top_][h[top_].argmax()])
W_ = np.array(W_)
W_ = spline(gsmooth(W_, 3.0), 60)
rs = Surf(*B['Radius'], 0.3)
dd, kk = rs.q(W_)
nn = unit(gsmooth(rs.n[kk], 2))
W_ = W_ - dd[:, None] * rs.n[kk]
part('wl', 'landmark', sweep(W_ + nn * 0.15, nn, 0.55, 0.28, 8, (1, 1), power=2.0), c=(24, 92, 168))
print('watershed line: mm proximal to the end of the radius', np.round(-station(W_[::12]), 1))

if __name__ == '__main__':
    bad = [k for k, o in E.items() if len(rim(o['f'])) or not np.isfinite(o['v']).all()]
    for k, o in E.items():
        if o['layer'] != 'zone':
            print(f"{k:22s} faces {len(o['f']):5d} volume {volume(o['v'], o['f']) / 1000:6.2f} ml size {np.ptp(o['v'], axis=0).round(0)} center {o['v'].mean(0).round(0)}")
    print(len(E), 'parts', sum(len(o['f']) for o in E.values()), 'triangles; not closed or not finite:', bad)
    dump('spaces', E)
