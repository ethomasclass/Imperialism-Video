# The Queen from Blender Studio's CC0 "primitive" stylised female: a mannequin of separate low-poly parts (head, neck,
# chest, belly, pelvis, limbs, hands, feet). Each part takes exactly one bone, the way game characters are built, so the
# joints stay crisp. Faceless but for two dot eyes. Dress, hair, collar and brooch built from the parts. The kit's walk
# retargeted on. Writes a turnaround, a walk strip, queen_rig.glb and queen_window.glb.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python build_queen_parts.py -- <bundle.blend> <out_dir>
import bpy, bmesh, math, os, sys, re
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'assets')
argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
os.makedirs(OUT, exist_ok=True)
os.makedirs(ASSETS, exist_ok=True)
sc = bpy.context.scene
sc.render.fps = 30
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

SKIN, DRESS, LACE, HAIR, HAIR2, GOLD, EYE = '#8a6143', '#2b2630', '#ebe4d3', '#36302c', '#4c443e', '#dfb43a', '#1a1411'


def srgb(hexcol):
    h = hexcol.lstrip('#')
    col = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in col) + (1,)


def pmat(name, hexcol, rough=0.85, spec=0.2):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(hexcol)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    return m


M_SKIN, M_DRESS, M_LACE, M_HAIR, M_HAIR2, M_GOLD, M_EYE = pmat('q_skin', SKIN), pmat('q_dress', DRESS, 0.9), pmat('q_lace', LACE, 0.9, 0.15), pmat('q_hair', HAIR, 0.6, 0.35), pmat('q_hair2', HAIR2, 0.6, 0.35), pmat('q_gold', GOLD, 0.35, 0.8), pmat('q_eye', EYE, 0.3, 0.6)

# ---------------------------------------------------------------- the parts, from the bundle (no eyes, eyelids: she is faceless but for dots)
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    names = [n for n in src.objects if 'female_primitive_stylized' in n and not re.search(r'eye|eyelid', n)]
    NAMES = tuple(names)
    dst.objects = names
parts = {}
for n in NAMES:
    o = bpy.data.objects.get(n)
    if o is None or o.type != 'MESH':
        continue
    sc.collection.objects.link(o)
    parts[n] = o
bpy.context.view_layer.update()
# bake every part's world transform into its mesh, drop the parents and subdivision: flat low-poly parts in one frame
MW = {n: o.matrix_world.copy() for n, o in parts.items()}
for n, o in parts.items():
    o.modifiers.clear()
    o.data = o.data.copy()                                   # single-user, so the transform can be baked in
for n, o in parts.items():
    o.parent = None
    o.matrix_world = MW[n]
bpy.context.view_layer.update()
for o in list(parts.values()):
    bpy.context.view_layer.objects.active = o
    for ob in bpy.data.objects:
        ob.select_set(ob is o)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
# centre the figure on the origin, feet on the floor
lo = Vector((9, 9, 9))
hi = Vector((-9, -9, -9))
for o in parts.values():
    for v in o.data.vertices:
        lo = Vector(map(min, lo, v.co))
        hi = Vector(map(max, hi, v.co))
shift = Vector(((lo.x + hi.x) / 2, 0.0, lo.z))
H0 = hi.z - lo.z
TARGET_H = 1.58
s = TARGET_H / H0
H = TARGET_H


def widen(z):
    t = z / H
    if t > 0.86:
        return 1.0
    if t > 0.74:
        return 1.0 + 0.16 * (0.86 - t) / 0.12
    if t > 0.42:
        return 1.20 + 0.10 * math.sin(math.pi * (t - 0.42) / 0.32)
    return 1.0 + 0.20 * t / 0.42


for o in parts.values():
    for v in o.data.vertices:
        c = (v.co - shift) * s
        w = widen(c.z)
        v.co = Vector((c.x * w, c.y * (1.0 + (w - 1.0) * 1.1), c.z))
    o.data.update()
    o.data.materials.clear()
    o.data.materials.append(M_SKIN)
    for p in o.data.polygons:
        p.use_smooth = False
print('PARTS', len(parts), 'height', round(H0, 3), '->', TARGET_H, flush=True)


def part(key):
    return next((o for n, o in parts.items() if key in n), None)


def bbox(o):
    xs = [v.co for v in o.data.vertices]
    return Vector(map(min, *xs)) if False else Vector((min(v.x for v in xs), min(v.y for v in xs), min(v.z for v in xs))), Vector((max(v.x for v in xs), max(v.y for v in xs), max(v.z for v in xs)))


