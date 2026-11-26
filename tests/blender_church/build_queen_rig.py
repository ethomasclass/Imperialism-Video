# A game-style Queen Liliʻuokalani: MakeHuman body shaped and decimated, flat palette, a costume built from the
# MakeHuman helper meshes and skinned to a CMU-named rig, the kit's walk and idle retargeted onto it. See QUEEN_DESIGN.md.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python build_queen_rig.py -- <out_dir>
# Needs Blender 4.2+ with the MPFB extension and the makehuman_system_assets pack. Writes check renders, queen_rig.glb
# (skinned, Walk/Idle/Stand) and queen_window.glb (static, the cold-open pose).
import bpy, math, os, sys
from mathutils import Vector, Matrix, Quaternion
from bl_ext.user_default.mpfb.services.humanservice import HumanService

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
sc.render.fps = 30
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

# ---- palette (the kit's)
SKIN, LIPS, HAIR = '#8a6143', '#6b4232', '#36302c'
DRESS, LACE, GOLD = '#29242b', '#ebe4d3', '#c9a648'


def srgb(hexcol):
    h = hexcol.lstrip('#')
    col = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in col) + (1,)


def pmat(name, hexcol, rough=0.8, spec=0.25):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(hexcol)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    return m



# ---- the body: a stout, upright woman of 55; the head and hands a touch large (stylised, not cartoon)
hi = HumanService._create_default_human_info_dict()
hi['name'] = 'queen'
hi['phenotype'] = dict(gender=1.0, age=0.72, muscle=0.45, weight=0.74, proportions=0.4, height=0.47, cupsize=0.65, firmness=0.25,
                       race=dict(asian=0.5, african=0.22, caucasian=0.28))
T = {'head-round': 0.4, 'head-fat-incr': 0.35, 'head-scale-horiz-incr': 0.35, 'head-scale-vert-incr': 0.3, 'head-scale-depth-incr': 0.3,
     'nose-width2-incr': 0.4, 'nose-flaring-incr': 0.4, 'nose-point-width-incr': 0.35, 'nose-volume-incr': 0.25,
     'mouth-scale-horiz-incr': 0.25, 'mouth-lowerlip-volume-incr': 0.3, 'mouth-upperlip-volume-incr': 0.15,
     'chin-width-incr': 0.35, 'neck-double-incr': 0.3, 'neck-scale-horiz-incr': 0.3, 'neck-scale-vert-decr': 0.2,
     'l-cheek-volume-incr': 0.4, 'r-cheek-volume-incr': 0.4, 'l-eye-eyefold-down': 0.35, 'r-eye-eyefold-down': 0.35,
     'l-eye-scale-incr': 0.1, 'r-eye-scale-incr': 0.1, 'eyebrows-angle-down': 0.2,
     'measure-waist-circ-incr': 0.45, 'measure-bust-circ-incr': 0.3, 'measure-hips-circ-incr': 0.3, 'torso-scale-depth-incr': 0.25,
     'measure-shoulder-dist-incr': 0.2, 'measure-neck-circ-incr': 0.3}
hi['targets'] = [dict(target=k, value=v) for k, v in T.items()]
hi['rig'] = 'cmu_mb'
hi['eyes'] = 'low-poly/low-poly.mhclo'
hi['eyebrows'] = 'eyebrow006/eyebrow006.mhclo'
hi['skin_material_type'] = 'NONE'
ds = HumanService.get_default_deserialization_settings()
ds['subdiv_levels'] = 0
body = HumanService.deserialize_from_dict(hi, ds)
arm = body.parent
arm.name = 'queen'
parts_mh = [o for o in bpy.data.objects if o.type == 'MESH' and o is not body]
print('BUILT', body.name, arm.name, len(arm.data.bones), [o.name for o in parts_mh], flush=True)
BONES = [b.name for b in arm.data.bones]
bpy.context.view_layer.objects.active = body
for o in bpy.data.objects:
    o.select_set(o is body)
bpy.ops.object.shape_key_remove(all=True, apply_mix=True)   # bake the MakeHuman targets: the basis is the default body
# (materials after the build: MPFB's build sweeps unused datablocks)
M_SKIN, M_LIPS, M_HAIR = pmat('q_skin', SKIN), pmat('q_lips', LIPS), pmat('q_hair', HAIR, 0.6, 0.35)
M_DRESS, M_LACE, M_GOLD, M_EYE = pmat('q_dress', DRESS, 0.85, 0.2), pmat('q_lace', LACE, 0.9, 0.15), pmat('q_gold', GOLD, 0.35, 0.8), pmat('q_eye', '#1a1411', 0.3, 0.6)
me0 = body.data
gidx = {g.name: g.index for g in body.vertex_groups}


