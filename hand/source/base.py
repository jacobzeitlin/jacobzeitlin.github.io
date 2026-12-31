"""Shared helpers. Working frame W: millimetres, x radial, y distal, z palmar (right-handed)."""

import json, os, pickle, struct, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from scipy.sparse import coo_matrix, csr_matrix, diags
from scipy.sparse.csgraph import connected_components, dijkstra
from parts_list import BONES, MUS, ORD

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('HAND_WORK', os.path.join(HERE, 'work'))  # in/ holds the downloads, parts/ what each step leaves for the next
IN, PARTS = os.path.join(WORK, 'in'), os.path.join(WORK, 'parts')
os.makedirs(PARTS, exist_ok=True)


def dump(name, obj):
    pickle.dump(obj, open(os.path.join(PARTS, name + '.pkl'), 'wb'))


def load(name):
    return pickle.load(open(os.path.join(PARTS, name + '.pkl'), 'rb'))


def save(name, **parts):
    dump(name, parts)


# ---------- sources ----------
TF = json.load(open(os.path.join(HERE, 'transforms.json')))
_s = TF['bodyparts3d_to_atlas']
BC, BR, BT = _s['scale'], np.array(_s['rotation']), np.array(_s['translation'])


def stl(i):
    """a BodyParts3D part in atlas metres"""
    b = open(os.path.join(IN, 'stl', i + '.stl'), 'rb').read()
    n = struct.unpack('<I', b[80:84])[0]
    a = np.frombuffer(b, np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), n, 84)['v'].reshape(-1, 3).astype('f8')
    u, inv = np.unique(a.round(4), axis=0, return_inverse=True)
    f = inv.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return u * BC @ BR.T + BT, f


def za():
    """Z-Anatomy objects with their materials (made by atlas_extract.py)"""
    return pickle.load(open(os.path.join(IN, 'za.pkl'), 'rb'))


CENTRE = np.array([-0.28, -0.04, 0.795])
MG = np.array([[-1, 0, 0], [0, 0, -1], [0, -1, 0.0]])
W = lambda v: ((np.asarray(v, float) - CENTRE) * 1000) @ MG.T
_w = {k: np.array(v) for k, v in TF['wrist_correction'].items()}  # moves everything from the carpus outward
H = _w['matrix']
_A = MG @ H[:3, :3] @ MG.T
_b = W(H[:3, 3][None] + CENTRE @ H[:3, :3].T)[0]  # W' = A W + b
ROTV = Ro.from_matrix(_A).as_rotvec()
PIV = W((_w['radius_end'] + _w['forearm_axes'].T @ (_w['pivot_mm'] / 1000))[None])[0]
TR = _A @ PIV + _b - PIV  # translation at the pivot
RA = MG @ _w['forearm_axes'][2]
ORG = W(_w['radius_end'][None])[0]  # forearm axis (distal), origin at the distal radius
station = lambda v: (np.asarray(v) - ORG) @ RA  # mm distal to the radius end


def move(v, w=1.0):
    """apply the wrist correction with weight w (0 forearm, 1 hand)"""
    v = np.asarray(v, float)
    w = np.broadcast_to(np.asarray(w, float), len(v))
    return Ro.from_rotvec(w[:, None] * ROTV).apply(v - PIV) + PIV + w[:, None] * TR


def ramp(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


blend = lambda v, a, b: move(v, ramp(station(v), a, b))


# ---------- mesh utilities ----------
def compact(v, f):
    u, i = np.unique(f, return_inverse=True)
    return v[u], i.reshape(-1, 3)


def edges(f):
    e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    return np.unique(e, axis=0)


def comps(n, f):
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]]])
    return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)


def clean(v, f, least=60):
    k, l = comps(len(v), f)
    c = np.bincount(l)
    return compact(v, f[c[l[f[:, 0]]] >= least])


def volume(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    return np.einsum('ij,ij->', a, np.cross(b, c)) / 6


def orient(v, f):
    return (v, f[:, ::-1]) if volume(v - v.mean(0), f) < 0 else (v, f)


def fnormals(v, f):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    return n


def normals(v, f):
    n = fnormals(v, f)
    o = np.zeros_like(v)
    [np.add.at(o, f[:, k], n) for k in range(3)]
    return o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-12)


def adjacency(n, f):
    e = edges(f)
    return coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr()


def rim(f):
    e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    u, c = np.unique(e, axis=0, return_counts=True)
    return u[c == 1]


def smooth(v, f, it=5, lam=0.5, mu=-0.53, keep=None):
    A = adjacency(len(v), f)
    D = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1))
    L = D @ A
    v = v.copy()
    k = np.ones(len(v)) if keep is None else 1 - np.asarray(keep, float)
    for _ in range(it):
        for s in (lam, mu):
            v = v + (s * k)[:, None] * (L @ v - v)
    return v


def decimate(v, f, target):
    import fast_simplification as fs

    if len(f) <= target:
        return v, f
    a, b = fs.simplify(v.astype('f4'), f.astype('i4'), target_count=int(target), agg=4)
    return a.astype(float), b.astype(int)


