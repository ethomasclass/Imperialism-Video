# Option 2, sculpt-and-decimate: the Queen from Blender Studio's CC0 Human Base Meshes (the stylised female body, sculpted
# by a professional), reshaped stout, reduced to clean planes with a planar decimation, dressed in code, auto-weighted to a
# CMU-named skeleton, with the kit's walk retargeted on. Writes a turnaround, queen_rig.glb and queen_window.glb.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python build_queen_hbm.py -- <bundle.blend> <out_dir> [angle=18]
import bpy, bmesh, math, os, sys, re
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'assets')
argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
ANGLE = float(argv[2]) if len(argv) > 2 else 18.0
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

# ---------------------------------------------------------------- the body, from the bundle
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    dst.objects = ['GEO-body_female_stylized', 'GEO-body_female_stylized.eye.L', 'GEO-body_female_stylized.eye.R']
body = bpy.data.objects['GEO-body_female_stylized']
eyeL, eyeR = bpy.data.objects['GEO-body_female_stylized.eye.L'], bpy.data.objects['GEO-body_female_stylized.eye.R']
for o in (body, eyeL, eyeR):
    sc.collection.objects.link(o)
    o.modifiers.clear()
bpy.context.view_layer.update()
inv = body.matrix_world.inverted()                          # the eyes, in the body's own frame (read before anything moves)
eye_pos = {s: inv @ (o.matrix_world @ (sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))) for s, o in (('L', eyeL), ('R', eyeR))}
for o in (body, eyeL, eyeR):
    o.parent = None
body.location = (0, 0, 0)                                   # the bundle parks the body 0.64 m to the side; we want it on the origin
body.rotation_euler = (0, 0, 0)
for o in (eyeL, eyeR):
    bpy.data.objects.remove(o, do_unlink=True)
body.name = 'queen_body'
body.data.materials.clear()
body.data.materials.append(M_SKIN)
bpy.context.view_layer.objects.active = body
for o in bpy.data.objects:
    o.select_set(o is body)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = body.data
zs = [v.co.z for v in me.vertices]
Z0, Z1 = min(zs), max(zs)
H0 = Z1 - Z0
print('BODY', len(me.vertices), 'height', round(H0, 3), 'eyes', {k: [round(c, 3) for c in v] for k, v in eye_pos.items()}, flush=True)

# ---------------------------------------------------------------- reshape: stout and a little shorter (she was 55 and broad)
TARGET_H = 1.58
s = TARGET_H / H0
for v in me.vertices:
    v.co = (v.co - Vector((0, 0, Z0))) * s
for k in eye_pos:
    eye_pos[k] = (eye_pos[k] - Vector((0, 0, Z0))) * s
H = TARGET_H
def widen(z):
    """how much wider than the sculpt at a given height: hips and waist most, shoulders a little, head not at all"""
    t = z / H
    if t > 0.84:
        return 1.0
    if t > 0.72:
        return 1.0 + 0.18 * (0.84 - t) / 0.12
    if t > 0.42:
        return 1.22 + 0.10 * math.sin(math.pi * (t - 0.42) / 0.30)
    return 1.0 + 0.22 * t / 0.42
for v in me.vertices:
    w = widen(v.co.z)
    v.co.x *= w
    v.co.y *= 1.0 + (w - 1.0) * 1.15                          # a touch deeper front-to-back than wide
me.update()

# ---------------------------------------------------------------- planar decimation: the sculpt becomes clean facets
d = body.modifiers.new('planar', 'DECIMATE')
d.decimate_type, d.angle_limit, d.use_dissolve_boundaries = 'DISSOLVE', math.radians(ANGLE), False
bpy.ops.object.modifier_apply(modifier='planar')
t = body.modifiers.new('tri', 'TRIANGULATE')
bpy.ops.object.modifier_apply(modifier='tri')
for p in me.polygons:
    p.use_smooth = False
print('FACETED', len(me.vertices), len(me.polygons), flush=True)

# ---------------------------------------------------------------- landmarks from the mesh, for the skeleton and the clothes
def extreme(key, flt=lambda v: True):
    return max((v.co for v in me.vertices if flt(v)), key=key)
handL = extreme(lambda c: c.x)                                # fingertips of the left hand (her left is +x)
handR = extreme(lambda c: -c.x)
# shoulder: the widest point of the torso just below the arm root
def width_at(z, dz=0.02, xmax=0.26):
    xs = [v.co.x for v in me.vertices if abs(v.co.z - z) < dz and abs(v.co.x) < xmax]   # the torso only: the hands hang at waist height
    return (max(xs) if xs else 0.0, min(xs) if xs else 0.0)