def groups_of(vi):
    return {body.vertex_groups[g.group].name: g.weight for g in me0.vertices[vi].groups}


def in_group(vi, g, w=0.5):
    return any(x.group == gidx[g] and x.weight > w for x in me0.vertices[vi].groups)


def rest_bone(n):
    b = arm.data.bones[n]
    return arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local


def extract(name, groups, keep=lambda c: True, w=0.5, exclude=(), push=0.0):
    """faces whose vertices all belong to one of `groups`, rest pose, world space, carrying the body's bone weights"""
    verts, faces, remap, src = [], [], {}, []
    for p in me0.polygons:
        if not all(any(in_group(v, g, w) for g in groups) for v in p.vertices):
            continue
        if any(in_group(v, g, 0.3) for v in p.vertices for g in exclude):
            continue
        c = body.matrix_world @ (sum((me0.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices))
        if not keep(c):
            continue
        f = []
        for v in p.vertices:
            if v not in remap:
                remap[v] = len(verts)
                verts.append(body.matrix_world @ me0.vertices[v].co)
                src.append(v)
            f.append(remap[v])
        faces.append(f)
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.update()
    if push:
        R = body.matrix_world.to_3x3()
        for i, v in enumerate(src):
            m.vertices[i].co += (R @ me0.vertices[v].normal).normalized() * push
    ob = bpy.data.objects.new(name, m)
    sc.collection.objects.link(ob)
    for i, v in enumerate(src):
        for g, wt in groups_of(v).items():
            if g in BONES and wt > 0.001:
                vg = ob.vertex_groups.get(g) or ob.vertex_groups.new(name=g)
                vg.add([i], wt, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE')
    md.object = arm
    ob.parent = arm
    return ob


WAIST = rest_bone('Spine')[0].z + 0.01
NECK_TOP = rest_bone('Neck1')[0].z + 0.02
HANDS = [rest_bone(n)[0] for n in ('LeftHand', 'RightHand')]
def torso_or_arm(c):
    return WAIST - 0.14 < c.z < NECK_TOP + 0.01 and all((c - h).length > 0.09 for h in HANDS)
dress = extract('queen_dress', ['body'], keep=torso_or_arm, w=0.01, exclude=('Head',), push=0.010)
skirt = extract('queen_skirt', ['helper-skirt'], push=0.004, w=0.01)   # (a 0.5 cut drops a strip of faces down one side)

if os.environ.get('DEBUG_SKIRT'):
    skm = skirt.data
    use = {}
    for pg in skm.polygons:
        for e in pg.edge_keys:
            use[e] = use.get(e, 0) + 1
    bnd = [e for e, n in use.items() if n == 1]
    zs = sorted(round((skm.vertices[e[0]].co.z + skm.vertices[e[1]].co.z) / 2, 2) for e in bnd)
    print('SKIRTDBG faces', len(skm.polygons), 'verts', len(skm.vertices), 'boundary edges', len(bnd), 'their z', zs[:6], '...', zs[-6:], flush=True)
    mid = [z for z in zs if 0.2 < z < 0.9]
    print('SKIRTDBG boundary edges between waist and hem:', len(mid), flush=True)
    dup = {}
    for v in skm.vertices:
        k = (round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3))
        dup[k] = dup.get(k, 0) + 1
    print('SKIRTDBG duplicate positions', sum(1 for n in dup.values() if n > 1), flush=True)
    sys.exit(0)
# the sleeves: a puff at the shoulder, tight below the elbow (the rest pose is an A-pose, so measure along the bone)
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
# the skirt: a bell to the floor, a short train behind
sk = skirt.data
zmin, ztop = min(v.co.z for v in sk.vertices), max(v.co.z for v in sk.vertices)
cx = sum(v.co.x for v in sk.vertices) / len(sk.vertices)
cy = sum(v.co.y for v in sk.vertices) / len(sk.vertices)
hem = []
for v in sk.vertices:
    f = (ztop - v.co.z) / (ztop - zmin)
    r = Vector((v.co.x - cx, v.co.y - cy, 0))
    v.co = Vector((cx, cy, v.co.z)) + r * (1.0 + 0.6 * f ** 0.7)       # wide from the hips down: the stride stays inside it
    if f > 0.97:
        v.co.z = 0.012
        if v.co.y > cy:
            v.co.y += 0.12 * (v.co.y - cy) / max(1e-6, r.length)
        hem.append(v.index)
hg = skirt.vertex_groups.get('Hips') or skirt.vertex_groups.new(name='Hips')
LEGS = ('LHipJoint', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase', 'RHipJoint', 'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase')
for n in ('LeftUpLeg', 'RightUpLeg'):
    if not skirt.vertex_groups.get(n):
        skirt.vertex_groups.new(name=n)
_tl = []
for v in sk.vertices:                                      # the skirt hangs from the hips; the legs pull it a little, and the
    f = min(1.0, max(0.0, (ztop - v.co.z) / (ztop - 0.012)))   # pull blends across the centre line so a stride can't tear it
    tl = 0.0
    for g in skirt.vertex_groups:
        if g.name in LEGS:
            try:
                tl += g.weight(v.index)
            except RuntimeError:
                pass
            g.remove([v.index])
    sside = min(1.0, max(0.0, (v.co.x - cx + 0.08) / 0.16))   # 0 right ... 1 left, smooth over 16 cm
    front = 1.0 if v.co.y < cy else 0.55                   # the front panel rides the stride; the back trails
    pull = front * 0.85 * min(1.0, f / 0.12 + 0.3)            # the whole panel swings with the stride, hem included
    _tl.append(tl)
    skirt.vertex_groups['LeftUpLeg'].add([v.index], pull * sside, 'REPLACE')
    skirt.vertex_groups['RightUpLeg'].add([v.index], pull * (1.0 - sside), 'REPLACE')
    hg.add([v.index], 1.0 - pull, 'REPLACE')

print('SKIRT helper leg weight mean', round(sum(_tl) / len(_tl), 3), flush=True)
# materials on the dress: lace collar and cuffs, the rest dark
for ob in (dress, skirt):
    ob.data.materials.append(M_DRESS)
    ob.data.materials.append(M_LACE)
wl, wr, nk = rest_bone('LeftHand')[0], rest_bone('RightHand')[0], rest_bone('Neck')[0]
for p in dress.data.polygons:
    c = sum((dress.data.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices)
    if (c - wl).length < 0.15 or (c - wr).length < 0.15 or (c.z > nk.z - 0.005 and (c - nk).length < 0.11):
        p.material_index = 1


def weighted_prim(name, mat, bone, make):
    make()
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(mat)
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE')
    md.object = arm
    ob.parent = arm
    return ob


hh, ht = rest_bone('Head')
bun = weighted_prim('queen_chignon', M_HAIR, 'Head', lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.052, segments=12, ring_count=8, location=ht + Vector((0, 0.07, -0.045))))
bun.scale = (1.0, 0.8, 0.8)
brooch = weighted_prim('queen_brooch', M_GOLD, 'Neck', lambda: bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.006, vertices=8, location=nk + Vector((0, -0.065, 0.02)), rotation=(math.radians(90), 0, 0)))

# ---- the body itself: drop the helpers, decimate, flat palette by region, faceted
bpy.context.view_layer.objects.active = body
for m in list(body.modifiers):
    if m.type == 'MASK':
        bpy.ops.object.modifier_apply(modifier=m.name)
dec = body.modifiers.new('dec', 'DECIMATE')
dec.ratio, dec.use_symmetry, dec.vertex_group_factor = 0.16, True, 0.5
bpy.ops.object.modifier_apply(modifier='dec')
body.data.materials.clear()
for m in (M_SKIN, M_LIPS, M_HAIR):
    body.data.materials.append(m)
gidx = {g.name: g.index for g in body.vertex_groups}
for p in body.data.polygons:
    sc_ = sum(1 for v in p.vertices if any(x.group == gidx.get('scalp', -1) and x.weight > 0.3 for x in body.data.vertices[v].groups))
    lp = sum(1 for v in p.vertices if any(x.group == gidx.get('lips', -1) and x.weight > 0.3 for x in body.data.vertices[v].groups))
    p.material_index = 2 if sc_ >= len(p.vertices) - 1 else (1 if lp >= len(p.vertices) - 1 else 0)
    p.use_smooth = False
for ob in parts_mh:                                        # eyes one dark colour, brows dark; no textures anywhere
    ob.data.materials.clear()
    ob.data.materials.append(M_EYE if 'low-poly' in ob.name else M_HAIR)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.name = 'queen_eyes' if 'low-poly' in ob.name else 'queen_brows'
for ob in (dress, skirt):
    d = ob.modifiers.new('dec', 'DECIMATE')
    d.ratio = 0.5
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier='dec')
    for p in ob.data.polygons:
        p.use_smooth = False
    sm = ob.modifiers.new('solid', 'SOLIDIFY')
    sm.thickness, sm.offset = 0.008, 1.0
    ob.modifiers.move(len(ob.modifiers) - 1, 0)           # solidify before the armature deforms it
