# Ep 4 SET 11: Haiti's legislative chamber, June 19, 1917 (spec: <P>/ep4/scenes/set11_haiti_BUILDSPEC.md; section 14
# overrides: the chamber is IN SESSION and the officer's entrance interrupts a speaker mid-speech). Cold open + ch 10 return.
#
#   blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
#           --python ep4/blender/set11_haiti.py -- <out_dir> [scale%]
#   (Blender 4.1, EEVEE legacy). Load look_v2 BEFORE cards_hook (LOOK_V2=all; this script sets the mood and per-shot
#   extras). The hook has no kit people to swap here: every person is built as a card by set11_kit.Card.
# Environment:
#   CAM=s11_01..s11_16   the shot (set11_edit.py: frames incl. 24-frame handles)
#   MODE=still|move      still: FRAMES=a,b (default: 24 and the last body frame) -> <out>/set11_<cam>_f<frame>.png
#                        move: every frame -> <out>/<cam>/0000.png ... (resumable; FORCE=1 redoes)
#   NOVOL=1  no haze boxes    LIFE=0  no motes / shutter breathing / birds    DECREE=0/1 force the paper on the bench
#   SAMPLES (24 default; 48 on card-swap frames in move mode), NOMB=1 no motion blur
# Layout (metres, +x east, +y north, z up): chamber x -8..8, y -11..11 (dais south); main doors on the north wall (hinges
# x +-1.2, y 11.0; they open inward); corridor x -1.8..1.8, y 11.4..39 (arcade east); exterior: portico at the origin.
import bpy, bmesh, math, os, sys, random, json, time
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep4_preview', 'set11'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE', 'still')
CAMN = os.environ.get('CAM', 's11_03')
LIFE = os.environ.get('LIFE', '1') != '0'
NOVOL = bool(os.environ.get('NOVOL'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
INS = os.path.join(SPR, 'c_ep4_inserts')
TEX = os.path.join(HERE, 'assets', 'set11')       # ep4/tools/set11_textures.py
ED = {}
exec(compile(open(os.path.join(HERE, 'set11_edit.py'), encoding='utf-8').read(), 'set11_edit.py', 'exec'), ED)
FPS = 24
N = ED['SHOTS'][CAMN]
NK = N
KF = list(range(0, N, 2))
SPACE = {'s11_01': 'corr', 's11_02': 'corr', 's11_11': 'corr', 's11_13': 'ext'}.get(CAMN, 'ch')
AFTER = CAMN in ('s11_12', 's11_14', 's11_16')                 # the emptied room
DECREE = os.environ.get('DECREE', '1' if AFTER else '0') == '1'

sc = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, N - 1
exec(compile(open(os.path.join(HERE, 'set11_kit.py'), encoding='utf-8').read(), 'set11_kit.py', 'exec'), globals())
random.seed(1917)
R = random.Random(619)
F_ = lambda t: int(round(t * FPS))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_io(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


# ================================================================== materials (the plates' palette)
M = {}
M['wall'] = surf('ch_wall', '#2f4a3c', blot=0.12, grime=0.25, grime_h=0.32, streak=0.18, facet=0.06)
M['cream'] = surf('ch_cream', '#e2d8bf', blot=0.06, grime=0.12, dust_top=0.06, joints={'axis': 'z', 'every': 1.2})
M['cream_plain'] = surf('ch_cream_plain', '#ddd2b6', blot=0.06, dust_top=0.05)
M['floor'] = surf('ch_floor', '#4a3122', rough=0.6, blot=0.10, plank={'w': 0.18, 'l': 2.4, 'axis': 'y'}, grain='y',
                  worn_path=(0.9, 2.6, 0.16), spec=0.15)
M['stone'] = surf('ch_stone', '#d9cfb6', blot=0.08, joints={'axis': 'y', 'every': 0.9})
M['mahog'] = surf('ch_mahog', '#5a3220', rough=0.5, blot=0.08, grain='x', facet=0.06, spec=0.2, dust_top=0.05)
M['mahog_d'] = surf('ch_mahog_d', '#432517', rough=0.5, blot=0.08, grain='z', spec=0.2)
M['oak'] = surf('ch_oak', '#7a5636', rough=0.55, blot=0.06, grain='z', spec=0.15)
M['shutter'] = surf('ch_shutter', '#2f5a45', blot=0.10, facet=0.05, streak=0.1)
M['frame'] = surf('ch_frame', '#3a2618', blot=0.06)
M['brass'] = surf('ch_brass', '#b08a3a', rough=0.3, blot=0.05, spec=0.6)
M['iron'] = surf('ch_iron', '#2a2826', rough=0.45, blot=0.15, spec=0.4)
M['ceiling'] = surf('ch_ceiling', '#d8ccae', blot=0.07, facet=0.05)
M['glass'] = emat('ch_glass', '#f3ecd6', 1.6)
M['sky_in'] = emat('ch_skyglow', '#f6efdd', 2.2)
M['blue'] = surf('ch_blue', '#2c4a8a', blot=0.05)
M['red'] = surf('ch_red', '#a3302a', blot=0.05)
M['paper'] = surf('ch_paper', '#e6dcc4', blot=0.04, facet=0.0)
M['ink'] = surf('ch_ink', '#1d1a18', blot=0.0, facet=0.0)
M['green_leaf'] = surf('ch_leaf', '#3e5a34', blot=0.1)
M['pot'] = surf('ch_pot', '#2f5f6a', rough=0.3, spec=0.4)
M['bucket'] = surf('ch_bucket', '#b3352c', rough=0.45, spec=0.3)
M['corr_wall'] = surf('co_wall', '#e3d9c2', blot=0.09, grime=0.2, grime_h=0.25, facet=0.06)
M['dado'] = surf('co_dado', '#5b3a26', blot=0.1, grain='x')
M['beam'] = surf('co_beam', '#3a2618', blot=0.08, grain='y', dust_top=0.1)
M['court'] = surf('co_court', '#ecdcc0', blot=0.08, facet=0.05)
M['pink'] = surf('co_pink', '#d9a598', blot=0.08)

# ================================================================== the light rig (named 'sun' for look_v2)
sun = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')))
sun.data.color = (1.0, 0.88, 0.70)
sun.data.angle = math.radians(0.4)
sun.data.use_contact_shadow = True
sun.data.contact_shadow_distance = 0.2
sun.data.shadow_cascade_max_distance = 45
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.75


def aim_sun(elev, az, energy):
    """compass azimuth the light COMES FROM, elevation above the horizon"""
    d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(elev)),
                math.cos(math.radians(az)) * math.cos(math.radians(elev)), math.sin(math.radians(elev))))
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun.data.energy = energy
    return d


world = bpy.data.worlds.new('w11')
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']


def area(name, loc, rot, size, energy, col, sz2=None):
    L = bpy.data.lights.new(name, 'AREA')
    L.energy, L.color = energy, col
    L.shape = 'RECTANGLE'
    L.size, L.size_y = size, sz2 or size
    ob = link(bpy.data.objects.new(name, L))
    ob.location, ob.rotation_euler = loc, rot
    return ob


# ================================================================== the chamber
def shutter_leaf(name, hinge, yaw0, w=0.9, h=3.4, z0=1.05, slats=22, mat=None):
    """a louvred leaf: frame stiles and rails + real slats (light comes through them as stripes); pivot at the hinge"""
    bm = bmesh.new()
    st = 0.06
    bm_box(bm, (w / 2, 0, h / 2), (w, 0.035, 0.07))
    bm_box(bm, (st / 2, 0, h / 2), (st, 0.035, h))
    bm_box(bm, (w - st / 2, 0, h / 2), (st, 0.035, h))
    bm_box(bm, (w / 2, 0, 0.04), (w, 0.035, 0.08))
    bm_box(bm, (w / 2, 0, h - 0.04), (w, 0.035, 0.08))
    pitch = (h - 0.16) / slats
    tilt = Matrix.Rotation(math.radians(38), 4, 'X')
    for i in range(slats):
        z = 0.08 + pitch * (i + 0.5)
        if abs(z - h / 2) < pitch * 0.6:
            continue
        bm_box(bm, (w / 2, 0, z), (w - 2 * st, pitch * 0.95, 0.012), tilt)
    ob = bm_ob(name, bm, mat)
    ob.location = (hinge[0], hinge[1], z0)
    ob.rotation_euler = (0, 0, yaw0)
    return ob


def arched_frame(name, c, w, spring, along, inward, m_frame, m_glass, depth=0.12):
    """fanlight: a half disc of milky glass with radial muntins, in the plane of the opening"""
    bm = bmesh.new()
    r = w / 2
    n = 16
    verts = [bm.verts.new((0, 0, 0))] + [bm.verts.new((r * math.cos(math.pi * i / n), 0, r * math.sin(math.pi * i / n)))
                                         for i in range(n + 1)]
    for i in range(n):
        bm.faces.new((verts[0], verts[i + 1], verts[i + 2]))
    g = bm_ob(name + '_glass', bm, m_glass)
    bm = bmesh.new()
    for i in range(5):
        a = math.pi * (i + 1) / 6
        rot = Matrix.Rotation(-a + math.pi / 2, 4, 'Y')
        bm_box(bm, (r * 0.5 * math.cos(a), 0, r * 0.5 * math.sin(a)), (0.035, 0.05, r), rot)   # hub -> rim, top half only
    bm_box(bm, (0, 0, 0), (w, 0.07, 0.07))
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        p0 = Vector((r * math.cos(a0), 0, r * math.sin(a0)))
        p1 = Vector((r * math.cos(a1), 0, r * math.sin(a1)))
        mid, L = (p0 + p1) / 2, (p1 - p0).length
        ang = math.atan2(p1.z - p0.z, p1.x - p0.x)
        bm_box(bm, mid, (L + 0.02, 0.09, 0.09), Matrix.Rotation(-ang, 4, 'Y'))
    f = bm_ob(name + '_mull', bm, m_frame)
    for ob in (g, f):
        ob.location = c
        ob.location.z = spring
        ob.rotation_euler = (0, 0, along)
    return g, f


def build_chamber():
    W2, D2, H = 8.0, 11.0, 8.5
    # floor + aisle strips + worn path
    fl = box('ch_floor', (0, 0, -0.05), (16, 22, 0.1), M['floor'])
    for sx in (-1, 1):
        box(f'aisle_strip{sx}', (sx * 0.975, 2.0, 0.003), (0.35, 18.0, 0.012), M['stone'])
    box('aisle_planks', (0, 2.0, 0.002), (1.6, 18.0, 0.008), surf('ch_aisle', '#3b281c', rough=0.6,
                                                                    plank={'w': 0.16, 'l': 1.8, 'axis': 'y'}, grain='y'))
    box('ch_ceiling', (0, 0, H + 0.1), (16.4, 22.4, 0.2), M['ceiling'])
    for i, y in enumerate((-4.5, 4.5)):                      # two shallow coffered panels + the cove
        box(f'coffer{i}', (0, y, H - 0.06), (9.0, 6.0, 0.08), M['cream_plain'], bevel=0.03)
        for k in range(3):
            for j in range(2):
                box(f'coffer{i}_{k}{j}', (-3 + 3 * k, y - 1.5 + 3 * j, H - 0.12), (2.6, 2.6, 0.06), M['ceiling'], bevel=0.02)
    for sx in (-1, 1):
        box(f'cove_x{sx}', (sx * 7.75, 0, H - 0.25), (0.5, 22, 0.5), M['cream_plain'], bevel=0.12)
    for sy in (-1, 1):
        box(f'cove_y{sy}', (0, sy * 10.75, H - 0.25), (16, 0.5, 0.5), M['cream_plain'], bevel=0.12)
    # side walls with windows (east +x, west -x)
    ys = (-6.5, 0.0, 6.5)
    for sx, nm in ((1, 'E'), (-1, 'W')):
        xf = sx * W2
        crown = window_wall_y(f'wall{nm}', xf, sx, ys)
    # north wall with the main doorway (2.4 x 4.2 + fanlight), south wall with the two side doors
    end_wall('wallN', 10.95 + 0.25, [(0.0, 2.4, 4.2)], -1)
    end_wall('wallS', -11.0 - 0.25, [(-4.6, 1.6, 3.2), (4.6, 1.6, 3.2)], 1)
    # pilasters + capitals + entablature with dentils
    pil_y = [-11.0 + 0.3, -9.75, -3.25, 3.25, 9.75, 11.0 - 0.3]
    for sx in (-1, 1):
        for i, y in enumerate(pil_y):
            pilaster(f'pil_{sx}_{i}', (sx * (W2 - 0.1), y), along_y=True)
    for i, x in enumerate((-7.7, -3.0, 3.0, 7.7)):
        pilaster(f'pilN_{i}', (x, 10.9), along_y=False)
        pilaster(f'pilS_{i}', (x, -10.9), along_y=False)
    for sx in (-1, 1):
        box(f'ent_x{sx}', (sx * (W2 - 0.18), 0, 6.8), (0.36, 22, 0.8), M['cream'], bevel=0.03)
        for k in range(110):
            box(f'dent_{sx}_{k}', (sx * (W2 - 0.4), -10.9 + k * 0.2, 6.48), (0.12, 0.1, 0.12), M['cream'])
    for sy in (-1, 1):
        box(f'ent_y{sy}', (0, sy * (D2 - 0.18), 6.8), (16, 0.36, 0.8), M['cream'], bevel=0.03)
        for k in range(80):
            box(f'dentY_{sy}_{k}', (-7.9 + k * 0.2, sy * (D2 - 0.4), 6.48), (0.1, 0.12, 0.12), M['cream'])
    # shutters: east north wide open, middle half closed, south open ~60; west half closed (bright sky beyond)
    global LEAVES
    LEAVES = []
    for sx, nm in ((1, 'E'), (-1, 'W')):
        for k, y in enumerate(ys):
            if sx > 0:
                ang = (100, 30, 60)[k]
            else:
                ang = (35, 30, 40)[k]
            for side in (-1, 1):
                hinge = (sx * (W2 - 0.12), y + side * 0.9)
                # closed leaf lies across the opening (along y toward the centre); opened swings into the room
                yaw0 = math.pi / 2 * (1 if side < 0 else -1)
                yaw = yaw0 + math.radians(ang) * (-sx) * (-side) * 1.0
                lf = shutter_leaf(f'sh_{nm}{k}_{side}', hinge, yaw, mat=M['shutter'])
                own(lf)
                LEAVES.append((lf, yaw))
            arched_frame(f'fan_{nm}{k}', Vector((sx * (W2 + 0.1), y, 0)), 1.8, 4.5, math.pi / 2, -sx, M['frame'], M['glass'])
            # casement frame (dark) round the opening
            for side in (-1, 1):
                box(f'jamb_{nm}{k}{side}', (sx * (W2 + 0.05), y + side * 0.93, 2.75), (0.25, 0.08, 3.5), M['frame'])
            box(f'sillb_{nm}{k}', (sx * (W2 - 0.05), y, 1.0), (0.4, 2.0, 0.06), M['cream'], bevel=0.015)
    # outside the windows: the bright beyond (a pale wall + sky glow), so the openings read
    for sx in (-1, 1):
        box(f'beyond{sx}', (sx * 13.0, 0, 5), (0.2, 30, 12), M['sky_in']).visible_shadow = False
    # main double doors (each leaf pivots on its hinge line) and the fanlight
    global DOORS
    DOORS = {}
    for sx in (-1, 1):
        DOORS[sx] = door_leaf(f'door_{"E" if sx > 0 else "W"}', (sx * 1.2, 11.2), sx)
    arched_frame('fan_N', Vector((0, 11.1, 0)), 2.4, 4.2, 0.0, -1, M['frame'], M['glass'])
    # dais, steps, bench, backboard, emblem, chair, secretaries' desks, bell, flag
    box('dais', (0, -9.4, 0.3), (9.0, 3.2, 0.6), M['mahog_d'], bevel=0.02)
    for i in range(3):
        box(f'step{i}', (0, -7.8 + 0.15 * (3 - i), 0.1 * (i + 1)), (3.2, 0.3 * (3 - i), 0.2 * (i + 1)), M['mahog'], bevel=0.01)
    box('bench', (0, -9.0, 0.6 + 0.575), (5.0, 0.7, 1.15), M['mahog'], bevel=0.02)
    for k in range(5):
        box(f'bench_panel{k}', (-2.0 + k, -8.64, 1.15), (0.8, 0.04, 0.75), M['mahog_d'], bevel=0.015)
    box('bench_top', (0, -9.0, 1.78), (5.2, 0.85, 0.06), M['mahog_d'], bevel=0.01)
    box('backboard', (0, -10.7, 0.6 + 2.25), (4.0, 0.2, 4.5), M['mahog'], bevel=0.02)
    for k in range(3):
        for j in range(2):
            box(f'bb_panel{k}{j}', (-1.3 + 1.3 * k, -10.58, 1.8 + 1.6 * j), (1.0, 0.05, 1.3), M['mahog_d'], bevel=0.02)
    box('cartouche', (0, -10.58, 5.35), (1.4, 0.1, 0.8), M['mahog_d'], bevel=0.05)
    palm_emblem('emblem', (0, -10.5, 5.35))
    box('pres_chair_back', (0, -9.75, 0.6 + 1.2), (0.7, 0.1, 1.4), M['mahog_d'], bevel=0.02)
    box('pres_chair_seat', (0, -9.5, 0.6 + 0.48), (0.65, 0.55, 0.08), M['blue'])
    for sx in (-1, 1):
        box(f'sec_desk{sx}', (sx * 3.2, -8.6, 0.6 + 0.4), (1.4, 0.6, 0.8), M['mahog'], bevel=0.015)
        cyl(f'sec_book{sx}', (sx * 3.2 + 0.2, -8.6, 1.4), 0.12, 0.03, M['red'], n=4)
    cyl('bell_base', (1.6, -9.0, 1.81), 0.05, 0.04, M['brass'])
    cyl('bell', (1.6, -9.0, 1.85), 0.045, 0.07, M['brass'], r2=0.012)
    cyl('carafe', (-1.8, -9.05, 1.81), 0.045, 0.2, M['glass'])
    box('portfolio', (-0.4, -9.0, 1.82), (0.45, 0.32, 0.03), M['red'])
    flag_staff('flag_in', (-4.0, -8.6, 0.6))
    box('southroom', (0, -13.5, 4), (16, 0.3, 8), M['mahog_d'])          # dark rooms beyond the side doors
    # ceiling fan (still), sconces, clock over the main doors
    cyl('fan_rod', (0, 0, 7.2), 0.03, 1.3, M['brass'])
    cyl('fan_hub', (0, 0, 7.0), 0.16, 0.22, M['brass'])
    for k in range(2):
        box(f'fan_blade{k}', (0, 0, 7.08), (2.6, 0.22, 0.02), M['mahog'], rot=math.radians(30 + 90 * k))
    for sx in (-1, 1):
        for y in (-3.25, 3.25):
            cyl(f'sconce_{sx}_{y}', (sx * 7.75, y, 3.6), 0.07, 0.35, M['brass'], r2=0.02)
    cyl('clock', (0, 10.85, 6.0), 0.35, 0.08, M['cream_plain'], n=24).rotation_euler = (math.pi / 2, 0, 0)
    # public area: the bar rail at y 3.0 (gap at the aisle) and two benches each side
    for sx in (-1, 1):
        box(f'rail{sx}', (sx * 4.4, 3.0, 0.95), (7.2, 0.1, 0.08), M['mahog'], bevel=0.01)
        for k in range(10):
            box(f'baluster{sx}_{k}', (sx * (1.0 + k * 0.72), 3.0, 0.47), (0.06, 0.06, 0.92), M['mahog'])
        box(f'railpost{sx}', (sx * 0.95, 3.0, 0.55), (0.14, 0.14, 1.1), M['mahog_d'], bevel=0.02)
        for j, y in enumerate((5.0, 7.0)):
            box(f'pbench{sx}{j}', (sx * 4.2, y, 0.45), (5.6, 0.45, 0.06), M['oak'], bevel=0.01)
            box(f'pbench_back{sx}{j}', (sx * 4.2, y + 0.22, 0.75), (5.6, 0.05, 0.5), M['oak'], bevel=0.01)
            for e in (-1, 1):
                box(f'pbench_leg{sx}{j}{e}', (sx * 4.2 + e * 2.7, y, 0.22), (0.06, 0.4, 0.44), M['oak'])
    build_desks()


