"""Extensor retinaculum, dorsal compartment sheaths, palmar bursae and the flexor carpi radialis sheath, built round these tendons."""

import pickle, sys, trimesh
from digits import *
from scipy.ndimage import distance_transform_edt, gaussian_filter
from skimage.measure import marching_cubes

OUT, APO = load('tendons')
B = bones()
CARPUS = (
    ['Radius', 'Ulna']
    + [k for k in B if k.split()[0] in ('Scaphoid', 'Lunate', 'Triquetrum', 'Pisiform', 'Trapezium', 'Trapezoid', 'Capitate', 'Hamate')]
    + [k for k in B if 'metacarpal' in k]
)


def bursa(id, names, s0, s1, off=1.0, close=1.6, vox=0.7, tris=1100, along=None):
    """closed surface `off` mm outside a group of tendons, bridging gaps up to about 2*close, cut at stations s0..s1"""
    st = along or station
    P = []
    for n in names:
        o = OUT[n]
        m = trimesh.Trimesh(o['v'], o['f'], process=False)
        P.append((Surf(o['v'], o['f'], 0.35)))
    V = np.vstack([p.p for p in P])
    V = V[(st(V) > s0 - 3) & (st(V) < s1 + 3)]
    pad = off + close + 2
    lo, hi = V.min(0) - pad, V.max(0) + pad
    ax = [np.arange(lo[j], hi[j], vox) for j in range(3)]
    X = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    sh = X.shape[:3]
    X = X.reshape(-1, 3)
    near = cKDTree(V).query(X, distance_upper_bound=off + close + 1.5, workers=-1)[0] < 9e8
    sd = np.full(len(X), 9.0)
    sd[near] = cKDTree(np.vstack([p.p for p in P])).query(X[near], workers=-1)[0]
    s_ = st(X)
    sd = np.maximum(sd, np.maximum(s0 - s_, s_ - s1))
    sd = sd.reshape(sh)
    A = sd < off + close
    f = close - distance_transform_edt(A, sampling=vox)  # >0 outside the closed offset
    f = np.where(A, f, close + distance_transform_edt(~A, sampling=vox))
    f = gaussian_filter(f, 0.9)
    f = f.reshape(-1)
    m = f < 1.5
    bd = np.full(len(X), 99.0)
    for k in CARPUS:
        S = SB[k]
        w = m & ((X > S.v.min(0) - 2) & (X < S.v.max(0) + 2)).all(1)
        if w.any():
            bd[w] = np.minimum(bd[w], S.q(X[w])[0])
    f = np.maximum(f, 0.12 - bd).reshape(sh)
    v, g, _, _ = marching_cubes(np.pad(f, 1, constant_values=3), 0, spacing=(vox,) * 3)
    v = v - vox + lo
    v, g = orient(*clean(v, g[:, ::-1], 200))
    v = smooth(v, g, 6)
    v, g = decimate(v, g, tris)
    return id, dict(layer='sheath', v=v, f=g, by='model')


SB = {k: Surf(*B[k], step=0.4) for k in CARPUS}
LG = [o for k, o in load('wrist').items() if k in ('ut', 'uc', 'ul', 'drul', 'prul', 'drc', 'dic', 'tqh', 'tqc', 'tfcc')]