def cut(v, f, val, vattr=()):
    """keep the part of the mesh where val >= 0; triangles are split exactly on the zero line"""
    val = np.asarray(val, float).copy()
    val[np.abs(val) < 1e-7] = 1e-7
    pos = val[f] > 0
    k = pos.sum(1)
    out = [f[k == 3]]
    nv = list()
    cache = {}
    base = len(v)

    def mid(a, b):
        key = (a, b) if a < b else (b, a)
        if key not in cache:
            cache[key] = base + len(nv)
            t = val[a] / (val[a] - val[b])
            nv.append((a, b, t))
        return cache[key]

    for tri, p in zip(f[(k == 1) | (k == 2)], pos[(k == 1) | (k == 2)]):
        if p.sum() == 1:
            i = int(np.argmax(p))
            a, b, c = tri[i], tri[(i + 1) % 3], tri[(i + 2) % 3]
            out.append([[a, mid(a, b), mid(a, c)]])
        else:
            i = int(np.argmin(p))
            a, b, c = tri[i], tri[(i + 1) % 3], tri[(i + 2) % 3]
            x, y = mid(b, a), mid(c, a)
            out.append([[b, c, y], [b, y, x]])
    f2 = np.vstack([np.asarray(o, int).reshape(-1, 3) for o in out])
    if nv:
        a, b, t = (np.array(q) for q in zip(*nv))
        ext = lambda A: np.concatenate([A, A[a] + (A[b] - A[a]) * (t[:, None] if A.ndim > 1 else t)])
    else:
        ext = lambda A: A
    v2 = ext(np.asarray(v, float))
    at = [ext(np.asarray(x, float)) for x in vattr]
    u, i = np.unique(f2, return_inverse=True)
    r = (v2[u], i.reshape(-1, 3))
    return r + tuple(x[u] for x in at) if vattr else r


def loops(f):
    """boundary loops, ordered along the mesh orientation"""
    d = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    s = set(map(tuple, d.tolist()))
    nxt = {}
    for a, b in d.tolist():
        if (b, a) not in s:
            nxt.setdefault(a, []).append(b)
    L = []
    while nxt:
        a = next(iter(nxt))
        l = [a]
        c = a
        while c in nxt:
            b = nxt[c].pop()
            if not nxt[c]:
                del nxt[c]
            if b == a:
                break
            l.append(b)
            c = b
        if len(l) > 2:
            L.append(l)
    return L


def cap(v, f, dome=0.0, rings=1):
    """close every hole with a fan (new vertices, so the cut face gets its own flat shading when dome is 0)"""
    v = [v]
    f = [f]
    n = len(v[0])
    for l in loops(f[0]):
        p = v[0][l]
        c = p.mean(0)
        m = len(l)
        idx = n + np.arange(m)
        j = np.roll(np.arange(m), -1)
        v += [p, c[None]]
        f.append(np.c_[idx[j], idx, np.full(m, n + m)])
        n += m + 1
    return np.vstack(v), np.vstack(f)


class Surf:
    """nearest-surface queries with sign, from dense samples (0.2 mm or so)"""

    def __init__(s, v, f, step=0.25):
        import trimesh

        a = np.linalg.norm(fnormals(v, f), axis=1) / 2
        n = int(min(400000, max(3000, a.sum() / step**2)))
        rng = np.random.default_rng(0)
        i = rng.choice(len(f), n, p=a / a.sum())
        r = rng.random((n, 2))
        r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]
        T = v[f[i]]
        vn = normals(v, f)
        N = vn[f[i]]
        w = np.c_[1 - r.sum(1), r]
        s.p = np.einsum('ij,ijk->ik', w, T)
        s.n = np.einsum('ij,ijk->ik', w, N)
        s.n /= np.linalg.norm(s.n, axis=1, keepdims=True) + 1e-12
        s.p = np.vstack([s.p, v])
        s.n = np.vstack([s.n, vn])
        s.t = cKDTree(s.p)
        s.v, s.f = v, f

    def q(s, x, k=1):
        d, i = s.t.query(x, workers=-1)
        r = x - s.p[i]
        sd = np.einsum('ij,ij->i', r, s.n[i])
        sg = np.where(sd < 0, -1, 1)
        return np.where(d < 0.6, sd, sg * d), i


def merge(ms):
    V, F_, n = [], [], 0
    for v, f in ms:
        V.append(v)
        F_.append(f + n)
        n += len(v)
    return np.vstack(V), np.vstack(F_)


# ---------- bones ----------
def node(k):
    return k[:-2]


_bones = None


def bones():
    """29 bones in the corrected position, W frame; radius and ulna uncut"""
    global _bones
    if _bones is None:
        _bones = {}
        for k, i in BONES.items():
            v, f = stl(i)
            v = W(v)
            v = v if k in ('Radius.r', 'Ulna.r') else move(v)
            _bones[node(k)] = orient(*clean(v, f))
    return _bones
