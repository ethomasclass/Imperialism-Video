# Walk-around test for one card set (ep3/tools/sprite_tester.py runs it; sprite tester notes in ep3/tools/NOTES_sprites.md).
# A people-kit stand-in root tagged with the costume walks a slow full circle in front of a fixed camera, through the
# real render/cards_hook.py (facing v2 picker: kit by bearing, mirror, step-bob fallback), so every walk bearing 0-360
# is exercised. Each frame is rendered small with a label (bearing, cell, M = mirrored, +bob = no kit near enough:
# the turn-table still with a step bob) and logged to <out>/<costume>_walkaround.txt.
#   set CARDS=1
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep3/tools/sprite_walkaround.py -- <frames_dir> <costume> [seconds] [turn_seconds]
# Facing v3 (Dec 1): before the walk the figure first STANDS at the centre and turns a full circle in turn_seconds
# (default 8; 0 = skip), so every stand direction shows (16 for a v3 set, 8 for v2) with the hook's hysteresis and,
# for v3 / 'xfade' sets, the cross-fade between drawings. Logged to <out>/<costume>_standturn.txt
# (frame, signed bearing a: 0 faces the lens, -90 faces image-right; cell; mirror; cross-fade weight of the new drawing).
import bpy, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, COS = os.path.abspath(argv[0]), argv[1]
SECS = float(argv[2]) if len(argv) > 2 else 14.0
TURN_SECS = float(argv[3]) if len(argv) > 3 else 8.0
W, H, FPS, R = 480, 320, 24, 2.2
G = type(bpy.ops).__getattr__.__globals__ if type(bpy.ops).__name__ == '_Ops' else None
assert G and os.environ.get('CARDS'), 'run with CARDS=1 after render/cards_hook.py'
assert G['_sprite_set'](COS), f'no sprite set for costume {COS}'
os.makedirs(OUT, exist_ok=True)

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE' if bpy.app.version < (4, 2, 0) else 'BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples = 4
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.fps = FPS
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'
if sc.world is None:
    sc.world = bpy.data.worlds.new('w')
sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.6, 0.68, 1)
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8


def emit_mat(name, rgb, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*rgb, 1)
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m


def mesh(name, verts, faces, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


mesh('ground', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], emit_mat('g', (0.42, 0.40, 0.36), 0.9))
# the circle drawn on the ground, and a tick at the point nearest the lens (bearing reference)
ring = []
for i in range(96):
    t = 2 * math.pi * i / 96
    for rr in (R - 0.02, R + 0.02):
        ring.append((rr * math.cos(t), rr * math.sin(t), 0.005))
mesh('ring', ring, [(2 * i, 2 * i + 1, (2 * i + 3) % 192, (2 * i + 2) % 192) for i in range(96)], emit_mat('ring_m', (0.85, 0.8, 0.7), 1.0))
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
sc.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cam.data.lens = 50
cam.location = (0, -9.0, 3.2)
cam.rotation_euler = (math.radians(75), 0, 0)
sc.collection.objects.link(cam)
sc.camera = cam
txt = bpy.data.curves.new('label', 'FONT')
txt.size = 0.03
lab = bpy.data.objects.new('label', txt)
sc.collection.objects.link(lab)
lab.data.materials.append(emit_mat('label_m', (1, 1, 1), 1.0))
lab.parent = cam
lab.location = (-0.24, 0.13, -1.0)

r = bpy.data.objects.new('wa_' + COS, None)
sc.collection.objects.link(r)
r['figure'] = COS
s = G['K_KIT']
r.scale = (s, s, s)
stub = mesh('stub', [(0, 0, 0), (0.01, 0, 0), (0, 0.01, 0)], [(0, 1, 2)], emit_mat('stub_m', (0, 0, 0)))
stub.parent = r

N = int(SECS * FPS)


def place(f):
    """counter-clockwise seen from above, starting at the point nearest the lens (heading image-right)"""
    t = 2 * math.pi * f / N - math.pi / 2
    p = Vector((R * math.cos(t), R * math.sin(t), 0))
    d = Vector((-math.sin(t), math.cos(t), 0))
    r.location = p
    r.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)    # local -y faces the way he walks
    return p, d


