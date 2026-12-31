"""Muscles and tendons: BodyParts3D geometry, belly/tendon boundary from Z-Anatomy, wrist correction applied."""

from base import *

CUT_Y = -135.0  # forearm trim, W frame
Z = za()
B = bones()
SB = {k: Surf(*m) for k, m in B.items()}
FN = ['thumb', 'index', 'long', 'ring', 'small']


def bone_sd(v):
    """signed distance to the nearest bone and its outward normal there"""
    d = np.full(len(v), 99.0)
    n = np.zeros_like(v)
    for k, s in SB.items():
        lo, hi = s.v.min(0) - 3, s.v.max(0) + 3
        m = ((v > lo) & (v < hi)).all(1)
        if m.any():
            q, i = s.q(v[m])
            j = np.where(m)[0]
            b = q < d[j]
            d[j[b]] = q[b]
            n[j[b]] = s.n[i[b]]
    return d, n


def push(v, margin=0.25, sigma=4.0, it=4, only=None):
    """shift whole tendon cross-sections off the bone, rather than flattening one side"""
    v = v.copy()
    for _ in range(it):
        d, n = bone_sd(v)
        need = np.clip(margin - d, 0, 4)
        if only is not None:
            need = need * only
        i = np.where(need > 0.05)[0]
        if len(i) == 0:
            break
        if len(i) > 1500:
            i = np.random.default_rng(0).choice(i, 1500, replace=False)
        near = cKDTree(v[i]).query(v, k=1)[0] < 4 * sigma
        j = np.where(near)[0]
        D = ((v[j, None] - v[i][None]) ** 2).sum(-1)
        K = np.exp(-D / (2 * sigma**2)) * need[i]
        m = K.max(1)
        w = K**2
        dr = (w[:, :, None] * n[i][None]).sum(1)
        dr /= np.linalg.norm(dr, axis=1, keepdims=True) + 1e-9
        v[j] += m[:, None] * dr
    return v


def tendon_field(name, v, f, it=40):
    """0 belly .. 1 tendon, from the atlas material of the nearest face, smoothed over the mesh"""
    z = Z[name]
    t = np.array([m == 'Tendon' for m in z['mats']])[z['m']]
    zv, zf = W(z['v']), z['f']
    r = np.random.default_rng(0)
    a = np.linalg.norm(fnormals(zv, zf), axis=1)
    i = r.choice(len(zf), 60000, p=a / a.sum())
    b = r.random((60000, 2))
    b[b.sum(1) > 1] = 1 - b[b.sum(1) > 1]
    p = np.einsum('ij,ijk->ik', np.c_[1 - b.sum(1), b], zv[zf[i]])
    x = t[i].astype(float)[cKDTree(p).query(v, k=8, workers=-1)[1]].mean(1)
    A = adjacency(len(v), f)
    L = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    for _ in range(it):
        x = 0.5 * x + 0.5 * (L @ x)
    return x


def source(name, budget):
    v, f = stl(MUS[name])
    v, f = clean(W(v), f)
    v, f = orient(v, f)
    near = v[:, 1] > CUT_Y - 12
    f = f[near[f].all(1)]
    v, f = compact(v, f)
    v, f = clean(v, f, 30)
    v, f = decimate(v, f, budget)
    return clean(v, f, 12)


def geo_labels(v, f, seeds):
    """label every vertex with the nearest seed set, measured along the surface"""
    e = edges(f)
    w = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1)
    G = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(v), len(v))).tocsr()
    return np.stack([dijkstra(G, indices=s, min_only=True) for s in seeds])


def fingers(v, f, s0):
    """four slips, index to small, as distance fields"""
    s = station(v)
    g = f[(s[f] > s0).all(1)]
    k, l = connected_components(coo_matrix((np.ones(len(g) * 2), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), (len(v), len(v))), directed=False)
    c = np.bincount(l)
    big = np.argsort(-c)[:4]
    tip = [np.where(l == b)[0] for b in big]
    x = [v[t][np.argmax(s[t])][0] for t in tip]
    o = np.argsort(-np.array(x))  # radial first
    return geo_labels(v, f, [tip[i] for i in o])


P = {}


def put(id, layer, v, f, tf, src, caps=True):
    if caps:
        n = len(v)
        v2, f2 = cap(v, f)
        k = cKDTree(v).query(v2)[1]
        tf = tf[k] if len(v2) > n else tf
        v, f = v2, f2
    P[id] = dict(layer=layer, v=v, f=f, tf=tf, src=src)


def trim(v, f, *at):
    return cut(v, f, v[:, 1] - CUT_Y, at)


def warp(name, v, zone):
    return push(blend(v, *zone))


DIG, ECR, RADL, ECU_, FLEX, FCU_ = (-15, 15), (-2, 28), (0, 20), (2, 28), (-22, 8), (-10, 12)


def split(id, name, zone, budget, src='BodyParts3D'):
    """one belly, one tendon"""
    v, f = source(name, budget)
    t = tendon_field(name, v, f)
    v = warp(name, v, zone)
    v, f, t = trim(v, f, t)
    return v, f, t


if __name__ == '__main__':
    import time

    t0 = time.time()
    single = {  # id: atlas name, blend zone, triangles
        'fpl': ('Flexor pollicis longus.r', FLEX, 5000),
        'fcr': ('Flexor carpi radialis.r', FLEX, 3000),
        'epl': ('Extensor pollicis longus.r', (-5, 20), 4000),
        'epb': ('Extensor pollicis brevis.r', RADL, 3500),
        'apl': ('Abductor pollicis longus.r', RADL, 4000),
        'br': ('Brachioradialis muscle.r', RADL, 3000),
        'ecrl': ('Extensor carpi radialis longus.r', ECR, 3000),
        'ecrb': ('Extensor carpi radialis brevis.r', ECR, 3000),
        'edm': ('Extensor digiti minimi.r', (-10, 10), 4000),
        'ei': ('Extensor indicis.r', (-5, 20), 5000),
        'ecu_h': ('Humeral head of extensor carpi ulnaris.r', ECU_, 3500),
        'ecu_u': ('Ulnar head of extensor carpi ulnaris.r', ECU_, 3000),
        'fcu_h': ('Humeral head of flexor carpi ulnaris.r', FCU_, 4000),
        'fcu_u': ('Ulnar head of flexor carpi ulnaris.r', FCU_, 1500),
        'fds_r': ('Radial head of flexor digitorum superficialis.r', FLEX, 1500),
        'pq': ('Pronator quadratus.r', (50, 60), 6000),
        'pl': ('Palmaris longus muscle.r', FLEX, 9000),
    }
    raw = {}
    for id, (n, z, b) in single.items():
        raw[id] = split(id, n, z, b)
        print(id, len(raw[id][1]), 'tendon share %.2f' % raw[id][2].mean(), 'min bone gap %.2f' % bone_sd(raw[id][0])[0].min(), round(time.time() - t0, 1))
    for id, n, z, b, s0 in (
        ('edc', 'Extensor digitorum.r', DIG, 16000, 20),
        ('fdp', 'Flexor digitorum profundus.r', FLEX, 18000, 32),
        ('fds', 'Humero-ulnar head of flexor digitorum superficialis.r', FLEX, 22000, 42),
    ):
        v, f = source(n, b)
        t = tendon_field(n, v, f)
        lab = fingers(v, f, s0)
        v = warp(n, v, z)
        r = trim(v, f, t, lab.T)
        raw[id] = r
        print(id, len(r[1]), 'min bone gap %.2f' % bone_sd(r[0])[0].min(), round(time.time() - t0, 1))
    save('raw_extrinsic', **raw)
