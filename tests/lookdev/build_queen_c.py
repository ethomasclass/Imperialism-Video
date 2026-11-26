# Option C: the Queen on MakeHuman's 741-vertex proxy body (CC0): correct anatomy, clean facets, faceless but for two
# dot eyes. Hair, dress, collar and brooch built in code from the body; skinned to the CMU-named rig; the kit's walk
# and idle retargeted on. Writes a turnaround, queen_rig.glb (skinned, Walk/Idle/Stand) and queen_window.glb (static).
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python build_queen_c.py -- <out_dir>
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.objectservice import ObjectService

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'assets')
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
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


# ---------------------------------------------------------------- the body: stout, upright, mid-fifties
hi = HumanService._create_default_human_info_dict()
hi['name'] = 'queen'
hi['phenotype'] = dict(gender=1.0, age=0.72, muscle=0.45, weight=0.76, proportions=0.4, height=0.46, cupsize=0.65, firmness=0.25,
                       race=dict(asian=0.5, african=0.22, caucasian=0.28))
hi['targets'] = [dict(target=k, value=v) for k, v in {'measure-waist-circ-incr': 0.45, 'measure-bust-circ-incr': 0.3, 'measure-hips-circ-incr': 0.3,
                                                      'torso-scale-depth-incr': 0.25, 'measure-shoulder-dist-incr': 0.15, 'neck-scale-vert-decr': 0.15,
                                                      'head-scale-horiz-incr': 0.2, 'head-scale-vert-incr': 0.15, 'head-scale-depth-incr': 0.15}.items()]
hi['rig'] = 'cmu_mb'
hi['proxy'] = 'proxy741/proxy741.proxy'
hi['skin_material_type'] = 'NONE'
ds = HumanService.get_default_deserialization_settings()
ds['subdiv_levels'] = 0
base = HumanService.deserialize_from_dict(hi, ds)
arm = base.parent
arm.name = 'queen'
body = ObjectService.find_object_of_type_amongst_nearest_relatives(base, 'Proxymeshes')
body.name = 'queen_body'
bpy.context.view_layer.objects.active = base
for o in bpy.data.objects:
    o.select_set(o is base)
bpy.ops.object.shape_key_remove(all=True, apply_mix=True)     # bake the shape into the base (the helpers are read from it)
print('BUILT', base.name, body.name, len(body.data.vertices), arm.name, flush=True)
BONES = [b.name for b in arm.data.bones]
M_SKIN, M_DRESS, M_LACE, M_HAIR, M_HAIR2, M_GOLD, M_EYE = pmat('q_skin', SKIN), pmat('q_dress', DRESS, 0.9), pmat('q_lace', LACE, 0.9, 0.15), pmat('q_hair', HAIR, 0.6, 0.35), pmat('q_hair2', HAIR2, 0.6, 0.35), pmat('q_gold', GOLD, 0.35, 0.8), pmat('q_eye', EYE, 0.3, 0.6)


def rest_bone(n):
    b = arm.data.bones[n]
    return arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local


def weight(ob, vi, g):
    try:
        return ob.vertex_groups[g].weight(vi)
    except (KeyError, RuntimeError):
        return 0.0


# ---------------------------------------------------------------- the head: the proxy's own is cut off at the neck and a designed one put on:
# a faceted oval, a little large (stylised), a brow ridge, dot eyes, no mouth; the hair a cap with a real hairline and a chignon
hh, ht = rest_bone('Head')
bm = bmesh.new()
bm.from_mesh(body.data)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
cut = [f for f in bm.faces if any(weight(body, v.index, 'Head') > 0.25 for v in f.verts) and (body.matrix_world @ f.calc_center_median()).z > hh.z - 0.075]   # the whole proxy head and jaw go
bmesh.ops.delete(bm, geom=cut, context='FACES')
bm.to_mesh(body.data)
bm.free()
body.data.materials.clear()
body.data.materials.append(M_SKIN)
for p in body.data.polygons:
    p.use_smooth = False


