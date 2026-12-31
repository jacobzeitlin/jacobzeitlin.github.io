"""Skin and nail surfaces from the Z-Anatomy scene (atlas metres), trimmed at atlas height CUT. Same joining steps as the first version."""

import bpy, bmesh, sys, pickle
import numpy as np

SRC, DST = sys.argv[1:3]
CUT = 0.931
bpy.ops.wm.open_mainfile(filepath=SRC, use_scripts=False, load_ui=False)
O = bpy.data.objects
SKIN = [
    'Anterior region of wrist',
    'Dorsal surfaces of digits of hand',
    'Dorsum of hand',
    'Palm',
    'Palmar surfaces of digits of hand',
    'Posterior region of wrist',
    'Radial foveola',
    'Anterior region of forearm',
    'Posterior region of forearm',
    'Lateral border of forearm',
    'Medial border of forearm',
]


def bake(names, levels, weld=0):
    bm = bmesh.new()
    for n in names:
        o = O[n]
        me = o.data.copy()
        me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            me.flip_normals()
        bm.from_mesh(me)
    if weld:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
        lay = bm.edges.layers.float.get('crease_edge')
        if lay:
            bm.edges.layers.float.remove(lay)
        for d in (1e-3, 2e-3, 3e-3):
            bmesh.ops.remove_doubles(bm, verts=list({v for e in bm.edges if e.is_boundary for v in e.verts if v.co.z < 1}), dist=d)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary and e.verts[0].co.z < 1], sides=0)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('t')
    bm.to_mesh(me)
    bm.free()
    t = bpy.data.objects.new('t', me)
    bpy.context.scene.collection.objects.link(t)
    m = t.modifiers.new('s', 'SUBSURF')
    m.levels = levels
    bm = bmesh.new()
    bm.from_mesh(t.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh())
    if max(v.co.z for v in bm.verts) > CUT:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, CUT), plane_no=(0, 0, 1), clear_outer=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.index_update()
    v = np.array([x.co[:] for x in bm.verts])
    f = np.array([[x.index for x in p.verts] for p in bm.faces])
    return v, f


r = dict(skin=bake([s + '.r' for s in SKIN], 2, 1e-4), nails=bake(['Nail plate.r'], 1))
pickle.dump(r, open(DST, 'wb'))
print({k: (len(v), len(f)) for k, (v, f) in r.items()})
