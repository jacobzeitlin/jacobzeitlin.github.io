"""Finger-level fitting of the long tendons, and a remodelled FDS division (Camper's chiasm)."""

from finger import *

R = load('raw_extrinsic')
B = bones()
FIT = {}
bump = lambda x, c, w: np.exp(-(((x - c) / w) ** 2))


def fill(a):  # interpolate missing stations
    a = np.asarray(a, float)
    g = np.isfinite(a)
    return np.interp(np.arange(len(a)), np.where(g)[0], a[g])


class Track:
    """a tendon in finger coordinates: centre and half sizes at every station"""

    def __init__(s, F_, v, f):
        c, lo, hi = [], [], []
        for k in range(F_.n):
            q = F_.sec(k, (v, f), 20)
            if len(q) > 3:
                a, b = q.min(0), q.max(0)
                lo.append(a)
                hi.append(b)
            else:
                lo.append([np.nan] * 2)
                hi.append([np.nan] * 2)
        s.lo, s.hi = np.array(lo), np.array(hi)
        s.ok = np.isfinite(s.lo[:, 0])
        s.first, s.last = np.where(s.ok)[0][[0, -1]] if s.ok.any() else (0, 0)
        if s.ok.any():
            s.lo = np.stack([gsmooth(fill(s.lo[:, j]), 1.5) for j in (0, 1)], 1)
            s.hi = np.stack([gsmooth(fill(s.hi[:, j]), 1.5) for j in (0, 1)], 1)
        s.c = (s.lo + s.hi) / 2
        s.h = (s.hi - s.lo) / 2


def bone_edge(F_, bs, rc, side, half=2.2):
    """bone surface height under a tendon centred at rc: palmar (+1) or dorsal (-1)"""
    o = []
    for k in range(F_.n):
        q = F_.sec(k, bs)
        q = q[np.abs(q[:, 0] - rc[k]) < half] if len(q) else q
        o.append((q[:, 1].max() if side > 0 else q[:, 1].min()) if len(q) else np.nan)
    return gsmooth(fill(o), 1.2)


def place(F_, v, sel, dr, dp, x0=6.0, x1=14.0):
    """move selected vertices by (dr, dp) given per station, fading in from x0 to x1"""
    i = np.where(sel)[0]
    d, k = cKDTree(F_.C).query(v[i])
    near = d < 25
    i, k = i[near], k[near]
    w = ramp(((v[i] - F_.C[0]) @ F_.U[0]), x0, x1) if True else 1
    w = np.where(k > 0, ramp(k * F_.step, x0, x1), 0)
    v[i] += (w * dr[k])[:, None] * F_.R[k] + (w * dp[k])[:, None] * F_.Q[k]


def lab_of(r):
    return r[3].argmin(1)