def ring(cx, cy, z, r, n=10, sy=1.0, rot=0.0):
    return [(cx + math.cos(rot + 2 * math.pi * i / n) * r, cy + math.sin(rot + 2 * math.pi * i / n) * r * sy, z) for i in range(n)]


def loft(name, rings, m, cap_bottom=True, cap_top=True, bone='Head'):
    n = len(rings[0])
    verts = [p for r in rings for p in r]
    faces = []
    for k in range(len(rings) - 1):
        for i in range(n):
            a_, b_ = k * n + i, k * n + (i + 1) % n
            faces.append((a_, b_, b_ + n, a_ + n))
    if cap_bottom:
        faces.append(tuple(range(n))[::-1])
    if cap_top:
        faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = False
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(verts))), 1.0, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE')
    md.object = arm
    ob.parent = arm
    return ob


HZ0, HZ1 = hh.z - 0.065, ht.z + 0.045                        # chin to crown, a little taller than the proxy's head
H = HZ1 - HZ0
CX, CY = hh.x, hh.y + 0.01
hr = [ring(CX, CY + 0.012, HZ0, 0.052, sy=0.85), ring(CX, CY + 0.006, HZ0 + H * 0.18, 0.102, sy=0.92), ring(CX, CY, HZ0 + H * 0.44, 0.124, sy=1.0),
      ring(CX, CY + 0.004, HZ0 + H * 0.66, 0.126, sy=1.02), ring(CX, CY + 0.012, HZ0 + H * 0.86, 0.098, sy=0.96), ring(CX, CY + 0.018, HZ1, 0.04, sy=0.9)]
head = loft('queen_head', hr, M_SKIN)
# brow ridge: a slim wedge across the face just above the eyes
BZ_ = HZ0 + H * 0.56
brow = loft('queen_brow', [[(CX - 0.072, CY - 0.112, BZ_ - 0.004), (CX + 0.072, CY - 0.112, BZ_ - 0.004), (CX + 0.072, CY - 0.095, BZ_ - 0.004), (CX - 0.072, CY - 0.095, BZ_ - 0.004)],
                            [(CX - 0.068, CY - 0.121, BZ_ + 0.008), (CX + 0.068, CY - 0.121, BZ_ + 0.008), (CX + 0.068, CY - 0.095, BZ_ + 0.008), (CX - 0.068, CY - 0.095, BZ_ + 0.008)]], M_SKIN)
# dot eyes, set in a little, under the brow
eyes = []
for sx in (-1, 1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.0115, location=(CX + sx * 0.045, CY - 0.118, BZ_ - 0.028))
    e = bpy.context.active_object
    e.name = f'queen_eye_{"l" if sx > 0 else "r"}'
    e.data.materials.append(M_EYE)
    eyes.append(e)
print('HEAD', round(HZ0, 3), round(HZ1, 3), flush=True)
# ---------------------------------------------------------------- garments from the base mesh (its helpers carry the weights)
gidx = {g.name: g.index for g in base.vertex_groups}
me0 = base.data


def in_group(vi, g, w=0.5):
    return any(x.group == gidx[g] and x.weight > w for x in me0.vertices[vi].groups)