PARTS = [body, dress, skirt, bun, brooch] + parts_mh
print('TRIS', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in PARTS}, flush=True)

# ---- animation: the kit's Walk and Idle (Quaternius, CC0) retargeted onto this skeleton by world-space rotation delta
QSRC = os.path.join(HERE, 'assets', 'quaternius_animated_human', 'animated_human.blend')
with bpy.data.libraries.load(QSRC, link=False) as (src, dst):
    dst.objects = ['Human Armature']
    dst.actions = ['Walk', 'Idle']
qa = bpy.data.objects['Human Armature']
sc.collection.objects.link(qa)
qa.animation_data_create()
KQ = 1.7 / 5.55
MAP = {'Hips': 'Hips', 'Spine': 'LowerBack', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Neck', 'Head': 'Head',
       'LeftShoulder': 'LeftShoulder', 'LeftArm': 'LeftArm', 'LeftForeArm': 'LeftForeArm', 'LeftHand': 'LeftHand',
       'RightShoulder': 'RightShoulder', 'RightArm': 'RightArm', 'RightForeArm': 'RightForeArm', 'RightHand': 'RightHand',
       'LeftUpLeg': 'LeftUpLeg', 'LeftLeg': 'LeftLeg', 'LeftFoot': 'LeftFoot', 'LeftToeBase': 'LeftToeBase',
       'RightUpLeg': 'RightUpLeg', 'RightLeg': 'RightLeg', 'RightFoot': 'RightFoot', 'RightToeBase': 'RightToeBase'}
