# Ep 1, chapter 4: the "Scientist." An 1880s lecture hall, built in Blender after the Flow plate c8_lecture_hall_1880s:
# tiered benches curving round a low stage, a lectern, a large chart on an easel, the lecturer (costume 'lecturer') with a
# pointer at the chart, gas lamps on the walls, tall windows with dark green curtains and late sun slanting through them.
# Two states of the chart: a simple diagram (a stem that climbs to an arrow, the side branches stopped short), and blank.
# Shots, keyed to the chapter 4 narration (public/audio/ch04_the_pitch_meeting.words.json). The timeline holds the shots
# back to back; each starts on its word:
#   L1  "The 'Scientist.'"     (to "Herbert")    the hall from the top of the benches, the lecturer at his chart; a slow
#                                                push (this frame is the picture on the pitch-room easel the camera flies into)
#   L2  "It sounded like"      (to "It wasn't")  the lecturer and the chart from the front benches; his pointer climbs the
#                                                red stem on twos
#   L3  "It wasn't."           (to "The Preacher") hard cut, the same frame: the chart is blank, the pointer stopped
#   xvfb-run -a -s "-screen 0 1920x1080x24" blender -b --python lecture.py -- <out_dir> [scale%] [mode]
#   mode: a still, or several comma-separated: wide (L1), chart (L2), blank (L3), anim (the frames in $FRAMES)
import bpy, bmesh, math, os, sys, random, time
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/lecture'
SCALE = int(argv[1]) if len(argv) > 1 else 100
MODES = (argv[2] if len(argv) > 2 else 'chart').split(',')
KIT = os.path.join(HERE, '..', '..', 'tests', 'blender_church')

# ---- the kit: helpers, light, sky and compositor from the church scene, and the people library
saved = sys.argv
sys.argv = [sys.argv[0], '--', '/tmp/unused', 'lib']
PG = {'__file__': os.path.join(KIT, 'people_samples.py'), '__name__': 'people'}
try:
    exec(compile(open(PG['__file__']).read(), PG['__file__'], 'exec'), PG)
except Exception as e:
    if type(e).__name__ != 'LibDone':
        raise
sys.argv = saved
CG = PG['G']
box, prism, mesh_from, ico, cyl, empty, mat, lin = (CG[k] for k in ('box', 'prism', 'mesh_from', 'ico', 'cyl', 'empty', 'mat', 'lin'))
person, stand = PG['person'], PG['stand']
sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target', 'Human Armature', 'Human_Mesh'}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
FPS = 30
import json as _json


def _wt(stem, phrase, end=False):
    """start (or end) time of a phrase in a narration chapter"""
    ws = _json.load(open(os.path.join(HERE, '..', 'public', 'audio', stem + '.words.json')))['words']
    nm = lambda w: ''.join(ch for ch in w.lower() if ch.isalnum() or ch in "'ʻ")
    p = [nm(x) for x in phrase.split()]
    for i in range(len(ws) - len(p) + 1):
        if [nm(w['w']) for w in ws[i:i + len(p)]] == p:
            return ws[i + len(p) - 1]['e'] if end else ws[i]['s']
    raise KeyError(phrase)


CH = 'ch04_the_pitch_meeting'
# (Nov 26 rewrite) phrenology, Morton and the ladder of skulls; the hall has students on the benches
#   L4  "This pitch came with measurements"  behind the students, the phrenology chart
#   L5  "A Philadelphia doctor"              over a front-row shoulder, close on Morton's chart: the skull, the seed jar
#   L6  "He assumed"                         the ladder of identical skulls; a push to the top rung, and on "His own
#                                            came out on top" a top hat appears on the top skull
#   L2  "It sounded like" (the pointer climbs the ladder), L3 "It wasn't" (blank, held to "Scientists today")
SHOTS = [('L1', _wt(CH, 'The Scientist') - 0.05, _wt(CH, 'This pitch came') - 0.05),   # (Nov 26) through Spencer
         ('L4', _wt(CH, 'This pitch came') - 0.05, _wt(CH, 'A Philadelphia doctor') - 0.05),
         ('L5', _wt(CH, 'A Philadelphia doctor') - 0.05, _wt(CH, 'He assumed') - 0.05),
         ('L6', _wt(CH, 'He assumed') - 0.05, _wt(CH, 'It sounded like') - 0.05),
         ('L2', _wt(CH, 'It sounded like') - 0.05, _wt(CH, "It wasn't") - 0.05),
         ('L3', _wt(CH, "It wasn't") - 0.05, _wt(CH, 'Scientists today') - 0.05),
         # (Nov 26) L7 "Scientists today have shown": the same board, now the modern answer (the DNA plate)
         ('L7', _wt(CH, 'Scientists today') - 0.05, _wt(CH, 'These pitches came') - 0.05)]
FS = {}
f = 0
for name, t0, t1 in SHOTS:
    n = int(round((t1 - t0) * FPS))
    FS[name] = (f, f + n)
    print('SHOT', name, 'narration', round(t0, 2), 'to', round(t1, 2), 'frames', f, f + n - 1)
    f += n
N = f
F_HAT = FS['L6'][0] + int(round((_wt(CH, 'His own came') - _wt(CH, 'He assumed')) * FPS))
sc.frame_start, sc.frame_end = 0, N - 1

# ---- palette (from the plate)
WALL, WALL_LT, WAIN, WAIN_DK = '#6b604c', '#7c7058', '#4a3320', '#36251a'
FLOOR, STEP = '#34382c', '#3f4234'
BENCH, BENCH_LT, BENCH_DK = '#8a5a2e', '#9c6a36', '#5e3d22'
STAGE, STAGE_DK = '#7a5230', '#5a3b22'
CURT, CURT_DK, CURT_LT = '#1f4a2c', '#163a22', '#2a5a36'
BOARD, FRAMEW = '#2c3e30', '#5a3b22'
BRASS = '#a8843f'


def emit(name, hexcol, strength=1.0, shadow=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = lin(hexcol)
    e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(e.outputs[0], o.inputs['Surface'])
    if not shadow:
        m.shadow_method = 'NONE'
    return m


def recolor(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)


def arc_block(bm, c, r0, r1, a0, a1, z0, z1, n=None):
    """an annular sector (angles in degrees, 0 = toward -y from the centre c, positive toward +x), from z0 to z1"""
    n = n or max(3, int(abs(a1 - a0) / 6))
    rings = []
    for (r, z) in ((r0, z0), (r1, z0), (r1, z1), (r0, z1)):
        rings.append([bm.verts.new((c[0] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)),
                                    c[1] - r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), z)) for k in range(n + 1)])
    for i in range(4):
        A, B = rings[i], rings[(i + 1) % 4]
        for k in range(n):
            bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
    bm.faces.new([rings[i][0] for i in range(4)])
    bm.faces.new([rings[i][n] for i in range(4)][::-1])


