"""Measures the finished model against published distances, and prints both side by side.
Normal values are as quoted in a 2027 literature review supplied with the project; the studies are named beside each one."""

from around import *
from allparts import everything

A_ = everything()
V = lambda k: A_[k]['v']
T = {}
for n in ('nerves', 'arteries', 'veins'):
    T.update(load(n)[1])
B = bones()
cen = lambda k: trimesh.Trimesh(*B[k], process=False).center_mass
OUT_ = []


def say(name, got, lo, hi, src, unit_=' mm'):
    """one line: measured value, published range, and whether it falls inside"""
    got = np.atleast_1d(got)
    ok = all(lo <= g <= hi for g in got)
    OUT_.append(ok)
    print(f"{'  ' if ok else '<<'} {name:66s} {' '.join('%6.1f' % g for g in got):36s} normal {lo:g} to {hi:g}{unit_}  {src}")


def near_y(k, x, tol=1.5):
    """height (y) of a thin line on the skin at x"""
    v = V(k)
    m = np.abs(v[:, 0] - x) < tol
    return v[m][:, 1].mean() if m.any() else np.nan


path = lambda k: np.vstack([p for p, r in T[k]])
gap = lambda a, b: cKDTree(Surf(V(a), A_[a]['f'], 0.3).p).query(Surf(V(b), A_[b]['f'], 0.3).p)[0].min()


def station_on(i, pts):
    """distance along finger i, between the steps of its axis too"""
    F_ = FL[i]
    T_ = unit(np.gradient(F_.C, axis=0))
    j = cKDTree(F_.C).query(pts)[1]
    return F_.x[j] + ((pts - F_.C[j]) * T_[j]).sum(1)


def mid_station(i, k, half=1.5):
    """station where a crease crosses the palmar midline of finger i"""
    F_ = FL[i]
    v = V(k)
    j = cKDTree(F_.C).query(v)[1]
    r = ((v - F_.C[j]) * F_.R[j]).sum(1)
    return station_on(i, v)[np.abs(r) < half].mean()


f4 = (1, 2, 3, 4)
# ---------- bones
R_, U_ = V('Radius'), V('Ulna')
print('\nBONES')
rs, us = R_[R_[:, 1].argmax()], U_[U_[:, 1].argmax()]
say('radial styloid to ulnar styloid', np.linalg.norm(rs - us), 45, 59, 'Kilic 2009, mean 52')
lis = V('pt_lister').mean(0)
say('radial styloid to Lister tubercle', np.linalg.norm(rs - lis), 18, 28, 'Kilic 2009, mean 23')

# ---------- creases
print('\nCREASES')
dw = lambda k, x=None: near_y('cr_wrist_dist', cen(k)[0] if x is None else x) - (cen(k)[1])
say('distal wrist crease to center of scaphoid', dw('Scaphoid bone'), -4, 5, 'Bugbee 1993, 0.7')
say('  pisiform', abs(dw('Pisiform bone')), 0, 7, 'Bugbee 1993, 3.4')
say('  lunate', dw('Lunate bone'), 5, 13, 'Bugbee 1993, 9.2')
hk = V('Hamate bone')
hk = hk[hk[:, 2].argmax()]
say('  hook of hamate', hk[1] - near_y('cr_wrist_dist', hk[0]), 8, 17, 'Bugbee 1993, 12.6')
cmc = V('Trapezium bone')[cKDTree(V('First metacarpal bone')).query(V('Trapezium bone'))[0] < 1.6].mean(0)
say('  thumb CMC joint', cmc[1] - near_y('cr_wrist_dist', min(cmc[0], 14)), 14, 24, 'Bugbee 1993, 19.4')
say('  proximal edge of the flexor retinaculum', near_y('cr_wrist_dist', -10) - V('tcl')[np.abs(V('tcl')[:, 0] + 10) < 3][:, 1].min(), -4, 4, 'Yavuz 2013, 1.25')
J = {i: joints(i) for i in range(5)}
say('distal digital crease, proximal to DIP', [J[i][2] - mid_station(i, f'cr_dist_{IX[i]}') for i in f4], 5, 10, 'Bugbee 1993, 7 to 8')


