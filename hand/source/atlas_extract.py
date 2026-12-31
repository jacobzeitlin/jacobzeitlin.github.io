"""Z-Anatomy objects the build needs, with their materials: python atlas_extract.py Startup.blend work/in/za.pkl"""

import bpy, pickle, sys
import numpy as np
from parts_list import BONES, MUS

SRC, DST = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=SRC, use_scripts=False, load_ui=False)
out = {}
for name in [*BONES, *MUS]:
    if name not in bpy.data.objects:
        continue
    o = bpy.data.objects[name]
    me = o.data
    M = np.array(o.matrix_world, dtype='f8')
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    v, f, p, m = np.empty(len(me.vertices) * 3, 'f4'), np.empty(n * 3, 'i4'), np.empty(n, 'i4'), np.empty(len(me.polygons), 'i4')
    me.vertices.foreach_get('co', v)
    me.loop_triangles.foreach_get('vertices', f)
    me.loop_triangles.foreach_get('polygon_index', p)
    me.polygons.foreach_get('material_index', m)
    out[name] = dict(
        v=v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], f=f.reshape(-1, 3), m=m[p], mats=[s.material.name if s.material else None for s in o.material_slots]
    )
pickle.dump(out, open(DST, 'wb'))
print(len(out), 'objects')
