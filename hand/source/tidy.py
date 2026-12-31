"""Last contacts between neighbours: the intrinsic tendons lie under the hoods."""

import pickle, trimesh
from digits import *

OWN = {1: ('lum1', 'dio1', 'pio1'), 2: ('lum2', 'dio2', 'dio3'), 3: ('lum3', 'dio4', 'pio2'), 4: ('lum4', 'pio3', 'adm', 'fdm')}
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
    dump('tidy', T)
