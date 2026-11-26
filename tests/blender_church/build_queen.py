# Builds a likeness test of Queen Liliʻuokalani with MPFB2 (MakeHuman) in Blender 5.3, dressed in code from the
# MakeHuman helper meshes, posed with one hand toward the window, then exported as a static GLB for the 4.1 kit.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python build_queen.py -- <out_dir> [flat]
# Needs Blender 4.2+ with the MPFB extension (extensions.blender.org/add-ons/mpfb) and the CC0 makehuman_system_assets
# pack unpacked into MPFB's user data folder. Writes face/back34/front.png checks and queen.glb; coldopen.py swaps the
# GLB in for the kit's queen when QUEEN_GLB points at it (QUEEN_DY and QUEEN_YAW nudge her).
import bpy, math, os, sys
from mathutils import Vector, Matrix
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.assetservice import AssetService

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
FLAT = len(argv) > 1 and argv[1] == 'flat'                    # the kit's flat palette, no skin texture, faceted
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

# ---- the human: a 55-year-old Hawaiian woman, from the 1898 portrait (round full face, broad nose, heavy lids, stout)
hi = HumanService._create_default_human_info_dict()
hi['name'] = 'queen'
hi['phenotype'] = dict(gender=1.0, age=0.74, muscle=0.42, weight=0.78, proportions=0.35, height=0.40, cupsize=0.7, firmness=0.2,
                       race=dict(asian=0.5, african=0.22, caucasian=0.28))
T = {'head-round': 0.45, 'head-fat-incr': 0.5, 'head-scale-horiz-incr': 0.25, 'head-age-incr': 0.5,
     'nose-width2-incr': 0.45, 'nose-flaring-incr': 0.5, 'nose-point-width-incr': 0.4, 'nose-base-down': 0.2, 'nose-volume-incr': 0.3,
     'mouth-scale-horiz-incr': 0.25, 'mouth-lowerlip-volume-incr': 0.25, 'mouth-angles-down': 0.3, 'mouth-laugh-lines-in': 0.4,
     'chin-width-incr': 0.4, 'chin-prominent-decr': 0.2, 'neck-double-incr': 0.55, 'neck-scale-horiz-incr': 0.3,
     'l-cheek-volume-incr': 0.45, 'r-cheek-volume-incr': 0.45, 'l-cheek-bones-incr': 0.25, 'r-cheek-bones-incr': 0.25,
     'l-eye-eyefold-down': 0.45, 'r-eye-eyefold-down': 0.45, 'l-eye-height2-decr': 0.3, 'r-eye-height2-decr': 0.3,
     'l-eye-bag-incr': 0.4, 'r-eye-bag-incr': 0.4, 'l-eye-epicanthus-in': 0.2, 'r-eye-epicanthus-in': 0.2,
     'eyebrows-angle-down': 0.25, 'eyebrows-trans-down': 0.2, 'forehead-scale-vert-decr': 0.2,
     'measure-waist-circ-incr': 0.5, 'measure-bust-circ-incr': 0.35, 'measure-hips-circ-incr': 0.3, 'torso-scale-depth-incr': 0.3,
     'measure-shoulder-dist-incr': 0.2, 'measure-neck-circ-incr': 0.3}
hi['targets'] = [dict(target=k, value=v) for k, v in T.items()]
hi['rig'] = 'default'
hi['eyes'] = 'low-poly/low-poly.mhclo'
hi['eyebrows'] = 'eyebrow006/eyebrow006.mhclo'
hi['eyelashes'] = 'eyelashes02/eyelashes02.mhclo'
hi['skin_mhmat'] = 'middleage_asian_female/middleage_asian_female.mhmat'
hi['skin_material_type'] = 'MAKESKIN'
hi['eyes_material_type'] = 'MAKESKIN'
eye_mhclo = AssetService.find_asset_absolute_path(hi['eyes'], 'eyes')
uu = [l.split()[1] for l in open(eye_mhclo, encoding='utf-8') if l.startswith('uuid')]
if uu:
    hi['alternative_materials'] = {uu[0]: 'materials/brown.mhmat'}
