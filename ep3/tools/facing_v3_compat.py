# Facing v3 regression check: do v1/v2 sets pick exactly what they picked before render/cards_hook.py got facing v3?
# Two copies of the hook (the old one saved before the change, and the current one) are exec'd side by side in one
# Blender process (no render: _convert and _update are called directly). Every costume gets a people-kit stand-in
# root that (1) stands and turns a full circle each way at 1 deg per frame, (2) walks a circle, (3) walks straight
# lines in 8 directions, under a fixed camera and then an orbiting one. Each frame logs the card's image, mirror,
# size, place and visibility from both hooks; any difference is printed. Also prints the v3 picks for c_v3test.
#   blender -b --factory-startup --python ep3/tools/facing_v3_compat.py -- <old_hook.py> <out.txt> <costume> [...]
import bpy, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OLD, OUTP, COSTUMES = argv[0], argv[1], argv[2:]
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
NEW = os.path.join(ROOT, 'render', 'cards_hook.py')
real_ops = bpy.ops


def load(path, tag):
    g = {'__name__': 'hook_' + tag, '__file__': os.path.join(ROOT, 'render', 'cards_hook.py')}
    exec(compile(open(path, encoding='utf-8').read(), path, 'exec'), g)
    bpy.ops = real_ops                                  # (each copy installs its own bpy.ops wrapper: undo it)
    return g


for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
sc = bpy.context.scene
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
roots = {}
for k, cos in enumerate(COSTUMES):
    r = bpy.data.objects.new('probe_' + cos, None)
    sc.collection.objects.link(r)
    r['figure'] = cos
    roots[cos] = r
GO, GN = load(OLD, 'old'), load(NEW, 'new')
for g in (GO, GN):
    s = g['K_KIT']
    for r in roots.values():
        r.scale = (s, s, s)
GO['_convert']()
GN['_convert']()
K = {}
for g, tag in ((GO, 'old'), (GN, 'new')):
    for c in g['_state']['cards']:
        K[(tag, c['root'].name)] = c


def state(c):
    card = c['card']
    img = card.data.materials[0].node_tree.nodes['sprite'].image
    return (os.path.basename(img.filepath) if img and img.filepath else (img.name if img else ''),
            card.scale[0] < 0, tuple(round(v.co.x, 5) for v in card.data.vertices),
            tuple(round(v.co.z, 5) for v in card.data.vertices), tuple(round(x, 5) for x in card.location),
            card.hide_render)


def look(r, ang):
    r.rotation_euler = (0, 0, math.radians(ang))        # root local -y = facing


plan = []                                               # (camera mode, kind, param) per frame
for cm in ('fixed', 'orbit'):
    plan += [(cm, 'turn', a) for a in range(0, 361)] + [(cm, 'turn', a) for a in range(360, -1, -1)]
    plan += [(cm, 'pause', 0)] * 12
    plan += [(cm, 'circle', i) for i in range(0, 300)]
    plan += [(cm, 'pause', 0)] * 12
    for d in range(8):
        plan += [(cm, 'line', (d, i)) for i in range(40)] + [(cm, 'pause', 0)] * 12
diffs, lines = 0, []
for f, (cm, kind, p) in enumerate(plan, start=1):
    t = f / 24.0
    if cm == 'fixed':
        cam.location = (0.0, -9.0, 3.2)
    else:
        cam.location = (9.0 * math.sin(t * 0.7), -9.0 * math.cos(t * 0.7), 3.2)
    for k, r in enumerate(roots.values()):
        base = Vector((0, 0, 0))
        if kind == 'turn':
            r.location = base
            look(r, p)
        elif kind == 'circle':
            a = 2 * math.pi * p / 300 - math.pi / 2
            r.location = Vector((2.2 * math.cos(a), 2.2 * math.sin(a), 0))
            look(r, math.degrees(a + math.pi / 2) + 180)
        elif kind == 'line':
            d, i = p
            a = math.radians(45 * d)
            r.location = Vector((math.cos(a), math.sin(a), 0)) * (0.03 * i - 0.6)
            look(r, 45 * d + 90)
    bpy.context.view_layer.update()
    sc.frame_current = f
    for g in (GO, GN):
        g['_update'](f)
        g['_update'](f)                                 # (the hook runs twice per frame in a real render)
    if '_xfade' in GN:
        GN['_xfade'](f)
    for cos, r in roots.items():
        a, b = state(K[('old', r.name)]), state(K[('new', r.name)])
        if a != b:
            diffs += 1
            lines.append(f'DIFF f{f} {cos} {cm} {kind} {p}: old {a} new {b}')
        elif f % 1 == 0:
            lines.append(f'f{f} {cos} {cm} {kind} {p}: {a[0]} {"M" if a[1] else "-"}')
with open(OUTP, 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(lines) + '\n')
print(f'COMPAT frames {len(plan)} costumes {COSTUMES} diffs {diffs}', flush=True)
for l in [l for l in lines if l.startswith('DIFF')][:20]:
    print(l)
