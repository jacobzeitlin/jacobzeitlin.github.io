"""Every structure except the skin: id -> dict(layer, v, f, by[, t]).  by: atlas (Z-Anatomy / BodyParts3D geometry, refitted), o3 (Open3DModel), model (built for this app from published anatomy)"""

import re
from finger import *


def allparts():
    P = {}
    OUT, APO = load('tendons')
    R = load('raw_extrinsic')
    FX = load('hoodfix')
    for k, o in OUT.items():
        P[k] = dict(layer=o['layer'], v=FX.get(k, o['v']), f=o['f'], by=o.get('by', 'model' if k in ('tcl',) else 'atlas'))
    P['pq'] = dict(layer='muscle', v=R['pq'][0], f=R['pq'][1], by='atlas')
    P['apo'] = dict(layer='sheath', v=APO[0], f=APO[1], by='atlas')
    for k, o in load('raw_intrinsic').items():
        P[k] = dict(layer='muscle', v=o[0], f=o[1], t=o[2], by='o3' if k[:3] == 'pio' else 'atlas')
    for n in ('dparts', 'wrist', 'sheaths', 'hoods', 'extras'):
        for k, o in load(n).items():
            assert k not in P, k
            P[k] = dict(o)
    for k, v in load('tidy').items():
        assert len(v) == len(P[k]['v']), k
        P[k]['v'] = v
    a, b = P['ub'], P.pop('ub4')
    a['v'], a['f'] = merge([(a['v'], a['f']), (b['v'], b['f'])])
    for k, (v, f) in bones().items():
        P[k] = dict(layer='bone', v=v, f=f, by='atlas')
    # readable ids: fingers by name, 1 (index) to 4 (small) in the build scripts
    N = ['', 'index', 'long', 'ring', 'small']
    Q = {}
    for k, o in P.items():
        m = re.fullmatch(r'(fdp|fds|edc|hood_|lb_|tri_|[ru]trl_|[ru]orl_)([1-4])', k)
        j = re.fullmatch(r'(junct|dtml)_([1-3])', k)
        if re.fullmatch(r'edc[1-4]', k):  # past the middle of the proximal phalanx the tendon is the central slip
            i = int(k[3])
            F_ = Finger(i)
            c = F_.k(F_.joint[0] + 0.5 * (F_.joint[1] - F_.joint[0]))
            t = np.where(np.linalg.norm(o['v'] - F_.C[c], axis=1) < 45, (o['v'] - F_.C[c]) @ F_.U[c], -9.0)
            Q['cslip_' + N[i]] = dict(o, **dict(zip('vf', cap(*cut(o['v'], o['f'], t)))))
            o = dict(o, **dict(zip('vf', cap(*cut(o['v'], o['f'], -t)))))
        Q[f"{m[1].rstrip('_')}_{N[int(m[2])]}" if m else f'{j[1]}_{N[int(j[2])]}_{N[int(j[2]) + 1]}' if j else 'ucl_cmc_thumb' if k == 'ucl1' else k] = o
    return Q


# the layer a structure is shown in, where that differs from 'built', the layer the other scripts know it by
SHOWN = {r'tcl|pcl|nat|commis_[pd]|(tri|[ru]trl|[ru]orl)_\w+': 'ligament', r'apo|tlpa|er|septa_\w+': 'fascia'}


def everything():
    """allparts() and what is built round it: capsules and small ligaments, nerves, vessels, nails, landmarks, spaces, zones"""
    P = allparts()
    for n in ('small', 'nerves', 'arteries', 'veins', 'nails', 'marks', 'spaces'):
        o = load(n)
        for k, q in (o[0] if isinstance(o, tuple) else o).items():
            assert k not in P, k
            P[k] = dict(q)
    for k in P:
        P[k]['built'] = P[k]['layer']
        P[k]['layer'] = next((l for r, l in SHOWN.items() if re.fullmatch(r, k)), P[k]['layer'])
    return P


if __name__ == '__main__':
    import collections

    P = everything()
    L = collections.defaultdict(lambda: [0, 0])
    for k, o in P.items():
        L[o['layer'], o['by']][0] += 1
        L[o['layer'], o['by']][1] += len(o['f'])
    print(len(P), sum(len(o['f']) for o in P.values()))
    print(dict(L))
    print(sorted(k for k in P if 'thumb' in k))
    print([k for k, o in P.items() if len(o['f']) > 4500])
    print('tcl keys', {k for k in load('tendons')[0]['tcl']}, load('tendons')[0]['tcl'].get('by'))