def centre(o):
    a, b = bbox(o)
    return (a + b) / 2


def end_near(o, p):
    """the end of a limb part nearest point p (and the far end)"""
    a, b = bbox(o)
    c = (a + b) / 2
    axis = max(range(3), key=lambda i: b[i] - a[i])
    e1, e2 = c.copy(), c.copy()
    e1[axis], e2[axis] = a[axis], b[axis]
    return (e1, e2) if (e1 - p).length < (e2 - p).length else (e2, e1)


# ---------------------------------------------------------------- the skeleton, joint by joint from the parts' own ends
P = {k: part(k) for k in ('head_', 'neck_', 'chest_', 'belly_', 'pelvis_')}
J = {}
pel_a, pel_b = bbox(P['pelvis_'])
J['Hips'] = Vector(((pel_a.x + pel_b.x) / 2, (pel_a.y + pel_b.y) / 2, pel_a.z + (pel_b.z - pel_a.z) * 0.45))
J['LowerBack'] = centre(P['belly_'])
ch_a, ch_b = bbox(P['chest_'])
J['Spine'] = Vector(((ch_a.x + ch_b.x) / 2, (ch_a.y + ch_b.y) / 2, ch_a.z + 0.02))
J['Spine1'] = Vector(((ch_a.x + ch_b.x) / 2, (ch_a.y + ch_b.y) / 2, ch_b.z - 0.04))
nk_a, nk_b = bbox(P['neck_'])
J['Neck'] = Vector(((nk_a.x + nk_b.x) / 2, (nk_a.y + nk_b.y) / 2, nk_a.z + 0.01))
J['Neck1'] = Vector(((nk_a.x + nk_b.x) / 2, (nk_a.y + nk_b.y) / 2, nk_b.z - 0.015))
hd_a, hd_b = bbox(P['head_'])
J['Head'] = Vector(((hd_a.x + hd_b.x) / 2, (hd_a.y + hd_b.y) / 2 + 0.01, hd_a.z + 0.02))
J['HeadTop'] = Vector(((hd_a.x + hd_b.x) / 2, (hd_a.y + hd_b.y) / 2, hd_b.z))
for side, sfx in (('Left', '.L'), ('Right', '.R')):
    sh, ua, la, hd, ul, ll, ft = (part(k + sfx) for k in ('shoulder_female_primitive_stylized', 'arm_upper_female_primitive_stylized', 'arm_lower_female_primitive_stylized',
                                                         'hand_female_primitive_stylized', 'leg_upper_female_primitive_stylized', 'leg_lower_female_primitive_stylized', 'foot_female_primitive_stylized'))
    J[side + 'Shoulder'] = Vector((J['Spine1'].x, J['Spine1'].y, J['Spine1'].z + 0.02))
    arm0, arm1 = end_near(ua, centre(sh))
    J[side + 'Arm'] = centre(sh) + (arm0 - centre(sh)) * 0.5
    J[side + 'ForeArm'] = (arm1 + end_near(la, arm1)[0]) / 2
    wr0, wr1 = end_near(la, J[side + 'ForeArm'])
    J[side + 'Hand'] = wr1
    hand_far = end_near(hd, wr1)[1]
    J[side + 'HandEnd'] = hand_far
    ul0, ul1 = end_near(ul, J['Hips'])
    J[side + 'UpLeg'] = Vector((centre(ul).x, centre(ul).y, ul0.z))
    J[side + 'Leg'] = (ul1 + end_near(ll, ul1)[0]) / 2
    ll0, ll1 = end_near(ll, J[side + 'Leg'])
    J[side + 'Foot'] = Vector((centre(ft).x, centre(ft).y + 0.03, ll1.z))
    f_a, f_b = bbox(ft)
    J[side + 'ToeBase'] = Vector((centre(ft).x, f_a.y + 0.04, f_a.z + 0.015))
    J[side + 'ToeEnd'] = Vector((centre(ft).x, f_a.y, f_a.z + 0.01))
CHAIN = [('Hips', 'LowerBack', None), ('LowerBack', 'Spine', 'Hips'), ('Spine', 'Spine1', 'LowerBack'), ('Spine1', 'Neck', 'Spine'),
         ('Neck', 'Neck1', 'Spine1'), ('Neck1', 'Head', 'Neck'), ('Head', 'HeadTop', 'Neck1')]
