"""Write every structure into one GLB: one named node each, millimetres x 0.01, x radial, y distal, z palmar."""

import gzip
from base import *
from allparts import allparts

DST = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'models', 'hand.glb')
CUTY = -131.5  # forearm trim; every part is whole here
lin = lambda *c: (np.array(c) / 255) ** 2.2 * 255
BONE, CART, MARROW = lin(219, 190, 138), lin(150, 190, 212), lin(178, 118, 74)
MUS_, TEN, CUTM = lin(148, 54, 48), lin(217, 211, 193), lin(112, 34, 32)
P = allparts()
SK = load('skin')
Z = za()
KEEP = dict(muscle=0.46, tendon=0.42, ligament=0.6, sheath=0.5, bone=0.9)


def cartilage(k):
    """1 where the atlas paints joint cartilage: matched on the bone in its uncorrected place"""
    z = Z.get(k + '.r')
    v, f = stl(BONES[k + '.r'])
    v = W(v)
    n = np.array([m == 'Cartilage' for m in z['mats']]) if len(z['mats']) else np.zeros(1, bool)
    c = z['v'][z['f']].mean(1)
    return v, cKDTree(W(c)), n[z['m']]


def order(v, f, *at):
    """triangles in strip-like order and vertices in first-use order: compresses better and draws faster"""
    n = len(f)
    nb = [[] for _ in range(len(v))]
    [nb[x].append(i) for i, t in enumerate(f) for x in t]
    seen = np.zeros(n, bool)
    out = []
    from collections import deque

    for s in range(n):
        if seen[s]:
            continue
        q = deque([s])
        seen[s] = True
        while q:
            i = q.popleft()
            out.append(i)
            for x in f[i]:
                for j in nb[x]:
                    if not seen[j]:
                        seen[j] = True
                        q.append(j)
    f = f[out]
    u, i = np.unique(f.reshape(-1), return_index=True)
    o = u[np.argsort(i)]
    r = np.empty(len(v), int)
    r[o] = np.arange(len(o))
    return (v[o], r[f]) + tuple(a[o] for a in at)


def earclip(q):
    """triangulate a simple polygon (n,2); returns index triples, counter-clockwise"""
    n = len(q)
    idx = list(range(n))
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if sum(q[i][0] * q[(i + 1) % n][1] - q[(i + 1) % n][0] * q[i][1] for i in range(n)) < 0:
        idx.reverse()
    T = []
    guard = 0
    while len(idx) > 3 and guard < 4 * n:
        best = None
        for j in range(len(idx)):
            a, b, c = idx[j - 1], idx[j], idx[(j + 1) % len(idx)]
            A = cr(q[a], q[b], q[c])
            if A <= 1e-9:
                continue
            if any(p not in (a, b, c) and cr(q[a], q[b], q[p]) >= 0 and cr(q[b], q[c], q[p]) >= 0 and cr(q[c], q[a], q[p]) >= 0 for p in idx):
                continue
            best = j
            break
        if best is None:
            best = min(range(len(idx)), key=lambda j: abs(cr(q[idx[j - 1]], q[idx[j]], q[idx[(j + 1) % len(idx)]])))
        T.append((idx[best - 1], idx[best], idx[(best + 1) % len(idx)]))
        idx.pop(best)
        guard += 1
    return np.array(T + [tuple(idx)])


def trim(v, f, bone=False):
    """flat forearm cut with its own vertices, so it shades flat; returns the mask of those vertices, and the marrow centres"""
    if v[:, 1].min() >= CUTY:
        return v, f, np.zeros(len(v), bool), np.zeros(len(v), bool)
    v, f = cut(v, f, v[:, 1] - CUTY)
    V, F_, C_, M_ = [v], [f], [np.zeros(len(v), bool)], [np.zeros(len(v), bool)]
    n = len(v)
    for l in loops(f):
        p = v[l]
        if np.abs(p[:, 1] - CUTY).max() > 0.05:
            continue
        q = p[:, [0, 2]]
        q1 = np.roll(q, -1, 0)
        ar = abs((q[:, 0] * q1[:, 1] - q1[:, 0] * q[:, 1]).sum()) / 2
        if ar < 0.15:
            continue
        if bone:
            c = p.mean(0)
            m = len(l)
            j = np.arange(m)
            jn = np.roll(j, -1)
            g = np.vstack([np.c_[j, jn, jn + m], np.c_[j, jn + m, j + m], np.c_[j + m, jn + m, np.full(m, 2 * m)]])
            p = np.vstack([p, c + (p - c) * 0.72, c[None]])
            inner = np.arange(len(p)) >= m
        else:
            g = earclip(q.tolist())
            inner = np.zeros(len(p), bool)
        nn = np.cross(p[g[:, 1]] - p[g[:, 0]], p[g[:, 2]] - p[g[:, 0]])[:, 1]
        g = np.where((nn > 0)[:, None], g[:, ::-1], g)
        V.append(p)
        F_.append(g + n)
        C_.append(np.ones(len(p), bool))
        M_.append(inner)
        n += len(p)
    return np.vstack(V), np.vstack(F_), np.concatenate(C_), np.concatenate(M_)