sh_z = 0.80 * H
sh_x = 0.78 * width_at(sh_z, xmax=0.3)[0]
hip_z = 0.52 * H
foot_z = 0.0
J = {'Hips': (0, 0.0, hip_z), 'LowerBack': (0, 0.01, hip_z + 0.05 * H), 'Spine': (0, 0.01, 0.64 * H), 'Spine1': (0, 0.01, 0.73 * H),
     'Neck': (0, -0.005, 0.855 * H), 'Neck1': (0, -0.01, 0.885 * H), 'Head': (0, -0.015, 0.91 * H), 'HeadTop': (0, -0.01, H)}
for side, hand in (('Left', handL), ('Right', handR)):
    sx = 1 if side == 'Left' else -1
    sh = Vector((sx * sh_x, -0.005, sh_z))
    tip = Vector(hand)
    wrist = sh + (tip - sh) * 0.80
    elbow = sh + (tip - sh) * 0.46
    J[side + 'Shoulder'] = (sx * 0.02, -0.005, 0.84 * H)
    J[side + 'Arm'] = tuple(sh)
    J[side + 'ForeArm'] = tuple(elbow)
    J[side + 'Hand'] = tuple(wrist)
    J[side + 'HandEnd'] = tuple(tip)
    J[side + 'UpLeg'] = (sx * 0.065 * H, 0.0, hip_z - 0.01)
    J[side + 'Leg'] = (sx * 0.07 * H, 0.0, 0.29 * H)
    J[side + 'Foot'] = (sx * 0.075 * H, 0.0, 0.045 * H)
    J[side + 'ToeBase'] = (sx * 0.075 * H, -0.10, 0.015)
    J[side + 'ToeEnd'] = (sx * 0.075 * H, -0.16, 0.01)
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
        made[name].use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
BONES = [b.name for b in arm.data.bones]
# auto weights (bone heat)
for o in bpy.data.objects:
    o.select_set(o is body or o is arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('RIGGED', len(BONES), 'bones; groups on body', len(body.vertex_groups), flush=True)


def rest_bone(n):
    b = arm.data.bones[n]
    return arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local


def weight(ob, vi, g):
    try:
        return ob.vertex_groups[g].weight(vi)
    except (KeyError, RuntimeError):
        return 0.0


# ---------------------------------------------------------------- garments: shells grown from the body's own faces (they inherit its weights)
def shell(name, keep, push, mat, exclude_groups=(), min_w=0.3):
    verts, faces, remap, src = [], [], {}, []
    for p in me.polygons:
        c = p.center
        if not keep(c):
            continue
        if any(weight(body, v, g) > min_w for v in p.vertices for g in exclude_groups):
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
        for g in me.vertices[v].groups:
            gn = body.vertex_groups[g.group].name
            if gn in BONES and g.weight > 0.001:
                (ob.vertex_groups.get(gn) or ob.vertex_groups.new(name=gn)).add([i], g.weight, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE')
    md.object = arm
    ob.parent = arm
    sm = ob.modifiers.new('solid', 'SOLIDIFY')
    sm.thickness, sm.offset = 0.008, 1.0
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return ob


WAIST = 0.60 * H
NECK = rest_bone('Neck')[0].z + 0.03
HAND_R = 0.16 * H
hands = [Vector(J['LeftHandEnd']), Vector(J['RightHandEnd'])]
dress = shell('queen_dress', lambda c: WAIST - 0.08 < c.z < NECK and all((c - hp).length > HAND_R for hp in hands), 0.012, M_DRESS,
              exclude_groups=('Head',), min_w=0.5)
# leg-of-mutton sleeves: swell the upper arm
for side in ('Left', 'Right'):
    h, t = rest_bone(side + 'Arm')
    ax = (t - h).normalized()
    L = (t - h).length
    for v in dress.data.vertices:
        dd = v.co - h
        u = dd.dot(ax)
        r = dd - ax * u
        if -0.02 < u < L * 1.02 and r.length < 0.09:
            k = 1.0 + 0.9 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (u + 0.02) / (L * 0.95)))) ** 1.3)
            v.co = h + ax * u + r * k
