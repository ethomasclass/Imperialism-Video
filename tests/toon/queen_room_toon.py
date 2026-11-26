# A fresh start on the look: the Queen's room as a cel-shaded 2.5D scene. Built from nothing (no kit code), rendered
# in Blender 5.3 EEVEE: flat colours in two or three tones, ink outlines, the world outside the window as layered
# flat cut-outs. The figure is the rigged game-style Queen (tests/blender_church/assets/queen/queen_window.glb).
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python queen_room_toon.py -- <out_dir> [scale%]
import bpy, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
SCALE = int(argv[1]) if len(argv) > 1 else 67
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for m in list(bpy.data.materials):
    bpy.data.materials.remove(m)

# ---------------------------------------------------------------- the cel shader: base colour in three tones, an ink line
INK = (0.09, 0.07, 0.06)
TONES = ((0.00, 0.50), (0.16, 0.72), (0.55, 1.00))            # (lighting threshold, brightness): shadow, half-tone, lit


def srgb(hexcol):
    h = hexcol.lstrip('#')
    col = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in col) + (1,)


def toon(name, hexcol, tones=TONES, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    diff = nt.nodes.new('ShaderNodeBsdfDiffuse')             # white: what comes out is the light alone
    diff.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    nt.links.new(diff.outputs['BSDF'], s2r.inputs['Shader'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    while len(els) < len(tones):
        els.new(0.5)
    for e, (pos, v) in zip(els, tones):
        e.position, e.color = pos, (v, v, v, 1)
    nt.links.new(s2r.outputs['Color'], ramp.inputs['Fac'])
    base = nt.nodes.new('ShaderNodeRGB')
    base.outputs[0].default_value = srgb(hexcol)
    mul = nt.nodes.new('ShaderNodeMixRGB')
    mul.blend_type, mul.inputs['Fac'].default_value = 'MULTIPLY', 1.0
    nt.links.new(base.outputs[0], mul.inputs['Color1'])
    nt.links.new(ramp.outputs['Color'], mul.inputs['Color2'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 1.0
    if emit:
        mul2 = nt.nodes.new('ShaderNodeMixRGB')
        mul2.blend_type, mul2.inputs['Fac'].default_value = 'MIX', emit
        nt.links.new(mul.outputs['Color'], mul2.inputs['Color1'])
        nt.links.new(base.outputs[0], mul2.inputs['Color2'])
        nt.links.new(mul2.outputs['Color'], em.inputs['Color'])
    else:
        nt.links.new(mul.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    return m


def flat(name, hexcol):
    """unlit: the painted backdrop layers"""
    return toon(name, hexcol, emit=1.0)


# ---------------------------------------------------------------- builders
def box(name, x0, y0, z0, x1, y1, z1, mat):
    bpy.ops.mesh.primitive_cube_add(location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    ob.data.materials.append(mat)
    return ob


def poly(name, pts, mat, z=0.0, axis='z'):
    """a flat polygon from 2D points: in the xz plane facing -y when axis='y' (a cut-out), or flat on the floor"""
    verts = [(p[0], z, p[1]) if axis == 'y' else (p[0], p[1], z) for p in pts]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [list(range(len(verts)))])
    me.update()
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def cyl(name, p0, p1, r, mat, n=8):
    d = Vector(p1) - Vector(p0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=d.length, location=(Vector(p0) + d / 2))
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    ob.data.materials.append(mat)
    return ob


# ---------------------------------------------------------------- the room (x across, y into the room, z up; window wall at y=0)
W, D, H = 6.2, 6.4, 3.3
WX, WW = 3.6, 1.7                                           # window centre and width
M_WALL, M_WAIN, M_FLOOR, M_TRIM = toon('wall', '#e9e0c8'), toon('wainscot', '#5a3d28'), toon('floor', '#6b4b31'), toon('trim', '#f1ebdb')
M_CURT, M_RUG, M_IRON, M_LINEN = toon('curtain', '#26312b'), toon('rug', '#7c7360'), toon('iron', '#1f2024'), toon('linen', '#eeece3')
M_WOOD = toon('wood', '#7a5436')
box('floor', 0, 0, -0.05, W, D, 0, M_FLOOR)
for k in range(14):                                          # plank lines: thin dark strips, the ink picks up their edges
    box(f'plank{k}', 0, 0.45 * k, 0.0, W, 0.45 * k + 0.012, 0.004, M_WAIN)
box('ceiling', 0, 0, H, W, D, H + 0.1, M_TRIM)
box('wall_back', 0, D, 0, W, D + 0.1, H, M_WALL)
box('wall_left', -0.1, 0, 0, 0, D, H, M_WALL)
box('wall_right', W, 0, 0, W + 0.1, D, H, M_WALL)
# the window wall, with the opening left in it
box('wall_win_l', 0, -0.1, 0, WX - WW / 2, 0, H, M_WALL)
box('wall_win_r', WX + WW / 2, -0.1, 0, W, 0, H, M_WALL)
box('wall_win_top', WX - WW / 2, -0.1, 3.0, WX + WW / 2, 0, H, M_WALL)
box('wall_win_bot', WX - WW / 2, -0.1, 0, WX + WW / 2, 0, 0.85, M_WALL)
box('sill', WX - WW / 2 - 0.12, -0.18, 0.80, WX + WW / 2 + 0.12, 0.22, 0.90, M_WOOD)
for sx in (-1, 1):                                           # frame, mullion, transom, glazing bars
    box(f'jamb{sx}', WX + sx * WW / 2 - 0.05, -0.08, 0.85, WX + sx * WW / 2 + 0.05, 0.02, 3.0, M_TRIM)
box('mullion', WX - 0.03, -0.06, 0.85, WX + 0.03, 0.0, 3.0, M_TRIM)
for zb in (1.55, 2.25):
    box(f'bar{zb}', WX - WW / 2, -0.06, zb - 0.025, WX + WW / 2, 0.0, zb + 0.025, M_TRIM)
box('head', WX - WW / 2 - 0.12, -0.1, 3.0, WX + WW / 2 + 0.12, 0.05, 3.1, M_TRIM)
# wainscot and dado rail on the three visible walls
for nm, (x0, y0, x1, y1) in {'wain_back': (0, D - 0.04, W, D), 'wain_right': (W - 0.04, 0, W, D), 'wain_win_l': (0, 0, WX - WW / 2 - 0.12, 0.04),
                             'wain_win_r': (WX + WW / 2 + 0.12, 0, W, 0.04)}.items():
    box(nm, x0, y0, 0, x1, y1, 0.95, M_WAIN)
    box(nm + '_rail', x0 - 0.01, y0 - 0.01, 0.95, x1 + 0.01, y1 + 0.01, 1.0, M_WOOD)
# curtains: two heavy panels either side of the window, pleated with a few vertical strips
for sx in (-1, 1):
    cx = WX + sx * (WW / 2 + 0.35)
    for k in range(4):
        box(f'curt{sx}{k}', cx - 0.3 + 0.15 * k, 0.05 + 0.04 * (k % 2), 0.05, cx - 0.3 + 0.15 * k + 0.16, 0.2 + 0.04 * (k % 2), 3.15, M_CURT)
box('rod', WX - WW / 2 - 0.8, 0.12, 3.15, WX + WW / 2 + 0.8, 0.16, 3.19, M_IRON)
# rug, bed, table
box('rug', 1.2, 1.4, 0.0, W - 1.4, D - 1.5, 0.015, M_RUG)
BX, BY = 2.4, 3.0                                           # the bed on the left wall, so the sun patch has the floor to itself
box('mattress', BX - 2.0, BY - 0.5, 0.45, BX, BY + 0.5, 0.70, M_LINEN)
box('pillow', BX - 1.9, BY - 0.3, 0.70, BX - 1.4, BY + 0.3, 0.82, M_LINEN)
for ex, hh in ((BX - 2.0, 1.25), (BX, 1.0)):
    for ey in (BY - 0.5, BY + 0.5):
        cyl(f'post{ex}{ey}', (ex, ey, 0), (ex, ey, hh), 0.025, M_IRON)
    box(f'rail{ex}', ex - 0.02, BY - 0.5, hh - 0.05, ex + 0.02, BY + 0.5, hh, M_IRON)
    for k in range(7):
        cyl(f'spindle{ex}{k}', (ex, BY - 0.42 + k * 0.14, 0.72), (ex, BY - 0.42 + k * 0.14, hh - 0.05), 0.008, M_IRON)
box('table', W - 1.5, D - 1.3, 0.72, W - 0.6, D - 0.5, 0.76, M_WOOD)
for tx in (W - 1.45, W - 0.65):
    for ty in (D - 1.25, D - 0.55):
        box(f'leg{tx}{ty}', tx - 0.03, ty - 0.03, 0, tx + 0.03, ty + 0.03, 0.72, M_WOOD)
box('basin', W - 1.25, D - 1.1, 0.76, W - 0.85, D - 0.7, 0.88, M_LINEN)

# ---------------------------------------------------------------- outside: layered flat cut-outs (the 2.5D part)
M_SKY, M_SEA, M_HILL, M_PALM, M_TRUNK, M_RAIL = flat('sky', '#cfe3e6'), flat('sea', '#8fb9b4'), flat('hill', '#9fb193'), toon('palm', '#587a3e'), toon('trunk', '#7b5b3b'), toon('rail', '#ebe6d6')
for bd in (poly('sky', [(-30, -2), (40, -2), (40, 25), (-30, 25)], M_SKY, z=-26, axis='y'),
           poly('hills', [(-30, 2.0), (-12, 3.2), (-4, 5.6), (4, 3.4), (12, 4.8), (22, 3.0), (40, 2.4), (40, -2), (-30, -2)], M_HILL, z=-22, axis='y'),
           poly('sea', [(-30, -2), (40, -2), (40, 2.2), (-30, 2.2)], M_SEA, z=-20, axis='y')):
    bd.visible_shadow = False                                # painted backdrops cast no shadow (they'd black out the room)
# the veranda rail just outside, then a palm cut-out beyond it
box('vfloor', WX - 4, -3.0, -0.3, WX + 4, -0.2, -0.25, M_RAIL)
box('vrail', WX - 4, -2.6, 0.95, WX + 4, -2.5, 1.02, M_RAIL)
for k in range(22):
    box(f'baluster{k}', WX - 4 + 0.37 * k, -2.57, -0.25, WX - 4 + 0.37 * k + 0.05, -2.53, 0.95, M_RAIL)
cyl('palm_trunk', (WX - 1.4, -7.0, -2.5), (WX - 0.9, -7.0, 4.6), 0.12, M_TRUNK, n=6)
for k in range(7):                                           # fronds: flat leaves fanned from the crown
    a = math.radians(-20 + 40 * k / 6 + 180 * (k % 2))
    L = 2.4
    tip = (WX - 0.9 + math.cos(a) * L, 4.6 - 0.2 + math.sin(a) * L * 0.6 - 0.8 * (k % 2))
    poly(f'frond{k}', [(WX - 0.9, 4.6), (WX - 0.9 + math.cos(a + 0.25) * L * 0.5, 4.6 + math.sin(a + 0.25) * L * 0.5 * 0.6 - 0.4 * (k % 2)),
                       tip, (WX - 0.9 + math.cos(a - 0.25) * L * 0.5, 4.6 + math.sin(a - 0.25) * L * 0.5 * 0.6 - 0.4 * (k % 2))], M_PALM, z=-7.0, axis='y')

# ---------------------------------------------------------------- the figure: the game-style Queen, re-skinned in cel
GLB = os.path.join(HERE, '..', 'blender_church', 'assets', 'queen', 'queen_window.glb')
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLB)
figure = [o for o in bpy.data.objects if o not in before]
root = bpy.data.objects.new('queen_root', None)
sc.collection.objects.link(root)
root.location = (WX - 0.1, 0.78, 0.0)
for o in figure:
    if o.parent is None or o.parent not in figure:
        o.parent = root
    if o.type == 'MESH':
        for slot in o.material_slots:
            m = slot.material
            b = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
            col = tuple(b.inputs['Base Color'].default_value)[:3] if b else (0.5, 0.5, 0.5)
            hexcol = '#%02x%02x%02x' % tuple(int(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)) for c in col)
            slot.material = toon('fig_' + (m.name if m else 'x'), hexcol)

# ---------------------------------------------------------------- light, ink, camera
sun = bpy.data.lights.new('sun', 'SUN')
sun.energy, sun.angle = 5.0, math.radians(1.0)
sun.use_shadow = True
sun.color = (1.0, 0.96, 0.88)
so = bpy.data.objects.new('sun', sun)
sc.collection.objects.link(so)
so.rotation_euler = Vector((0.35, 0.80, -0.50)).to_track_quat('-Z', 'Y').to_euler()   # low sun in through the window: a long patch across the floor, her back lit
sky = bpy.data.lights.new('skylight', 'AREA')              # the window as a soft light source: the half-tone on whatever faces it
sky.energy, sky.size, sky.color = 320, 0.4, (0.80, 0.90, 1.0)    # small: hard-edged shadows, so the tones stay flat (no penumbra gradient)
sky.shape = 'SQUARE'
sko = bpy.data.objects.new('skylight', sky)
sc.collection.objects.link(sko)
sko.location = (WX, -0.9, 2.0)
sko.rotation_euler = Vector((0.0, 1.0, -0.25)).to_track_quat('-Z', 'Y').to_euler()
w = sc.world or bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.62, 0.66, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.18

sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 16
sc.eevee.use_shadow_jitter_viewport = False
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'
sc.render.line_thickness = 1.0
fs = bpy.context.view_layer.freestyle_settings
fs.crease_angle = math.radians(118)
fs.use_culling = True
ls = fs.linesets.new('ink')
ls.select_silhouette, ls.select_border, ls.select_crease, ls.select_material_boundary = True, True, True, True
ls.select_contour = True
lst = ls.linestyle
lst.color = INK
lst.thickness = 2.2 * SCALE / 100 + 0.6
lst.use_chaining = True

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 32
cam.location = (W - 0.6, D - 0.6, 1.65)
cam.rotation_euler = (Vector((1.7, 0.5, 1.45)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = SCALE
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.render.filepath = os.path.join(OUT, 'room_A.png')
bpy.ops.render.render(write_still=True)
print('RENDERED room_A', flush=True)
# a second angle: from the window side, her in three-quarter, the room behind
cam.location = (WX - 2.4, 2.6, 1.5)
cam.rotation_euler = (Vector((WX, 0.9, 1.3)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 40
sc.render.filepath = os.path.join(OUT, 'room_B.png')
bpy.ops.render.render(write_still=True)
print('RENDERED room_B', flush=True)