def retinaculum():
    """oblique band: anterolateral radius, over the six compartments, round the ulnar side to the triquetrum and pisiform"""
    u = RA
    r = unit(np.array([1.0, 0, 0]) - u[0] * u)
    p = np.cross(r, u)
    p = p if p[2] > 0 else -p
    O = np.vstack([B['Radius'][0], B['Ulna'][0]])
    O = O[np.abs(station(O) + 6) < 3]
    c0 = O.mean(0)
    c0 = c0 - station(c0[None])[0] * u
    names = [
        'apl',
        'epb',
        'ecrl',
        'ecrb',
        'epl',
        'edc1',
        'edc2',
        'edc3',
        'edc4',
        'ei',
        'edm',
        'ecu',
        'apl_m',
        'epb_m',
        'epl_m',
        'edc_m',
        'ei_m',
        'edm_m',
        'ecu_m',
    ]
    S_ = np.arange(-34, 30, 1.0)
    A_ = np.arange(-40, 251, 5.0)  # angle: 0 radial, 90 dorsal, 180 ulnar, 270 palmar
    H = np.full((len(S_), len(A_), 2), np.nan)
    to = lambda q, o: np.c_[(q - o) @ r, (q - o) @ p]
    for i, s in enumerate(S_):
        o = c0 + s * u
        q = [fat(hull(t), 1.75) for n in names if len(t := to(slice_pts(OUT[n]['v'], OUT[n]['f'], o, u), o)) > 3]
        bn = [t for k in CARPUS if 'meta' not in k and len(t := to(slice_pts(*B[k], o, u), o)) > 3]
        bn += [t for l in LG if len(t := to(slice_pts(l['v'], l['f'], o, u), o)) > 3]
        h = hull(np.vstack(q + [fat(hull(t), 0.6) for t in bn]))
        a = np.radians(A_)
        d = np.stack([np.cos(a), -np.sin(a)], 1)
        ang = np.degrees(np.arctan2(d[:, 0], d[:, 1]))
        H[i] = ray(h, np.zeros(2), ang)
    H = np.stack([gaussian_filter(H[..., j], (1.6, 0.7), mode='nearest') for j in (0, 1)], -1)
    from scipy.interpolate import RegularGridInterpolator as RG

    I_ = RG((S_, A_), H, bounds_error=False, fill_value=None)
    n, m = 17, 61
    W0 = np.linspace(0, 1, n)[:, None]
    T = np.linspace(0, 1, m)[None]
    ang = -34 + T * (232 + 34)
    s0 = -21 + 21 * W0
    s1 = 1.5 + 15 * W0
    st = s0 * (1 - T) + s1 * T
    Q = I_(np.stack(np.broadcast_arrays(st, ang), -1))
    G = c0 + st[..., None] * u + Q[..., :1] * r + Q[..., 1:] * p
    ob = Obst(list(SB.values()))
    for _ in range(4):
        d, nn = ob.q(G.reshape(-1, 3))
        mm = np.clip(0.85 - d, 0, 2).reshape(G.shape[:2])
        mm = np.maximum(mm, gaussian_filter(mm, 1.5))
        G = G + nn.reshape(G.shape) * mm[..., None]
    v, f = sheet(G, 0.7, 1.5)
    return 'er', dict(layer='sheath', v=v, f=f, by='model')


JOBS = [
    ('retinaculum',),
    ('c1s', ['apl', 'epb'], -20, 17),
    ('c2s', ['ecrl', 'ecrb'], -20, 24),
    ('c3s', ['epl'], -20, 24),
    ('c4s', ['edc1', 'edc2', 'edc3', 'edc4', 'ei'], -18, 42),
    ('c5s', ['edm'], -18, 46),
    ('c6s', ['ecu'], -18, 22),
    ('fcrs', ['fcr'], -10, 27),
]
if __name__ == '__main__':
    import time
    from multiprocessing import get_context

    t0 = time.time()

    def job(j):
        return retinaculum() if j[0] == 'retinaculum' else bursa(*j)

    extra = [
        ('ub', [f'fds{i}' for i in range(1, 5)] + [f'fdp{i}' for i in range(1, 5)], -16, 50, 0.8, 1.8, 0.8, 2800),
        ('ub4', ['fds4', 'fdp4'], 42, 66, 0.55, 1.4, 0.7, 600),
        ('rb', ['fpl'], -18, 76, 0.8, 0.8, 0.7, 1500),
    ]
    for id, a, b in (('c1s', 'apl', 'epb'),):
        pass
    with get_context('fork').Pool(4) as pool:
        R_ = dict(pool.map(job, sorted(JOBS + extra, key=lambda j: -len(j)), chunksize=1))
    al = Obst(list(SB.values()))
    for k, o in R_.items():
        d = al.q(o['v'])[0]
        print(
            k,
            'faces',
            len(o['f']),
            'pieces',
            comps(len(o['v']), o['f'])[0],
            'open',
            len(rim(o['f'])),
            'deepest into bone %.2f' % d.min(),
            'size',
            np.ptp(o['v'], axis=0).round(0),
        )
    dump('sheaths', R_)
    print(round(time.time() - t0, 1), 's')
