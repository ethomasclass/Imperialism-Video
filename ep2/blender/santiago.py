# Ep 2, cold open, chapter 8 and chapter 11: the road into Santiago de Cuba, 17 July 1898. Spain is surrendering the city
# to the U.S. Army; the Cuban Liberation Army under General Calixto Garcia, which fought for it, has been ordered not to
# enter. The picture: the American flag going up over the governor's palace beyond a guarded barrier in the wire line,
# and a ragged Cuban column stopped on the road outside. Built in the diorama style of ep1/blender (landing.py,
# havana.py), with the shared people kit, look.py and fx.py.
#
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/santiago.py -- <out_dir> [scale%] [mode]
#   (Blender 4.1, EEVEE legacy; CARDS=1 in the environment swaps the kit people for flat cards)
#   mode: still (default)  one frame from camera $CAM, written to <out_dir>/santiago_<cam>_<look>.png
#         open             the cold-open move, 20 s at 24 fps (480 frames) -> <out_dir>/open/0000.png ...
#         raise            the flag change on the palace roof, 6 s (144 frames) -> <out_dir>/raise/0000.png ...
#   environment:
#     CAM     wide | gate | profile | reverse | flag | high      (stills; 'profile' is the last frame of 'open')
#     LOOK    noon (default: hard high sun, hot haze) | afternoon (warmer, longer shadows) | evening (low orange sun,
#             long blue shadows; the Cuban column is left out unless COLUMN=1)
#     COLUMN  1 | 0   the Cuban column, Garcia, his officers and their cart (default 1; 0 in the evening look)
#     FLAG    us (default) | spain   which flag flies on the palace in the stills
#     SPANISH 1       two Spanish soldiers in rayadillo inside the line, by the crates (default off)
#     FRAME   the timeline frame a still is taken at (default 0); FRAMES=a,b,c or STEP=n thin an animated mode;
#             FORCE=1 re-renders frames already on disk
#
# Layout (metres): the gate at the origin, +y into the city, the road running in from -y. The wire line runs along x
# through the gate, the trench behind it (+y), a small stone blockhouse hard by the gate's left post and more along the
# line. The city climbs a hill to the left of the road, 110 to 330 m beyond the gate, and falls to the bay behind; the
# palace is at (-44, 280) with the cathedral to its left; one great hazy mountain stands behind. A hill behind the
# column, off to the right (190, -170), is the stand for the 'high' camera. The column stands on the left half of the
# road; the right half is the lane the 'open' camera backs down.
# Reference plates (mood, palette and layout): tests/ep2_preview/flow_in/plate_S1_santiago_road_gate.png for 'wide' and
# 'gate', plate_S2_santiago_from_hills.png for 'high'; people's colours from the concept sheets in the same folder.
#
# Sources and assumptions (an illustrative staging, not a documented spot):
#   - Santiago had no wall or stone gate in 1898. Its land defences were trenches, barbed-wire entanglements on wooden
#     posts and small blockhouses (fortines), so "the gate" here is a two-leaf timber-and-wire barrier where the road
#     crosses the wire, with sandbags and a stone blockhouse. Its exact form and place are invented; so are the tents,
#     crates, stacked rifles, cooking fire, handcart and telegraph line.
#   - The U.S. flag was raised over the governor's palace on the main square at noon on 17 July; the flag is the 45-star
#     one (ep1/blender/assets/us_flag_45.png). The palace and the cathedral are simplified stand-ins, placed side by side
#     so both read from the road; the real square has them on different sides. The pole and flag are large (9 m fly) so
#     the flag reads from 300 m.
#   - The city is far nearer the wire than it was and the hill is steeper, so it stacks up behind the gate as in plate S1.
#     The mountain, the bay's shape, the ships on it and the vantage hill are simplified from the plates, not surveyed.
#     No compass direction is fixed: the sun is put behind the camera's left shoulder in all three looks because flat
#     cards want the key from the camera's side, and the "noon" sun is 36 degrees off overhead (the real July noon sun at
#     Santiago is almost straight up) so that shadows read.
#   - U.S. infantry: dark blue shirt, light blue trousers, canvas leggings, drab campaign hat, blanket roll, Krag at
#     the order. Mambises: off-white cotton (the flag bearer in pale blue), straw hats, machetes, some rifles, some
#     barefoot; the Cuban flag. Garcia after his concept sheet: cream uniform, brown boots, white hair, straw hat held
#     to his chest. He stands on the right of the column's head, about 4 m behind its front rank and turned about
#     37 degrees right of the road, so the last frame of 'open' can show him in profile with the gate and flag behind
#     (a true profile of a man facing the gate squarely cannot have the gate behind him).
#   - People are kit figures; with CARDS=1 they are placeholder silhouettes in the costume's colours until the Ep 2
#     sprite sheets are drawn (add the costume names to SPRITE_SETS in render/cards_hook.py then). For hatted costumes
#     the kit's 'hair' colour is the hat's colour, so the placeholder's head reads as a hat. The scar, moustache and
#     goatee wait for Garcia's sprite. His hat is a small 3D prop parented to him and kept with the card.
#   - The Spanish flag in 'raise' is the plain red-yellow-red with a simple blob for the arms.
import bpy, bmesh, math, os, sys, random, time
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else '/tmp/santiago')   # (Blender on Windows resolves a relative path from the drive root)
SCALE = int(argv[1]) if len(argv) > 1 else 100
MODE = argv[2] if len(argv) > 2 else 'still'
# SEC=<seconds>: $CAM as a motion clip for the cut (mode 'motion'): 24 fps, a gentle camera move (see 'motion' under the
# cameras), the life pass as built for the open; frames to <out_dir>/<cam>/0000.png ...
MOT_SEC = float(os.environ.get('SEC', '0') or 0)
if MOT_SEC:
    MODE = 'motion'
LOOK_ = os.environ.get('LOOK', 'noon')
CAMN = os.environ.get('CAM', 'wide')
COLUMN = os.environ.get('COLUMN', '0' if LOOK_ == 'evening' else '1') == '1'
FLAGSTATE = os.environ.get('FLAG', 'us')
SPANISH = os.environ.get('SPANISH', '0') == '1'
EP1 = os.path.join(HERE, '..', '..', 'ep1', 'blender')
KIT = os.path.join(HERE, '..', '..', 'tests', 'blender_church')

# ---- the kit: helpers, light, sky and compositor from the church scene, and the people library
saved = sys.argv
sys.argv = [sys.argv[0], '--', '/tmp/unused', 'lib']
PG = {'__file__': os.path.join(KIT, 'people_samples.py'), '__name__': 'people'}
try:
    exec(compile(open(PG['__file__'], encoding='utf-8').read(), PG['__file__'], 'exec'), PG)
except Exception as e:
    if type(e).__name__ != 'LibDone':
        raise
sys.argv = saved
CG = PG['G']
box, prism, mesh_from, ico, cyl, empty, mat, lin = (CG[k] for k in ('box', 'prism', 'mesh_from', 'ico', 'cyl', 'empty', 'mat', 'lin'))
person, stand = PG['person'], PG['stand']
P = PG
CP = {'__name__': 'card_poses'}                                # named sprite poses (Garcia's profile, the glance, the seated)
exec(compile(open(os.path.join(HERE, 'card_poses.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_poses.py'), 'exec'), CP)
POSE = CP['POSE']
sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target', 'Human Armature', 'Human_Mesh'}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
FPS = 24
sc.render.fps = FPS
OPEN_MOVE = 20 * FPS                                          # the dolly itself always takes 20 s
# OPEN_SEC (env) > 20 makes the 'open' shot run the whole cold open: the 20 s dolly, then a slow push in on Garcia's
# profile (the lens creeping longer) so the picture never freezes under the rest of the narration (Ellis, Nov 27)
N = {'open': max(OPEN_MOVE, int(round(float(os.environ.get('OPEN_SEC', '20')) * FPS))), 'raise': 6 * FPS, 'motion': int(round(MOT_SEC * FPS))}.get(MODE, 1)
FRAME = int(os.environ.get('FRAME', '0'))
sc.frame_start, sc.frame_end = 0, max(N - 1, FRAME)
NK = max(N, FRAME + 1)                                        # frames that get keys
TQ = [math.floor(f / FPS * 12) / 12 for f in range(NK)]      # animation time, stepped at 12 fps
rnd = random.Random(1898)

# ---- palette
ROAD, ROAD_LT, ROAD_DK, RUT = '#cfa670', '#dcb984', '#b8915f', '#b08a5a'
GRASS, GRASS_LT, GRASS_DK, EARTH = '#aea067', '#c8b67a', '#8b8e54', '#b08c5c'
SCRUB = ['#6a7340', '#7a7f47', '#5d673a']
TREE = ['#55683a', '#62733f', '#70803f']
POST, POST_DK, WIRE = '#8a6f52', '#6b5540', '#4a4038'
TIMBER, TIMBER_DK, PLANK = '#7d5f41', '#5c4532', '#94775a'
BAG = ['#c2b08a', '#b5a47f', '#cdbd98']
STONE, STONE_DK, TILE, TILE_DK = '#b3a88f', '#8d8370', '#a5523c', '#8f4433'
WALLS = ['#eadcb6', '#d9b26a', '#dba59a', '#b7c9cf', '#efe8d6', '#d8c59a', '#e3c7a0', '#c9d3c4']
ROOFS = ['#a5553f', '#93483a', '#b06a50', '#bd7455', '#86412f', '#c2825c']
AZOTEA, PLAZA = '#e8dcc0', '#dccdaa'                         # flat roofs behind parapets; the paved squares
OPEN, SHUT = '#473d33', '#5d7a76'
PAL, PAL_LT, PAL_DK = '#e6cf96', '#f2e6c2', '#c9b07a'
CATH, CATH_LT, CATH_DK = '#e9dfc6', '#f4eedc', '#c8bda3'
PALM_TRUNK, PALM_SHAFT, FROND = '#b9b2a2', '#7f9a55', ['#4f6d37', '#5f7c3e']
CEIBA, CEIBA_DK = '#a39b8c', '#857d70'
CANVAS, IRON, WATER, MTN = '#e6e0cd', '#2f2e2b', '#3f6f9c', '#88a4bd'
BAYHILL = '#5f8250'


def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def smoother(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def adopt(parent, before):
    for ob in bpy.data.objects:
        if ob not in before and ob.parent is None and ob is not parent:
            ob.parent = parent


class Soup:
    """many small pieces in one mesh (wire, posts, houses, grass): quads, boxes and thin tubes"""

    def __init__(s):
        s.v, s.f = [], []

    def face(s, pts):
        a = len(s.v)
        s.v += [tuple(p) for p in pts]
        s.f.append(tuple(range(a, a + len(pts))))

    def box(s, x0, y0, z0, x1, y1, z1, yaw=0.0, at=(0.0, 0.0, 0.0)):
        ca, sa = math.cos(yaw), math.sin(yaw)
        a = len(s.v)
        for x, y, z in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)):
            s.v.append((at[0] + x * ca - y * sa, at[1] + x * sa + y * ca, at[2] + z))
        s.f += [tuple(a + i for i in q) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]

    def tube(s, p0, p1, r, n=4):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        if d.length < 1e-6:
            return
        rot = d.to_track_quat('Z', 'Y').to_matrix()
        a = len(s.v)
        for p in (p0, p1):
            for k in range(n):
                s.v.append(tuple(p + rot @ Vector((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0))))
        s.f += [(a + k, a + (k + 1) % n, a + n + (k + 1) % n, a + n + k) for k in range(n)]

    def build(s, name, col):
        return mesh_from(name, s.v, s.f, col) if s.f else None


class Lumps:
    """many low-poly lumps in one mesh (sandbags, stones, bushes, canopies)"""

    def __init__(s):
        s.bm = bmesh.new()
        s.n = 0

    def add(s, loc, r, sq=(1, 1, 1), seed=0, yaw=0.0, sub=1, jit=0.15):
        rr = random.Random(seed)
        ca, sa = math.cos(yaw), math.sin(yaw)
        for v in bmesh.ops.create_icosphere(s.bm, subdivisions=sub, radius=r)['verts']:
            x, y, z = (v.co[i] * sq[i] * (1 + rr.uniform(-jit, jit)) for i in range(3))
            v.co = Vector((loc[0] + x * ca - y * sa, loc[1] + x * sa + y * ca, loc[2] + z))
        s.n += 1

    def build(s, name, col):
        return CG['obj_from_bm'](name, s.bm, col) if s.n else s.bm.free()


# ================================================================ the ground
PX, PY = -44.0, 280.0                                         # the palace
HX, HILL_H = -95.0, 44.0                                      # the city hill's centre line and height
KNOLL = (190.0, -170.0, 150.0)                                # a hill behind the column, off to the right: the 'high' camera's stand


def Hgt(x, y):
    """ground height: dead flat on the road and round the gate (cards need flat ground), rolling beyond, a shallow valley
    inside the line, then the city's hill, falling to the bay behind"""
    flat = sstep(7, 26, abs(x))
    if -12 < y < 20:
        flat = min(flat, sstep(24, 50, abs(x)))
    if y > 20:
        flat = max(flat, sstep(20, 44, y))
    n = 0.38 * math.sin(x * 0.13 + 1.3) * math.sin(y * 0.11 + 0.4) + 0.2 * math.sin(x * 0.37) * math.sin(y * 0.29 + 2.0) \
        + 1.6 * math.sin(x * 0.021 + 0.7) * math.sin(y * 0.017 + 1.1) * sstep(30, 120, abs(x) + max(0.0, -y - 40))
    z = n * flat
    z += -5.0 * sstep(22, 62, y) * (1 - sstep(70, 120, y))
    z += HILL_H * sstep(90, 340, y) * math.exp(-((x - HX) / 300) ** 2) * (1 - sstep(390, 610, y)) - 9.0 * sstep(520, 640, y)
    z += KNOLL[2] * math.exp(-((x - KNOLL[0]) / 110) ** 2 - ((y - KNOLL[1]) / 130) ** 2) * sstep(15, 60, x)
    z += (15 * math.exp(-((x + 430) / 240) ** 2 - ((y - 60) / 200) ** 2) + 20 * math.exp(-((x - 520) / 280) ** 2 - ((y + 30) / 260) ** 2)) * sstep(70, 220, abs(x))
    return z


def _axis(steps):
    """coordinates from 0 outward: [(limit, step), ...]"""
    out, x = [0.0], 0.0
    for lim, st in steps:
        while x < lim - 1e-6:
            x += st
            out.append(x)
    return out


