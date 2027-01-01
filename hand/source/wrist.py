"""Wrist, distal radioulnar and thumb-base ligaments, modelled on these bones.
Attachments follow Berger and Landsmeer 1990, Berger 1996 and 2001 (palmar and interosseous), Viegas 1999 (dorsal), Ladd 2012 (thumb base)."""

import pickle, trimesh
from scipy.ndimage import gaussian_filter
from shape import *

B = bones()
W_ = {}
SF = {
    k: Surf(*B[k], step=0.3)
    for k in (
        'Radius',
        'Ulna',
        'Scaphoid bone',
        'Lunate bone',
        'Triquetrum bone',
        'Pisiform bone',
        'Trapezium bone',
        'Trapezoid bone',
        'Capitate bone',
        'Hamate bone',
        'First metacarpal bone',
        'Second metacarpal bone',
    )
}
SH = dict(
    R='Radius',
    U='Ulna',
    S='Scaphoid bone',
    L='Lunate bone',
    T='Triquetrum bone',
    P='Pisiform bone',
    Tm='Trapezium bone',
    Td='Trapezoid bone',
    C='Capitate bone',
    H='Hamate bone',
    M1='First metacarpal bone',
    M2='Second metacarpal bone',
)
TM = {k: trimesh.Trimesh(*B[SH[k]], process=False) for k in SH}


def on(b, x, y, side, lift=0.25):
    """surface point of bone b under (x, y), seen from the palm (side +1) or the back (side -1)"""
    loc = TM[b].ray.intersects_location([[x, y, 120.0 * side]], [[0, 0, -1.0 * side]])[0]
    if len(loc):
        p = loc[np.argmax(loc[:, 2] * side)]
    else:
        v = TM[b].vertices
        p = v[np.argmin((v[:, 0] - x) ** 2 + (v[:, 1] - y) ** 2 - 0.15 * side * v[:, 2])]
    return np.array(p) + [0, 0, lift * side]


def near(b, *p, lift=0.2):
    s = SF[SH[b]]
    i = s.t.query(p)[1]
    return s.p[i] + s.n[i] * lift


def edge(b, p, q, side, n=7):
    return np.array([on(b, *(np.array(p) * (1 - t) + np.array(q) * t), side) for t in np.linspace(0, 1, n)])


def edge3(b, p, q, n=7):
    return np.array([near(b, *(np.array(p) * (1 - t) + np.array(q) * t)) for t in np.linspace(0, 1, n)])


def settle(G, ob, gap, it=3):
    """last clearance pass: lift only what still touches bone, and spread the lift a little"""
    G = G.copy()
    sh = G.shape
    for _ in range(it):
        d, n = ob.q(G.reshape(-1, 3))
        m = np.clip(gap - d, 0, 1.5).reshape(sh[:2])
        if m.max() < 0.03:
            break
        k = np.maximum(m, gaussian_filter(m, 1.0))
        G = G + n.reshape(sh) * k[..., None]
    return G


def band(id, A, C, over, t, gap=None, via=None, rows=None, sm=0.8, edge_=1.0, th=None, waist=0.14):
    ob = Obst([SF[SH[k]] for k in over])
    G = taut(A, C, ob, (gap if gap is not None else t / 2 + 0.1), rows=rows, it=140, via=via)
    G = np.stack([gsmooth(G[:, j], sm) for j in range(G.shape[1])], 1)
    G = settle(G, ob, (t if th is None else 0.8) / 2 + 0.06)
    w = 1 - waist * np.sin(np.pi * np.linspace(0, 1, len(G)))[:, None, None]
    m = G.mean(1, keepdims=True)
    G = settle(m + (G - m) * w, ob, (t if th is None else 0.8) / 2 + 0.06)
    T_ = t if th is None else th(G.shape)
    W_[id] = dict(layer='ligament', v=None, f=None, by='model')
    W_[id]['v'], W_[id]['f'] = sheet(G, T_, edge_)
    return G


