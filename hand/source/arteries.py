"""Arteries, routed on this hand from published courses and measurements."""

from around import *

restore('nerves')
# ---------- arteries ----------
VF = ['n_ulnar', 'n_ulnar_deep']
RA = route(
    [(-21, -137, -22), (-15.5, -120, -21), (-10.5, -104, -19.5), (-6, -90, -17.5), (-1.5, -78, -14.8), (3.8, -69.5, -14.2), (8.8, -62.5, -16.5), (12.0, -56, -20.5), (13.5, -49, -22.5), (13.8, -41, -20.5), (12.8, -35.5, -16.5)],
    [1.35, 1.35, 1.3, 1.25, 1.15], skip=['dio1'], tag='radial',
)
put('a_radial', 'artery', RA)
UA = route(
    [(-45.8, -137, -30.5), (-44.0, -125, -28.5), (-41.7, -112, -26.0), (-37.2, -100, -21.8), (-34.2, -88, -17.8), (-31.6, -78, -14.2), (-28.9, -70, -10.6), (-24.5, -60, -4.4), (-23.2, -53, -0.8), (-23.4, -46, -0.6), (-25.0, -38, -1.4)],
    [1.3, 1.3, 1.25, 1.2, 1.1], skip=['fds_m', 'fdp_m', 'pq', 'fdp_small', 'apo', 'pb'], tag='ulnar artery',
)
put('a_ulnar', 'artery', UA)
AF = ['a_radial', 'a_ulnar']
# superficial arch: its furthest point about 32 mm beyond the ring finger's carpometacarpal joint and 52 mm beyond the wrist crease
SPA = route([UA[0][-1], (-25.6, -26, -3.0), (-23.4, -15, -3.4), (-18.0, -8.4, -2.7), (-11.5, -7.2, -2.0), (-5.0, -10, -1.6), (0.2, -17, -1.0), (2.8, -25, 2.8)], [1.1, 1.05, 1.0, 0.9, 0.8, 0.75], skip=['ub', 'pb'], free=[*AF, 'n_pcb'], a=2, tag='superficial arch')
put('a_spa', 'artery', SPA)
SPB = route([on('a_radial', near=(-1.5, -78, -14.8)), (1.0, -70, -8.8), (3.5, -62, -4.5), (5.0, -53, 2.5), (5.5, -43, 9.5), (5.0, -33, 9.8), SPA[0][-1]], [0.85, 0.75, 0.7], skip=['apb', 'fpb_s', 'op'], free=[*AF, 'a_spa', 'n_pcb'], a=3, b=2, tag='superficial palmar br. radial')
put('a_spb', 'artery', SPB)
# deep arch, across the metacarpals about 18 mm beyond the ring finger's carpometacarpal joint
DPA = route([RA[0][-1], (10.0, -30.5, -13), (3, -25.5, -13.2), (-6, -22.5, -14.8), (-14, -21.8, -16.2), (-22, -23.5, -16.0), (-27.0, -30, -14.0)], [1.1, 0.95, 0.8, 0.7, 0.65], skip=['dio1', 'adp_o', 'adp_t', 'pio1', 'dio2', 'dio3', 'pio2', 'odm', 'cmc_p', 'mc_p', 'ub'], free=[*AF], a=3, b=2, tag='deep arch')
put('a_dpa', 'artery', DPA)
DPB = route([on('a_ulnar', near=(-23.4, -47, -0.7)), (-26.6, -43.5, -4.4), (-28.4, -39, -10.0), (-28.4, -34, -13.2), DPA[0][-1]], [0.75, 0.65], skip=['odm', 'adm', 'fdm', 'pb', 'pisohamate', 'ub', 'tcl'], free=[*AF, 'a_dpa', 'n_ulnar_deep'], a=2, b=2, tag='deep br. ulnar')
put('a_dpb', 'artery', DPB)
FREE[:] = ['a_spa', 'a_dpa', *AF]

# common palmar digital arteries: palmar to the nerves in the palm, dividing just beyond them in the web
WA = [web_artery(i) for i in (1, 2, 3)]
CA = {}
for j, (a0, mid) in enumerate((((-6.5, -9, -2), (1.6, 6, 0.2)), ((-13.5, -7.2, -2), (-18.6, 4, -0.6)), ((-21.8, -12.5, -3), (-32.0, -1, -1.6)))):
    CA[j] = route([on('a_spa', near=a0), mid, WA[j] + A([[1.2, 1.4, 1.8][j], -13, -0.2]), WA[j]], [0.85, 0.8], skip=['ub', 'tlpa'], free=['a_spa'], a=3, tag=f'common artery {j + 2}')
    put(f'a_cpd{j + 2}', 'artery', CA[j])