def ground_nu(name, xs, ys, hfun, col, seed=5, jit=0.28):
    rr = random.Random(seed)
    nx, ny = len(xs) - 1, len(ys) - 1
    verts, faces = [], []
    for j, y0 in enumerate(ys):
        for i, x0 in enumerate(xs):
            x = x0 + (rr.uniform(-jit, jit) * min(xs[i + 1] - x0, x0 - xs[i - 1]) if 0 < i < nx else 0.0)
            y = y0 + (rr.uniform(-jit, jit) * min(ys[j + 1] - y0, y0 - ys[j - 1]) if 0 < j < ny else 0.0)
            verts.append((x, y, hfun(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            if (i + j) % 2:
                faces += [(a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)]
            else:
                faces += [(a, a + 1, a + nx + 1), (a + 1, a + nx + 2, a + nx + 1)]
    return mesh_from(name, verts, faces, col)


_xp = _axis([(60, 3), (120, 6), (240, 12), (600, 30), (1800, 100)])
XS = [-v for v in _xp[:0:-1]] + _xp
_yp = _axis([(60, 3), (360, 10), (800, 20), (2400, 100)])
_yn = _axis([(60, 3), (150, 6), (300, 15), (900, 50)])
YS = [-v for v in _yn[:0:-1]] + _yp
ground_nu('terrain', XS, YS, Hgt, GRASS)
box('bay_water', -7000, 590, -4.2, 7000, 3600, -4.0, WATER)       # the bay behind the city (seen from the 'high' camera)


def bayhills(x, y):
    r = -12.0
    for cx, cy, sx, sy, h in ((-2300, 1500, 900, 700, 300), (-3400, 2500, 1100, 800, 420), (2300, 1300, 800, 600, 260), (3300, 2300, 1100, 800, 380),
                              (-900, 3700, 1500, 380, 330), (1400, 3800, 1600, 400, 390), (-1500, 900, 500, 250, 120), (1500, 800, 500, 220, 110),
                              (-260, 1900, 520, 300, 170), (260, 1500, 420, 240, 115), (-2900, 2000, 700, 500, 240)):   # (a headland on the right of
        # the 'high' frame and a second ridge on the left, so the bay is held between hills as in plate S2; all are hidden
        # behind the city's hill from the road)
        r += h * math.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
    return r


ground_nu('hills_bay', [-6000 + 200 * i for i in range(61)], [650 + 150 * j for j in range(26)], bayhills, BAYHILL, seed=13)
ships = Soup(), Soup()
for k, (x, y, L, yaw) in enumerate(((-300, 1250, 70, 0.3), (350, 1700, 90, -0.2), (-900, 2100, 80, 0.1), (900, 2500, 100, 0.4))):
    ships[0].box(-L / 2, -L * 0.07, 0, L / 2, L * 0.07, L * 0.07, yaw, (x, y, -4.0))
    ships[1].box(-L * 0.12, -L * 0.04, L * 0.07, L * 0.12, L * 0.04, L * 0.13, yaw, (x, y, -4.0))
    ships[0].box(-L * 0.02, -L * 0.02, L * 0.13, L * 0.03, L * 0.02, L * 0.24, yaw, (x, y, -4.0))
ships[0].build('bay_ships', '#3f454c')
ships[1].build('bay_ships_house', '#d9d2bd')


def mtn(x, y):
    r = 0.0
    for cx, cy, sx, sy, h in ((-1500, 5600, 2300, 1000, 1500), (-4300, 6000, 1800, 900, 1150), (2600, 6000, 2400, 800, 760), (5600, 5600, 2000, 900, 600),
                              (-300, 5000, 1300, 600, 900), (1500, 5200, 1300, 600, 520), (-3200, 4900, 1300, 500, 600), (7400, 4800, 1800, 700, 500)):
        r += h * math.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
    return r - 6.0 + 26 * math.sin(x * 0.004) * math.sin(y * 0.005)


ground_nu('hills_far', [-9000 + 450 * i for i in range(41)], [3200 + 350 * j for j in range(17)], mtn, MTN, seed=9, jit=0.34)   # one great hazy mountain
# low ridges behind the Cuban column too (the view back down the road, from inside the gate)
ground_nu('hills_back', [-6000 + 300 * i for i in range(41)], [-5200 + 200 * j for j in range(19)],
          lambda x, y: 330 * math.exp(-((x + 1500) / 1700) ** 2 - ((y + 3600) / 600) ** 2) + 260 * math.exp(-((x - 2200) / 1500) ** 2 - ((y + 3300) / 520) ** 2)
          + 120 * math.exp(-((x - 300) / 900) ** 2 - ((y + 2500) / 400) ** 2) - 8.0, '#7f9a84', seed=11)

# ---- the road: flat dirt up to the gate, draped down into the valley and up to the first houses beyond it
RW = 3.6                                                      # half width


def road_x(y):
    return 0.0 if y < 34 else 20.0 * sstep(34, 110, y) - 12.0 * sstep(70, 125, y)


rr = random.Random(3)
RV, RF = [], []
ys_r = [-400 + 6.0 * k for k in range(67)] + [2.0 + 4.0 * k for k in range(1, 32)]
for k, y in enumerate(ys_r):
    xc = road_x(y)
    wl, wr = RW + rr.uniform(-0.25, 0.3), RW + rr.uniform(-0.25, 0.3)
    lift = 0.02 if y < 34 else 0.14
    for x in (xc - wl, xc - wl * 0.35, xc + wr * 0.35, xc + wr):
        RV.append((x, y, (0.0 if y < 34 else Hgt(x, y)) + lift))
    if k:
        a = (k - 1) * 4
        RF += [(a + i, a + i + 1, a + i + 5, a + i + 4) for i in range(3)]
mesh_from('road', RV, RF, ROAD)
ruts, tracks = Soup(), Soup()
for k in range(420):                                          # ruts and wheel tracks: long thin darker and lighter streaks
    x = rr.choice([-2.4, -0.85, -0.7, 0.7, 0.85, 2.3]) + rr.uniform(-0.35, 0.35)
    y = rr.uniform(-140, 30)
    Ls, w = rr.uniform(1.5, 6.0), rr.uniform(0.05, 0.16)
    (ruts if k % 2 else tracks).face([(x, y, 0.04), (x + w, y + Ls * 0.3, 0.04), (x + w * 0.4, y + Ls, 0.04)])
for sx in (-0.8, 0.8):                                        # the two cart ruts down the middle
    for k in range(80):
        y = -150 + k * 2.3
        x0, x1 = sx + 0.12 * math.sin(y * 0.21 + sx), sx + 0.12 * math.sin((y + 2.3) * 0.21 + sx)
        ruts.face([(x0 - 0.09, y, 0.035), (x0 + 0.09, y, 0.035), (x1 + 0.09, y + 2.3, 0.035), (x1 - 0.09, y + 2.3, 0.035)])
ruts.build('ruts', RUT)
tracks.build('tracks', ROAD_LT)

# ---- patches of bare earth and bleached grass, stones, tufts and scrub
pl, pd, pe = Soup(), Soup(), Soup()
for k in range(260):
    x, y = rr.uniform(-110, 110), rr.uniform(-150, 60)
    if abs(x) < RW + 0.6 and y < 34:
        continue
    r, a0, n = rr.uniform(1.2, 5.5), rr.uniform(0, 6.28), rr.randint(5, 7)
    pts = [(x + r * rr.uniform(0.6, 1.0) * math.cos(a0 + 6.283 * i / n), y + r * rr.uniform(0.6, 1.0) * math.sin(a0 + 6.283 * i / n)) for i in range(n)]
    (pl, pd, pe)[k % 3].face([(px, py, Hgt(px, py) + 0.035) for px, py in pts])
bg_, bo_ = Soup(), Soup()
for k in range(1000):
    x, y = (rr.uniform(-800, 800), rr.uniform(-600, 620)) if k < 900 else (KNOLL[0] + rr.uniform(-110, 60), KNOLL[1] + rr.uniform(-60, 130))
    if abs(x - road_x(y)) < 9 and y < 130 or Hgt(x, y) < 0.5 and y > 500:
        continue
    r, a0, n = rr.uniform(5, 16) * (1.0 if abs(x) < 150 and abs(y) < 150 else 1.8), rr.uniform(0, 6.28), rr.randint(5, 7)
    pts = [(x + r * rr.uniform(0.6, 1.0) * math.cos(a0 + 6.283 * i / n), y + r * rr.uniform(0.6, 1.0) * math.sin(a0 + 6.283 * i / n)) for i in range(n)]
    c = (x, y, Hgt(x, y) + 0.3)
    S_ = bg_ if k % 2 else bo_
    for i in range(n):                                        # a fan, so the patch can follow the slope
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        S_.face([c, (ax, ay, Hgt(ax, ay) + 0.06), (bx, by, Hgt(bx, by) + 0.06)])
rg_ = random.Random(2024)                                     # (review pass: its own random stream, so the dressing laid down
for k in range(900):                                          # after this keeps its places) more and bigger green far off: the
    x, y = rg_.uniform(-800, 800), rg_.uniform(40, 620) if k % 4 else rg_.uniform(-600, 40)   # valley, the city's slopes and
    if math.hypot(x, y + 20) < 140 or abs(x - road_x(y)) < 12 or Hgt(x, y) < 0.5 and y > 500:   # the hills read green from the
        continue                                              # 'high' camera, as in plate S2; the verges stay dry gold (plate S1)
    r, a0, n = rg_.uniform(10, 30), rg_.uniform(0, 6.28), rg_.randint(5, 7)
    pts = [(x + r * rg_.uniform(0.6, 1.0) * math.cos(a0 + 6.283 * i / n), y + r * rg_.uniform(0.6, 1.0) * math.sin(a0 + 6.283 * i / n)) for i in range(n)]
    c = (x, y, Hgt(x, y) + 0.34)
    S_ = bg_ if k % 3 else bo_
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        S_.face([c, (ax, ay, Hgt(ax, ay) + 0.08), (bx, by, Hgt(bx, by) + 0.08)])
bg_.build('patch_green', '#7f8c50')
bo_.build('patch_olive', '#9d9a5a')
pl.build('patch_lt', GRASS_LT)
pd.build('patch_dk', GRASS_DK)
pe.build('patch_earth', EARTH)
stones, rocks = Lumps(), Lumps()
for k in range(240):
    side = rr.choice((-1, 1))
    x = side * (RW + rr.uniform(-0.9, 2.2)) if k % 4 else rr.uniform(-RW, RW)
    y = rr.uniform(-90, 28)
    r = rr.uniform(0.04, 0.13) if abs(x) < RW else rr.uniform(0.06, 0.28)
    stones.add((x, y, r * 0.3), r, (1.2, 1.0, 0.6), 700 + k, rr.uniform(0, 3))
for k, (x, y, r) in enumerate(((-6.8, -9.5, 0.55), (-7.6, -10.1, 0.35), (8.4, -19.0, 0.6), (-9.5, -31.0, 0.7), (7.4, -44.0, 0.5), (-12.0, -3.5, 0.45), (13.5, -6.0, 0.6))):
    rocks.add((x, y, r * 0.35), r, (1.3, 1.0, 0.7), 900 + k, k * 1.3, sub=2)
stones.build('stones', '#a89c86')
rocks.build('rocks', '#958a76')
tl, td = Soup(), Soup()
for k in range(1700):                                         # grass tufts: thick along the road's edges, thinner in the field
    if k % 3:
        x = rr.choice((-1, 1)) * (RW + abs(rr.gauss(0.5, 1.6)))
        y = rr.uniform(-70, 30)
    else:
        x, y = rr.uniform(-40, 40), rr.uniform(-80, 40)
    if abs(x) < RW - 0.2 and y < 34 or (abs(x) < 2.6 and y >= 34):
        continue
    z = Hgt(x, y)
    for b in range(4):
        a, h, w = rr.uniform(0, 6.28), rr.uniform(0.12, 0.34), rr.uniform(0.02, 0.04)
        bx, by = x + rr.uniform(-0.12, 0.12), y + rr.uniform(-0.12, 0.12)
        (tl if (k + b) % 2 else td).face([(bx - w * math.cos(a), by - w * math.sin(a), z), (bx + w * math.cos(a), by + w * math.sin(a), z),
                                          (bx + rr.uniform(-0.15, 0.15), by + rr.uniform(-0.15, 0.15), z + h)])
tl.build('tufts_lt', '#d6c27c')
td.build('tufts_dk', '#a39a58')
bush = [Lumps(), Lumps(), Lumps()]
for k in range(230):
    x, y = (rr.uniform(-130, 130), rr.uniform(-140, 110)) if k < 170 else (KNOLL[0] + rr.uniform(-90, 30), KNOLL[1] + rr.uniform(-20, 110))
    if abs(x - road_x(y)) < 6.5 or (-6 < y < 22 and abs(x) < 28) or (abs(x - 3) < 9 and -30 < y < 0):
        continue
    r = rr.uniform(0.5, 1.5)
    for j in range(rr.randint(1, 3)):
        bush[(k + j) % 3].add((x + rr.uniform(-1, 1) * r, y + rr.uniform(-1, 1) * r, Hgt(x, y) + r * 0.45), r * rr.uniform(0.6, 1.0), (1.2, 1.1, 0.75), 1200 + k * 3 + j, sub=2, jit=0.2)
for c in range(3):
    bush[c].build(f'scrub{c}', SCRUB[c])

# ================================================================ the wire line, the gate, the trench
GW = 2.4                                                      # the gate posts stand at x = +-GW


def YW(x):
    """the front row of the wire: straight through the gate, bending back toward the city on the flanks"""
    return 0.0007 * max(0.0, abs(x) - 12.0) ** 2


posts, posts_dk, wire = Soup(), Soup(), Soup()
ROWS = (0.0, 1.5, 3.0)
row_pts = {}
for side in (-1, 1):
    for r, off in enumerate(ROWS):
        pts = []
        x = GW + 2.2 + (0.0 if r == 0 else 2.6 + r * 0.6) + (r % 2) * 1.2
        while x < 150:
            xx = side * (x + rr.uniform(-0.3, 0.3))
            yy = YW(xx) + off + rr.uniform(-0.15, 0.15)
            zz = Hgt(xx, yy)
            h = 1.35 + rr.uniform(-0.1, 0.12)
            lx, ly = rr.uniform(-0.07, 0.07), rr.uniform(-0.07, 0.07)
            (posts if rr.random() < 0.6 else posts_dk).tube((xx, yy, zz - 0.05), (xx + lx, yy + ly, zz + h), 0.055 if x < 60 else 0.08, n=4)
            pts.append(Vector((xx + lx, yy + ly, zz + h)))
            x += 2.5 if x < 70 else 4.0
        row_pts[(side, r)] = pts
        first = Vector((side * GW, 0.0, 1.45)) if r == 0 else None       # the front row is tied off to the gate post
        chain = ([first] if first else []) + pts
        for i in range(len(chain) - 1):
            a, b = chain[i], chain[i + 1]
            near = abs(a.x) < 60
            for fz in ((0.25, 0.52, 0.8, 1.0) if near else (0.4, 0.95)):
                wire.tube((a.x, a.y, a.z - (1 - fz) * 1.3), (b.x, b.y, b.z - (1 - fz) * 1.3), 0.011 if near else 0.03, n=3)
    for r in (0, 1):                                          # the apron: wire zigzagging between the rows
        A, B = row_pts[(side, r)], row_pts[(side, r + 1)]
        for i in range(min(len(A), len(B)) - 1):
            if abs(A[i].x) > 80:
                break
            wire.tube(A[i], (B[i].x, B[i].y, B[i].z - 1.2), 0.011, n=3)
            wire.tube((A[i + 1].x, A[i + 1].y, A[i + 1].z - 1.2), B[i], 0.011, n=3)
posts.build('wire_posts', POST)
posts_dk.build('wire_posts_dk', POST_DK)

# the gate: two heavy posts, braced, and a two-leaf timber gate strung with wire, shut
for sx in (-1, 1):
    box(f'gate_post{sx}', sx * GW - 0.17, -0.17, 0.0, sx * GW + 0.17, 0.17, 2.3, TIMBER)
    box(f'gate_cap{sx}', sx * GW - 0.22, -0.22, 2.3, sx * GW + 0.22, 0.22, 2.38, TIMBER_DK)
    cyl(f'gate_brace{sx}', (sx * (GW + 0.1), 0.15, 1.7), (sx * (GW + 0.5), 1.9, 0.0), 0.07, 0.07, TIMBER_DK, n=5)
    cyl(f'gate_brace_o{sx}', (sx * (GW + 0.15), 0.0, 1.6), (sx * (GW + 1.7), 0.1, 0.0), 0.06, 0.06, TIMBER_DK, n=5)
    xa, xb = sx * (GW - 0.2), sx * 0.06                       # the leaf: from the post to the middle
    x0, x1 = min(xa, xb), max(xa, xb)
    for z0, z1 in ((0.18, 0.3), (1.33, 1.45)):
        box(f'gate_rail{sx}{z0}', x0, -0.05, z0, x1, 0.05, z1, PLANK)
    for xs_ in (x0, x1 - 0.1, (x0 + x1) / 2 - 0.05):
        box(f'gate_stile{sx}{xs_:.2f}', xs_, -0.045, 0.18, xs_ + 0.1, 0.045, 1.45, PLANK)
    cyl(f'gate_diag{sx}', (xa, 0.0, 0.26), (xb, 0.0, 1.38), 0.045, 0.045, TIMBER, n=4)
    for z in (0.48, 0.68, 0.88, 1.08, 1.22):
        wire.tube((x0, -0.06, z), (x1, -0.06, z), 0.011, n=3)
    box(f'gate_hinge{sx}', sx * (GW - 0.2) - 0.03, -0.07, 1.2, sx * (GW - 0.2) + 0.03, 0.07, 1.32, IRON)
box('gate_bar', -0.5, -0.11, 0.86, 0.5, -0.06, 0.96, TIMBER_DK)   # the drop bar across the two leaves
box('gate_lamp', GW - 0.09, -0.3, 1.8, GW + 0.09, -0.17, 2.06, IRON)
wire.build('wire', WIRE)


def ribbon_x(name, x0, x1, yfun, section, col, step=3.0, taper=True):
    """a bank or ditch running along x: `section` is [(dy, z), ...] across it, on the ground"""
    n = max(1, int(abs(x1 - x0) / step))
    V, F = [], []
    m = len(section)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        k = 0.0 if (taper and i in (0, n)) else 1.0
        y = yfun(x)
        V += [(x + (0.0 if j in (0, m - 1) else math.sin(i * 1.7 + j) * 0.12), y + dy, Hgt(x, y + dy) + dz * k * (1 + 0.12 * math.sin(i * 2.3 + j))) for j, (dy, dz) in enumerate(section)]
        if i:
            a = (i - 1) * m
            F += [(a + j, a + j + 1, a + m + j + 1, a + m + j) for j in range(m - 1)]
    return mesh_from(name, V, F, col)


YT = lambda x: YW(x) + 6.6                                    # the trench, behind the wire
for k, (xa, xb) in enumerate(((5.6, 150.0), (-9.6, -150.0))):
    ribbon_x(f'trench{k}', xa, xb, YT, [(0.0, 0.03), (1.3, 0.03)], '#5e4a38', taper=False)
    ribbon_x(f'parapet{k}', xa, xb, YT, [(-2.0, 0.0), (-1.2, 0.42), (-0.35, 0.55), (0.0, 0.03)], EARTH)
    ribbon_x(f'parados{k}', xa, xb, YT, [(1.3, 0.03), (1.7, 0.3), (2.6, 0.0)], EARTH)

bags = [Lumps(), Lumps(), Lumps()]


def bag_wall(path, courses, seed):
    """sandbags laid along a polyline, the courses breaking joint"""
    rb = random.Random(seed)
    pts = [Vector((x, y, 0.0)) for x, y in path]
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum((b - a).length for a, b in segs)
    for c in range(courses):
        d = 0.3 if c % 2 else 0.0
        while d < total - (0.15 if c % 2 else 0.0) - c * 0.12:
            dd = d
            for a, b in segs:
                L = (b - a).length
                if dd <= L:
                    p = a + (b - a) * (dd / L)
                    yaw = math.atan2(b.y - a.y, b.x - a.x)
                    break
                dd -= L
            bags[rb.randint(0, 2)].add((p.x + rb.uniform(-0.03, 0.03), p.y + rb.uniform(-0.03, 0.03), Hgt(p.x, p.y) + 0.1 + c * 0.185),
                                       1.0, (0.33, 0.2, 0.115), rb.randint(0, 9999), yaw + rb.uniform(-0.08, 0.08), jit=0.1)
            d += 0.6


bag_wall([(GW + 0.45, -0.35), (4.2, -1.3), (5.9, -1.2), (7.0, -0.35)], 5, 2)             # the sandbag wing outside the gate, on the right
bag_wall([(-8.3, -0.2), (-8.4, 2.6), (-8.2, 5.2)], 3, 3)                                 # by the blockhouse's outer wall
for k, x in enumerate((9.0, 16.0, 27.0, -17.0, -26.0, -38.0)):                          # loophole stretches on the parapet
    bag_wall([(x, YT(x) - 0.55), (x + 3.0, YT(x + 3.0) - 0.55)], 2, 10 + k)
for c in range(3):
    ob = bags[c].build(f'sandbags{c}', BAG[c])

# ================================================================ the blockhouse (fortin): stone below, timber above
def blockhouse(tag, x0, y0, w=4.1, h=3.3, door='e'):
    """a fortin: one square stone room with loopholes, a timber wall plate and a pyramid of clay tiles"""
    z0 = min(Hgt(x0, y0), Hgt(x0 + w, y0 + w)) - 0.3
    x1, y1 = x0 + w, y0 + w
    box(f'{tag}_foot', x0 - 0.22, y0 - 0.22, z0, x1 + 0.22, y1 + 0.22, z0 + 0.75, STONE_DK)
    box(f'{tag}_stone', x0, y0, z0, x1, y1, z0 + h + 0.3, STONE)
    box(f'{tag}_plate', x0 - 0.12, y0 - 0.12, z0 + h + 0.3, x1 + 0.12, y1 + 0.12, z0 + h + 0.48, TIMBER_DK)
    for k in range(4):                                        # quoins up the front corners
        for xq in (x0 - 0.04, x1 - 0.36):
            box(f'{tag}_q{k}{xq:.1f}', xq, y0 - 0.05, z0 + 0.8 + k * 0.62, xq + 0.4, y0 + 0.1, z0 + 1.1 + k * 0.62, STONE_DK)
    for k in range(2):                                        # loopholes, splayed: front, back and both sides
        u = 1.25 + k * (w - 2.5)
        for nm, bx in (('f', (x0 + u - 0.1, y0 - 0.04, x0 + u + 0.1, y0 + 0.06)), ('b', (x0 + u - 0.1, y1 - 0.06, x0 + u + 0.1, y1 + 0.04)),
                       ('w', (x0 - 0.04, y0 + u - 0.1, x0 + 0.06, y0 + u + 0.1)), ('e', (x1 - 0.06, y0 + u - 0.1, x1 + 0.04, y0 + u + 0.1))):
            if nm == door and k == 1:
                continue
            box(f'{tag}_loop{nm}{k}', bx[0], bx[1], z0 + 1.75, bx[2], bx[3], z0 + 2.4, OPEN)
            box(f'{tag}_sill{nm}{k}', bx[0] - 0.08, bx[1] - 0.03, z0 + 1.62, bx[2] + 0.08, bx[3] + 0.03, z0 + 1.75, STONE_DK)
    if door == 'e':
        box(f'{tag}_door', x1 - 0.04, y1 - 1.75, z0 + 0.55, x1 + 0.06, y1 - 0.8, z0 + 2.5, TIMBER_DK)
        box(f'{tag}_lintel', x1 - 0.04, y1 - 1.9, z0 + 2.5, x1 + 0.12, y1 - 0.65, z0 + 2.72, STONE_DK)
        box(f'{tag}_step', x1, y1 - 1.85, z0, x1 + 0.7, y1 - 0.7, z0 + 0.5, STONE_DK)
    e0, zr = 0.6, z0 + h + 0.48
    cx_, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
    mesh_from(f'{tag}_roof', [(x0 - e0, y0 - e0, zr), (x1 + e0, y0 - e0, zr), (x1 + e0, y1 + e0, zr), (x0 - e0, y1 + e0, zr), (cx_, cy_, zr + 1.9),
                              (x0 - e0, y0 - e0, zr - 0.12), (x1 + e0, y0 - e0, zr - 0.12), (x1 + e0, y1 + e0, zr - 0.12), (x0 - e0, y1 + e0, zr - 0.12)],
              [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (5, 8, 7, 6), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 5, 0)], TILE)
    for k in range(4):                                        # hip tiles down the four ridges
        xa, ya = (x0 - e0, x1 + e0, x1 + e0, x0 - e0)[k], (y0 - e0, y0 - e0, y1 + e0, y1 + e0)[k]
        cyl(f'{tag}_hip{k}', (xa, ya, zr + 0.03), (cx_, cy_, zr + 1.95), 0.09, 0.07, TILE_DK, n=5)
    ico(f'{tag}_knob', (cx_, cy_, zr + 2.0), 0.16, TILE_DK, 1)


blockhouse('bh', -7.7, 0.5)                                   # the one at the gate
blockhouse('bh2', -66.0, YW(-66.0) + 4.0, door='x')           # others along the line, as the real line had
blockhouse('bh3', 58.0, YW(58.0) + 4.0, door='x')
blockhouse('bh4', 128.0, YW(128.0) + 4.5, door='x')
blockhouse('bh5', 118.0, -118.0, door='x')                    # and on the slope of the vantage hill
blockhouse('bh6', 146.0, -196.0, door='x')
tel = Soup(), Soup()                                          # the telegraph line into the city along the road
TP = [(road_x(y) + 4.7, y) for y in (10.0, 38.0, 66.0, 94.0, 120.0)]
for k, (x, y) in enumerate(TP):
    z = Hgt(x, y)
    tel[0].tube((x, y, z - 0.2), (x + 0.05, y, z + 7.6), 0.1, n=6)
    tel[0].box(-0.75, -0.05, 6.8, 0.75, 0.05, 6.93, 0.0, (x, y, z))
    if k:
        px_, py_ = TP[k - 1]
        pz_ = Hgt(px_, py_)
        for dx in (-0.6, 0.6):
            for i in range(6):                                # the wires sag between the poles
                u0, u1 = i / 6, (i + 1) / 6
                sag = lambda u: -0.9 * 4 * u * (1 - u)
                tel[1].tube((px_ + dx + (x - px_) * u0, py_ + (y - py_) * u0, pz_ + 6.95 + (z - pz_) * u0 + sag(u0)),
                            (px_ + dx + (x - px_) * u1, py_ + (y - py_) * u1, pz_ + 6.95 + (z - pz_) * u1 + sag(u1)), 0.016, n=3)
tel[0].build('telegraph_poles', '#6b5a48')
tel[1].build('telegraph_wires', '#2b2a28')

# ================================================================ props: crates, a handcart, stacked rifles, tents, a fire
def crate(name, x, y, z, yaw, w=0.75, d=0.42, h=0.34, col='#8b7a55'):
    b4 = set(bpy.data.objects)
    box(name, -w / 2, -d / 2, 0.0, w / 2, d / 2, h, col)
    box(name + 'lid', -w / 2 - 0.015, -d / 2 - 0.015, h - 0.05, w / 2 + 0.015, d / 2 + 0.015, h, '#7a6a48')
    for sx in (-1, 1):
        box(f'{name}cl{sx}', sx * (w / 2 - 0.1) - 0.03, -d / 2 - 0.02, 0.0, sx * (w / 2 - 0.1) + 0.03, d / 2 + 0.02, h + 0.005, '#6b5a40')
    e = empty(name + '_e', (x, y, z))
    adopt(e, b4)
    e.rotation_euler = (0, 0, math.radians(yaw))
    return e


for k, (x, y, z, yaw) in enumerate(((4.2, 2.6, 0, 8), (5.0, 2.7, 0, -4), (4.6, 2.65, 0.34, 3), (5.9, 2.9, 0, 30), (4.4, 3.3, 0, 95),
                                    (-4.7, -1.1, 0, -12), (-5.5, -1.0, 0, 6), (-5.1, -1.05, 0.34, -20))):
    crate(f'crate{k}', x, y, z, yaw)
cyl('barrel', (5.9, 4.4, 0.0), (5.9, 4.4, 0.9), 0.3, 0.3, '#7a5f44', n=10)
cyl('barrel_hoop', (5.9, 4.4, 0.6), (5.9, 4.4, 0.66), 0.31, 0.31, IRON, n=10)
arms = Soup(), Soup()
for k, (x, y) in enumerate(((3.4, 6.4), (7.6, 9.0))):         # Krags stacked in threes inside the gate
    for j in range(3):
        a = 2.1 * j + k
        p0, p1 = Vector((x + 0.38 * math.cos(a), y + 0.38 * math.sin(a), 0.0)), Vector((x - 0.05 * math.cos(a), y - 0.05 * math.sin(a), 1.2))
        arms[0].tube(p0, p0 + (p1 - p0) * 0.62, 0.035, n=5)
        arms[1].tube(p0 + (p1 - p0) * 0.6, p1, 0.016, n=4)
tents = Soup()
for k, (x, y, yaw) in enumerate(((12.0, 14.0, 0.2), (15.5, 15.0, 0.1), (19.0, 14.5, 0.3), (13.5, 20.0, 0.15), (17.5, 21.0, 0.25), (-16.0, 15.0, -0.2), (-19.5, 16.0, -0.1))):
    ca, sa = math.cos(yaw), math.sin(yaw)
    T = lambda u, v, w_: (x + u * ca - v * sa, y + u * sa + v * ca, Hgt(x, y) + w_)
    tents.face([T(-0.9, -1.0, 0), T(-0.9, 1.0, 0), T(0, 1.0, 1.0), T(0, -1.0, 1.0)])
    tents.face([T(0.9, 1.0, 0), T(0.9, -1.0, 0), T(0, -1.0, 1.0), T(0, 1.0, 1.0)])
    tents.face([T(-0.9, 1.0, 0), T(0.9, 1.0, 0), T(0, 1.0, 1.0)])
tents.build('tents', CANVAS)
FIRE = (10.0, 17.5)
for j in range(3):
    a = 2.1 * j
    cyl(f'fire_pole{j}', (FIRE[0] + 0.7 * math.cos(a), FIRE[1] + 0.7 * math.sin(a), Hgt(*FIRE)), (FIRE[0], FIRE[1], Hgt(*FIRE) + 1.5), 0.03, 0.03, TIMBER_DK, n=4)
ico('fire_pot', (FIRE[0], FIRE[1], Hgt(*FIRE) + 0.55), 0.2, IRON, 1, (1, 1, 0.8))
ico('fire_ash', (FIRE[0], FIRE[1], Hgt(*FIRE) + 0.03), 0.45, '#5a5048', 1, (1, 1, 0.15))


def handcart(x, y, rz):
    b4 = set(bpy.data.objects)
    box('cart_bed', -0.65, -1.0, 0.62, 0.65, 1.0, 0.72, PLANK)
    for sx in (-1, 1):
        box(f'cart_side{sx}', sx * 0.65 - 0.03, -1.0, 0.72, sx * 0.65 + 0.03, 1.0, 1.02, PLANK)
        cyl(f'cart_wheel{sx}', (sx * 0.72, 0.0, 0.52), (sx * 0.8, 0.0, 0.52), 0.52, 0.52, TIMBER_DK, n=14)
        cyl(f'cart_hub{sx}', (sx * 0.8, 0.0, 0.52), (sx * 0.87, 0.0, 0.52), 0.09, 0.09, IRON, n=6)
        cyl(f'cart_shaft{sx}', (sx * 0.55, -1.0, 0.66), (sx * 0.5, -2.5, 0.2), 0.04, 0.035, TIMBER, n=5)
    box('cart_back', -0.65, 0.97, 0.72, 0.65, 1.03, 1.02, PLANK)
    cyl('cart_leg', (0.0, 0.85, 0.62), (0.0, 0.9, 0.0), 0.035, 0.035, TIMBER, n=4)
    box('cart_box0', -0.5, -0.7, 0.72, 0.2, -0.25, 1.05, '#8b7a55')
    box('cart_box1', -0.35, 0.0, 0.72, 0.4, 0.45, 1.02, '#7f6f4c')
    ico('cart_sack', (0.2, 0.62, 0.92), 0.3, '#c8b98f', 1, (1.1, 0.9, 0.7))
    ico('cart_sack2', (-0.25, -0.05, 1.12), 0.26, '#bfae84', 1, (1.2, 0.9, 0.6))
    e = empty('handcart', (x, y, 0))
    adopt(e, b4)
    e.rotation_euler = (0, 0, math.radians(rz))
    return e


# ================================================================ trees: royal palms, the ceiba, far trees
ptr, psh, pf = Soup(), Soup(), (Soup(), Soup())
PALM_TOPS = []                                                # (crown centre, frond length): the wind's pivots


def royal_palm(x, y, h, seed, L=4.3, n=13):
    rp = random.Random(seed)
    z0 = Hgt(x, y) - 0.2
    prof = [(0.0, 0.34), (0.12, 0.3), (0.45, 0.33), (0.75, 0.26), (1.0, 0.2)]     # the royal palm's swollen grey trunk
    lean = rp.uniform(-0.01, 0.01)
    for (s0, r0), (s1, r1) in zip(prof, prof[1:]):
        a = len(ptr.v)
        for s, r in ((s0, r0), (s1, r1)):
            for k in range(7):
                ptr.v.append((x + lean * h * s + r * math.cos(6.283 * k / 7), y + r * math.sin(6.283 * k / 7), z0 + h * s))
        ptr.f += [(a + k, a + (k + 1) % 7, a + 7 + (k + 1) % 7, a + 7 + k) for k in range(7)]
    top = Vector((x + lean * h, y, z0 + h))
    psh.tube(top, top + Vector((0, 0, 1.7)), 0.2, n=7)        # the green crownshaft
    top = top + Vector((0, 0, 1.6))
    PALM_TOPS.append((top.copy(), L))
    for k in range(n):
        ang = 6.283 * k / n + rp.uniform(-0.2, 0.2)
        up = rp.uniform(-0.2, 0.75)
        ca, sa = math.cos(ang), math.sin(ang)
        S = pf[k % 2]
        a = len(S.v)
        seg = 6
        for i in range(seg + 1):
            s = i / seg
            px, pz = L * s, L * (up * s - 0.62 * s * s)
            w = 0.5 * math.sin(math.pi * min(1, s * 1.1)) + 0.04
            for dy, dz in ((-w, -0.22 * w), (0.0, 0.1), (w, -0.22 * w)):
                S.v.append((top.x + px * ca - dy * sa, top.y + px * sa + dy * ca, top.z + pz + dz))
        for i in range(seg):
            b = a + i * 3
            S.f += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]


for i, (x, y, h) in enumerate(((-31.0, 15.0, 17), (22.5, -11.0, 19), (9.6, -31.0, 17), (25.0, -24.0, 16), (-26.0, 27.0, 20), (-33.0, 9.0, 16), (21.0, 11.0, 18), (29.0, 24.0, 21), (-10.5, -33.0, 18), (-13.5, -55.0, 19),
                               (12.5, -47.0, 17), (15.0, -74.0, 20), (-34.0, -20.0, 18), (38.0, -12.0, 17), (-48.0, 40.0, 19), (52.0, 46.0, 18),
                               (-70.0, 4.0, 17), (66.0, 10.0, 19), (-24.0, 64.0, 18), (34.0, 70.0, 20), (-58.0, -60.0, 18), (44.0, -70.0, 19),
                               (PX - 54.0, PY + 16.0, 19), (PX + 26.0, PY + 24.0, 21), (PX + 30.0, PY + 2.0, 15),
                               (PX + 20.0, PY - 34.0, 16))):
    royal_palm(x, y, h, 40 + i)
HCAM = (KNOLL[0] - 40.0, KNOLL[1] + 30.0)                     # where the 'high' camera stands, on the slope that faces the gate
HLOOK = (-105.0, 200.0, 8.0)
HCZ = Hgt(*HCAM) + 2.4
_hd = Vector((HLOOK[0] - HCAM[0], HLOOK[1] - HCAM[1], 0)).normalized()
_hr = Vector((_hd.y, -_hd.x, 0))
for i, (fwd, side, above) in enumerate(((12.0, -11.5, 4.5), (14.0, 12.5 if not (MOT_SEC and CAMN == 'high') else 17.5, 4.0), (45.0, -20.0, -22.0), (60.0, 26.0, -30.0))):   # palms round the lens and below it
    q = Vector((HCAM[0], HCAM[1], 0)) + _hd * fwd + _hr * side
    royal_palm(q.x, q.y, HCZ + above - Hgt(q.x, q.y), 80 + i)
for k in range(46):                                           # palms in the valley and among the houses
    x, y = rr.uniform(HX - 290, HX + 330), rr.uniform(70, 560)
    if Hgt(x, y) < 1.0 and y > 300:
        continue
    if abs(x - (y + 10) * PX / PY) < 22:                      # keep the line from the road to the palace clear
        continue
    royal_palm(x, y, rr.uniform(13, 20), 300 + k, L=4.0, n=9)
ptr.build('palm_trunks', PALM_TRUNK)
psh.build('palm_shafts', PALM_SHAFT)
for c in range(2):
    pf[c].build(f'palm_fronds{c}', FROND[c])


def ceiba(x, y, h, spread, seed):
    rc = random.Random(seed)
    cyl('ceiba_trunk', (x, y, 0.0), (x + 0.3, y, h * 0.5), 1.25, 0.85, CEIBA, n=10)
    cyl('ceiba_trunk2', (x + 0.3, y, h * 0.5), (x + 0.4, y, h * 0.66), 0.85, 0.7, CEIBA, n=10)
    for k in range(8):                                        # buttress roots
        a = 6.283 * k / 8 + rc.uniform(-0.25, 0.25)
        ca, sa = math.cos(a), math.sin(a)
        Lr, hh, t = rc.uniform(2.4, 3.6), rc.uniform(2.6, 3.8), 0.16
        mesh_from(f'ceiba_root{k}', [(x + 0.9 * ca - t * sa, y + 0.9 * sa + t * ca, 0), (x + Lr * ca, y + Lr * sa, 0), (x + 0.9 * ca + t * sa, y + 0.9 * sa - t * ca, 0),
                                     (x + 0.75 * ca - t * sa, y + 0.75 * sa + t * ca, hh), (x + 0.75 * ca + t * sa, y + 0.75 * sa - t * ca, hh)],
                  [(0, 1, 3), (1, 2, 4), (1, 4, 3), (0, 3, 4, 2)], CEIBA_DK if k % 2 else CEIBA)
    for k in range(9):                                        # the great level limbs
        a = 6.283 * k / 9 + rc.uniform(-0.3, 0.3)
        Lb = spread * rc.uniform(0.55, 0.9)
        cyl(f'ceiba_limb{k}', (x + 0.4, y, h * rc.uniform(0.55, 0.66)), (x + Lb * math.cos(a), y + Lb * math.sin(a), h * rc.uniform(0.7, 0.84)), 0.42, 0.14, CEIBA_DK, n=6)
    can = [Lumps(), Lumps(), Lumps()]
    for k in range(40):
        a, d = rc.uniform(0, 6.283), spread * math.sqrt(rc.random())
        can[k % 3].add((x + d * math.cos(a), y + d * math.sin(a), h * rc.uniform(0.8, 0.98) + 1.5 * (1 - d / spread)), rc.uniform(2.6, 4.4), (1.5, 1.4, 0.7), seed * 50 + k)
    for c in range(3):
        can[c].build(f'ceiba_canopy{c}', TREE[c])


ceiba(12.5, -19.0, 21.0, 12.0, 4)                             # on the right, so its shadow falls away from the road
far = [Lumps(), Lumps(), Lumps()]
ftr = Soup()
for k in range(1500):                                         # trees in the valley, round the town, on the far slopes and back down the road
    x, y = rr.uniform(-700, 760), rr.uniform(-520, 560)
    if (-70 < y < 75 and abs(x) < 70) or abs(x - road_x(y)) < 10 or (abs(x - 14) < 22 and -50 < y < 0):
        continue
    if (105 < y < 570 and abs(x - HX) < 235 and rr.random() < 0.6) or (-60 < y < 80 and abs(x) < 110 and rr.random() < 0.7) or (y > 560 and Hgt(x, y) < 0.5) or math.hypot(x - HCAM[0], y - HCAM[1]) < 42 or (abs(x - PX) < 30 and PY - 90 < y < PY + 4):
        continue
    r = rr.uniform(2.4, 4.6)
    z, th = Hgt(x, y), rr.uniform(2.5, 5.0)
    ftr.tube((x, y, z - 0.3), (x + rr.uniform(-0.4, 0.4), y, z + th + r * 0.4), 0.28, n=5)
    for j in range(4):                                        # a crown of four lumps, so no tree is a single polyhedron
        a_ = 1.57 * j + rr.uniform(-0.5, 0.5)
        d = r * (0.0 if j == 0 else 0.75)
        far[(k + j) % 3].add((x + d * math.cos(a_), y + d * math.sin(a_), z + th + r * (0.75 if j else 1.15)), r * rr.uniform(0.6, 0.85), (1.3, 1.2, 0.8), 3000 + k * 4 + j, jit=0.2)
for c in range(3):
    far[c].build(f'far_trees{c}', TREE[c])
ftr.build('far_trunks', '#6f5d4b')
ag = Soup()                                                   # agaves: spiky rosettes in the dry scrub, some near the cameras' feet
AGAVES = [(7.6, -42.4, 1.0), (8.6, -40.5, 0.7), (3.9, -41.6, 0.6), (6.6, -12.6, 0.8), (7.4, -4.6, 0.7), (-9.4, -3.2, 0.9), (4.6, 12.5, 0.8), (-5.0, 13.0, 0.7),
          (HCAM[0] - 4.0, HCAM[1] + 5.0, 1.3), (HCAM[0] - 1.0, HCAM[1] + 7.5, 0.9)]
AGAVES += [(HCAM[0] + rr.uniform(-30, 12), HCAM[1] + rr.uniform(4, 40), rr.uniform(0.7, 1.2)) for _ in range(14)]
AGAVES += [(rr.choice((-1, 1)) * rr.uniform(6, 60), rr.uniform(-110, 28), rr.uniform(0.6, 1.1)) for _ in range(46)]
for k, (x, y, sz) in enumerate(AGAVES):
    if k > 9 and ((abs(x + 3) < 6 and -32 < y < -8) or (-4 < y < 12 and abs(x) < 14)):
        continue
    ra = random.Random(5000 + k)
    z = Hgt(x, y)
    for j in range(11):
        a_ = 6.283 * j / 11 + ra.uniform(-0.2, 0.2)
        up = ra.uniform(0.35, 1.25)
        L_, w_ = sz * ra.uniform(0.7, 1.0), sz * 0.11
        ca, sa = math.cos(a_), math.sin(a_)
        mid = (x + ca * L_ * 0.5 * math.cos(up), y + sa * L_ * 0.5 * math.cos(up), z + L_ * 0.5 * math.sin(up) + 0.04)
        tip = (x + ca * L_ * math.cos(up * 0.8), y + sa * L_ * math.cos(up * 0.8), z + L_ * math.sin(up * 0.8))
        ag.face([(x - sa * w_, y + ca * w_, z), (x + sa * w_, y - ca * w_, z), (mid[0] + sa * w_, mid[1] - ca * w_, mid[2]), (mid[0] - sa * w_, mid[1] + ca * w_, mid[2])])
        ag.face([(mid[0] - sa * w_, mid[1] + ca * w_, mid[2]), (mid[0] + sa * w_, mid[1] - ca * w_, mid[2]), tip])
ag.build('agaves', '#7f9c84')
tg = Soup(), Soup()                                           # tall dry grass: along the verges, and close to the lens of the low cameras
CLUMPS = [(6.5, -43.4, 1.1), (7.2, -42.9, 0.9), (4.1, -42.6, 0.9), (4.5, -41.8, 0.8), (6.9, -41.2, 0.9), (5.6, -39.5, 0.8),
          (-3.3, 11.5, 0.8), (3.1, 11.8, 0.9), (2.2, 12.6, 0.7), (HCAM[0] - 2.5, HCAM[1] + 3.2, 1.1), (HCAM[0] + 2.0, HCAM[1] + 3.8, 1.0)]
CLUMPS += [(rr.choice((-1, 1)) * (RW + rr.uniform(0.5, 7.0)), rr.uniform(-80, 30), rr.uniform(0.5, 0.9)) for _ in range(150)]
CLUMPS += [(rr.uniform(-60, 60), rr.uniform(-90, 60), rr.uniform(0.5, 0.9)) for _ in range(150)]
for k, (x, y, sz) in enumerate(CLUMPS):
    if k > 10 and ((-9.5 < x < -3.5 and -32 < y < -8) or (-5 < y < 9 and abs(x) < 9) or (abs(x - road_x(y)) < RW + 0.3)):
        continue
    rg = random.Random(7000 + k)
    z = Hgt(x, y)
    for b in range(16):
        a_, lean = rg.uniform(0, 6.283), rg.uniform(0.05, 0.45)
        bx, by = x + rg.gauss(0, 0.16) * sz, y + rg.gauss(0, 0.16) * sz
        h_, w_ = sz * rg.uniform(0.55, 1.0), 0.022 * sz + 0.008
        tg[b % 2].face([(bx - w_, by, z), (bx + w_, by, z), (bx + math.cos(a_) * lean * h_, by + math.sin(a_) * lean * h_, z + h_)])
tg[0].build('tallgrass_lt', '#d9c57f')
tg[1].build('tallgrass_dk', '#b3a05c')

# ================================================================ the city on its hill
# Rows of houses climbing the hill, their fronts to the road. Cross streets run up the hill and cut the rows into blocks;
# two small squares with a parish church each open in the blocks; houses near the main square run to two and three
# storeys; some roofs are flat azoteas behind parapets, some ridges turn end-on, and trees stand in garden lots and in the
# yards behind the houses (plate S2)
rcity = random.Random(1898)
walls = [Soup() for _ in WALLS]
roofs = [Soup() for _ in ROOFS]
wins, shuts, trim, azo = Soup(), Soup(), Soup(), Soup()
yard = [Lumps(), Lumps(), Lumps()]
ytr = Soup()


def ytree(c, tx, ty, up, rad, seed, sq=(1.25, 1.2, 0.85)):
    """a tree in a yard or a square: a crown `up` metres over the ground (centre) on a short trunk"""
    z = Hgt(tx, ty)
    yard[c % 3].add((tx, ty, z + up), rad, sq, seed, jit=0.2)
    ytr.tube((tx, ty, z - 0.2), (tx, ty, z + up - rad * 0.4), 0.2, n=5)
RESERVED = (PX - 58.0, PX + 28.0, PY - 16.0, PY + 62.0)      # the palace, the main square and the cathedral
PLAZAS = [(HX + 104.0, 190.0, 15.0, 10.0), (HX - 122.0, 352.0, 14.0, 10.0)]   # two small squares: centre x, y, half width, half depth
CHURCHES = [(cx, cy + hd + 1.0) for cx, cy, hw, hd in PLAZAS]                  # a parish church on the uphill side of each
XST = [HX - 238.0 + 46.0 * k for k in range(11)]              # cross streets up the hill, 5.5 m wide, wandering a little row to row
SMOKES = []
nh = 0


def in_plaza(x, y, pad=0.0):
    if any(abs(x - cx) < hw + pad and abs(y - cy) < hd + pad for cx, cy, hw, hd in PLAZAS):
        return True
    return any(cx - 9.0 - pad < x < cx + 6.0 + pad and yf - pad < y < yf + 22.0 + pad for cx, yf in CHURCHES)


for row in range(23):
    yrow = 112.0 + row * 20.5 + (4.0 if row % 2 else 0.0)
    streets = [xs + 4.0 * math.sin(row * 0.9 + k * 1.7) for k, xs in enumerate(XST)]
    x = HX - 270.0 + rcity.uniform(0, 8)
    while x < HX + 270.0:
        near = math.exp(-((x - PX) / 130) ** 2 - ((yrow - PY) / 110) ** 2)    # 1 by the main square, falling off
        r_ = rcity.random()
        fl = 1 if r_ < 0.62 - 0.4 * near else (2 if r_ < 0.94 - 0.16 * near else 3)
        w = rcity.uniform(7.0, 13.0) * (1.0 + 0.35 * (fl - 1) * rcity.random())
        d = rcity.uniform(8.0, 11.5) + (1.5 if fl > 1 else 0.0)
        y0 = yrow + rcity.uniform(-2.5, 2.5)
        hit = [s for s in streets if x - 2.75 < s < x + w + 2.75]
        if hit:                                               # a cross street: start again on its far side
            x = hit[0] + 2.75 + rcity.uniform(0.0, 0.6)
            continue
        xc = x + w / 2
        if abs(xc - road_x(y0)) < 6 and y0 < 130 or (RESERVED[0] < xc < RESERVED[1] and RESERVED[2] < y0 + d / 2 < RESERVED[3]) \
                or in_plaza(xc, y0 + d / 2, 3.0) or math.exp(-((xc - HX) / 300) ** 2) < 0.5 + 0.1 * rcity.random() or Hgt(xc, y0) < 1.5:
            x += w + rcity.uniform(0.3, 2.0)
            continue
        if rcity.random() < 0.07 and y0 > 135:               # a garden lot: trees instead of a house
            for j in range(rcity.randint(1, 3)):
                tx, ty = x + rcity.uniform(1.5, w - 1.5), y0 + rcity.uniform(2, d - 1)
                rad = rcity.uniform(2.2, 3.4)
                ytree(nh + j, tx, ty, 2.6 + rad * 0.6, rad, 9000 + nh * 3 + j)
            x += w + rcity.uniform(0.3, 1.2)
            nh += 1
            continue
        h = rcity.uniform(3.7, 4.6) + 3.4 * (fl - 1)
        zs = [Hgt(px, py) for px in (x, x + w) for py in (y0, y0 + d)]
        zb, ht = min(zs) - 0.3, h + (max(zs) - min(zs)) + 0.3
        wi = rcity.randrange(len(WALLS))
        walls[wi].box(x, y0, zb, x + w, y0 + d, zb + ht)
        zt = zb + ht
        rise, ov = rcity.uniform(1.5, 2.3), 0.45
        R = roofs[rcity.randrange(len(ROOFS))]
        kind = rcity.random()
        if kind < 0.12 + 0.14 * near:                         # a flat roof (azotea) behind a parapet
            azo.box(x - 0.05, y0 - 0.05, zt - 0.05, x + w + 0.05, y0 + d + 0.05, zt + 0.1)
            for bx in ((x - 0.12, y0 - 0.12, x + w + 0.12, y0 + 0.16), (x - 0.12, y0 + d - 0.16, x + w + 0.12, y0 + d + 0.12),
                       (x - 0.12, y0, x + 0.16, y0 + d), (x + w - 0.16, y0, x + w + 0.12, y0 + d)):
                walls[wi].box(bx[0], bx[1], zt + 0.1, bx[2], bx[3], zt + 0.8)
            trim.box(x - 0.16, y0 - 0.18, zt + 0.8, x + w + 0.16, y0 + 0.2, zt + 0.92)
            rise = 0.9
        elif kind < 0.52:                                     # a gable roof, the ridge along the street
            R.face([(x - ov, y0 - ov, zt - 0.1), (x + w + ov, y0 - ov, zt - 0.1), (x + w + ov, y0 + d / 2, zt + rise), (x - ov, y0 + d / 2, zt + rise)])
            R.face([(x + w + ov, y0 + d + ov, zt - 0.1), (x - ov, y0 + d + ov, zt - 0.1), (x - ov, y0 + d / 2, zt + rise), (x + w + ov, y0 + d / 2, zt + rise)])
            for xe in (x, x + w):
                walls[wi].face([(xe, y0, zt), (xe, y0 + d, zt), (xe, y0 + d / 2, zt + rise * 0.95)])
        elif kind < 0.68 and w < 11.0:                        # a gable turned end-on to the street
            R.face([(x - ov, y0 - ov, zt - 0.1), (x + w / 2, y0 - ov, zt + rise), (x + w / 2, y0 + d + ov, zt + rise), (x - ov, y0 + d + ov, zt - 0.1)])
            R.face([(x + w + ov, y0 + d + ov, zt - 0.1), (x + w / 2, y0 + d + ov, zt + rise), (x + w / 2, y0 - ov, zt + rise), (x + w + ov, y0 - ov, zt - 0.1)])
            walls[wi].face([(x, y0, zt), (x + w, y0, zt), (x + w / 2, y0, zt + rise * 0.95)])
            walls[wi].face([(x + w, y0 + d, zt), (x, y0 + d, zt), (x + w / 2, y0 + d, zt + rise * 0.95)])
        else:                                                 # a hipped roof
            m = min(w, d) / 2
            R.face([(x - ov, y0 - ov, zt - 0.1), (x + w + ov, y0 - ov, zt - 0.1), (x + w - m, y0 + d / 2, zt + rise), (x + m, y0 + d / 2, zt + rise)])
            R.face([(x + w + ov, y0 + d + ov, zt - 0.1), (x - ov, y0 + d + ov, zt - 0.1), (x + m, y0 + d / 2, zt + rise), (x + w - m, y0 + d / 2, zt + rise)])
            R.face([(x - ov, y0 + d + ov, zt - 0.1), (x - ov, y0 - ov, zt - 0.1), (x + m, y0 + d / 2, zt + rise)])
            R.face([(x + w + ov, y0 - ov, zt - 0.1), (x + w + ov, y0 + d + ov, zt - 0.1), (x + w - m, y0 + d / 2, zt + rise)])
        nb = max(2, int(w / 2.4))                             # the street front: a door and tall shuttered windows
        door = rcity.randrange(nb)
        for f_ in range(fl):
            zf = zt - h + f_ * 3.4 + 0.2
            for b in range(nb):
                xb = x + (b + 0.5) * w / nb
                if b == door and f_ == 0:
                    wins.box(xb - 0.6, y0 - 0.06, zf, xb + 0.6, y0, zf + 2.6)
                else:
                    wins.box(xb - 0.45, y0 - 0.06, zf + 0.7, xb + 0.45, y0, zf + 2.6)
                    if (b + row) % 2:
                        shuts.box(xb - 0.47, y0 - 0.1, zf + 0.7, xb - 0.02, y0 - 0.05, zf + 2.6)
            if f_ > 0:                                        # a string course between the floors
                trim.box(x - 0.06, y0 - 0.1, zf - 0.25, x + w + 0.06, y0, zf - 0.08)
        trim.box(x - 0.1, y0 - 0.12, zt - 0.28, x + w + 0.1, y0, zt - 0.08)
        if rcity.random() < 0.3 and y0 > 125:                 # a tree in the yard behind
            tx, ty = x + rcity.uniform(1.5, w - 1.5), y0 + d + rcity.uniform(2.0, 3.0)
            if not in_plaza(tx, ty, 2.0) and not (RESERVED[0] < tx < RESERVED[1] and RESERVED[2] < ty < RESERVED[3]):
                rad = rcity.uniform(1.7, 2.6)
                ytree(nh, tx, ty, 2.2 + rad * 0.6, rad, 9500 + nh)
        if nh % 19 == 7 and abs(xc - PX) > 75 and y0 < 360:   # (kitchen smoke, kept clear of the line of sight to the flag)
            SMOKES.append((xc, y0 + d * 0.75, zt + rise))
        nh += 1
        x += w + rcity.uniform(0.0, 0.8)


# ---- the squares: paving draped on the hill, trees round the edges, a parish church on the uphill side (invented dressing)
pav = Soup()


def paved(x0, x1, y0, y1, step=4.0, lift=0.14):
    nx, ny = max(1, int((x1 - x0) / step)), max(1, int((y1 - y0) / step))
    for i in range(nx):
        for j in range(ny):
            xa, xb = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            ya, yb = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
            pav.face([(xa, ya, Hgt(xa, ya) + lift), (xb, ya, Hgt(xb, ya) + lift), (xb, yb, Hgt(xb, yb) + lift), (xa, yb, Hgt(xa, yb) + lift)])


def parish(tag, cx, yf):
    """a small church: a gabled nave end-on to its square, a pedimented front and a bell tower on the left"""
    zs = [Hgt(px, py) for px in (cx - 8.0, cx + 5.0) for py in (yf, yf + 21.0)]
    z0, dz = min(zs) - 0.4, max(zs) - min(zs)
    hn = 8.5 + dz
    box(f'{tag}_nave', cx - 4.6, yf + 0.6, z0, cx + 4.6, yf + 21.0, z0 + hn, CATH)
    mesh_from(f'{tag}_roof', [(cx - 5.0, yf + 0.6, z0 + hn), (cx + 5.0, yf + 0.6, z0 + hn), (cx + 5.0, yf + 21.3, z0 + hn), (cx - 5.0, yf + 21.3, z0 + hn),
                              (cx, yf + 0.6, z0 + hn + 3.2), (cx, yf + 21.3, z0 + hn + 3.2)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], TILE)
    box(f'{tag}_front', cx - 5.2, yf, z0, cx + 5.2, yf + 0.7, z0 + hn + 1.2, CATH_LT)
    prism(f'{tag}_ped', [(cx - 5.4, z0 + hn + 1.2), (cx + 5.4, z0 + hn + 1.2), (cx, z0 + hn + 4.4)], yf - 0.15, yf + 0.7, CATH_LT)
    box(f'{tag}_door', cx - 1.2, yf - 0.05, z0 + dz + 0.4, cx + 1.2, yf + 0.05, z0 + dz + 4.4, OPEN)
    cyl(f'{tag}_doortop', (cx, yf - 0.05, z0 + dz + 4.4), (cx, yf + 0.05, z0 + dz + 4.4), 1.2, 1.2, OPEN, n=12)
    cyl(f'{tag}_rose', (cx, yf - 0.05, z0 + hn - 0.6), (cx, yf + 0.05, z0 + hn - 0.6), 0.8, 0.8, OPEN, n=12)
    tx = cx - 7.0
    ht = 14.5 + dz
    box(f'{tag}_tower', tx - 1.9, yf - 0.2, z0, tx + 1.9, yf + 3.6, z0 + ht, CATH)
    box(f'{tag}_tband', tx - 2.1, yf - 0.4, z0 + ht, tx + 2.1, yf + 3.8, z0 + ht + 0.4, CATH_LT)
    box(f'{tag}_belfry', tx - 1.6, yf, z0 + ht + 0.4, tx + 1.6, yf + 3.4, z0 + ht + 3.6, CATH)
    box(f'{tag}_bell', tx - 0.6, yf - 0.06, z0 + ht + 0.9, tx + 0.6, yf + 0.04, z0 + ht + 2.9, OPEN)
    box(f'{tag}_tcap', tx - 1.85, yf - 0.25, z0 + ht + 3.6, tx + 1.85, yf + 3.65, z0 + ht + 3.9, CATH_LT)
    mesh_from(f'{tag}_spire', [(tx - 1.85, yf - 0.25, z0 + ht + 3.9), (tx + 1.85, yf - 0.25, z0 + ht + 3.9), (tx + 1.85, yf + 3.65, z0 + ht + 3.9),
                               (tx - 1.85, yf + 3.65, z0 + ht + 3.9), (tx, yf + 1.7, z0 + ht + 6.6)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], TILE)
    cyl(f'{tag}_cross', (tx, yf + 1.7, z0 + ht + 6.5), (tx, yf + 1.7, z0 + ht + 7.7), 0.06, 0.06, IRON, n=4)
    box(f'{tag}_crossarm', tx - 0.35, yf + 1.65, z0 + ht + 7.2, tx + 0.35, yf + 1.75, z0 + ht + 7.32, IRON)


for k, (cx, cy, hw, hd) in enumerate(PLAZAS):
    paved(cx - hw, cx + hw, cy - hd, cy + hd + 1.0)
    parish(f'parish{k}', *CHURCHES[k])
    for j, (u, v) in enumerate(((-0.85, -0.7), (0.85, -0.7), (-0.85, 0.45), (0.85, 0.45), (0.0, -0.75))):   # trees round the square
        tx, ty = cx + u * hw, cy + v * hd
        rad = 2.3 if j < 4 else 1.8
        ytree(j, tx, ty, 2.8 + rad * 0.6, rad, 9900 + k * 10 + j, (1.2, 1.2, 0.95))
paved(PX - 58.0, PX + 26.0, PY - 13.0, PY + 3.8)             # the main square in front of the palace and the cathedral
for j, (tx, ty) in enumerate(((PX - 54.0, PY - 9.0), (PX - 50.5, PY - 2.0), (PX + 22.5, PY - 9.5), (PX + 24.0, PY - 3.0))):
    ytree(j, tx, ty, 4.5, 2.6, 9950 + j, (1.2, 1.2, 0.95))
for i, s_ in enumerate(walls):
    s_.build(f'city_walls{i}', WALLS[i])
for i, s_ in enumerate(roofs):
    s_.build(f'city_roofs{i}', ROOFS[i])
for c in range(3):
    yard[c].build(f'city_trees{c}', TREE[c])
ytr.build('city_trunks', '#6f5d4b')
wins.build('city_openings', OPEN)
shuts.build('city_shutters', SHUT)
trim.build('city_trim', '#f1ead8')
azo.build('city_azoteas', AZOTEA)
pav.build('city_paving', PLAZA)
print('SANTIAGO houses', nh)

# ---- the governor's palace: two storeys round an arcade, a flat roof behind a parapet, the flagpole on a roof pavilion
ZP = Hgt(PX, PY) - 0.4
PW, PD, PH = 17.0, 16.0, 9.6
box('pal_terrace', PX - PW - 3, PY - 3.5, ZP - 6.0, PX + PW + 3, PY + PD + 2, ZP + 0.4, PAL_DK)
box('pal_body', PX - PW, PY, ZP, PX + PW, PY + PD, ZP + PH, PAL)
box('pal_plinth', PX - PW - 0.15, PY - 0.15, ZP, PX + PW + 0.15, PY + PD, ZP + 0.9, PAL_DK)
box('pal_band', PX - PW - 0.2, PY - 0.25, ZP + 4.7, PX + PW + 0.2, PY + PD, ZP + 5.0, PAL_LT)
box('pal_cornice', PX - PW - 0.45, PY - 0.5, ZP + PH, PX + PW + 0.45, PY + PD + 0.3, ZP + PH + 0.4, PAL_LT)
box('pal_parapet', PX - PW - 0.1, PY - 0.15, ZP + PH + 0.4, PX + PW + 0.1, PY + 0.25, ZP + PH + 1.3, PAL)
box('pal_parapet_cap', PX - PW - 0.2, PY - 0.25, ZP + PH + 1.3, PX + PW + 0.2, PY + 0.35, ZP + PH + 1.45, PAL_LT)
for sx in (-1, 1):
    box(f'pal_parapet_s{sx}', PX + sx * PW - 0.2, PY, ZP + PH + 0.4, PX + sx * PW + 0.2, PY + PD, ZP + PH + 1.3, PAL)
NBAY = 9
for k in range(NBAY + 1):
    x = PX - PW + k * 2 * PW / NBAY
    box(f'pal_pil{k}', x - 0.35, PY - 0.3, ZP + 0.9, x + 0.35, PY, ZP + PH, PAL_LT)
    box(f'pal_urn{k}', x - 0.3, PY - 0.2, ZP + PH + 1.45, x + 0.3, PY + 0.3, ZP + PH + 1.95, PAL_LT)
for k in range(NBAY):
    x = PX - PW + (k + 0.5) * 2 * PW / NBAY
    box(f'pal_arch{k}', x - 1.15, PY - 0.06, ZP + 0.9, x + 1.15, PY + 0.05, ZP + 3.3, OPEN)
    cyl(f'pal_archtop{k}', (x, PY - 0.06, ZP + 3.3), (x, PY + 0.05, ZP + 3.3), 1.15, 1.15, OPEN, n=16)
    box(f'pal_win{k}', x - 0.7, PY - 0.06, ZP + 5.7, x + 0.7, PY + 0.05, ZP + 8.3, OPEN)
    for sx in (-1, 1):
        box(f'pal_shut{k}{sx}', x + sx * 0.95 - 0.27, PY - 0.1, ZP + 5.7, x + sx * 0.95 + 0.27, PY - 0.02, ZP + 8.3, SHUT)
    box(f'pal_hood{k}', x - 1.05, PY - 0.22, ZP + 8.3, x + 1.05, PY, ZP + 8.5, PAL_LT)
    box(f'pal_balc{k}', x - 1.1, PY - 0.55, ZP + 5.45, x + 1.1, PY, ZP + 5.6, PAL_LT)
    for j in range(7):
        xb = x - 1.02 + j * 0.34
        box(f'pal_rail{k}{j}', xb - 0.025, PY - 0.52, ZP + 5.6, xb + 0.025, PY - 0.47, ZP + 6.45, IRON)
    box(f'pal_railtop{k}', x - 1.1, PY - 0.54, ZP + 6.45, x + 1.1, PY - 0.45, ZP + 6.52, IRON)
box('pal_pav', PX - 4.5, PY + 0.6, ZP + PH + 0.4, PX + 4.5, PY + 8.0, ZP + PH + 3.6, PAL)
box('pal_pav_cor', PX - 4.8, PY + 0.3, ZP + PH + 3.6, PX + 4.8, PY + 8.3, ZP + PH + 3.95, PAL_LT)
prism('pal_pediment', [(PX - 4.8, ZP + PH + 3.95), (PX + 4.8, ZP + PH + 3.95), (PX, ZP + PH + 5.5)], PY + 0.3, PY + 0.9, PAL_LT)
for k in range(3):
    x = PX - 2.8 + k * 2.8
    box(f'pal_pavwin{k}', x - 0.55, PY + 0.54, ZP + PH + 1.0, x + 0.55, PY + 0.62, ZP + PH + 3.0, OPEN)
mesh_from('pal_roof', [(PX - PW, PY + 0.3, ZP + PH + 0.42), (PX + PW, PY + 0.3, ZP + PH + 0.42), (PX + PW, PY + PD, ZP + PH + 0.42), (PX - PW, PY + PD, ZP + PH + 0.42),
                       (PX - PW + 7, PY + PD / 2, ZP + PH + 2.3), (PX + PW - 7, PY + PD / 2, ZP + PH + 2.3)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)], TILE)
