"""Nerves, routed on this hand from published courses and measurements."""

from around import *

# ---------- nerves of the palm ----------
# median: between the superficial and deep flexors, then beside the index profundus tendon and under the transverse carpal ligament
M1 = route([(-31, -137, -27), (-29, -118, -25.3), (-26, -101, -20.6), (-21.2, -88, -16.4)], 1.4, skip=ids('fds', 'fdp') + ['fcrs'], gap=0.05, tag='median, forearm', step=1.5)
M2 = route([M1[0][-1], (-17.4, -84, -13.6), (-13.4, -79, -10.9), (-11.0, -72, -8.6), (-10.0, -62, -6.6), (-9.6, -50, -4.2), (-7.4, -42, -3.4), (-5.5, -33.5, -1.6)], [1.4, 1.4, 1.4, 1.4, 1.4, 1.35, 1.05], skip=TUNNEL + ['fdp_m', 'fds_m'], gap=0.05, tag='median, tunnel', step=1.5)
X = gsmooth(np.vstack([M1[0][:-1], M2[0]]), 1.2)
MN = (X, np.r_[M1[1][:-1], M2[1]])
put('n_median', 'nerve', MN, flat=(1.55, 0.88, A([0, 0, 1.0])))
MD = X[-2]
W2, W3, W4 = web_nerve(1), web_nerve(2), web_nerve(3)

# ulnar nerve and its two branches
U = route(
    [(-49, -137, -28.5), (-47.6, -125, -27), (-45.6, -112, -25.2), (-41.2, -100, -21.8), (-37.8, -88, -18.6), (-35.2, -78, -15.4), (-32.7, -70, -12), (-28.5, -61, -7.2), (-26.8, -54, -2.6), (-26.6, -48, -2.2)],
    1.35, skip=['fcu', 'fds_m'], gap=0.1, tag='ulnar',
)
put('n_ulnar', 'nerve', U)
UB = U[0][-1]
US = route([UB, (-27.6, -42, -2.8), (-29.0, -34, -2.8), (-30.2, -26, -2.6)], 0.95, a=3, tag='ulnar superficial')
put('n_ulnar_sup', 'nerve', US)
USE = US[0][-1]
UD = route(
    [UB, (-27.9, -43.6, -3.4), (-29.2, -40.4, -7.6), (-28.0, -37.2, -12.4), (-25.0, -34.8, -14.2), (-20, -31, -14.2), (-12, -27, -14), (-3, -25.5, -12.5), (5, -24.5, -12.5), (10.5, -22.5, -11.5)],
    [0.85, 0.8, 0.65, 0.45], skip=['odm', 'adm', 'fdm', 'pb', 'adp_o', 'adp_t', 'dio1', 'pisohamate', 'ub'], a=3, b=3, tag='ulnar deep',
)
put('n_ulnar_deep', 'nerve', UD)

# common digital nerves, then the proper digital nerves
C2 = route([MD, (-5.5, -26, -2.2), (-4, -8, -4), W2 + A([0, -16, -1.0]), W2 + A([0, -1, 0])], 0.95, skip=['ub'], a=2, tag='common 2')
put('n_cpd2', 'nerve', C2)
C3 = route([MD, (-8, -27, -2.6), (-13.5, -12, -3.2), W3 + A([1.0, -14, -2.0]), W3 + A([0, -1, 0])], 0.95, skip=['ub'], free=['n_cpd2'], a=4, tag='common 3')
put('n_cpd3', 'nerve', C3)
C4 = route([USE, (-31, -18, -3.2), W4 + A([1.5, -14, -2.4]), W4 + A([0, -1, 0])], 0.8, skip=['ub'], a=2, tag='common 4')
put('n_cpd4', 'nerve', C4)
FREE[:] = ['n_cpd2', 'n_cpd3', 'n_cpd4', 'n_median', 'n_ulnar_sup', 'n_ulnar_deep']
for i, s, c in ((1, -1, C2), (2, 1, C2), (2, -1, C3), (3, 1, C3), (3, -1, C4), (4, 1, C4)):
    put(f'n_pd_{IX[i]}_{SIDE[s]}', 'nerve', digital(i, s, 'n', [c[0][-1]], [], 0.72))