# warm-up render: the hook converts the root to a card on its first render call (and starts its frame handler)
place(-8)
sc.frame_set(1)
sc.render.filepath = os.path.join(OUT, '_warmup.png')
sc.render.resolution_percentage = 10
bpy.ops.render.render(write_still=False)
sc.render.resolution_percentage = 100
c = next(c for c in G['_state']['cards'] if c['root'] is r)


def bearing(p, d):
    """the hook's walk bearing: 0 straight at the lens, 90 across, 180 away; sign + = heading image-right"""
    cc = (cam.matrix_world.translation - p).to_2d().normalized()
    xa = Vector((-cc.y, cc.x))
    lat, toward = d.to_2d().dot(xa), d.to_2d().dot(cc)
    return math.degrees(math.atan2(abs(lat), toward)), (-1 if lat < 0 else 1)   # -1: heading image-left (the hook mirrors)


# 1. stand and turn a full circle at the centre (counter-clockwise seen from above: the figure turns to image-right first)
NT = int(TURN_SECS * FPS)
tlog = open(os.path.join(os.path.dirname(OUT), f'{COS}_standturn.txt'), 'w', encoding='utf-8')
tlog.write('frame a cell mirror xfade\n')
r.location = (0, 0, 0)
for f in range(NT):
    ang = 360.0 * f / NT
    r.rotation_euler = (0, 0, math.radians(ang))
    fr = 2000 + f                                   # (a frame range of its own: no walk history)
    sc.frame_set(fr)
    G['_update'](fr)
    sc.render.filepath = os.path.join(OUT, f't{f:04d}.png')
    img = c['card'].data.materials[0].node_tree.nodes['sprite'].image
    cell = os.path.splitext(os.path.basename(img.filepath))[0] if img and img.filepath else '?'
    mir = c['card'].scale[0] < 0
    fwd = r.matrix_world.to_3x3() @ Vector((0, -1, 0))
    cc = (cam.matrix_world.translation - r.location).to_2d().normalized()
    a = math.degrees(math.atan2(fwd.x * cc.y - fwd.y * cc.x, fwd.to_2d().dot(cc)))
    lab.data.body = f'{COS}  STAND turn  a {a:6.1f}\n{cell}{" M" if mir else ""}'
    bpy.ops.render.render(write_still=True)                 # (the hook's _tick runs here: pick + cross-fade)
    nd = c['card'].data.materials[0].node_tree.nodes
    xw = nd['xf_fac'].outputs[0].default_value if 'xf_fac' in nd else 1.0
    tlog.write(f'{f} {a:.1f} {cell} {int(mir)} {xw:.2f}\n')
tlog.close()
r.location = (0, 0, 0)

log = open(os.path.join(os.path.dirname(OUT), f'{COS}_walkaround.txt'), 'w', encoding='utf-8')
log.write('frame bearing side cell mirror kit fallback\n')
# a run-up of 8 frames so the hook sees him walking from the first logged frame
for f in range(-8, 0):
    place(f)
    sc.frame_set(f + 10)
for f in range(N + 1):
    p, d = place(f)
    sc.frame_set(f + 10)
    G['_update'](f + 10)
    img = c['card'].data.materials[0].node_tree.nodes['sprite'].image
    cell = os.path.splitext(os.path.basename(img.filepath))[0] if img and img.filepath else '?'
    mir = c['card'].scale[0] < 0
    fb = c.get('wkit') is None
    b, side = bearing(p, d)
    kit = {0.0: 'toward', 45.0: 'walk 3/4', 90.0: 'side', 135.0: 'away 3/4', 180.0: 'away'}.get(c.get('wkit'), 'NONE')
    lab.data.body = (f'{COS}  bearing {b:5.1f} {"R" if side > 0 else "L"}\n'
                     f'{cell}{" M" if mir else ""}  kit {kit}{"  FALLBACK still+bob" if fb else ""}')
    log.write(f'{f} {b:.1f} {"R" if side > 0 else "L"} {cell} {int(mir)} {kit} {int(fb)}\n')
    sc.render.filepath = os.path.join(OUT, f'{f:04d}.png')
    bpy.ops.render.render(write_still=True)
log.close()
print('WALKAROUND done', COS, NT, '+', N + 1, 'frames', flush=True)