def to_joint(i, x, k, part_=None):
    """how far crease k lies proximal to the joint at station x, straight along the finger there"""
    F_ = FL[i]
    v, f = V(k), A_[k]['f']
    if part_ is not None:  # the ribbons of a crease made of several, from proximal to distal
        n, l = comps(len(v), f)
        v = sorted((v[l == a] for a in range(n)), key=lambda q: station_on(i, q).mean())[part_]
    j = F_.k(x)
    d = v - F_.C[j]
    q = cKDTree(F_.C).query(v)[1]
    r = ((v - F_.C[q]) * F_.R[q]).sum(1)
    m = np.abs(r) < np.abs(r).min() + 1.5  # its palmar midline
    return -(d[m] @ unit(F_.C[j + 5] - F_.C[j - 5])).mean()


say('middle digital crease, proximal to PIP', [to_joint(i, J[i][1], f'cr_mid_{IX[i]}') for i in f4], 1, 5, 'Bugbee 1993, 2 to 3')
say('proximal digital crease, distal to MCP', [mid_station(i, f'cr_prox_{IX[i]}') - J[i][0] for i in f4], 14, 20, 'Bugbee 1993')
say('distal palmar crease, proximal to MCP (long, ring, small)', [fp(i, J[i][0], 0, 0)[1] - near_y('cr_dpc', fp(i, J[i][0], 0, 8)[0]) for i in (2, 3, 4)], 5, 12, 'Bugbee 1993, 6.8 to 10.3')
say('proximal palmar crease, proximal to MCP (index, long, ring)', [fp(i, J[i][0], 0, 0)[1] - near_y('cr_ppc', fp(i, J[i][0], 0, 8)[0]) for i in (1, 2, 3)], 7, 24, 'Bugbee 1993, 9.1 to 22.1')

# ---------- pulleys
print('\nPULLEYS')
def along(i, v, half=2.5):
    """the palmar midline points of a part, measured straight along the finger at that part (a bent joint would stretch the stations)"""
    F_ = FL[i]
    j = cKDTree(F_.C).query(v)[1]
    m = np.abs(((v - F_.C[j]) * F_.R[j]).sum(1)) < half
    c = v[m].mean(0)
    k = np.linalg.norm(F_.C - c, axis=1).argmin()
    return (v[m] - c) @ unit(F_.C[min(k + 4, len(F_.C) - 1)] - F_.C[max(k - 4, 0)]), c, F_.x[k]


def ext(i, k):
    """stations of the two ends of a pulley on the palmar midline"""
    s, c, x = along(i, V(k))
    return x + np.quantile(s, 0.01), x + np.quantile(s, 0.99)


L_ = lambda k: [np.ptp(ext(i, f'{k}_{IX[i]}')) for i in f4]
say('A1 length', L_('a1'), 5, 12, 'De Las Heras 2022, mean 9')
say('A2 length', L_('a2'), 12, 20, 'De Las Heras 2022, mean 16')
say('C1 length', L_('c1'), 5, 11, 'Dinc 2021, 7.7 to 9.4')
say('A3 length', L_('a3'), 2, 5, 'mean 3')
say('A4 length', L_('a4'), 5.5, 10, '6.8 to 8.8')
say('gap between A1 and A2', [ext(i, f'a2_{IX[i]}')[0] - ext(i, f'a1_{IX[i]}')[1] for i in f4], 0, 6, 'none in 18%')
pc = {i: (mid_station(i, f'cr_prox_{IX[i]}'), mid_station(i, f'cr_mid_{IX[i]}')) for i in f4}
say('A1 proximal edge: crease to A1 minus PIP crease to crease', [(pc[i][0] - ext(i, f'a1_{IX[i]}')[0]) - (pc[i][1] - pc[i][0]) for i in f4], -5, 5, 'Fiorini 2011, equal')
say('thumb A1 length', np.ptp(ext(0, 'a1_thumb')), 4, 7, 'Gnanasekaran 2018, 5.06')