put('n_pd_index_r', 'nerve', digital(1, 1, 'n', [MD], [(-1.8, -26, -1.4), (8.0, -10, -2.6), (13.8, 0, -1.4), (16.3, 10, 0.8), fp(1, 28, 9.2, 7.5), fp(1, 37, 10.2, 6.5)], 0.8, 46))
put('n_pd_small_u', 'nerve', digital(4, -1, 'n', [USE], [(-33.5, -19, -1.0), fp(4, 5, -1.6, 14.9), fp(4, 12, -2.8, 14.4), fp(4, 18, -4.4, 12.9), fp(4, 24, -7.0, 10.9), fp(4, 30, -7.9, 7.2)], 0.7, 37))
put('n_pd_thumb_u', 'nerve', digital(0, -1, 'n', [MD], [(1.0, -26, 0.5), (10, -17, 6), (18.5, -10.5, 13.5), fp(0, 24, -6.0, 9.0)], 0.85, 33))
put('n_pd_thumb_r', 'nerve', digital(0, 1, 'n', [MD], [(2.0, -29, 3.0), (11, -22, 12.0), (18, -15, 17.5), fp(0, 20, -1.0, 11.5), fp(0, 26, 5.0, 9.5)], 0.85, 35))
RM = route([MD + A([0.4, 1.0, 0]), (-1.8, -30.5, -0.6), (1.6, -31.0, 2.6), (4.8, -35.5, 5.6), (8.5, -39, 7.0)], [0.6, 0.55, 0.4], skip=TH + ['tcl'], free=FREE + ['n_pd_thumb_r', 'n_pd_thumb_u', 'n_pd_index_r'], a=3, b=8, tag='recurrent motor')
put('n_rmb', 'nerve', RM)
CB = route([on("n_cpd4", near=(-31, -20, -3)), (-24, -20, -2.4), (-17, -15, -2.6), on('n_cpd3', near=(-13, -14, -3))], 0.4, skip=['ub'], free=FREE, a=2, b=2, tag='communicating')
put('n_comm', 'nerve', CB)

# Riche-Cannieu: joins the recurrent motor branch to the deep branch of the ulnar nerve, between the heads of flexor pollicis brevis (found in 55.5%, Roy 2016)
RC = route([on('n_rmb', near=(4.8, -35.5, 5.6)), (7.2, -31, 2.0), (8.6, -27.5, -4.5), (7.5, -25.5, -9.5), on('n_ulnar_deep', near=(6, -24.2, -12.3))], 0.35, skip=[*TH, 'adp_o', 'adp_t', 'rb', 'ub', 'dio1'], free=[*FREE, 'n_rmb', 'n_pd_thumb_r', 'n_pd_thumb_u', 'n_pd_index_r'], a=2, b=2, step=0.8, tag='Riche-Cannieu')
put('n_rca', 'nerve', RC)


# at the fingertip each nerve splits into twigs for the pulp and the nail bed
for i in range(5):
    m, p, d = joints(i)
    d = d if i else p
    e = tuft(i)
    for s in (1, -1):
        k = f'n_pd_{IX[i]}_{SIDE[s]}'
        X, r_ = TUBE[k][0]
        for t, q in (((0.55, 30, 3.0), (1.0, 14, 2.2)), ((0.55, 62, 2.2), (0.95, 58, 1.7)), ((0.45, 88, 1.8), (0.8, 104, 1.7))):
            w = [X[-3], X[-1], *[pulp(i, X_, s * a, u) for X_, a, u in ((d + 4 + t[0] * (e - d - 4), t[1], t[2]), (d + 4 + q[0] * (e - d - 4), q[1], q[2]))]]
            Y = spline(w, 14)
            put(k, 'nerve', (Y, np.linspace(r_[-1] * 0.7, 0.18, 14)))

# palmar cutaneous branch: leaves the median nerve about 45 mm above the wrist crease, runs beside flexor carpi radialis, then fans out under the palmar skin
PC = route([on('n_median', near=(-24, -102, -20)), (-25.0, -93, -10.6), (-20.0, -82, -7.0), (-14.2, -68, -1.6), (-10.8, -58, 1.6), (-8.5, -48, 5.0), pal(-6, -38, 3.2)], [0.7, 0.6, 0.5], skip=['apo', 'fds_m', 'fds_index'], free=['n_median'], a=3, tag='palmar cutaneous')
e = PC[0][-1]
put('n_pcb', 'nerve', PC, *[route([e, *[pal(x, y, d) for x, y, d in q]], [0.45, 0.3], skip=['apo'], skin=0.8, tag='  its branch') for q in (((-1, -30, 2.6), (6, -20, 2.0), (12, -8, 1.8)), ((-8, -28, 2.6), (-8, -14, 2.0)), ((-12, -32, 2.6), (-18, -22, 2.2), (-22, -12, 1.8)))])