P_, D_ = 1, -1
# ---- distal radioulnar joint
PR = band('prul', edge3('R', (-24.2, -73.0, -15.5), (-23.8, -69.2, -17.5)), edge3('U', (-35.6, -67.0, -25.5), (-34.6, -63.6, -26.8)), 'UR', 1.1, rows=16)
DR = band('drul', edge3('R', (-23.2, -70.0, -36.0), (-22.4, -66.2, -34.0)), edge3('U', (-36.6, -67.2, -33.4), (-35.4, -63.8, -32.0)), 'UR', 1.1, rows=14)
band(
    'tfcc',
    edge3('R', (-23.4, -69.2, -17.5), (-22.3, -66.2, -34.6), 13),
    edge3('U', (-33.2, -66.4, -25.4), (-34.6, -65.0, -32.0), 13),
    'U',
    0.8,
    gap=0.55,
    rows=12,
    waist=0,
    edge_=0,
    th=lambda s: 0.55 + 0.55 * np.abs(np.linspace(-1, 1, s[1]))[None].repeat(s[0], 0) ** 1.5,
)
# ---- palmar radiocarpal
band(
    'rsc',
    edge('R', (7.0, -64.6), (1.8, -69.4), P_),
    edge('C', (-5.8, -50.6), (-10.6, -56.4), P_),
    'RSCL',
    1.0,
    gap=0.95,
    via=[[on('S', x, y, 1, 1.0) for x, y in zip(np.linspace(3.2, -3.4, 7), np.linspace(-58.2, -62.6, 7))]],
)
band(
    'lrl',
    edge('R', (1.0, -70.0), (-5.6, -71.0), P_),
    edge('L', (-15.8, -57.6), (-20.4, -63.6), P_),
    'RSL',
    1.0,
    gap=0.85,
    via=[[on('S', x, y, 1, 0.9) for x, y in zip(np.linspace(-5.5, -10.5, 7), np.linspace(-62.6, -66.2, 7))]],
)
band('srl', edge('R', (-12.6, -71.0), (-22.4, -71.4), P_, 9), edge('L', (-17.0, -64.6), (-25.4, -64.4), P_, 9), 'RL', 0.9, rows=9)
# ---- ulnocarpal: from the palmar radioulnar ligament, not the ulna itself
r = lambda u: PR[int(round(u * (len(PR) - 1))), -2] + np.array([0, 0.3, 0.35])
pe = lambda a, b, n=7: np.array([r(u) for u in np.linspace(a, b, n)])
band('ul', pe(0.10, 0.38), edge('L', (-23.6, -61.0), (-27.4, -62.6), P_), 'LU', 0.8, rows=10)
band('ut', pe(0.56, 0.90), edge('T', (-27.8, -57.2), (-32.6, -59.0), P_), 'LTU', 0.8, rows=11)
band(
    'uc',
    pe(0.64, 0.34) + [0, 0, 0.8],
    edge('C', (-13.2, -52.6), (-11.6, -57.4), P_),
    'LTCUH',
    0.8,
    gap=1.35,
    rows=22,
    via=[[on('L', x, y, 1, 1.4) for x, y in zip(np.linspace(-24.4, -22.4, 7), np.linspace(-56.6, -61.0, 7))]],
)
# ---- palmar midcarpal
band('stt', edge('S', (6.8, -59.6), (0.2, -57.4), P_), edge('Tm', (8.6, -52.6), (1.8, -49.8), P_), ['S', 'Tm', 'Td'], 0.9, rows=12, gap=0.7)
band('sc', edge('S', (-0.8, -53.6), (-2.6, -59.0), P_), edge('C', (-5.4, -48.2), (-7.8, -53.2), P_), 'SC', 0.9, rows=8, gap=0.6)
band('tqc', edge('T', (-26.4, -54.6), (-25.6, -57.8), P_), edge('C', (-13.6, -48.8), (-12.8, -52.6), P_), 'TCHL', 0.8, rows=13, gap=0.55)
band('tqh', edge('T', (-28.2, -50.0), (-26.6, -54.2), P_), edge('H', (-22.6, -49.6), (-20.8, -52.6), P_), 'TH', 0.8, rows=8, gap=0.5)


# ---- interosseous ligaments of the proximal row: C-shaped, palmar round the proximal edge to dorsal
def cee(id, a, b, c, da, db, fan, th, inset=0.0, rows=6):
    """a, b bones; c point inside the joint; da, db offsets of the two attachment lines; fan: angles from palmar (0) through proximal (90) to dorsal (180)"""
    L = []
    for k, dx in ((a, da), (b, db)):
        o = np.asarray(c, float) + dx
        q = []
        for w in np.radians(fan):
            d = np.array([0, -np.sin(w), np.cos(w)])
            loc = TM[k].ray.intersects_location([o], [d])[0]
            q.append(loc[np.argmax((loc - o) @ d)] + 0.2 * d if len(loc) else [np.nan] * 3)
        q = np.array(q)
        g = np.isfinite(q[:, 0])
        q = np.stack([np.interp(fan, np.array(fan)[g], q[g, j]) for j in range(3)], 1)
        L.append(gsmooth(q, 1.0))
    ob = Obst([SF[SH[a]], SF[SH[b]]])
    G = taut(L[0], L[1], ob, 0.45, rows=rows, it=60)
    G = np.stack([gsmooth(G[:, :, j], 0.7) for j in range(3)], 2)
    G = np.stack([gaussian(G[..., j]) for j in range(3)], -1)
    t = np.interp(fan, *th)[None].repeat(rows, 0)
    W_[id] = dict(layer='ligament', by='model')
    W_[id]['v'], W_[id]['f'] = sheet(G, t, 0.8)
    return G


