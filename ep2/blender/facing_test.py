# Facing test for the Ep 2 sprite cards (facing audit, Nov 28; NOTES_facings.md).
# Every Ep 2 card character stands facing 8 ways round the lens, then walks 8 ways round it, through the real
# render/cards_hook.py (so the pick of drawing, the mirror and the walk kit are exactly what the sets get), and each
# character's tiles are put together into one labelled contact sheet:
#   row 1  STAND, facing   toward / toward-right / right / away-right / away / away-left / left / toward-left
#   rows 2-3  WALK, heading the same 8 ways (two moments of each walk, a drawing apart)
# Every tile has a red ground arrow for the way the figure faces or walks, and a label with the hook's pick
# (cell, M = mirrored, "+bob" = no walk kit for that bearing, a still drawing with a step bob).
#   set CARDS=1
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/facing_test.py -- <out_dir> [costume ...]
# Default costumes: one per Ep 2 sprite set that walks or turns. Output: <out_dir>/<costume>.png (+ a picks log).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else 'tests/ep2_preview/facing_test')
COSTUMES = argv[1:] or ['garcia', 'mambi', 'mambi2', 'us_infantry98', 'spanish', 'roosevelt', 'rider', 'buffalo',
                        'farm_w', 'farm_m', 'child', 'garcia1874', 'newsboy', 'pressman', 'proctor',
                        'ph_man', 'ph_woman', 'ph_child']
TW, TH_ = 200, 300                                # tile size
FPS, SPEED = 24, 1.3
G = type(bpy.ops).__getattr__.__globals__ if type(bpy.ops).__name__ == '_Ops' else None
assert G and os.environ.get('CARDS'), 'run with CARDS=1 after render/cards_hook.py'
os.makedirs(os.path.join(OUT, '_tiles'), exist_ok=True)

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE' if bpy.app.version < (4, 2, 0) else 'BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples = 4
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = TW, TH_, 100
sc.render.film_transparent = False
sc.render.fps = FPS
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


ground = mesh('ground', [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)],
              emit_mat('ground_m', (0.42, 0.40, 0.36), 0.9))
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
sc.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cam.data.lens = 85
cam.location = (0, -7.5, 2.0)
cam.rotation_euler = (math.radians(82), 0, 0)
sc.collection.objects.link(cam)
sc.camera = cam
# the arrow on the ground: a bar and a head, pointing local +y; turned to the test direction
arrow = mesh('arrow', [(-0.04, -0.5, 0.01), (0.04, -0.5, 0.01), (0.04, 0.35, 0.01), (-0.04, 0.35, 0.01),
                       (-0.16, 0.35, 0.01), (0.16, 0.35, 0.01), (0, 0.65, 0.01)], [(0, 1, 2, 3), (4, 5, 6)],
             emit_mat('arrow_m', (0.9, 0.08, 0.05), 2.0))
arrow.location = (0, 0, 0)
# label: a text object just in front of the lens, bottom of frame
txt = bpy.data.curves.new('label', 'FONT')
txt.size = 0.024
txt.align_x = 'CENTER'
lab = bpy.data.objects.new('label', txt)
sc.collection.objects.link(lab)
lab.data.materials.append(emit_mat('label_m', (1, 1, 1), 1.0))
lab.parent = cam
lab.location = (0, -0.165, -1.0)

# one fake people-kit root per costume: the hook swaps anything tagged 'figure' for a card. A tiny child mesh makes it
# count as visible when the hook converts it; the root's scale gives a 1.7 m figure.
roots = {}
for cos in COSTUMES:
    if not G['_sprite_set'](cos):
        print('FACING_TEST: no sprite set for', cos)
        continue
    r = bpy.data.objects.new('ft_' + cos, None)
    sc.collection.objects.link(r)
    r['figure'] = cos
    s = G['K_KIT']
    r.scale = (s, s, s)
    stub = mesh('ft_stub_' + cos, [(0, 0, 0), (0.01, 0, 0), (0, 0.01, 0)], [(0, 1, 2)], emit_mat('stub', (0, 0, 0)))
    stub.parent = r
    roots[cos] = r
for r in roots.values():
    r.hide_render = False

# the hook converts on its first render call
sc.render.filepath = os.path.join(OUT, '_tiles', '_warmup.png')
sc.render.resolution_percentage = 10
bpy.ops.render.render(write_still=False)
sc.render.resolution_percentage = 100