ORDER = [b.name for b in arm.data.bones]                   # parents come first in Blender's bone order


def all_fcurves(act):
    """an action's f-curves, on Blender 5's layered actions as well as 4.x"""
    if hasattr(act, 'fcurves'):
        return list(act.fcurves)
    return [fc for layer in act.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]


def retarget(action_name, new_name, step=1):
    qa.animation_data.action = bpy.data.actions[action_name]
    act = bpy.data.actions.new(new_name)
    arm.animation_data_create()
    arm.animation_data.action = act
    f0, f1 = bpy.data.actions[action_name].frame_range
    frames = list(range(int(f0), int(math.ceil(f1)) + 1, step))
    Aq = qa.matrix_world
    Am = arm.matrix_world
    rf = Aq @ qa.data.bones['LeftToeBase'].head_local - Aq @ qa.data.bones['LeftFoot'].head_local
    rf.z = 0
    G = rf.normalized().rotation_difference(Vector((0, -1, 0))).to_matrix()   # the source rest faces the other way
    rest_q = {b.name: G @ (Aq @ b.matrix_local).to_3x3() for b in qa.data.bones}
    rest_m = {b.name: (Am @ b.matrix_local).to_3x3() for b in arm.data.bones}
    hip_rest_q = G @ (Aq @ qa.data.bones['Hips'].head_local)
    sc.frame_set(int(f0))
    bpy.context.view_layer.update()
    fwd = G @ ((Aq @ qa.pose.bones['LeftToeBase'].matrix).translation - (Aq @ qa.pose.bones['LeftFoot'].matrix).translation)
    fwd.z = 0
    Rfix = fwd.normalized().rotation_difference(Vector((0, -1, 0))).to_matrix()
    print('RETARGET facing fix', round(math.degrees(math.atan2(fwd.x, -fwd.y)), 1), flush=True)
    hip_rest_m = Am @ arm.data.bones['Hips'].head_local
    for f in frames:
        sc.frame_set(f)
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.location = (0, 0, 0)
        bpy.context.view_layer.update()
        for mb in ORDER:
            src = next((k for k, v in MAP.items() if v == mb), None)
            pb = arm.pose.bones[mb]
            if src is None:
                continue
            qpb = qa.pose.bones[src]
            Rw = (G @ (Aq @ qpb.matrix).to_3x3()) @ rest_q[src].inverted()    # the source bone's world rotation off its rest
            Ra = (rest_m[mb] @ Vector((0, 1, 0))).rotation_difference(rest_q[src] @ Vector((0, 1, 0))).to_matrix()
            target = Rfix @ Rw @ Ra @ rest_m[mb]                                # our bone points where the source bone points
            cur = (Am @ pb.matrix).to_3x3()
            Rl = cur.inverted() @ target                                        # expressed in our bone's current frame
            pb.rotation_quaternion = (pb.rotation_quaternion.to_matrix() @ Rl).to_quaternion()
            if mb == 'Hips':
                hip_w = G @ (Aq @ qpb.matrix).translation
                d = Rfix @ (hip_w - hip_rest_q)                                 # the source is already in metres (its object scale)
                pb.location = (Am.to_3x3() @ rest_m['Hips']).inverted() @ Vector((d.x, d.y, d.z))
                pb.keyframe_insert('location', frame=f)
            bpy.context.view_layer.update()
            pb.keyframe_insert('rotation_quaternion', frame=f)
    for fc in all_fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    return act