for side in ('Left', 'Right'):
    CHAIN += [(side + 'Shoulder', side + 'Arm', 'Spine1'), (side + 'Arm', side + 'ForeArm', side + 'Shoulder'), (side + 'ForeArm', side + 'Hand', side + 'Arm'),
              (side + 'Hand', side + 'HandEnd', side + 'ForeArm'), (side + 'UpLeg', side + 'Leg', 'Hips'), (side + 'Leg', side + 'Foot', side + 'UpLeg'),
              (side + 'Foot', side + 'ToeBase', side + 'Leg'), (side + 'ToeBase', side + 'ToeEnd', side + 'Foot')]
arm = bpy.data.objects.new('queen', bpy.data.armatures.new('queen'))
sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
made = {}
for name, tail, parent in CHAIN:
    b = eb.new(name)
    b.head, b.tail = J[name], J[tail]
    made[name] = b
for name, tail, parent in CHAIN:
    if parent:
        made[name].parent = made[parent]
bpy.ops.object.mode_set(mode='OBJECT')
BONES = [b.name for b in arm.data.bones]
# one bone per part
BONE_OF = {'head_': 'Head', 'ear_': 'Head', 'nose_': 'Head', 'nose_bridge': 'Head', 'neck_': 'Neck', 'chest_': 'Spine1', 'breast_': 'Spine1', 'shoulder_': 'Shoulder',
           'belly_': 'LowerBack', 'pelvis_': 'Hips', 'arm_upper': 'Arm', 'arm_lower': 'ForeArm', 'hand_': 'Hand', 'finger_': 'Hand', 'thumb_': 'Hand',
           'leg_upper': 'UpLeg', 'leg_lower': 'Leg', 'foot_': 'Foot', 'toe_': 'ToeBase'}


def bone_for(name):
    side = 'Left' if name.endswith('.L') else ('Right' if name.endswith('.R') else '')
    for key, bn in BONE_OF.items():
        if key in name:
            return (side + bn) if bn in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase') else bn
    return 'Hips'


def attach(ob, bn):
    vg = ob.vertex_groups.new(name=bn)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE')
    md.object = arm
    ob.parent = arm


for n, o in parts.items():
    attach(o, bone_for(n))
# join the body parts into one mesh (keeps the per-part groups), name it
bpy.context.view_layer.objects.active = next(iter(parts.values()))
for ob in bpy.data.objects:
    ob.select_set(ob in parts.values())
bpy.ops.object.join()
body = bpy.context.active_object
body.name = 'queen_body'
body.modifiers.clear()
md = body.modifiers.new('arm', 'ARMATURE')
md.object = arm
body.parent = arm
me = body.data
print('RIGGED', len(BONES), 'bones; body', len(me.vertices), 'verts', len(me.polygons), 'faces', flush=True)


def rest_bone(n):
    b = arm.data.bones[n]
    return arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local


def grp_of(vi):
    best, bw = None, 0.0
    for g in me.vertices[vi].groups:
        if g.weight > bw:
            best, bw = body.vertex_groups[g.group].name, g.weight
    return best


# ---------------------------------------------------------------- garments: shells grown from the body's faces, same bone as the face they grow from
def shell(name, keep_groups, push, mat, keep=lambda c: True):
    verts, faces, remap, src = [], [], {}, []
    for p in me.polygons:
        g = grp_of(p.vertices[0])
        if g not in keep_groups or not keep(p.center):
            continue
        f = []
        for v in p.vertices:
            if v not in remap:
                remap[v] = len(verts)
                vv = me.vertices[v]
                verts.append(vv.co + vv.normal * push)
                src.append(v)
            f.append(remap[v])
        faces.append(f)
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.update()
    ob = bpy.data.objects.new(name, m)
    sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = False
    for i, v in enumerate(src):
        g = grp_of(v)
        (ob.vertex_groups.get(g) or ob.vertex_groups.new(name=g)).add([i], 1.0, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE')
    md.object = arm
    ob.parent = arm
    sm = ob.modifiers.new('solid', 'SOLIDIFY')
    sm.thickness, sm.offset = 0.01, 1.0
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return ob


TORSO = {'Spine1', 'LowerBack', 'Neck', 'LeftShoulder', 'RightShoulder', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm'}
nk = rest_bone('Neck')[0]
dress = shell('queen_dress', TORSO, 0.014, M_DRESS, keep=lambda c: c.z < rest_bone('Neck1')[0].z)
for side in ('Left', 'Right'):                              # leg-of-mutton sleeves
    h, t = rest_bone(side + 'Arm')
    ax = (t - h).normalized()
    L = (t - h).length
    for v in dress.data.vertices:
        dd = v.co - h
        u = dd.dot(ax)
        r = dd - ax * u
        if -0.02 < u < L * 1.02 and r.length < 0.12:
            k = 1.0 + 0.9 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (u + 0.02) / (L * 0.95)))) ** 1.3)
            v.co = h + ax * u + r * k