def window_wall_y(name, xf, sx, ys, w=1.8, sill=1.0, spring=4.5, H=8.5, Y=11.0, th=0.45):
    """side wall along y at x = xf (room face); arched openings at ys"""
    r = w / 2
    crown = spring + r
    xc = xf + sx * th / 2
    cuts = [(-Y, ys[0] - r)] + [(ys[i] + r, ys[i + 1] - r) for i in range(len(ys) - 1)] + [(ys[-1] + r, Y)]
    for i, (a, b) in enumerate(cuts):
        own(box(f'{name}_pier{i}', (xc, (a + b) / 2, H / 2), (th, b - a, H), M['wall']))
    for k, y in enumerate(ys):
        own(box(f'{name}_sill{k}', (xc, y, sill / 2), (th, w, sill), M['wall']))
        own(box(f'{name}_top{k}', (xc, y, (crown + 0.25 + H) / 2), (th, w, H - crown - 0.25), M['wall']))
        arc = arch_pts(0, spring, r)                     # u from +r round to -r
        outline = [(r, spring)] + arc[1:-1] + [(-r, spring), (-r, crown + 0.25), (r, crown + 0.25)]
        ob = poly_wall(f'{name}_span{k}', outline, th, M['wall'])
        ob.rotation_euler = (0, 0, math.pi / 2)          # u -> +y, the thickness -> -x
        ob.location = (xc + th / 2, y, 0)
        own(ob)
    return crown


def end_wall(name, yc, doors, sy, H=8.5, X=8.0, th=0.5):
    """a wall along x at y = yc (centre), with arched doorways [(x, w, h)] (spring at h - w/2... a full arch over h)"""
    edges = []
    for x, w, h in doors:
        edges.append((x - w / 2, x + w / 2, w, h))
    xs = [-X] + [v for e in edges for v in e[:2]] + [X]
    for i in range(0, len(xs), 2):
        a, b = xs[i], xs[i + 1]
        own(box(f'{name}_p{i}', ((a + b) / 2, yc, H / 2), (b - a, th, H), M['wall']))
    for k, (a, b, w, h) in enumerate(edges):
        r = w / 2
        crown = h + r
        own(box(f'{name}_top{k}', ((a + b) / 2, yc, (crown + 0.3 + H) / 2), (w, th, H - crown - 0.3), M['wall']))
        arc = arch_pts(0, h, r)
        outline = [(r, h)] + arc[1:-1] + [(-r, h), (-r, crown + 0.3), (r, crown + 0.3)]
        ob = poly_wall(f'{name}_span{k}', outline, th, M['wall'])
        ob.location = ((a + b) / 2, yc - th / 2, 0)
        own(ob)
        # cream arched surround
        for e in (-1, 1):
            box(f'{name}_jamb{k}{e}', ((a + b) / 2 + e * (r + 0.12), yc + sy * (th / 2 + 0.03), h / 2), (0.24, 0.06, h),
                M['cream'], bevel=0.01)
        for i in range(12):
            a0, a1 = math.pi * i / 12, math.pi * (i + 1) / 12
            rr = r + 0.12
            p0 = Vector((rr * math.cos(a0), 0, h + rr * math.sin(a0)))
            p1 = Vector((rr * math.cos(a1), 0, h + rr * math.sin(a1)))
            mid = (p0 + p1) / 2
            ob = box(f'{name}_arc{k}_{i}', ((a + b) / 2 + mid.x, yc + sy * (th / 2 + 0.03), mid.z),
                     ((p1 - p0).length + 0.03, 0.06, 0.24), M['cream'])
            ob.rotation_euler = (0, -math.atan2(p1.z - p0.z, p1.x - p0.x), 0)
        if sy > 0:                                  # side doors on the south wall: mahogany leaves, slightly open
            for e in (-1, 1):
                lf = box(f'{name}_leaf{k}{e}', (0, 0, 0), (w / 2, 0.06, h), M['mahog'], bevel=0.01)
                lf.data.transform(Matrix.Translation((-e * w / 4, 0, h / 2)))
                lf.location = ((a + b) / 2 + e * w / 2, yc + th / 2 - 0.03, 0)
                SIDE_DOORS.append((lf, e))
                own(lf)


SIDE_DOORS = []


def pilaster(name, xy, along_y):
    x, y = xy
    s = (0.18, 0.6, 6.3) if along_y else (0.6, 0.18, 6.3)
    own(box(name, (x, y, 3.15), s, M['cream'], bevel=0.02))
    cs = (0.3, 0.8, 0.35) if along_y else (0.8, 0.3, 0.35)
    own(box(name + '_cap', (x, y, 6.25), cs, M['cream'], bevel=0.04))
    own(box(name + '_cap2', (x, y, 6.0), (cs[0] * 0.85, cs[1] * 0.85, 0.2), M['cream'], bevel=0.05))
    own(box(name + '_base', (x, y, 0.15), (s[0] + 0.1, s[1] + 0.1, 0.3), M['cream'], bevel=0.02))


def door_leaf(name, hinge, sx, w=1.2, h=4.2):
    """a heavy six-panel mahogany leaf; origin on the hinge line; closed it spans toward x = 0"""
    bm = bmesh.new()
    bm_box(bm, (-sx * w / 2, 0, h / 2), (w, 0.08, h))
    for i in range(3):
        for j in range(2):
            for fy in (-1, 1):
                bm_box(bm, (-sx * (0.3 + 0.55 * j), fy * 0.045, 0.45 + 1.3 * i + 0.5), (0.42, 0.02, 1.05))
    ob = bm_ob(name, bm, M['mahog'])
    own(ob)
    ob.location = (hinge[0], hinge[1], 0)
    for fy in (-1, 1):                                   # a brass rose and lever on each face
        rose = cyl(name + f'_rose{fy}', (0, 0, 0), 0.03, 0.012, M['brass'], n=10)
        rose.rotation_euler = (math.pi / 2, 0, 0)
        rose.location = (-sx * (w - 0.1), fy * 0.046, 1.1)
        rose.parent = ob
        lv = box(name + f'_lever{fy}', (-sx * (w - 0.1) + sx * 0.05, fy * 0.06, 1.1), (0.11, 0.018, 0.018), M['brass'])
        lv.parent = ob
    return ob


def palm_emblem(name, c):
    """a simplified Haitian palm with two crossed flags, carved flat (no lettering)"""
    x, y, z = c
    box(name + '_trunk', (x, y + 0.06, z - 0.05), (0.06, 0.03, 0.55), M['brass'])
    for k in range(7):
        a = math.radians(-70 + k * 23)
        ob = box(name + f'_frond{k}', (x + 0.18 * math.sin(a), y + 0.07, z + 0.24 + 0.1 * math.cos(a)), (0.32, 0.02, 0.05),
                 M['green_leaf'])
        ob.rotation_euler = (0, a - math.pi / 2 + (0.0), 0)
    for e in (-1, 1):
        ob = box(name + f'_flag{e}', (x + e * 0.22, y + 0.065, z - 0.05), (0.22, 0.02, 0.14), M['blue'])
        ob.rotation_euler = (0, e * 0.5, 0)
        ob = box(name + f'_flagr{e}', (x + e * 0.22, y + 0.066, z - 0.12), (0.22, 0.02, 0.07), M['red'])
        ob.rotation_euler = (0, e * 0.5, 0)


def flag_staff(name, c, h=3.0, outdoor=False):
    x, y, z = c
    cyl(name + '_pole', (x, y, z), 0.025, h, M['brass'])
    fm = img_mat(name + '_cloth', os.path.join(TEX, 'flag.png'), rough=0.85)
    bm = bmesh.new()
    nu, W_, H_ = 10, 1.1, 0.7
    vs = [[bm.verts.new((W_ * i / nu, 0.04 * math.sin(i * 1.3), -H_ * j)) for i in range(nu + 1)] for j in (0, 1)]
    for i in range(nu):
        bm.faces.new((vs[1][i], vs[1][i + 1], vs[0][i + 1], vs[0][i]))
    uvl = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:
            l[uvl].uv = (l.vert.co.x / W_, 1 + l.vert.co.z / H_)
    ob = bm_ob(name + '_cloth', bm, fm)
    ob.location = (x + 0.03, y, z + h - 0.1)
    ob.rotation_euler = (0, 0, math.radians(-25))
    return ob


# ---- desks, chairs, dressing
ROWS = [4.6, 5.9, 7.2, 8.5]
DC = Vector((0.0, -7.8))
SEATS = []                     # (row, side, x, y, facing_deg)


def arc_ang(r):
    a0 = math.asin(0.95 / r)
    a1 = min(math.radians(76), math.asin(min(1.0, 6.5 / r)))
    return a0, a1


def build_desks():
    m = M['mahog']
    for ri, r in enumerate(ROWS):
        a0, a1 = arc_ang(r)
        for side in (-1, 1):
            bm = bmesh.new()
            n = max(6, int((a1 - a0) * r / 0.35))
            for i in range(n):
                t0, t1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
                tm = (t0 + t1) / 2
                L = r * (t1 - t0) + 0.01
                cx, cy = DC.x + side * r * math.sin(tm), DC.y + r * math.cos(tm)
                rot = Matrix.Rotation(-side * tm, 4, 'Z')
                bm_box(bm, (cx, cy, 0.735), (L, 0.58, 0.035), rot)                # top
                bm_box(bm, (cx - side * 0.0, cy, 0.4), (L, 0.03, 0.68), rot @ Matrix.Translation((0, -0.27, 0)))  # modesty
                bm_box(bm, (cx, cy, 0.77), (L, 0.03, 0.035), rot @ Matrix.Translation((0, -0.29, 0)))           # lip
            ob = bm_ob(f'desk_r{ri}_{side}', bm, m)
            own(ob)
            # chairs and seats every 0.95 m along the arc, at r + 0.55
            rc = r + 0.55
            ns = int((a1 - a0) * rc / 0.95)
            for i in range(ns):
                t = a0 + (a1 - a0) * (i + 0.5) / ns
                x, y = DC.x + side * rc * math.sin(t), DC.y + rc * math.cos(t)
                face = math.degrees(math.atan2(DC.x - x, DC.y - y)) % 360    # compass bearing toward the dais centre
                SEATS.append((ri, side, x, y, face))
            # lid seams every 1.5 m
            for i in range(int((a1 - a0) * r / 1.5)):
                t = a0 + (a1 - a0) * (i + 1) / (int((a1 - a0) * r / 1.5) + 1)
                x, y = DC.x + side * r * math.sin(t), DC.y + r * math.cos(t)
                box(f'seam_{ri}_{side}_{i}', (x, y, 0.754), (0.012, 0.56, 0.004), M['mahog_d'], rot=-side * t)


CHAIR_ME = None


def chair(name, x, y, face_deg, push=0.0, turn=0.0):
    global CHAIR_ME
    if CHAIR_ME is None:
        bm = bmesh.new()
        bm_box(bm, (0, 0, 0.45), (0.44, 0.42, 0.04))
        for ex in (-1, 1):
            for ey in (-1, 1):
                bm_box(bm, (ex * 0.19, ey * 0.18, 0.22), (0.035, 0.035, 0.45))
            bm_box(bm, (ex * 0.19, 0.19, 0.7), (0.035, 0.035, 0.5))
        bm_box(bm, (0, 0.19, 0.93), (0.42, 0.035, 0.06))
        for k in range(4):
            bm_box(bm, (-0.12 + 0.08 * k, 0.19, 0.72), (0.016, 0.016, 0.38))
        bm_box(bm, (0, 0.0, 0.12), (0.4, 0.02, 0.02))
        me = bpy.data.meshes.new('chair')
        bm.to_mesh(me)
        bm.free()
        me.materials.append(M['oak'])
        CHAIR_ME = me
    ob = link(bpy.data.objects.new(name, CHAIR_ME))
    # local -y faces forward (toward the desk / dais)
    yaw = math.radians(-face_deg) + math.pi + math.radians(turn)
    f = Vector((math.sin(math.radians(face_deg)), math.cos(math.radians(face_deg))))
    ob.location = (x - f.x * push, y - f.y * push, 0)
    ob.rotation_euler = (0, 0, math.atan2(f.x, -f.y) + math.radians(turn))     # seat front (local -y) toward the dais
    return ob


def dress_desks(after=False):
    r = random.Random(7)
    for i, (ri, side, x, y, face) in enumerate(SEATS):
        push = r.uniform(0.0, 0.08) + (r.uniform(0.25, 0.5) if (after and r.random() < 0.45) else 0)
        turn = r.uniform(-5, 5) + (r.choice((-75, 70)) if (after and r.random() < 0.08) else 0)
        chair(f'chair{i}', x, y, face, push, turn)
        f = Vector((math.sin(math.radians(face)), math.cos(math.radians(face))))
        dx, dy = x + f.x * 0.55, y + f.y * 0.55                 # desk top in front of the seat
        yaw = math.atan2(-f.x, f.y)
        if r.random() < (0.35 if after else 0.8):
            for k in range(r.randint(1, 3)):
                ob = box(f'sheet{i}_{k}', (dx + r.uniform(-0.2, 0.2), dy + r.uniform(-0.06, 0.06), 0.755 + 0.002 * k),
                         (0.21, 0.27, 0.002), M['paper'], rot=yaw + r.uniform(-0.4, 0.4))
        if r.random() < 0.4:
            box(f'journal{i}', (dx + r.uniform(-0.3, 0.3), dy, 0.765), (0.2, 0.28, 0.03), r.choice((M['red'], M['mahog_d'], M['blue'])),
                rot=yaw + r.uniform(-0.2, 0.2))
        if r.random() < 0.5:
            cyl(f'ink{i}', (dx + r.uniform(-0.3, 0.3), dy + 0.12 * f.y, 0.753), 0.025, 0.04, M['brass'], n=8)
        if not after and r.random() < 0.06:
            cyl(f'hat{i}', (dx + 0.25, dy, 0.753), 0.15, 0.03, r.choice((M['ink'], M['oak'])), n=12)
            cyl(f'hatc{i}', (dx + 0.25, dy, 0.78), 0.09, 0.1, r.choice((M['ink'], M['oak'])), n=12)
    if after:
        box('floor_sheet', (0.2, -1.5, 0.003), (0.21, 0.27, 0.002), M['paper'], rot=0.6)


