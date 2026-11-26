# The Queen on charkit: parts body shaped stout, clothes lofted off her real silhouette (bodice, puffed sleeves with lace
# cuffs, a standing collar, the bell skirt), the bundle's own eyes kept dark in their sockets, a built updo with a hairline
# and chignon, the kit's walk retargeted, a proper window pose. Writes a turnaround, walk strip and the two GLBs.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python build_queen5.py -- <bundle.blend> <out_dir>
import bpy, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 'charkit.py'), encoding='utf-8').read(), 'charkit.py', 'exec'))
argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
ASSETS = os.path.join(HERE, 'assets')
os.makedirs(OUT, exist_ok=True)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

spec = dict(height=1.58, head_scale=1.06, hand_scale=1.05,
            widen={0.0: 1.0, 0.25: 1.08, 0.48: 1.24, 0.60: 1.22, 0.72: 1.14, 0.82: 1.06, 0.86: 1.0, 1.0: 1.0},
            palette=dict(skin='#8a6143', eye='#1a1411', dress='#2b2630', lace='#ebe4d3', hair='#36302c', hair2='#4c443e', gold='#dfb43a'))
ch = Character(SRC, spec, name='queen')
ch.load().shape().skeleton()
M = ch.M
M['eye'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.25
M['eye'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.8
print('BUILT body', len(ch.body.data.vertices), 'bones', len(ch.BONES), flush=True)

# ---- bodice: rings up the torso axis from the hips to the neck base, fitted to her silhouette plus 1.2 cm
hips, spine1, neck = ch.J['Hips'], ch.J['Spine1'], ch.J['Neck']
waist_z = (ch.J['LowerBack'].z + ch.J['Hips'].z) / 2
bod = ch.tube('queen_bodice', [Vector((0, hips.y, waist_z - 0.06)), Vector((0, spine1.y, spine1.z)), Vector((0, neck.y, neck.z + 0.02))],
              ['Hips', 'Spine1'], lambda t, r: r + 0.012, M['dress'], n=16, steps=7, thickness=0.008)
# the bodice's weights, by height: hips, lower back, spine, spine1, neck
for v in bod.data.vertices:
    z = v.co.z
    for g in list(bod.vertex_groups):
        bod.vertex_groups.remove(g)
    break
for v in bod.data.vertices:
    z = v.co.z
    w = {}
    for bn, z0, z1 in (('Hips', -9, ch.J['LowerBack'].z), ('LowerBack', ch.J['LowerBack'].z, ch.J['Spine'].z), ('Spine', ch.J['Spine'].z, ch.J['Spine1'].z), ('Spine1', ch.J['Spine1'].z, ch.J['Neck'].z), ('Neck', ch.J['Neck'].z, 9)):
        a = min(1.0, max(0.0, (z - z0 + 0.04) / 0.04)) if z0 > -9 else 1.0
        b = min(1.0, max(0.0, (z1 - z + 0.04) / 0.04)) if z1 < 9 else 1.0
        if min(a, b) > 0:
            w[bn] = min(a, b)
    tot = sum(w.values())
    for bn, val in w.items():
        (bod.vertex_groups.get(bn) or bod.vertex_groups.new(name=bn)).add([v.index], val / tot, 'REPLACE')
# ---- standing collar in lace
col = ch.tube('queen_collar', [Vector((0, neck.y, neck.z + 0.01)), Vector((0, neck.y, ch.J['Neck1'].z + 0.02))], ['Neck'], lambda t, r: r + 0.01, M['lace'], n=12, steps=3, thickness=0.006)
# ---- sleeves: shoulder to wrist, the leg-of-mutton puff over the upper arm, a lace cuff at the wrist
for side in ('Left', 'Right'):
    A, F, Hd = ch.J[side + 'Arm'], ch.J[side + 'ForeArm'], ch.J[side + 'Hand']
    up_len = (F - A).length
    tot = up_len + (Hd - F).length
    tu = up_len / tot

    def radial(t, r, tu=tu):
        if t < tu:
            u = t / tu
            puff = 1.0 + 1.1 * math.sin(math.pi * min(1.0, u * 1.15)) ** 1.4
            return (r + 0.01) * puff
        u = (t - tu) / (1 - tu)
        return r + 0.009 + 0.004 * (1 - u)
    ch.tube(f'queen_sleeve_{side}', [A, F, Hd], [side + 'Arm', side + 'ForeArm'], radial, M['dress'], n=12, steps=6, thickness=0.007,
            extra_mats=(M['lace'],), mat_rule=lambda t: 1 if t > 0.9 else 0)
# ---- the skirt: a faceted bell from the natural waist to the floor, a short train, the front panel riding the stride
rings, weights = [], []
wsamp = ch.radius(Vector((0, hips.y, waist_z)), Vector((0, 0, 1)), n=12, fallback=0.15)
for z, k, tr in ((waist_z + 0.03, 1.05, 0.0), (waist_z - 0.06, 1.12, 0.0), (0.55 * ch.H, 1.45, 0.05), (0.33 * ch.H, 2.1, 0.2), (0.14 * ch.H, 2.9, 0.32), (0.012, 3.3, 0.4)):
    ring = []
    for d, r in wsamp:
        back = max(0.0, d.y)
        rr = (r + 0.012) * k * (1.0 + tr * back ** 2)
        ring.append(tuple(Vector((0, hips.y, z)) + d * rr))
    rings.append(ring)
    f = min(1.0, max(0.0, (waist_z + 0.03 - z) / (waist_z + 0.03 - 0.012)))
    pull = 0.8 * min(1.0, f / 0.12 + 0.3)
    weights.append({'Hips': 1 - pull, 'LeftUpLeg': pull * 0.5, 'RightUpLeg': pull * 0.5})
skirt = ch.loft('queen_skirt', rings, weights, M['dress'], cap_bottom=True, thickness=0.0)
for v in skirt.data.vertices:                                # left and right halves follow their own leg; the centre blends
    sside = min(1.0, max(0.0, (v.co.x + 0.08) / 0.16))
    for g in skirt.vertex_groups:
        if g.name in ('LeftUpLeg', 'RightUpLeg'):
            try:
                w = g.weight(v.index) * 2
            except RuntimeError:
                continue
            front = 1.0 if v.co.y < hips.y else 0.55
            g.add([v.index], w * front * (sside if g.name == 'LeftUpLeg' else 1 - sside), 'REPLACE')
# ---- hair, brooch
ch.hair_updo(M['hair'], M['hair2'])
bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=0.013, depth=0.006, location=Vector((0, neck.y - 0.075, neck.z + 0.035)), rotation=(math.radians(90), 0, 0))
brooch = bpy.context.active_object
brooch.name = 'queen_brooch'
brooch.data.materials.append(M['gold'])
ch.attach(brooch, 'Neck')
ch.garments.append(brooch)
print('TRIS', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in ch.all_parts()}, flush=True)