def extract(name, groups, keep=lambda c: True, w=0.5, exclude=(), push=0.0, mat=None):
    verts, faces, remap, src = [], [], {}, []
    for p in me0.polygons:
        if not all(any(in_group(v, g, w) for g in groups) for v in p.vertices):
            continue
        if any(in_group(v, g, 0.3) for v in p.vertices for g in exclude):
            continue
        c = base.matrix_world @ (sum((me0.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices))
        if not keep(c):
            continue
        f = []
        for v in p.vertices:
            if v not in remap:
                remap[v] = len(verts)
                verts.append(base.matrix_world @ me0.vertices[v].co + (base.matrix_world.to_3x3() @ me0.vertices[v].normal).normalized() * push)
                src.append(v)
            f.append(remap[v])
        faces.append(f)
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.update()
    ob = bpy.data.objects.new(name, m)
    sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    for i, v in enumerate(src):
        for g in me0.vertices[v].groups:
            gn = base.vertex_groups[g.group].name
            if gn in BONES and g.weight > 0.001:
                (ob.vertex_groups.get(gn) or ob.vertex_groups.new(name=gn)).add([i], g.weight, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE')
    md.object = arm
    ob.parent = arm
    return ob


WAIST = rest_bone('Spine')[0].z + 0.01
NECK_TOP = rest_bone('Neck1')[0].z + 0.02
HANDS = [rest_bone(n)[0] for n in ('LeftHand', 'RightHand')]
dress = extract('queen_dress', ['body'], keep=lambda c: WAIST - 0.14 < c.z < NECK_TOP + 0.01 and all((c - h).length > 0.09 for h in HANDS), w=0.01, exclude=('Head',), push=0.012, mat=M_DRESS)
skirt = extract('queen_skirt', ['helper-skirt'], push=0.004, w=0.01, mat=M_DRESS)
# sleeves: the puff at the shoulder
for side in ('Left', 'Right'):
    h, t = rest_bone(side + 'Arm')
    ax = (t - h).normalized()
    L = (t - h).length
    for v in dress.data.vertices:
        d = v.co - h
        u = d.dot(ax)
        r = d - ax * u
        if -0.02 < u < L * 1.02 and r.length < 0.085:
            k = 1.0 + 0.8 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (u + 0.02) / (L * 0.95)))) ** 1.3)
            v.co = h + ax * u + r * k
# the skirt: a bell to the floor, a short train; the front panel swings with the stride
sk = skirt.data
zmin, ztop = min(v.co.z for v in sk.vertices), max(v.co.z for v in sk.vertices)
cx = sum(v.co.x for v in sk.vertices) / len(sk.vertices)
cy = sum(v.co.y for v in sk.vertices) / len(sk.vertices)
for v in sk.vertices:
    f = (ztop - v.co.z) / (ztop - zmin)
    r = Vector((v.co.x - cx, v.co.y - cy, 0))
    v.co = Vector((cx, cy, v.co.z)) + r * (1.0 + 0.6 * f ** 0.7)
    if f > 0.97:
        v.co.z = 0.012
        if v.co.y > cy:
            v.co.y += 0.12 * (v.co.y - cy) / max(1e-6, r.length)