FREE[:] = [*FREE, 'a_cpd2', 'a_cpd3', 'a_cpd4']
# the larger of the two digital arteries is the ulnar one in the index and long fingers, the radial one in the ring and small fingers (Leslie 1987)
for i, s, j in ((1, -1, 0), (2, 1, 0), (2, -1, 1), (3, 1, 1), (3, -1, 2), (4, 1, 2)):
    put(f'a_pd_{IX[i]}_{SIDE[s]}', 'artery', digital(i, s, 'a', [CA[j][0][-1]], [], 0.68 if s == (-1 if i < 3 else 1) else 0.52))
put('a_pd_small_u', 'artery', digital(4, -1, 'a', [on('a_spa', near=(-24.8, -20, -3.2))], [(-32.0, -17.0, 0.4), fp(4, 5, -4.0, 16.6), fp(4, 12, -6.2, 15.6), fp(4, 18, -7.4, 13.6), fp(4, 24, -10.0, 9.6), fp(4, 30, -9.7, 4.9)], 0.48, 38))
# thumb and radial side of the index
PP = route([on('a_radial', 0, t=1.0), (13.5, -29.5, -10.5), (17.5, -21, -5.2), (21.0, -13, 2.4), fp(0, 23, -7.6, 7.8)], [0.95, 0.85], skip=['adp_o', 'adp_t', 'dio1', 'fpb_d', 'ses_tu', 'op'], free=[*FREE], a=2, b=2, tag='princeps pollicis')
put('a_princeps', 'artery', PP)
RI = route([on('a_princeps', near=(12.5, -31, -12)), (14.6, -20, -9.8), (16.2, -4, -5.8), (18.6, 14, -1.0), fp(1, 28, 11.2, 3.6)], [0.72, 0.56], skip=['adp_t', 'adp_o', 'dio1'], free=[*FREE, 'a_princeps'], a=2, tag='radialis indicis')
put('a_radialis_indicis', 'artery', RI)
FREE[:] = [*FREE, 'a_princeps', 'a_radialis_indicis']
put('a_radialis_indicis', 'artery', digital(1, 1, 'a', [RI[0][-1]], [], 0.54, 38))
put('a_pd_thumb_u', 'artery', digital(0, -1, 'a', [PP[0][-1]], [fp(0, 25, -7.8, 5.4)], 0.72, 34))
put('a_pd_thumb_r', 'artery', digital(0, 1, 'a', [on('a_princeps', near=fp(0, 12, -6, 4))], [fp(0, 13, -1.0, 4.6), fp(0, 15.5, 3.4, 5.6), fp(0, 22, 7.7, 7.2)], 0.5, 32, ['fpb_d', 'fpb_s', 'apb', 'op', 'adp_o', 'adp_t', 'a1_thumb', 'ses_tu', 'ses_tr']))

# palmar metacarpal arteries: from the deep arch, on the interossei, to the common arteries near the webs
for j, (a0, x1) in enumerate((((-3, -23, -14), -1.0), ((-14, -22, -16), -19.5), ((-23, -24, -16), -33.0))):
    p0 = on('a_dpa', near=a0)
    q1 = on(f'a_cpd{j + 2}', near=WA[j] + A([0, -6, 0]))
    put('a_pma', 'artery', route([p0, p0 * 0.6 + A([x1, 4, -11.5]) * 0.4 + A([0, 0, 0.8]), A([x1, 6 - 3 * j, -9.5]), q1 + A([0.4, -9, -4.5]), q1], [0.45, 0.4], skip=['adp_t', 'dio2', 'dio3', 'dio4', 'pio1', 'pio2', 'pio3'], free=[*FREE, 'a_pma'], a=2, b=2, tag=f'palmar metacarpal {j + 1}'))