POLE = Vector((PX, PY + 1.6, ZP + PH + 5.2))                  # the foot of the flagpole, behind the pediment
POLE_H = 12.5
cyl('pal_pole', POLE - Vector((0, 0, 1.4)), POLE + Vector((0, 0, POLE_H)), 0.16, 0.09, '#efe9da', n=8)
ico('pal_poleball', tuple(POLE + Vector((0, 0, POLE_H + 0.15))), 0.24, '#c9a648', 1)
FL_L, FL_H = 9.0, 4.74
FLAG_TOP = POLE.z + POLE_H - 0.15                             # the top of the hoist when the flag is right up
FLAGC = Vector((POLE.x + FL_L * 0.4, POLE.y, FLAG_TOP - FL_H / 2))

# ---- the cathedral beside it: a pedimented front between two towers with cupolas
CX0, CY0 = PX - 44.0, PY + 8.0                                # (beside the palace, so the 'flag' frame holds a tower)
TZ = 3.0                                                      # the towers stand this much taller than at first, to rule the skyline
ZC = Hgt(CX0 + 12, CY0) - 0.4
box('cath_terrace', CX0 - 3, CY0 - 4, ZC - 6, CX0 + 27, CY0 + 50, ZC + 0.5, CATH_DK)
box('cath_nave', CX0 + 3, CY0 + 2, ZC, CX0 + 21, CY0 + 48, ZC + 13.5, CATH)
mesh_from('cath_roof', [(CX0 + 2.5, CY0 + 2, ZC + 13.5), (CX0 + 21.5, CY0 + 2, ZC + 13.5), (CX0 + 21.5, CY0 + 48.5, ZC + 13.5), (CX0 + 2.5, CY0 + 48.5, ZC + 13.5),
                        (CX0 + 12, CY0 + 2, ZC + 17.0), (CX0 + 12, CY0 + 48.5, ZC + 17.0)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], TILE_DK)