LEGS = ('LHipJoint', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase', 'RHipJoint', 'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase')
hg = skirt.vertex_groups.get('Hips') or skirt.vertex_groups.new(name='Hips')
for n in ('LeftUpLeg', 'RightUpLeg'):
    if not skirt.vertex_groups.get(n):
        skirt.vertex_groups.new(name=n)
for v in sk.vertices:
    f = min(1.0, max(0.0, (ztop - v.co.z) / (ztop - 0.012)))
    for g in skirt.vertex_groups:
        if g.name in LEGS:
            g.remove([v.index])
    sside = min(1.0, max(0.0, (v.co.x - cx + 0.08) / 0.16))
    front = 1.0 if v.co.y < cy else 0.55
    pull = front * 0.85 * min(1.0, f / 0.12 + 0.3)
    skirt.vertex_groups['LeftUpLeg'].add([v.index], pull * sside, 'REPLACE')
    skirt.vertex_groups['RightUpLeg'].add([v.index], pull * (1.0 - sside), 'REPLACE')
    hg.add([v.index], 1.0 - pull, 'REPLACE')
# lace: collar and cuffs
dress.data.materials.append(M_LACE)
wl, wr, nk = rest_bone('LeftHand')[0], rest_bone('RightHand')[0], rest_bone('Neck')[0]
for p in dress.data.polygons:
    c = sum((dress.data.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices)
    if (c - wl).length < 0.15 or (c - wr).length < 0.15 or (c.z > nk.z - 0.005 and (c - nk).length < 0.11):
        p.material_index = 1
for ob in (dress, skirt):                                    # coarse facets, a little thickness
    d = ob.modifiers.new('dec', 'DECIMATE')
    d.ratio = 0.22 if ob is dress else 0.5
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier='dec')
    for p in ob.data.polygons:
        p.use_smooth = False
    sm = ob.modifiers.new('solid', 'SOLIDIFY')
    sm.thickness, sm.offset = 0.008, 1.0
    ob.modifiers.move(len(ob.modifiers) - 1, 0)


# ---------------------------------------------------------------- hair: a cap with a hairline high on the brow, parted facets, swept to a chignon
cap = [ring(CX, CY + 0.02, HZ0 + H * 0.50, 0.138, sy=1.0), ring(CX, CY + 0.02, HZ0 + H * 0.70, 0.138, sy=1.03), ring(CX, CY + 0.025, HZ0 + H * 0.90, 0.108, sy=0.98), ring(CX, CY + 0.03, HZ1 + 0.012, 0.04, sy=0.9)]
hair = loft('queen_hair', cap, M_HAIR, cap_bottom=False)
hm = hair.data
drop = [p.index for p in hm.polygons if (sum((hm.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices)).y < CY - 0.055
        and (sum((hm.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices)).z < HZ0 + H * 0.80]
bm = bmesh.new()
bm.from_mesh(hm)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES')    # the face shows below the hairline
bm.to_mesh(hm)
bm.free()
sm = hair.modifiers.new('solid', 'SOLIDIFY')
sm.thickness, sm.offset = 0.014, 1.0
hair.modifiers.move(len(hair.modifiers) - 1, 0)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.058, location=(CX, CY + 0.125, HZ0 + H * 0.72))
bun = bpy.context.active_object
bun.name = 'queen_chignon'
bun.scale = (1.0, 0.8, 0.8)
bun.data.materials.append(M_HAIR2)
for p in bun.data.polygons:
    p.use_smooth = False
bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=0.013, depth=0.006, location=nk + Vector((0, -0.07, 0.025)), rotation=(math.radians(90), 0, 0))
brooch = bpy.context.active_object
brooch.name = 'queen_brooch'
brooch.data.materials.append(M_GOLD)
for ob, bn in ((bun, 'Head'), (brooch, 'Neck'), *[(e, 'Head') for e in eyes]):
    vg = ob.vertex_groups.new(name=bn)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE')
    md.object = arm
    ob.parent = arm
base.hide_render = True
base.hide_viewport = True
PARTS = [body, head, brow, dress, skirt, hair, bun, brooch] + eyes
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
                d = Rfix @ (G @ (Aq @ qpb.matrix).translation - hip_rest_q)
                pb.location = (Am.to_3x3() @ rest_m['Hips']).inverted() @ d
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
for nm, pos, at, lens in (('t_front', (0.0, -3.6, 1.05), (0, 0, 0.9), 55), ('t_34', (2.4, -2.7, 1.1), (0, 0, 0.9), 55), ('t_side', (3.6, 0.0, 1.05), (0, 0, 0.9), 55),
                          ('t_back', (0.0, 3.6, 1.05), (0, 0, 0.9), 55), ('face', (0.3, -1.0, HZ0 + H * 0.6), (0, -0.05, HZ0 + H * 0.55), 85)):
    look(pos, at, lens)
    shot(nm)
arm.animation_data.action = A_WALK
look((2.6, -2.4, 1.1), (0, 0, 0.95), 50)
f0, f1 = A_WALK.frame_range
sc.render.resolution_x, sc.render.resolution_y = 600, 1000
for i, f in enumerate([int(f0 + (f1 - f0) * k / 6) for k in range(6)]):
    sc.frame_set(f)
    shot(f'walk_{i}')

# ---------------------------------------------------------------- export: skinned rig, then a static window pose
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
