"""Extensor apparatus of the fingers: Open3DModel hoods, lateral bands and juncturae seated on these tendons; retinacular and triangular ligaments modelled."""

import pickle, trimesh
from digits import *
from o3 import o3

OUT, APO = load('tendons')
I = load('raw_intrinsic')
B = bones()
O = o3()
HN = {1: '2nd', 2: '3rd', 3: '4th', 4: '5th'}


def off_bone(v, ob, gap, rad=1.3, it=3, cap_=1.5):
    """move a thin slab off obstacles, both faces together"""
    v = v.copy()
    for _ in range(it):
        d, n = ob.q(v)
        need = np.clip(gap - d, 0, cap_)
        need[d < -cap_ - 0.6] = 0
        if need.max() < 0.03:
            break
        j = np.where(need > 0.02)[0]
        t = cKDTree(v[j])
        dd, jj = t.query(v, k=min(8, len(j)), distance_upper_bound=rad)
        dd = np.reshape(dd, (len(v), -1))
        jj = np.reshape(jj, (len(v), -1))
        w = np.where(np.isfinite(dd), 1 - (np.where(np.isfinite(dd), dd, rad) / rad) ** 2, 0)
        jj = np.where(np.isfinite(dd), jj, 0)
        q = w * need[j][jj]
        b = q.argmax(1)
        r = np.arange(len(v))
        v += (q[r, b])[:, None] * n[j][jj[r, b]]
    return v


def finger_coords(F_, v):
    k = cKDTree(F_.C).query(v)[1]
    d = v - F_.C[k]
    return k, (d * F_.R[k]).sum(1), (d * F_.Q[k]).sum(1)


def build(i):
    N = {}
    d = D[i]
    F_ = d.F
    mcp, pip, dip = d.mcp, d.pip, d.dip
    L2 = dip - pip
    bo = Obst([(b.v, b.f) for b in F_.L])
    f = FN[i]
    hv, hf = [O[k][:2] for k in O if k.startswith('Extensor hood') and HN[i] in k][0]
    lv, lf = [O[k][:2] for k in O if k.startswith('Lateral band') and HN[i] in k][0]
    hv, hf = trimesh.remesh.subdivide(hv, hf)
    hv = smooth(hv, hf, 4)
    mus = [k for k in {1: ('lum1', 'dio1', 'pio1'), 2: ('lum2', 'dio2', 'dio3'), 3: ('lum3', 'pio2', 'dio4'), 4: ('lum4', 'pio3', 'adm')}[i]]
    mo = Obst([I[k][:2] for k in mus])
    hv = off_bone(hv, bo, 0.15)
    lv = off_bone(lv, bo, 0.12)
    hv = off_bone(hv, mo, 0.12, cap_=0.9)
    # the digitorum tendon lies on the hood: sink the hood just below the tendon's surface
    k, r, p = finger_coords(F_, hv)
    top = np.full(len(hv), np.nan)
    for q in np.unique(k):
        s = (
            d.se[q] if d.x[q] < mcp + 2.5 or i not in (1, 4) else F_.sec(q, (OUT[f'edc{i}']['v'], OUT[f'edc{i}']['f']), 16)
        )  # the extra extensor dives under the hood just past the joint
        if len(s) < 4:
            continue
        m = k == q
        near_ = np.abs(s[:, 0][None] - r[m][:, None]) < 0.55
        t = np.where(near_, s[:, 1][None], 99).min(1)
        top[m] = np.where(near_.any(1), t, np.nan)
    sink = np.where(np.isfinite(top), np.clip(top + 0.42 - p, 0, 3), 0)
    Ad = adjacency(len(hv), hf)
    Ln = diags(1 / np.maximum(np.asarray(Ad.sum(1)).ravel(), 1)) @ Ad
    q_ = sink.copy()
    for _ in range(5):
        q_ = 0.4 * q_ + 0.6 * (Ln @ q_)
    sink = np.maximum(sink, q_)
    hv = hv + sink[:, None] * F_.Q[k]
    N[f'hood_{i}'] = dict(layer='tendon', v=hv, f=hf, by='o3')
    N[f'lb_{i}'] = dict(layer='tendon', v=lv, f=lf, by='o3')
    if i in (1, 4):
        e_ = 'ei' if i == 1 else 'edm'
        v_ = OUT[e_]['v'].copy()
        k_, r_, p_ = finger_coords(F_, v_)
        near_ = np.linalg.norm(v_ - F_.C[k_], axis=1) < 20
        w_ = np.where(near_ & (k_ > 0), ramp(k_ * F_.step, mcp + 1.5, mcp + 6.5), 0)
        dors = np.array([-H0[q][:, 1].min() if (H0 := d.bh)[q] is not None else 6 for q in k_])
        hgt = -p_ - dors
        v_ += (w_ * np.clip(hgt - 0.15 - 0.22 * np.clip(hgt, 0, 3), 0, 3))[:, None] * F_.Q[k_]
        N['fix_' + e_] = v_
    # where the lateral bands run, as angles from palmar on each side
    k, r, p = finger_coords(F_, lv)
    o = d.o[k]
    ang = np.degrees(np.arctan2(r - o[:, 0], p - o[:, 1]))
    A = {}
    for s in (1, -1):
        a = np.full(len(d.x), np.nan)
        lo = a.copy()
        for q in range(len(d.x)):
            m = (k == q) & (r * s > 0)
            if m.sum() > 2:
                a[q] = np.median(np.abs(ang[m]))
                lo[q] = np.abs(ang[m]).min()
        g = np.isfinite(a)
        A[s] = (gsmooth(np.interp(d.x, d.x[g], a[g]), 1.5), gsmooth(np.interp(d.x, d.x[g], lo[g]), 1.5))
        xl = d.x[g]
    N['info'] = (i, xl.min() - mcp, xl.max() - dip, bo.q(lv)[0].min())
    H = [hull(fat(h, 1.72)) if h is not None else None for h in d.bh]
    H2 = [hull(fat(h, 0.5)) if h is not None else None for h in d.bh]

    def surf(HH, a0, a1, n, sx=2.0):  # grid from angle a0(k) to a1(k)
        G = np.full((len(d.x), n, 2), np.nan)
        for q, h in enumerate(HH):
            if h is not None:
                G[q] = ray(h, d.o[q], np.linspace(a0[q], a1[q], n))
        for a in range(n):
            for j in (0, 1):
                g = np.isfinite(G[:, a, j])
                G[:, a, j] = np.interp(d.x, d.x[g], G[g, a, j])
        return smooth2(G, sx)

    K = np.ones(len(d.x))
    for s, sn in ((1, 'r'), (-1, 'u')):
        N[f'{sn}trl_{i}'] = dict(
            layer='tendon', by='model', **dict(zip('vf', d.patch(surf(H, s * 50 * K, s * (A[s][1] + 3), 11), pip - 4.5, pip + 2.5, t=0.4, nu=11, edge=0.7)))
        )
        # oblique retinacular: flexor sheath and proximal phalanx, palmar to the PIP axis, then up the side to the terminal tendon
        X = np.linspace(pip - 9.5, dip - 4.5, 34)
        a = np.interp(X, [pip - 9.5, pip - 2, pip + 3, pip + 0.45 * L2, dip - 4.5], [58, 68, 80, 112, 1e9])
        e_ = np.interp(X, d.x, A[s][0])
        a = np.minimum(a, np.where(X > dip - 7, e_, 1e9))
        a = np.where(a > 1e6, e_, a)
        a = gsmooth(a, 2.5)
        lift = np.interp(X, [pip - 9.5, pip - 4, pip + 3, pip + 8, dip - 4.5], [0.35, 1.12, 1.12, 0.55, 0.45])
        pts = []
        for x_, a_, l_ in zip(X, a, lift):
            q = d.F.k(x_)
            h = hull(fat(d.bh[q], l_))
            pts.append(ray(h, d.o[q], np.array([s * a_]))[0])
        P3 = d.lift3(X, gsmooth(np.array(pts), 1.6)[:, None])[:, 0]
        oo = d.lift3(X, np.stack([np.interp(X, d.x, d.o[:, j]) for j in (0, 1)], 1)[:, None])[:, 0]
        N[f'{sn}orl_{i}'] = dict(layer='tendon', by='model', **dict(zip('vf', sweep(P3, unit(P3 - oo), 0.62, 0.26, m=10))))
    a1, a2 = A[1][1], -A[-1][1]
    N[f'tri_{i}'] = dict(
        layer='tendon',
        by='model',
        **dict(
            zip(
                'vf',
                d.patch(surf(H2, np.maximum(A[1][0] - 2, 100), 360 - np.maximum(A[-1][0] - 2, 100), 13), pip + 0.28 * L2, dip - 7.0, t=0.32, nu=13, edge=0.6),
            )
        ),
    )
    return N