# ================================================================== the corridor
def build_corridor(doors=True):
    X, Y0, Y1, H = 1.8, 11.4, 39.0, 4.6
    tile_img = os.path.join(TEX, 'tiles.png')
    fl = box('co_floor', (0, (Y0 + Y1) / 2, -0.05), (2 * X, Y1 - Y0, 0.1), img_mat('co_tiles', tile_img, rough=0.5))
    uv_planar(fl, ('x', 'y'), 1 / 1.35)
    box('co_ceiling', (0, (Y0 + Y1) / 2, H + 0.12), (2 * X + 0.6, Y1 - Y0, 0.08), M['beam'])
    for k in range(int((Y1 - Y0) / 1.2)):
        box(f'co_beamk{k}', (0, Y0 + 0.6 + 1.2 * k, H - 0.1), (2 * X, 0.16, 0.22), M['beam'])
    # west wall: cream plaster, brown dado, pilasters every 3.6, doors at 19 (gendarmes, moved to 21.0: see NOTES) and 30
    box('co_wallW', (-X - 0.15, (Y0 + Y1) / 2, H / 2), (0.3, Y1 - Y0, H), M['corr_wall'])
    box('co_dado', (-X + 0.01, (Y0 + Y1) / 2, 0.5), (0.04, Y1 - Y0, 1.0), M['dado'])
    for k in range(8):
        y = Y0 + 1.8 + 3.6 * k
        box(f'co_pil{k}', (-X + 0.06, y, H / 2), (0.12, 0.45, H), M['corr_wall'], bevel=0.02)
    for k, y in enumerate((20.4, 30.0, 34.0, 25.5)):
        box(f'co_door{k}', (-X + 0.03, y, 1.3), (0.06, 1.2, 2.6), M['mahog'], bevel=0.015)
        box(f'co_doorf{k}', (-X + 0.05, y, 1.35), (0.04, 1.4, 2.75), M['dado'])
        for j in range(2):
            box(f'co_doorp{k}{j}', (-X + 0.07, y, 0.75 + 1.2 * j), (0.02, 0.9, 0.9), M['mahog_d'], bevel=0.02)
    # the gendarmes' doorway at y 21: open (a dark room beyond)
    bpy.data.objects['co_door0'].location.x -= 0.25
    bpy.data.objects['co_door0'].rotation_euler.z = math.radians(70)
    # east side: arcade of 7 arched openings with green louvred shutters, fanlights, courtyard wall + sky beyond
    global LEAVES
    LEAVES = []
    for k in range(7):
        y = Y0 + 1.8 + 3.6 * k + 0.0
        w, spring = 1.9, 3.0
        r = w / 2
        box(f'co_pierE{k}', (X + 0.2, y + 1.8, H / 2), (0.4, 3.6 - w, H), M['corr_wall'])
        outline = [(r, spring)] + arch_pts(0, spring, r)[1:-1] + [(-r, spring), (-r, H), (r, H)]
        ob = poly_wall(f'co_span{k}', outline, 0.4, M['corr_wall'])
        ob.rotation_euler = (0, 0, math.pi / 2)
        ob.location = (X + 0.4, y, 0)
        arched_frame(f'co_fan{k}', Vector((X + 0.25, y, 0)), w, spring, math.pi / 2, -1, M['frame'], M['glass'])
        for side in (-1, 1):
            hinge = (X + 0.05, y + side * r)
            yaw0 = math.pi / 2 * (1 if side < 0 else -1)
            ang = R.uniform(55, 80)
            yaw = yaw0 + math.radians(ang) * side
            lf = shutter_leaf(f'co_sh{k}_{side}', hinge, yaw, w=0.95, h=2.95, z0=0.02, slats=24, mat=M['shutter'])
            own(lf)
            LEAVES.append((lf, yaw))
        box(f'co_sill{k}', (X + 0.2, y, 0.06), (0.45, w, 0.12), M['cream'])
    box('co_pierE_start', (X + 0.2, Y0 + 0.0 + 0.4, H / 2), (0.4, 0.8, H), M['corr_wall'])
    box('court_wall', (X + 6.0, 25, 1.5), (0.3, 40, 3.0), M['court'])      # low, so the 30-degree sun clears it
    box('court_band', (X + 5.84, 25, 2.2), (0.02, 40, 0.5), M['pink'])
    box('court_floor', (X + 3, 25, -0.06), (6, 40, 0.1), M['stone'])
    box('court_sky', (X + 9, 25, 10), (0.2, 60, 14), M['sky_in']).visible_shadow = False
    # the south end: the main doors from the corridor side (closed), fanlight, fire bucket, iron drop bar
    box('co_endwall_l', (-1.5, Y0 - 0.2, H / 2), (0.6, 0.4, H), M['corr_wall'])
    box('co_endwall_r', (1.5, Y0 - 0.2, H / 2), (0.6, 0.4, H), M['corr_wall'])
    box('co_endwall_top', (0, Y0 - 0.2, (5.4 + H) / 2), (2.4, 0.4, H - 5.4), M['corr_wall'])
    global DOORS
    if doors:
        DOORS = {}
        for sx in (-1, 1):
            DOORS[sx] = door_leaf(f'door_{"E" if sx > 0 else "W"}', (sx * 1.2, 11.2), sx)
    arched_frame('co_fanN', Vector((0, 11.25, 0)), 2.4, 4.2, 0.0, 1, M['frame'], M['glass'])
    cyl('bucket', (-1.55, Y0 + 0.4, 1.0), 0.13, 0.3, M['bucket'], r2=0.15)
    box('bucket_hook', (-1.72, Y0 + 0.4, 1.38), (0.04, 0.04, 0.12), M['iron'])
    box('bench_co', (-1.5, 24.0, 0.45), (0.45, 1.8, 0.06), M['oak'], bevel=0.01)
    box('bench_co_b', (-1.72, 24.0, 0.75), (0.05, 1.8, 0.55), M['oak'])
    cyl('palm_pot', (-1.35, 30.9, 0), 0.25, 0.55, M['pot'], r2=0.3)
    for k in range(7):
        ob = box(f'palm_lf{k}', (-1.35, 30.9, 1.1), (0.08, 0.9, 0.02), M['green_leaf'])
        ob.rotation_euler = (math.radians(35), 0, math.radians(k * 51))
    box('notice', (-X + 0.02, 27.7, 1.7), (0.02, 0.5, 0.65), M['paper'])
    if doors:
        build_dropbar()


def build_dropbar():
    """the wrought-iron drop bar on the corridor face of the doors at 1.15 m: pivot pin on the east leaf, U-keeper on the
    west leaf (children of the leaves so they move with them)"""
    global BAR
    y = 11.25
    pin = cyl('bar_pin', (0.45, y + 0.02, 1.13), 0.022, 0.06, M['iron'], n=8)
    pin.rotation_euler = (math.pi / 2, 0, 0)
    BAR = bpy.data.objects.new('bar_pivot', None)
    link(BAR)
    BAR.location = (0.45, y + 0.045, 1.15)
    bar = box('dropbar', (0, 0, 0), (0.9, 0.015, 0.04), M['iron'], bevel=0.004)
    bar.data.transform(Matrix.Translation((-0.42, 0, 0)))
    bar.parent = BAR
    bar.location = (0, 0, 0)
    for e in (-1, 1):                                    # a forged U-staple keeper (round bar) on a small plate
        cyl(f'keeper{e}', (-0.35 + e * 0.04, y + 0.035, 1.07), 0.009, 0.09, M['iron'], n=8)
    kb = cyl('keeper_b', (0, 0, 0), 0.009, 0.08, M['iron'], n=8)
    kb.rotation_euler = (0, math.pi / 2, 0)
    kb.location = (-0.35, y + 0.035, 1.07)
    box('keeper_plate', (-0.35, y + 0.01, 1.09), (0.13, 0.008, 0.08), M['iron'], bevel=0.003)
    box('catchplate', (0.45, y + 0.012, 1.15), (0.12, 0.006, 0.16), M['iron'])
    BAR.rotation_euler = (0, math.radians(-80), 0)      # raised (free end up)


def build_exterior():
    cr = surf('ex_cream', '#ece3cf', blot=0.08, grime=0.2, grime_h=0.8, streak=0.15, facet=0.05)
    cr2 = surf('ex_cream2', '#e3d8bf', blot=0.06, dust_top=0.05)
    sh = M['shutter']
    W, D = 34.0, 6.0
    box('ex_body', (0, 3.0, 5.5), (W, D, 11.0), cr)
    box('ex_plinth', (0, 2.9, 0.4), (W + 0.4, D + 0.4, 0.8), surf('ex_plinth', '#bdb39c', grime=0.3, grime_h=0.6))
    for z in (5.4, 10.8):
        box(f'ex_cornice{z}', (0, -0.1, z), (W + 0.6, 0.6, 0.35), cr2, bevel=0.05)
    for z, ylvl in ((5.9, 5.4), (11.3, 10.8)):
        box(f'ex_balrail{z}', (0, -0.25, z + 0.7), (W, 0.3, 0.12), cr2)
        for k in range(int(W / 0.35)):
            if abs(-W / 2 + 0.17 + 0.35 * k) < 4.5 and z < 6:
                continue
            cyl(f'ex_bal{z}_{k}', (-W / 2 + 0.17 + 0.35 * k, -0.25, z), 0.07, 0.7, cr2, n=6, r2=0.05)
    for row, z in enumerate((1.6, 7.0)):
        for k in range(14):
            x = -15.5 + k * 2.4
            if abs(x) < 4.6:
                continue
            box(f'ex_win{row}_{k}', (x, -0.02, z + 1.4), (1.1, 0.1, 2.6), M['frame'])
            for e in (-1, 1):
                ob = box(f'ex_sh{row}_{k}{e}', (x + e * 0.85, -0.12, z + 1.4), (0.55, 0.06, 2.6),
                         surf('ex_shut', '#3d6a52', blot=0.12, facet=0.05))
            box(f'ex_hood{row}_{k}', (x, -0.15, z + 2.9), (1.4, 0.3, 0.15), cr2)
    # portico: four columns over four, pediment with a faded pink tympanum band
    for lvl, (z0, h) in enumerate(((0.8, 4.6), (5.9, 4.9))):
        for k, x in enumerate((-3.3, -1.1, 1.1, 3.3)):
            cyl(f'ex_col{lvl}_{k}', (x, -3.0, z0), 0.32, h, cr2, n=14, r2=0.28)
            box(f'ex_colcap{lvl}_{k}', (x, -3.0, z0 + h), (0.8, 0.8, 0.25), cr2)
            box(f'ex_colbase{lvl}_{k}', (x, -3.0, z0 + 0.12), (0.8, 0.8, 0.25), cr2)
    box('ex_portfloor', (0, -1.6, 5.55), (8.8, 3.6, 0.3), cr2)
    box('ex_portroof', (0, -1.6, 11.0), (9.2, 3.8, 0.5), cr2)
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in ((-4.8, -3.5, 11.25), (4.8, -3.5, 11.25), (0, -3.5, 13.4), (-4.8, 0.3, 11.25),
                                    (4.8, 0.3, 11.25), (0, 0.3, 13.4))]
    for f in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
        bm.faces.new([vs[i] for i in f])
    bm_ob('ex_pediment', bm, cr2)
    box('ex_tymp', (0, -3.52, 11.9), (6.0, 0.02, 0.5), M['pink'])
    box('ex_door', (0, -0.05, 2.5), (1.8, 0.1, 3.4), M['mahog'])
    for k in range(5):
        box(f'ex_step{k}', (0, -3.9 - 0.35 * k + 1.0, 0.8 - 0.16 * (k + 1) + 0.08), (8.0 + 0.6 * k, 0.36, 0.16), cr2)
    box('ex_belv', (0, 2.5, 12.2), (3.2, 3.2, 2.4), cr)
    box('ex_belv_roof', (0, 2.5, 13.5), (3.6, 3.6, 0.25), cr2)
    global EXFLAG
    EXFLAG = flag_cloth('ex_flag', (0, 2.5, 13.6), 5.5)
    # (polish r3) Port-au-Prince around the building: the square, a street with ruts across the foreground, iron railings
    # and gate piers round the grounds, neighbouring two-storey galleried houses and garden walls, palms and mango trees,
    # layered hand-sculpted ridges behind the city with distance haze, a banded designed sky
    rp = random.Random(5)
    gr = surf('ex_ground', '#c9a978', rough=0.95, blot=0.16, facet=0.06)
    g = box('ex_square', (0, -30, -0.05), (220, 160, 0.1), gr)
    box('ex_grounds', (0, -6, 0.004), (44, 9.0, 0.02), surf('ex_gravel', '#d8c7a0', blot=0.12, facet=0.05))
    road = surf('ex_road', '#b8946a', rough=0.95, blot=0.22, facet=0.07, streak=0.12)
    box('ex_street', (0, -16.5, 0.006), (200, 7.0, 0.02), road)                 # the street in front of the railing
    for k in range(3):                                                          # cart ruts
        box(f'ex_rut{k}', (0, -15.6 - 0.9 * k, 0.012), (200, 0.16, 0.01), surf('ex_rutm', '#94744f', facet=0.0))
    box('ex_street_side', (-32, -40, 0.006), (7.0, 50, 0.02), road)           # a side street running into the square
    for e in (-1, 1):
        box(f'ex_path{e}', (e * 16, -32, 0.008), (2.6, 24, 0.02), surf('ex_pathm', '#e0d2b4', blot=0.08))
    # railings: stone plinth, iron bars, gate piers with urns, the gate open at the centre
    ir = surf('ex_iron', '#2a2a2c', rough=0.5, blot=0.1)
    for e in (-1, 1):
        x0, x1 = e * 3.0, e * 22.0
        L = abs(x1 - x0)
        xc = (x0 + x1) / 2
        box(f'ex_rail_plinth{e}', (xc, -12.2, 0.25), (L, 0.4, 0.5), surf('ex_plinth2', '#cfc4aa', grime=0.3, grime_h=0.5), bevel=0.03)
        box(f'ex_rail_top{e}', (xc, -12.2, 1.75), (L, 0.06, 0.05), ir)
        bm = bmesh.new()
        for k in range(int(L / 0.16)):
            bm_box(bm, (min(x0, x1) + 0.08 + 0.16 * k, -12.2, 1.12), (0.025, 0.025, 1.3))
            bm_box(bm, (min(x0, x1) + 0.08 + 0.16 * k, -12.2, 1.82), (0.04, 0.04, 0.09))
        bm_ob(f'ex_bars{e}', bm, ir)
        for x in (x0, x0 + e * 9.5, x1):
            box(f'ex_pier{e}{x}', (x, -12.2, 1.2), (0.7, 0.7, 2.4), M['cream'], bevel=0.04)
            box(f'ex_piercap{e}{x}', (x, -12.2, 2.47), (0.85, 0.85, 0.14), M['cream'], bevel=0.03)
            cyl(f'ex_urn{e}{x}', (x, -12.2, 2.54), 0.22, 0.45, M['cream'], n=10, r2=0.12)
    # neighbouring buildings: galleried two-storey houses along the street and the square's sides, tiled hip roofs
    roofs = [surf('ex_roof_a', '#9a5a3e', blot=0.14, facet=0.08), surf('ex_roof_b', '#7d6656', blot=0.14, facet=0.08)]
    walls = ['#e8d2b0', '#d8c3a5', '#e3c9a8', '#cfd6c8', '#e9dcc2', '#d9b9a0']
    houses = [(-42, -6, 0), (-56, -8, 0), (-70, -10, 0), (40, -6, 0), (54, -7, 0), (68, -9, 0),
              (-40, -34, 90), (-40, -48, 90), (-40, -62, 90), (44, -40, -90), (44, -56, -90)]
    for i, (x, y, rot) in enumerate(houses):
        house(f'ex_house{i}', (x, y), rot, rp, surf(f'ex_hw{i}', walls[i % len(walls)], blot=0.12, grime=0.25, grime_h=0.7,
                                                         streak=0.15, facet=0.06), roofs[i % 2], ir)
    for e in (-1, 1):                                    # garden walls between the building and its neighbours
        box(f'ex_gwall{e}', (e * 27.5, 2.0, 1.3), (11.0, 0.4, 2.6), surf('ex_gw', '#d6c6a6', blot=0.15, grime=0.3, grime_h=1.0,
                                                                        facet=0.06), bevel=0.04)
    # palms and broadleaf (mango) trees in the grounds, along the street and over the walls
    for k, (x, y, h) in enumerate(((-13.5, -9.0, 11), (21.5, -9.5, 12), (-17, -8.5, 13), (18, -8.0, 10.5), (-25, -10, 12),
                                   (26, -10.5, 13.5), (-28, -20, 11), (31, -21, 12.5), (-38, -44, 14), (35, -33, 11))):
        palm(f'ex_palm{k}', (x + rp.uniform(-0.5, 0.5), y), h, rp.uniform(-0.12, 0.12))
    for k, (x, y, r) in enumerate(((-31, 4.0, 4.5), (33, 3.5, 5.0), (-47, -1, 4.0), (60, -1, 4.5), (-36, -26, 3.8),
                                   (39, -26, 4.2), (-14, 9, 5.0), (15, 9, 5.0))):
        tree(f'ex_tree{k}', (x, y), r, rp)
    # hills that read as hills: three layered ridgelines (summed waves, hand-tuned), each further, bluer and paler
    for k, (dist, hmax, col, seed) in enumerate(((110, 42, '#6f8d68', 1), (180, 75, '#8da58a', 2), (270, 115, '#a9bcae', 3))):
        ridge(f'ex_ridge{k}', dist, hmax, col, seed)
    world.mist_settings.start, world.mist_settings.depth = 60, 260
    for k in range(7):                                    # designed sky: cream cumulus shapes as layered flat cards
        cloud(f'ex_cloud{k}', (-160 + k * 55 + rp.uniform(-10, 10), 330 + rp.uniform(0, 40), 62 + rp.uniform(-6, 30)),
              rp.uniform(22, 40), rp)
    return g