dress.data.materials.append(M_LACE)
for p in dress.data.polygons:                               # the collar band and the cuffs in lace
    c = sum((dress.data.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices)
    g = dress.vertex_groups[dress.data.vertices[p.vertices[0]].groups[0].group].name
    if g == 'Neck' or (g.endswith('ForeArm') and (c - rest_bone(g.replace('ForeArm', 'Hand'))[0]).length < 0.06):
        p.material_index = 1
# the skirt: a twelve-sided bell from the waist, a short train; front panel rides the stride
WAIST = (J['LowerBack'].z + J['Hips'].z) / 2                # between the belly and the pelvis: the natural waist of the gown
wx = max(abs(v.co.x) for v in me.vertices if abs(v.co.z - WAIST) < 0.03 and grp_of(v.index) in ('LowerBack', 'Hips'))


def ring(z, r, n=12, train=0.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + math.pi / n
        rr = r * (1.0 + (train * max(0.0, math.sin(a)) ** 2 if train else 0.0))
        pts.append((math.cos(a) * rr, math.sin(a) * rr * 0.85, z))
    return pts


rings = [ring(0.012, 0.46, train=0.35), ring(0.16 * H, 0.38, train=0.2), ring(0.34 * H, 0.27, train=0.06), ring(WAIST - 0.08, wx * 1.12 + 0.015), ring(WAIST + 0.04, wx * 1.04 + 0.015)]
n = 12
verts = [p for r in rings for p in r]
faces = []
for k in range(len(rings) - 1):
    for i in range(n):
        a_, b_ = k * n + i, k * n + (i + 1) % n
        faces.append((a_, b_, b_ + n, a_ + n))
faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
sm_ = bpy.data.meshes.new('queen_skirt')
sm_.from_pydata(verts, [], faces)
sm_.update()
skirt = bpy.data.objects.new('queen_skirt', sm_)
sc.collection.objects.link(skirt)
skirt.data.materials.append(M_DRESS)
for p in skirt.data.polygons:
    p.use_smooth = False
hg, lg, rg = (skirt.vertex_groups.new(name=nm) for nm in ('Hips', 'LeftUpLeg', 'RightUpLeg'))
for v in skirt.data.vertices:
    f = min(1.0, max(0.0, (WAIST + 0.03 - v.co.z) / (WAIST + 0.03 - 0.012)))
    sside = min(1.0, max(0.0, (v.co.x + 0.08) / 0.16))
    front = 1.0 if v.co.y < 0 else 0.5
    pull = front * 0.8 * min(1.0, f / 0.12 + 0.3)
    lg.add([v.index], pull * sside, 'REPLACE')
    rg.add([v.index], pull * (1 - sside), 'REPLACE')
    hg.add([v.index], 1 - pull, 'REPLACE')
md = skirt.modifiers.new('arm', 'ARMATURE')
md.object = arm
skirt.parent = arm
# hair: a cap over the head's top and back, swept to a chignon; dot eyes; brooch
hh, ht = rest_bone('Head')
brow_z = hh.z + (ht.z - hh.z) * 0.60
hair = shell('queen_hair', {'Head'}, 0.012, M_HAIR, keep=lambda c: (c.z > brow_z and c.y > hh.y - 0.07) or (c.y > hh.y + 0.03 and c.z > hh.z + 0.03))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.05, location=(hh.x, hh.y + 0.105, hh.z + (ht.z - hh.z) * 0.55))
bun = bpy.context.active_object
bun.name = 'queen_chignon'
bun.scale = (1.0, 0.8, 0.8)
bun.data.materials.append(M_HAIR2)
eyes = []
eye_z = hh.z + (ht.z - hh.z) * 0.52
face_y = min(v.co.y for v in me.vertices if grp_of(v.index) == 'Head' and abs(v.co.z - eye_z) < 0.02 and abs(v.co.x) < 0.03)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.011, location=(hh.x + sx * 0.042, face_y + 0.004, eye_z))
    e = bpy.context.active_object
    e.name = 'queen_eye_' + ('L' if sx > 0 else 'R')
    e.data.materials.append(M_EYE)
    eyes.append(e)
bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=0.013, depth=0.006, location=nk + Vector((0, -0.08, 0.03)), rotation=(math.radians(90), 0, 0))
brooch = bpy.context.active_object
brooch.name = 'queen_brooch'
brooch.data.materials.append(M_GOLD)
for ob, bn in ((bun, 'Head'), (brooch, 'Neck'), *[(e, 'Head') for e in eyes]):
    for p in ob.data.polygons:
        p.use_smooth = False
    attach(ob, bn)
PARTS = [body, dress, skirt, hair, bun, brooch] + eyes
print('TRIS', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in PARTS}, flush=True)


# ---------------------------------------------------------------- animation: the kit's Walk and Idle retargeted on
def all_fcurves(act):
    if hasattr(act, 'fcurves'):
        return list(act.fcurves)
    return [fc for layer in act.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]


QSRC = os.path.join(HERE, '..', 'blender_church', 'assets', 'quaternius_animated_human', 'animated_human.blend')
with bpy.data.libraries.load(QSRC, link=False) as (src, dst):
    dst.objects = ['Human Armature']
    dst.actions = ['Walk', 'Idle']
qa = bpy.data.objects['Human Armature']
sc.collection.objects.link(qa)
qa.animation_data_create()
qa.scale = (1.7 / 5.55,) * 3
bpy.context.view_layer.update()
MAP = {'Hips': 'Hips', 'Spine': 'LowerBack', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Neck', 'Head': 'Head',
       'LeftShoulder': 'LeftShoulder', 'LeftArm': 'LeftArm', 'LeftForeArm': 'LeftForeArm', 'LeftHand': 'LeftHand',
       'RightShoulder': 'RightShoulder', 'RightArm': 'RightArm', 'RightForeArm': 'RightForeArm', 'RightHand': 'RightHand',
       'LeftUpLeg': 'LeftUpLeg', 'LeftLeg': 'LeftLeg', 'LeftFoot': 'LeftFoot', 'LeftToeBase': 'LeftToeBase',
       'RightUpLeg': 'RightUpLeg', 'RightLeg': 'RightLeg', 'RightFoot': 'RightFoot', 'RightToeBase': 'RightToeBase'}
ORDER = [b.name for b in arm.data.bones]


def retarget(action_name, new_name, step=1):
    qa.animation_data.action = bpy.data.actions[action_name]
    act = bpy.data.actions.new(new_name)
    arm.animation_data_create()
    arm.animation_data.action = act
    f0, f1 = bpy.data.actions[action_name].frame_range
    Aq, Am = qa.matrix_world, arm.matrix_world
    rf = Aq @ qa.data.bones['LeftToeBase'].head_local - Aq @ qa.data.bones['LeftFoot'].head_local
    rf.z = 0
    G = rf.normalized().rotation_difference(Vector((0, -1, 0))).to_matrix()
    rest_q = {b.name: G @ (Aq @ b.matrix_local).to_3x3() for b in qa.data.bones}
    rest_m = {b.name: (Am @ b.matrix_local).to_3x3() for b in arm.data.bones}
    hip_rest_q = G @ (Aq @ qa.data.bones['Hips'].head_local)
    sc.frame_set(int(f0))
    bpy.context.view_layer.update()
    fwd = G @ ((Aq @ qa.pose.bones['LeftToeBase'].matrix).translation - (Aq @ qa.pose.bones['LeftFoot'].matrix).translation)
    fwd.z = 0
    Rfix = fwd.normalized().rotation_difference(Vector((0, -1, 0))).to_matrix()
    for f in range(int(f0), int(math.ceil(f1)) + 1, step):
        sc.frame_set(f)
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.location = (0, 0, 0)
        bpy.context.view_layer.update()
        for mb in ORDER:
            src = next((k for k, v in MAP.items() if v == mb), None)
            if src is None:
                continue
            pb, qpb = arm.pose.bones[mb], qa.pose.bones[src]
            Rw = (G @ (Aq @ qpb.matrix).to_3x3()) @ rest_q[src].inverted()
            Ra = (rest_m[mb] @ Vector((0, 1, 0))).rotation_difference(rest_q[src] @ Vector((0, 1, 0))).to_matrix()
            target = Rfix @ Rw @ Ra @ rest_m[mb]
            cur = (Am @ pb.matrix).to_3x3()
            pb.rotation_quaternion = (pb.rotation_quaternion.to_matrix() @ (cur.inverted() @ target)).to_quaternion()
            if mb == 'Hips':
                dd = Rfix @ (G @ (Aq @ qpb.matrix).translation - hip_rest_q) * (H / 1.7)
                pb.location = (Am.to_3x3() @ rest_m['Hips']).inverted() @ dd
                pb.keyframe_insert('location', frame=f)
            bpy.context.view_layer.update()
            pb.keyframe_insert('rotation_quaternion', frame=f)
    for fc in all_fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    return act