# superficial radial nerve: comes out beside brachioradialis, divides about 51 mm above the radial styloid
def back(x, y, d):
    return dor(x, y, d)

SKB = ['er', 'br', 'apl', 'epb', 'epl', 'ecrl', 'ecrb']
S0 = route([(2.6, -137, -44), (4.0, -124, -41.5), (6.5, -112, -38)], 1.1, skip=(), skin=1.0, tag='superficial radial')
put('n_srn', 'nerve', S0)
E = S0[0][-1]
SP = route([E, (12, -92, -33), (17.0, -72, -27.5), (19.0, -58, -22), (23.5, -42, -13)], [0.95, 0.8], free=['n_srn'], skin=1.3, a=2, tag='SRN palmar division')
SD = route([E, (10.0, -92, -38.5), dor(11.0, -73, 1.7), dor(9.4, -59, 1.7), (9.6, -40, -27.5)], [0.95, 0.75, 0.68, 0.72], free=['n_srn'], skin=0.8, a=2, tag='SRN dorsal division')
put('n_srn', 'nerve', SP, SD)
FREE[:] = [*FREE, 'n_srn']

# lateral antebrachial cutaneous nerve: under the skin beside the radial artery, on the radial side of flexor carpi radialis, to the base of the thenar eminence; it joins the superficial radial nerve in 71% (Khadanovich 2024)
LA = route([(-11.5, -137, -19), (-8.0, -124, -19.5), (-4.0, -108, -18.5), (0.8, -92, -16.5), (4.6, -78, -13.0), (7.4, -66, -8.0), (11.0, -55, -0.5), (14.5, -46, 4.5)], [0.75, 0.7, 0.55, 0.35], skip=['apo'], free=['n_srn'], skin=0.9, a=2, b=2, tag='lateral antebrachial cutaneous')
LB = route([on('n_lacn', near=(6.5, -70, -10)) if 'n_lacn' in TUBE else LA[0][np.linalg.norm(LA[0] - A([6.5, -70, -10]), axis=1).argmin()], (11.0, -66, -13.5), (16.0, -62, -19.0), on('n_srn', near=(18.5, -60, -23))], 0.35, free=['n_srn'], skin=0.9, a=2, b=2, tag='  to the superficial radial')
put('n_lacn', 'nerve', LA, LB)
FREE[:] = [*FREE, 'n_lacn']


def dorsal(i, s, start, lead, r0, last, a0=130, a1=150):
    m, p, d = joints(i)
    d = d if i else p
    end = dict(tip=d + 5, pip=p - 4, mid=p + 0.6 * (d - p))[last]
    S = shell(i, [m + 4, end], [s * a0, s * a1], r0 * 0.75, lift=0.5)
    return follow([start, *lead], S, [r0, r0 * 0.8, r0 * 0.55], f'dorsal nerve {IX[i]} {SIDE[s]}', a=2, skip=(), skin=0.9)


put('n_dd_thumb_r', 'nerve', dorsal(0, 1, SP[0][-1], [fs(0, 6, 112, 2.2)], 0.6, 'tip', 100, 130))
put('n_dd_thumb_u', 'nerve', dorsal(0, -1, SD[0][-1], [dor(13.0, -28, 2.4), dor(20.5, -16, 2.4)], 0.6, 'tip', 130, 135))
SX = route([SD[0][-1], dor(6.0, -22, 2.4), dor(3.2, -6, 2.4)], [0.68, 0.55], free=FREE, skin=1.1, a=2, tag='SRN to the fingers')
put('n_srn', 'nerve', SX)
e = SX[0][-1]
put('n_dd_index_r', 'nerve', dorsal(1, 1, SD[0][-1], [dor(11.5, -20, 2.4), dor(14.5, 4, 2.4)], 0.6, 'mid'))
put('n_dd_index_u', 'nerve', dorsal(1, -1, e, [dor(1.2, 10, 2.4)], 0.55, 'mid'))
put('n_dd_long_r', 'nerve', dorsal(2, 1, e, [dor(-1.8, 8, 2.4)], 0.55, 'mid'))