def arc_obj(name, parts, col):
    bm = bmesh.new()
    for p in parts:
        arc_block(bm, *p)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return CG['obj_from_bm'](name, bm, col)


# ---- the room: the front (stage) wall at y = YF, the back wall behind the top bench at y = YB, the window wall at x = XL
XL, XR, YB, YF, ZC = -8.6, 9.6, -7.6, 8.0, 7.2
C = (0.5, 4.6)                                              # the centre the benches curve round
box('floor', XL, YB, -0.05, XR, YF, 0.0, FLOOR)
box('ceiling', XL - 0.3, YB - 0.3, ZC, XR + 0.3, YF + 0.3, ZC + 0.2, '#3a3428')
for k in range(9):                                          # ceiling beams
    y = YB + 0.8 + k * (YF - YB - 1.6) / 8
    box(f'beam{k}', XL, y - 0.15, ZC - 0.35, XR, y + 0.15, ZC, WAIN_DK)
box('wall_f', XL, YF, 0, XR, YF + 0.3, ZC, WALL)
box('wall_b', XL, YB - 0.3, 0, XR, YB, ZC, WALL)
box('wall_r', XR, YB - 0.3, 0, XR + 0.3, YF + 0.3, ZC, WALL)
WINS = [-5.6, -2.0, 1.6, 5.2]                               # window centres along the left wall (y)
WW, WZ0, WZ1 = 1.3, 1.9, 5.9
ys = [YB - 0.3] + [v for c in WINS for v in (c - WW / 2, c + WW / 2)] + [YF + 0.3]
for i in range(0, len(ys), 2):
    box(f'wall_l{i}', XL - 0.4, ys[i], 0, XL, ys[i + 1], ZC, WALL)
for c in WINS:
    box(f'wl_lo{c}', XL - 0.4, c - WW / 2, 0, XL, c + WW / 2, WZ0, WALL)
    box(f'wl_hi{c}', XL - 0.4, c - WW / 2, WZ1, XL, c + WW / 2, ZC, WALL)
# wainscot on every wall
for (x0, y0, x1, y1) in ((XL, YF - 0.05, XR, YF), (XL, YB, XR, YB + 0.05), (XR - 0.05, YB, XR, YF), (XL, YB, XL + 0.05, YF)):
    box(f'wain{x0:.0f}{y0:.0f}', x0, y0, 0, x1, y1, 1.3, WAIN)
    box(f'wcap{x0:.0f}{y0:.0f}', x0 - (0.03 if x1 - x0 < 1 else 0), y0 - (0.03 if y1 - y0 < 1 else 0), 1.3, x1, y1, 1.38, WAIN_DK)
    box(f'cor{x0:.0f}{y0:.0f}', x0 - (0.1 if x1 - x0 < 1 else 0), y0 - (0.1 if y1 - y0 < 1 else 0), ZC - 0.5, x1, y1, ZC - 0.35, WAIN_DK)
# the windows: deep reveals, glazing bars, a bright late-afternoon sky outside; heavy curtains in folds, a pelmet
SKYM = emit('sky', '#f1e6c6', 1.6)
for c in WINS:
    s_ = box(f'sky{c}', XL - 3.0, c - WW, WZ0 - 1.0, XL - 2.95, c + WW, WZ1 + 1.0, '#ffffff')
    recolor(s_, SKYM)
    box(f'wsill{c}', XL - 0.4, c - WW / 2 - 0.1, WZ0 - 0.08, XL + 0.12, c + WW / 2 + 0.1, WZ0, WAIN)
    for yy in (c - 0.025,):
        box(f'wmul{c}', XL - 0.25, yy, WZ0, XL - 0.2, yy + 0.05, WZ1, '#d8cfb4')
    for k in range(1, 6):
        z = WZ0 + k * (WZ1 - WZ0) / 6
        box(f'wbar{c}{k}', XL - 0.25, c - WW / 2, z - 0.025, XL - 0.2, c + WW / 2, z + 0.025, '#d8cfb4')
    box(f'pelmet{c}', XL, c - WW / 2 - 0.6, WZ1 + 0.1, XL + 0.25, c + WW / 2 + 0.6, WZ1 + 0.5, WAIN_DK)
    for sy in (-1, 1):
        for k in range(4):
            y = c + sy * (WW / 2 + 0.05 + k * 0.14)
            col = (CURT, CURT_DK, CURT_LT, CURT_DK)[k]
            box(f'curt{c}{sy}{k}', XL + 0.02 + 0.05 * (k % 2), y - 0.09, 0.0, XL + 0.18 + 0.05 * (k % 2), y + 0.09, WZ1 + 0.12, col)
# the gas lamps: a bracket from the wall, a glass lantern with its flame, a brass cap; a warm light against the wall
GLASSL = emit('gaslight', '#ffcf86', 3.0, shadow=False)
GASL = []


def gas_lamp(name, p, out):
    """p: the wall point; out: unit vector into the room"""
    p, o = Vector(p), Vector(out)
    cyl(name + 'arm', p, p + o * 0.35 + Vector((0, 0, 0.05)), 0.02, 0.018, BRASS, n=6)
    q = p + o * 0.38
    cyl(name + 'cup', q + Vector((0, 0, -0.05)), q + Vector((0, 0, 0.04)), 0.04, 0.07, BRASS, n=8)
    g = cyl(name + 'glass', q + Vector((0, 0, 0.04)), q + Vector((0, 0, 0.3)), 0.08, 0.1, '#ffffff', n=8)
    recolor(g, GLASSL)
    cyl(name + 'cap', q + Vector((0, 0, 0.3)), q + Vector((0, 0, 0.4)), 0.11, 0.03, BRASS, n=8)
    lt = bpy.data.lights.new(name, 'POINT')
    lt.energy, lt.color, lt.shadow_soft_size = 45, (1.0, 0.74, 0.42), 0.05
    lo = bpy.data.objects.new(name, lt)
    sc.collection.objects.link(lo)
    lo.location = q + Vector((0, 0, 0.18)) + o * 0.02
    GASL.append(lt)