qa.scale = (KQ, KQ, KQ)
bpy.context.view_layer.update()
bpy.context.view_layer.update()
A_WALK = retarget('Walk', 'Walk')
A_IDLE = retarget('Idle', 'Idle', step=4)
print('RETARGETED', A_WALK.frame_range[:], A_IDLE.frame_range[:], flush=True)

# a standing pose with one hand toward the glass (the cold open), keyed as its own action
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

# ---- check renders: turnaround in the stand pose, a face, and a walk strip
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 700, 1000
w = sc.world or bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.40, 0.43, 0.41, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.7
sun = bpy.data.lights.new('sun', 'SUN')
sun.energy, sun.angle = 3.0, math.radians(3)
so = bpy.data.objects.new('sun', sun)
sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), math.radians(10), math.radians(-40))
fill = bpy.data.lights.new('fill', 'AREA')
fill.energy, fill.size = 150, 2.5
fo = bpy.data.objects.new('fill', fill)
sc.collection.objects.link(fo)
fo.location = (1.8, -1.8, 2.0)
fo.rotation_euler = (math.radians(60), 0, math.radians(45))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
qa.hide_render = True


def look(pos, at, lens=50):
    cam.location = pos
    cam.data.lens = lens
    cam.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()


def shot(nm):
    sc.render.filepath = os.path.join(OUT, nm + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', nm, flush=True)


arm.animation_data.action = A_STAND
sc.frame_set(0)
face_z = (hh.z + ht.z) / 2 + 0.01
for nm, pos, at, lens in (('t_front', (0.0, -3.4, 1.1), (0, 0, 0.95), 50), ('t_34', (2.3, -2.5, 1.1), (0, 0, 0.95), 50),
                          ('t_side', (3.4, 0.0, 1.1), (0, 0, 0.95), 50), ('t_back', (0.0, 3.4, 1.1), (0, 0, 0.95), 50),
                          ('face', (0.28, -0.95, face_z + 0.03), (0, -0.05, face_z), 85)):
    look(pos, at, lens)
    shot(nm)
arm.animation_data.action = A_WALK
look((2.6, -2.4, 1.1), (0, 0, 0.95), 50)
f0, f1 = A_WALK.frame_range
sc.render.resolution_x, sc.render.resolution_y = 600, 1000
for i, f in enumerate([int(f0 + (f1 - f0) * k / 6) for k in range(6)]):
    sc.frame_set(f)
    shot(f'walk_{i}')

# ---- export: the skinned rig with its actions, then a static copy in the cold-open pose
for ob in bpy.data.objects:
    ob.select_set(ob in PARTS or ob is arm)
arm.animation_data.action = A_STAND
sc.frame_set(0)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'queen_rig.glb'), export_format='GLB', use_selection=True, export_apply=True,
                          export_yup=True, export_materials='EXPORT', export_animations=True, export_skins=True,
                          export_animation_mode='ACTIONS', export_nla_strips=False, export_force_sampling=True, export_frame_step=2)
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
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'queen_window.glb'), export_format='GLB', use_selection=True, export_apply=True,
                          export_yup=True, export_materials='EXPORT', export_animations=False, export_skins=False)
print('GLB', os.path.getsize(os.path.join(OUT, 'queen_rig.glb')), os.path.getsize(os.path.join(OUT, 'queen_window.glb')), flush=True)