def house(name, xy, rot, rp, wm, rm, ir):
    """a Port-au-Prince two-storey house: rendered walls, a wooden upper gallery on posts with a rail, tall shuttered
    openings, a tiled hip roof (generic 1910s, no particular building)"""
    W, D, H = rp.uniform(9, 12), rp.uniform(7, 9), rp.uniform(6.8, 7.8)
    root = link(bpy.data.objects.new(name, None))
    root.location = (xy[0], xy[1], 0)
    root.rotation_euler = (0, 0, math.radians(rot))
    parts = [box(name + '_body', (0, D / 2, H / 2), (W, D, H), wm)]
    bm = bmesh.new()                                     # hip roof
    o = 0.6
    vs = [bm.verts.new(v) for v in ((-W / 2 - o, -o, H), (W / 2 + o, -o, H), (W / 2 + o, D + o, H), (-W / 2 - o, D + o, H),
                                    (-W / 2 + D / 2, D / 2, H + D * 0.42), (W / 2 - D / 2, D / 2, H + D * 0.42))]
    for f in ((0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)):
        bm.faces.new([vs[i] for i in f])
    parts.append(bm_ob(name + '_roof', bm, rm))
    shut = surf('ex_hshut', rp.choice(('#3d6a52', '#5a7a8c', '#7a4a32')), blot=0.12, facet=0.05)
    n = int(W / 2.0)
    for k in range(n):
        x = -W / 2 + (k + 0.5) * W / n
        for z in (1.6, 5.1):
            parts.append(box(f'{name}_door{k}{z}', (x, -0.03, z - 0.2), (0.95, 0.08, 2.4), shut))
    parts.append(box(name + '_gal', (0, -1.1, 3.5), (W + 0.2, 2.2, 0.15), M['oak']))            # gallery floor
    parts.append(box(name + '_galroof', (0, -1.15, H - 0.4), (W + 0.4, 2.4, 0.1), rm))
    for k in range(n + 1):
        x = -W / 2 + k * W / n
        parts.append(box(f'{name}_post{k}', (x, -2.1, H / 2 - 0.2), (0.14, 0.14, H - 0.4), M['frame']))
    parts.append(box(name + '_galrail', (0, -2.15, 4.4), (W, 0.06, 0.08), M['frame']))
    for k in range(int(W / 0.25)):
        parts.append(box(f'{name}_bal{k}', (-W / 2 + 0.12 + 0.25 * k, -2.15, 3.98), (0.04, 0.04, 0.8), M['frame']))
    for p_ in parts:
        p_.parent = root
    return root


def tree(name, xy, r, rp):
    x, y = xy
    cyl(name + '_trunk', (x, y, 0), r * 0.09, r * 0.9, surf('ex_bark', '#5a4a3a', blot=0.12), n=8)
    lm = surf(f'ex_mango{rp.randint(0, 2)}', rp.choice(('#3f6a3a', '#4a7340', '#36603a')), blot=0.15, facet=0.12)
    for k in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r * rp.uniform(0.45, 0.7),
                                              location=(x + rp.uniform(-r, r) * 0.6, y + rp.uniform(-r, r) * 0.5,
                                                        r * 0.9 + rp.uniform(0, r * 0.7)))
        o = bpy.context.active_object
        o.name = f'{name}_c{k}'
        o.data.materials.append(lm)
        LIFE_FRONDS.append(o) if k == 0 else None


def ridge(name, dist, hmax, hexc, seed):
    """a hand-sculpted ridgeline: a strip of faceted peaks and saddles (summed sines with hand-picked phases), extruded
    back into the haze; its colour already carries the distance haze (further = bluer, paler)"""
    r = random.Random(seed)
    xs = [-400 + 12 * i for i in range(68)]
    ph = [r.uniform(0, 6.28) for _ in range(3)]
    def hgt(x):
        v = 0.55 + 0.25 * math.sin(x / 47 + ph[0]) + 0.15 * math.sin(x / 19 + ph[1]) + 0.08 * math.sin(x / 7.3 + ph[2])
        return max(0.08, v) * hmax
    bm = bmesh.new()
    front = [bm.verts.new((x, dist, 0)) for x in xs]
    crest = [bm.verts.new((x + r.uniform(-3, 3), dist + 20, hgt(x) + r.uniform(-2, 2))) for x in xs]
    back = [bm.verts.new((x, dist + 60, hgt(x) * 0.6)) for x in xs]
    for i in range(len(xs) - 1):
        bm.faces.new((front[i], front[i + 1], crest[i + 1], crest[i]))
        bm.faces.new((crest[i], crest[i + 1], back[i + 1], back[i]))
    ob = bm_ob(name, bm, surf(name + '_m', hexc, blot=0.10, facet=0.14))
    return ob


def palm(name, xy, h, lean):
    x, y = xy
    seg = 6
    bm = bmesh.new()
    for i in range(seg):
        z0, z1 = h * i / seg, h * (i + 1) / seg
        dx0, dx1 = lean * z0 * z0 / h, lean * z1 * z1 / h
        r = 0.28 - 0.1 * i / seg
        bm_box(bm, (x + (dx0 + dx1) / 2, y, (z0 + z1) / 2), (r, r, z1 - z0 + 0.05))
    trunk = bm_ob(name + '_trunk', bm, surf('ex_trunk', '#8a8172', blot=0.1, joints={'axis': 'z', 'every': 0.35}))
    tx = x + lean * h
    for k in range(9):
        a = k * 2 * math.pi / 9 + 0.3
        ob = box(f'{name}_f{k}', (tx + 1.6 * math.cos(a), y + 1.6 * math.sin(a), h - 0.4), (3.4, 0.5, 0.04),
                 surf('ex_frond', '#3f6a3a', blot=0.12, facet=0.06))
        ob.rotation_euler = (0, math.radians(25), a)
        LIFE_FRONDS.append(ob)


LIFE_FRONDS = []


def cloud(name, c, s, rp):
    m = emat('ex_cloudm', '#f1e6cf', 1.1)
    for k in range(5):
        cyl(f'{name}_{k}', (c[0] + rp.uniform(-s, s) * 0.8, c[1], c[2] + rp.uniform(-0.2, 0.3) * s), s * rp.uniform(0.3, 0.55),
            0.5, m, n=10).rotation_euler = (math.pi / 2, 0, 0)


def flag_cloth(name, c, h):
    x, y, z = c
    cyl(name + '_pole', (x, y, z), 0.07, h, M['iron'])
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=12, size=1.0)
    fl = bpy.context.active_object
    fl.name = name
    fl.scale = (2.4, 1.5, 1)
    bpy.ops.object.transform_apply(scale=True)
    fl.rotation_euler = (math.pi / 2, 0, 0)
    fl.location = (x + 1.22, y, z + h - 0.8)
    img = os.path.join(TEX, 'flag.png')
    m = img_mat('ex_flagm', img, rough=0.8)
    fl.data.materials.append(m)
    uv_planar(fl, ('x', 'z'), 1.0)
    me = fl.data
    ul = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            ul[li].uv = (v.x / 2.4 + 0.5, v.y / 1.5 + 0.5)
    # travelling wave: a displace modifier driven by an animated texture offset (full wind)
    tex = bpy.data.textures.new('flagwave', 'WOOD')
    tex.wood_type, tex.noise_basis_2 = 'BANDS', 'SIN'
    tex.turbulence = 0.0
    em = link(bpy.data.objects.new('flagwave_empty', None))
    em.location = (x, y, 0)
    md = fl.modifiers.new('wave', 'DISPLACE')
    md.texture, md.texture_coords, md.texture_coords_object = tex, 'OBJECT', em
    md.direction, md.strength, md.mid_level = 'Z', 0.22, 0.5
    for f in range(0, N, 1):
        em.location.x = x - f * 0.09
        em.keyframe_insert('location', index=0, frame=f)
    return fl


# ================================================================== the camera
camd = bpy.data.cameras.new('cam')
cam = link(bpy.data.objects.new('cam', camd))
sc.camera = cam
camd.sensor_width = 36.0
camd.clip_start = 0.05
camd.clip_end = 600
camd.dof.use_dof = True


def look_rot(pos, tgt, roll=0.0):
    q = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y')
    e = q.to_euler()
    if roll:
        e.rotate_axis('Z', roll)
    return e


CAMP = {}


def bake_camera(fn):
    """fn(f) -> (pos, target, lens, focus distance, fstop)"""
    frames = list(range(N))
    locs, rots, lens, foc = [], [], [], []
    prev = None
    for f in frames:
        p, t, L, fd, fs = fn(f)
        e = look_rot(p, t)
        if prev is not None:
            e.make_compatible(prev)
        prev = e
        locs.append(tuple(p))
        rots.append(tuple(e))
        lens.append(L)
        foc.append(fd)
        CAMP[f] = Vector(p)
    camd.dof.aperture_fstop = fs
    bake_vec(cam, 'location', frames, locs, interp='LINEAR')
    bake_vec(cam, 'rotation_euler', frames, rots, interp='LINEAR')
    bake(camd, 'lens', 0, frames, lens, interp='LINEAR')
    bake(camd, 'dof.focus_distance', 0, frames, foc, interp='LINEAR')


def drift(f, amp=0.004, deg=0.15, seed=1.0):
    t = f / FPS
    return Vector((amp * math.sin(t * 0.9 + seed), amp * math.sin(t * 0.7 + 2 * seed), amp * 0.6 * math.sin(t * 1.1 + seed)))


def cam_at(f):
    return CAMP[min(max(f, 0), N - 1)]


# ================================================================== life: motes, shutters breathing, birds
def motes(name, c, size, count, drift_v=(0.02, 0.0, 0.035), big=False):
    """dust in a shaft: particles (2-4 mm quads, cream) emitted inside a slanted box laid along the sun's ray; the whole
    cloud drifts slowly (the emitter is keyed)"""
    if not LIFE:
        return
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=c)
    em = bpy.context.active_object
    em.name = name
    em.scale = size
    em.rotation_euler = SHAFT_ROT
    em.hide_render = True
    mq = mesh_ob(name + '_q', [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)],
                 emat('mote', '#fff2d8', 1.2))
    mq.hide_render = False
    mq.location = (0, 0, -100)
    ps = em.modifiers.new('ps', 'PARTICLE_SYSTEM').particle_system
    pset = ps.settings
    pset.count = count
    pset.frame_start, pset.frame_end, pset.lifetime = -10, -9, 100000
    pset.emit_from = 'VOLUME'
    pset.physics_type = 'NO'
    pset.render_type = 'OBJECT'
    pset.instance_object = mq
    pset.particle_size = 0.0015 if not big else 0.0035
    pset.size_random = 0.6
    pset.use_rotation_instance = False
    em.show_instancer_for_render = False
    ps.seed = hash(name) % 1000
    for f in (0, N - 1):
        em.location = Vector(c) + Vector(drift_v) * (f / FPS)
        em.keyframe_insert('location', frame=f)
    for fc in em.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'


def breathe_leaves(amp=2.5):
    if not LIFE:
        return
    frames = list(range(0, N, 2))
    for i, (lf, yaw) in enumerate(LEAVES):
        per, ph = 4 + (i * 0.37) % 3, i * 1.7
        bake(lf, 'rotation_euler', 2, frames,
             [yaw + math.radians(amp) * math.sin(2 * math.pi * f / FPS / per + ph) for f in frames], 'LINEAR')


def shutter_tick(f0=70):
    if not LIFE or not LEAVES:
        return
    lf, yaw = LEAVES[1]
    fc = lf.animation_data.action.fcurves.find('rotation_euler', index=2) if lf.animation_data else None
    if fc:
        for k in fc.keyframe_points:
            if f0 <= k.co[0] <= f0 + 2:
                k.co[1] += math.radians(0.3) * (1 if k.co[0] == f0 else -0.4)


def paper_breeze():
    """the loose sheets nearest the east windows lift at a corner in one gusting wind (matched to the shutters)"""
    if not LIFE:
        return
    sheets = [o for o in bpy.data.objects if o.name.startswith('sheet') and o.location.x > 3.0][:8]
    frames = list(range(0, N, 2))
    for i, o in enumerate(sheets):
        o.data = o.data.copy()
        for v in o.data.vertices:                         # pivot on the inner edge: the outer corner lifts
            v.co.x += 0.105
        o.location.x -= 0.105 * math.cos(o.rotation_euler.z)
        o.location.y -= 0.105 * math.sin(o.rotation_euler.z)
        ph = i * 0.9
        vals = [math.radians(-4.0) * max(0, math.sin(2 * math.pi * f / FPS / 6.0 + ph)) ** 3 for f in frames]
        bake(o, 'rotation_euler', 1, frames, vals, 'LINEAR')