TOL = dict(muscle=0.16, tendon=0.10, ligament=0.08, sheath=0.09, bone=0.05, skin=0.22)


def simplify(v, f, tol, lo=0.16):
    """fewest triangles that keep the surface within tol mm (99.5% of it) of the original"""
    S = Surf(v, f, 0.3).p
    S = S[np.random.default_rng(1).permutation(len(S))[:20000]]
    best = (v, f, 0.0)
    for r in (0.92, 0.75, 0.6, 0.48, 0.38, 0.3, 0.23, lo):
        a, b = decimate(v, f, max(120, int(len(f) * r)))
        b = b[(b[:, 0] != b[:, 1]) & (b[:, 1] != b[:, 2]) & (b[:, 0] != b[:, 2])]
        a, b = orient(*compact(a, b))
        T = Surf(a, b, 0.16)
        d, i = T.t.query(S, workers=1)
        e = np.quantile(np.abs(np.einsum('ij,ij->i', S - T.p[i], T.n[i])) * (d < 1) + d * (d >= 1), 0.995)
        if e > tol:
            break
        best = (a, b, e)
        if len(f) * r < 130:
            break
    return best


def prepare(k):
    o = P[k]
    v, f = np.asarray(o['v'], float), np.asarray(o['f'], int)
    L = o['layer']
    c = None
    t = o.get('t')
    v0 = v
    n0 = len(f)
    if v[:, 1].min() < CUTY - 6:
        v, f = cut(v, f, v[:, 1] - CUTY + 5)
    v, f, err = simplify(v, f, TOL[L], 0.6 if L == 'bone' else 0.16)
    v, f, capm, mar = trim(v, f, L == 'bone')
    if L == 'bone' and k + '.r' in BONES:
        u, T, isc = cartilage(k)
        w = v if k in ('Radius', 'Ulna') else unmove(v)
        d, i = T.query(w, k=5)
        a = isc[i].mean(1)
        A = adjacency(len(v), f)
        a = 0.5 * a + 0.5 * (A @ a) / np.maximum(np.asarray(A.sum(1)).ravel(), 1)
        c = BONE + (CART - BONE) * a[:, None]
        c[capm] = BONE
        c[mar] = MARROW
    elif L == 'bone':
        c = np.repeat(BONE[None], len(v), 0)
    elif L == 'muscle':
        a = np.zeros(len(v)) if t is None else np.asarray(t, float)[cKDTree(v0).query(v)[1]]
        a = ramp(a, 0.45, 0.8)
        a = np.maximum(a, 1 - ramp(HOOD.query(v)[0], 0.5, 1.3)) if k[:3] in ('lum', 'dio', 'pio', 'adm') else a
        c = MUS_ + (TEN - MUS_) * a[:, None]
        c[capm] = CUTM
    n = normals(v, f)
    at = [n] + ([c] if c is not None else [])
    r = order(v, f, *at)
    return k, r, err, n0


HOOD = cKDTree(np.vstack([Surf(P[k]['v'], P[k]['f'], 0.4).p for k in P if k[:5] == 'hood_' or k[:3] == 'lb_']))


def nails(nv, nf, S):
    """nail plates laid on the finished skin: a little proud of it, with the rim tucked under"""
    from trimesh.remesh import subdivide

    k, l = comps(len(nv), nf)
    out = []
    for j in range(k):
        g = nf[l[nf[:, 0]] == j]
        if len(g) < 40:
            continue
        v, f = subdivide(*compact(nv, g))[:2]
        e = cKDTree(v[np.unique(rim(f))]).query(v)[0]
        goal = -0.12 + 0.47 * ramp(e, 0, 1.1)
        for _ in range(5):
            d, i = S.t.query(v, k=24)
            w = 1 / (d + 0.25)
            w = (w / w.sum(1, keepdims=True))[..., None]
            n = (S.n[i] * w).sum(1)
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            v = v + n * (goal - (((v[:, None] - S.p[i]) * w).sum(1) * n).sum(1))[:, None]
        a = S.q(v)[0]
        print(
            'nail', len(v), 'above skin: rim %.2f, plate min %.2f med %.2f max %.2f' % (np.median(a[e < 0.1]), a[e > 1.1].min(), np.median(a[e > 1.1]), a.max())
        )
        out.append((v, f))
    return merge(out)


def unmove(v):
    return (np.linalg.inv(_A) @ (np.asarray(v) - _b).T).T


from base import _A, _b

