"""Open3DModel structures (prepared by the other thread, already in the corrected frame) -> W frame"""

from base import *


def read(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    J = json.loads(b[20 : 20 + n])
    B0 = 20 + n + 8
    out = {}
    T = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
    C = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)

    def acc(i):
        a = J['accessors'][i]
        bv = J['bufferViews'][a['bufferView']]
        t = np.dtype(T[a['componentType']])
        c = C[a['type']]
        o = B0 + bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        st = bv.get('byteStride', t.itemsize * c)
        x = np.ndarray((a['count'], c), t, b, o, (st, t.itemsize)).astype(float)
        if a.get('normalized'):
            x = np.maximum(x / {'i1': 127, 'u1': 255, '<i2': 32767, '<u2': 65535}[T[a['componentType']]], -1)
        return x

    for nd in J['nodes']:
        if 'mesh' not in nd:
            continue
        vs, fs, k = [], [], 0
        for p in J['meshes'][nd['mesh']]['primitives']:
            v = acc(p['attributes']['POSITION'])
            f = acc(p['indices']).astype(int).reshape(-1, 3)
            vs.append(v)
            fs.append(f + k)
            k += len(v)
        v = np.vstack(vs) * np.array(nd.get('scale', [1, 1, 1])) + np.array(nd.get('translation', [0, 0, 0]))
        assert 'rotation' not in nd and 'matrix' not in nd
        out[nd['name']] = (W(v), np.vstack(fs), nd.get('extras', {}))
    return out


def weld(v, f, tol=1e-3):
    k = np.round(v / tol).astype(np.int64)
    u, i, j = np.unique(k, axis=0, return_index=True, return_inverse=True)
    g = j.reshape(-1)[f]
    g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]
    return compact(v[i], g)


_o = None


def o3():
    global _o
    if _o is None:
        _o = {
            k: (*weld(v, f), e)
            for k, (v, f, e) in {
                **read(os.path.join(IN, 'o3', 'musculoskeletal.glb')),
                **{'BONE ' + a: b for a, b in read(os.path.join(IN, 'o3', 'bones_for_reference.glb')).items()},
            }.items()
        }
    return _o


if __name__ == '__main__':
    O = o3()
    from shape import Obst

    B = bones()
    S = {k: Surf(*m) for k, m in B.items()}
    ob = Obst(list(S.values()))
    for k, (v, f, e) in O.items():
        if k.startswith('BONE'):
            continue
        d = ob.q(v)[0]
        nc = comps(len(v), f)[0]
        print(
            f"{e.get('group','')[:10]:10s} {k[:62]:62s} v {len(v):5d} f {len(f):5d} pieces {nc:3d} open {len(rim(f)):4d} | gap to my bones min {d.min():5.1f} p5 {np.percentile(d,5):5.1f} | deeper than .5mm {(d<-.5).mean()*100:4.1f}%"
        )