ds = HumanService.get_default_deserialization_settings()
ds['subdiv_levels'] = 1
body = HumanService.deserialize_from_dict(hi, ds)
arm = body.parent
print('BUILT', body.name, arm.name, [o.name for o in bpy.data.objects])


# ---- the pose, by aiming bones at world directions (she faces -y; her left is +x)
def aim(bn, d):
    pb = arm.pose.bones[bn]
    pb.rotation_mode = 'QUATERNION'
    bpy.context.view_layer.update()
    Mw = (arm.matrix_world @ pb.matrix).to_3x3()
    cur = (Mw @ Vector((0, 1, 0))).normalized()
    Rw = cur.rotation_difference(Vector(d).normalized()).to_matrix()
    Rl = Mw.inverted() @ Rw @ Mw
    pb.rotation_quaternion = (pb.rotation_quaternion.to_matrix() @ Rl).to_quaternion()
    bpy.context.view_layer.update()


bpy.context.view_layer.objects.active = arm
aim('upperarm01.R', (0.10, 0.04, -1.0)); aim('upperarm02.R', (0.10, 0.04, -1.0))
aim('lowerarm01.R', (0.04, -0.12, -1.0)); aim('lowerarm02.R', (0.04, -0.12, -1.0))
aim('upperarm01.L', (0.06, -0.50, -0.86)); aim('upperarm02.L', (0.06, -0.50, -0.86))
aim('lowerarm01.L', (0.0, -0.92, -0.40)); aim('lowerarm02.L', (0.0, -0.92, -0.40))
aim('wrist.L', (0.0, -1.0, -0.25))
hb = arm.pose.bones['head']
hb.rotation_mode = 'XYZ'
hb.rotation_euler = (math.radians(4), 0, math.radians(10))    # a small turn toward the glass
bpy.context.view_layer.update()

# ---- helper meshes in the posed state (the clothes follow the body because they share its weights)
mask = [m for m in body.modifiers if m.type == 'MASK'][0]
sub = [m for m in body.modifiers if m.type == 'SUBSURF'][0]
mask.show_viewport = mask.show_render = False
sub.show_viewport = sub.show_render = False
dg = bpy.context.evaluated_depsgraph_get()
ev = body.evaluated_get(dg)
em = ev.to_mesh()
M = body.matrix_world
gidx = {g.name: g.index for g in body.vertex_groups}
me0 = body.data


def in_group(v, g, w=0.5):
    return any(x.group == gidx[g] and x.weight > w for x in me0.vertices[v].groups)


def extract(name, groups, keep=lambda c: True, w=0.5):
    """faces whose vertices all belong to one of `groups`, in world space, posed"""
    verts, faces, remap = [], [], {}
    for p in em.polygons:
        if not all(any(in_group(v, g, w) for g in groups) for v in p.vertices):
            continue
        c = M @ (sum((em.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices))
        if not keep(c):
            continue
        f = []
        for v in p.vertices:
            if v not in remap:
                remap[v] = len(verts)
                verts.append(M @ em.vertices[v].co)
            f.append(remap[v])
        faces.append(f)
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.update()
    ob = bpy.data.objects.new(name, m)
    sc.collection.objects.link(ob)
    return ob


def bone_w(n):
    pb = arm.pose.bones[n]
    return arm.matrix_world @ pb.head, arm.matrix_world @ pb.tail


WAIST = (arm.matrix_world @ arm.pose.bones['spine04'].head).z + 0.02
dress = extract('queen_dress', ['helper-tights'], keep=lambda c: c.z > WAIST - 0.12)
skirt = extract('queen_skirt', ['helper-skirt'])
hair = extract('queen_hair', ['scalp'], w=0.05)
print('PARTS', len(dress.data.polygons), len(skirt.data.polygons), len(hair.data.polygons))
ev.to_mesh_clear()
mask.show_viewport = mask.show_render = True
sub.show_viewport = sub.show_render = True

# leg-of-mutton sleeves: swell the upper-arm part of the bodice out from the arm's axis (1893: the puff is at the shoulder)
for side in 'LR':
    h, _ = bone_w('upperarm01.' + side)
    _, t2 = bone_w('upperarm02.' + side)
    ax = (t2 - h).normalized()
    L = (t2 - h).length
    for v in dress.data.vertices:
        d = v.co - h
        u = d.dot(ax)
        r = d - ax * u
        if -0.02 < u < L * 1.02 and r.length < 0.085:
            k = 1.0 + 1.4 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (u + 0.02) / (L * 0.95)))) ** 1.3)
            v.co = h + ax * u + r * k