# loops that join the two digital arteries of a finger: at the necks of the proximal and middle phalanges, under the flexor tendons, and beyond the profundus insertion
for i in range(5):
    m, p, d = joints(i)
    F_ = D[i].F
    KA = {s: (f'a_pd_{IX[i]}_{SIDE[s]}' if (i, s) != (1, 1) else 'a_radialis_indicis') for s in (1, -1)}
    fl = [k for k in NAMES if P[k]['layer'] == 'sheath' and k.endswith(IX[i])] + ([f'vp_pip_{IX[i]}', f'vp_dip_{IX[i]}'] if i else ['vp_ip_thumb'])
    for x in ([p - 9.0, d - 7.0] if i else [p - 9.0]):
        b = outline(i, x)
        bs = F_.sec(F_.k(x), merge([(o.v, o.f) for o in F_.L]), 15)
        pm = np.median(bs[np.abs(bs[:, 0]) < 1.5][:, 1][bs[np.abs(bs[:, 0]) < 1.5][:, 1] > 0]) + 0.55
        hw = bs[:, 0].max()
        ends = {s: on(KA[s], -1, near=fp(i, x, s * 8, 2.0)) for s in (1, -1)}
        put(f'a_arch_{IX[i]}', 'artery', route([ends[1], fp(i, x, hw + 0.8, 1.2), fp(i, x, hw * 0.55, pm), fp(i, x, -hw * 0.55, pm), fp(i, x, -hw - 0.8, 1.2), ends[-1]], 0.3, skip=[*fl, *BURSA], free=[*KA.values(), f'n_pd_{IX[i]}_r', f'n_pd_{IX[i]}_u', f'a_arch_{IX[i]}'], a=2, b=2, step=0.6, gap=0.05, tag=f'loop {IX[i]} {x:.0f}'))
    x = (d if i else p) + 5.5
    e1, e2 = (TUBE[KA[s]][-1][0][-4] for s in (1, -1))
    t1, t2 = (TUBE[KA[s]][-1][0][-1] for s in (1, -1))
    put(f'a_arch_{IX[i]}', 'artery', route([e1, t1, fp(i, x + 2.6, 4.6, 3.8), fp(i, x + 4.2, 0, 4.9), fp(i, x + 2.6, -4.6, 3.8), t2, e2], 0.34, free=[*KA.values(), f'n_pd_{IX[i]}_r', f'n_pd_{IX[i]}_u', f'a_arch_{IX[i]}'], a=1, b=1, step=0.6, tag=f'loop {IX[i]} tip'))

# beyond the last loop: branches run through the pulp to a second arch near the tip, and dorsally to the nail bed
for i in range(5):
    m, p, d = joints(i)
    x0, e = (d if i else p) + 9.7, tuft(i)
    k = f'a_arch_{IX[i]}'
    C_ = TUBE[k][-1][0]
    arc = np.array([pulp(i, e - 1.8 - 2.4 * abs(a) / 60, a, 2.9) for a in np.linspace(66, -66, 9)])
    put(k, 'artery', (spline(arc, 24), np.full(24, 0.22)))
    for a0, a1 in ((36, 40), (0, 2), (-36, -38)):
        b = pulp(i, e - 1.8 - 2.4 * abs(a1) / 60, a1, 2.9)
        j = np.linalg.norm(C_ - fp(i, x0, 4.6 * np.sin(np.radians(a0)), 4.9), axis=1).argmin()
        mid = pulp(i, (x0 + e) / 2, (a0 + a1) / 2, 3.6)
        put(k, 'artery', (spline([C_[j], mid, b], 12), np.linspace(0.27, 0.22, 12)))
    for s in (1, -1):
        A_ = arc[0 if s > 0 else -1]
        put(k, 'artery', (spline([A_, pulp(i, e - 5.0, s * 86, 1.8), pulp(i, e - 5.5, s * 112, 1.8)], 10), np.linspace(0.22, 0.15, 10)))

# dorsal side: carpal arch, dorsal metacarpal arteries, thumb
def dz(x, y, off=1.0):
    return A([x, y, hit(wr, x, y, -1, off)])