def past(k, c, part_):
    """how far the proximal edge of thumb pulley k lies distal to crease c, straight along the thumb there"""
    s, m, x = along(0, V(k))
    F_ = FL[0]
    j = F_.k(x)
    u = unit(F_.C[j + 4] - F_.C[j - 4])
    return m @ u + np.quantile(s, 0.01) - (F_.C[j] @ u - to_joint(0, x, c, part_))


say('thumb A1 proximal edge, proximal to MCP crease', -past('a1_thumb', 'cr_prox_thumb', 0), 0, 4, 'Gnanasekaran 2018, 1.98')
say('thumb variable pulley proximal edge, distal to MCP crease', past('av_thumb', 'cr_prox_thumb', 0), 4, 11, 'Gnanasekaran 2018, 7.78')
say('thumb oblique pulley proximal edge, distal to MCP crease', past('ob_thumb', 'cr_prox_thumb', 0), 10, 20, 'Gnanasekaran 2018, 15.72')
say('thumb A2 proximal edge, proximal to IP crease', -past('a2_thumb', 'cr_dist_thumb', 0), 0, 6, 'Gnanasekaran 2018, 2.88')

# ---------- carpal and ulnar tunnels
print('\nTUNNELS')
t = V('tcl')
say('flexor retinaculum length', np.ptp(t[:, 1]), 21, 33, 'Sacks 2007, 25 to 31')
far = t[np.abs(t[:, 0] + 8) < 4][:, 1].max()
say('hook of hamate apex to distal edge', far - hk[1], 7, 18.2, 'Sacks 2007, 11 to 12')
say('distal edge to start of recurrent motor branch', T['n_rmb'][0][0][0][1] - far, -2, 9, 'Sacks 2007, 6.9')
say('distal edge to superficial arch', T['a_spa'][0][0][:, 1].max() - far, 7, 21, 'Olave 2001 to Sacks 2007, 7.3 to 18.8')
pis = cen('Pisiform bone')
at = lambda k, y: (lambda p: p[np.abs(p[:, 1] - y).argmin()])(path(k))
say('pisiform to median nerve, radial', at('n_median', pis[1])[0] - pis[0], 14, 22, 'Sora 2005, 18')
say('pisiform to ulnar nerve and artery, radial', [at(k, pis[1])[0] - pis[0] for k in ('n_ulnar', 'a_ulnar')], 3, 11, 'Sytsma 2018, 6.8')
say('hook of hamate to ulnar artery, radial', at('a_ulnar', hk[1])[0] - hk[0], -2, 5, 'Sytsma 2018, 1.26')
say('ulnar nerve divides, distal to proximal pisiform', T['n_ulnar'][0][0][-1, 1] - V('Pisiform bone')[:, 1].min(), 7, 17, 'Zeiss 1992, 12')
say('deep ulnar branch to hook of hamate', np.linalg.norm(path('n_ulnar_deep') - hk, axis=1).min(), 1, 8, 'Choi 2020, 5.4')

