"""Last contacts between neighbours: the intrinsic tendons lie under the hoods; terminal and profundus tendons end where they insert."""

import pickle, trimesh
from digits import *

OWN = {1: ('lum1', 'dio1', 'pio1'), 2: ('lum2', 'dio2', 'dio3'), 3: ('lum3', 'dio4', 'pio2'), 4: ('lum4', 'pio3', 'adm', 'fdm')}
END = {1: 5.0, 2: 3.5, 3: 3.3, 4: 3.1}
if __name__ == '__main__':
    HO, I = load('hoods'), load('raw_intrinsic')
    D = digits()
    T = {}
    for i in range(1, 5):
        h = trimesh.Trimesh(HO[f'hood_{i}']['v'], HO[f'hood_{i}']['f'], process=False)
        F_ = D[i].F
        H_ = cKDTree(h.vertices)
        for k in OWN[i]:
            o = I[k]
            v = T.get(k, o[0]).copy()
            near = np.where(H_.query(v)[0] < 4)[0]
            if len(near) < 5:
                continue
            st = cKDTree(F_.C).query(v[near])[1]
            C_ = F_.C[st]
            d = v[near] - C_
            r = np.linalg.norm(d, axis=1)
            u = d / r[:, None]
            P, ri, _ = h.ray.intersects_location(C_, u, multiple_hits=True)
            t = np.full(len(near), np.inf)
            np.minimum.at(t, ri, np.einsum('ij,ij->i', P - C_[ri], u[ri]))
            m = np.isfinite(t) & (r > t - 0.4) & (r < t + 3.0)
            if m.any():
                v[near[m]] = C_[m] + u[m] * (t[m] - 0.4)[:, None]
                T[k] = v
                print(k, 'under hood', FN[i], m.sum(), 'vertices, moved up to %.2f' % (r[m] - t[m] + 0.4).max())
    # The atlas carries the terminal tendon almost to the middle of the nail. It inserts 1.2 to 1.4 mm short of the germinal matrix
    # (Shum 2000, Schweitzer 2004), so it is drawn back to END mm past the base of the distal phalanx. The profundus tendons of the
    # index and long fingers stopped at the edge of the joint: they are carried on to the palmar base of the bone.
    from hoods import off_bone

    B_ = bones()
    ob = Obst([B_[k] for k in B_ if k.startswith(('Distal', 'Middle'))])
    OUT = load('tendons')[0]
    for k, v, f, i, end, x0 in [(f'lb_{i}', HO[f'lb_{i}']['v'], HO[f'lb_{i}']['f'], i, e, -3.0) for i, e in END.items()] + [
        (f'fdp{i}', OUT[f'fdp{i}']['v'], OUT[f'fdp{i}']['f'], i, 5.5, -4.0) for i in (1, 2)
    ]:
        F_ = D[i].F
        b = F_.L[-1].v
        w = np.linalg.svd(b - b.mean(0), full_matrices=False)[2][0]
        w *= np.sign(w @ (b.mean(0) - F_.C[F_.k(D[i].dip)]))
        o = b[(b @ w).argmin()]
        v = v.copy()
        t = (v - o) @ w
        m = (t > x0) & (np.linalg.norm(v - b.mean(0), axis=1) < 32)
        t1 = t[m].max()
        u = x0 + (t[m] - x0) * (end - x0) / (t1 - x0)
        v[m] += np.outer(u - t[m], w)
        if k[:3] == 'fdp':  # and its end is laid on the bone
            q = F_.Q[F_.k(D[i].dip + 3)]
            v[m] -= np.outer(1.1 * ramp(u, -0.5, end), q)
        else:  # and it bridges the joint instead of sinking into it
            n = -F_.Q[F_.k(D[i].dip + 3)]
            n = unit(n - (n @ w) * w)
            l = np.cross(w, n)
            Bv = np.vstack([Surf(*B_[x], 0.4).p for x in B_ if x.startswith(('Distal', 'Middle'))])
            Bv = Bv[np.linalg.norm(Bv - o, axis=1) < 14]
            c = (v[m] @ l).mean()
            z = np.arange(-6, end + 1.01, 0.5)
            band = lambda q, r: [q[(np.abs((q - o) @ w - a) < 0.6) & (np.abs(q @ l - c) < r)] for a in z]
            top_ = np.array([(q @ n).max() if len(q) else np.nan for q in band(Bv, 1.4)])
            top_ = np.interp(z, z[np.isfinite(top_)], top_[np.isfinite(top_)])
            top_ = np.array([max(((1 - (a - x) / (y - x)) * top_[p] + (a - x) / (y - x) * top_[q]) for p, x in enumerate(z) if x <= a for q, y in enumerate(z) if y >= a and y > x) if 0 < j < len(z) - 1 else top_[j] for j, a in enumerate(z)])
            low = np.array([np.quantile(q @ n, 0.04) if len(q) > 3 else np.nan for q in band(v, 1.4)])
            up = np.where(np.isfinite(low), top_ + 0.1 - low, np.nan)
            up = gsmooth(np.interp(z, z[np.isfinite(up)], up[np.isfinite(up)]), 1.0)
            v[m] += (np.interp(u, z, up) * ramp(u, x0, x0 + 1.5))[:, None] * n
        g = off_bone(v, ob, 0.05, cap_=2.0)
        v[m] = g[m]
        T[k] = v
        print(k, 'ended %.1f mm past the base of the distal phalanx, now %.1f' % (t1, end))
    dump('tidy', T)