for i, y in enumerate((-3.8, -0.2, 3.4, 6.7)):
    gas_lamp(f'gasL{i}', (XL, y, 3.7), (1, 0, 0))
for i, x in enumerate((-4.6, 7.6)):
    gas_lamp(f'gasF{i}', (x, YF, 3.4), (0, -1, 0))
for i, y in enumerate((-4.5, 0.5)):
    gas_lamp(f'gasR{i}', (XR, y, 3.7), (-1, 0, 0))
# the chalkboard on the front wall behind the stage, in a wooden frame with a chalk ledge
box('board_f', -0.6, YF - 0.06, 1.55, 6.9, YF, 4.35, FRAMEW)
box('board', -0.48, YF - 0.08, 1.67, 6.78, YF - 0.06, 4.23, BOARD)
box('ledge', -0.6, YF - 0.18, 1.5, 6.9, YF - 0.06, 1.58, FRAMEW)
for k, x in enumerate((0.6,)):                               # an old chalk ghost on the board
    box(f'chalk{k}', x, YF - 0.085, 3.3 - 0.4 * k, x + 1.1 - 0.3 * k, YF - 0.08, 3.33 - 0.4 * k, '#56685a')
box('door_f', 7.6, YF - 0.06, 0, 8.9, YF, 2.6, WAIN_DK)
box('door', 7.7, YF - 0.08, 0, 8.8, YF - 0.06, 2.5, WAIN)

