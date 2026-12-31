"""How deep do vessels and nerves sit inside other structures, and is everything under the skin? python check_nv.py step..."""

import sys
from route import *

T = {}
for n in sys.argv[1:]:
    T.update(load(n)[1])
M = {k: trimesh.Trimesh(P[k]['v'], P[k]['f'], process=False) for k in NAMES}
KT = cKDTree(OP)
bad = {}
for id, l in T.items():
    for X, r in l:
        r = np.asarray(r, float)
        m = X[:, 1] > -130
        X, r = X[m], r[m]
        if not len(X):
            continue
        near = KT.query_ball_point(X, r + 0.5)
        near2 = KT.query(X)
        for k in set(OI[np.concatenate([np.array(q, int) for q in near] + [near2[1]])]):
            nm = NAMES[k]
            t = cKDTree(OBS[nm][0])
            d = t.query(X)[0]
            c = np.where(d < 4 if SOLID[k] else d < 2, True, False)
            if not c.any():
                continue
            ins = np.zeros(len(X), bool)
            ins[c] = M[nm].contains(X[c])
            o = np.where(ins, d + r, r - d)
            j = o.argmax()
            if o[j] > 0.3:
                key = (id, nm)
                if key not in bad or bad[key][0] < o[j]:
                    bad[key] = (o[j], X[j], int((o > 0.3).sum()))
        s = SK.q(X)[0] + r
        if s.max() > -0.1:
            print('SKIN', id, round(float(s.max()), 2), np.round(X[s.argmax()]))
for (a, b), (o, x, n) in sorted(bad.items(), key=lambda t: -t[1][0]):
    print(f'{a:20s} in {b:32s} {o:4.1f} mm, {n:3d} points, near {np.round(x).astype(int).tolist()}')