DIRS = [(0, 'toward'), (45, 'toward-R'), (90, 'right'), (135, 'away-R'), (180, 'away'), (225, 'away-L'),
        (270, 'left'), (315, 'toward-L')]


def dvec(theta):
    """theta measured from 'straight at the lens' round to image-right (the camera looks along +y, right is +x)"""
    t = math.radians(theta)
    return Vector((math.sin(t), -math.cos(t), 0))


def card_of(cos):
    return next(c for c in G['_state']['cards'] if c['root'] is roots[cos])


def pick(c):
    img = c['card'].data.materials[0].node_tree.nodes['sprite'].image
    nm = os.path.splitext(os.path.basename(img.filepath))[0] if img and img.filepath else (img.name if img else '?')
    m = ' M' if c['card'].scale[0] < 0 else ''
    bob = ' +bob' if c['card'].location.z > c['root'].matrix_world.translation.z + 1e-4 else ''
    return nm + m + bob


def shoot(path, frame, label):
    lab.data.body = label
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


log = open(os.path.join(OUT, 'picks.txt'), 'w', encoding='utf-8')
for cos, r in roots.items():
    for o in roots.values():
        o.hide_render = o is not r
    c = card_of(cos)
    tiles = []
    base = 0
    # stands: the figure faces the direction (the kit's figures face their root's local -y)
    for k, (th, nm) in enumerate(DIRS):
        base += 1000
        d = dvec(th)
        r.location = (0, 0, 0)
        r.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)   # local -y -> d
        arrow.rotation_euler = (0, 0, math.atan2(d.y, d.x) - math.pi / 2)
        bpy.context.view_layer.update()
        sc.frame_set(base)
        G['_update'](base)
        p = os.path.join(OUT, '_tiles', f'{cos}_s{k}.png')
        shoot(p, base, f'STAND {nm}\n{pick(c)}')
        tiles.append((0, k, p))
        log.write(f'{cos} stand {nm} {pick(c)}\n')
    # walks: 18 frames along d, passing the origin at the first shot; a second shot a drawing (HOLD frames) later
    for k, (th, nm) in enumerate(DIRS):
        base += 1000
        for key in ('wkit', 'wflip', 'wtcell', 'tcell'):     # (each walk a fresh walker: no hysteresis from the last test)
            c.pop(key, None)
        d = dvec(th)
        r.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)
        arrow.rotation_euler = (0, 0, math.atan2(d.y, d.x) - math.pi / 2)
        f_shot = base + 12
        for j, f in enumerate(range(base, f_shot + G['HOLD'] + 1)):
            r.location = d * SPEED * (f - f_shot) / FPS
            bpy.context.view_layer.update()
            sc.frame_set(f)
            if f in (f_shot, f_shot + G['HOLD']):
                arrow.location = (r.location.x, r.location.y, 0)
                G['_update'](f)
                row = 1 if f == f_shot else 2
                p = os.path.join(OUT, '_tiles', f'{cos}_w{k}_{row}.png')
                shoot(p, f, f'WALK {nm}\n{pick(c)}')
                tiles.append((row, k, p))
                log.write(f'{cos} walk {nm} {pick(c)}\n')
        arrow.location = (0, 0, 0)
    # contact sheet: 3 rows x 8 tiles, a 4 px gap, a title band on top
    gap, top = 4, 0
    W, H = 8 * TW + 9 * gap, 3 * TH_ + 4 * gap
    sheet = np.full((H, W, 4), 0.12, np.float32)
    sheet[..., 3] = 1
    for row, k, p in tiles:
        im = bpy.data.images.load(p)
        px = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)
        y0 = H - (gap + row * (TH_ + gap)) - TH_           # (Blender images are bottom-up)
        x0 = gap + k * (TW + gap)
        sheet[y0:y0 + TH_, x0:x0 + TW] = px
        bpy.data.images.remove(im)
    out = bpy.data.images.new('sheet_' + cos, W, H, alpha=True)
    out.pixels = sheet.ravel()
    out.filepath_raw = os.path.join(OUT, f'{cos}.png')
    out.file_format = 'PNG'
    out.save()
    bpy.data.images.remove(out)
    log.flush()
    print('FACING_TEST sheet', cos, flush=True)
log.close()
print('FACING_TEST done', flush=True)