from scipy.ndimage import gaussian_filter

gaussian = lambda a: gaussian_filter(a, (0.3, 1.0), mode='nearest')
cee(
    'sl',
    'S',
    'L',
    (-14.6, -60.6, -20.5),
    np.array([2.4, 0, 0]),
    np.array([-2.4, 0, 0]),
    np.linspace(18, 162, 25),
    ([0, 50, 90, 125, 180], [0.9, 0.8, 0.8, 1.5, 1.7]),
)
cee(
    'lt',
    'L',
    'T',
    (-27.2, -57.4, -20.0),
    np.array([1.8, -1.4, 0]),
    np.array([-2.0, 1.4, 0]),
    np.linspace(18, 162, 25),
    ([0, 50, 90, 130, 180], [1.5, 1.3, 0.8, 0.8, 0.9]),
)
# ---- dorsal
band(
    'drc',
    edge('R', (-6.6, -65.2), (-20.6, -67.0), D_, 9),
    edge('T', (-26.6, -52.6), (-30.6, -57.4), D_, 9),
    'RLTSU',
    1.0,
    gap=0.75,
    rows=20,
    via=[[on('L', x, y, -1, 0.9) for x, y in zip(np.linspace(-17.0, -26.0, 9), np.linspace(-58.8, -64.6, 9))]],
)
band(
    'dic',
    edge('T', (-27.4, -49.6), (-29.6, -55.0), D_),
    edge('Td', (0.6, -47.4), (4.4, -49.6), D_),
    ['L', 'T', 'S', 'C', 'H', 'Td', 'Tm'],
    1.0,
    gap=0.8,
    rows=34,
    sm=1.4,
    via=[
        [on('L' if x < -13.6 else 'S', x, y, -1, 0.9) for x, y in zip(np.full(7, xx), np.linspace(*yy, 7))]
        for xx, yy in ((-19.0, (-55.4, -60.0)), (-9.0, (-57.0, -61.6)), (-0.4, (-52.8, -58.6)))
    ],
)


# ---- distal row, palmar and dorsal parts of each joint together
def pair(id, *parts):
    ms = []
    for n_, (A, C, over, t) in enumerate(parts):
        band('_', A, C, over, t, rows=8, gap=t / 2 + 0.15)
        o = W_.pop('_')
        ms.append((o['v'], o['f']))
    v, f = merge(ms)
    W_[id] = dict(layer='ligament', v=v, f=f, by='model')


pair(
    'tt',
    (edge('Tm', (3.6, -41.6), (1.2, -46.6), P_, 6), edge('Td', (-1.0, -40.6), (-3.2, -45.4), P_, 6), ['Tm', 'Td'], 0.8),
    (edge('Tm', (8.6, -42.6), (8.8, -47.6), D_, 6), edge('Td', (4.0, -41.8), (4.0, -46.6), D_, 6), ['Tm', 'Td', 'M2'], 0.8),
)
pair(
    'tdc',
    (edge('Td', (-3.6, -41.6), (-3.6, -46.4), P_, 6), edge('C', (-8.4, -41.8), (-8.4, -47.0), P_, 6), ['Td', 'C'], 0.8),
    (edge('Td', (-0.6, -40.6), (-0.8, -45.8), D_, 6), edge('C', (-6.0, -41.8), (-6.2, -46.6), D_, 6), ['Td', 'C'], 0.8),
)
pair(
    'ch',
    (edge('C', (-12.6, -42.0), (-12.8, -47.4), P_, 6), edge('H', (-18.2, -42.6), (-18.0, -47.6), P_, 6), ['C', 'H'], 0.8),
    (edge('C', (-12.6, -42.0), (-12.8, -48.0), D_, 6), edge('H', (-18.8, -42.4), (-18.8, -48.2), D_, 6), ['C', 'H'], 0.8),
)
# ---- thumb carpometacarpal joint, in the frame of the first metacarpal (0 palmar, 90 radial, 180 dorsal, 270 ulnar)
F1 = frames()[0][0]


def rim1(a, t=0.075, lift=0.25):
    return F1.pt(t, a, lift)