if __name__ == '__main__':
    D = digits()
    from multiprocessing import get_context

    with get_context('fork').Pool(4) as p:
        R_ = p.map(build, [1, 2, 3, 4], chunksize=1)
    ALL = {}
    FIX = {}
    for r in R_:
        i, a, b, c = r.pop('info')
        FIX.update({k[4:]: r.pop(k) for k in list(r) if k.startswith('fix_')})
        print(FN[i], 'lateral band from %.0f mm past the MCP joint to %.0f mm past the DIP joint, closest to bone %.2f' % (a, b, c))
        ALL.update(r)
    v, f, _ = O['Intertendinous connections of extensor digitorum']
    n, l = comps(len(v), f)
    ps = sorted([compact(v, f[l[f[:, 0]] == j]) for j in range(n)], key=lambda m: -m[0][:, 0].mean())
    al = Obst([(b[0], b[1]) for k, b in B.items() if 'metacarpal' in k])
    E = [Surf(OUT[f'edc{i}']['v'], OUT[f'edc{i}']['f']) for i in range(1, 5)]
    for j, (a, g) in enumerate(ps):
        a = off_bone(a, al, 0.3)
        ALL[f'junct_{j + 1}'] = dict(layer='tendon', v=a, f=g, by='o3')
        print('junctura', j + 1, 'centre', a.mean(0).round(0), 'closest to tendons index..small', [round(float(np.abs(e.q(a)[0]).min()), 1) for e in E])
    dump('hoods', ALL)
    dump('hoodfix', FIX)
    print(
        len(ALL),
        'parts,',
        sum(len(o['f']) for o in ALL.values()),
        'triangles; open:',
        [k for k, o in ALL.items() if len(rim(o['f']))],
        'not finite:',
        [k for k, o in ALL.items() if not np.isfinite(o['v']).all()],
    )
