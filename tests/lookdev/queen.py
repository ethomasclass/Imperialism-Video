# Queen Liliʻuokalani, redesigned for the reimagined look (LOOK_BIBLE.md section 3): a chunky faceted figure,
# six heads tall, built from lofted parts, each part weighted to one bone of a simple skeleton.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python queen.py -- <out_dir>   (renders a turnaround)
# Or exec look.py then this file and call build_queen(loc, yaw) from a set script.
import bpy, math, os, sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if 'mat' not in globals():
    exec(compile(open(os.path.join(HERE, 'look.py'), encoding='utf-8').read(), 'look.py', 'exec'))

Q = dict(skin=PAL['skin'], skin_lit='#9c7150', dress=PAL['plum'], lace=PAL['lace'], hair=PAL['hair'], hair2='#5a524b', gold=PAL['gold'], eye='#1a1411')


def build_queen(loc=(0, 0, 0), yaw=0.0, pose='clasped', name='queen'):
    """returns (root empty, armature). pose: 'clasped' (hands at the waist) or 'window' (left hand out to a sill)"""
    parts = []
    M = lambda hexcol, **kw: mat(hexcol, **kw)
    m_skin, m_dress, m_lace, m_hair, m_gold, m_eye = M(Q['skin'], facet=0.05), M(Q['dress'], facet=0.09), M(Q['lace'], facet=0.04), M(Q['hair'], facet=0.10), M(Q['gold'], rough=0.35, spec=0.8, facet=0.0), M(Q['eye'], rough=0.3, spec=0.6, facet=0.0)

    def part(ob, bone):
        parts.append((ob, bone))
        return ob

    # ---- skirt: a twelve-sided faceted bell, a short train behind (+y)
    def skirt_ring(z, r, train=0.0):
        pts = []
        for i in range(12):
            a = 2 * math.pi * i / 12 + math.pi / 12
            rr = r * (1.0 + (train * max(0.0, math.sin(a)) ** 2 if train else 0.0))
            pts.append((math.cos(a) * rr * 1.0, math.sin(a) * rr * 0.9, z))
        return pts
    part(loft(name + '_skirt', [skirt_ring(0.02, 0.50, 0.35), skirt_ring(0.30, 0.42, 0.22), skirt_ring(0.62, 0.30, 0.08), skirt_ring(0.90, 0.215), skirt_ring(0.98, 0.20)], m_dress), 'hips')
    # ---- bodice: waist to shoulders, ten-sided, fuller through the chest
    part(loft(name + '_bodice', [ring(0, 0, 0.96, 0.20, 10, sy=0.78), ring(0, 0.0, 1.10, 0.225, 10, sy=0.82), ring(0, 0.01, 1.22, 0.235, 10, sy=0.78),
                                 ring(0, 0.01, 1.31, 0.215, 10, sy=0.72), ring(0, 0.0, 1.36, 0.10, 10, sy=0.9)], m_dress), 'chest')
    # ---- collar, neck, brooch
    part(loft(name + '_collar', [ring(0, 0, 1.345, 0.085, 10, sy=0.9), ring(0, 0, 1.43, 0.092, 10, sy=0.9)], m_lace), 'neck')
    part(cyl(name + '_neck', (0, 0, 1.33), (0, 0, 1.46), 0.062, m_skin, n=8), 'neck')
    br = part(cyl(name + '_brooch', (0, -0.095, 1.405), (0, -0.112, 1.405), 0.022, m_gold, n=5), 'neck')
    # ---- head: a faceted oval, the chin small, the brow broad; the face toward -y
    hr = [ring(0, 0.01, 1.455, 0.055, 10, sy=0.9), ring(0, 0.0, 1.50, 0.105, 10, sy=0.95), ring(0, 0.0, 1.575, 0.128, 10, sy=1.0),
          ring(0, 0.005, 1.65, 0.125, 10, sy=1.0), ring(0, 0.01, 1.715, 0.095, 10, sy=0.95), ring(0, 0.015, 1.75, 0.04, 10, sy=0.9)]
    head = part(loft(name + '_head', hr, m_skin), 'head')
    # hair: a cap over the top and back of the head, in two tones, swept to a low chignon
    cap = [ring(0, 0.02, 1.585, 0.142, 10, sy=1.0), ring(0, 0.02, 1.66, 0.14, 10, sy=1.02), ring(0, 0.02, 1.73, 0.105, 10, sy=0.98), ring(0, 0.02, 1.772, 0.04, 10)]
    hair = part(loft(name + '_hair', cap, m_hair, cap_bottom=False), 'head')
    for p in hair.data.polygons:                           # the front of the cap is cut away above the brow so the face shows
        c = sum((hair.data.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices)
        if c.y < -0.06 and c.z < 1.70:
            p.hide = True
    bmesh_del = [p.index for p in hair.data.polygons if p.hide]
    if bmesh_del:
        import bmesh as _bm
        bm = _bm.new()
        bm.from_mesh(hair.data)
        bm.faces.ensure_lookup_table()
        _bm.ops.delete(bm, geom=[bm.faces[i] for i in bmesh_del], context='FACES')
        bm.to_mesh(hair.data)
        bm.free()
        facet_tint(hair)
    part(rock(name + '_chignon', (0, 0.125, 1.63), 0.062, M(Q['hair2'], facet=0.1), seed=3, squash=(1.0, 0.8, 0.85)), 'head')
    # face: deep almond eyes, a straight brow, a wedge nose, a calm mouth
    for sx in (-1, 1):
        part(box(name + f'_eye{sx}', sx * 0.052 - 0.019, -0.128, 1.594, sx * 0.052 + 0.019, -0.112, 1.608, m_eye, bevel=0.004), 'head')
        part(box(name + f'_brow{sx}', sx * 0.056 - 0.03, -0.131, 1.624, sx * 0.056 + 0.03, -0.118, 1.634, m_hair, bevel=0.003), 'head')
    part(mesh_from(name + '_nose', [(-0.022, -0.118, 1.545), (0.022, -0.118, 1.545), (0, -0.152, 1.56), (0, -0.12, 1.60), (0, -0.125, 1.54)],
                   [(0, 1, 2), (0, 2, 3), (1, 3, 2), (0, 4, 1), (0, 3, 4), (1, 4, 3)], m_skin), 'head')
    part(box(name + '_mouth', -0.028, -0.125, 1.512, 0.028, -0.116, 1.52, M('#6b4232', facet=0.0), bevel=0.003), 'head')
    # ---- arms: leg-of-mutton puffs at the shoulder, tight sleeves, lace cuffs, mitten hands
    if pose == 'window':
        targets = {-1: ((-0.30, -0.08, 1.05), (-0.22, -0.30, 0.92)), 1: ((0.30, -0.06, 1.02), (0.16, -0.56, 1.02))}
    else:
        targets = {-1: ((-0.31, -0.08, 1.05), (-0.07, -0.22, 0.93)), 1: ((0.31, -0.08, 1.05), (0.07, -0.22, 0.93))}
    for sx in (-1, 1):
        sh = Vector((sx * 0.255, 0.0, 1.27))
        el, hd = Vector(targets[sx][0]), Vector(targets[sx][1])
        side = 'L' if sx > 0 else 'R'
        part(rock(name + f'_puff{side}', sh + Vector((sx * 0.03, 0, 0.02)), 0.10, m_dress, seed=11 + sx, n=2, squash=(1.0, 0.95, 1.05)), 'arm_' + side)
        part(cyl(name + f'_upper{side}', tuple(sh + Vector((sx * 0.02, 0, -0.05))), tuple(el), 0.058, m_dress, n=8, r1=0.05), 'arm_' + side)
        part(cyl(name + f'_fore{side}', tuple(el), tuple(el + (hd - el) * 0.86), 0.05, m_dress, n=8, r1=0.044), 'fore_' + side)
        part(cyl(name + f'_cuff{side}', tuple(el + (hd - el) * 0.84), tuple(el + (hd - el) * 0.98), 0.05, m_lace, n=8), 'fore_' + side)
        d = (hd - el).normalized()
        q = d.to_track_quat('Z', 'Y')
        hv = [q @ Vector(p) + hd for p in ((-0.042, -0.025, -0.01), (0.042, -0.025, -0.01), (0.042, 0.025, -0.01), (-0.042, 0.025, -0.01),
                                            (-0.036, -0.02, 0.085), (0.036, -0.02, 0.085), (0.036, 0.02, 0.085), (-0.036, 0.02, 0.085))]
        hand = part(mesh_from(name + f'_hand{side}', [tuple(v) for v in hv], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m_skin, bevel=0.006), 'fore_' + side)
        th = q @ Vector((-sx * 0.045, -0.02, 0.03)) + hd
        part(cyl(name + f'_thumb{side}', tuple(th), tuple(th + q @ Vector((-sx * 0.025, -0.01, 0.035))), 0.013, m_skin, n=6), 'fore_' + side)

    # ---- the skeleton: one bone per part group
    arm = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    bones = {'hips': ((0, 0, 0.95), (0, 0, 1.10), None), 'chest': ((0, 0, 1.10), (0, 0, 1.36), 'hips'), 'neck': ((0, 0, 1.36), (0, 0, 1.46), 'chest'),
             'head': ((0, 0, 1.46), (0, 0, 1.76), 'neck')}
    for sx, side in ((-1, 'R'), (1, 'L')):
        bones['arm_' + side] = ((sx * 0.255, 0, 1.27), targets[sx][0], 'chest')
        bones['fore_' + side] = (targets[sx][0], targets[sx][1], 'arm_' + side)
    made = {}
    for bn, (h, t, p) in bones.items():
        b = eb.new(bn)
        b.head, b.tail = h, t
        made[bn] = b
    for bn, (h, t, p) in bones.items():
        if p:
            made[bn].parent = made[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    root = bpy.data.objects.new(name + '_root', None)
    link(root)
    root.location = loc
    root.rotation_euler = (0, 0, yaw)
    arm.parent = root
    for ob, bn in parts:
        vg = ob.vertex_groups.new(name=bn)
        vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        md = ob.modifiers.new('arm', 'ARMATURE')
        md.object = arm
        ob.parent = arm
    return root, arm


if not globals().get('QUEEN_LIB'):                          # run on its own: the turnaround
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if argv:
        OUT = argv[0]
        os.makedirs(OUT, exist_ok=True)
        clear()
        root, arm = build_queen()
        plane_grid('floor', -6, -6, 6, 6, 1, 1, mat('#cfc4ab', facet=0.0))
        world('#b9c4c6', 0.7, horizon_hex='#e9dbb8')
        sun((0.5, 0.6, -0.65), energy=3.5, color=(1.0, 0.9, 0.78), angle=3.0)
        area((2.5, -2.5, 2.2), (0, 0, 1.0), 2.5, 150, color=(0.8, 0.88, 1.0), name='fill')
        render_settings(scale=50, samples=32)
        sc.render.resolution_x, sc.render.resolution_y = 1000, 1400
        for nm, pos, at, lens in (('front', (0.0, -4.2, 1.1), (0, 0, 0.92), 60), ('three_quarter', (2.6, -3.3, 1.2), (0, 0, 0.92), 60),
                                  ('side', (4.2, 0.0, 1.1), (0, 0, 0.92), 60), ('back', (0.0, 4.2, 1.1), (0, 0, 0.92), 60),
                                  ('face', (0.5, -1.3, 1.62), (0, -0.05, 1.58), 85)):
            cam = camera(pos, at, lens, fstop=4.0 if nm == 'face' else None, focus=at)
            shoot(os.path.join(OUT, nm + '.png'))
            bpy.data.objects.remove(cam, do_unlink=True)