def trap(a, back=5.5, lift=0.25):
    o = F1.c(0) - back * F1.u
    d = unit(F1.dir(a))
    loc = TM['Tm'].ray.intersects_location([o], [d])[0]
    return loc[np.argmax((loc - o) @ d)] + lift * d if len(loc) else near('Tm', *(o + 7 * d), lift=lift)


def fan(id, a0, a1, b0, b1, t, back=5.5, tm=0.075, n=8, gap=None, also=()):
    band(
        id,
        np.array([trap(a, back) for a in np.linspace(a0, a1, n)]),
        np.array([rim1(a, tm) for a in np.linspace(b0, b1, n)]),
        ['Tm', 'M1', *also],
        t,
        rows=11,
        waist=0.04,
        gap=gap,
    )


fan('aol', 38, -28, 30, -34, 0.7, back=5.0)
fan('ucl1', -38, -66, -42, -72, 0.8, back=5.0, also=['Td'])
fan('drl', 118, 150, 100, 146, 1.3)
fan('dcl', 154, 178, 150, 188, 1.2)
fan('pol', 182, 210, 192, 232, 1.2)
band(
    'iml',
    np.array([near('M2', *p) for p in (edge3('M2', (7.6, -33.5, -18.0), (8.6, -29.0, -20.5), 6))]),
    np.array([rim1(a, tt) for a, tt in zip(np.linspace(262, 240, 6), np.linspace(0.06, 0.13, 6))]),
    ['Tm', 'M1', 'M2'],
    0.9,
    rows=10,
    waist=0.05,
)
# ---- ulnar side of the wrist: the ulnar collateral ligament, the meniscus homologue and the subsheath of extensor carpi ulnaris.
# With the disc and the radioulnar ligaments they make up the triangular fibrocartilage complex (Palmer and Werner 1981; van der Post 2022)
band('ucl_w', edge3('U', (-37.4, -62.6, -29.0), (-35.6, -62.4, -25.6)), edge3('T', (-35.9, -52.6, -20.6), (-34.6, -52.4, -16.4)), 'UT', 0.8, rows=12, gap=0.7)
band('mh', np.array([(-33.0 + 0.5 * t, -63.0, -31.0 + 6.4 * t) for t in np.linspace(0, 1, 7)]), edge3('T', (-34.6, -58.0, -26.6), (-33.6, -59.6, -20.4)), 'UT', 1.7, rows=7, gap=0.95, waist=0.0)


def subsheath():
    """tunnel of its own for the extensor carpi ulnaris, from one lip of its groove in the ulna to the other"""
    from digits import fat, hull, ray
    from finger import slice_pts

    T = load('tendons')[0]['ecu']
    G = []
    ys = np.arange(-82, -62.9, 1.2)
    c = gsmooth(np.array([(lambda q: (q.max(0) + q.min(0)) / 2)(T['v'][np.abs(T['v'][:, 1] - y) < 1]) for y in ys]), 2)
    u = unit(np.gradient(c, axis=0))
    w = np.array([p - SF['Ulna'].p[SF['Ulna'].t.query(p)[1]] for p in c])
    w = unit(gsmooth(unit(w - (w * u).sum(1, keepdims=True) * u), 3))
    a = np.linspace(-108, 108, 21)
    for p, q, r_ in zip(c, u, w):
        t = np.cross(q, r_)
        s = slice_pts(T['v'], T['f'], p, q) - p
        h = ray(hull(fat(np.c_[s @ t, s @ r_], 1.35)), np.zeros(2), a)
        G.append(p + h[:, :1] * t + h[:, 1:] * r_)
    G = np.array(G)
    for j in (0, -1):
        G[:, j] = np.array([near('U', *p) for p in G[:, j]])
    G = np.stack([gaussian_filter(G[..., k], (1.5, 0.8), mode='nearest') for k in range(3)], -1)
    G = settle(G, Obst([SF['Ulna']]), 0.3)
    W_['ecus'] = dict(layer='ligament', by='model')
    W_['ecus']['v'], W_['ecus']['f'] = sheet(G, 0.5, 0.8)


subsheath()
if __name__ == '__main__':
    allb = Obst(list(SF.values()))
    bad = []
    for k, o in W_.items():
        d = allb.q(o['v'])[0]
        print(
            f"{k:5s} f {len(o['f']):4d} open {len(rim(o['f']))} deepest {d.min():5.2f} over .5 mm deep {(d < -.5).mean() * 100:4.1f}% largest gap {d.max():4.1f} size {np.ptp(o['v'], axis=0).round(0)}"
        )
    dump('wrist', W_)