def birds(paths):
    """small dark bird cards crossing bright openings: [(p0, p1, f0, frames)]"""
    if not LIFE:
        return
    m = surf('bird', '#2a2622', facet=0.0, blot=0.0)        # (a surface: it casts the shadow that crosses the shaft)
    for i, (p0, p1, f0, n) in enumerate(paths):
        ob = mesh_ob(f'bird{i}', [(-0.2, 0.05, 0.03), (0, 0, -0.03), (0.2, 0.05, 0.03), (0, -0.08, 0.0)], [(0, 1, 3), (1, 2, 3)], m)
        fr = [0, f0, f0 + n, N]
        ob.hide_render = True
        bake(ob, 'hide_render', 0, fr, [1, 0, 1, 1])
        p0, p1 = Vector(p0), Vector(p1)
        frames = list(range(f0, min(N, f0 + n + 1)))
        bake_vec(ob, 'location', frames, [tuple(p0.lerp(p1, (f - f0) / n) + Vector((0, 0, 0.1 * math.sin(f * 0.8)))) for f in frames])
        bake(ob, 'scale', 2, frames, [1 if (f // 2) % 2 else -0.4 for f in frames])
        ob.rotation_euler = (0, 0, math.atan2(p1.y - p0.y, p1.x - p0.x))


def haze(name, lo, hi, dens, aniso=0.5, col=(1.0, 0.92, 0.80)):
    if NOVOL:
        return None
    c = [(a + b) / 2 for a, b in zip(lo, hi)]
    s = [b - a for a, b in zip(lo, hi)]
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=c)
    hz = bpy.context.active_object
    hz.name = name
    hz.scale = s
    vm = bpy.data.materials.new(name)
    vm.use_nodes = True
    vt = vm.node_tree
    for n_ in list(vt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            vt.nodes.remove(n_)
    pv = vt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value = dens
    pv.inputs['Anisotropy'].default_value = aniso
    pv.inputs['Color'].default_value = col + (1.0,)
    vt.links.new(pv.outputs['Volume'], vt.nodes['Material Output'].inputs['Volume'])
    hz.data.materials.append(vm)
    hz.visible_shadow = False
    return hz


SHAFT_ROT = (0, 0, 0)
LEAVES, DOORS, BAR, EXFLAG = [], {}, None, None


def set_door(sx, frames, angles_deg):
    """door leaf sx (+1 east / -1 west) opening angle (0 shut, 95 open into the room) per frame"""
    d = DOORS[sx]
    bake(d, 'rotation_euler', 2, frames, [math.radians(a) * sx for a in angles_deg], 'LINEAR')


# ================================================================== build the space
ee = sc.eevee
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '24'))
ee.use_gtao = True
ee.gtao_distance, ee.gtao_factor = 1.6, 1.4
ee.use_soft_shadows = True
ee.shadow_cube_size = '1024'
ee.shadow_cascade_size = '4096'
ee.use_shadow_high_bitdepth = True
ee.use_bloom = True
ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = 0.9, 0.06, 5.0
ee.use_volumetric_lights = True
ee.use_volumetric_shadows = True
ee.volumetric_tile_size = '4'
ee.volumetric_samples = 48
ee.volumetric_end = 40.0
sc.render.use_motion_blur = not os.environ.get('NOMB')
ee.motion_blur_shutter = 0.5
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = SCALE
sc.render.film_transparent = False

if SPACE == 'ch':
    build_chamber()
    dress_desks(after=AFTER)
    az = 98 if AFTER else 92
    if CAMN == 's11_16':
        az = 104
    sd = aim_sun(34, az, 6.0)
    SHAFT_ROT = (-sd).to_track_quat('Z', 'Y').to_euler()
    bg.inputs['Color'].default_value = (0.38, 0.40, 0.56, 1)
    bg.inputs['Strength'].default_value = 0.9
    for k, y in enumerate((-6.5, 0.0, 6.5)):              # warm bounce where each shaft lands, cool sky fill west
        area(f'bounce{k}', (2.0, y, 0.05), (0, 0, 0), 2.5, 60, (1.0, 0.8, 0.6), 3.5)
        area(f'skyfill{k}', (-8.6, y, 3.0), (0, math.radians(-90), 0), 1.8, 40, (0.75, 0.82, 1.0), 4.0)
    area('bounce_ceiling', (0, 0, 8.0), (math.pi, 0, 0), 12, 120, (1.0, 0.86, 0.7), 18)
    dens = (0.015 if AFTER else 0.012) * float(os.environ.get('HAZEK', '2.0'))   # x2: the spec values read too thin in EEVEE
    haze('chamber_haze', (-7.9, -10.9, 0.0), (7.9, 10.9, 8.4), dens)
    if CAMN == 's11_16':
        haze('chamber_haze_low', (-7.9, -10.9, 0.0), (7.9, 10.9, 1.0), -0.003)
    if CAMN in ('s11_03', 's11_03b', 's11_10'):
        haze('door_wedge', (-1.5, 8.0, 0.0), (1.5, 11.0, 4.5), 0.006)
    # light from the corridor through the doorway (the wedge): a warm area light in the corridor facing south
    if CAMN in ('s11_03', 's11_03b', 's11_10'):
        build_corridor(doors=False)
        for k in range(5):
            area(f'cofill{k}', (1.5, 13.2 + 3.6 * k, 2.0), (0, math.radians(-90), 0), 1.6, 45, (0.78, 0.84, 1.0), 3.0)
    if CAMN in ('s11_03', 's11_03b', 's11_10'):
        DOORLIGHT = area('door_light', (0, 13.4, 3.2), (math.radians(-62), 0, 0), 2.6, 2600 if CAMN == 's11_03' else 1100, (1.0, 0.9, 0.75), 4.0)   # aimed into the room (the wedge)
    sun.data.volume_factor = 1.3
    for k, y in enumerate((-6.5, 0.0, 6.5)):
        motes(f'motes{k}', (2.5, y - 0.5, 2.6), (6.0, 1.6, 2.6), 900 if k != 1 else 1400)
elif SPACE == 'corr':
    build_corridor()
    sd = aim_sun(30, 92, 5.0)
    SHAFT_ROT = (-sd).to_track_quat('Z', 'Y').to_euler()
    bg.inputs['Color'].default_value = (0.52, 0.56, 0.74, 1)
    bg.inputs['Strength'].default_value = 0.7
    for k in range(7):
        area(f'courtfill{k}', (2.4, 13.2 + 3.6 * k, 2.0), (0, math.radians(-90), 0), 1.6, 45, (0.78, 0.84, 1.0), 3.0)
    area('co_bounce', (0, 25, 0.05), (0, 0, 0), 2.5, 160, (1.0, 0.82, 0.62), 26)
    haze('corridor_haze', (-1.8, 11.4, 0), (1.8, 39, 4.6), 0.008, 0.45)
    sun.data.volume_factor = 1.0
    motes('motes_co', (0.4, 20, 1.4), (2.6, 18, 2.4), 2500, drift_v=(0.0, 0.02, 0.03))
else:
    build_exterior()
    aim_sun(48, 232, 4.4)
    bg.inputs['Color'].default_value = srgb('#b9d3cf') + (1,)
    bg.inputs['Strength'].default_value = 1.0
    wt = world.node_tree                                  # the camera sees a banded sky; the light stays the flat colour
    lp = wt.nodes.new('ShaderNodeLightPath')
    tc = wt.nodes.new('ShaderNodeTexCoord')
    sp_ = wt.nodes.new('ShaderNodeSeparateXYZ')
    wt.links.new(tc.outputs['Window'], sp_.inputs[0])
    rmp = wt.nodes.new('ShaderNodeValToRGB')
    wt.links.new(sp_.outputs['Y'], rmp.inputs[0])
    els = rmp.color_ramp.elements
    els[0].position, els[0].color = 0.35, srgb('#efe3c8') + (1,)
    els[1].position, els[1].color = 1.0, srgb('#8fbcbc') + (1,)
    mid = els.new(0.62)
    mid.color = srgb('#c3d8cf') + (1,)
    rmp.color_ramp.interpolation = 'CONSTANT'             # bands, like the plate's sky
    b2 = wt.nodes.new('ShaderNodeBackground')
    wt.links.new(rmp.outputs['Color'], b2.inputs['Color'])
    mx = wt.nodes.new('ShaderNodeMixShader')
    wt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
    wt.links.new(bg.outputs[0], mx.inputs[1])
    wt.links.new(b2.outputs[0], mx.inputs[2])
    wt.links.new(mx.outputs[0], wt.nodes['World Output'].inputs['Surface'])
    ee.use_volumetric_lights = False

LK = {'__name__': 'look'}
exec(compile(open(os.path.join(ROOT, 'ep1', 'blender', 'look.py'), encoding='utf-8').read(), 'look.py', 'exec'), LK)
LK['bevels']()
for lt in bpy.data.lights:
    lt.use_contact_shadow = True
    lt.contact_shadow_distance = 0.2
    lt.contact_shadow_thickness = 0.12

# ================================================================== shots
DIMG = os.path.join(TEX, 'decree.png')
OFF = 'ep4_officer'
GEN = 'ep4_gendarme'
LA, LB = 'ep4_lawmaker_a', 'ep4_lawmaker_b'
V = 1.32                                     # the officer's pace (2 x 0.66 m stride per 24 frames at HOLD 4)
STEP_BACK = 0.33                              # 1-2-3-2 back walk: one drawing per half stride
STEP6 = 0.22                                  # 6-frame cycles: 2 strides / 6
SWAPS = set()                                 # frames with card swaps (48 samples in move mode)
LOG = []


def officer_cells(st):
    return st['walk_away'], st['walk_away34']


MEN_ALL = ['ep4_lawmaker_a', 'ep4_lawmaker_b', 'ep4_lawmaker_c', 'ep4_lawmaker_d', 'ep4_lawmaker_e']


def has_groups(name, groups=('pa', 'pe')):
    d = os.path.join(SPR, 'c_' + name, 'set.json')
    if not os.path.exists(d):
        return False
    pb = json.load(open(d, encoding='utf-8')).get('pose_bearings', {})
    return all(g in pb for g in groups)


MEN = [m for m in MEN_ALL if has_groups(m)] or [LA]
ASSIGN = {}


def assign_men():
    """(polish r3) every seat gets one of the five men; no two neighbours in a row are the same man, and a seat differs
    from the seat behind it where possible"""
    r = random.Random(1917)
    rows = {}
    for s_ in SEATS:
        rows.setdefault((s_[0], s_[1]), []).append(s_)
    prev_row = {}
    for (ri, side) in sorted(rows):
        seats = sorted(rows[(ri, side)], key=lambda q: abs(q[2]))
        last = None
        for k, s_ in enumerate(seats):
            behind = prev_row.get((side, k))
            opts = [m for m in MEN if m != last and m != behind] or [m for m in MEN if m != last] or MEN
            m = r.choice(opts)
            ASSIGN[(s_[2], s_[3])] = m
            prev_row[(side, k)] = m
            last = m


def seated(card, seat, f_frames, cam_pt, turned_at=None, rise=None, tintB=False, name=None, writing=True):
    """a seated lawmaker: pa / pb (head turned) for front-ish views, pe / pf for back views (nearest drawn bearing);
    turned_at: frame he turns his head (to pb / pf); rise: (f_rise, f_stand, standing cell group 'pd'). The man is the
    seat's ASSIGN entry; a group his set lacks falls back to man A."""
    ri, side, x, y, face = seat
    foot = Vector((x, y, 0.0))
    if name is None:
        if not ASSIGN:
            assign_men()
        name = ASSIGN.get((x, y), LA)
    if name != LA:
        card.tint = (1, 1, 1)                     # a real second man needs no tint disguise
    for f in f_frames:
        g = twos(f)
        b = bearing(face, foot, cam_at(g))
        turned = turned_at is not None and g >= turned_at
        if rise and g >= rise[1]:
            grp = 'pd'
        elif rise and g >= rise[0]:
            grp = 'pc'
        elif b < 100:
            grp = 'pb' if turned else 'pa'
        else:
            grp = 'pf' if turned else 'pe'
        pbs = sset(name)[1].get('pose_bearings', {})
        if grp not in pbs:                        # the same man's nearest drawing (never a change of face mid-shot)
            grp = {'pb': 'pa', 'pf': 'pe', 'pd': None}.get(grp, 'pa')
        c, fl, _ = pick(name, face, foot, cam_at(g), grp) if grp else pick(name, face, foot, cam_at(g))
        card.set(f, name, c, fl, foot)


def realise_all():
    for c in CARDS:
        c.realise(cam_at)


def keyed_swaps(card):
    prev = None
    for f in sorted(card.fr):
        k = tuple(s[0] for s in card.fr[f])
        if prev is not None and k != prev:
            SWAPS.add(f)
            SWAPS.add(f + 1)
        prev = k


def decree_follow(card, paper, frames, grip_of, tilt=35.0, behind=0.012, hang=-0.05):
    """the paper on the camera ray through the drawn grip, just behind the card plane (so the drawn fingers are in front),
    every frame; returns the max offset from the grip ray (metres)"""
    locs, rots, worst = [], [], 0.0
    for f in frames:
        st = card.fr[f][0]
        (name, cell, flip), foot, _ = st
        px = grip_of(cell)
        if px is None:
            locs.append(locs[-1] if locs else (0, 0, -50))
            rots.append(rots[-1] if rots else (0, 0, 0))
            continue
        g = card.cell_px_world(f, *px)
        c = cam_at(f)
        ray = (g - c)
        p = c + ray * (1 + behind / ray.length)
        to_c = c - g
        yaw = math.atan2(to_c.y, to_c.x) + math.pi / 2 + math.radians(tilt)
        locs.append(tuple(p + Vector((0, 0, hang))))
        rots.append((0, 0, yaw))
        # offset: distance from the paper's grip edge to the grip ray
        q = p - c
        worst = max(worst, (q - ray.normalized() * q.dot(ray.normalized())).length)
    bake_vec(paper, 'location', frames, locs)
    bake_vec(paper, 'rotation_euler', frames, rots)
    return worst


def officer_grip(cell):
    h = sset(OFF)[1].get('hand', {}).get(cell)
    return h[0] if h else None


# ------------------------------------------------------------------ per-shot staging
def shot_s11_01():
    # officer down the corridor, back to the lens, F1g; two gendarmes fall in behind him (A from the y 21 doorway, B
    # from the arcade bay opposite: see NOTES), the camera booms up so the doors rise over his shoulder
    y0 = 24.8

    def oy(f):
        return y0 - V * twos(f) / FPS

    def camf(f):
        yo = y0 - V * f / FPS
        z = 0.55 + 0.70 * ease_io((f - 96) / 60)
        p = Vector((0.15, yo + 2.4, z)) + drift(f)
        pitch = math.radians(6 - 4 * ease_io((f - 96) / 60))
        t = p + Vector((0, -10, 10 * math.tan(pitch)))
        return p, t, 35, 2.4 + 0.02 * math.sin(f * 0.1), 2.8
    bake_camera(camf)
    st = sset(OFF)[1]
    fa = st['walk_away']
    off = Card('officer', 1.70, breath=(0.0, 1.0))
    frames = list(range(N))
    walk_states(off, OFF, fa, (0, y0, 0), (0, y0 - V * (N - 1) / FPS, 0), 0, N - 1, STEP_BACK, frames, ones=True)
    paper = decree('decree', DIMG)
    worst = decree_follow(off, paper, frames, officer_grip)
    LOG.append(f'decree offset from the grip ray max {worst * 1000:.1f} mm')
    # gendarmes
    ga = Card('gend_A', 1.72, seed=3, breath=(0.0, 1.0))
    gb = Card('gend_B', 1.70, tint=(0.97, 0.97, 0.95), seed=5, breath=(0.0, 1.0))
    gst = sset(GEN)[1]
    for card, p_door, p_out, f_out, f_turn, face_out in ((ga, (-1.5, 20.4), (-0.75, 20.4), 80, 96, 90),
                                                          (gb, (1.55, 20.4), (0.95, 20.4), 84, 98, 270)):
        for f in frames:
            g = twos(f)
            if g < f_out:
                c, fl, _ = pick(GEN, face_out, (*p_door, 0), cam_at(g))
                card.set(f, GEN, c, fl, (*p_door, 0))
            elif g < f_turn - 4:
                # profile step out (ea, drawn facing image-right; mirrored for the walker going image-left)
                u = (g - f_out) / (f_turn - 4 - f_out)
                p = Vector(p_door).lerp(Vector(p_out), u)
                d = (Vector(p_out) - Vector(p_door)).length * u
                cyc = gst['walk_side']
                c = cyc[int(d / STEP6) % len(cyc)]
                # image-right walker seen from the north: heading east = image-left from a camera looking south
                card.set(f, GEN, c, face_out == 90, (*p, 0))
            elif g < f_turn:
                # the facing v3 cross-fade: profile stand -> back (2-3 frames)
                c1, fl1, _ = pick(GEN, face_out, (*p_out, 0), cam_at(g))
                c2, fl2, _ = pick(GEN, 180, (*p_out, 0), cam_at(g))
                a = (g - (f_turn - 4)) / 4
                card.set(f, GEN, c1, fl1, (*p_out, 0), 1 - a)
                card.set(f, GEN, c2, fl2, (*p_out, 0), a)
            else:
                dist = V * 0.98 * (f - f_turn) / FPS            # on ones (glides with the camera)
                p = Vector((p_out[0], p_out[1] - dist))
                cyc = gst['walk_away']
                card.set(f, GEN, cyc[(int(dist / STEP_BACK) + (2 if card is ga else 3)) % len(cyc)], False, (*p, 0))
    birds([((5.5, 30, 3.5), (5.5, 12, 4.2), 30, 70), ((5.5, 14, 3.0), (5.5, 34, 3.6), 130, 60)])


def shot_s11_02():
    # (polish r3) the hand insert, new Flow art: the Marine's firm right hand gripping the folded decree (drawn, seal
    # showing), khaki cuff. 85 mm from the west of his path looking east; the card rides a pivot above the frame (the
    # elbow) so it swings with the walk (+-2.5 degrees, 1 step / 0.5 s, a 1.2 cm bob, on ones); the shuttered arcade
    # behind is soft and bright and its light bars slide across; a shutter-leaf edge wipes the right third at 30-46
    y0 = 26.0

    def camf(f):
        yo = y0 - V * f / FPS
        p = Vector((-0.55, yo, 0.95)) + drift(f, 0.002)
        t = p + Vector((1.0, 0, -0.02))
        push = 0.03 * ease_io(f / N)
        return p + Vector((push * 1.05, 0, 0)), t + Vector((push, 0, 0)), 85, 1.3 - push * 1.05, 2.2
    bake_camera(camf)
    hst = json.load(open(os.path.join(INS, 'set.json')))['cells']['hand_decree']
    img = bpy.data.images.load(os.path.join(INS, 'hand_decree.png'), check_existing=True)
    m = img_mat('hand_insert', img, rough=0.9, alpha=True, emit=0.3)
    W = 0.36                                               # life size: cuff to the letter's far end
    H = W * hst['h'] / hst['w']
    elbow = link(bpy.data.objects.new('elbow', None))
    elbow.parent = cam
    hand = mesh_ob('hand_card', [(-W / 2, -H / 2, 0), (W / 2, -H / 2, 0), (W / 2, H / 2, 0), (-W / 2, H / 2, 0)], [(0, 1, 2, 3)], m)
    ul = hand.data.uv_layers.new()
    for j, l in enumerate(hand.data.loops):
        ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    hand.parent = elbow
    hand.location = (0.0, -0.20, 0.0)                     # the hand hangs 0.20 m below the pivot
    hand.rotation_euler = (0, 0, math.radians(-38))       # forearm down from the upper left, the letter held forward
    frames = list(range(N))
    rots, locs = [], []
    for f in frames:
        ph = 2 * math.pi * f / 24.0
        rots.append((0, 0, math.radians(2.5) * math.sin(ph)))
        locs.append((0.0, 0.24 + 0.006 * math.sin(4 * math.pi * f / 24.0), -1.3))
    bake_vec(elbow, 'rotation_euler', frames, rots, interp='LINEAR')
    bake_vec(elbow, 'location', frames, locs, interp='LINEAR')
    wipe = box('wipe_leaf', (0, 0, 0), (0.06, 0.03, 1.2), M['shutter'])
    wipe.parent = cam
    bake_vec(wipe, 'location', frames, [(0.35 - 0.6 * smooth((f - 30) / 16), 0.0, -0.32) for f in frames], interp='LINEAR')


GRIP_INSERT = (0, 0)


def shot_s11_03():
    # the reverse wide from the north-east, behind the bar rail: the east door leaf swings open toward the lens (24-40),
    # the corridor light falls down the aisle, the officer enters (H1g) and walks away; the speaker (A_P8) stays in frame
    # mid-gesture WHILE the door swings; heads turn from the door outward from local 46
    def camf(f):
        u = ease_io(f / (N - 1))
        # (polish r3) tighter: from the east public benches, 32 mm framed on the speaker (frame x ~0.6); the officer comes
        # past the lens on its left and walks away down the aisle
        p0 = Vector((1.55, 7.4, 2.15))
        look = Vector((-1.55, -2.6, 0.55))
        d = (look - p0).normalized()
        p = p0 + d * 0.35 * u + drift(f, 0.003)
        yaw = math.radians(2.0) * u
        t = p + Matrix.Rotation(yaw, 3, 'Z') @ (look - p0)
        oy = 10.9 - V * f / FPS
        fd = (Vector((0, oy, 1.0)) - p).length if oy < 7.0 else (Vector((-1.85, -1.45, 1.3)) - p).length
        return p, t, 32, fd, 3.2
    bake_camera(camf)
    frames = list(range(N))
    angs = [95 * ease_io((f - 24) / 16) + 2.0 * math.sin(max(0, f - 40) * 0.6) * math.exp(-max(0, f - 40) * 0.25) * (f > 40)
            for f in frames]
    # (polish r3) the door already stands open (s11_03b showed it swing): the wedge is on the floor from the first frame
    set_door(1, frames, [95.0] * len(frames))
    set_door(-1, frames, [95.0] * len(frames))
    st = sset(OFF)[1]
    off = Card('officer', 1.70, breath=(0.0, 1.0))
    # the straight-back walk (fa): seen from the north-east corner his geometric bearing is 116-156, and the 3/4-back
    # drawing (ha) shows an ear and cheek line at that size: the back drawing keeps the face hidden (NOTES)
    walk_states(off, OFF, st['walk_away'], (0.05, 10.9, 0), (0.0, 3.2, 0), 0, int(7.7 / V * FPS), STEP_BACK,
                frames, stop_cell=None, ones=True)
    paper = decree('decree', DIMG)
    decree_follow(off, paper, frames, officer_grip, tilt=20)
    for f in frames:
        if f >= 30 and off.fr[f][0][1].y < 5.0:          # (in frame)
            b = bearing(180, off.fr[f][0][1], cam_at(f))
            LOG.append(f'off_bearing f{f} {b:.0f}')
    gend_door_pair(frames, f_in=(20, 28))
    crowd(frames, speaker_mode='03')


def shot_s11_03b():
    # (polish r3) insert before 03: low inside the doors, the east leaf swings open toward the lens (24-40), the corridor
    # light floods in across the floor, the officer stands in the doorway in silhouette (back drawing, blacked: no face)
    def camf(f):
        u = ease_io(f / (N - 1))
        p = Vector((0.95 - 0.1 * u, 8.1 - 0.15 * u, 0.85)) + drift(f, 0.002)
        return p, Vector((0.05, 11.2, 2.0)), 28, 3.2, 3.5
    bake_camera(camf)
    frames = list(range(N))
    angs = [95 * ease_io((f - 24) / 16) + 2.0 * math.sin(max(0, f - 40) * 0.6) * math.exp(-max(0, f - 40) * 0.25) * (f > 40)
            for f in frames]
    set_door(1, frames, angs)
    set_door(-1, frames, [95 * ease_io((f - 30) / 18) for f in frames])
    off = Card('officer_sil', 1.70, tint=(0.05, 0.045, 0.05), sil=True, breath=(0.0, 1.0))
    for f in frames:
        p = Vector((0.2, 11.9 - 0.4 * smooth((f - 40) / 30), 0))
        off.set(f, OFF, 's180', False, p)
    for i, sx in enumerate((-1, 1)):
        g = Card(f'gend_sil{i}', 1.72, tint=(0.06, 0.055, 0.06), sil=True, breath=(0.0, 1.0))
        for f in frames:
            g.set(f, GEN, 's000', sx > 0, (sx * 0.85, 13.0, 0))
    crowd(frames, speaker_mode='03')


def gend_door_pair(frames, f_in=(50, 58), stay=True):
    gst = sset(GEN)[1]
    for i, (sx, f0) in enumerate(((-1, f_in[0]), (1, f_in[1]))):
        card = Card(f'gend_door{i}', 1.72, tint=(1, 1, 1) if i == 0 else (0.96, 0.96, 0.94), seed=11 + i)
        p_in, p_stop = Vector((sx * 0.35, 11.6)), Vector((sx * 1.55, 10.0))
        for f in frames:
            g = twos(f)
            if g < f0:
                continue
            u = min(1.0, (g - f0) / 22)
            p = p_in.lerp(p_stop, u)
            if u < 1:
                cyc = gst['walk']
                c = cyc[int((p - p_in).length / STEP6) % len(cyc)]
                c2, fl, _ = pick(GEN, 180 - sx * 35, (*p, 0), cam_at(g))
                card.set(f, GEN, c, sx > 0, (*p, 0))
            else:
                face = 180 - sx * 20 if g < f0 + 30 else 180 + sx * 0
                face = 0 if g >= f0 + 34 else face            # turned to face the room by T3 > T2 > stand
                c, fl, _ = pick(GEN, 180 + sx * 10 + shift(g, i), (*p, 0), cam_at(g))
                card.set(f, GEN, c, fl, (*p, 0))


SPEAKER = None


def shift(g, seed, amp=22.0, period=96):
    """a standing man's weight shift: his bearing eases 22 degrees every ~4 s (the next drawn bearing), staggered"""
    return amp if ((g + seed * 37) // period) % 2 else 0.0


def crowd(frames, speaker_mode='03', officer=None):
    """the seated house (~30 cards, A and B, mirrored and tint-varied) + the speaker standing in the second row, west arm"""
    global SPEAKER
    r = random.Random(42)
    seats = [s for s in SEATS]
    sp_seat = min((s for s in seats if s[0] == 1 and s[1] < 0), key=lambda s: abs(s[2] + 2.0))
    occupied = [s for s in seats if s is not sp_seat and r.random() < 0.62]
    door = Vector((0, 11.0))
    for i, s in enumerate(occupied):
        ri, side, x, y, face = s
        tint = tuple(r.uniform(0.94, 1.06) for _ in range(3))
        if r.random() < 0.45:          # man B's colouring on A's seated drawings: a cooler, bluer tint
            tint = (tint[0] * 0.86, tint[1] * 0.92, tint[2] * 1.08)
        card = Card(f'law{i}', r.uniform(1.66, 1.76), tint=tint, seed=100 + i)
        dist_door = (Vector((x, y)) - door).length
        turn_f = None
        if speaker_mode == '03':
            if r.random() > 0.2:
                turn_f = 14 + int((dist_door - 4) * 3.2) + r.randint(0, 8)
        elif speaker_mode == '04' and officer is not None:
            # turn when the officer is within 1.6 m of the row point
            for f in frames:
                oy = officer(f)
                if oy is not None and abs(oy - y) < 1.6 + abs(x) * 0.2:
                    turn_f = twos(f) + r.randint(0, 6)
                    break
        elif speaker_mode == 'all':
            turn_f = 0 if r.random() < 0.6 else None
        seated(card, s, frames, None, turned_at=turn_f)
    # the speaker: on his feet, A_P8, right hand raised, 3/4 to the room
    ri, side, x, y, face = sp_seat
    foot = Vector((x + 0.15, y + 0.15, 0))
    sl = bpy.data.lights.new('speaker_light', 'SPOT')        # he stands in the edge of a shaft: keeps him readable
    sl.energy, sl.color, sl.spot_size, sl.spot_blend, sl.shadow_soft_size = 160, (1.0, 0.88, 0.72), math.radians(14), 0.6, 0.3
    so = link(bpy.data.objects.new('speaker_light', sl))
    so.location = foot + Vector((4.5, 1.5, 5.0))
    so.rotation_euler = look_rot(so.location, foot + Vector((0, 0, 1.3)))
    SPEAKER = Card('speaker', 1.72, seed=7)
    for f in frames:
        g = twos(f)
        face_sp = 35.0                                        # turned to address the room
        if speaker_mode == '04' and g >= 70:
            c, fl, _ = pick(LA, face_sp, foot, cam_at(g))
            if g < 74:
                c0, fl0, _ = pick(LA, face_sp, foot, cam_at(g), 'pg')
                a = (g - 70) / 4
                SPEAKER.set(f, LA, c0, fl0, foot, 1 - a)
                SPEAKER.set(f, LA, c, fl, foot, a)
            else:
                SPEAKER.set(f, LA, c, fl, foot)
        else:
            c, fl, _ = pick(LA, face_sp, foot, cam_at(g), 'pg')
            # the gesture lives: a 1-frame tilt about the feet every ~0.6 s (on twos)
            SPEAKER.set(f, LA, c, fl, foot)
    return sp_seat


def shot_s11_04():
    # down the aisle behind him (F1g, bearing 180); heads turn as he passes each row; the speaker at frame right keeps
    # talking, then stops at local 70 and lowers his arm (A_P8 -> stand, 3-frame cross-fade) and stays standing
    def oy(f):
        return 3.4 - V * twos(f) / FPS

    def camf(f):
        # follows at his speed to local 72, then eases to ~30 % speed: 3.2 m behind at the start, ~6.5 m at the end
        if f <= 72:
            y = 3.4 + 3.2 - V * f / FPS
        else:
            t = (f - 72) / (N - 1 - 72)
            y72 = 3.4 + 3.2 - V * 72 / FPS
            Lr = y72 - (3.4 - V * (N - 1) / FPS + 6.5)             # ends 6.5 m behind him (spec)
            k = V * (N - 1 - 72) / FPS / Lr                        # the ease-out starts at his speed
            y = y72 - Lr * (1 - (1 - 0.97 * t) ** k) / (1 - 0.03 ** k)
        p = Vector((0.0, y, 1.5)) + drift(f, 0.003)
        t_ = p + Vector((-1.0, -10, -10 * math.tan(math.radians(2))))      # 6 degrees right: the speaker stays in frame
        return p, t_, 40, max(2.0, y - (3.4 - V * f / FPS)), 2.8
    bake_camera(camf)
    frames = list(range(N))
    st = sset(OFF)[1]
    off = Card('officer', 1.70, breath=(0.0, 1.0))
    walk_states(off, OFF, st['walk_away'], (0, 3.4, 0), (0, 3.4 - V * (N - 1) / FPS, 0), 0, N - 1, STEP_BACK, frames,
                ones=True)
    paper = decree('decree', DIMG)
    worst = decree_follow(off, paper, frames, officer_grip)
    LOG.append(f'decree offset max {worst * 1000:.1f} mm')
    crowd(frames, speaker_mode='04', officer=oy)


def shot_s11_05():
    # behind and left of him at the dais: he is stopped (trim item 3) and goes P1 -> P2 (unfolding) -> P3 (reading); the
    # president rises; gendarmes enter through both side doors and cross the dais front in profile
    def camf(f):
        u = ease_io(f / (N - 1))
        p = Vector((-1.2 + 0.25 * u, -3.4 - 0.2 * u, 1.2)) + drift(f, 0.002)
        t = Vector((0.25, -9.5, 1.35))
        return p, t, 40, (Vector((0, -5.9, 1.3)) - p).length, 2.4
    bake_camera(camf)
    frames = list(range(N))
    foot = Vector((0, -5.9, 0))
    off = Card('officer', 1.70)
    for f in frames:
        g = twos(f)
        grp = 'pa' if g < 30 else ('pb' if g < 62 else 'pc')
        c, fl, b = pick(OFF, 180, foot, cam_at(g), grp)
        if c.endswith('1'):              # never the 135 drawing (ear and cheek edge)
            c = c[:-1] + '2'
        off.set(f, OFF, c, fl, foot)
        if f == 0:
            LOG.append(f'officer bearing at the dais {b:.0f}')
    # the president: seated behind the bench, rises slowly (A_P3 local 20-40, then A stand with hands on the bench)
    pres = Card('president', 1.70, seed=21)
    pf = Vector((0, -9.45, 0.6))
    for f in frames:
        g = twos(f)
        grp = 'pa' if g < 20 else ('pc' if g < 40 else None)
        c, fl, _ = pick(LA, 0, pf, cam_at(g), grp) if grp else pick(LA, 0, pf, cam_at(g))
        pres.set(f, LA, c, fl, pf)
    # secretaries (seated, frozen but for a head turn)
    for i, sx in enumerate((-1, 1)):
        sec = Card(f'sec{i}', 1.70, tint=(0.88, 0.93, 1.06) if i else (1, 1, 1), seed=31 + i)
        sp = Vector((sx * 3.2, -9.1, 0.6))
        for f in frames:
            c, fl, _ = pick(LA, 0, sp, cam_at(twos(f)), 'pb' if f > 40 + 10 * i else 'pa')
            sec.set(f, LA, c, fl, sp)
    # side doors open 30-50; two gendarmes come through each and cross the dais front in profile toward the aisle
    fr_ = list(range(N))
    for lf, e in SIDE_DOORS:
        bake(lf, 'rotation_euler', 2, fr_, [math.radians(-e * 80) * ease_io((f - 10) / 20) for f in fr_], 'LINEAR')
    gst = sset(GEN)[1]
    for i, (sx, f0, stop) in enumerate(((-1, 8, -1.25), (1, 12, 1.3), (-1, 20, -2.05), (1, 24, 2.1))):
        card = Card(f'gend{i}', 1.72, tint=(1, 1, 1) if i % 2 else (0.96, 0.95, 0.93), seed=41 + i)
        p0, p1 = Vector((sx * 4.6, -10.6, 0.6)), Vector((sx * 4.6, -8.6, 0.6))
        p2 = Vector((stop, -7.3, 0.0))
        for f in frames:
            g = twos(f)
            if g < f0:
                continue
            t = (g - f0) / FPS * 1.25
            L1 = (p1 - p0).length
            if t < L1:
                p = p0.lerp(p1, t / L1)
                c = gst['walk'][int(t / STEP6) % 6]
                card.set(f, GEN, c, sx > 0, p)
            else:
                d = t - L1
                L2 = abs(p2.x - p1.x)
                if d < L2:
                    p = Vector((p1.x - sx * d, -7.9, 0.6))
                    c = gst['walk_side'][int(d / STEP6) % 6]
                    card.set(f, GEN, c, sx > 0, p)
                else:
                    p = Vector((p2.x, -7.9, 0.6))
                    c, fl, _ = pick(GEN, 0 + shift(g, i), p, cam_at(g))
                    card.set(f, GEN, c, fl, p)
    crowd_far(frames)


def crowd_far(frames, mode='seated', r_seed=5):
    """the house beyond (soft): seated, writing / turned"""
    r = random.Random(r_seed)
    for i, s in enumerate(SEATS):
        if r.random() > 0.55:
            continue
        tint = tuple(r.uniform(0.94, 1.06) for _ in range(3))
        if r.random() < 0.45:
            tint = (tint[0] * 0.86, tint[1] * 0.92, tint[2] * 1.08)
        card = Card(f'lawf{i}', r.uniform(1.66, 1.76), tint=tint, seed=200 + i)
        seated(card, s, frames, None, turned_at=r.choice((None, 0, 20)))


def shot_s11_06():
    # (polish r3) the pen insert, new Flow art: an upright page, the writer's hand from the bottom of frame. Three layers
    # (ep4/tools/pen_layers_r3.py): the page lying on the desk, the hand + pen card 8 degrees off the page (its shadow
    # reads), and the ink of the line he is writing, revealed left to right as the hand moves (24-44: 4 eased strokes on
    # twos, 3 cm); then he stops mid-word and holds; an ink blot spreads from the resting nib from local 50
    seat = min((s for s in SEATS if s[0] == 0 and s[1] > 0), key=lambda s: abs(s[3] - (-4.0)))
    ri, side, x, y, face = seat
    f = Vector((math.sin(math.radians(face)), math.cos(math.radians(face)), 0))
    dp = Vector((x + f.x * 0.52, y + f.y * 0.52, 0.758))
    th = math.atan2(-f.x, f.y)                              # page up (local +y) -> away from the writer (+f)
    right = Vector((math.cos(th), math.sin(th), 0))
    up = Vector((-math.sin(th), math.cos(th), 0))
    pst = json.load(open(os.path.join(INS, 'set.json')))
    pn = pst['pen']
    Wp = 0.30
    Hp = Wp * pn['h'] / pn['w']
    nib0 = Vector(((pn['nib'][0] / pn['w'] - 0.5) * Wp, (0.5 - pn['nib'][1] / pn['h']) * Hp))

    def page_pt(u, v, z=0.0):
        return dp + right * u + up * v + Vector((0, 0, z))

    def camf(fr):
        uu = ease_io(fr / (N - 1))
        tgt = page_pt(nib0.x + 0.015, nib0.y - 0.03)
        p = tgt - f * (0.30 - 0.04 * uu) + Vector((0, 0, 0.48 - 0.03 * uu))
        return p, tgt, 65, (p - tgt).length, 2.4
    bake_camera(camf)

    def quad(nm, img, z, alpha=True, reveal=False):
        im_ = bpy.data.images.load(os.path.join(INS, img), check_existing=True)
        m = img_mat(nm + '_m', im_, rough=0.9, alpha=alpha, emit=0.25)
        if reveal:                                          # alpha x (uv.x < object colour R): the line grows
            nt = m.node_tree
            mx = [n for n in nt.nodes if n.type == 'MIX_SHADER'][-1]
            tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
            uv = nt.nodes.new('ShaderNodeTexCoord')
            sx = nt.nodes.new('ShaderNodeSeparateXYZ')
            nt.links.new(uv.outputs['UV'], sx.inputs[0])
            oi = nt.nodes.new('ShaderNodeObjectInfo')
            sc_ = nt.nodes.new('ShaderNodeSeparateColor')
            nt.links.new(oi.outputs['Color'], sc_.inputs[0])
            lt = nt.nodes.new('ShaderNodeMath')
            lt.operation = 'LESS_THAN'
            nt.links.new(sx.outputs['X'], lt.inputs[0])
            nt.links.new(sc_.outputs[0], lt.inputs[1])
            mu = nt.nodes.new('ShaderNodeMath')
            mu.operation = 'MULTIPLY'
            nt.links.new(tex.outputs['Alpha'], mu.inputs[0])
            nt.links.new(lt.outputs[0], mu.inputs[1])
            nt.links.new(mu.outputs[0], mx.inputs['Fac'])
        ob = mesh_ob(nm, [(-Wp / 2, -Hp / 2, 0), (Wp / 2, -Hp / 2, 0), (Wp / 2, Hp / 2, 0), (-Wp / 2, Hp / 2, 0)], [(0, 1, 2, 3)], m)
        ul = ob.data.uv_layers.new()
        for j, l in enumerate(ob.data.loops):
            ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
        ob.location = dp + Vector((0, 0, z))
        ob.rotation_euler = (0, 0, th)
        return ob
    pg_ = quad('pen_page', 'pen_page.png', 0.001)
    for n_ in pg_.active_material.node_tree.nodes:
        if n_.type == 'EMISSION':
            n_.inputs['Strength'].default_value = 0.14    # (a little paper glow: in shade it read grey)
    ink = quad('pen_ink', 'pen_ink.png', 0.0016, reveal=True)
    hand = quad('pen_hand', 'pen_hand.png', 0.012)
    hand.rotation_euler = (math.radians(8), 0, th)          # tilted off the page about its long axis: the shadow reads
    frames = list(range(N))
    locs, cols = [], []
    x0 = pn['nib'][0] / pn['w']
    for fr in frames:
        g = twos(fr)
        k = min(4, max(0, (g - 24) // 5))
        sub = ease_io(((g - 24) % 5) / 5) if 24 <= g < 44 else 0
        frac = (k + sub) / 4 if g < 44 else 1.0
        dx = 0.03 * frac
        lift = 0.002 * math.exp(-((fr - 90) / 4) ** 2)
        locs.append(tuple(dp + right * dx + Vector((0, 0, 0.012 + lift))))
        cols.append((x0 + frac * pn['ink'] / pn['w'], 1, 1, 1))
    bake_vec(hand, 'location', frames, locs)
    bake_vec(ink, 'color', frames, cols, n=4)
    blot = cyl('ink_blot', (0, 0, 0), 1.0, 0.0004, M['ink'], n=16)
    blot.location = page_pt(nib0.x + 0.03, nib0.y, 0.0018)
    bake_vec(blot, 'scale', frames, [((0.001 + 0.0025 * smooth((fr - 50) / 48)),) * 2 + (1,) for fr in frames], interp='LINEAR')
    box('blotter', tuple(dp + Vector((0, 0, -0.002))), (0.46, 0.40, 0.003), surf('blotter', '#5d6a4e', blot=0.12), rot=th)
    cyl('ink6', tuple(page_pt(0.2, 0.12, -0.004)), 0.03, 0.045, M['brass'], n=10)
    crowd_far(frames, r_seed=9)


def shot_s11_07():
    # from the east gangway looking west across the rows (north = frame right): 3 gendarmes walk in from frame right in
    # profile, stop at row ends, turn to the rows; one gestures to the doors (P2 open hand) at 70; the lawmakers turn,
    # rise (staggered 40-150), and gather papers
    def camf(f):
        u = ease_io(f / (N - 1))
        p = Vector((7.1, -0.4 + 0.6 * u, 1.3)) + drift(f, 0.003)
        t = p + Matrix.Rotation(math.radians(1.0) * u, 3, 'Z') @ Vector((-10, 0, -0.3))
        return p, t, 40, 4.5, 3.2
    bake_camera(camf)
    frames = list(range(N))
    gst = sset(GEN)[1]
    for i, (gx, f0, stop_y) in enumerate(((0.0, 6, -1.2), (2.8, 24, -3.0), (-3.6, 40, -2.0))):
        card = Card(f'gend{i}', 1.72, tint=(1, 1, 1) if i != 1 else (0.95, 0.95, 0.93), seed=51 + i)
        p0 = Vector((gx, 4.5, 0))
        for f in frames:
            g = twos(f)
            if g < f0:
                continue
            d = (g - f0) / FPS * 1.25
            L = p0.y - stop_y
            if d < L:
                p = Vector((gx, p0.y - d, 0))
                c = gst['walk_side'][int(d / STEP6) % 6]
                card.set(f, GEN, c, True, p)            # heading south = frame left: the profile mirrored
            else:
                p = Vector((gx, stop_y, 0))
                gesture = i == 0 and 70 <= g < 94
                if gesture:
                    c, fl, _ = pick(GEN, 90, p, cam_at(g), 'pb')
                else:
                    c, fl, _ = pick(GEN, 90 + shift(g, i), p, cam_at(g))
                card.set(f, GEN, c, fl, p)
    r = random.Random(77)
    order = 0
    for i, s in enumerate(SEATS):
        ri, side, x, y, face = s
        if r.random() > 0.6:
            continue
        tint = tuple(r.uniform(0.94, 1.06) for _ in range(3))
        if r.random() < 0.45:
            tint = (tint[0] * 0.86, tint[1] * 0.92, tint[2] * 1.08)
        card = Card(f'law{i}', r.uniform(1.66, 1.76), tint=tint, seed=300 + i)
        early = r.random() < 0.12
        f_rise = (r.randint(24, 40) if early else 40 + r.randint(0, 110))
        if side > 0 and ri == 3 and abs(y) < 1.5:
            f_rise = 150                                    # the near front-row man rises last
        seated(card, s, frames, None, turned_at=max(0, f_rise - r.randint(10, 24)), rise=(f_rise, f_rise + 12))
        if r.random() < 0.15:
            keyed_swaps(card)


def shot_s11_08():
    # just inside the main doors, off-axis, looking south-south-east down the aisle: 7 lawmakers walk up the aisle toward
    # the lens and pass it on its right (G1 / W1 by bearing); gendarmes stand at row ends; ends with man B stopping at the
    # door in the background (trim item 1: s11_09 merged)
    def camf(f):
        u = ease_io(f / (N - 1))
        p = Vector((-1.4 - 0.25 * u, 9.8 - 0.3 * u, 1.1)) + drift(f, 0.003)
        t = p + Vector((1.6, -10, 10 * math.tan(math.radians(3))))
        lead_y = -1.0 + 1.15 * f / FPS
        return p, t, 35, max(2.5, (Vector((0.2, lead_y, 1.2)) - p).length), 2.8
    bake_camera(camf)
    frames = list(range(N))
    r = random.Random(8)
    for i in range(7):
        name = LA if i % 2 == 0 else LB
        spd = r.uniform(1.05, 1.25)
        f0 = int(i * r.uniform(2, 6))
        xl = (-0.22, 0.2, 0.0, 0.25, -0.18, 0.05, 0.22)[i]
        p0, p1 = Vector((xl, 4.2 - 1.45 * i - r.uniform(0, 0.4), 0)), Vector((xl + 0.15, 11.5, 0))
        f1 = f0 + int((p1 - p0).length / spd * FPS)
        card = Card(f'walker{i}', r.uniform(1.68, 1.76), tint=tuple(r.uniform(0.95, 1.05) for _ in range(3)), seed=400 + i)
        st = sset(name)[1]

        def after_cell(f, card=card):
            return None
        for f in frames:
            g = twos(f)
            u = min(1.0, max(0.0, (g - f0) / max(1, f1 - f0)))
            p = p0.lerp(p1, u)
            d = (p - p0).length
            b = bearing(0, p, cam_at(g))
            cyc = st['walk_toward'] if b < 22 else st['walk']
            fl = (cam_at(g).x - p.x) < 0
            if g < f0:
                c, fl2, _ = pick(name, 0, p, cam_at(g))
                card.set(f, name, c, fl2, p)
            else:
                card.set(f, name, cyc[(int(d / STEP6) + i) % len(cyc)], fl if cyc is st['walk'] else False, p)
    for i, (gx, gy) in enumerate(((-1.1, -1.5), (1.1, 0.5), (1.15, -3.0), (0.9, -6.9))):
        card = Card(f'gend{i}', 1.72, seed=61 + i)
        for f in frames:
            g = twos(f)
            c, fl, _ = pick(GEN, 90 if gx < 0 else 270, (gx, gy, 0), cam_at(g))
            if (g // 96 + i) % 2 and i % 2:
                c, fl, _ = pick(GEN, 60 if gx < 0 else 300, (gx, gy, 0), cam_at(g))
            card.set(f, GEN, c, fl, (gx, gy, 0))
    pres = Card('president', 1.70, seed=21)
    for f in frames:
        c, fl, _ = pick(LA, 0, (0, -9.45, 0.6), cam_at(twos(f)))
        pres.set(f, LA, c, fl, (0, -9.45, 0.6))


def shot_s11_10():
    # the doors shut from inside: both leaves start open (95 into the room) and swing shut toward the corridor, pulled
    # from outside (east 24-50, west 30-56, weight + a 1.5-degree bounce); two gendarmes in silhouette beyond; the tail
    # (2.5 s more) is s11_14, the closed doors held alive
    def camf(f):
        u = ease_io(f / (N - 1))
        p = Vector((0, 4.2 + 0.15 * u + 0.08 * u, 1.25)) + drift(f, 0.002)
        return p, p + Vector((0, 10, 0)), 50, 6.8, 4.0
    bake_camera(camf)
    frames = list(range(N))

    def ang(f, f0, f1):
        t = (f - f0) / (f1 - f0)
        if t <= 0:
            return 95.0
        if t >= 1:
            k = f - f1
            return -1.5 * math.sin(k * 0.9) * math.exp(-k * 0.45) if k < 14 else 0.0
        return 95.0 * (1 - t ** 2.2)
    set_door(1, frames, [ang(f, 24, 50) for f in frames])
    set_door(-1, frames, [ang(f, 30, 56) for f in frames])
    for i, sx in enumerate((1, -1)):
        card = Card(f'gend_sil{i}', 1.72, tint=(0.07, 0.065, 0.08), seed=71 + i, sil=True)
        f_end = 50 if sx > 0 else 56
        for f in frames:
            if f > f_end:
                continue
            p = Vector((sx * 0.8, 12.4, 0))
            c, fl, _ = pick(GEN, 180, p, cam_at(f))
            card.set(f, GEN, c, fl, p)


def shot_s11_11():
    # the latch insert, corridor side: the drop bar's free end falls into frame (24-30), into the keeper with a 2-degree
    # bounce, settles at 34; dust shaken off; a soft hand shadow withdraws across the door face (31-36)
    for sx in (-1, 1):
        DOORS[sx].rotation_euler.z = 0.0
    kp = Vector((-0.35, 11.25 + 0.45, 1.12))

    def camf(f):
        # (polish r3) low and to the side, raking along the door face: the bar, the keeper and the meeting stiles recede
        u = ease_io(f / (N - 1))
        p = Vector((-0.95 + 0.04 * u, 11.25 + 0.55 - 0.03 * u, 0.88 + 0.02 * u))
        return p, Vector((-0.2, 11.27, 1.15)), 40, (Vector((-0.35, 11.29, 1.12)) - p).length, 5.6
    latch_detail()
    bake_camera(camf)
    frames = list(range(N))

    def a(f):
        if f < 24:
            return -80.0
        if f < 30:
            t = (f - 24) / 6
            return -80.0 * (1 - t * t)
        k = f - 30
        return -2.0 * math.sin(k * 1.4) * math.exp(-k * 0.7) if k < 6 else 0.0
    bake(BAR, 'rotation_euler', 1, frames, [math.radians(a(f)) for f in frames], 'LINEAR')
    sh = mesh_ob('hand_shadow', [(-0.12, 0, -0.06), (0.12, 0, -0.06), (0.12, 0, 0.06), (-0.12, 0, 0.06)], [(0, 1, 2, 3)],
                 surf('shadowcard', '#000000'))
    sh.visible_camera = False
    bake_vec(sh, 'location', frames, [(0.3 + 0.08 * smooth((f - 31) / 5), 11.25 + 1.1, 1.35 + 0.15 * smooth((f - 31) / 5))
                                      for f in frames], interp='LINEAR')
    bake(sh, 'hide_render', 0, [0, 31, 37], [1, 0, 1])
    # one bar of sun across the keeper: a hard spot through a slot (two blockers)
    sp = bpy.data.lights.new('bar_sun', 'SPOT')
    sp.energy, sp.color, sp.spot_size, sp.shadow_soft_size = 170, (1.0, 0.88, 0.7), math.radians(25), 0.0
    so = link(bpy.data.objects.new('bar_sun', sp))
    so.location = (1.6, 12.4, 2.4)
    so.rotation_euler = look_rot(so.location, (-0.3, 11.25, 1.1))
    for e, z in ((1, 1.95), (-1, 1.62)):
        b_ = box(f'slot{e}', (1.2, 12.15, z + e * 0.15), (0.6, 0.02, 0.3), M['beam'])
        b_.rotation_euler = look_rot(b_.location, (-0.3, 11.25, 1.1))
        b_.visible_camera = False
    if LIFE:
        motes('motes_latch', (0.0, 11.4, 1.6), (1.2, 0.3, 0.8), 400, drift_v=(0.0, 0.01, -0.05), big=True)


def latch_detail():
    """close-up dressing on the corridor face: finer grain and wear on the leaves (their own material), iron strap
    hinges with rivets, nail heads on the keeper and catch plate, a hammered bar with a curled end, scuffs"""
    dm = surf('door_close', '#5a3220', rough=0.55, blot=0.14, grain='z', facet=0.03, spec=0.25, grime=0.25, grime_h=1.0)
    nt = dm.node_tree
    for n in nt.nodes:
        if n.type == 'TEX_WAVE':
            n.inputs['Scale'].default_value = 22.0
            n.inputs['Distortion'].default_value = 9.0
    for sx in (-1, 1):
        DOORS[sx].material_slots[0].material = dm
    ir = surf('iron_close', '#2b2724', rough=0.4, blot=0.25, facet=0.12, spec=0.5)
    y = 11.25
    for sx in (-1, 1):
        for z in (0.55, 3.55):
            box(f'strap{sx}{z}', (sx * 0.62, y + 0.015, z), (1.05, 0.012, 0.07), ir, bevel=0.003)
            for k in range(5):
                cyl(f'rivet{sx}{z}{k}', (sx * (0.2 + 0.2 * k), y + 0.02, z - 0.01), 0.009, 0.012, ir, n=8).rotation_euler = (math.pi / 2, 0, 0)
    for k, (x, z) in enumerate(((-0.42, 1.18), (-0.28, 1.18), (-0.42, 1.06), (-0.28, 1.06), (0.40, 1.21), (0.50, 1.21),
                                (0.40, 1.09), (0.50, 1.09))):
        cyl(f'nail{k}', (x, y + 0.03, z), 0.007, 0.01, ir, n=6).rotation_euler = (math.pi / 2, 0, 0)
    bpy.data.objects['dropbar'].material_slots[0].material = ir
    curl = cyl('bar_curl', (0, 0, 0), 0.022, 0.016, ir, n=10)
    curl.parent = BAR
    curl.location = (-0.86, 0.0, 0.0)
    curl.rotation_euler = (math.pi / 2, 0, 0)
    cap = cyl('pin_cap', (0.45, y + 0.06, 1.13), 0.028, 0.012, ir, n=10)
    cap.rotation_euler = (math.pi / 2, 0, 0)
    for k in range(6):                                     # scuffs and a worn pale patch round the keeper
        box(f'scuff{k}', (-0.35 + R.uniform(-0.2, 0.2), y + 0.0005, 1.0 + R.uniform(-0.2, 0.3)), (R.uniform(0.04, 0.12), 0.001, 0.004),
            surf('scuffm', '#8a6248', facet=0.0, blot=0.0), rot=0)


def shot_s11_12():
    # the empty chamber, hold: from the back down the aisle to the dais and the decree in the middle east shaft
    def camf(f):
        u = ease_io(f / (N - 1)) * 0.85 + 0.15 * f / (N - 1)
        p = Vector((0.4, 9.2 - 0.35 * u, 1.4)) + drift(f, 0.002)
        t = p + Vector((-0.35, -10, -10 * math.tan(math.radians(1))))
        return p, t, 35, (Vector((0, -9.0, 1.8)) - p).length, 3.2
    bake_camera(camf)
    chair('aisle_chair', 0.95, 4.2, 200, 0.0, 30)
    if LIFE:
        birds([((9.3, 2.5, 5.2), (9.3, -3.0, 5.6), 100, 18)])


def shot_s11_13():
    # (polish r3) the exterior from the street corner, a 3/4 that reads (~28 degrees off the facade), 40 mm: a slow crane
    # up 0.6 m and push 1.0 m; gendarmes at the steps and on the balustrade, a sentry crossing the portico front, people
    # crossing the square (the dispersed members among them), a mule cart on the street, pigeons on the railing piers,
    # the flag in full wind, heat shimmer on the far square. Lower-left kept calm for the place card.
    def camf(f):
        u = ease_io(f / (N - 1))
        p0 = Vector((-33.0, -68.0, 1.8))
        tgt = Vector((3.0, -2.0, 10.5))
        d = (tgt - p0).normalized()
        p = p0 + d * 1.0 * u + Vector((0, 0, 0.6 * u))
        return p, tgt + Vector((0, 0, 0.25 * u)), 35, (tgt - p).length, 5.6
    bake_camera(camf)
    frames = list(range(N))
    gst = sset(GEN)[1]
    for i, (gx, gy, gz, face) in enumerate(((-2.2, -4.6, 0.32, 0), (2.2, -4.6, 0.32, 0), (0.0, -3.2, 5.7, 0),
                                            (-3.0, -12.6, 0.0, 0), (3.0, -12.6, 0.0, 0))):
        card = Card(f'gend_ex{i}', 1.72, seed=81 + i)
        for f in frames:
            g = twos(f)
            c, fl, _ = pick(GEN, face + shift(g, i), (gx, gy, gz), cam_at(g))
            card.set(f, GEN, c, fl, (gx, gy, gz))
    sentry = Card('sentry', 1.72, seed=91)
    for f in frames:
        g = twos(f)
        t = g / FPS
        L = 6.0
        d = (t * 1.2) % (2 * L + 1.0)
        if d < L:
            p = Vector((-3.0 + d, -5.6, 0.0))
            c = gst['walk_side'][int(d / STEP6) % 6]
            fl = False
        elif d < L + 0.5:
            p = Vector((3.0, -5.6, 0))
            c, fl, _ = pick(GEN, 270, p, cam_at(g))
        else:
            dd = d - L - 0.5
            p = Vector((3.0 - dd, -5.6, 0.0))
            c = gst['walk_side'][int(dd / STEP6) % 6]
            fl = True
        sentry.set(f, GEN, c, fl, p)
    # people crossing the square and the street: straight lanes across the frame (profile) or along the lens
    r = random.Random(13)
    lanes = [(LA, (-14, -22), (14, -22), 0), (LB, (12, -27), (-16, -27), 30), (LA, (-6, -30), (18, -30), 60),
             (LB, (20, -18.5), (-20, -18.5), 0), (LA, (-18, -19.5), (8, -19.5), 90), (LB, (-4, -24), (16, -24), 120),
             (LA, (6, -40), (-16, -40), 10), (LB, (-12, -44), (6, -44), 50), (LA, (2, -36), (-14, -36), 100),
             (LB, (-2, -47), (10, -47), 160)]
    for i, (nm, p0, p1, f0) in enumerate(lanes):
        st = sset(nm)[1]
        card = Card(f'walker_ex{i}', r.uniform(1.66, 1.76), tint=tuple(r.uniform(0.93, 1.05) for _ in range(3)), seed=500 + i)
        p0, p1 = Vector((*p0, 0)), Vector((*p1, 0))
        spd = r.uniform(1.0, 1.3)
        for f in frames:
            g = twos(f)
            d = max(0.0, (g - f0) / FPS * spd)
            u = min(1.0, d / (p1 - p0).length)
            p = p0.lerp(p1, u)
            cyc = st['walk']                                  # 3/4 front kit: they cross obliquely to this lens
            right = (p1 - p0).dot(Vector((math.cos(math.radians(-25)), math.sin(math.radians(-25)), 0))) > 0
            card.set(f, nm, cyc[int(d / STEP6) % len(cyc)], not right, p)
    mule_cart('cart', frames)
    # the foreground street: a lamp post and a hitching rail on the right, a few stones (lower left stays calm)
    lamp = surf('ex_lamp', '#2c2c2e', rough=0.5)
    cyl('ex_lamppost', (-8.0, -43.0, 0), 0.08, 4.2, lamp, n=8)
    box('ex_lamphead', (-8.0, -43.0, 4.35), (0.35, 0.35, 0.45), lamp)
    for k in range(3):
        box(f'ex_hitch{k}', (-5.0 + 1.2 * k, -40.0, 0.5), (0.1, 0.1, 1.0), M['frame'])
    box('ex_hitchbar', (-3.8, -40.0, 0.95), (2.6, 0.08, 0.08), M['frame'])
    for k in range(14):
        cyl(f'ex_stone{k}', (R.uniform(-14, 2), R.uniform(-56, -42), 0), R.uniform(0.08, 0.2), 0.08, surf('ex_stonem', '#a89a82'), n=5)
    pigeons(frames)
    for lf in LIFE_FRONDS:
        if LIFE:
            base = lf.rotation_euler.y
            ph = R.random() * 6
            bake(lf, 'rotation_euler', 1, list(range(0, N, 2)),
                 [base + math.radians(4) * math.sin(f / FPS * 1.3 + ph) for f in range(0, N, 2)], 'LINEAR')
    shimmer()


def mule_cart(name, frames):
    """a two-wheeled cart behind a mule crossing the street, right to left (simple faceted 3D; no driver)"""
    wood = surf('cartwood', '#7a5a3a', blot=0.15, grain='x')
    hide = surf('mulehide', '#5e4a3c', blot=0.1)
    root = link(bpy.data.objects.new(name, None))
    parts = [box(name + '_bed', (0, 0, 1.0), (2.4, 1.4, 0.12), wood), box(name + '_sideL', (0, 0.68, 1.3), (2.4, 0.06, 0.5), wood),
             box(name + '_sideR', (0, -0.68, 1.3), (2.4, 0.06, 0.5), wood)]
    for e in (-1, 1):
        w = cyl(name + f'_wheel{e}', (0, 0, 0), 0.6, 0.08, wood, n=14)
        w.rotation_euler = (math.pi / 2, 0, 0)
        w.location = (0.2, e * 0.78, 0.6)
        parts.append(w)
        parts.append(box(name + f'_shaft{e}', (-2.0, e * 0.45, 0.95), (2.4, 0.07, 0.07), wood))
    parts += [box(name + '_mule', (-3.2, 0, 1.1), (1.5, 0.5, 0.6), hide), box(name + '_neck', (-4.0, 0, 1.45), (0.5, 0.3, 0.6), hide),
              box(name + '_head', (-4.35, 0, 1.6), (0.5, 0.25, 0.3), hide)]
    for kx in (-3.8, -2.6):
        for e in (-1, 1):
            parts.append(box(name + f'_leg{kx}{e}', (kx, e * 0.18, 0.4), (0.12, 0.12, 0.8), hide))
    for p_ in parts:
        p_.parent = root
    fr = list(range(N))
    bake_vec(root, 'location', fr, [(8 - 1.1 * f / FPS, -17.2, 0.0) for f in fr], interp='LINEAR')


def pigeons(frames):
    """pigeons on the railing piers and the balustrade; two take off at local 150 and cross the sky"""
    m = surf('pigeon', '#6c6f78', blot=0.1)
    spots = [(-3.0, -12.2, 2.62), (-3.25, -12.1, 2.62), (12.5, -12.2, 2.62), (0.6, -0.25, 6.62), (-1.2, -0.25, 6.62),
             (2.4, -0.25, 6.62), (-6.5, -0.25, 6.62)]
    for i, (x, y, z) in enumerate(spots):
        b = link(bpy.data.objects.new(f'pigeon{i}', None))
        body = box(f'pigeon{i}_b', (0, 0, 0.09), (0.26, 0.11, 0.12), m)
        head = box(f'pigeon{i}_h', (0.13, 0, 0.17), (0.07, 0.06, 0.06), m)
        body.parent = head.parent = b
        b.rotation_euler = (0, 0, R.uniform(0, 6.28))
        fr = list(range(0, N, 2))
        locs = []
        for f in fr:
            if i in (3, 4) and f >= 150:
                t = (f - 150) / FPS
                locs.append((x + 4.0 * t, y - 2.0 * t, z + 3.0 * t + 0.6 * t * t))
            else:
                locs.append((x, y, z + (0.02 if (f // 30 + i) % 5 == 0 else 0)))
        bake_vec(b, 'location', fr, locs, interp='LINEAR')


def shimmer():
    """heat shimmer on the far square: a light compositor displacement under a soft band mask"""
    if not LIFE:
        return
    sc.use_nodes = True
    nt = sc.node_tree
    rl = next((n for n in nt.nodes if n.type == 'R_LAYERS'), None) or nt.nodes.new('CompositorNodeRLayers')
    comp = next((n for n in nt.nodes if n.type == 'COMPOSITE'), None) or nt.nodes.new('CompositorNodeComposite')
    src = comp.inputs['Image'].links[0].from_socket if comp.inputs['Image'].links else rl.outputs['Image']
    tx = bpy.data.textures.new('shimmer', 'CLOUDS')
    tx.noise_scale = 0.08
    tn = nt.nodes.new('CompositorNodeTexture')
    tn.texture = tx
    mask = nt.nodes.new('CompositorNodeBoxMask')
    mask.x, mask.y, mask.width, mask.height = 0.55, 0.36, 0.9, 0.08
    mask.mask_type = 'ADD'
    blur = nt.nodes.new('CompositorNodeBlur')
    blur.size_x = blur.size_y = 30
    mul = nt.nodes.new('CompositorNodeMath')
    mul.operation = 'MULTIPLY'
    nt.links.new(mask.outputs['Mask'], blur.inputs['Image'])
    nt.links.new(tn.outputs['Value'], mul.inputs[0])
    nt.links.new(blur.outputs['Image'], mul.inputs[1])
    dsp = nt.nodes.new('CompositorNodeDisplace')
    nt.links.new(src, dsp.inputs['Image'])
    nt.links.new(mul.outputs[0], dsp.inputs['Vector'])
    dsp.inputs['X Scale'].default_value = 1.6
    dsp.inputs['Y Scale'].default_value = 0.8
    nt.links.new(dsp.outputs['Image'], comp.inputs['Image'])
    for f in (0, N - 1):
        tn.inputs['Offset'].default_value = (0.0, 0.004 * f, 0.002 * f)
        tn.inputs['Offset'].keyframe_insert('default_value', frame=f)


def shot_s11_16():
    # ch 10 return: from just inside the shut doors, a 28 mm push of 3.4 m down the aisle (fast to slow, ease out only),
    # tilting down 2 degrees in the last 60 frames; racks to the decree over 150-200
    def camf(f):
        t = f / (N - 1)
        u = 1 - (1 - min(1, t / 0.3)) ** 2 if t < 0.3 else 1.0
        y = 9.6 - (3.4 * (0.45 * u + 0.55 * t))
        p = Vector((0.0, y, 1.5)) + drift(f, 0.002)
        tilt = math.radians(2) * ease_io((f - (N - 60)) / 60)
        tgt = p + Vector((0, -10, -10 * math.tan(tilt)))
        fd = 12.0 + (abs(y - (-9.0)) - 12.0) * ease_io((f - 150) / 50)
        return p, tgt, 28, fd, 2.8
    bake_camera(camf)
    area('decree_warm', (0.3, -9.0, 2.1), (0, 0, 0), 0.4, 6, (1.0, 0.86, 0.66))


# ================================================================== run
for sx in (-1, 1):
    if sx in DOORS:
        DOORS[sx].rotation_euler.z = math.radians(95) * sx if (SPACE == 'ch' and CAMN in ('s11_04', 's11_05', 's11_06', 's11_07', 's11_08')) else 0.0
if CAMN == 's11_02':
    try:
        hs = json.load(open(os.path.join(INS, 'set.json')))
        GRIP_INSERT = tuple(hs.get('grip', (0.72 * hs['cells']['hand_walk']['w'], 0.66 * hs['cells']['hand_walk']['h'])))
    except Exception:
        pass
globals()['shot_' + CAMN]()
DRAPE = float(os.environ.get('DRAPE', '90'))
if DECREE and SPACE == 'ch':
    # (polish r3) the open sheet lies on the bench top at its front edge with the bottom panel draped down over the edge,
    # so the seal and the type face the room (the bench top itself is above eye height from the back of the room)
    dz = decree('decree_bench', DIMG, opens=(DRAPE, 168))
    dz.location = (0.35, -8.62, 1.812)
    dz.rotation_euler = (math.radians(-90), 0, math.radians(180 + 6))
    kl = bpy.data.lights.new('decree_kick', 'SPOT')
    kl.energy, kl.color, kl.spot_size, kl.spot_blend, kl.shadow_soft_size = 700, (1.0, 0.9, 0.75), math.radians(9), 0.5, 0.1
    ko = link(bpy.data.objects.new('decree_kick', kl))
    ko.location = (2.2, -6.5, 4.2)
    ko.rotation_euler = look_rot(ko.location, dz.location)
breathe_leaves()
if CAMN == 's11_12':
    shutter_tick(70)
if SPACE == 'ch':
    paper_breeze()
realise_all()
if os.environ.get('DEBUGCAM'):                       # a top view for light checks
    cam.animation_data_clear()
    camd.animation_data_clear()
    cam.location = (0, 0, 8.2)
    cam.rotation_euler = (0, 0, 0)
    camd.lens = 9
    camd.dof.use_dof = False
if MODE == 'move':
    for c in CARDS:
        keyed_swaps(c)
print('SET11', CAMN, 'frames', N, 'cards', len(CARDS), 'objects', len(bpy.data.objects), flush=True)
for l in LOG[:3] + [l for l in LOG if not l.startswith('off_bearing')][3:]:
    print('SET11 LOG', l, flush=True)
bl = [float(l.split()[-1]) for l in LOG if l.startswith('off_bearing')]
if bl:
    print('SET11 LOG officer bearing min %.0f max %.0f (fail < 140)' % (min(bl), max(bl)), flush=True)

# look_v2: interior mood (the sun shows through the windows, so the auto-guess may say day); fgdark on 03 / 04 / 07
lv = bpy.app.driver_namespace.get('look_v2')
if lv and os.environ.get('LOOK_V2'):
    sw = ['cardlight', 'levels', 'rim', 'contact', 'grade', 'key']
    if CAMN in ('s11_03', 's11_04', 's11_07'):
        sw.append('fgdark')
    try:
        lv['enable'](sw, mood='day' if SPACE == 'ext' else 'interior')
    except Exception as e:
        print('look_v2 enable failed', e, flush=True)

os.makedirs(OUT, exist_ok=True)
base_samples = ee.taa_render_samples


def render_frame(f, path):
    sc.frame_set(f)
    ee.taa_render_samples = 48 if (MODE == 'move' and f in SWAPS) else base_samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


if MODE == 'still':
    fr = os.environ.get('FRAMES')
    fl = [int(x) for x in fr.split(',')] if fr else [ED['H'], N - ED['H'] - 1]
    for f in fl:
        render_frame(f, os.path.join(OUT, f'set11_{CAMN}_f{f:03d}.png'))
else:
    d = os.path.join(OUT, CAMN)
    os.makedirs(d, exist_ok=True)
    step = int(os.environ.get('STEP', '1'))
    t0 = time.time()
    for f in range(0, N, step):
        p = os.path.join(d, f'{f:04d}.png')
        if os.path.exists(p) and not os.environ.get('FORCE'):
            continue
        render_frame(f, p)
    print('SET11 move done', CAMN, round(time.time() - t0), 's', flush=True)
