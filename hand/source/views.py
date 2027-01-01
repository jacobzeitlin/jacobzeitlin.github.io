"""For every structure, the turn about the long axis (degrees; 0 palm, 180 back) that shows most of it. Point z-buffers, all layers on and with only its own layer over ligaments and bones."""

from base import *
from multiprocessing import get_context

R = load('final')
LN = ['muscle', 'tendon', 'sheath', 'ligament', 'capsule', 'bone', 'nerve', 'artery', 'vein', 'nail', 'landmark', 'fascia', 'space', 'zone']
K = sorted((k for k in R if k != 'Skin'), key=lambda k: (LN.index(R[k][2]), k))
rng = np.random.default_rng(0)
PX = 0.5


def sample(v, f, step=0.32):
    a = np.linalg.norm(fnormals(v, f), axis=1) / 2
    n = int(max(300, a.sum() / step**2))
    i = rng.choice(len(f), n, p=a / a.sum())
    r = rng.random((n, 2))
    r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]
    return np.einsum('ij,ijk->ik', np.c_[1 - r.sum(1), r], v[f[i]])


S = [sample(*R[k][:2]) for k in K]
X = np.vstack(S)
I = np.repeat(np.arange(len(K)), [len(s) for s in S])
L = np.array([LN.index(R[k][2]) for k in K])
CLEAR = np.isin(L, [LN.index('space'), LN.index('zone')])  # see-through, and off when the app opens
UNDER = np.isin(L, [LN.index('ligament'), LN.index('bone')])
N = np.bincount(I, minlength=len(K))
ANG = np.arange(0, 360, 30)


def shot(a):
    t = np.radians(a)
    x = X[:, 0] * np.cos(t) + X[:, 2] * np.sin(t)
    z = -X[:, 0] * np.sin(t) + X[:, 2] * np.cos(t)
    g = np.floor((x + 200) / PX).astype(np.int64) * 4096 + np.floor((X[:, 1] + 200) / PX).astype(np.int64)
    out = []
    for own in (None, *range(len(LN))):
        m = ~CLEAR[I] if own is None else (L[I] == own) | UNDER[I]
        idx = np.where(m)[0]
        o = np.lexsort((-z[idx], g[idx]))
        q = idx[o]
        first = np.r_[True, g[q][1:] != g[q][:-1]]
        top = z[q][first][np.cumsum(first) - 1]
        vis = q[z[q] > top - 0.35]
        out.append(np.bincount(I[vis], minlength=len(K)))
    return out


if __name__ == '__main__':
    with get_context('fork').Pool(4) as p:
        V = np.array(p.map(shot, ANG))  # angle, scenario, structure
    A = V[:, 0] / N
    B = V[:, 1 + L, np.arange(len(K))] / N
    pen = np.array([0 if a in (0, 180) else 0.03 if a in (30, 330, 150, 210) else 0.05 for a in ANG])[:, None]
    sc = A + 0.6 * B - pen
    best = ANG[sc.argmax(0)]
    r = {k: int(best[i]) for i, k in enumerate(K)}
    r.update(sl=180, lt=180)
    json.dump(r, open(os.path.join(PARTS, 'views.json'), 'w'))
    print(len(X), 'points;', {int(a): int((best == a).sum()) for a in ANG})
    hid = [(k, round(float(A[:, i].max()), 2)) for i, k in enumerate(K) if A[:, i].max() < 0.06]
    print('hardly visible with everything on:', len(hid), hid[:40])
    print(
        {
            k: r[k]
            for k in (
                'sl',
                'lt',
                'ses_tr',
                'fpl',
                'epl',
                'a1_thumb',
                'dio1',
                'adm',
                'ecu',
                'tcl',
                'rcl_mcp_index',
                'ucl_mcp_index',
                'ucl_pip_long',
                'pol',
                'aol',
                'dic',
                'Pisiform bone',
                'Trapezium bone',
            )
        }
    )