box('cath_front', CX0 + 6, CY0, ZC, CX0 + 18, CY0 + 2.2, ZC + 14.0, CATH_LT)
prism('cath_pediment', [(CX0 + 5.6, ZC + 14.0), (CX0 + 18.4, ZC + 14.0), (CX0 + 12, ZC + 18.2)], CY0 - 0.2, CY0 + 2.2, CATH_LT)
box('cath_door', CX0 + 10.4, CY0 - 0.06, ZC + 0.5, CX0 + 13.6, CY0 + 0.05, ZC + 5.6, OPEN)
cyl('cath_doortop', (CX0 + 12, CY0 - 0.06, ZC + 5.6), (CX0 + 12, CY0 + 0.05, ZC + 5.6), 1.6, 1.6, OPEN, n=16)
cyl('cath_rose', (CX0 + 12, CY0 - 0.06, ZC + 10.4), (CX0 + 12, CY0 + 0.05, ZC + 10.4), 1.3, 1.3, OPEN, n=16)
for sx in (-1, 1):
    for dx in (2.6, 5.2):
        cyl(f'cath_col{sx}{dx}', (CX0 + 12 + sx * dx, CY0 - 0.35, ZC + 0.5), (CX0 + 12 + sx * dx, CY0 - 0.35, ZC + 13.4), 0.42, 0.36, CATH, n=10)
    tx = CX0 + 12 + sx * 9.3
    box(f'cath_tower{sx}', tx - 3.3, CY0 - 0.3, ZC, tx + 3.3, CY0 + 6.3, ZC + TZ + 15.0, CATH)
    box(f'cath_twin2{sx}', tx - 0.5, CY0 - 0.36, ZC + 11.8, tx + 0.5, CY0 - 0.28, ZC + 13.6, OPEN)
    box(f'cath_tband{sx}', tx - 3.55, CY0 - 0.55, ZC + TZ + 15.0, tx + 3.55, CY0 + 6.55, ZC + TZ + 15.6, CATH_LT)
    box(f'cath_belfry{sx}', tx - 2.8, CY0 + 0.2, ZC + TZ + 15.6, tx + 2.8, CY0 + 5.8, ZC + TZ + 20.4, CATH)
    box(f'cath_bell{sx}', tx - 0.9, CY0 + 0.12, ZC + TZ + 16.3, tx + 0.9, CY0 + 0.22, ZC + TZ + 19.0, OPEN)
    cyl(f'cath_belltop{sx}', (tx, CY0 + 0.12, ZC + TZ + 19.0), (tx, CY0 + 0.22, ZC + TZ + 19.0), 0.9, 0.9, OPEN, n=14)
    box(f'cath_bells{sx}', tx - sx * 2.86, CY0 + 2.1, ZC + TZ + 16.3, tx - sx * 2.76, CY0 + 3.9, ZC + TZ + 19.0, OPEN)
    box(f'cath_tcor{sx}', tx - 3.1, CY0 - 0.1, ZC + TZ + 20.4, tx + 3.1, CY0 + 6.1, ZC + TZ + 20.9, CATH_LT)
    ico(f'cath_dome{sx}', (tx, CY0 + 3.0, ZC + TZ + 20.9), 2.5, TILE, 2, (1, 1, 1.0))
    cyl(f'cath_lant{sx}', (tx, CY0 + 3.0, ZC + TZ + 23.0), (tx, CY0 + 3.0, ZC + TZ + 24.3), 0.45, 0.35, CATH_LT, n=8)
    cyl(f'cath_cross{sx}', (tx, CY0 + 3.0, ZC + TZ + 24.3), (tx, CY0 + 3.0, ZC + TZ + 26.0), 0.07, 0.07, IRON, n=4)
    box(f'cath_crossarm{sx}', tx - 0.45, CY0 + 2.95, ZC + TZ + 25.3, tx + 0.45, CY0 + 3.05, ZC + TZ + 25.45, IRON)
    box(f'cath_twin{sx}', tx - 0.6, CY0 - 0.36, ZC + 8.0, tx + 0.6, CY0 - 0.28, ZC + 10.6, OPEN)
