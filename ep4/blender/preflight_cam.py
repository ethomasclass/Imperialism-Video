"""Pre-flight A6 (camera clearance), exec'd by a scene script just before rendering: at the first and last body frame,
ray-cast from the camera through the frame centre and the four corners; print the nearest hit and its object.
Needs globals: sc, camo (the camera object) or sc.camera, TAG (log prefix), CAMN, PF_FRAMES (list)."""
import bpy
from mathutils import Vector


def _pf_clear():
    cam = sc.camera
    for f in PF_FRAMES:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        mw = cam.matrix_world
        o = mw.translation
        fr = cam.data.view_frame(scene=sc)
        best = (1e9, '-')
        for v in list(fr) + [sum(fr, Vector()) / 4]:
            d = (mw.to_3x3() @ v).normalized()
            hit, loc, nor, idx, ob, _ = sc.ray_cast(dg, o + d * 0.01, d, distance=60.0)
            if hit and (loc - o).length < best[0]:
                best = ((loc - o).length, ob.name)
        print(f'{TAG} CLEAR {CAMN} f{f:03d} nearest {best[0]:.2f} m ({best[1]})', 'FAIL' if best[0] < 0.3 else 'ok', flush=True)


try:
    _pf_clear()
except Exception as e:
    print(TAG, 'CLEAR failed', e, flush=True)