# ---------- arches
print('\nARCHES')
web, hook = np.array([0.0, 0]), hk
k_ = V('ln_kaplan')
a, b = k_[k_[:, 0].argmax()], k_[k_[:, 0].argmin()]
n_ = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm((b - a)[:2])
n_ = n_ if n_[1] > 0 else -n_
kd = lambda X: (X[:, :2] - a[:2]) @ n_
say('superficial arch, distal to Kaplan line', kd(path('a_spa')).max(), 6.7, 24, 'McLean 2008, 15.3')
say('deep arch, distal to Kaplan line', kd(path('a_dpa')).max(), 1.9, 11.5, 'McLean 2008, 6.7')
dwc = near_y('cr_wrist_dist', -14)
say('superficial arch, distal to wrist crease', T['a_spa'][0][0][:, 1].max() - dwc, 44, 60, 'McLean 2008, 51.8')
say('deep arch, distal to wrist crease', T['a_dpa'][0][0][:, 1].max() - dwc, 32, 48, 'McLean 2008, 40.1')
say('recurrent branch, proximal to Kaplan line', -kd(T['n_rmb'][0][0]).max(), 0, 9.5, 'Eskandari 2005, 4.4')
r_ = lambda k: np.median(np.concatenate([r for p, r in T[k][:1]]))
say('digital artery width, dominant side over the other', [r_('a_pd_index_u') / np.median(T['a_radialis_indicis'][1][1]), r_('a_pd_long_u') / r_('a_pd_long_r'), r_('a_pd_ring_r') / r_('a_pd_ring_u'), r_('a_pd_small_r') / r_('a_pd_small_u')], 1.05, 2, 'Leslie 1987', '')

# ---------- nerves at the wrist
print('\nNERVES')
w = V('cr_wrist_dist')
mx = at('n_median', dwc)[0]
say('median nerve at the wrist crease, share of wrist width from ulnar', (mx - w[:, 0].min()) / np.ptp(w[:, 0]) * 100, 42, 65, 'Payne 2017, near midpoint', ' %')
p = T['n_pcb'][0][0]
say('palmar cutaneous branch arises, proximal to wrist crease', dwc - p[0, 1], 30, 60, 'Bezerra 1986, 46')
q = at('n_pcb', dwc)
cx = lambda k, y: (lambda v: v[np.abs(v[:, 1] - y) < 1.5][:, 0].mean())(V(k))
say('  at the wrist, ulnar to FCR', cx('fcr', q[1]) - q[0], 1, 8, 'Jeong 2019, 4.08')
say('  at the wrist, radial to palmaris longus', q[0] - cx('pl', q[1]), 1, 9, 'Jeong 2019, 4.78')
e = p[-1]
say('  in the palm, from the thenar crease', np.abs(e[0] - V('cr_thenar')[np.abs(V('cr_thenar')[:, 1] - e[1]) < 2][:, 0].mean()), 0, 7, 'Watchmaker 1996, about 2')
s0 = path('n_srn')
say('superficial radial nerve divides, proximal to radial styloid', rs[1] - T['n_srn'][0][0][-1, 1], 40, 60, 'Abrams 1992, about 50')
say('  nearest to cephalic vein at the wrist', cKDTree(path('v_ceph')).query(s0[np.abs(s0[:, 1] + 62) < 10])[0].min(), 0, 8, 'Gupta 2026, mean 5.1')
say('  nearest to first compartment', gap('c1s', 'n_srn'), 0, 4, 'Robson 2008, within 4')
say('dorsal ulnar branch leaves, proximal to ulnar styloid', us[1] - T['n_dub'][0][0][0, 1], 38, 87, 'Park 2024, Poublon 2016')
c3 = {i: [np.linalg.norm(path(f'n_pd_{IX[i]}_{s}') - V(f'a1_{IX[i]}')[:, None], axis=2).min() for s in 'ru'] for i in f4}
say('digital nerves to A1 (radial, ulnar of index, long)', [*c3[1], *c3[2]], 1, 12, 'Zhong 2023, 3.6 to 11.9')
say('digital nerves to A1 (radial, ulnar of ring, small)', [*c3[3], *c3[4]], 1, 12, 'Zhong 2023')
X = T['n_pd_thumb_r'][0][0]
fpl = V('fpl')
j = cKDTree(D[0].F.C).query(X)[1]
jr = ((X - D[0].F.C[j]) * D[0].F.R[j]).sum(1)
fj = cKDTree(D[0].F.C).query(fpl)[1]
fr_ = ((fpl - D[0].F.C[fj]) * D[0].F.R[fj]).sum(1)
side = np.array([jr[a] - np.median(fr_[np.abs(D[0].F.x[fj] - D[0].F.x[j[a]]) < 1.5]) if (np.abs(D[0].F.x[fj] - D[0].F.x[j[a]]) < 1.5).any() else np.nan for a in range(len(X))])
print('   radial digital nerve of the thumb: side of FPL along its course', np.round(side[::4], 1), 'station', np.round(D[0].F.x[j][::4]), 'A1', np.round(ext(0, 'a1_thumb'), 1))
say('digital nerve depth at the proximal digital crease', [-SK.q(path(f'n_pd_{IX[i]}_{s}')[np.abs(station_on(i, path(f'n_pd_{IX[i]}_{s}')) - pc[i][0]) < 2])[0].mean() for i in (1, 2, 3) for s in 'ru'], 1.5, 4.5, 'Anthony 2019, 2.4')