ico('cath_crossing', (CX0 + 12, CY0 + 38, ZC + 16.0), 5.2, TILE, 2, (1, 1, 0.9))
box('square_wall', PX - 80, PY - 14, Hgt(PX, PY - 14) - 3.0, PX + 30, PY - 13.2, Hgt(PX, PY - 14) + 1.6, '#e3d6b4')

# ================================================================ flags (images made in code), smoke, clouds, birds
def _img(name, w, h, fn):
    img = bpy.data.images.new(name, w, h, alpha=False)
    px = [0.0] * (w * h * 4)
    for j in range(h):
        v = (j + 0.5) / h                                    # 0 at the foot, 1 at the top
        for i in range(w):
            c = fn((i + 0.5) / w, v)
            k = (j * w + i) * 4
            px[k:k + 4] = (c[0], c[1], c[2], 1.0)
    img.pixels = px
    img.pack()
    return img


def _rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _in_star(x, y, cx, cy, r):
    """a five-pointed star, one point up (x, y in units where a pixel is square)"""
    dx, dy = x - cx, y - cy
    pts = [(r * (1.0 if k % 2 == 0 else 0.382) * math.sin(math.pi * k / 5), r * (1.0 if k % 2 == 0 else 0.382) * math.cos(math.pi * k / 5)) for k in range(10)]
    inside = False
    for k in range(10):
        (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % 10]
        if (y0 > dy) != (y1 > dy) and dx < x0 + (dy - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


C_BLUE, C_WHITE, C_RED, C_YEL = _rgb('#27408a'), _rgb('#efe9da'), _rgb('#b5342c'), _rgb('#e3b23c')


def cuba_px(u, v):
    x, y = u * 2.0, v                                         # the flag is 1 : 2
    if x < 0.866 * (1 - abs(2 * y - 1)):                      # the red triangle at the hoist
        return C_WHITE if _in_star(x, y, 0.289, 0.5, 0.19) else C_RED
    return C_BLUE if int(v * 5) % 2 == 0 else C_WHITE         # three blue stripes, two white


def spain_px(u, v):
    if 0.25 <= v <= 0.75:
        dx, dy = (u - 0.3) * 1.9, v - 0.5                     # (the arms, toward the hoist: a simple red oval with a gold crown)
        if (dx / 0.13) ** 2 + (dy / 0.15) ** 2 < 1.0:
            return C_RED if (dx / 0.1) ** 2 + (dy / 0.12) ** 2 < 1.0 else _rgb('#a8802a')
        return C_YEL
    return C_RED


def flag(name, img, L, H, loc, rot_z=0.0, wave=0.045, phase=0.0):
    """a flag on a subdivided plane (hoist at local x = 0, its top at the origin, flying toward +x), waving at 12 fps"""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=12, size=1)
    fl = bpy.context.active_object
    fl.name = name
    for v in fl.data.vertices:
        x, y = v.co.x + 0.5, v.co.y + 0.5
        v.co = Vector((x * L, (y - 1.0) * H, 0.0))
    for p in fl.data.polygons:
        p.use_smooth = False
    fm = bpy.data.materials.new('flag_' + name)
    fm.use_nodes = True
    nt = fm.node_tree
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    b = nt.nodes['Principled BSDF']
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 1.0
    b.inputs['Specular IOR Level'].default_value = 0.0
    nt.links.new(tex.outputs['Color'], b.inputs['Emission Color'])   # a flag stays readable edge-on to a high sun
    b.inputs['Emission Strength'].default_value = 0.3
    fm.use_backface_culling = False
    fl.data.materials.append(fm)
    wv = fl.modifiers.new('wave', 'WAVE')
    wv.use_x, wv.use_y = True, False
    wv.height, wv.width, wv.speed, wv.narrowness = wave * L, L * 0.33, 0.05 * L, 1.0
    wv.start_position_x = -0.3 * L
    fl.location = loc
    fl.rotation_euler = (math.pi / 2, 0, rot_z)
    for f in range(NK):
        wv.time_offset = phase + TQ[f] * 30.0
        wv.keyframe_insert('time_offset', frame=f)
    for fc in fl.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    return fl


US_IMG = bpy.data.images.load(os.path.join(EP1, 'assets', 'us_flag_45.png'))
CUBA_IMG = _img('cuba_flag', 256, 128, cuba_px)
SPAIN_IMG = _img('spain_flag', 192, 128, spain_px)
FLAG_ROT = math.radians(-6)                                   # the breeze blows across the view, left to right
us_flag = flag('us_flag', US_IMG, FL_L, FL_H, (POLE.x + 0.14, POLE.y - 0.05, FLAG_TOP), FLAG_ROT, phase=3.0)
sp_flag = flag('spain_flag', SPAIN_IMG, FL_L * 0.9, FL_H, (POLE.x + 0.14, POLE.y - 0.05, FLAG_TOP), FLAG_ROT, phase=11.0)
cyl('pal_halyard', (POLE.x + 0.2, POLE.y - 0.12, POLE.z - 1.0), (POLE.x + 0.12, POLE.y - 0.1, FLAG_TOP), 0.015, 0.015, '#d8d0bc', n=3)
Z_DOWN = ZP + PH + 3.3                                        # hoist top with the flag hauled down: the whole (gathered) flag is then
                                                              # inside the roof pavilion and the palace body, so hiding or showing it
                                                              # can't pop (at POLE.z + 0.2 its fly end showed over the pediment's slope)