dress.data.materials.append(M_LACE)
wl, wr, nk = rest_bone('LeftHand')[0], rest_bone('RightHand')[0], rest_bone('Neck')[0]
for p in dress.data.polygons:
    c = sum((dress.data.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices)
    if (c - wl).length < 0.12 or (c - wr).length < 0.12 or (nk.z - 0.045 < c.z < nk.z + 0.03):   # cuffs, and a collar band
        p.material_index = 1
# the skirt: a twelve-sided faceted bell from the waist to the floor, a short train; front panel rides the stride
def ring(z, r, n=12, train=0.0, cy=0.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + math.pi / n
        rr = r * (1.0 + (train * max(0.0, math.sin(a)) ** 2 if train else 0.0))
        pts.append((math.cos(a) * rr, cy + math.sin(a) * rr * 0.85, z))
    return pts
wx = width_at(WAIST)[0]
rings = [ring(0.012, 0.50, train=0.35), ring(0.18 * H, 0.42, train=0.2), ring(0.36 * H, 0.31, train=0.06), ring(0.52 * H, wx * 1.12 + 0.01), ring(WAIST + 0.02, wx * 1.06 + 0.01)]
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
hg = skirt.vertex_groups.new(name='Hips')
lg, rg = skirt.vertex_groups.new(name='LeftUpLeg'), skirt.vertex_groups.new(name='RightUpLeg')
for v in skirt.data.vertices:
    f = min(1.0, max(0.0, (WAIST + 0.02 - v.co.z) / (WAIST + 0.02 - 0.012)))
    sside = min(1.0, max(0.0, (v.co.x + 0.08) / 0.16))
    front = 1.0 if v.co.y < 0 else 0.5
    pull = front * 0.8 * min(1.0, f / 0.12 + 0.3)
    lg.add([v.index], pull * sside, 'REPLACE')
    rg.add([v.index], pull * (1 - sside), 'REPLACE')
    hg.add([v.index], 1 - pull, 'REPLACE')
md = skirt.modifiers.new('arm', 'ARMATURE')
md.object = arm
skirt.parent = arm
# hair: a cap over the scalp, swept to a chignon; dot eyes in the sockets; brooch
hh, ht = rest_bone('Head')
brow_z = (eye_pos['L'].z + eye_pos['R'].z) / 2 + 0.03
hair = shell('queen_hair', lambda c: (c.z > brow_z and c.y > hh.y - 0.075) or (c.y > hh.y + 0.02 and c.z > hh.z + 0.01), 0.012, M_HAIR, exclude_groups=(), min_w=2.0)
for p in hair.data.polygons:
    p.use_smooth = False
hv = hair.vertex_groups.get('Head') or hair.vertex_groups.new(name='Head')
hv.add(list(range(len(hair.data.vertices))), 1.0, 'REPLACE')
for g in list(hair.vertex_groups):
    if g.name != 'Head':
        hair.vertex_groups.remove(g)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.05, location=(hh.x, hh.y + 0.10, hh.z + 0.08))
bun = bpy.context.active_object
bun.name = 'queen_chignon'
bun.scale = (1.0, 0.8, 0.8)
bun.data.materials.append(M_HAIR2)
eyes = []
for side_ in ('L', 'R'):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.012, location=eye_pos[side_] + Vector((0, -0.012, 0)))
    e = bpy.context.active_object
    e.name = 'queen_eye_' + side_
    e.data.materials.append(M_EYE)
    eyes.append(e)
bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=0.013, depth=0.006, location=nk + Vector((0, -0.075, 0.02)), rotation=(math.radians(90), 0, 0))
brooch = bpy.context.active_object
brooch.name = 'queen_brooch'
brooch.data.materials.append(M_GOLD)
for ob, bn in ((bun, 'Head'), (brooch, 'Neck'), *[(e, 'Head') for e in eyes]):
    for p in ob.data.polygons:
        p.use_smooth = False
    vg = ob.vertex_groups.new(name=bn)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE')
    md.object = arm
    ob.parent = arm
PARTS = [body, dress, skirt, hair, bun, brooch] + eyes
print('TRIS', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in PARTS}, flush=True)


# ---------------------------------------------------------------- animation: the kit's Walk and Idle retargeted on (bone names match the CMU set)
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

# ---------------------------------------------------------------- turnaround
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
fz = (eye_pos['L'].z + eye_pos['R'].z) / 2
for nm, pos, at, lens in (('t_front', (0.0, -3.6, 1.05), (0, 0, 0.85), 55), ('t_34', (2.4, -2.7, 1.1), (0, 0, 0.85), 55), ('t_side', (3.6, 0.0, 1.05), (0, 0, 0.85), 55),
                          ('t_back', (0.0, 3.6, 1.05), (0, 0, 0.85), 55), ('face', (0.3, -1.0, fz + 0.06), (0, -0.05, fz), 85)):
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
