"""Skin and nails: follow the wrist correction, then ease the skin outward where a structure would touch it."""

from base import *
from allparts import allparts

R = pickle.load(open(os.path.join(IN, 'skin_raw.pkl'), 'rb'))
P = allparts()
sv, sf = R['skin']
sv = blend(W(sv), -45, 12)
sv, sf = orient(sv, sf)
sv, sf = cut(sv, sf, sv[:, 1] + 135)
nv, nf = R['nails']
nv = move(W(nv))
unit_ = lambda q: q / np.linalg.norm(q)


def report(sv, tag):
    S = Surf(sv, sf, 0.4)
    r = []
    for k, o in P.items():
        v = o['v']
        m = v[:, 1] > -133
        if m.any():
            d = S.q(v[m])[0]
            r.append((d.max(), (d > 0).mean(), k))
    r.sort(reverse=True)
    print(tag, 'poking out:', sum(a > 0 for a, *_ in r), [(k, round(a, 1), f'{100 * b:.0f}%') for a, b, k in r[:26]])
    return S


S = report(sv, 'before')


def push(sv, clear=0.9, reach=9.0):
    S = Surf(sv, sf, 0.5)
    pts = []
    need = []
    for k, o in P.items():
        v = o['v']
        v = v[v[:, 1] > -140]
        d, i = S.q(v)
        c = clear if o['layer'] != 'muscle' else 0.6
        m = (d > -c) & (np.abs(d) < 9)
        if m.any():
            pts.append(S.p[i[m]])
            need.append(d[m] + c)
    pts = np.vstack(pts)
    need = np.concatenate(need)
    print('points', len(pts), 'max', need.max().round(2))
    T = cKDTree(pts)
    g = np.zeros(len(sv))
    L = T.query_ball_point(sv, reach, workers=-1)
    for i, l in enumerate(L):
        if l:
            q = np.linalg.norm(pts[l] - sv[i], axis=1) / reach
            g[i] = (need[l] * (1 - q * q) ** 2).max()
    A = adjacency(len(sv), sf)
    D = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    n = normals(sv, sf)
    for _ in range(12):
        n = D @ n
    for _ in range(3):
        g = np.maximum(g, D @ g) * 0.5 + (D @ g) * 0.5
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return sv + n * g[:, None], g


for k in range(4):
    sv, g = push(sv)
    print('pushed', (g > 0.05).mean().round(3), g.max().round(2))
# fingertips: the thumb's dorsal skin lay 5 mm off the bone, and the pulp of the long and small fingers ended 1.5 mm past it
from finger import Finger

for i, thin, more in ((0, 2.0, 0), (2, 0, 1.6), (4, 0, 1.6)):
    F_ = Finger(i, stop=1.3)
    b = F_.L[-1].v
    w = np.linalg.svd(b - b.mean(0), full_matrices=False)[2][0]
    j = F_.k(F_.joint[-1] + 8)
    w *= np.sign(w @ F_.U[j])
    t0, t1 = (b @ w).min(), (b @ w).max()
    d_, k = cKDTree(F_.C).query(sv)
    near = d_ < 14
    t = sv @ w
    dors = ramp((b.mean(0) - sv) @ F_.Q[j], -1.0, 6.0)
    sv = sv + (near * thin * ramp(t, t0 - 7, t0 + 4) * dors)[:, None] * F_.Q[j] + (near * more * ramp(t, t1 - 6, t1 + 0.5))[:, None] * w
S = report(sv, 'after')
# nails ride out with the skin, then sit just proud of it except round the rim, which stays under the nail folds
s0 = blend(W(R['skin'][0]), -45, 12)
s0, _ = orient(s0, R['skin'][1])
s0 = cut(s0, orient(s0, R['skin'][1])[1], s0[:, 1] + 135)[0]
assert len(s0) == len(sv)
d, i = cKDTree(s0).query(nv, k=8)
w = 1 / (d + 0.3) ** 2
nv = nv + ((sv - s0)[i] * (w / w.sum(1, keepdims=True))[..., None]).sum(1)
k, l = comps(len(nv), nf)
print('nail pieces', k, np.bincount(l))
nn = normals(nv, nf)
r_ = np.unique(rim(nf))
for j in range(k):
    m = np.where(l == j)[0]
    if len(m) < 40:
        continue
    a, b = S.q(nv[m])
    o = S.n[b].mean(0)
    sg = 1 if nn[m].mean(0) @ o > 0 else -1
    e = cKDTree(nv[np.intersect1d(r_, m)]).query(nv[m])[0]
    w = ramp(e, 0, 2.2)
    for _ in range(3):
        a = S.q(nv[m])[0]
        nv[m] += (w * np.clip(0.35 - a, 0, 3))[:, None] * unit_(o)
    for _ in range(3):
        nv = (
            nv
            + 0.5
            * ((adjacency(len(nv), nf) @ nv) / np.maximum(np.asarray(adjacency(len(nv), nf).sum(1)), 1) - nv)
            * (~np.isin(np.arange(len(nv)), r_))[:, None]
        )
    a = S.q(nv[m])[0]
    print('nail', j, len(m), 'above skin min %.2f mean %.2f max %.2f, under %.0f%%' % (a.min(), a.mean(), a.max(), 100 * (a < 0).mean()))
dump('skin', dict(skin=(sv, sf), nails=(nv, nf)))