if __name__ == '__main__':
    vp, fp, tp, lp = R['fdp']
    vs, fs, ts, ls = R['fds']
    ve, fe, te, le = R['edc']
    vp, vs, ve = vp.copy(), vs.copy(), ve.copy()
    parts = {}
    info = {}
    for i in range(1, 5):
        F_ = Finger(i)
        bs = merge([(b.v, b.f) for b in F_.L])
        mcp, pip, dip = F_.joint
        x = F_.x
        S = slips()
        # ---- flexors: clearance for volar plates and the FDS chiasm
        a = Track(F_, *S['fdp'][i - 1][:2])
        pb = bone_edge(F_, bs, a.c[:, 0], 1)
        cl = 0.35 + 0.95 * bump(x, mcp, 7) + 1.75 * bump(x, pip - 1, 6.5) + 0.75 * bump(x, dip, 4.5)
        gap = a.lo[:, 1] - pb
        dp = np.where(gap < cl, cl - gap, np.where(gap > cl + 1.1, (cl + 1.1 - gap) * ramp(x, mcp - 6, mcp + 4), 0))
        end = ramp(x, dip + 3, dip + 7)
        dp = dp * (1 - end) + (-0.25 - gap) * end
        dp = gsmooth(dp, 2.5)
        dp[a.last + 1 :] = dp[a.last]
        place(F_, vp, lab_of(R['fdp']) == i - 1, np.zeros(F_.n), dp)
        place(F_, vs, lab_of(R['fds']) == i - 1, np.zeros(F_.n), dp)
        # ---- extensor: down on the capsule, onto the midline by the PIP joint
        e = Track(F_, *S['edc'][i - 1][:2])
        db = bone_edge(F_, bs, np.where(x > mcp, e.c[:, 0] * (1 - ramp(x, mcp + 5, pip - 6)), e.c[:, 0]), -1)
        ge = db - e.hi[:, 1]
        ce = 0.55 + 0.5 * bump(x, mcp, 8) + 0.15 * bump(x, pip, 6)
        de = np.where(ge > ce, ge - ce, np.where(ge < ce - 0.3, ge - ce + 0.3, 0))
        de = np.clip(de, -2, 2.6)
        en = ramp(x, pip + 3, pip + 8)
        de = de * (1 - en) + (ge + 0.2) * en
        de = gsmooth(de, 2.5)
        de[e.last + 1 :] = de[e.last]
        dr = gsmooth(-e.c[:, 0] * ramp(x, mcp + 5, pip - 6), 2)
        dr[e.last + 1 :] = dr[e.last]
        place(F_, ve, lab_of(R['edc']) == i - 1, dr, de)
        info[i] = dict(joint=F_.joint, dp=dp, de=de)
        print(
            FN[i], 'flexor shift %.1f..%.1f' % (dp.min(), dp.max()), 'extensor shift %.1f..%.1f, sideways %.1f..%.1f' % (de.min(), de.max(), dr.min(), dr.max())
        )
    # ---- FDS: cut at the division over the proximal phalanx, then two slips around FDP, joined behind it, to the middle phalanx
    slipsets = {}
    for i in range(1, 5):
        F_ = Finger(i)
        bs = merge([(b.v, b.f) for b in F_.L])
        mcp, pip, dip = F_.joint
        x = F_.x
        sel = lambda r, v: cut(v, r[1], np.delete(r[3], i - 1, 1).min(1) - r[3][:, i - 1])
        P = Track(F_, *sel(R['fdp'], vp))
        D = Track(F_, *sel(R['fds'], vs))
        pb = bone_edge(F_, bs, P.c[:, 0], 1)
        L1 = pip - mcp
        x0 = mcp + 0.30 * L1
        ins0, ins1 = F_.at(2, 0.22), F_.at(2, 0.52)
        g = lambda tr, xx, j: np.interp(xx, x, tr.c[:, j])
        hw = lambda xx: np.interp(xx, x, P.h[:, 0])
        hh = lambda xx: np.interp(xx, x, P.h[:, 1])
        out = []
        j0 = x0 - 3
        for s in (1, -1):
            K = [
                (j0, g(D, j0, 0) + s * 0.75, g(D, j0, 1), 0),
                (x0 + 3, g(P, x0 + 3, 0) + s * 1.5, g(D, x0 + 3, 1) + 0.1, 25),
                (x0 + 0.22 * L1, g(P, x0 + 0.22 * L1, 0) + s * (hw(x0 + 0.22 * L1) + 0.75), g(P, x0 + 0.22 * L1, 1) + 0.35, 80),
                (x0 + 0.42 * L1, g(P, x0 + 0.42 * L1, 0) + s * (hw(x0 + 0.42 * L1) + 0.45), g(P, x0 + 0.42 * L1, 1) - 0.75, 125),
                (pip - 3.5, g(P, pip - 3.5, 0) + s * 1.05, g(P, pip - 3.5, 1) - hh(pip - 3.5) - 0.42, 176),
                (pip + 2.5, g(P, pip + 2.5, 0) + s * 1.35, g(P, pip + 2.5, 1) - hh(pip + 2.5) - 0.42, 184),
                (ins0, s * 2.7, np.interp(ins0, x, pb) - 0.1, 196),
                (ins1, s * 3.05, np.interp(ins1, x, pb) - 0.75, 205),
            ]
            K = np.array(K, float)
            xs = np.linspace(K[0, 0], K[-1, 0], 46)
            from scipy.interpolate import PchipInterpolator as PI

            rr, pp, an = (PI(K[:, 0], K[:, j])(xs) for j in (1, 2, 3))
            ks = [F_.k(q) for q in xs]
            C3 = np.array([[np.interp(q, x, F_.C[:, a]) for a in range(3)] for q in xs])
            RR, QQ = F_.R[ks], F_.Q[ks]
            X3 = C3 + rr[:, None] * RR + pp[:, None] * QQ
            a = np.radians(an) * s
            N = np.sin(a)[:, None] * RR + np.cos(a)[:, None] * QQ  # face normal turns from palmar, round the side, to dorsal
            t = (xs - xs[0]) / (xs[-1] - xs[0])
            w = np.interp(t, [0, 0.15, 0.45, 0.8, 1], [1.25, 1.25, 1.2, 1.35, 1.1])
            h = np.interp(t, [0, 0.15, 0.5, 0.85, 1], [0.95, 0.8, 0.55, 0.5, 0.3])
            X3 = gsmooth(X3, 1.2)
            ob = Obst([(b.v, b.f) for b in F_.L[1:3]])
            d, n = ob.q(X3)
            need = np.clip(h + 0.05 - d, 0, 2) * (1 - ramp(xs, ins0 - 2, ins1))
            X3 += gsmooth(need[:, None] * n, 1.5)
            out.append(sweep(X3, gsmooth(N, 1.2), w, h))
        # decussating fibres behind FDP, just proximal to and at the PIP joint
        slipsets[i] = dict(slips=out, x0=x0)
        print(FN[i], 'division %.0f mm past the MCP joint, insertion %.0f to %.0f mm past the PIP joint' % (x0 - mcp, ins0 - pip, ins1 - pip))
    save('fds_slips', **{str(k): v for k, v in slipsets.items()})
    save('fit_tendons', fdp=(vp, fp, tp, lp), fds=(vs, fs, ts, ls), edc=(ve, fe, te, le), info=info)