# the skirt: a fuller 1890s bell, down to the floor, a short train behind
sk = skirt.data
zmin = min(v.co.z for v in sk.vertices)
ztop = max(v.co.z for v in sk.vertices)
cx = sum(v.co.x for v in sk.vertices) / len(sk.vertices)
cy = sum(v.co.y for v in sk.vertices) / len(sk.vertices)
for v in sk.vertices:
    f = (ztop - v.co.z) / (ztop - zmin)                     # 0 at the waist, 1 at the helper's hem
    r = Vector((v.co.x - cx, v.co.y - cy, 0))
    v.co = Vector((cx, cy, v.co.z)) + r * (1.0 + 0.45 * f ** 1.6)
    if f > 0.97:
        v.co.z = 0.012
        if v.co.y > cy:
            v.co.y += 0.10 * (v.co.y - cy) / max(1e-6, r.length)
# hair worn up: the scalp pushed out a little, and a coil at the crown-back
hh, ht = bone_w('head')
hm = hair.data
edge_use = {}
for p in hm.polygons:
    for e in p.edge_keys:
        edge_use[e] = edge_use.get(e, 0) + 1
rim = {v for e, n in edge_use.items() if n == 1 for v in e}            # the hairline: the cap thins to nothing there
rimco = [hm.vertices[v].co.copy() for v in rim]
for v in hm.vertices:
    dr = min((v.co - c).length for c in rimco)
    k = min(1.0, dr / 0.05)
    v.co += (v.co - (hh + Vector((0, 0.01, 0.05)))).normalized() * (0.002 + 0.010 * k)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, segments=16, ring_count=10, location=ht + Vector((0, 0.07, -0.03)))
bun = bpy.context.active_object
bun.name = 'queen_bun'
bun.scale = (1.0, 0.8, 0.75)


# ---- materials
def srgb(hexcol):
    h = hexcol.lstrip('#')
    col = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in col) + (1,)


def pmat(name, hexcol, rough=0.7, spec=0.3):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(hexcol)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    return m


DRESS, LACE, HAIR = ('#29242b', '#ebe4d3', '#36302c') if FLAT else ('#1c1a26', '#efe9dc', '#4a3f38')
m_dress, m_lace, m_hair = pmat('queen_dress', DRESS, 0.75), pmat('queen_lace', LACE, 0.85, 0.2), pmat('queen_hair', HAIR, 0.55, 0.4)
for ob in (dress, skirt):
    ob.data.materials.append(m_dress)
    ob.data.materials.append(m_lace)
for ob in (hair, bun):
    ob.data.materials.append(m_hair)