if MODE == 'raise':
    # 0 to 2.6 s the Spanish flag comes down; 3.1 to 5.6 s the American flag goes up the same halyard
    for f in range(N):
        t = f / FPS
        sp_flag.location.z = FLAG_TOP + (Z_DOWN - FLAG_TOP) * smoother((t - 0.3) / 2.3)
        us_flag.location.z = Z_DOWN + (FLAG_TOP - Z_DOWN) * smoother((t - 3.1) / 2.5)
        sp_flag.hide_render = t > 2.75
        us_flag.hide_render = t < 2.95
        sp_flag.scale.x = 1.0 - 0.72 * smoother((t - 1.5) / 1.1)     # gathered in as it nears the roof, shaken out on the way up
        us_flag.scale.x = 0.28 + 0.72 * smoother((t - 3.2) / 1.1)
        for ob in (sp_flag, us_flag):
            ob.keyframe_insert('location', frame=f)
            ob.keyframe_insert('scale', frame=f)
            ob.keyframe_insert('hide_render', frame=f)
else:
    sp_flag.hide_render = FLAGSTATE != 'spain'
    us_flag.hide_render = FLAGSTATE == 'spain'

FX = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FX)
CLOUDS = {'noon': ('#f7f1e2', '#b4c2c9'), 'afternoon': ('#f8ecd0', '#b3b9bd'), 'evening': ('#f6c9a0', '#8d8fae')}[LOOK_]
cm = FX['soft_mat']('cloud', CLOUDS[0], CLOUDS[1], shadows=False)
FX['bank']('cloudbank', (-600, 7200, 520), 13000, cm, seed=3, n=8, height=1050)
for k, (x, y, z, w, h) in enumerate(((-2600, 4200, 1050, 1500, 420), (2100, 3900, 1250, 1300, 380), (500, 5200, 1250, 1700, 480), (-900, 3000, 520, 900, 260),
                                     (3600, 4800, 1500, 1500, 420), (-4300, 5000, 1400, 1400, 400))):
    FX['cloud'](f'cloud{k}', (x, y, z), w, h, cm, seed=20 + k)
for k, (x, y, z, w, h) in enumerate(((-1500, -4200, 900, 1500, 420), (1300, -3800, 1150, 1300, 380), (200, -5200, 1500, 1800, 500), (3200, -4600, 1000, 1400, 400),
                                     (-3400, -4800, 1200, 1500, 420))):
    FX['cloud'](f'cloud_s{k}', (x, y, z), w, h, cm, seed=40 + k)
sm = FX['soft_mat']('smoke', '#e2ddd0' if LOOK_ != 'evening' else '#e9c3a4', '#a39f95' if LOOK_ != 'evening' else '#8a86a0', alpha=0.55, shadows=False)
PLUMES = [FX['Plume']('fire_smoke', (FIRE[0], FIRE[1], Hgt(*FIRE) + 0.8), sm, n=12, r0=0.14, r1=1.5, rise=11.0, drift=(7.0, 1.5, 0.0), life=7.0, seed=1)]
for k, p in enumerate(SMOKES[:3]):
    PLUMES.append(FX['Plume'](f'town_smoke{k}', p, sm, n=12, r0=0.5, r1=5.0, rise=30.0, drift=(26.0, 5.0, 0.0), life=11.0, seed=5 + k))
_kf = list(range(0, NK, 2)) if NK > 1 else [0]
for pm in PLUMES:
    pm.key(_kf, [20.0 + TQ[f] for f in _kf])
print('SANTIAGO smokes', len(PLUMES))

# vultures wheeling over the valley (auras tinosas): each a pair of wings on an arm that turns about a centre
bw = Soup()
BIRDS = []
for k, (cx, cy, cz, r, per, ph) in enumerate(((30.0, 95.0, 46.0, 22.0, 17.0, 0.4), (36.0, 100.0, 54.0, 30.0, 21.0, 2.6), (22.0, 108.0, 62.0, 26.0, 19.0, 4.4),
                                              (-90.0, 150.0, 70.0, 34.0, 23.0, 1.2), (120.0, 170.0, 76.0, 30.0, 20.0, 3.3), (10.0, -120.0, 40.0, 28.0, 22.0, 2.0),
                                              (PX + 14.0, PY - 40.0, 78.0, 13.0, 15.0, 0.6), (PX - 6.0, PY - 30.0, 84.0, 17.0, 19.0, 3.4),
                                              (90.0, -60.0, 100.0, 36.0, 24.0, 5.0),
                                              (-25.0, 60.0, 30.0, 16.0, 14.0, 1.9), (-6.0, 92.0, 40.0, 22.0, 18.0, 4.1), (-42.0, 112.0, 50.0, 20.0, 16.0, 0.2))):
    piv = empty(f'bird_pivot{k}', (cx, cy, cz))
    b = mesh_from(f'bird{k}', [(-1.5, 0, 0.35), (-0.25, 0.35, 0), (-0.25, -0.3, 0), (0.25, 0.35, 0), (0.25, -0.3, 0), (1.5, 0, 0.35), (0, 0.55, 0), (0, -0.6, 0)],
                  [(0, 2, 1), (3, 4, 5), (1, 2, 4, 3), (1, 3, 6), (2, 7, 4)], '#2b2725')
    b.parent = piv
    b.location = (r, 0, 0)
    b.rotation_euler = (0, math.radians(-14), 0)             # banked into the turn
    for f in (0, max(1, NK - 1)):
        piv.rotation_euler = (0, 0, ph + 2 * math.pi * (f / FPS) / per)
        piv.keyframe_insert('rotation_euler', frame=f)
    for fc in piv.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

# ================================================================ the cameras' geometry (people are placed to suit it)
UO = Vector((-PX, -(PY + 1.6), 0)).normalized()               # from the palace's pole out through the gate, along the ground
T_START, T_END = 1.0, 17.3                                    # the 'open' camera rides this line, t metres outside the gate
EYE, EYE_END = 1.6, 1.2                                       # the lens starts above the gate's top rail and sinks a little


def cam_on_line(t, z=None):
    return Vector((UO.x * t, UO.y * t, EYE if z is None else z))


def bearing(a, b):
    """compass-style bearing in degrees from a to b: 0 = +y, positive toward +x"""
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))


C_END = cam_on_line(T_END, EYE_END)
B_FLAG = bearing(C_END, FLAGC)
B_GARCIA, D_GARCIA = B_FLAG - 27.0, 3.9                       # Garcia sits this far left of the flag in the last frame
GARCIA = Vector((C_END.x + D_GARCIA * math.sin(math.radians(B_GARCIA)), C_END.y + D_GARCIA * math.cos(math.radians(B_GARCIA)), 0.0))
GARCIA_FACE = B_GARCIA + 72.0                                 # his facing: 72 degrees off the lens axis reads as profile
print('SANTIAGO camera end', tuple(round(v, 2) for v in C_END), 'flag bearing', round(B_FLAG, 1), 'Garcia', tuple(round(v, 2) for v in GARCIA), 'faces', round(GARCIA_FACE, 1))

# ================================================================ people
BLUE_SHIRT, KERSEY, LEGGING, DRAB = '#27324b', '#8ea2b9', '#b79f6f', '#8a7a5f'
STRAW = '#d2bd88'


def hat(col, brim=1.55, crown=None):
    return [('crown', 'Head', crown or P['boater'], col), ('brim', 'Head', lambda: P['boater_brim'](brim), col)]


def campaign_crown():
    return P['capped']([P['R0'], P['scaled'](P['R0'], 0.92, P['C0'], 0.34), P['scaled'](P['R0'], 0.6, P['C0'], 0.5)])


def machete():
    hx, hy = P['HIPS'].x, P['HIPS'].y
    return P['tube']((hx - 0.1, hy + 0.74, P['ZW'] - 0.1), (hx - 0.75, hy + 0.84, P['ZW'] - 2.2), [(0, 0.05), (0.12, 0.09), (1.0, 0.06)], n=4, caps=True)


US_PARTS = [('legL', 'LeftLeg', lambda: P['legging']('Left'), LEGGING), ('legR', 'RightLeg', lambda: P['legging']('Right'), LEGGING),
            ('belt', 'Hips', lambda: P['band'](P['ZW'] - 0.05, 0.2), '#5b6672')] + hat(DRAB, 1.5, campaign_crown)
P['COSTUMES']['us_infantry98'] = dict(coat=BLUE_SHIRT, skin='#d6ae8a', hair=DRAB, legs=KERSEY, shoes='#3a2f26',
                                      parts=US_PARTS + [('roll', 'Spine2', P['sash'], '#8d8f8b')])
P['COSTUMES']['us_officer98'] = dict(coat='#222c44', skin='#dab592', hair=DRAB, legs='#b3a37b', shoes='#2c241e',
                                     parts=US_PARTS + [('collar', 'Spine2', lambda: P['collar'](0.14), '#222c44')])
MAMBI = [('#ddd6c4', '#c4bca6', '#6a4936', '#6a4936'), ('#a9bdca', '#d6cfbc', '#8e694b', '#8e694b'), ('#cfc7b2', '#aea68f', '#b18562', '#6b5136'),
         ('#d8d1be', '#bbb39c', '#583d2d', '#583d2d'), ('#c4bca6', '#d0c8b3', '#7b573f', '#5f452f')]
for k, (coat, legs, skin, shoes) in enumerate(MAMBI):         # (bare feet take the skin's colour)
    P['COSTUMES']['mambi' if k == 0 else f'mambi{k + 1}'] = dict(
        coat=coat, skin=skin, hair=STRAW if k != 3 else '#c7b07c', legs=legs, shoes=shoes,
        parts=hat(STRAW if k != 3 else '#c7b07c', 1.75 if k % 2 else 1.55) + [('belt', 'Hips', lambda: P['band'](P['ZW'], 0.14), '#6b5a48'), ('machete', 'Hips', machete, '#4a4038')])
P['COSTUMES']['mambi_officer'] = dict(coat='#d9d2bf', skin='#9a7353', hair='#c9b37e', legs='#9a927c', shoes='#3a2c22',
                                      parts=hat('#c9b37e', 1.6) + [('belt', 'Hips', lambda: P['band'](P['ZW'], 0.14), '#5a4636'), ('machete', 'Hips', machete, '#4a4038'),
                                                                   ('cross', 'Spine2', P['sash'], '#6b5a48')])
P['COSTUMES']['garcia'] = dict(coat='#dccfae', skin='#c9a27e', hair='#ece9df', legs='#d2c6a4', shoes='#6e4a2e',      # (concept sheet: cream uniform, brown boots)
                               parts=[('tails', 'Hips', lambda: P['tails'](1.25, 0.8), '#dccfae'), ('collar', 'Spine2', lambda: P['collar'](0.16), '#efe9dc'),
                                      ('buttons', 'Spine2', P['buttons'], '#c9a648')])
P['COSTUMES']['spanish98'] = dict(coat='#b4c0cd', skin='#d2a985', hair='#cdb98a', legs='#b9c5d1', shoes='#2a2622',
                                  parts=hat('#cdb98a', 1.5) + [('belt', 'Hips', lambda: P['band'](P['ZW'], 0.14), '#3a2f26')])


def hand_pos(arm, side='Right'):
    bpy.context.view_layer.update()
    body = [o for o in arm.children if o.type == 'MESH' and o.data.vertices and len(o.vertex_groups) > 10][0]
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    gn = {g.index: g.name for g in body.vertex_groups}
    ids = [v.index for v in body.data.vertices if v.groups and gn[max(v.groups, key=lambda g: g.weight).group].startswith(side + 'Hand')]
    return body.matrix_world @ (sum((ev.vertices[i].co for i in ids), Vector()) / len(ids))


PEOPLE = []


def stander(name, costume, x, y, face, k=0.0, pose=None, scale=1.0):
    """a standing figure facing the compass bearing `face` (0 = toward the city, +y)"""
    root, arm = person(name, costume, (x, y, 0.0), -face)
    root.scale = tuple(v * scale for v in root.scale)
    stand(arm, NK, pose=pose, k=k)
    PEOPLE.append((name, root, arm))
    return root, arm


SIT = {'LeftUpLeg': (90, 0, 4), 'RightUpLeg': (90, 0, -4), 'LeftLeg': (-88, 0, 0), 'RightLeg': (-88, 0, 0),
       'LeftArm': (70, 0, 12), 'RightArm': (70, 0, -12), 'LeftForeArm': (0, 0, 30), 'RightForeArm': (0, 0, -30)}


def sitter(name, costume, x, y, face, seat=0.42):
    root, arm = person(name, costume, (x, y, 0.0), -face)
    stand(arm, NK, pose=SIT, breathe=False)
    arm.pose.bones['Hips'].location = (0, -(0.87 - (seat + 0.1)) / 0.21, 0)      # (one unit of the hips' y is 0.21 m down)
    PEOPLE.append((name, root, arm))
    return root, arm


# the two American sentries, outside the gate, facing the road
for k, sx in enumerate((-1, 1)):
    r_, a_ = stander(f'sentry{k}', 'us_infantry98', sx * 1.8, -1.7, 180 + sx * 4, k=k * 1.7, pose=P['ORDER_ARMS'])
    P['order_arms'](f'sentry{k}_krag', a_)
r_, a_ = stander('us_officer', 'us_officer98', 2.7, 9.8, 190, k=0.6)
if SPANISH:
    stander('spanish0', 'spanish98', 3.7, 3.9, 200, k=1.1)
    stander('spanish1', 'spanish98', 4.9, 4.6, 165, k=2.3)

RIFLE_W, RIFLE_B = Soup(), Soup()


def grounded_rifle(x, y):
    RIFLE_W.tube((x, y, 0.0), (x + 0.02, y, 0.78), 0.035, n=5)
    RIFLE_B.tube((x + 0.02, y, 0.74), (x + 0.03, y, 1.24), 0.015, n=4)


if COLUMN:
    handcart(-6.1, -7.6, -24)
    # Garcia, bare-headed, his hat in his right hand, a little apart on the left of the road beside the head of the column
    g_root, g_arm = stander('garcia', 'garcia', GARCIA.x, GARCIA.y, GARCIA_FACE, k=0.3, scale=1.06,
                            pose={'RightArm': (74, 0, -14), 'RightForeArm': (0, 0, -112), 'RightHandIndex1': (50, 0, 0), 'RightHandIndex2': (50, 0, 0)})
    fdir = Vector((math.sin(math.radians(GARCIA_FACE)), math.cos(math.radians(GARCIA_FACE)), 0))
    hc = Vector((GARCIA.x, GARCIA.y, 1.22)) + fdir * 0.2      # the hat, held to his chest (a 3D prop just off the card's front edge)
    POSE[g_root.name] = dict(swap={'ta3': 'pa1'})   # the profile with the hat to his chest
    hat_parts = [] if CP['has_sprite']('garcia') else [cyl('garcia_hat_brim', hc - fdir * 0.012, hc + fdir * 0.012, 0.17, 0.17, STRAW, n=14),
                 cyl('garcia_hat_crown', hc, hc + fdir * 0.1, 0.095, 0.085, '#c4ad76', n=12)]
    for ob in hat_parts:
        M = ob.matrix_world.copy()
        ob.parent = g_root
        bpy.context.view_layer.update()
        ob.matrix_world = M
        ob['keep_with_card'] = True                           # cards_hook: the hat stays 3D beside his card
    # his officers: one at his left shoulder, two a few paces behind
    gp = Vector((-math.cos(math.radians(GARCIA_FACE)), math.sin(math.radians(GARCIA_FACE)), 0))
    OFF = [(GARCIA.x - 0.75, GARCIA.y - 0.95, 20),
           (C_END.x - 0.9, C_END.y - 2.6, 8), (C_END.x + 0.7, C_END.y - 3.3, 14)]
    for k, (x, y, fc_) in enumerate(OFF):
        stander(f'cuban_officer{k}', 'mambi_officer', x, y, fc_, k=1.0 + k)
    # the column: three ragged files on the left half of the road, the head 10 m short of the gate, all facing it
    FILES = (-1.25, -2.3, -3.3)
    HEAD_Y, GAP = -9.8, 1.32
    COLOUR = (0, 0)                                           # (rank, file) of the flag bearer
    kinds = ['mambi', 'mambi3', 'mambi4', 'mambi5', 'mambi', 'mambi2', 'mambi3']
    if CP['has_sprite']('mambi2'):                            # (mambi2's sprite is the flag bearer: only one man carries the flag)
        kinds[5] = 'mambi4'
    rc = random.Random(17)
    n_col = 0
    for rank in range(12):
        for fi, fx_ in enumerate(FILES):
            if rank >= 10 and rc.random() < 0.35:
                continue
            x = fx_ + rc.uniform(-0.22, 0.22)
            y = HEAD_Y - rank * GAP + rc.uniform(-0.28, 0.28) - (0.4 if fi == 1 else 0.0)
            nm = f'mambi_r{rank}f{fi}'
            m_root, _ = stander(nm, 'mambi2' if (rank, fi) == COLOUR else kinds[(rank * 3 + fi * 2 + rc.randint(0, 1)) % 7], x, y, rc.uniform(-5, 9), k=rc.uniform(0, 6), scale=rc.uniform(0.94, 1.04))
            n_col += 1
            rp = random.Random(rank * 7 + fi)                 # (its own draw: the column's layout stays as it was)
            if (rank, fi) != COLOUR and rp.random() < 0.3:    # some seen from behind stand three-quarters on, bedroll and rifle shouldered
                POSE[m_root.name] = dict(swap={'tb2': 'pa1'}, flip=rp.random() < 0.5)
            if (rank, fi) == COLOUR and CP['has_sprite']('mambi2'):
                pass                                          # the bearer's sprite carries the flag itself
            elif (rank, fi) == COLOUR:                        # the Cuban flag on its staff, planted beside the bearer
                sx_, sy_ = x + 0.36, y + 0.12
                cyl('cuba_staff', (sx_, sy_, 0.0), (sx_, sy_, 3.0), 0.025, 0.02, '#6b5442', n=6)
                ico('cuba_finial', (sx_, sy_, 3.06), 0.05, '#b8923e', 1)
                flag('cuba_flag_ob', CUBA_IMG, 1.7, 0.85, (sx_ + 0.02, sy_, 2.98), math.radians(-8), wave=0.07, phase=5.0)
            elif rc.random() < 0.42:
                grounded_rifle(x - 0.3, y + 0.06)
    # stragglers behind, and men resting on the bank at the roadside
    for k, (x, y, fc_) in enumerate(((-0.2, HEAD_Y - 13 * GAP - 0.6, -4), (-2.9, HEAD_Y - 13 * GAP - 1.5, 6), (1.6, HEAD_Y - 11.5 * GAP, -10), (-4.4, HEAD_Y - 6.2 * GAP, 12))):
        s_root, _ = stander(f'mambi_s{k}', kinds[(k * 2 + 1) % 7], x, y, fc_, k=k * 1.3, scale=rc.uniform(0.94, 1.03))
        n_col += 1
        if k == 2:                                            # one down on a knee at the roadside
            POSE[s_root.name] = dict(cell='pa3', flip='face')
    BANK_X = -5.5
    bv, bf = [], []
    for i in range(13):                                       # a low earth bank along the left of the road
        y = -13.0 - i * 1.4
        kz = 0.0 if i in (0, 12) else 1.0 + 0.1 * math.sin(i * 2.1)
        bv += [(BANK_X + 0.5 - 0.08 * math.sin(i * 1.3), y, 0.0), (BANK_X + 0.28, y, 0.4 * kz), (BANK_X - 0.9, y, 0.5 * kz), (BANK_X - 2.3 - 0.2 * math.sin(i), y, 0.0)]
        if i:
            a = (i - 1) * 4
            bf += [(a + j + 4, a + j + 5, a + j + 1, a + j) for j in range(3)]
    mesh_from('bank', bv, bf, EARTH)
    for k, y in enumerate((-15.6, -17.4, -21.3, -24.0)):
        s_root, _ = sitter(f'mambi_sit{k}', kinds[(k + 2) % 7], BANK_X + 0.12, y, 78 - k * 6)
        POSE[s_root.name] = dict(cell='pa2', flip='face', dz=0.36)     # sitting on the bank's crest
        n_col += 1
    grounded_rifle(BANK_X + 0.55, -16.5)
    # two more resting in the ceiba's shade on the far side of the road, their bedrolls and a rifle against the trunk
    # (foreground dressing for 'wide')
    for k, (x, y, fc_) in enumerate(((9.3, -22.7, -96), (10.5, -24.0, -112))):
        s_root, _ = sitter(f'mambi_shade{k}', kinds[(k * 3 + 1) % 7], x, y, fc_)
        POSE[s_root.name] = dict(cell='pa2', flip='face')
        n_col += 1
    for k, (x, y, a) in enumerate(((10.2, -21.7, 20), (9.0, -21.2, -35), (11.3, -23.0, 70))):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * 0.42
        cyl(f'shade_roll{k}', (x - d.x, y - d.y, 0.13), (x + d.x, y + d.y, 0.13), 0.14, 0.14, '#8d8f8b' if k != 1 else '#a08a66', n=10)
    cyl('shade_rifle', (10.95, -20.35, 0.0), (11.35, -19.95, 1.22), 0.03, 0.022, '#5a4532', n=5)
    ico('shade_hat', (9.6, -21.0, 0.05), 0.24, STRAW, 1, (1, 1, 0.3))
    print('SANTIAGO column', n_col, 'men')
