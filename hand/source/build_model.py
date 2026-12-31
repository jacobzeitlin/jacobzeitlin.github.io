"""Extract the right-hand bones and skin from the Z-Anatomy Blender atlas into models/hand.glb.
Usage: python build_model.py path/to/Startup.blend out.glb   (needs: pip install bpy numpy)
Each structure becomes its own named node, so further layers can be added the same way."""
import bpy, bmesh, re, struct, json, sys
import numpy as np
SRC, DST = sys.argv[1:3]
CUT = 0.915            # forearm is trimmed here (atlas height, metres)
SCALE = 10
CENTRE = np.array([-0.28, -0.04, 0.795])
bpy.ops.wm.open_mainfile(filepath=SRC, use_scripts=False, load_ui=False)
O = bpy.data.objects
CARPAL = 'Capitate|Hamate|Lunate|Pisiform|Scaphoid|Trapezium|Trapezoid|Triquetrum'
bones = [o.name for o in O if o.type == 'MESH' and re.fullmatch(
    rf'((Proximal|Middle|Distal) phalanx of \w+ finger of hand|\w+ metacarpal bone|({CARPAL}) bone|Radius|Ulna)\.r', o.name)]
assert len(bones) == 29, bones
SKIN = ['Anterior region of wrist', 'Dorsal surfaces of digits of hand', 'Dorsum of hand', 'Palm',
        'Palmar surfaces of digits of hand', 'Posterior region of wrist', 'Radial foveola',
        'Anterior region of forearm', 'Posterior region of forearm', 'Lateral border of forearm', 'Medial border of forearm']

def bake(names, levels, cut_fill, weld=0):
    bm = bmesh.new()
    for n in names:
        o = O[n]; me = o.data.copy(); me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0: me.flip_normals()
        # mark cartilage through material index
        idx = [1 if s.material and s.material.name == 'Cartilage' else 0 for s in o.material_slots]
        for p in me.polygons: p.material_index = idx[p.material_index] if idx else 0
        bm.from_mesh(me)
    if weld:
        before = len(bm.verts); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
        print('welded', before, '->', len(bm.verts), 'open edges', sum(e.is_boundary for e in bm.edges))
        for name in ('crease_edge',):                       # region borders are creased in the atlas; smooth them
            lay = bm.edges.layers.float.get(name)
            if lay: bm.edges.layers.float.remove(lay)
        # finger and palm patches do not share every border vertex: pull open borders together, then close what is left
        for d in (1e-3, 2e-3, 3e-3):
            rim = {v for e in bm.edges if e.is_boundary for v in e.verts if v.co.z < 1}
            bmesh.ops.remove_doubles(bm, verts=list(rim), dist=d)
        left = [e for e in bm.edges if e.is_boundary and e.verts[0].co.z < 1]
        print('open hand edges before fill', len(left)); bmesh.ops.holes_fill(bm, edges=left, sides=0)
        print('after', sum(e.is_boundary and e.verts[0].co.z < 1 for e in bm.edges))
        for f in bm.faces: f.smooth = True
        for e in bm.edges: e.smooth = True
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free()
    t = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(t)
    if levels:
        m = t.modifiers.new('s', 'SUBSURF'); m.levels = levels
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new(); bm.from_mesh(t.evaluated_get(dg).to_mesh())
    if max(v.co.z for v in bm.verts) > CUT:
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, CUT), plane_no=(0, 0, 1), clear_outer=True)
        if cut_fill:
            cap = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)['faces']
            bmesh.ops.split_edges(bm, edges=list({e for f in cap for e in f.edges}))   # flat cut face, own normals
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.normal_update(); bm.verts.index_update()
    v = np.array([x.co[:] for x in bm.verts]); n = np.array([x.normal[:] for x in bm.verts])
    f = np.array([[x.index for x in p.verts] for p in bm.faces])
    c = np.array([np.mean([p.material_index for p in x.link_faces] or [0]) for x in bm.verts])
    bm.free(); bpy.data.objects.remove(t)
    M = np.array([[-1, 0, 0], [0, 0, -1], [0, -1, 0.]])   # fingers up, palm towards the viewer
    return ((v - CENTRE) * SCALE) @ M.T, n @ M.T, f, c

lin = lambda *c: (np.array(c) / 255) ** 2.2 * 255                # vertex colours are linear in glTF
BONE, CART = lin(236, 217, 178), lin(186, 210, 220)
blob = b''; J = dict(asset=dict(version='2.0', generator='build_model.py', copyright='Z-Anatomy, CC BY-SA 4.0; derived from BodyParts3D, (c) The Database Center for Life Science, CC BY 4.0'),
    extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[])
def add(a, ctype, typ, target, stride=None, **kw):
    global blob
    b = a.tobytes(); b += b'\0' * (-len(b) % 4)
    bv = dict(buffer=0, byteOffset=len(blob), byteLength=len(b), target=target)
    if stride: bv['byteStride'] = stride
    J['bufferViews'].append(bv); blob += b
    J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType=ctype, count=len(a), type=typ, **kw)); return len(J['accessors']) - 1
def emit(name, kind, v, n, f, c):
    v = v.astype('<f4'); q = np.zeros((len(n), 4), 'i1'); q[:, :3] = np.round(n * 127)
    at = dict(POSITION=add(v, 5126, 'VEC3', 34962, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=add(q, 5120, 'VEC3', 34962, 4, normalized=True))
    if kind == 'bone':
        k = np.full((len(v), 4), 255, 'u1'); k[:, :3] = np.round(BONE + (CART - BONE) * c[:, None]); at['COLOR_0'] = add(k, 5121, 'VEC4', 34962, 4, normalized=True)
    assert len(v) < 65536
    J['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=add(f.astype('<u2').reshape(-1), 5123, 'SCALAR', 34963))]))
    J['nodes'].append(dict(name=name, mesh=len(J['meshes']) - 1, extras=dict(kind=kind))); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    print(f'{name:45} {len(v):6} verts {len(f):6} tris')
for b in sorted(bones): emit(b[:-2], 'bone', *bake([b], 1, True))
emit('Skin', 'skin', *bake([s + '.r' for s in SKIN], 2, False, weld=1e-4))
emit('Nails', 'nail', *bake(['Nail plate.r'], 1, False))
J['buffers'] = [dict(byteLength=len(blob))]
js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
open(DST, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(blob)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