# ---------- tendons and nail
print('\nTENDONS AND NAIL')
for nm, k, lo, hi, src in (('terminal tendon to germinal matrix', 'lb', 0.9, 2.0, 'Shum 2000, Schweitzer 2004, 1.2 to 1.4'),):
    say(nm, [station_on(i, V(f'nail_germ_{IX[i]}')).min() - np.quantile(station_on(i, V(f'{k}_{IX[i]}')), 0.999) for i in f4], lo, hi, src)


def mid_nail(i):
    """share of the nail plate under the proximal fold, in the middle of the nail"""
    a, b = V(f'nail_plate_{IX[i]}'), V(f'nail_epo_{IX[i]}')
    w = np.linalg.svd(a - a.mean(0), full_matrices=False)[2][0]
    w *= np.sign(w @ (a.mean(0) - b.mean(0)))
    l = np.linalg.svd((b - b.mean(0)) - np.outer((b - b.mean(0)) @ w, w), full_matrices=False)[2][0]
    m = lambda v: ((v - a.mean(0)) @ w)[np.abs((v - a.mean(0)) @ l) < 1.0]
    return 100 * (m(b).max() - m(a).min()) / np.ptp(m(a))


say('nail plate covered by the proximal fold', [mid_nail(i) for i in range(5)], 15, 35, 'about a quarter', ' %')
say('thumb: nail surface to bone at the proximal matrix', cKDTree(V('Distal phalanx of first finger of hand')).query(V('nail_plate_thumb')[station_on(0, V('nail_plate_thumb')) < station_on(0, V('nail_plate_thumb')).min() + 1.5])[0].min(), 0.6, 2.4, 'Kim 2022, 1.10')
q = station_on(0, V('ucl_mcp_thumb'))
say('UCL of thumb MCP: middle of its ends, proximal and distal to the joint', [J[0][0] - q[q < q.min() + 5].mean(), q[q > q.max() - 4].mean() - J[0][0]], 2, 8, 'review, 5.3 and 3.4')
er = V('er')
li = V('Radius')
ix = V('ecrl')[:, 1]
print('   EPL crosses ECRL/ECRB between y', *[np.round(y, 1) for y in (lambda m: (m.min(), m.max()) if len(m) else (0, 0))(np.array([y for y in range(-90, -35) if min(abs(cx('epl', y) - cx('ecrl', y)), abs(cx('epl', y) - cx('ecrb', y))) < 2.5]))], 'Lister y', round(lis[1], 1))
say('fcr insertion to deep arch', T['a_dpa'][0][0][:, 1].max() - V('fcr')[:, 1].max(), 1, 14, 'Bishop 1994, 2 to 3')
print('EDM pieces at y -25:', comps(len(V('edm')), A_['edm']['f'])[0], 'EIP x minus EDC index x at y -10:', round(cx('ei', -10) - cx('edc_index', -10), 1))
ps = {k: V(k)[np.abs(V(k)[:, 1] + 48) < 1.5][:, 2].mean() for k in ('fds_index', 'fds_long', 'fds_ring', 'fds_small', 'fdp_long', 'fpl')}
print('   palmar height in the tunnel', {k: round(v, 1) for k, v in ps.items()})
print('\n', sum(OUT_), 'of', len(OUT_), 'inside the published range')