A_WALK = retarget('Walk', 'Walk')
A_IDLE = retarget('Idle', 'Idle', step=4)
A_STAND = bpy.data.actions.new('Stand')
arm.animation_data.action = A_STAND
sc.frame_set(0)
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = (1, 0, 0, 0)
    pb.location = (0, 0, 0)


def aim(bn, d):
    pb = arm.pose.bones[bn]
    bpy.context.view_layer.update()
    Mw = (arm.matrix_world @ pb.matrix).to_3x3()
    cur = (Mw @ Vector((0, 1, 0))).normalized()
    Rw = cur.rotation_difference(Vector(d).normalized()).to_matrix()
    pb.rotation_quaternion = (pb.rotation_quaternion.to_matrix() @ (Mw.inverted() @ Rw @ Mw)).to_quaternion()
    bpy.context.view_layer.update()


aim('RightArm', (-0.10, 0.04, -1.0)); aim('RightForeArm', (-0.06, -0.06, -1.0))
aim('LeftArm', (0.06, -0.50, -0.86)); aim('LeftForeArm', (0.0, -0.92, -0.40)); aim('LeftHand', (0.0, -1.0, -0.25))
for pb in arm.pose.bones:
    pb.keyframe_insert('rotation_quaternion', frame=0)
arm.pose.bones['Hips'].keyframe_insert('location', frame=0)
for a in (A_WALK, A_IDLE, A_STAND):
    a.use_fake_user = True
qa.hide_render = True

# ---------------------------------------------------------------- turnaround and walk strip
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


arm.animation_data.action = A_STAND
sc.frame_set(0)
for nm, pos, at, lens in (('t_front', (0.0, -3.6, 1.05), (0, 0, 0.85), 55), ('t_34', (2.4, -2.7, 1.1), (0, 0, 0.85), 55), ('t_side', (3.6, 0.0, 1.05), (0, 0, 0.85), 55),
                          ('t_back', (0.0, 3.6, 1.05), (0, 0, 0.85), 55), ('face', (0.3, -1.0, eye_z + 0.06), (0, -0.05, eye_z), 85)):
    look(pos, at, lens)
    shot(nm)
arm.animation_data.action = A_WALK
look((2.6, -2.4, 1.1), (0, 0, 0.9), 50)
f0, f1 = A_WALK.frame_range
sc.render.resolution_x, sc.render.resolution_y = 600, 1000
for i, f in enumerate([int(f0 + (f1 - f0) * k / 6) for k in range(6)]):
    sc.frame_set(f)
    shot(f'walk_{i}')

# ---------------------------------------------------------------- export
for ob in bpy.data.objects:
    ob.select_set(ob in PARTS or ob is arm)
arm.animation_data.action = A_STAND
sc.frame_set(0)
bpy.ops.export_scene.gltf(filepath=os.path.join(ASSETS, 'queen_rig.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                          export_materials='EXPORT', export_animations=True, export_skins=True, export_animation_mode='ACTIONS', export_nla_strips=False,
                          export_force_sampling=True, export_frame_step=2)
for ob in PARTS:
    bpy.context.view_layer.objects.active = ob
    for o in bpy.data.objects:
        o.select_set(o is ob)
    bpy.ops.object.convert(target='MESH')
    mw = ob.matrix_world.copy()
    ob.parent = None
    ob.matrix_world = mw
for ob in bpy.data.objects:
    ob.select_set(ob in PARTS)
bpy.ops.export_scene.gltf(filepath=os.path.join(ASSETS, 'queen_window.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                          export_materials='EXPORT', export_animations=False, export_skins=False)
print('GLB', os.path.getsize(os.path.join(ASSETS, 'queen_rig.glb')), os.path.getsize(os.path.join(ASSETS, 'queen_window.glb')), flush=True)
