"""Small muscles of the hand: move with the hand; separated into individual muscles."""

from muscles import *


def hand(name, budget, field=True, least=30):
    v, f = stl(MUS[name])
    v, f = clean(W(v), f, least)
    v, f = orient(v, f)
    v, f = decimate(v, f, budget)
    v, f = clean(v, f, 12)
    return v, f, (tendon_field(name, v, f, 25) if field else None)


def pieces(v, f, n):
    k, l = comps(len(v), f)
    c = np.bincount(l)
    return [np.where(l == i)[0] for i in np.argsort(-c)[:n]]


def sub(v, f, t, idx):
    m = np.zeros(len(v), bool)
    m[idx] = True
    g = f[m[f].all(1)]
    u, i = np.unique(g, return_inverse=True)
    return v[u], i.reshape(-1, 3), (t[u] if t is not None else None)


R = {}
for id, (n, b) in {
    'apb': ('Abductor pollicis brevis.r', 2600),
    'op': ('Opponens pollicis muscle.r', 2600),
    'fpb_s': ('Superficial head of flexor pollicis brevis.r', 1800),
    'fpb_d': ('Deep head of flexor pollicis brevis.r', 1800),
    'adp_o': ('Oblique head of adductor pollicis.r', 2200),
    'adp_t': ('Transverse head of adductor pollicis.r', 3000),
    'adm': ('Abductor digiti minimi of hand.r', 2600),
    'fdm': ('Flexor digiti minimi of hand.r', 2000),
    'odm': ('Opponens digiti minimi muscle of hand.r', 2200),
}.items():
    v, f, t = hand(n, b)
    R[id] = (move(v), f, t)
for id, n, k, b in (
    ('lum', 'Lumbrical muscles of hand.r', 4, 7000),
    ('dio', 'Dorsal interossei muscles of hand.r', 4, 9000),
    ('pio', 'Palmar interossei muscles.r', 3, 4200),
):
    v, f, t = hand(n, b, id != 'pio')
    ps = sorted(pieces(v, f, k), key=lambda p: -v[p][:, 0].mean())  # radial to ulnar
    for j, p in enumerate(ps, 1):
        a, g, s = sub(v, f, t, p)
        if s is None:
            y = a[:, 1]
            s = ramp(y, np.quantile(y, 0.70), np.quantile(y, 0.95))  # the atlas marks no tendon here: distal end only
        R[f'{id}{j}'] = (move(a), g, s)
for k, (v, f, t) in R.items():
    d = bone_sd(v)[0]
    print(
        f'{k:6s} f {len(f):5d} open {len(rim(f)):3d} bone gap min {d.min():5.2f} inside(<-.3) {(d<-.3).mean()*100:4.1f}% tendon {t.mean():.2f} x {v[:,0].min():.0f}..{v[:,0].max():.0f} y {v[:,1].min():.0f}..{v[:,1].max():.0f}'
    )
save('raw_intrinsic', **R)
