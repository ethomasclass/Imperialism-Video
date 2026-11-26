# stage: helpers for shooting 2D card characters on 3D sets (see CARD_CAMERA_RULES.md). exec after look.py.
#   place()/standing()/walking()  put a sprite cell on a mark, picking the turnaround cell from the camera's bearing
#   contact_shadow()              a soft dark patch under the feet
#   stage_camera()                a camera that checks the eye-level rules and says so when a shot breaks them
#   hidden_from_camera()          the "fourth wall": objects the camera sees through but that still cast shadows
import json

CELLS_DIR = os.path.join(HERE, 'assets', 'sprites', os.environ.get('SPRITES', 'queen2'))   # a cut sprite set: cells.json + set.json
_CELLS = {c['name']: c for c in json.load(open(os.path.join(CELLS_DIR, 'cells.json')))}
SET = json.load(open(os.path.join(CELLS_DIR, 'set.json')))
STAND_PX = _CELLS[SET['stand']]['h']
# which turnaround cell shows her from a camera at this bearing (degrees, anticlockwise from her facing, seen from above).
# In this sheet the side and three-quarter cells are drawn from her right; her left is the same cell flipped.
TURN = [tuple(t) for t in SET['turn']]


def POSE(name):
    return SET['poses'][name]
_SHADOW_MAT = None


def contact_shadow(foot, r=0.25):
    global _SHADOW_MAT
    if _SHADOW_MAT is None or _SHADOW_MAT.name not in bpy.data.materials:
        m = bpy.data.materials.new('contact_shadow')
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (0.01, 0.01, 0.012, 1)
        b.inputs['Roughness'].default_value = 1.0
        b.inputs['Alpha'].default_value = 0.32
        m.surface_render_method = 'BLENDED'
        _SHADOW_MAT = m
    n = 14
    verts = [(foot[0] + math.cos(2 * math.pi * i / n) * r, foot[1] + math.sin(2 * math.pi * i / n) * r * 0.7, foot[2] + 0.006) for i in range(n)]
    ob = mesh_from('contact', verts, [tuple(range(n))], _SHADOW_MAT)
    ob.visible_shadow = False
    return ob


def turn_cell(facing, foot, cam_pos):
    f = Vector((facing[0], facing[1])).normalized()
    c = (Vector(cam_pos) - Vector(foot)).to_2d().normalized()
    a = math.degrees(math.atan2(f.x * c.y - f.y * c.x, f.dot(c)))
    best = min(TURN, key=lambda t: abs((a - t[0] + 180) % 360 - 180))
    return best[1], best[2]


def place(cell, foot, cam, height=1.58, flip=False, name='card', unlit=0.4, contact=True):
    c = _CELLS[cell]
    h = height * c['h'] / c.get('ref', STAND_PX)
    ob = card_figure(os.path.join(CELLS_DIR, cell + '.png'), tuple(foot), h, tuple(cam.location), name, unlit=unlit)
    ob.scale.x = (-1 if flip else 1) * SET.get('widen', {}).get(c.get('group', ''), 1.0)
    made = [ob]
    if contact:
        made.append(contact_shadow(foot, max(0.18, 0.42 * h * c['w'] / c['h'])))
    return made


def standing(facing, foot, cam, **kw):
    cell, flip = turn_cell(facing, foot, cam.location)
    return place(cell, foot, cam, flip=flip, **kw)


def walking(direction, foot, cam, frame=2, side=None, **kw):
    """a walk-cycle cell (drawn walking toward image-right), flipped when she walks toward image-left.
       side=True uses the profile cycle, False the three-quarter one; None picks by how square-on the walk is to the lens"""
    m3 = cam.matrix_world.to_3x3()
    right = m3 @ Vector((1, 0, 0))
    d = Vector((direction[0], direction[1], 0)).normalized()
    flip = d.dot(right) < 0
    if side is None:
        side = abs(d.dot(right)) > 0.92
    cells = SET.get('walk_side') if (side and SET.get('walk_side')) else SET['walk']
    return place(cells[frame % len(cells)], foot, cam, flip=flip, **kw)


def stage_camera(pos, at, lens=50, fstop=None, focus=None, wide=False, name=''):
    cam = camera(pos, at, lens, fstop=fstop, focus=focus)
    bpy.context.view_layer.update()
    d = Vector(at) - Vector(pos)
    tilt = math.degrees(math.atan2(d.z, Vector((d.x, d.y)).length))
    if not wide and abs(tilt) > 15:
        print(f'STAGE RULE: shot {name} tilts {tilt:.0f} degrees (limit 15 for shots that feature a card)', flush=True)
    return cam


def hidden_from_camera(prefixes, on=True):
    out = []
    for ob in bpy.data.objects:
        if ob.name.startswith(tuple(prefixes)):
            ob.visible_camera = not on
            out.append(ob)
    return out


def strike(objs):
    for group in objs:
        for ob in (group if isinstance(group, (list, tuple)) else [group]):
            if ob and ob.name in bpy.data.objects:
                bpy.data.objects.remove(ob, do_unlink=True)