wl, wr = bone_w('wrist.L')[0], bone_w('wrist.R')[0]
nk = bone_w('neck02')[0]
for p in dress.data.polygons:                              # white cuffs and a high lace collar
    c = sum((dress.data.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices)
    if (c - wl).length < 0.075 or (c - wr).length < 0.075 or (c.z > nk.z - 0.01 and (c - nk).length < 0.11):
        p.material_index = 1
for ob in (dress, skirt, hair, bun):
    for p in ob.data.polygons:
        p.use_smooth = True
    if ob is not bun:
        md = ob.modifiers.new('solid', 'SOLIDIFY')
        md.thickness, md.offset = 0.012, 1.0
    s = ob.modifiers.new('sub', 'SUBSURF')
    s.levels = s.render_levels = 1

# ---- bake the pose into the meshes, then plain principled materials (the previews and the GLB share them)
sub.levels = 1
parts = [body] + [o for o in bpy.data.objects if o.type == 'MESH' and o.parent in (body, arm) and o is not body] + [dress, skirt, hair, bun]
for ob in bpy.data.objects:
    ob.select_set(False)
for ob in parts:
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    for s in ob.modifiers:
        if s.type == 'SUBSURF':
            s.levels = 1
    bpy.ops.object.convert(target='MESH')
    ob.select_set(False)
SKIN_TINT = (0.55, 0.36, 0.25, 1)
if FLAT:
    for ob in list(parts):
        if 'eyebrow' in ob.name.lower() or 'eyelash' in ob.name.lower():
            parts.remove(ob)
            bpy.data.objects.remove(ob, do_unlink=True)
    for ob in parts:
        for p in ob.data.polygons:
            p.use_smooth = ob is not body and ob.name not in ('queen_hair', 'queen_bun')
                           # the pack's skin is light; she was a brown-skinned Hawaiian woman
for ob in parts:
    for slot in ob.material_slots:
        m = slot.material
        if not m or not m.use_nodes or m.name.startswith('queen_'):
            continue
        imgs = [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]
        nm = bpy.data.materials.new('q_' + m.name)
        nm.use_nodes = True
        b = nm.node_tree.nodes['Principled BSDF']
        b.inputs['Roughness'].default_value = 0.55
        b.inputs['Specular IOR Level'].default_value = 0.35
        if FLAT and ob is body:
            b.inputs['Base Color'].default_value = srgb('#8a6143')
            b.inputs['Roughness'].default_value = 0.8
        elif imgs:
            t = nm.node_tree.nodes.new('ShaderNodeTexImage')
            t.image = imgs[0]
            lname = ob.name.lower()
            if ob is body:
                mix = nm.node_tree.nodes.new('ShaderNodeMix')
                mix.data_type, mix.blend_type = 'RGBA', 'MULTIPLY'
                mix.inputs['Factor'].default_value = 1.0
                nm.node_tree.links.new(t.outputs['Color'], mix.inputs[6])
                mix.inputs[7].default_value = SKIN_TINT
                nm.node_tree.links.new(mix.outputs[2], b.inputs['Base Color'])
            else:
                nm.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
            if 'eyebrow' in lname or 'eyelash' in lname:
                nm.node_tree.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
                nm.blend_method = 'BLEND'
                nm.use_backface_culling = False
        else:
            b.inputs['Base Color'].default_value = m.diffuse_color
        slot.material = nm
for ob in parts:
    if ob.parent is not None:
        mw = ob.matrix_world.copy()
        ob.parent = None
        ob.matrix_world = mw

# ---- quick looks: a face close-up, the figure from behind three-quarter, and from the front
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 900, 1100
w = sc.world or bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.35, 0.38, 0.36, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
sun = bpy.data.lights.new('sun', 'SUN')
sun.energy, sun.angle = 3.0, math.radians(3)
so = bpy.data.objects.new('sun', sun)
sc.collection.objects.link(so)
so.rotation_euler = (math.radians(55), math.radians(10), math.radians(-35))
fill = bpy.data.lights.new('fill', 'AREA')
fill.energy, fill.size = 120, 2.0
fo = bpy.data.objects.new('fill', fill)
sc.collection.objects.link(fo)
fo.location = (1.6, -1.6, 1.9)
fo.rotation_euler = (math.radians(65), 0, math.radians(45))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam


def look(pos, at):
    cam.location = pos
    cam.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()


face_z = (hh.z + ht.z) / 2 + 0.01
for nm, pos, at, lens in (('face', (0.30, -1.0, face_z + 0.04), (0, -0.05, face_z), 85),
                          ('back34', (1.6, 2.6, 1.45), (0, 0, 1.0), 50),
                          ('front', (0.9, -3.2, 1.3), (0, 0, 0.95), 50)):
    cam.data.lens = lens
    look(pos, at)
    sc.render.filepath = os.path.join(OUT, nm + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', nm, flush=True)

# ---- the static GLB for the 4.1 kit
for ob in bpy.data.objects:
    ob.select_set(ob in parts)
glb = os.path.join(OUT, 'queen.glb')
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                          export_materials='EXPORT', export_image_format='AUTO', export_animations=False, export_skins=False)
print('GLB', glb, os.path.getsize(glb))
