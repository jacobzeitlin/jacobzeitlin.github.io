"""Per-finger coordinate system: a smooth path through the bones, with cross-sections of bones and tendons."""

from shape import *


def slice_pts(v, f, o, n):
    d = (v - o) @ n
    e = edges(f) if not hasattr(f, 'e') else f.e
    a, b = e[:, 0], e[:, 1]
    m = (d[a] > 0) != (d[b] > 0)
    a, b = a[m], b[m]
    if len(a) == 0:
        return np.zeros((0, 3))
    t = d[a] / (d[a] - d[b])
    return v[a] + (v[b] - v[a]) * t[:, None]


class Finger:
    def __init__(s, i, step=1.0, start=0.55, stop=0.55, soft=2.5):
        fr = frames()[i]
        s.i = i
        s.fr = fr
        L = [b for b in fr if b]
        P, Q, R_, tag = [], [], [], []
        for j, b in enumerate(L):
            t0, t1 = (start, 1) if j == 0 else ((0, stop) if j == len(L) - 1 else (0, 1))
            n = max(3, int((t1 - t0) * b.len))
            for t in np.linspace(t0, t1, n):
                P.append(b.c(t))
                Q.append(b.p)
                R_.append(b.r)
                tag.append((j, t))
        P = np.array(P)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        n = int(d[-1] / step) + 1
        x = np.linspace(0, d[-1], n)
        ip = lambda A: np.stack([np.interp(x, d, A[:, k]) for k in range(3)], 1)
        s.C = gsmooth(ip(P), soft / step)
        s.Q = gsmooth(ip(np.array(Q)), 4 / step)
        s.R = gsmooth(ip(np.array(R_)), 4 / step)
        s.U = unit(np.gradient(s.C, axis=0))
        s.Q = unit(s.Q - (s.Q * s.U).sum(1, keepdims=True) * s.U)
        r = np.cross(s.U, s.Q)
        s.R = r * np.sign((r * s.R).sum(1, keepdims=True))
        s.x = x
        s.n = n
        s.step = step
        tag = np.array([(a, b) for a, b in tag])
        s.tag = tag
        s.d = d
        s.joint = [
            d[np.where(tag[:, 0] == j)[0][-1]] / 2 + d[np.where(tag[:, 0] == j + 1)[0][0]] / 2 for j in range(len(L) - 1)
        ]  # mcp, pip, dip along the path (thumb: mcp, ip)
        s.L = L

    def at(s, j, t):
        """path position of fraction t on bone j (0 MC, 1 P1, ...)"""
        m = s.tag[:, 0] == j
        return float(np.interp(t, s.tag[m, 1], s.d[m]))

    def k(s, x):
        return int(round(np.clip(x / s.step, 0, s.n - 1)))

    def to2(s, k, p):
        d = p - s.C[k]
        return np.c_[d @ s.R[k], d @ s.Q[k]]  # (radial, palmar)

    def to3(s, k, q):
        q = np.atleast_2d(q)
        return s.C[k] + q[:, :1] * s.R[k] + q[:, 1:] * s.Q[k]

    def sec(s, k, m, near=22):
        p = slice_pts(m[0], m[1], s.C[k], s.U[k])
        q = s.to2(k, p) if len(p) else np.zeros((0, 2))
        return q[np.hypot(*q.T) < near] if len(q) else q


def slips():
    """the four finger slips of each long tendon, W frame, tendon part only"""
    R = load('raw_extrinsic')
    out = {}
    for n in ('edc', 'fdp', 'fds'):
        v, f, t, lab = R[n]
        out[n] = []
        for i in range(4):
            own = lab[:, i]
            oth = np.delete(lab, i, 1).min(1)
            a, b, tf = cut(v, f, oth - own, (t,))
            out[n].append((*clean_keep(a, b, tf),))
    for n in ('fpl', 'epl', 'ei', 'edm', 'epb'):
        out[n] = R[n][:3]
    return out


def clean_keep(v, f, t, least=40):
    k, l = comps(len(v), f)
    c = np.bincount(l)
    g = f[c[l[f[:, 0]]] >= least]
    u, i = np.unique(g, return_inverse=True)
    return v[u], i.reshape(-1, 3), t[u]


if __name__ == '__main__':
    S = slips()
    save('slips', **S)
    B = bones()
    for i in range(1, 5):
        F_ = Finger(i)
        bs = merge([(b.v, b.f) for b in F_.L])
        print(FN[i], 'path %.0f mm, joints' % F_.x[-1], np.round(F_.joint, 0))
        for x in range(4, int(F_.x[-1]), 8):
            k = F_.k(x)
            b = F_.sec(k, bs)
            p = F_.sec(k, S['fdp'][i - 1])
            s = F_.sec(k, S['fds'][i - 1])
            e = F_.sec(k, S['edc'][i - 1])
            g = lambda q: f'r {q[:,0].min():5.1f}..{q[:,0].max():5.1f} p {q[:,1].min():5.1f}..{q[:,1].max():5.1f}' if len(q) else '-' * 30
            print(f'  x {x:3d} bone {g(b)} | fdp {g(p)} | fds {g(s)} | edc {g(e)}')
