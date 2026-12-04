# Facing v3 engine test in Blender (Dec 1): the synthetic c_v3test card (ep3/tools/v3test_set.py) through the real
# render/cards_hook.py, 50 % of 1920x1080, 24 fps, EEVEE.
#   orbit/  the figure stands still facing -Y while the camera orbits 360 degrees in 4 s (96 frames): every stand
#           bearing passes (16 directions), each change cross-fades over 3 frames
#   walk/   the figure walks a circle (r 1.6 m, 8 s) in front of a fixed camera: the walk kits by bearing
# A small corner label gives the frame, the drawing, M = mirrored, and the cross-fade weight of the new drawing;
# per-frame log <out>/<part>.txt.
#   set CARDS=1
#   blender -b --factory-startup --python render/utf8.py --python render/cards_hook.py --python ep3/tools/v3test_scene.py -- <out_dir> [orbit,walk]
import bpy, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(argv[0])
PARTS = (argv[1] if len(argv) > 1 else 'orbit,walk').split(',')
G = type(bpy.ops).__getattr__.__globals__ if type(bpy.ops).__name__ == '_Ops' else None
assert G and os.environ.get('CARDS'), 'run with CARDS=1 after render/cards_hook.py'

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 16
sc.eevee.use_soft_shadows = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 50
sc.render.fps = 24
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'
if sc.world is None:
    sc.world = bpy.data.worlds.new('w')
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.62, 0.70, 0.80, 1)
bg.inputs['Strength'].default_value = 0.9


def mat(name, rgb, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = 0.95
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1)
        b.inputs['Emission Strength'].default_value = emit
    return m


def mesh(name, verts, faces, m):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(m)
    return ob


mesh('ground', [(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [(0, 1, 2, 3)], mat('ground_m', (0.55, 0.47, 0.36)))
# a few low blocks so the orbit reads as the camera moving, not the figure turning
for k in range(8):
    a = 2 * math.pi * k / 8
    x, y, s = 4.5 * math.cos(a), 4.5 * math.sin(a), 0.35
    mesh(f'post{k}', [(x - s, y - s, 0), (x + s, y - s, 0), (x + s, y + s, 0), (x - s, y + s, 0),
                      (x - s, y - s, 1.0), (x + s, y - s, 1.0), (x + s, y + s, 1.0), (x - s, y + s, 1.0)],
         [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
         mat(f'post_m{k}', (0.75, 0.42 + 0.05 * k, 0.30)))
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3.5
sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(45), 0, math.radians(35))
sc.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cam.data.lens = 40
sc.collection.objects.link(cam)
sc.camera = cam
tgt = bpy.data.objects.new('tgt', None)
sc.collection.objects.link(tgt)
tgt.location = (0, 0, 0.9)
tc = cam.constraints.new('TRACK_TO')
tc.target, tc.track_axis, tc.up_axis = tgt, 'TRACK_NEGATIVE_Z', 'UP_Y'
txt = bpy.data.curves.new('label', 'FONT')
txt.size = 0.022
lab = bpy.data.objects.new('label', txt)
sc.collection.objects.link(lab)
lab.data.materials.append(mat('label_m', (1, 1, 1), emit=1.0))
lab.parent = cam
lab.location = (-0.42, 0.21, -1.0)

r = bpy.data.objects.new('v3_fig', None)
sc.collection.objects.link(r)
r['figure'] = 'v3test'
s = G['K_KIT']
r.scale = (s, s, s)
stub = mesh('stub', [(0, 0, 0), (0.01, 0, 0), (0, 0.01, 0)], [(0, 1, 2)], mat('stub_m', (0, 0, 0)))
stub.parent = r

# warm-up: the hook converts on its first render call
cam.location = (0, -6, 1.8)
sc.frame_set(1)
sc.render.filepath = os.path.join(OUT, '_warmup.png')
sc.render.resolution_percentage = 5
bpy.ops.render.render(write_still=False)
sc.render.resolution_percentage = 50
c = next(c for c in G['_state']['cards'] if c['root'] is r)


def shoot(part, f, fr, log):
    sc.frame_set(fr)
    G['_tick'](fr)
    nd = c['card'].data.materials[0].node_tree.nodes
    img = nd['sprite'].image
    cell = os.path.splitext(os.path.basename(img.filepath))[0] if img and img.filepath else '?'
    mir = c['card'].scale[0] < 0
    xw = nd['xf_fac'].outputs[0].default_value if 'xf_fac' in nd else 1.0
    prev = os.path.splitext(os.path.basename(nd['sprite_prev'].image.filepath))[0] if xw < 0.999 else ''
    lab.data.body = f'{part} f{f:03d}  {cell}{" M" if mir else ""}' + (f'  fade {xw:.2f} from {prev}' if prev else '')
    log.write(f'{f} {cell} {int(mir)} {xw:.2f} {prev}\n')
    sc.render.filepath = os.path.join(OUT, part, f'{f:04d}.png')
    bpy.ops.render.render(write_still=True)


if 'orbit' in PARTS:
    os.makedirs(os.path.join(OUT, 'orbit'), exist_ok=True)
    log = open(os.path.join(OUT, 'orbit.txt'), 'w', encoding='utf-8')
    log.write('frame cell mirror xfade from\n')
    r.location = (0, 0, 0)
    r.rotation_euler = (0, 0, 0)                     # facing -Y
    for f in range(96):
        t = 2 * math.pi * f / 96
        cam.location = (6.0 * math.sin(t), -6.0 * math.cos(t), 1.8)
        shoot('orbit', f, 100 + f, log)
    log.close()

if 'walk' in PARTS:
    os.makedirs(os.path.join(OUT, 'walk'), exist_ok=True)
    log = open(os.path.join(OUT, 'walk.txt'), 'w', encoding='utf-8')
    log.write('frame cell mirror xfade from\n')
    cam.location = (0, -7.0, 2.0)
    N, R = 192, 1.6

    def place(f):
        a = 2 * math.pi * f / N - math.pi / 2
        r.location = (R * math.cos(a), R * math.sin(a), 0)
        r.rotation_euler = (0, 0, a + math.pi)       # local -y along the way he walks (counter-clockwise)
    for f in range(-8, 0):                           # run-up: the hook sees him walking from the first frame
        place(f)
        sc.frame_set(1000 + f)
        G['_tick'](1000 + f)
    for f in range(N):
        place(f)
        shoot('walk', f, 1000 + f, log)
    log.close()
print('V3TEST_SCENE done', PARTS, flush=True)