ET = [k for k in NAMES if k.startswith(('edc', 'ecr', 'ei', 'edm', 'ecu', 'epl', 'c2s', 'c3s', 'c4s', 'c5s', 'c6s')) and not k.endswith('_m')]
p0, p1 = on('a_radial', near=(13.5, -50, -22)), on('a_ulnar', near=(-29, -71, -11))
UDB = route([p1, (-33.0, -65, -17), (-37.6, -58.5, -23), (-36.5, -51, -28)], [0.5, 0.45], skip=['fcu', 'ul', 'ut', 'uc', 'c6s', 'ecu', 'tfcc', 'prul'], free=[*FREE, 'n_dub', 'n_ulnar'], a=3, tag='dorsal carpal br. ulnar')
DCA = route([p0, dz(4, -46.5), dz(-6, -46.5), dz(-16, -47.5), dz(-27, -48.5), UDB[0][-1]], [0.55, 0.5, 0.45], skip=[*wr[:0], 'c4s', 'c2s', 'c3s', 'c5s', 'dic', 'ecrb', 'ecrl'], free=FREE, a=2, b=2, gap=0.05, tag='dorsal carpal arch')
put('a_dca', 'artery', UDB, DCA)
FREE[:] = [*FREE, 'a_dca']
for j, (xs, ys, k) in enumerate((((-3.2, -1.6, 0.6), (-34, -10, 12), 2), ((-17.4, -17.8, -19.0), (-34, -10, 8), 3), ((-28.6, -31.5, -35.5), (-36, -14, 2), 4))):
    dm = [f'dio{j + 2}']
    q = on(f'a_cpd{k}', 0, t=1.0)
    pts = [A([x, y, hit([*dm, *LAYER('bone')], x, y, -1, 0.8)]) for x, y in zip(xs, ys)]
    w = A([q[0], q[1] + 1, hit('skin', q[0], q[1] + 1, -1, -4.5)])
    put(f'a_dma{j + 2}', 'artery', route([on('a_dca', 1, near=pts[0] + A([0, -10, 0])), *pts, w, q], [0.5, 0.45, 0.35], skip=['mc_d', 'cmc_d', 'c4s', 'c2s', 'c3s', 'c5s', f'dtml_{IX[k - 1]}_{IX[k]}', 'junct_index_long', 'junct_long_ring', 'junct_ring_small'], free=[*FREE, f'a_cpd{k}'], a=2, b=3, gap=0.08, tag=f'dorsal metacarpal {j + 2}'))
    a, b = j + 1, j + 2  # short branches to the backs of the two fingers
    for i, s in ((a, -1), (b, 1)):
        m, p, d = joints(i)
        S = shell(i, [m + 11, m + 0.6 * (p - m), p - 5], [s * 112, s * 122, s * 132], 0.25, lift=0.15)
        put(f'a_dma{j + 2}', 'artery', follow([w], S, [0.3, 0.2], f'  dorsal digital {IX[i]} {SIDE[s]}', a=2, skip=(), free=[*FREE, f'a_dma{j + 2}', *[k_ for k_ in TUBE if k_.startswith(('n_dd', 'n_db'))]]))
D1 = [A([x, y, hit(['dio1', 'Second metacarpal bone'], x, y, -1, 0.8)]) for x, y in ((12.0, -28), (12.8, -8), (14.8, 10), (16.0, 20))]
m, p, d = joints(1)
put('a_dma1', 'artery', follow([on('a_radial', near=(13.8, -42, -21)), *D1], shell(1, [m + 2, m + 9, m + 0.75 * (p - m)], [112, 114, 128], 0.36, lift=0.3), [0.5, 0.45, 0.25], 'dorsal metacarpal 1', a=2, skip=['dio1'], free=[*FREE, 'n_dd_index_r', 'n_srn']))
m, p, d = joints(0)
for s, nm in ((1, 'r'), (-1, 'u')):
    st = on('a_radial', near=(11.0, -58, -19)) if s > 0 else on('a_princeps', near=(17.5, -21, -5))
    lead = [beside(0, 3, 125, 1.7), beside(0, 14, 122, 1.7)] if s > 0 else [(24.0, -14.0, -2.5)]
    put(f'a_dth_{nm}', 'artery', follow([st, *lead], shell(0, [m + 5, m + 16, p - 4], [s * 116, s * 128, s * 138], 0.32, lift=0.15), [0.45, 0.4, 0.25], f'dorsal thumb {nm}', a=3, skip=['adp_t', 'adp_o', 'dio1', 'op', 'epb', 'apl'], free=[*FREE, 'n_dd_thumb_r', 'n_dd_thumb_u', 'n_srn']))