# ---- the stage: a low platform with cut corners, two steps down at the front
SZ = 0.45
pts = [(-3.0, YF), (-3.0, 4.3), (-2.3, 3.4), (3.6, 3.4), (4.3, 4.3), (4.3, YF)]
bm = bmesh.new()
lo_ = [bm.verts.new((x, y, 0)) for x, y in pts]
hi_ = [bm.verts.new((x, y, SZ)) for x, y in pts]
bm.faces.new(lo_[::-1]); bm.faces.new(hi_)
for i in range(len(pts)):
    bm.faces.new((lo_[i], lo_[(i + 1) % len(pts)], hi_[(i + 1) % len(pts)], hi_[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
CG['obj_from_bm']('stage', bm, STAGE)
box('stage_lip', -2.3, 3.36, SZ - 0.06, 3.6, 3.42, SZ, STAGE_DK)
box('step1', -0.1, 2.9, 0, 1.3, 3.4, SZ * 0.5, STAGE_DK)
box('step2', -0.1, 3.15, SZ * 0.5, 1.3, 3.4, SZ, STAGE_DK)

# ---- the benches: seven tiers round the stage, each a step up from the last, with a curved bench and a writing ledge in
# front; an aisle up the middle. The tier floors run out to the walls (clipped to the room)
# (Nov 26 rebuild, for the flat seated students) a steeper rake, so each row's student clears the row behind; per tier,
# from the front edge back: a thin writing shelf on a short apron (no solid desk front to hide the row in front), legroom,
# a seat block, and a low back that hides the bottom edge of the student's card. The card stands on the seat.
NT, R0, DR, DZ = 7, 4.7, 1.08, 0.5
SEAT_R, SEAT_Z, CARD_R, CARD_Z = (0.0, 0.32), 0.42, 0.13, 0.34     # seat radii (from r), seat top, card radius and bottom
floors, seats, backs, desks, fronts = [], [], [], [], []
for k in range(NT):
    r = R0 + k * DR
    z = (k + 1) * DZ
    outer = r + DR * 0.5 if k < NT - 1 else r + 9.0
    floors.append((C, r - DR * 0.5, outer, -78, 78, 0.0, z, 26))
    for side in (-1, 1):
        ag = math.degrees(math.asin(0.55 / r))               # the aisle
        wall_x = (C[0] - XL - 0.4) if side < 0 else (XR - C[0] - 0.4)
        am = min(72.0, math.degrees(math.asin(min(1.0, wall_x / (r + 0.5)))))
        a0, a1 = (ag, am) if side > 0 else (-am, -ag)
        seats.append((C, r + SEAT_R[0], r + SEAT_R[1], a0, a1, z, z + SEAT_Z))
        backs.append((C, r + SEAT_R[1], r + SEAT_R[1] + 0.06, a0, a1, z + SEAT_Z, z + 0.64))
        desks.append((C, r - 0.52, r - 0.26, a0, a1, z + 0.70, z + 0.74))       # the shelf
        fronts.append((C, r - 0.52, r - 0.49, a0, a1, z + 0.58, z + 0.70))      # its short apron
tiers = arc_obj('tiers', floors, STEP)
roomclip = box('roomclip', XL + 0.01, YB + 0.01, -1, XR - 0.01, 3.0, 5, '#ff00ff')
roomclip.hide_render = True
roomclip.display_type = 'WIRE'
bmod = tiers.modifiers.new('clip', 'BOOLEAN')
bmod.operation, bmod.object, bmod.solver = 'INTERSECT', roomclip, 'EXACT'
bpy.context.view_layer.update()                             # bake the clip once (an exact boolean every frame costs time)
_me = bpy.data.meshes.new_from_object(tiers.evaluated_get(bpy.context.evaluated_depsgraph_get()))
tiers.modifiers.clear()
tiers.data = _me
arc_obj('seats', seats, BENCH_LT)
arc_obj('backs', backs, BENCH)
arc_obj('desks', desks, BENCH_LT)
arc_obj('fronts', fronts, BENCH_DK)

# ---- the lectern, the easel and the chart
LX_, LY_ = -1.0, 5.0
box('lect_base', LX_ - 0.42, LY_ - 0.32, SZ, LX_ + 0.42, LY_ + 0.32, SZ + 0.12, STAGE_DK)
box('lect_body', LX_ - 0.32, LY_ - 0.24, SZ + 0.12, LX_ + 0.32, LY_ + 0.24, SZ + 1.0, STAGE)
box('lect_panel', LX_ - 0.24, LY_ - 0.26, SZ + 0.25, LX_ + 0.24, LY_ - 0.24, SZ + 0.88, STAGE_DK)
mesh_from('lect_top', [(LX_ - 0.4, LY_ - 0.34, SZ + 1.2), (LX_ + 0.4, LY_ - 0.34, SZ + 1.2), (LX_ + 0.4, LY_ + 0.3, SZ + 1.02),
                       (LX_ - 0.4, LY_ + 0.3, SZ + 1.02), (LX_ - 0.4, LY_ - 0.34, SZ + 0.96), (LX_ + 0.4, LY_ - 0.34, SZ + 0.96),
                       (LX_ + 0.4, LY_ + 0.3, SZ + 0.96), (LX_ - 0.4, LY_ + 0.3, SZ + 0.96)],
          [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], STAGE)
def _top_z(y, lift=0.0):                                    # the lectern's sloped top: high at the audience side
    return SZ + 1.2 - (y - (LY_ - 0.34)) / 0.64 * 0.18 + lift


_bk = [(LX_ - 0.2, LY_ - 0.15), (LX_ + 0.2, LY_ - 0.15), (LX_ + 0.2, LY_ + 0.12), (LX_ - 0.2, LY_ + 0.12)]
mesh_from('lect_book', [(x, y, _top_z(y, 0.055)) for x, y in _bk] + [(x, y, _top_z(y, 0.005)) for x, y in _bk],
          [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], '#5a2620')
EX, EY, EA = 2.0, 6.7, math.radians(-12)                    # the easel: centre, and its turn toward the benches
CW, CHT, CZ = 2.0, 1.125, SZ + 0.95                         # the chart (16:9, the Flow sheets): width, height, bottom edge
easel = empty('easel', (0, 0, 0))
for sx in (-1, 1):
    cyl(f'eleg{sx}', (sx * 0.62, 0.08, SZ), (sx * 0.2, 0.08, CZ + CHT + 0.3), 0.03, 0.025, FRAMEW, n=6, parent=easel)
cyl('eleg_b', (0, 0.85, SZ), (0, 0.12, CZ + CHT + 0.15), 0.03, 0.025, FRAMEW, n=6, parent=easel)
box('eledge', -0.8, -0.1, CZ - 0.07, 0.8, 0.06, CZ - 0.01, FRAMEW, easel)
box('chartback', -CW / 2 - 0.03, 0.0, CZ - 0.02, CW / 2 + 0.03, 0.03, CZ + CHT + 0.02, '#4a3320', easel)
box('chartbar', -CW / 2 - 0.06, -0.02, CZ + CHT - 0.02, CW / 2 + 0.06, 0.04, CZ + CHT + 0.05, FRAMEW, easel)
bpy.ops.mesh.primitive_plane_add(size=1)
ch = bpy.context.active_object
ch.name = 'chart'
ch.scale = (CW, CHT, 1)
ch.rotation_euler = (math.radians(90), 0, 0)
ch.location = (0, -0.005, CZ + CHT / 2)
ch.parent = easel
CHM = {}
STATES = ('phren', 'morton', 'ladder', 'ladder_hat', 'blank', 'dna')
for st in STATES:
    m = bpy.data.materials.new('chart_' + st)
    m.use_nodes = True
    tx = m.node_tree.nodes.new('ShaderNodeTexImage')
    tx.image = bpy.data.images.load(os.path.join(HERE, 'assets', 'lecture', f'chart_{st}.png'))
    b_ = m.node_tree.nodes['Principled BSDF']
    m.node_tree.links.new(tx.outputs['Color'], b_.inputs['Base Color'])
    b_.inputs['Roughness'].default_value = 1.0
    b_.inputs['Specular IOR Level'].default_value = 0.1
    em = m.node_tree.nodes.new('ShaderNodeEmission')               # the sheet reads clearly in the dim hall
    m.node_tree.links.new(tx.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 0.06
    add = m.node_tree.nodes.new('ShaderNodeAddShader')
    m.node_tree.links.new(b_.outputs['BSDF'], add.inputs[0])
    m.node_tree.links.new(em.outputs['Emission'], add.inputs[1])
    out_ = [n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    m.node_tree.links.new(add.outputs['Shader'], out_.inputs['Surface'])
    CHM[st] = m
# (Nov 26) "It wasn't": the ladder sheet is scrubbed away in eraser strokes to the blank sheet (assets/lecture/make_wipe.py)
F_WIPE0, WIPE_N = FS['L3'][0], 20
_m = CHM['ladder_hat']
_nt = _m.node_tree
_tx = [n for n in _nt.nodes if n.type == 'TEX_IMAGE'][0]
_tb = _nt.nodes.new('ShaderNodeTexImage')
_tb.image = bpy.data.images.load(os.path.join(HERE, 'assets', 'lecture', 'chart_blank.png'))
_to = _nt.nodes.new('ShaderNodeTexImage')
_to.image = bpy.data.images.load(os.path.join(HERE, 'assets', 'lecture', 'wipe_order.png'))
_to.image.colorspace_settings.name = 'Non-Color'
_wv = _nt.nodes.new('ShaderNodeValue')
_lt = _nt.nodes.new('ShaderNodeMath'); _lt.operation = 'LESS_THAN'
_nt.links.new(_to.outputs['Color'], _lt.inputs[0]); _nt.links.new(_wv.outputs[0], _lt.inputs[1])
_mx = _nt.nodes.new('ShaderNodeMixRGB')
_nt.links.new(_lt.outputs[0], _mx.inputs['Fac'])
_nt.links.new(_tx.outputs['Color'], _mx.inputs['Color1']); _nt.links.new(_tb.outputs['Color'], _mx.inputs['Color2'])
for _l in list(_nt.links):
    if _l.from_node == _tx and _l.from_socket.name == 'Color' and _l.to_node != _mx:
        _dst = _l.to_socket
        _nt.links.remove(_l)
        _nt.links.new(_mx.outputs['Color'], _dst)
for _fr, _v in ((0, 0.0), (F_WIPE0, 0.0), (F_WIPE0 + WIPE_N, 1.02)):
    _wv.outputs[0].default_value = _v
    _wv.outputs[0].keyframe_insert('default_value', frame=_fr)
for _fc in _nt.animation_data.action.fcurves:
    for _kp in _fc.keyframe_points:
        _kp.interpolation = 'LINEAR'
ch.data.materials.append(CHM['phren'])
CHARTS = {'phren': ch}
for st in STATES[1:]:
    c2 = ch.copy()
    c2.data = ch.data.copy()
    c2.name = 'chart_' + st
    sc.collection.objects.link(c2)
    c2.data.materials[0] = CHM[st]
    CHARTS[st] = c2
easel.location = (EX, EY, 0)
easel.rotation_euler[2] = EA
bpy.context.view_layer.update()
CHART_W = ch.matrix_world


def on_chart(u, v, off=0.025):
    """a point on the chart's face: u, v in 0..1 from its bottom left, off metres in front of it"""
    return CHART_W @ Vector((u - 0.5, v - 0.5, 0)) + (CHART_W.to_3x3() @ Vector((0, 0, 1))).normalized() * off


# which sheet is on the easel: the phrenology head (L1, L4), Morton (L5), the ladder (L6), the hat from "His own" (L6, L2),
# blank on "It wasn't" (L3)
SHEET = [(0, 'phren'), (FS['L5'][0], 'morton'), (FS['L6'][0], 'ladder'), (F_HAT, 'ladder_hat'), (FS['L3'][0] + WIPE_N + 1, 'blank'), (FS['L7'][0], 'dna')]
for st, ob in CHARTS.items():
    for fr, cur in SHEET:
        ob.hide_render = cur != st
        ob.keyframe_insert('hide_render', frame=fr)



# ---- (Nov 26) "Survival of the Fittest" chalked on the board as the narration says it (assets/lecture/make_chalk.py)
T0_ = _wt(CH, 'The Scientist') - 0.05
F_CHALK0 = int(round((_wt(CH, 'survival of the fittest') - 0.15 - T0_) * FPS))
F_CHALK1 = int(round((_wt(CH, 'survival of the fittest', end=True) + 0.25 - T0_) * FPS))
F_CHALK2 = F_CHALK1 + 22
CK_X0, CK_X1, CK_Z0 = 2.85, 6.7, 2.2
bpy.ops.mesh.primitive_plane_add(size=1)
ck = bpy.context.active_object
ck.name = 'chalk'
ck.scale = (CK_X1 - CK_X0, (CK_X1 - CK_X0) / 2, 1)
ck.rotation_euler = (math.radians(90), 0, 0)
ck.location = ((CK_X0 + CK_X1) / 2, YF - 0.09, CK_Z0 + (CK_X1 - CK_X0) / 4)
m = bpy.data.materials.new('chalk')
m.use_nodes = True
m.blend_method = 'BLEND'
m.shadow_method = 'NONE'
nt = m.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
tc = nt.nodes.new('ShaderNodeTexImage')
tc.image = bpy.data.images.load(os.path.join(HERE, 'assets', 'lecture', 'chalk_fittest.png'))
to = nt.nodes.new('ShaderNodeTexImage')
to.image = bpy.data.images.load(os.path.join(HERE, 'assets', 'lecture', 'chalk_order.png'))
to.image.colorspace_settings.name = 'Non-Color'
to.interpolation = 'Closest'
rv = nt.nodes.new('ShaderNodeValue')
rv.name = 'reveal'
lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'
nt.links.new(to.outputs['Color'], lt.inputs[0]); nt.links.new(rv.outputs[0], lt.inputs[1])
mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
nt.links.new(tc.outputs['Alpha'], mu.inputs[0]); nt.links.new(lt.outputs[0], mu.inputs[1])
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 0.8
nt.links.new(tc.outputs['Color'], em.inputs['Color'])
tr = nt.nodes.new('ShaderNodeBsdfTransparent')
mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
oo = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(mx.outputs[0], oo.inputs['Surface'])
ck.data.materials.append(m)
for fr, v in ((0, 0.0), (F_CHALK0, 0.0), (F_CHALK1, 0.9), (F_CHALK2, 1.01)):
    rv.outputs[0].default_value = v
    rv.outputs[0].keyframe_insert('default_value', frame=fr)
for fc in nt.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'
CHALK_C = Vector(((CK_X0 + CK_X1) / 2, YF - 0.09, CK_Z0 + (CK_X1 - CK_X0) / 4))


# ---- the lecturer, beside the chart, three-quarters to the benches, pointer in his right hand on the chart
PX, PY, PH = 0.55, 6.2, 164                                 # (Nov 26) on the chart's left, so he points into it
POSE = {'RightArm': (-28, 0, 22), 'RightForeArm': (0, 0, -8), 'RightHand': (0, 0, -10),
        'LeftArm': (80, 0, 10), 'LeftForeArm': (0, 0, 14),
        'RightHandIndex1': (70, 0, 0), 'RightHandIndex2': (75, 0, 0), 'RightHandIndex3': (60, 0, 0), 'RightHandThumb2': (30, 0, 0)}
l_root, l_arm = person('lecturer', 'lecturer', (PX, PY, SZ), PH)
l_root['point_at'] = tuple(on_chart(0.5, 0.5))
for ob_, (fr_, hid_) in [(l_root, (0, False)), (l_root, (FS['L7'][0], True))]:   # (Nov 26) he's gone for the modern answer
    ob_.hide_render = hid_
    ob_.keyframe_insert('hide_render', frame=fr_)
act = stand(l_arm, N, pose=POSE, k=0.5)
sc.frame_set(0)
bpy.context.view_layer.update()
body = [o for o in l_arm.children if o.type == 'MESH' and o.data.vertices and len(o.vertex_groups) > 10][0]
ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
gn = {g.index: g.name for g in body.vertex_groups}
ids = [v.index for v in body.data.vertices if v.groups and gn[max(v.groups, key=lambda g: g.weight).group].startswith('RightHand')]
HAND = body.matrix_world @ (sum((ev.vertices[i].co for i in ids), Vector()) / len(ids))
TIP = on_chart(0.515, 0.40)                                 # the pointer starts low on the stem and climbs it in L2
d = (TIP - HAND).normalized()
print('POINTER', 'hand', tuple(round(v, 2) for v in HAND), 'tip', tuple(round(v, 2) for v in TIP), 'length', round((TIP - HAND).length, 2))
ptr = cyl('pointer', HAND - d * 0.08, TIP, 0.011, 0.005, '#2a2018', n=6)
knob = cyl('pointer_knob', HAND - d * 0.12, HAND - d * 0.07, 0.016, 0.016, '#2a2018', n=6)
pb = l_arm.pose.bones['RightHand']
M = l_arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))
for ob in (ptr, knob):
    ob.parent = l_arm
    ob.parent_type = 'BONE'
    ob.parent_bone = 'RightHand'
    ob.matrix_parent_inverse = M.inverted()
# L2: the pointer climbs the stem on twos (the arm lifts CLIMB degrees over the shot); L3 holds it where it stopped
CLIMB = 30.0
fcx = act.fcurves.find('pose.bones["RightArm"].rotation_euler', index=0)
fcx.keyframe_points.clear()
a_, b_ = FS['L2']
for fr in range(0, N, 2):
    u = min(1.0, max(0.0, (fr - a_) / max(1, b_ - a_)))
    if fr >= b_:
        u = 1.0
    if fr < a_:
        u = 0.0
    fcx.keyframe_points.insert(fr, math.radians(POSE['RightArm'][0] - CLIMB * u)).interpolation = 'CONSTANT'
if FS['L3'][0] % 2:
    fcx.keyframe_points.insert(FS['L3'][0], math.radians(POSE['RightArm'][0] - CLIMB)).interpolation = 'CONSTANT'


# ---- (Nov 26) the lecturer walks. On "named Herbert Spencer" he leaves the chart and crosses the stage to the board
# (the chalk writes while his back is to us), on "People started applying" he turns and walks down to the front of the
# stage; behind the vocab card he's put back at his chart for "This pitch came". The card kit draws the walk from the
# root's movement; a pre-frame handler shows his back while he's at the board and facing the benches.
fr_t = lambda t: int(round((t - T0_) * FPS))
VW, ACC = 0.95, 0.3


def walk_keys(t0, p0, p1):
    d_ = (Vector(p1) - Vector(p0)).length
    T_ = d_ / VW + ACC
    v = d_ / (T_ - ACC)
    f0, f1 = fr_t(t0), fr_t(t0 + T_)
    for f_ in range(f0, f1 + 1):
        u = min(max(f_ / FPS - (t0 - T0_), 0.0), T_)
        if u < ACC:
            dd = 0.5 * v / ACC * u * u
        elif u > T_ - ACC:
            dd = d_ - 0.5 * v / ACC * (T_ - u) ** 2
        else:
            dd = 0.5 * v * ACC + v * (u - ACC)
        q = Vector(p0).lerp(Vector(p1), dd / d_)
        l_root.location = (q.x, q.y, SZ)
        l_root.keyframe_insert('location', frame=f_)
    return f0, f1


P_CHART, P_MID, P_BOARD, P_FRONT = (PX, PY), (3.5, 5.6), (4.0, 7.25), (3.1, 4.9)   # in front of the easel
l_root.location = (PX, PY, SZ)
l_root.keyframe_insert('location', frame=0)
W1a = walk_keys(_wt(CH, 'named Herbert Spencer') - 0.05, P_CHART, P_MID)
W1b = walk_keys(W1a[1] / FPS + T0_, P_MID, P_BOARD)
W1 = (W1a[0], W1b[1])
W2 = walk_keys(_wt(CH, 'People started applying') + 0.3, P_BOARD, P_FRONT)
F_SNAP = fr_t(_wt(CH, 'the idea was that') + 0.6)                 # under the vocab card
l_root.location = (*P_FRONT, SZ)
l_root.keyframe_insert('location', frame=F_SNAP - 1)
l_root.location = (PX, PY, SZ)
l_root.keyframe_insert('location', frame=F_SNAP)
for fc in l_root.animation_data.action.fcurves:
    if fc.data_path == 'location':
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR' if W1[0] <= kp.co[0] < W2[1] else 'CONSTANT'
for ob_ in (ptr, knob):                                           # the pointer goes with him only while he's at the chart
    for f_, h_ in ((0, False), (W1[0] - 2, True), (F_SNAP, False)):
        ob_.hide_render = h_
        ob_.keyframe_insert('hide_render', frame=f_)


def _lect_cell(scene, *a):
    f_ = scene.frame_current
    l_root['gesture_cell'] = 'tb2' if (W1[1] <= f_ < W2[0] or W2[1] <= f_ < F_SNAP) else ''


bpy.app.handlers.frame_change_pre.append(_lect_cell)

# ---- the light: late sun through the left windows, the gas lamps, a warm fill
sun = bpy.data.objects['sun']
SD = Vector((1.0, 0.42, -0.55)).normalized()
sun.rotation_euler = SD.to_track_quat('-Z', 'Y').to_euler()
sun.data.energy, sun.data.color = 5.5, (1.0, 0.88, 0.68)
fill = bpy.data.lights.new('roomfill', 'AREA')
fill.energy, fill.size, fill.color = 170, 12.0, (1.0, 0.86, 0.68)     # (Nov 25) was 450: it flattened the browns
fo = bpy.data.objects.new('roomfill', fill)
sc.collection.objects.link(fo)
fo.location = (0.5, 0.0, ZC - 0.6)
for i, c in enumerate(WINS):                                 # the late sun's glow through each window
    wl = bpy.data.lights.new(f'win{i}', 'AREA')
    wl.energy, wl.size, wl.color = 430, 1.3, (1.0, 0.86, 0.62)
    wo = bpy.data.objects.new(f'win{i}', wl)
    sc.collection.objects.link(wo)
    wo.location = (XL + 0.3, c, (WZ0 + WZ1) / 2)
    wo.rotation_euler = SD.to_track_quat('-Z', 'Y').to_euler()
stg = bpy.data.lights.new('stagelight', 'AREA')              # the lamps along the front wall throw a soft light on the stage
stg.energy, stg.size, stg.color = 260, 3.0, (1.0, 0.8, 0.55)
so_ = bpy.data.objects.new('stagelight', stg)
sc.collection.objects.link(so_)
so_.location = (1.5, 3.0, 4.2)
so_.rotation_euler = (math.radians(35), 0, 0)
for lt in GASL:                                             # the gas flames flicker a little, on twos
    rr = random.Random(hash(lt.name) % 1000)
    for fr in range(0, N, 3):
        lt.energy = 45 * (1 + rr.uniform(-0.05, 0.05))
        lt.keyframe_insert('energy', frame=fr)
    for kp in lt.animation_data.action.fcurves[0].keyframe_points:
        kp.interpolation = 'CONSTANT'

# ---- the students (Nov 26): flat Flow cut-outs seated on the benches, turned to the camera each frame, seen from behind
# (assets/lecture/back_*.png). A few seats stay empty, and nobody sits right in front of a camera.
import glob as _glob
STU = sorted(_glob.glob(os.path.join(HERE, 'assets', 'lecture', 'back_*.png')))
STU_F = sorted(_glob.glob(os.path.join(HERE, 'assets', 'lecture', 'front_*.png')))   # (Nov 26) for the reverse angle


def _stu_mat(path):
    m = bpy.data.materials.new('stu_' + os.path.basename(path))
    m.use_nodes = True
    nt = m.node_tree
    b_ = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(t.outputs['Color'], b_.inputs['Base Color'])
    b_.inputs['Roughness'].default_value = 0.9
    b_.inputs['Specular IOR Level'].default_value = 0.0
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(t.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 0.4
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(b_.outputs['BSDF'], add.inputs[0])
    nt.links.new(em.outputs['Emission'], add.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(t.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(tr.outputs['BSDF'], mix.inputs[1])
    nt.links.new(add.outputs['Shader'], mix.inputs[2])
    out_ = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    nt.links.new(mix.outputs['Shader'], out_.inputs['Surface'])
    m.blend_method, m.shadow_method = 'HASHED', 'HASHED'
    return m, t.image


STU_M = [_stu_mat(p) for p in STU]
STU_FM = [_stu_mat(p) for p in STU_F]
STUDENTS = []
CAMS = [Vector((2.75, 0.55, 1.75)), Vector((-0.4, 0.9, 2.15)), Vector((2.1, -3.3, 4.05)), Vector((-2.6, -1.5, 3.5)),
        Vector((-2.3, -0.8, 3.3))]
rs = random.Random(11)
for k in range(6) if STU_M else []:
    r = R0 + k * DR
    zs = (k + 1) * DZ                                       # the tier floor
    for side in (-1, 1):
        ag = math.degrees(math.asin(0.55 / r)) + 3
        for j in range(12):
            a = side * (ag + j * (5.2 + 0.4 * k) + rs.uniform(-1.0, 1.0))
            if abs(a) > 64 or rs.random() < 0.12:
                continue
            p = Vector((C[0] + (r + CARD_R) * math.sin(math.radians(a)), C[1] - (r + CARD_R) * math.cos(math.radians(a)), zs + CARD_Z))
            if any((p - c).length < 1.3 for c in CAMS):
                continue
            m, img = STU_M[rs.randrange(len(STU_M))]
            h = 0.98 * rs.uniform(0.95, 1.05)            # knees (the seat) to the top of the head
            w = h * img.size[0] / img.size[1]
            me = bpy.data.meshes.new('stu')
            me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
            uv = me.uv_layers.new(name='uv')
            for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
                uv.data[i].uv = co
            ob = bpy.data.objects.new(f'student{len(STUDENTS)}', me)
            sc.collection.objects.link(ob)
            me.materials.append(m)
            ob.location = p
            ob.scale.x = -1 if rs.random() < 0.5 else 1
            fm, fimg = STU_FM[rs.randrange(len(STU_FM))]
            hf = 1.36 * h / 0.98                                # the front drawing: seated, feet on the tier floor
            wf = hf * fimg.size[0] / fimg.size[1]
            mf = bpy.data.meshes.new('stu_f')
            mf.from_pydata([(-wf / 2, 0, -CARD_Z), (wf / 2, 0, -CARD_Z), (wf / 2, 0, hf - CARD_Z), (-wf / 2, 0, hf - CARD_Z)], [], [(0, 1, 2, 3)])
            uvf = mf.uv_layers.new(name='uv')
            for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
                uvf.data[i].uv = co
            mf.materials.append(fm)
            ob['me_b'], ob['me_f'] = me.name, mf.name
            STUDENTS.append(ob)
print('STUDENTS', len(STUDENTS))


def _face_students(scene, *a):
    cp = scene.camera.matrix_world.translation
    for ob in STUDENTS:
        d = cp - ob.location
        ob.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)
        front = (d.x * (C[0] - ob.location.x) + d.y * (C[1] - ob.location.y)) > 0     # (Nov 26) we're in front of him
        want = bpy.data.meshes[ob['me_f'] if front else ob['me_b']]
        if ob.data != want:
            ob.data = want


bpy.app.handlers.frame_change_post.append(_face_students)

# ---- the finishing pass, then the cameras
LK = {'__name__': 'look'}
exec(compile(open(os.path.join(HERE, 'look.py')).read(), os.path.join(HERE, 'look.py'), 'exec'), LK)
LK['finish'](sc, fill_strength=0.35, shadow_fill='#8a9a84', haze=(60.0, 400.0, 0.0), rules={
    WALL: (0.12, 0.5, None, 1.0), WALL_LT: (0.12, 0.5, None, 1.0), WAIN: (0.08, 0.9, None, 1.0), FLOOR: (0.10, 0.5, None, 1.0),
    STEP: (0.10, 0.5, None, 1.0), BENCH: (0.08, 0.8, None, 1.0), BENCH_LT: (0.08, 0.8, None, 1.0), BENCH_DK: (0.08, 0.8, None, 1.0),
    CURT: (0.12, 1.4, None, 1.0), CURT_DK: (0.12, 1.4, None, 1.0), CURT_LT: (0.12, 1.4, None, 1.0), BOARD: (0.10, 0.9, None, 1.0)})
ee = sc.eevee
ee.use_bloom, ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = True, 1.3, 0.04, 5.0
cam, tgt = sc.camera, bpy.data.objects['target']
for ob in (cam, tgt):
    ob.animation_data_clear()
CHC = on_chart(0.5, 0.55, 0.0)
TOPR = on_chart(0.5, 0.82, 0.0)                              # the top rung of the ladder
HATL = CHC.lerp(TOPR, 0.7)
# (Nov 26 recut) a new angle on each phrase; every cut changes the angle or the size. (time it starts, camera and look
# at its start, at its end, lens at start and end, f-stop, smooth). Times are narration seconds.
oc = lambda u, v, off: tuple(on_chart(u, v, off))
SH = [  # name, start, cam0, look0, cam1, look1, lens0, lens1, fstop, ease
    ('s1_wide', T0_, (6.4, -6.2, 5.5), (-0.6, 5.0, 1.0), None, None, 22, 22, 4.0, False),
    ('s2_track', _wt(CH, 'Spencer took') + 0.68, (1.9, 0.9, 2.1), (2.1, 6.4, 1.5), (3.9, 1.05, 2.1), (3.95, 6.9, 1.6), 30, 30, 4.0, True),
    ('s3_board', _wt(CH, 'and coined') - 0.05, (1.0, 3.0, 2.3), (4.75, 7.9, 2.85), (1.35, 3.6, 2.35), (4.8, 7.9, 2.9), 24, 26, 4.0, False),
    ('s4_reverse', _wt(CH, 'People started') - 0.05, (5.1, 7.6, 2.7), (0.5, -1.0, 2.2), (4.9, 7.5, 2.62), (0.4, -1.0, 2.2), 24, 25, 5.6, False),
    ('s5_rows', _wt(CH, 'This pitch came') - 0.05, (2.1, -3.3, 4.05), tuple(CHC - Vector((0, 0, 0.45))), (2.0, -2.8, 3.95), tuple(CHC - Vector((0, 0, 0.4))), 26, 28, 5.6, False),
    ('s6_phren', _wt(CH, 'plenty of Americans') - 0.05, oc(0.3, 0.55, 1.7), oc(0.3, 0.55, 0), oc(0.64, 0.52, 1.55), oc(0.64, 0.52, 0), 35, 36, 2.8, True),
    ('s7_side', _wt(CH, 'because they believed') - 0.05, (-2.7, 6.3, 1.35), (1.4, 6.5, 1.6), (-2.5, 6.0, 1.38), (1.45, 6.5, 1.6), 28, 29, 4.0, False),
    ('s8_morton', _wt(CH, 'A Philadelphia doctor') - 0.05, (2.75, 0.55, 1.75), oc(0.3, 0.5, 0), (2.7, 0.85, 1.75), oc(0.3, 0.5, 0), 42, 46, 2.8, False),
    ('s9_seed', _wt(CH, 'and filled each') - 0.05, oc(1.1, 0.45, 1.45), oc(0.72, 0.5, 0), oc(1.02, 0.47, 1.2), oc(0.72, 0.52, 0), 36, 38, 2.8, False),
    ('s10_ladder', _wt(CH, 'He assumed') - 0.05, (-2.6, -1.5, 3.5), tuple(CHC - Vector((0, 0, 0.2))), (-2.3, -0.8, 3.3), tuple(CHC - Vector((0, 0, 0.15))), 30, 33, 5.6, False),
    ('s11_hat', _wt(CH, 'His own came') - 0.3, (-0.3, 1.3, 2.2), tuple(HATL), (-0.28, 1.36, 2.2), tuple(HATL), 50, 52, 2.4, False),
    ('s12_side', _wt(CH, 'It sounded like') - 0.05, (3.9, 4.3, 1.9), (1.5, 6.5, 1.7), (3.8, 4.45, 1.9), (1.5, 6.5, 1.7), 30, 31, 4.0, False),
    ('s13_blank', _wt(CH, "It wasn't") - 0.05, oc(0.5, 0.5, 2.7), oc(0.5, 0.5, 0), oc(0.5, 0.5, 2.5), oc(0.5, 0.5, 0), 30, 30.5, 4.0, False),
]
SHF = []
for i, sh in enumerate(SH):
    f0 = 0 if i == 0 else fr_t(sh[1])
    f1 = (fr_t(SH[i + 1][1]) if i + 1 < len(SH) else N) - 1
    SHF.append((sh[0], f0, f1))
    print('CAMSHOT', sh[0], f0, f1)
CUTS = set()
EASE = set()
for (nm_, f0, f1), (_, _, c0, l0, c1, l1, n0, n1, fs, ez) in zip(SHF, SH):
    if nm_ == 's1_wide':                                        # the old wide drift (frame 35 is the pitch-room easel)
        A, B, LA, LB = Vector(c0), Vector((6.0, -5.5, 5.25)), Vector(l0), Vector((-0.4, 5.0, 1.05))
        c1, l1 = tuple(A.lerp(B, f1 / 70)), tuple(LA.lerp(LB, f1 / 70))
    if nm_ not in ('s1_wide', 's2_track'):                       # (Nov 26) calmer: each move cut to 40% of what it was
        c1 = tuple(Vector(c0).lerp(Vector(c1), 0.4))
        l1 = tuple(Vector(l0).lerp(Vector(l1), 0.4))
        n1 = n0 + (n1 - n0) * 0.4
    for fr, pos, look, lens in ((f0, c0, l0, n0), (f1, c1, l1, n1)):
        cam.location = pos; cam.keyframe_insert('location', frame=fr)
        tgt.location = look; tgt.keyframe_insert('location', frame=fr)
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=fr)
    CUTS.add(f1)
    if ez:
        EASE.add(f0)
    cam.data.dof.focus_distance = (Vector(l0) - Vector(c0)).length
    cam.data.dof.aperture_fstop = fs
    cam.data.dof.keyframe_insert('focus_distance', frame=f0)
    cam.data.dof.keyframe_insert('aperture_fstop', frame=f0)
for ad in (cam.animation_data, tgt.animation_data, cam.data.animation_data):
    for fc in ad.action.fcurves:
        for kp in fc.keyframe_points:
            f_ = int(round(kp.co[0]))
            kp.interpolation = 'CONSTANT' if f_ in CUTS else ('BEZIER' if f_ in EASE else 'LINEAR')
            if f_ in EASE:
                kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
cam.data.dof.use_dof = True
for fc in cam.data.animation_data.action.fcurves:
    if 'dof' in fc.data_path:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
STILL = {**{nm_: (f0 + f1) // 2 for nm_, f0, f1 in SHF}, **{nm_ + '_a': f0 + 2 for nm_, f0, f1 in SHF}, **{nm_ + '_b': f1 - 1 for nm_, f0, f1 in SHF}, 'rev1': 330, 'rev2': 400, 'wide': FS['L1'][0] + 20, 'l4': FS['L4'][0] + 20, 'l5': FS['L5'][0] + 20, 'l6': FS['L6'][0] + 10, 'hat': F_HAT + 8,
         'chart': FS['L2'][0] + 20, 'blank': FS['L3'][0] + 4}
for mode in MODES:
    if mode == 'anim':
        fr_ = os.environ.get('FRAMES', '')
        paths = [(fr, os.path.join(OUT, f'{fr:04d}.png')) for fr in (range(N) if fr_ == 'all' else [int(v) for v in fr_.split(',') if v])]
    else:
        paths = [(STILL[mode], os.path.join(OUT, f'lecture_{mode}.png'))]
    for fr, p in paths:
        sc.frame_set(fr)
        sc.render.filepath = p
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print('FRAME', mode, fr, round(time.time() - t, 2), 's', flush=True)