RIFLE_W.build('column_rifles', '#5a4532')
RIFLE_B.build('column_barrels', '#2b2622')
arms[0].build('stacked_arms', '#5a4532')
arms[1].build('stacked_barrels', '#2b2622')

# ================================================================ life: wind, cloud shadows, dust, people at work inside the line
# (Ellis, Nov 27: "plenty of movement and life". A hot, still noon with waiting men: everything small and slow, on twos)
from mathutils import kdtree
KF = list(range(0, NK, 2)) if NK > 1 else [0]                # keys on twos, held (the set's 12 fps life)


def _const(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


def wind(ob, weight, amp, scale, speed, mid=0.42, axis='X', seed=0):
    """sway a mesh in the breeze: a Displace along the wind by a drifting noise field, weighted per vertex (0 at the root)"""
    if ob is None:
        return
    vg = ob.vertex_groups.get('sway')
    if vg is None:
        vg = ob.vertex_groups.new(name='sway')
        mw = ob.matrix_world
        for v in ob.data.vertices:
            w = weight(mw @ v.co)
            if w > 0.001:
                vg.add([v.index], min(1.0, w), 'REPLACE')
    tex = bpy.data.textures.new(ob.name + '_wind', 'CLOUDS')
    tex.noise_scale, tex.noise_depth = scale, 1
    fld = empty(ob.name + f'_windfield{seed}', (seed * 37.0, seed * 11.0, 0.0))
    for f in KF:                                              # the gusts travel downwind
        fld.location.x = seed * 37.0 - speed * TQ[f]
        fld.keyframe_insert('location', index=0, frame=f)
    _const(fld)
    md = ob.modifiers.new(f'wind{seed}', 'DISPLACE')
    md.texture, md.texture_coords, md.texture_coords_object = tex, 'OBJECT', fld
    md.direction, md.vertex_group, md.strength, md.mid_level = axis, 'sway', amp, mid


# palms: the fronds swing about their crowns, the tips most
_kd = kdtree.KDTree(len(PALM_TOPS))
for i, (t_, L_) in enumerate(PALM_TOPS):
    _kd.insert(t_, i)
_kd.balance()


def _frond_w(p):
    co, i, d = _kd.find(p)
    return (d / PALM_TOPS[i][1]) ** 1.4


def _grass_w(p):
    return max(0.0, (p.z - Hgt(p.x, p.y)) / 0.9) ** 1.3


for c in range(2):
    wind(bpy.data.objects.get(f'palm_fronds{c}'), _frond_w, 0.55, 9.0, 3.0, seed=1)
    wind(bpy.data.objects.get(f'palm_fronds{c}'), _frond_w, 0.3, 11.0, 2.5, axis='Y', mid=0.5, seed=2)
for c in range(3):                                            # the ceiba's canopy, barely
    wind(bpy.data.objects.get(f'ceiba_canopy{c}'), lambda p: max(0.0, (p.z - 14.0) / 8.0), 0.22, 8.0, 2.0, seed=3)
for nm in ('tallgrass_lt', 'tallgrass_dk'):                   # the dry grass ripples as the breeze crosses it
    wind(bpy.data.objects.get(nm), _grass_w, 0.16, 1.6, 2.6, mid=0.38, seed=4)
    wind(bpy.data.objects.get(nm), _grass_w, 0.08, 1.9, 2.0, axis='Y', mid=0.5, seed=5)

# cloud shadows: flat soft blobs high over the valley that only the sun sees (alpha 0 to the camera, on in the shadow
# pass), drifting slowly downwind across the road and the city
csm = bpy.data.materials.new('cloud_shadow')
csm.use_nodes = True
nt = csm.node_tree
for n_ in list(nt.nodes):
    if n_.type != 'OUTPUT_MATERIAL':
        nt.nodes.remove(n_)
tc, vl, mr = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeVectorMath'), nt.nodes.new('ShaderNodeMapRange')
vl.operation = 'LENGTH'
nt.links.new(tc.outputs['Object'], vl.inputs[0])
mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.35, 1.0
mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = 0.55, 0.0
nt.links.new(vl.outputs['Value'], mr.inputs['Value'])
lp, mul, inv = nt.nodes.new('ShaderNodeLightPath'), nt.nodes.new('ShaderNodeMath'), nt.nodes.new('ShaderNodeMath')
mul.operation, inv.operation = 'MULTIPLY', 'SUBTRACT'
inv.inputs[0].default_value = 1.0
nt.links.new(lp.outputs['Is Camera Ray'], inv.inputs[1])           # (EEVEE: 0 in the shadow maps, 1 for the camera)
nt.links.new(inv.outputs[0], mul.inputs[0])
nt.links.new(mr.outputs['Result'], mul.inputs[1])
mixs, trn, dif = nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeBsdfTransparent'), nt.nodes.new('ShaderNodeBsdfDiffuse')
nt.links.new(mul.outputs[0], mixs.inputs['Fac'])
nt.links.new(trn.outputs[0], mixs.inputs[1])
nt.links.new(dif.outputs[0], mixs.inputs[2])
nt.links.new(mixs.outputs[0], [n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL'][0].inputs['Surface'])
csm.blend_method, csm.shadow_method = 'CLIP', 'OPAQUE'       # (EEVEE legacy: the shadow map takes the shape whole, the camera
csm.alpha_threshold = 0.5                                      # clips it away: alpha is 0 to every ray the camera's shading sees)
rcs = random.Random(77)
CSH = ((-50, -20, 22, 14), (-60, -30, 45, 30), (30, 60, 60, 38), (-150, 170, 80, 50), (-20, 250, 70, 45), (110, 220, 75, 48),
       (-230, 300, 90, 55), (70, -80, 50, 34), (-110, 40, 55, 36))
if MOT_SEC and CAMN == 'high':                                # (from the hill their hard edges read as dark ellipses on the land)
    CSH = ()
for k, (x, y, rx, ry) in enumerate(CSH):
    zc = max(Hgt(x + u * rx, y + v * ry) for u in (-1, 0, 1) for v in (-1, 0, 1)) + 14.0   # (low enough to sit in the
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=6, radius=1.0, location=(x, y, zc))   # sun's shadow cascades)
    cs_ = bpy.context.active_object
    cs_.name = f'cloud_shadow{k}'
    cs_.scale = (rx, ry, 1.5)
    cs_.rotation_euler[2] = rcs.uniform(-0.5, 0.5)
    cs_.data.materials.append(csm)
    for f in KF:
        cs_.location.x = x + 3.2 * TQ[f]           # (the first crosses the road and the column 6 to 20 s into 'open')
        cs_.keyframe_insert('location', index=0, frame=f)
    _const(cs_)

# dust lifted off the road when a breeze crosses it: small low puffs in gusts
dm = FX['soft_mat']('dust', '#e6d0a6' if LOOK_ != 'evening' else '#e8bf98', '#bfa27a', alpha=0.38, shadows=False)
for k, (bx, by, per, ph) in enumerate(((1.8, -3.5, 9.0, 0.3), (-1.0, 24.0, 11.0, 2.9), (4.5, -26.0, 10.0, 5.1), (-0.5, 55.0, 13.0, 1.7))):
    pl = FX['Plume'](f'dust{k}', (bx, by, Hgt(bx, by) + 0.15), dm, n=7, r0=0.25, r1=1.9, rise=1.6, drift=(7.5, 1.5, 0.0), life=3.6, seed=60 + k)
    for f in KF:
        t = 20.0 + TQ[f]
        g = max(0.0, math.sin(2 * math.pi * t / per + ph)) ** 3      # a gust now and then
        for ob, ph_, wob, sz, side in pl.puffs:
            pos, r, fade = pl.state(t, ph_, wob, sz, side)
            ob.location, ob.scale, ob.color = pos, (r, r, r * 0.55), (1, 1, 1, fade * g)
            for dp in ('location', 'scale', 'color'):
                ob.keyframe_insert(dp, frame=f)
    for ob, *_ in pl.puffs:
        _const(ob)


def walker(name, costume, path, t0, speed, phase=0):
    """a figure walking a straight path at `speed` m/s from t0 s; he waits at the far end (the hook draws him walking
    while he moves, standing once he stops)"""
    a, b = Vector((*path[0], 0.0)), Vector((*path[1], 0.0))
    d = b - a
    if MODE == 'motion':                                      # (Nov 28: the drawn stride is ~0.42 m a step; at ~2 steps a second
        speed *= 0.72                                         #  that is ~0.85 m/s. card_extras steps the drawings by distance)
    root, arm = stander(name, costume, a.x, a.y, math.degrees(math.atan2(d.x, d.y)), k=phase)
    root['walk_phase'] = phase                                # (card_extras: not in step with the next man)
    for f in range(NK):
        u = min(1.0, max(0.0, (f / FPS - t0) * speed / d.length))
        root.location = a + d * u
        root.keyframe_insert('location', frame=f)
    return root


# inside the line: soldiers about their work along the trench, a pair strolling, one coming down from the city
walker('us_walk0', 'us_infantry98', ((-26.0, 13.5), (24.0, 14.5)), 0.0, 1.15, 0)
walker('us_walk1', 'us_infantry98', ((-27.2, 14.3), (22.8, 15.3)), 0.0, 1.15, 2)
walker('us_walk2', 'us_infantry98', ((18.0, 21.5), (-30.0, 19.0)), 3.0, 1.25, 1)
walker('us_walk3', 'us_infantry98', ((-6.0, 70.0), (-1.5, 30.0)), 4.0, 1.2, 3)

# a mule cart of the army's train coming slowly down the road from the city, a soldier at the mule's head
MULE = '#6b5646'
b4 = set(bpy.data.objects)
ico('mule_body', (0, 0, 1.15), 0.5, MULE, 1, (0.62, 1.6, 0.75))
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl(f'mule_leg{sx}{sy}', (sx * 0.17, sy * 0.52, 1.0), (sx * 0.17, sy * 0.55, 0.0), 0.06, 0.045, MULE, n=5)
    cyl(f'mule_ear{sx}', (sx * 0.07, -0.98, 1.85), (sx * 0.16, -0.95, 2.18), 0.04, 0.02, MULE, n=4)
cyl('mule_neck', (0, -0.65, 1.35), (0, -0.95, 1.75), 0.16, 0.12, MULE, n=6)
ico('mule_head', (0, -1.12, 1.68), 0.22, '#5d4a3c', 1, (0.7, 1.4, 0.75))
cyl('mule_tail', (0, 0.78, 1.25), (0, 0.9, 0.65), 0.04, 0.02, '#3b2f27', n=4)
mule = empty('mule', (0, 0, 0))
adopt(mule, b4)
cart2 = handcart(0, 0, 0)
MULE_Y0 = 92.0 if not (MOT_SEC and CAMN == 'gate') else 44.0   # (gate clip: the cart comes down the last stretch of road)
MULE_V = 0.85 if MODE == 'motion' else 1.0                     # (m/s; the muleteer walks at the mule's head)
for f in range(NK):
    y_ = MULE_Y0 - MULE_V * f / FPS
    mule.location = (road_x(y_) + 0.6, y_, Hgt(road_x(y_), y_) + 0.025 * math.sin(TQ[f] * 2 * math.pi * 1.5))
    cart2.location = (road_x(y_ + 3.9) + 0.6, y_ + 3.9, Hgt(road_x(y_ + 3.9), y_ + 3.9))
    for ob in (mule, cart2):
        ob.keyframe_insert('location', frame=f)
walker('us_muleteer', 'us_infantry98', ((road_x(MULE_Y0) - 0.5, MULE_Y0 - 1.2), (road_x(MULE_Y0 - MULE_V * NK / FPS) - 0.5, MULE_Y0 - 1.2 - MULE_V * NK / FPS)), 0.0, MULE_V / (0.72 if MODE == 'motion' else 1.0), 4)

# Nov 28 (coordinator): more life in two motion clips.
#  gate: soldiers about their work inside the line, starting in frame - crossing both ways, one coming down the road
#        toward the gate, one walking back up it, a pair stopping to talk
#  high: people near the lens on the hillside so the shot has figures that read: a picket of two looking down at the
#        city, soldiers going down the slope toward the line, a pair crossing the slope
if MOT_SEC and CAMN == 'gate':
    for k_, (pa, pb, t0_, sp_) in enumerate((((-9.0, 12.0), (14.0, 12.6), 0.0, 1.1), ((8.5, 16.5), (-14.0, 16.0), 0.3, 1.15),
                                             ((-11.0, 21.0), (12.0, 21.8), 1.0, 1.2), ((6.0, 26.0), (-14.0, 25.0), 2.5, 1.1),
                                             ((-1.8, 40.0), (-1.6, 4.5), 0.0, 1.05), ((-0.8, 6.0), (-0.6, 40.0), 0.8, 1.1),
                                             ((-4.0, 9.5), (3.0, 9.8), 4.5, 1.0), ((12.0, 31.0), (-12.0, 30.0), 0.0, 1.2))):
        walker(f'gate_walk{k_}', 'us_infantry98', (pa, pb), t0_, sp_, k_ % 5)
    POSE['sentry1'] = dict(breath=(0.006, 4.4, 2.2), beats=[(int(1.4 * FPS), int(3.0 * FPS), dict(swap={'ta1': 'ta3'}, flip=True)),
                                                           (int(7.4 * FPS), int(9.2 * FPS), dict(swap={'ta1': 'ta2'}, flip=True))])
if os.environ.get('HPROBE'):
    for fw_ in range(0, 420, 20):
        q_ = Vector((HCAM[0], HCAM[1], 0)) + _hd * fw_
        print('HPROBE', fw_, round(q_.x, 1), round(q_.y, 1), round(Hgt(q_.x, q_.y), 1), flush=True)
if MOT_SEC and CAMN == 'high':
    # Ellis (Nov 28): "try high noon lower". The camera comes down the hill to where the slope eases (140 m along the
    # view, ~13 m over the valley floor), at eye height, tilted 10 degrees down: men on the hillside a few metres off
    # in the lower frame, the file marching up the road 70-110 m out, the line, the city and the bay above.
    def _hq(fwd, side):
        q_ = Vector((HCAM[0], HCAM[1], 0)) + _hd * fwd + _hr * side
        return q_.x, q_.y
    HF = 140.0
    _hc = Vector((*_hq(HF, 0.0), 0.0))
    _hc.z = Hgt(_hc.x, _hc.y) + 1.65
    HIGH_LOW = (_hc, _hc + Vector((_hd.x, _hd.y, 0.0)) * 100.0 + Vector((0, 0, -math.tan(math.radians(10.0)) * 100.0)))
    _hb = math.degrees(math.atan2(_hd.x, _hd.y))
    # the foreground: a picket on the hillside, left and right thirds, looking down at the city; breathing, turning
    for k_, (fw_, sd_, cos_, fc_) in enumerate(((HF + 8.5, -3.6, 'mambi', -10), (HF + 9.5, -2.2, 'mambi4', 15), (HF + 11.0, 4.2, 'us_infantry98', -25),
                                                 (HF + 10.0, 5.6, 'mambi3', 5))):
        r_, a_ = stander(f'high_fg{k_}', cos_, *_hq(fw_, sd_), _hb + fc_, k=k_)
        r_.location.z = Hgt(r_.location.x, r_.location.y)
        POSE[f'high_fg{k_}'] = dict(breath=(0.014, 3.4 + 0.5 * k_, 1.6 * k_), roll=((1.2, -1.0, 0.9, -1.3)[k_], 4.6 + 0.4 * k_, k_),
                                    beats=[(int((1.5 + 2.6 * k_) * FPS), int((3.1 + 2.6 * k_) * FPS), dict(swap={'tb2': 'tb1', 'tb1': 'tb2'}, flip=bool(k_ % 2)))])
    _hw = []
    _hw += [((HF + 6.0, 1.2), (HF + 70.0, 0.4), 0.3, 1.1), ((HF + 5.0, -0.6), (HF + 70.0, -1.8), 1.6, 1.05)]   # two going down the hill (back walk)
    _hw += [((HF + 14.0, -9.0), (HF + 15.0, 12.0), 0.0, 1.0)]                                                # one crossing the slope (profile)
    for k_ in range(16):                                      # the file on the road, two abreast, marching up into the city
        y0_ = 24.0 - (k_ // 2) * 2.2
        _hw.append(((road_x(y0_) + (-0.7 if k_ % 2 else 0.7), y0_), (road_x(y0_ + 60.0) + (-0.7 if k_ % 2 else 0.7), y0_ + 60.0), 0.0, 1.15))
    for k_ in range(6):                                       # a squad along the line, left to right
        _hw.append(((-34.0 - k_ * 2.0, 17.5 + 0.4 * (k_ % 2)), (40.0 - k_ * 2.0, 18.5 + 0.4 * (k_ % 2)), 0.0, 1.1))
    for k_ in range(5):                                       # and others the other way, further in
        _hw.append(((30.0 + k_ * 2.4, 27.0), (-40.0 + k_ * 2.4, 26.0), 0.5 * k_, 1.05))
    for k_, (a_, b_, t0_, sp_) in enumerate(_hw):
        pa_ = _hq(*a_) if k_ < 3 else a_
        pb_ = _hq(*b_) if k_ < 3 else b_
        r_ = walker(f'high_walk{k_}', ('mambi', 'us_infantry98', 'mambi')[k_] if k_ < 3 else 'us_infantry98', (pa_, pb_), t0_, sp_, k_ % 5)
        if k_ >= 3:
            r_.scale = tuple(v * 1.2 for v in r_.scale)       # (70-110 m out: a touch larger so the file reads)

# a dog trotting across the road behind the gate, late in the shot
b4 = set(bpy.data.objects)
DOG = '#b39470'
ico('dog_body', (0, 0, 0.42), 0.22, DOG, 1, (1.7, 0.75, 0.75))
ico('dog_head', (0.42, 0, 0.58), 0.13, DOG, 1, (1.3, 0.9, 0.9))
cyl('dog_snout', (0.5, 0, 0.55), (0.64, 0, 0.53), 0.06, 0.045, '#9c7f5e', n=5)
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl(f'dog_leg{sx}{sy}', (sx * 0.24, sy * 0.08, 0.38), (sx * 0.26, sy * 0.08, 0.0), 0.04, 0.03, DOG, n=4)
    cyl(f'dog_ear{sx}', (0.38, sx * 0.07, 0.66), (0.36, sx * 0.09, 0.76), 0.035, 0.015, '#8d7254', n=3)
cyl('dog_tail', (-0.36, 0, 0.48), (-0.6, 0, 0.62), 0.03, 0.015, DOG, n=4)
dog = empty('dog', (0, 0, 0))
adopt(dog, b4)
DOG_T0, DOG_T1 = (21.0, 30.0) if not (MOT_SEC and CAMN == 'gate') else (1.5, 9.5)   # seconds: in the held end framing (gate clip: early)
DOG_X0, DOG_DX = (-30.0, 34.0) if not (MOT_SEC and CAMN == 'gate') else (-16.0, 30.0)
for f in range(NK):
    u = min(1.0, max(0.0, (f / FPS - DOG_T0) / (DOG_T1 - DOG_T0)))
    x_ = DOG_X0 + DOG_DX * u
    dog.location = (x_, 26.0 + 1.5 * math.sin(u * 3.0), Hgt(x_, 26.0) + (0.04 * abs(math.sin(TQ[f] * 2 * math.pi * 2.2)) if 0 < u < 1 else 0.0))
    dog.keyframe_insert('location', frame=f)

# the column breathes: men turn their heads (the back view to the three-quarter back and again), shoulders rise and
# fall, the colour sways; Garcia stays still in profile; the left sentry glances along the wire once, on the narration's
# "orders to keep Garcia's men outside" (about 30 to 33.5 s into the cold open)
if COLUMN:
    rl = random.Random(4242)
    T_END_S = NK / FPS
    for rank in range(12):
        for fi in range(3):
            nm = f'mambi_r{rank}f{fi}'
            if nm not in bpy.data.objects:
                continue
            r = POSE.setdefault(nm, {})
            if (rank, fi) == COLOUR:
                r['roll'] = (1.4, 5.5, 0.0)
                r['breath'] = (0.008, 4.2, 1.0)
                continue
            if rl.random() < 0.55:
                r['breath'] = (rl.uniform(0.005, 0.01), rl.uniform(3.4, 5.0), rl.uniform(0, 6.28))
            if rl.random() < 0.4 and T_END_S > 4:
                beats = []
                t = rl.uniform(1.5, 6.0)
                while t < T_END_S - 2.0:
                    d_ = rl.uniform(1.8, 3.6)
                    beats.append((int(t * FPS), int((t + d_) * FPS), dict(swap={'tb2': 'tb1', 'pa1': 'tb1'}, flip=rl.random() < 0.5)))
                    t += d_ + rl.uniform(7.0, 13.0)
                r['beats'] = beats
    for k in range(3):
        POSE.setdefault(f'cuban_officer{k}', {})['breath'] = (0.008, 4.6 + k * 0.4, k * 1.9)
    POSE.setdefault('mambi_shade1', {})['beats'] = [(int(9 * FPS), int(14 * FPS), dict(cell='pa3'))]
GLANCE = (30.0, 33.5) if MODE != 'motion' else (3.5, 6.0)
POSE['sentry0'] = dict(breath=(0.005, 4.0, 0.5),
                       beats=[(int(GLANCE[0] * FPS), int(GLANCE[1] * FPS), dict(swap={'ta1': 'pa2', 'ta2': 'pa2'}, flip=False))])
POSE.setdefault('sentry1', dict(breath=(0.005, 4.4, 2.2)))   # (the gate clip sets its own turns)
if MODE == 'motion':                                          # every walker its own pace (ep2/blender/life.py: drift, pauses)
    LF = {'__name__': 'life'}
    exec(compile(open(os.path.join(HERE, 'life.py'), encoding='utf-8').read(), os.path.join(HERE, 'life.py'), 'exec'), LF)
    LF['setup'](sc, FPS, NK, empty, ico, cyl, mesh_from, ground=Hgt)
    for k_, nm in enumerate(('us_walk0', 'us_walk1', 'us_walk2', 'us_walk3') + tuple(f'gate_walk{i}' for i in range(8)) + tuple(f'high_walk{i}' for i in range(30))):
        if nm in bpy.data.objects:
            LF['revary'](bpy.data.objects[nm], 900 + k_, pauses=0.3, zfix=Hgt if nm.startswith(('gate_', 'high_')) else None)
print('SANTIAGO life: wind on palms, ceiba, grass; 8 cloud shadows; 4 dust gusts; 5 walkers; a mule cart; a dog', flush=True)

# ================================================================ light: the three looks
LOOKS = {
    # sun (tilt from overhead, compass turn), energy, colour, sky top, sky horizon, haze (start, depth, strength), haze colour, shadow fill, fill strength
    'noon': dict(sun=(36, -38), energy=5.0, col=(1.0, 0.96, 0.88), top='#a9c6c9', hor='#f1e7c8', haze=(60.0, 1300.0, 0.44), mist='#e6e3d0', fill='#b5c6c8', fs=0.85),
    'afternoon': dict(sun=(57, -48), energy=4.7, col=(1.0, 0.89, 0.72), top='#86a9b6', hor='#ecdcb6', haze=(70.0, 1200.0, 0.55), mist='#e7dcc0', fill='#a9bcc4', fs=0.75),
    'evening': dict(sun=(80, -70), energy=3.4, col=(1.0, 0.6, 0.34), top='#7186a8', hor='#f1bb8c', haze=(60.0, 1000.0, 0.6), mist='#ecbd9b', fill='#7d92c6', fs=0.8),
}
LK_ = LOOKS[LOOK_]
sun = bpy.data.objects['sun']
sun.rotation_euler = (math.radians(LK_['sun'][0]), 0, math.radians(LK_['sun'][1]))
sun.data.energy = LK_['energy']
sun.data.color = LK_['col']
sun.data.shadow_cascade_max_distance = 320
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8
ramp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
ramp.color_ramp.elements[0].color = lin(LK_['top'])
ramp.color_ramp.elements[1].color = lin(LK_['hor'])
ramp.color_ramp.elements[1].position = 0.62

# ---- the finishing pass
LK = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
RULES = {GRASS: (0.16, 0.05, None, 1.0), GRASS_LT: (0.1, 0.2, None, 1.0), GRASS_DK: (0.1, 0.2, None, 1.0), EARTH: (0.1, 0.3, None, 1.0),
         ROAD: (0.12, 0.1, None, 1.0), ROAD_LT: (0.05, 0.2, None, 1.0), RUT: (0.05, 0.2, None, 1.0),
         STONE: (0.18, 1.5, 0.36, 0.78), STONE_DK: (0.12, 1.2, 0.36, 0.85), PLANK: (0.08, 0.6, 0.22, 0.84), TIMBER: (0.1, 0.8, None, 1.0),
         TILE: (0.12, 0.9, 0.3, 0.86), TILE_DK: (0.1, 0.6, 0.4, 0.88), PAL: (0.06, 0.25, None, 1.0), CATH: (0.06, 0.25, None, 1.0),
         MTN: (0.12, 0.0016, None, 1.0), WATER: (0.05, 0.004, None, 1.0), CANVAS: (0.05, 0.6, None, 1.0)}
for c in WALLS:
    RULES[c] = (0.07, 0.3, None, 1.0)
for c in ROOFS:
    RULES[c] = (0.12, 0.5, 0.45, 0.88)
for c in BAG:
    RULES[c] = (0.1, 2.0, None, 1.0)
LK['finish'](sc, rules=RULES, haze=LK_['haze'], shadow_fill=LK_['fill'], fill_strength=LK_['fs'])
sc.view_layers[0].use_pass_z = True                           # the sky keeps its colour: the haze is held off infinite depth
ct = sc.node_tree
rl = [n for n in ct.nodes if n.type == 'R_LAYERS'][0]
mmul = [n for n in ct.nodes if n.type == 'MATH'][0]
mixn = [n for n in ct.nodes if n.type == 'MIX_RGB'][0]
mixn.inputs[2].default_value = lin(LK_['mist'])
gt = ct.nodes.new('CompositorNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 30000.0
ct.links.new(rl.outputs['Depth'], gt.inputs[0])
k1 = ct.nodes.new('CompositorNodeMath'); k1.operation = 'MULTIPLY_ADD'; k1.inputs[1].default_value = -0.75; k1.inputs[2].default_value = 1.0
ct.links.new(gt.outputs[0], k1.inputs[0])
k2 = ct.nodes.new('CompositorNodeMath'); k2.operation = 'MULTIPLY'
ct.links.new(mmul.outputs[0], k2.inputs[0]); ct.links.new(k1.outputs[0], k2.inputs[1])
ct.links.new(k2.outputs[0], mixn.inputs['Fac'])

# ================================================================ cameras
cam, tgt = sc.camera, bpy.data.objects['target']
for ob in (cam, tgt):
    ob.animation_data_clear()
cam.data.clip_start, cam.data.clip_end = 0.25, 40000


def aim(pos, yaw, pitch, dist=60.0):
    y_, p_ = math.radians(yaw), math.radians(pitch)
    return Vector(pos) + dist * Vector((math.sin(y_) * math.cos(p_), math.cos(y_) * math.cos(p_), math.sin(p_)))


def angles(a, b):
    d = Vector(b) - Vector(a)
    return math.degrees(math.atan2(d.x, d.y)), math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))


YAW_END, PITCH_END, LENS_END, LENS_START = (B_FLAG + B_GARCIA) / 2 + 2.0, 2.8, 50.0, 340.0


def open_state(u):
    """the cold-open move at u = 0..1: one dolly back along the line from the palace's flag through the gate, the lens
    opening from a long one on the flag to 50 mm, the aim easing off the flag to hold it and Garcia either side of
    centre, the focus racking from the flag to him. Card rules: the camera only backs away (no orbit); the sentries are
    seen square from the front, the head of the column from behind as the camera draws level with it, Garcia in profile"""
    pos = cam_on_line(T_START + (T_END - T_START) * smoother(u), EYE + (EYE_END - EYE) * smoother((u - 0.3) / 0.7))
    lens = math.exp(math.log(LENS_START) + (math.log(LENS_END) - math.log(LENS_START)) * smoother(u / 0.62))
    yf, pf_ = angles(pos, FLAGC)
    ea = smoother((u - 0.28) / 0.72)
    yaw, pitch = yf + (YAW_END - yf) * ea, pf_ + (PITCH_END - pf_) * ea
    ef = smoother((u - 0.5) / 0.47)
    focus = math.exp(math.log(280.0) + (math.log(D_GARCIA) - math.log(280.0)) * ef)
    return pos, aim(pos, yaw, pitch), lens, focus, 8.0 + (2.8 - 8.0) * ef


CAMS = {
    # name: (lens, position, look-at, focus distance, f-stop): each has something near the lens, a middle ground and the far city or hills
    'wide': (28, (4.9, -46.0, 1.7), (-3.4, 0.0, 6.6), 30.0, 2.8),          # low behind the column; dry grass at the lens, the ceiba over the right (plate S1)
    'gate': (35, (0.0, -9.2, 1.55), (-0.45, 0.0, 2.25), 9.0, 4.0),         # square on; blockhouse and sandbags either side (plate S1)
    'reverse': (40, (-0.9, 9.6, 1.65), (-0.75, -14.0, 1.25), 21.0, 2.8),   # out through the gate's timbers at the column
    'flag': (220, tuple(cam_on_line(3.0) + Vector((0, 0, 0.1))), (POLE.x - 7.0, POLE.y, POLE.z + 2.0), None, 8.0),
    'high': (28, (HCAM[0], HCAM[1], HCZ), HLOOK, None, 8.0),   # from the hill: the line, the city, the bay (plate S2); figures tiny
}


if MOT_SEC and CAMN == 'high':                                # (lower, on the hillside: see HIGH_LOW)
    CAMS['high'] = (28, tuple(HIGH_LOW[0]), tuple(HIGH_LOW[1]), 12.0, 8.0)


def set_cam(pos, look, lens, focus=None, fstop=2.8, frame=None):
    cam.location, tgt.location, cam.data.lens = pos, look, lens
    cam.data.dof.use_dof = focus is not None
    if focus is not None:
        cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = focus, fstop
    if frame is not None:
        cam.keyframe_insert('location', frame=frame)
        tgt.keyframe_insert('location', frame=frame)
        cam.data.keyframe_insert('lens', frame=frame)
        cam.data.dof.keyframe_insert('focus_distance', frame=frame)
        cam.data.dof.keyframe_insert('aperture_fstop', frame=frame)


if MODE == 'open':
    for f in range(N):
        if f < OPEN_MOVE:
            set_cam(*open_state(f / (OPEN_MOVE - 1)), frame=f)
        else:                                                 # the tail: hold the end framing, ease the lens in ~14%
            p_, l_, lens_, foc_, fs_ = open_state(1.0)
            k = smoother((f - OPEN_MOVE + 1) / max(1, N - OPEN_MOVE))
            # the push travels toward Garcia: the aim eases 2.5 degrees his way (and a touch up, to his head) while the
            # lens lengthens 10%, so he keeps air on his left and the bearer, the gate and the flag stay in
            set_cam(p_, aim(p_, YAW_END - 2.5 * k, PITCH_END + 0.6 * k), lens_ * (1.0 + 0.10 * k), foc_, fs_, frame=f)
    for idb in (cam, tgt, cam.data):
        for fc in idb.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
elif MODE == 'raise':
    set_cam(CAMS['flag'][1], CAMS['flag'][2], CAMS['flag'][0])
elif MODE == 'motion':
    for f in range(N):
        u = f / max(1, N - 1)
        k = (0.5 - 0.5 * math.cos(math.pi * (0.06 + 0.88 * u)) - 0.0089) / 0.9822     # eased, already moving at both ends
        if CAMN == 'profile':                                 # the open's end framing, the slow push toward Garcia continuing
            p_, l_, lens_, foc_, fs_ = open_state(1.0)
            set_cam(p_, aim(p_, YAW_END - 2.5 * k, PITCH_END + 0.6 * k), lens_ * (1.0 + 0.10 * k), foc_, fs_, frame=f)
            continue
        lens_, pos_, look_, foc_, fs_ = CAMS[CAMN]
        pos_, look_ = Vector(pos_), Vector(look_)
        fwd = (look_ - pos_)
        fwd.z = 0
        fwd.normalize()
        side = Vector((fwd.y, -fwd.x, 0.0))
        dp, dl, zf = {'wide': (fwd * 1.8 + Vector((0, 0, -0.05)), Vector(), 1.0),
                      'gate': (fwd * 0.9 + side * 0.25, side * 0.1, 1.0),
                      'reverse': (side * 0.7, side * 0.3, 1.02),
                      'high': (side * 1.4, side * 2.8, 1.03),     # (shorter, Nov 28: the move carried a palm trunk into the right edge)
                      'flag': (Vector(), Vector((0, 0, 0.6)), 1.03)}[CAMN]
        set_cam(pos_ + dp * k, look_ + dl * k, lens_ * (1 + (zf - 1) * k), foc_, fs_ if fs_ else 2.8, frame=f)
    for idb in (cam, tgt, cam.data):
        if idb.animation_data and idb.animation_data.action:
            for fc in idb.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
elif CAMN == 'profile':
    set_cam(*open_state(1.0))
else:
    set_cam(CAMS[CAMN][1], CAMS[CAMN][2], CAMS[CAMN][0], CAMS[CAMN][3], CAMS[CAMN][4])

# ================================================================ render
CX_ = {'__name__': 'card_extras'}                             # walk phases (no lock step) and smooth filtering of the drawings
exec(compile(open(os.path.join(HERE, 'card_extras.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_extras.py'), 'exec'), CX_)
if os.environ.get('CARDS'):
    CX_['install']()
CP['install']()                                               # (after the hook: Garcia's profile, the glance, the seated, the beats)
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
if MODE == 'still':
    jobs = [(FRAME, os.path.join(OUT, f'santiago_{CAMN}_{LOOK_}.png'))]
else:
    SUB = CAMN if MODE == 'motion' else MODE
    os.makedirs(os.path.join(OUT, SUB), exist_ok=True)
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(0, N, int(os.environ.get('STEP', '1')))
    jobs = [(f, os.path.join(OUT, SUB, f'{f:04d}.png')) for f in FR]
print('SANTIAGO built: objects', len(bpy.data.objects), 'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), flush=True)
for f, path in jobs:
    if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):   # resumable
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t, 2), flush=True)