# anterior interosseous artery, on the membrane beside its nerve; its dorsal branch goes through to the back of the wrist
AI = route([(-31, -137, -43.5), (-29.5, -118, -41.5), (-26.5, -100, -37.5), (-24.5, -88, -33.5), (-20.5, -76, -19.5), (-18, -69, -14.8)], [0.75, 0.6, 0.4], skip=['pq', 'srl', 'lrl', 'prul'], skin=None, gap=0.05, free=['n_ain'], tag='anterior interosseous')
AD = route([on('n_ain', near=(-28.5, -101, -37)) + A([2.0, 0, -0.5]), (-24.0, -95, -39.5), (-17.6, -86, -39.6), dz(-13.4, -79, 1.0), dz(-11.4, -72, 1.0), dz(-10.4, -62, 0.8), on('a_dca', 1, near=(-13, -47, -30))], [0.5, 0.4], skip=['ei_m', 'epl_m', 'edc_m', 'c4s', 'pq', 'dic', 'drc', 'edc_index', 'edc_long'], skin=None, gap=0.05, free=['n_pin', 'n_ain', 'a_dca'], a=3, b=2, tag='  its dorsal branch')
put('a_aia', 'artery', AI, AD)

# posterior interosseous artery, between the small finger's extensor and extensor carpi ulnaris; it ends in the dorsal carpal arch
PI = route([(-31.5, -137, -51), (-32.5, -118, -49.5), (-33.0, -102, -45.5), (-32.5, -88, -39.5), (-31.5, -76, -35.5), dz(-30.0, -64, 0.8), on('a_dca', 1, near=(-27, -48.5, -29))], [0.6, 0.45], skip=['edm_m', 'ecu_m', 'ei_m', 'epl_m', 'edc_m', 'c5s', 'c4s', 'c6s', 'er', 'dic', 'drc'], skin=None, gap=0.05, free=['a_dca', 'n_pin'], b=2, tag='posterior interosseous artery')
put('a_pia', 'artery', PI)
# palmar carpal arch, at the far edge of pronator quadratus
PCA = route([on('a_radial', near=(2.5, -71, -14.4)), *[(x, y, hit(wr, x, y, 1, 0.7)) for x, y in ((-3, -71.5), (-11, -72), (-19, -72))], on('a_ulnar', near=(-29.5, -72, -11.5))], [0.45, 0.35, 0.45], skip=['pq', 'ub', 'rb', 'fcrs', 'fdp_small', 'fdp_ring'], skin=None, gap=0.05, free=[*FREE, 'a_aia', 'n_median'], a=2, b=2, tag='palmar carpal arch')
put('a_pca', 'artery', PCA)

# scaphoid: most of the bone, with the whole proximal pole, is supplied through its dorsal ridge; the tubercle region from the palmar side (Gelberman and Menon 1980)
SCA = bones()['Scaphoid bone'][0]


def onto(p, far=0.05):
    """the point of the scaphoid's surface nearest p"""
    return SCA[np.linalg.norm(SCA - A(p), axis=1).argmin()] * (1 - far) + A(p) * far


s0 = on('a_radial', near=(12.5, -54.5, -21))
for q in ((3.5, -55.5, -23.5), (1.5, -58.5, -24.5), (6.0, -53.5, -22.0)):
    e = onto(q)
    put('a_scaph_d', 'artery', route([s0, (s0 + e) / 2 + A([0, 0, -1.6]), e], [0.4, 0.28], skip=['drc', 'dic', 'ecrl', 'ecrb', 'c2s', 'stt', 'sl', 'Scaphoid bone', 'rsc'], skin=None, free=[*FREE, 'a_scaph_d', 'a_dca', 'n_srn'], a=1, b=1, step=0.6, gap=0.05, tag='scaphoid, dorsal ridge'))
s0 = on('a_spb', near=(3.2, -63, -5))
for q in ((5.0, -56.5, -8.0), (2.5, -58.5, -9.0)):
    e = onto(q)
    put('a_scaph_p', 'artery', route([s0, (s0 + e) / 2 + A([0.3, 0, 0.8]), e], [0.36, 0.25], skip=['rsc', 'lrl', 'fcrs', 'fcr', 'tcl', 'sc', 'stt', 'Scaphoid bone', 'op', 'apb'], skin=None, free=[*FREE, 'a_scaph_p', 'a_spb', 'n_pcb', 'n_lacn'], a=1, b=1, step=0.6, gap=0.05, tag='scaphoid, palmar'))

if __name__ == '__main__':
    finish('arteries')