_vw = os.path.join(PARTS, 'views.json')
VIEW = json.load(open(_vw)) if os.path.exists(_vw) else {}  # run views.py after a first pass, then this again
if __name__ == '__main__':
    import time

    t0 = time.time()
    from multiprocessing import get_context

    with get_context('fork').Pool(4) as pool:
        R = {k: (r, e, n) for k, r, e, n in pool.imap_unordered(prepare, sorted(P, key=lambda k: -len(P[k]['f'])), chunksize=2)}
    sv, sf = SK['skin']
    sv, sf = cut(sv, sf, sv[:, 1] - CUTY)
    sv, sf = decimate(sv, sf, 38000)
    sv, sf = orient(*compact(sv, sf))
    R['Skin'] = (order(sv, sf, normals(sv, sf)), 0, len(SK['skin'][1]))
    S = Surf(sv, sf, 0.3)
    nv, nf = nails(*SK['nails'], S)
    nn = normals(nv, nf)
    k_, l_ = comps(len(nv), nf)
    for j in range(k_):  # every nail plate faces outward
        m = l_ == j
        o = S.n[S.q(nv[m])[1]].mean(0)
        if nn[m].mean(0) @ o < 0:
            nf[m[nf[:, 0]]] = nf[m[nf[:, 0]]][:, ::-1]
    R['Nails'] = (order(*compact(nv, nf), normals(*compact(nv, nf))), 0, len(nf))
    lo = np.min([r[0].min(0) for r, *_ in R.values()], 0)
    hi = np.max([r[0].max(0) for r, *_ in R.values()], 0)
    mid = (lo + hi) / 2
    half = (hi - lo).max() / 2 * 1.0001
    blob = bytearray()
    J = dict(
        asset=dict(
            version='2.0',
            generator='assemble.py',
            copyright='Adapted from Z-Anatomy (CC BY-SA 4.0), Open3DModel (Leiden University Medical Center and partners, CC BY-SA 4.0) and BodyParts3D, (c) The Database Center for Life Science (CC BY 4.0). This model: CC BY-SA 4.0',
        ),
        extensionsUsed=['KHR_mesh_quantization'],
        extensionsRequired=['KHR_mesh_quantization'],
        scene=0,
        scenes=[dict(nodes=[0])],
        nodes=[dict(name='hand', scale=[half / 100] * 3, translation=(mid / 100).round(6).tolist(), children=[])],
        meshes=[],
        accessors=[],
        bufferViews=[],
        buffers=[],
    )

    def add(a, ctype, typ, target, stride=None, **kw):
        b = a.tobytes()
        b += b'\0' * (-len(b) % 4)
        bv = dict(buffer=0, byteOffset=len(blob), byteLength=len(b), target=target)
        if stride:
            bv['byteStride'] = stride
        J['bufferViews'].append(bv)
        blob.extend(b)
        J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType=ctype, count=len(a), type=typ, **kw))
        return len(J['accessors']) - 1

    LO = ['muscle', 'tendon', 'sheath', 'ligament', 'bone']
    keys = sorted(P, key=lambda k: (LO.index(P[k]['layer']), k)) + ['Skin', 'Nails']
    tot = {}
    for k in keys:
        r = R[k][0]
        v, f, n = r[:3]
        q = np.zeros((len(v), 4), '<i2')
        q[:, :3] = np.round((v - mid) / half * 32767)
        m = np.zeros((len(v), 4), 'i1')
        m[:, :3] = np.round(n * 127)
        assert len(v) < 65536 and np.isfinite(v).all(), k
        at = dict(
            POSITION=add(q, 5122, 'VEC3', 34962, 8, normalized=True, min=q[:, :3].min(0).tolist(), max=q[:, :3].max(0).tolist()),
            NORMAL=add(m, 5120, 'VEC3', 34962, 4, normalized=True),
        )
        if len(r) > 3:
            c = np.full((len(v), 4), 255, 'u1')
            c[:, :3] = np.round(np.clip(r[3], 0, 255))
            at['COLOR_0'] = add(c, 5121, 'VEC4', 34962, 4, normalized=True)
        L = P[k]['layer'] if k in P else {'Skin': 'skin', 'Nails': 'nail'}[k]
        by = P[k]['by'] if k in P else 'atlas'
        J['meshes'].append(dict(primitives=[dict(attributes=at, indices=add(f.astype('<u2').reshape(-1), 5123, 'SCALAR', 34963))]))
        J['nodes'].append(dict(name=k, mesh=len(J['meshes']) - 1, extras=dict(layer=L, by=by, **({'view': VIEW[k]} if k in VIEW else {}))))
        J['nodes'][0]['children'].append(len(J['nodes']) - 1)
        t = tot.setdefault(L, [0, 0, 0])
        t[0] += 1
        t[1] += len(f)
        t[2] += len(v)
    J['buffers'] = [dict(byteLength=len(blob))]
    js = json.dumps(J, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    g = (
        struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(blob))
        + struct.pack('<I4s', len(js), b'JSON')
        + js
        + struct.pack('<I4s', len(blob), b'BIN\0')
        + bytes(blob)
    )
    open(DST, 'wb').write(g)
    dump('final', {k: (R[k][0][0], R[k][0][1], P[k]['layer'] if k in P else k) for k in keys})
    print('triangles', sum(t[1] for t in tot.values()), 'vertices', sum(t[2] for t in tot.values()), tot)
    print('size', round(len(g) / 1e6, 2), 'MB, gzip', round(len(gzip.compress(g, 6)) / 1e6, 2), 'MB; json', len(js))
    w = sorted(((e, k) for k, (r, e, n) in R.items()), reverse=True)[:14]
    print('surface change from simplifying (99.5th percentile, mm):', [(k, round(e, 2)) for e, k in w])
    print(round(time.time() - t0, 1), 's')