# ---- motion: the kit's walk and idle; a standing pose; the window pose
QSRC = os.path.join(HERE, '..', 'blender_church', 'assets', 'quaternius_animated_human', 'animated_human.blend')
acts = ch.retarget(QSRC)
A_STAND = ch.pose_action('Stand', [('RightArm', (-0.12, 0.05, -1.0)), ('RightForeArm', (-0.05, -0.2, -0.98)), ('LeftArm', (0.12, 0.05, -1.0)), ('LeftForeArm', (0.05, -0.2, -0.98))],
                         eulers=[('Spine1', (3, 0, 0)), ('Head', (-3, 0, 0))])
A_WINDOW = ch.pose_action('Window', [('RightArm', (-0.12, 0.05, -1.0)), ('RightForeArm', (-0.05, -0.15, -0.99)),
                                     ('LeftArm', (0.10, -0.45, -0.88)), ('LeftForeArm', (0.02, -0.95, -0.32)), ('LeftHand', (0.0, -1.0, -0.15))],
                          eulers=[('Spine1', (4, 0, 0)), ('Head', (2, 0, -12))])

# ---- renders
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 700, 1000
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.52, 0.55, 0.53, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.7
sun = bpy.data.lights.new('sun', 'SUN')
sun.energy, sun.angle = 3.5, math.radians(3)
so = bpy.data.objects.new('sun', sun)
sc.collection.objects.link(so)
so.rotation_euler = Vector((0.5, 0.6, -0.65)).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam


def look(pos, at, lens=55):
    cam.location = pos
    cam.data.lens = lens
    cam.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()


def shot(nm):
    sc.render.filepath = os.path.join(OUT, nm + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', nm, flush=True)


ch.arm.animation_data.action = A_STAND
sc.frame_set(0)
eye_z = sum(ch._centre(e).z for e in ch.eyes) / len(ch.eyes)
for nm, pos, at, lens in (('t_front', (0.0, -3.6, 1.05), (0, 0, 0.85), 55), ('t_34', (2.4, -2.7, 1.1), (0, 0, 0.85), 55), ('t_side', (3.6, 0.0, 1.05), (0, 0, 0.85), 55),
                          ('t_back', (0.0, 3.6, 1.05), (0, 0, 0.85), 55), ('face', (0.3, -1.0, eye_z + 0.06), (0, -0.05, eye_z), 85)):
    look(pos, at, lens)
    shot(nm)
ch.arm.animation_data.action = A_WINDOW
sc.frame_set(0)
look((2.0, -2.9, 1.15), (0, 0, 0.9), 55)
shot('window_pose')
ch.arm.animation_data.action = acts['Walk']
look((2.6, -2.4, 1.1), (0, 0, 0.9), 50)
f0, f1 = acts['Walk'].frame_range
sc.render.resolution_x, sc.render.resolution_y = 600, 1000
for i, f in enumerate([int(f0 + (f1 - f0) * k / 6) for k in range(6)]):
    sc.frame_set(f)
    shot(f'walk_{i}')
ch.export(ASSETS, 'queen', static_action=A_WINDOW)
print('GLB', os.path.getsize(os.path.join(ASSETS, 'queen_rig.glb')), os.path.getsize(os.path.join(ASSETS, 'queen_window.glb')), flush=True)