# dorsal branch of the ulnar nerve: leaves about 64 mm above the ulnar head, reaches the back of the wrist beyond the styloid
B0 = route([on('n_ulnar', near=(-47.8, -127, -27.3)), (-47.8, -119, -31.5), (-48.8, -112, -35.6), (-50.2, -105, -39.4), (-49.9, -98, -39.4), (-47.5, -88, -36.5), (-44.5, -74, -32), (-43.2, -62, -29), (-43.4, -52, -26.5)], [1.1, 1.0, 0.95], skip=['fcu', 'pq', 'fds_m', 'fdp_m'], free=['n_ulnar'], skin=0.8, a=3, tag='dorsal ulnar')
put('n_dub', 'nerve', B0)
e = B0[0][-1]
FREE[:] = [*FREE, 'n_dub']
put('n_dd_small_u', 'nerve', dorsal(4, -1, e, [(-49.5, -36, -21), (-54.0, -16, -14.5)], 0.6, 'tip', 112, 140))
B1 = route([e, dor(-40, -36, 2.4), dor(-38.5, -16, 2.4)], [0.8, 0.7], free=FREE, skin=1.1, a=2, tag='dorsal ulnar, inner')
put('n_dub', 'nerve', B1)
e1 = B1[0][-1]
put('n_dd_small_r', 'nerve', dorsal(4, 1, e1, [dor(-39.5, -2, 2.4)], 0.55, 'tip'))
put('n_dd_ring_u', 'nerve', dorsal(3, -1, e1, [dor(-36.5, 2, 2.4)], 0.55, 'mid'))
B2 = route([on('n_dub', 1, near=(-40, -34, -30)), dor(-31, -20, 2.4), dor(-21.5, -4, 2.4)], [0.65, 0.6], free=FREE, skin=1.1, a=2, tag='dorsal ulnar, to web 3')
put('n_dub', 'nerve', B2)
put('n_dd_ring_r', 'nerve', dorsal(3, 1, B2[0][-1], [dor(-21.0, 6, 2.4)], 0.5, 'mid'))
put('n_dd_long_u', 'nerve', dorsal(2, -1, B2[0][-1], [dor(-18.6, 10, 2.4)], 0.5, 'mid'))

# dorsal branches of the proper digital nerves: to the back of the middle and distal phalanges of the index, long and ring fingers
for i in (1, 2, 3):
    m, p, d = joints(i)
    for s in (1, -1):
        X, r_ = TUBE[f'n_pd_{IX[i]}_{SIDE[s]}'][0]
        x0 = m + 0.45 * (p - m)
        st = X[np.linalg.norm(X - polar(i, x0, s * 53, 8), axis=1).argmin()]
        S = shell(i, [x0 + 3, x0 + 8, p - 2, p + 0.4 * (d - p), p + 0.75 * (d - p), d + 1], [s * a for a in (62, 88, 112, 128, 142, 150)], 0.38, lift=0.12)
        X = np.vstack([st, S])
        put(f'n_db_{IX[i]}', 'nerve', (X, np.linspace(0.45, 0.28, len(X))))

# deep nerves of the wrist
PIN = route([(-22, -137, -50.5), (-20, -118, -48.0), (-17, -98, -44.0), *[(x, y, hit(wr, x, y, -1, 0.9)) for x, y in ((-13.0, -88), (-11.0, -80), (-9.0, -72), (-7.8, -65), (-7.6, -58))]], [0.75, 0.7, 0.55], skip=['c4s', 'edc_m', 'ei_m', 'epl_m', 'ei', 'edc_index', 'edc_long'], skin=None, gap=0.05, tag='posterior interosseous')
put('n_pin', 'nerve', PIN)
AIN = route([(-34, -137, -42), (-32, -118, -40), (-28.5, -100, -37), (-26, -88, -33)], [0.7, 0.6, 0.45], skip=['pq'], skin=None, gap=0.05, tag='anterior interosseous')
put('n_ain', 'nerve', AIN)

if __name__ == '__main__':
    finish('nerves')
