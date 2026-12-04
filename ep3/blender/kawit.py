# Ep 3 Kawit, June 12, 1898 (KAWIT_SHOTS.md): Aguinaldo's house, its yard, the town on Manila Bay. Ambrosio Rianzares
# Bautista holds up the flag at the centre window of the main hall; Aguinaldo beside him; the band of San Francisco de
# Malabon in the yard; the crowd in their best clothes. No American ships in the bay.
#
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep3/blender/kawit.py -- <out_dir> [scale%] [mode]
#   (Blender 4.1, EEVEE legacy; CARDS=1 swaps the kit people for the flat cards)
#   mode (or $MODE): still (default)  one frame of $CAM -> <out_dir>/kaw_<cam>_f<frame>.png ($FRAME, or FRAME=last)
#                    move             the whole move -> <out_dir>/<cam>/0000.png ... (resumable; FORCE=1 redoes)
#   CAM   k0  the house, quiet: morning, no crowd, a dog; 35 mm locked off through a gap in a bamboo fence (optional)
#         k1  arrival: high over the palms, descending through a palm's fronds toward the centre window; 28 mm
#         k2  the declaration + K3 push (one move): low in the crowd, Bautista raises the flag on "declared", hats go
#             up, then the rig cranes up and pushes into the flag until its sun fills the frame (50 -> 85 mm)
#         k4  the reverse + K5 (one move): from inside the main hall over Bautista's shoulder, drifting right past the
#             band until the frame finds the empty bay; rack focus band -> horizon; 1.5 s on the water
#         k6  ch 15: the window again, higher and closer (50 mm), a slow crane back and up; deep focus, warmer
#   environment: FRAME, FRAMES=a,b,c, STEP=n, FORCE=1, PX=1920x1080, SAMPLES, NOMB=1, CROWD=n (crowd size)
#
# Layout (metres, +y north, z up, ground 0). The house: x 0..8 (front, the window wall, at x = 0 facing west), y -5.6..5.6;
# ground floor open on posts, the hall floor at z 2.75, windows z 3.55..4.95, eaves 5.3, ridge ~9.6 (ridge along y).
# The yard: x -24..0, y -16..16, bamboo fence, gate on the west (y -2..2). The lane comes in from the south-west to the
# gate. Manila Bay lies to the west and north-west: the shore is the line through (-55, -30) along (0.514, 0.857)
# (about 37 m west of the house); the river mouth north at about (-22, 26). The stone church to the north-east
# (facade x 30, y 26..38). Mountains across the bay, far to the W / NW. Sun: late afternoon, low from the WSW (over the bay).
# Timing: ep3/blender/kawit_edit.py (VO at 178 wpm + holds, 1 s handles). Log: ep3/blender/NOTES_kawit.md.
import bpy, bmesh, math, os, sys, random, time, zlib, json
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep3_preview', 'kawit'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE') or (argv[2] if len(argv) > 2 else 'still')
CAMN = os.environ.get('CAM', 'k2')
LOOK_ = {'k0': 'morning', 'k6': 'golden'}.get(CAMN, 'afternoon')
EP1 = os.path.join(ROOT, 'ep1', 'blender')
EP2 = os.path.join(ROOT, 'ep2', 'blender')
KIT = os.path.join(ROOT, 'tests', 'blender_church')

# ---- the kit (as balangiga.py): helpers, light, sky and compositor from the church scene, the people library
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
box, mesh_from, ico, cyl, empty, mat, lin = (CG[k] for k in ('box', 'mesh_from', 'ico', 'cyl', 'empty', 'mat', 'lin'))
person, stand = PG['person'], PG['stand']
P = PG
CP = {'__name__': 'card_poses'}
exec(compile(open(os.path.join(EP2, 'card_poses.py'), encoding='utf-8').read(), os.path.join(EP2, 'card_poses.py'), 'exec'), CP)
POSE = CP['POSE']
ED = {'__name__': 'kawit_edit'}
exec(compile(open(os.path.join(HERE, 'kawit_edit.py'), encoding='utf-8').read(), os.path.join(HERE, 'kawit_edit.py'), 'exec'), ED)
BT = ED['BEATS'].get(CAMN, {})

sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target', 'Human Armature', 'Human_Mesh'}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
FPS = 24
sc.render.fps = FPS
N = ED['SHOTS'][CAMN]
FRAME = os.environ.get('FRAME', '0')
FRAME = N - 1 if FRAME == 'last' else int(FRAME)
sc.frame_start, sc.frame_end = 0, N - 1
NK = max(N, FRAME + 1)
TQ = [math.floor(f / FPS * 12) / 12 for f in range(NK)]
KF = list(range(0, NK, 2))
rr = random.Random(1898)
F_ = lambda t: int(round(t * FPS))

# ---- palette (after the plates kw1-kw5: packed earth, golden thatch, dark weathered wood, pearly capiz, muted greens)
EARTH, EARTH_LT, EARTH_DK, GRASS, GRASS2 = '#b89a72', '#c8ab82', '#9c7f5c', '#8a9a5a', '#7a8a4c'
SAND, SAND_WET, SEA, SEA2, SEA_LT = '#d8c69c', '#b6a47c', '#6e9aa0', '#5e8c94', '#8fb3b2'
RIVER = '#6c9198'
WOOD, WOOD_DK, WOOD_LT, PLANK, PLANK_DK = '#5a4330', '#3e2e22', '#6f5540', '#7a5d43', '#5f4733'
DARK = '#2a211b'
THATCH = ['#b49a62', '#a88f58', '#c2a96f']
CAPIZ, CAPIZ_DK = '#ece2c8', '#d9cba9'
FOOT = '#8d867a'
SAWALI, BAMBOO, BAMBOO_DK, STILT = '#a88d5e', '#c2a468', '#9c8350', '#6e5438'
STONE, STONE_DK, PLASTER, TILE, TILE_DK = '#a99f8c', '#867d6d', '#cfc2a6', '#a8573f', '#7d4232'
TRUNK = ['#8a7d6a', '#776b5a']
FROND = ['#5c7740', '#6b8646', '#53703b']
BANANA = ['#6f8c42', '#7d9a48', '#5f7a3a']
TREE = ['#4f6338', '#5d703f', '#47592f', '#66783f']
MTN, MTN2, RANGE = '#8a9a8e', '#97a597', '#a9b4b2'
HULL, HULL_DK = '#5c4a38', '#3f3226'


def smoother(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def _const(ob):
    for idb in (ob, getattr(ob, 'data', None)):
        ad = getattr(idb, 'animation_data', None)
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'


class MB:
    """one mesh from many coloured boxes and polygons (several materials) - as balangiga.py"""

    def __init__(s):
        s.v, s.f, s.m, s.cols = [], [], [], []

    def ci(s, col):
        if col not in s.cols:
            s.cols.append(col)
        return s.cols.index(col)

    def poly(s, verts, faces, col):
        n = len(s.v)
        s.v += [tuple(v) for v in verts]
        c = s.ci(col)
        for f in faces:
            s.f.append(tuple(i + n for i in f))
            s.m.append(c)

    def box(s, x0, y0, z0, x1, y1, z1, col):
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        s.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)

    def obox(s, c, half, yaw, col, rx=0.0):
        R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(rx), 3, 'X')
        vs = [Vector(c) + R_ @ Vector((x * half[0], y * half[1], z * half[2])) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
        s.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)

    def cyl(s, p0, p1, r0, r1, col, n=6, caps=True):
        p0, p1 = Vector(p0), Vector(p1)
        if (p1 - p0).length < 1e-6:
            return
        rot = (p1 - p0).to_track_quat('Z', 'Y').to_matrix()
        vs = [p0 + rot @ Vector((r0 * math.cos(2 * math.pi * k / n), r0 * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        vs += [p1 + rot @ Vector((r1 * math.cos(2 * math.pi * k / n), r1 * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        fs = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        if caps:
            fs += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        s.poly(vs, fs, col)

    def build(s, name, smooth=False):
        if not s.f:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        me.validate()
        for c in s.cols:
            me.materials.append(mat(c) if isinstance(c, str) else c)
        for p, mi in zip(me.polygons, s.m):
            p.material_index = mi
            p.use_smooth = smooth
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        return ob


class Lumps:
    def __init__(s):
        s.bm = bmesh.new()
        s.n = 0

    def add(s, loc, r, sq=(1, 1, 1), seed=0, sub=1, jit=0.15):
        r_ = random.Random(seed)
        for v in bmesh.ops.create_icosphere(s.bm, subdivisions=sub, radius=r)['verts']:
            v.co = Vector((loc[0] + v.co.x * sq[0] * (1 + r_.uniform(-jit, jit)), loc[1] + v.co.y * sq[1] * (1 + r_.uniform(-jit, jit)),
                           loc[2] + v.co.z * sq[2] * (1 + r_.uniform(-jit, jit))))
        s.n += 1

    def build(s, name, col):
        return CG['obj_from_bm'](name, s.bm, col) if s.n else s.bm.free()


def thatch(mb, a0, a1, b0, b1, ze, zr, over=0.45, layers=4, cols=THATCH, seed=0, ridge='x', strip=0.22, rag=0.1,
           core=DARK, cap=True, lift=0.05):
    """a gable roof in overlapping layers of thatch strips with ragged lower edges (copied from ep2 ph_town.py).
    a = along the ridge, b = across it"""
    r_ = random.Random(seed)
    Pp = (lambda a, b, z: (a, b, z)) if ridge == 'x' else (lambda a, b, z: (b, a, z))
    bm_, half = (b0 + b1) / 2, (b1 - b0) / 2
    tmax = 1 + over / half
    n = max(2, int((a1 - a0 + 2 * over) / strip))
    wa = (a1 - a0 + 2 * over) / n
    for side in (-1, 1):
        for L in range(layers):
            t0 = max(0.0, tmax * L / layers - 0.08)
            lf = lift + 0.045 * (layers - 1 - L)
            for k in range(n):
                aa = a0 - over + k * wa
                t1 = tmax * (L + 1) / layers + r_.uniform(0, rag)
                t1b = t1 + r_.uniform(-rag, rag) * 0.6
                l2 = lf + r_.uniform(0, 0.03)
                q = [Pp(aa, bm_ + side * half * t0, zr - (zr - ze) * t0 + l2), Pp(aa + wa, bm_ + side * half * t0, zr - (zr - ze) * t0 + l2),
                     Pp(aa + wa, bm_ + side * half * t1b, zr - (zr - ze) * t1b + l2 - 0.02), Pp(aa, bm_ + side * half * t1, zr - (zr - ze) * t1 + l2 - 0.02)]
                mb.poly(q, [(0, 1, 2, 3)] if (side > 0) == (ridge == 'x') else [(3, 2, 1, 0)], cols[min(len(cols) - 1, int(r_.random() ** 1.6 * len(cols)))])
    if core:
        mb.poly([Pp(a0, b0, ze), Pp(a0, b1, ze), Pp(a0, bm_, zr), Pp(a1, b0, ze), Pp(a1, b1, ze), Pp(a1, bm_, zr)],
                [(0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 2), (3, 5, 4)], core)
    if cap:
        mb.cyl(Pp(a0 - over * 0.9, bm_, zr + lift + 0.1), Pp(a1 + over * 0.9, bm_, zr + lift + 0.1), 0.13, 0.13, cols[0], n=6)


# ================================================================ ground, shore, sea, river, mountains
SH_P, SH_D = Vector((-55.0, -30.0)), Vector((0.514, 0.857))        # the shore line; water on the side of SH_N
SH_N = Vector((-SH_D.y, SH_D.x))                                   # (-0.857, 0.514): toward the bay


def sea_d(x, y):
    """signed distance into the bay from the shore line (+ = water)"""
    return (Vector((x, y)) - SH_P).dot(SH_N)


def shore_pt(t, off=0.0):
    p = SH_P + SH_D * t + SH_N * off
    return (p.x, p.y)


G = 1600.0
GROUND = MB()
land = [shore_pt(-G), shore_pt(G)]
far = [tuple(Vector(shore_pt(G)) - SH_N * 2 * G), tuple(Vector(shore_pt(-G)) - SH_N * 2 * G)]
GROUND.poly([(x, y, -0.02) for x, y in land + far], [(0, 3, 2, 1)], GRASS)
# the beach: a sand strip sloping into the water
for k, (o0, o1, z0, z1, col) in enumerate(((-7.0, 0.0, 0.0, -0.25, SAND), (0.0, 6.0, -0.25, -0.75, SAND_WET))):
    a, b = shore_pt(-G, o0), shore_pt(G, o0)
    c, d = shore_pt(G, o1), shore_pt(-G, o1)
    GROUND.poly([(*a, z0 + 0.005), (*b, z0 + 0.005), (*c, z1), (*d, z1)], [(3, 2, 1, 0)], col)
# the yard (packed earth) and the lane from the south-west to the gate, and a lane along the south fence (K0)
YX0, YX1, YY0, YY1 = -24.0, 9.5, -16.0, 16.0
GROUND.poly([(YX0, YY0, 0.0), (YX1, YY0, 0.0), (YX1, YY1, 0.0), (YX0, YY1, 0.0)], [(0, 1, 2, 3)], EARTH)
LANE = [(-70.0, -64.0), (-44.0, -34.0), (-31.0, -12.0), (-27.0, -1.0), (YX0, 0.0)]
LANE_S = [(-31.0, -22.5), (-10.0, -22.6), (12.0, -22.3), (40.0, -21.0)]


def strip(mb, pts, w, col, z=0.006):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = Vector((x1 - x0, y1 - y0)).normalized()
        n_ = Vector((-d.y, d.x)) * w / 2
        mb.poly([(x0 - n_.x, y0 - n_.y, z), (x1 - n_.x, y1 - n_.y, z), (x1 + n_.x, y1 + n_.y, z), (x0 + n_.x, y0 + n_.y, z)], [(0, 1, 2, 3)], col)


strip(GROUND, LANE, 3.4, EARTH_LT)
strip(GROUND, LANE_S, 3.0, EARTH_LT)
strip(GROUND, [(-31.0, -12.0), (-31.0, -22.5)], 3.0, EARTH_LT)
ground_ob = GROUND.build('ground')
patch = MB()
for k in range(70):                                            # packed-earth patches and worn spots in the yard
    x, y = rr.uniform(YX0 + 1, -1), rr.uniform(YY0 + 1, YY1 - 1)
    r = rr.uniform(0.8, 2.8)
    a0 = rr.uniform(0, 6.28)
    patch.poly([(x + math.cos(a0 + 6.283 * i / 7) * r * rr.uniform(0.6, 1.2), y + math.sin(a0 + 6.283 * i / 7) * r * rr.uniform(0.5, 1.0), 0.004)
                for i in range(7)], [tuple(range(7))], rr.choice((EARTH_DK, EARTH_LT, '#b29470')))
for k in range(260):                                           # grass tufts round the yard and the town
    x, y = rr.uniform(-90, 60), rr.uniform(-90, 80)
    if YX0 - 0.5 < x < YX1 + 0.5 and YY0 - 0.5 < y < YY1 + 0.5 or sea_d(x, y) > -8:
        continue
    r = rr.uniform(0.7, 2.4)
    a = rr.uniform(0, 6.28)
    patch.poly([(x + math.cos(a + 6.283 * i / 6) * r, y + math.sin(a + 6.283 * i / 6) * r * 0.6, 0.008) for i in range(6)], [tuple(range(6))], GRASS2)
patch.build('ground_patches')
# the river (north of the house) to its mouth on the bay
RIV = [(70.0, 82.0), (40.0, 62.0), (14.0, 50.0), (-4.0, 38.0), (-16.0, 30.0), (-24.0, 25.0), (-34.0, 22.0)]
rv = MB()
for i, ((x0, y0), (x1, y1)) in enumerate(zip(RIV, RIV[1:])):
    w0, w1 = 7 + i * 1.4, 7 + (i + 1) * 1.4
    d = Vector((x1 - x0, y1 - y0)).normalized()
    n0, n1 = Vector((-d.y, d.x)) * w0 / 2, Vector((-d.y, d.x)) * w1 / 2
    rv.poly([(x0 - n0.x, y0 - n0.y, -0.3), (x1 - n1.x, y1 - n1.y, -0.3), (x1 + n1.x, y1 + n1.y, -0.3), (x0 + n0.x, y0 + n0.y, -0.3)], [(0, 1, 2, 3)], RIVER)
    rv.poly([(x0 - n0.x * 1.35, y0 - n0.y * 1.35, -0.01), (x1 - n1.x * 1.35, y1 - n1.y * 1.35, -0.01), (x1 + n1.x * 1.35, y1 + n1.y * 1.35, -0.01),
             (x0 + n0.x * 1.35, y0 + n0.y * 1.35, -0.01)], [(0, 1, 2, 3)], SAND_WET)
rv.build('river')
sea = MB()
q = [shore_pt(-G, -2.0), shore_pt(G, -2.0), tuple(Vector(shore_pt(G)) + SH_N * 30000), tuple(Vector(shore_pt(-G)) + SH_N * 30000)]
sea.poly([(x, y, -0.35) for x, y in q], [(0, 1, 2, 3)], SEA)
for k in range(70):                                            # bands of darker and lighter water parallel to the shore
    o = 8 + k * rr.uniform(10, 45) * (1 + k / 20)
    w = rr.uniform(2, 9) * (1 + k / 25)
    a, b = shore_pt(-3000, o), shore_pt(3000, o)
    c, d = shore_pt(3000, o + w), shore_pt(-3000, o + w)
    sea.poly([(*a, -0.34), (*b, -0.34), (*c, -0.34), (*d, -0.34)], [(0, 1, 2, 3)], SEA2 if k % 3 else SEA_LT)
for k in range(30):                                            # surf lines along the shore
    t0 = rr.uniform(-160, 200)
    o = 4.5 + (k % 3) * 1.8
    a, b = shore_pt(t0, o), shore_pt(t0 + rr.uniform(8, 30), o)
    c, d = shore_pt(t0 + rr.uniform(8, 30), o + 0.45), shore_pt(t0, o + 0.45)
    sea.poly([(*a, -0.33), (*b, -0.33), (*c, -0.33), (*d, -0.33)], [(0, 1, 2, 3)], '#e6e2d2')
sea.build('sea')
# mountains across the bay (W / NW, hand sculpted lumps far off in the haze) and low hills inland to the east
mt = [Lumps(), Lumps()]
for k in range(10):
    a = math.radians(rr.uniform(150, 235))                     # bearings across the bay (W to NW)
    d = rr.uniform(14000, 32000)
    mt[k % 2].add((math.cos(a) * d, -math.sin(a - math.pi) * d * 0.0 + math.sin(a) * d, -150), 1.0,
                  (rr.uniform(2500, 5200), rr.uniform(1800, 3200), rr.uniform(500, 1250)), seed=40 + k, sub=2, jit=0.25)
mt[0].build('mountains_a', MTN)
mt[1].build('mountains_b', RANGE)
hl = Lumps()
for k in range(8):
    a = math.radians(rr.uniform(-60, 60))
    d = rr.uniform(2500, 6000)
    hl.add((math.cos(a) * d, math.sin(a) * d, -40), 1.0, (rr.uniform(500, 1100), rr.uniform(400, 800), rr.uniform(80, 200)), seed=70 + k, sub=2)
hl.build('hills_east', MTN2)

# ================================================================ the house (kw1 / kw5): wood and thatch, capiz windows, no balcony
H = MB()
HX0, HX1, HY0, HY1 = 0.0, 8.0, -5.6, 5.6
FL = 2.75                                                       # the hall floor
ZS, ZH, ZE = 3.55, 4.95, 5.3                                    # sill, window head, eaves
OPEN = (-1.7, 1.7)                                              # the centre window bay (two bays), panels slid aside
# posts on stone footings, the ground floor open; a few sawali screens at the back corners (storage)
for x in (0.25, 2.75, 5.25, 7.75):
    for y in (-5.35, -2.7, 0.0, 2.7, 5.35):
        H.box(x - 0.3, y - 0.3, 0.0, x + 0.3, y + 0.3, 0.34, FOOT)
        H.box(x - 0.12, y - 0.12, 0.34, x + 0.12, y + 0.12, FL - 0.3, WOOD_DK)
H.box(5.3, 2.75, 0.0, 7.8, 2.8, FL - 0.3, SAWALI)
H.box(7.75, 2.75, 0.0, 7.8, 5.4, FL - 0.3, SAWALI)
# the floor structure and the hall floor (planks)
H.box(HX0 - 0.15, HY0 - 0.15, FL - 0.3, HX1 + 0.15, HY1 + 0.15, FL - 0.06, WOOD_DK)
for k in range(28):
    y0 = HY0 + k * (HY1 - HY0) / 28
    H.box(HX0 + 0.1, y0 + 0.01, FL - 0.06, HX1 - 0.1, y0 + (HY1 - HY0) / 28 - 0.01, FL, PLANK if k % 3 else PLANK_DK)
# the stair (front, south end) up under the house to a hatch in the floor
for k in range(12):
    t = (k + 0.5) / 12
    H.box(0.9 + 3.3 * t - 0.15, -4.9, FL * t - 0.04, 0.9 + 3.3 * t + 0.15, -4.0, FL * t, PLANK)
for y in (-4.92, -3.98):
    H.poly([(0.75, y, 0.0), (0.95, y, 0.0), (4.35, y, FL), (4.15, y, FL)], [(0, 1, 2, 3), (3, 2, 1, 0)], WOOD_DK)
H.cyl((0.9, -4.95, 0.0), (0.9, -4.95, 1.0), 0.05, 0.05, WOOD_DK)
# the walls: plank bands below the sill and above the head, studs, the capiz windows round three sides
def wall_x(x, y0, y1, inward, holes):
    """a wall in the plane x, from y0 to y1, plank bands, capiz bays except where holes (y ranges) are open"""
    t = 0.09 * inward
    H.box(x, y0, FL, x + t, y1, ZS, WOOD)                       # below the sill
    H.box(x, y0, ZH, x + t, y1, ZE, WOOD)                       # the head band
    for k in range(5):                                          # board lines on the lower band
        z = FL + 0.16 * (k + 1)
        H.box(x - 0.01 * inward, y0, z, x + 0.005 * inward, y1, z + 0.025, WOOD_DK)
    H.box(x - 0.04 * inward, y0 - 0.05, ZS - 0.06, x + t + 0.05 * inward, y1 + 0.05, ZS, WOOD_LT)   # the sill
    H.box(x - 0.05 * inward, y0 - 0.05, ZH, x + t + 0.03 * inward, y1 + 0.05, ZH + 0.08, WOOD_DK)  # the head
    return t


def capiz_panel(x, y0, y1, z0, z1, off, cols=5, rows=7):
    """one sliding capiz panel in the plane x + off: a wood frame, a grid of pearly shell squares"""
    H.box(x + off - 0.02, y0, z0, x + off + 0.02, y1, z1, CAPIZ if (int((y0 + 9) * 3) % 4) else CAPIZ_DK)
    for i in range(cols + 1):
        y = y0 + (y1 - y0) * i / cols
        wd = 0.035 if i in (0, cols) else 0.014
        H.box(x + off - 0.035, y - wd, z0, x + off + 0.035, y + wd, z1, WOOD_DK)
    for j in range(rows + 1):
        z = z0 + (z1 - z0) * j / rows
        wd = 0.035 if j in (0, rows) else 0.014
        H.box(x + off - 0.035, y0, z - wd, x + off + 0.035, y1, z + wd, WOOD_DK)


# front (x = 0): bays 2.1 m wide either side of the open centre; each closed bay = two panels; the centre's four
# panels slid aside over the neighbouring bays (a second track, a little proud of the wall)
wall_x(HX0, HY0, HY1, 1, [OPEN])
FRONT_BAYS = [(HY0, -3.5), (-3.5, OPEN[0]), (OPEN[1], 3.5), (3.5, HY1)]
for (a, b) in FRONT_BAYS:
    m_ = (a + b) / 2
    capiz_panel(HX0, a, m_, ZS, ZH, 0.05)
    capiz_panel(HX0, m_, b, ZS, ZH, 0.02)
for (a, b) in ((OPEN[0] - 1.4, OPEN[0] - 0.7), (OPEN[0] - 0.75, OPEN[0] - 0.05), (OPEN[1] + 0.05, OPEN[1] + 0.75), (OPEN[1] + 0.7, OPEN[1] + 1.4)):
    capiz_panel(HX0, a, b, ZS, ZH, -0.06)                        # the slid-aside panels, outer track
for y in (HY0, -3.5, OPEN[0], OPEN[1], 3.5, HY1):               # posts between the bays
    H.box(HX0 - 0.07, y - 0.08, FL - 0.3, HX0 + 0.1, y + 0.08, ZE, WOOD_DK)
# back wall (x = 8, inward -1), sides (y = +-5.6): plank lower bands, capiz upper bays all closed
wall_x(HX1, HY0, HY1, -1, [])
for k in range(4):
    a = HY0 + k * 2.8
    capiz_panel(HX1, a, a + 1.4, ZS, ZH, 0.0)
    capiz_panel(HX1, a + 1.4, a + 2.8, ZS, ZH, -0.03)
for ys, inward in ((HY0, 1), (HY1, -1)):
    t = 0.09 * inward
    H.box(HX0, ys, FL, HX1, ys + t, ZS, WOOD)
    H.box(HX0, ys, ZH, HX1, ys + t, ZE, WOOD)
    H.box(HX0, ys - 0.05 * inward, ZS - 0.06, HX1, ys + t + 0.04 * inward, ZS, WOOD_LT)
    for k in range(4):
        a = HX0 + k * 2.0
        H.box(a, ys - 0.02 * inward, ZS, a + 2.0, ys + 0.02 * inward, ZH, CAPIZ)
        for i in range(6):
            H.box(a + 2.0 * i / 5 - 0.016, ys - 0.04 * inward, ZS, a + 2.0 * i / 5 + 0.016, ys + 0.04 * inward, ZH, WOOD_DK)
        for j in range(8):
            z = ZS + (ZH - ZS) * j / 7
            H.box(a, ys - 0.04 * inward, z - 0.014, a + 2.0, ys + 0.04 * inward, z + 0.014, WOOD_DK)
    for x in (HX0, 2.0, 4.0, 6.0, HX1):
        H.box(x - 0.08, ys - 0.07 * inward, FL - 0.3, x + 0.08, ys + 0.1 * inward, ZE, WOOD_DK)
# the wall plate and tie beams (seen from inside, K4)
H.box(HX0 - 0.1, HY0 - 0.1, ZE, HX1 + 0.1, HY1 + 0.1, ZE + 0.18, WOOD_DK)
for y in (-4.2, -1.4, 1.4, 4.2):
    H.box(HX0, y - 0.09, ZE + 0.05, HX1, y + 0.09, ZE + 0.25, WOOD_DK)
# the steep nipa roof, the ridge along y; thatched gable ends
ZR = 9.6
thatch(H, HY0, HY1, HX0, HX1, ZE + 0.55, ZR, over=0.85, layers=5, seed=11, ridge='y', strip=0.2, rag=0.14)   # (eaves just above the window heads)
for ys, s_ in ((HY0 - 1.0, -1), (HY1 + 1.0, 1)):               # the gable triangles: thatch skirts sloping in
    for L in range(5):
        t0, t1 = L / 5, (L + 1) / 5
        z0, z1 = ZE + 0.1 + (ZR - ZE) * t0, ZE + 0.1 + (ZR - ZE) * t1
        hw0, hw1 = (HX1 - HX0) / 2 * (1 - t0) + 0.9, (HX1 - HX0) / 2 * (1 - t1) + 0.9
        xm = (HX0 + HX1) / 2
        y_ = ys - s_ * 0.55 * t0
        y1_ = ys - s_ * 0.55 * t1
        H.poly([(xm - hw0, y_, z0 - 0.25), (xm + hw0, y_, z0 - 0.25), (xm + hw1, y1_, z1), (xm - hw1, y1_, z1)],
               [(0, 1, 2, 3), (3, 2, 1, 0)], THATCH[(L + 1) % 3])
house_ob = H.build('house')
# the hall interior (K4): the room is dim, the window frames the bright yard
IN = MB()
IN.box(HX1 - 0.1, HY0, FL, HX1 - 0.05, HY1, ZE, WOOD_DK)        # (inner faces, darker)
IN.box(4.2, 2.0, FL, 4.25, HY1, ZE, WOOD)                       # a partition with a doorway toward the back rooms
IN.box(4.2, HY0, FL, 4.25, -2.0, ZE, WOOD)
IN.box(4.2, -2.0, FL + 2.1, 4.25, 2.0, ZE, WOOD)
IN.box(4.25, -2.0, FL, 6.0, 2.0, FL + 0.01, PLANK_DK)
# the table with the papers (the Act), chairs round it and two by the window (kw3)
TX, TY = 2.6, 2.6


def table(x, y, L=1.9, W=0.95):
    IN.box(x - L / 2, y - W / 2, FL + 0.74, x + L / 2, y + W / 2, FL + 0.79, WOOD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            IN.box(x + sx * (L / 2 - 0.08) - 0.04, y + sy * (W / 2 - 0.08) - 0.04, FL, x + sx * (L / 2 - 0.08) + 0.04, y + sy * (W / 2 - 0.08) + 0.04, FL + 0.74, WOOD_DK)


def chair(x, y, yaw):
    R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    T = lambda a, b, c: tuple(Vector((x, y, FL)) + R_ @ Vector((a, b, c)))
    IN.obox(T(0, 0, 0.45), (0.22, 0.22, 0.025), yaw, WOOD)
    for a in (-0.18, 0.18):
        for b in (-0.18, 0.18):
            IN.obox(T(a, b, 0.22), (0.02, 0.02, 0.22), yaw, WOOD_DK)
    IN.obox(T(0, 0.2, 0.75), (0.21, 0.02, 0.3), yaw, WOOD)


table(TX, TY)
for (dx, dy, yw) in ((-0.55, -0.7, 0), (0.55, -0.7, 0), (-0.55, 0.7, 180), (0.55, 0.7, 180), (1.25, 0, 90)):
    chair(TX + dx, TY + dy, yw)
chair(0.8, -3.2, -70)
chair(0.9, 3.6, -110)
table(1.0, -2.6, 1.1, 0.6)
PAPER = MB()
for k, (dx, dy, a) in enumerate(((-0.4, 0.05, 8), (0.1, -0.1, -5), (0.45, 0.15, 14), (-0.05, 0.22, -20), (0.3, -0.25, 3))):
    R_ = Matrix.Rotation(math.radians(a), 3, 'Z')
    c_ = Vector((TX + dx, TY + dy, FL + 0.795 + 0.002 * k))
    PAPER.poly([tuple(c_ + R_ @ Vector((sx * 0.105, sy * 0.15, 0))) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], '#eee6d2')
PAPER.build('papers')
IN.build('hall')

# ================================================================ the yard: bamboo fence, gate, plants; the town: nipa houses, church
FN = MB()


def fence(p0, p1, h=1.45, gap=None, step=0.13, seed=0):
    r_ = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    d = (p1 - p0) / L
    for k in range(int(L / step)):
        s = k * step + r_.uniform(-0.02, 0.02)
        if gap and gap[0] < s < gap[1]:
            continue
        p = p0 + d * s
        hh = h * r_.uniform(0.9, 1.06)
        FN.cyl((p.x, p.y, -0.05), (p.x + r_.uniform(-0.03, 0.03), p.y + r_.uniform(-0.03, 0.03), hh), 0.045, 0.04,
               BAMBOO if r_.random() > 0.25 else BAMBOO_DK, n=5)
    for z in (0.45, 1.05):                                      # the rails
        segs = [(0.0, L)] if not gap else [(0.0, gap[0]), (gap[1], L)]
        for a, b in segs:
            pa, pb = p0 + d * a, p0 + d * b
            FN.cyl((pa.x, pa.y, z), (pb.x, pb.y, z), 0.035, 0.035, BAMBOO_DK, n=4)


fence((YX0, YY0), (YX0, YY1), gap=(14.0, 18.0), seed=1)        # west, the gate at y -2..2
fence((YX0, YY1), (YX1, YY1), seed=2)
fence((YX0, YY0), (YX1, YY0), gap=(14.0, 15.3), seed=3)      # (K0 looks through this gap)
fence((YX1, YY0), (YX1, YY1), seed=4)
for s_ in (-1, 1):                                              # gate posts
    FN.cyl((YX0, s_ * 2.0, -0.05), (YX0, s_ * 2.0, 1.9), 0.09, 0.08, WOOD_DK)
# K0: the lane's own fence along the south lane, right in front of the K0 camera, with a gap to look through
K0_CAM = Vector((-10.5, -17.45, 1.5))
fence((-30.0, -21.0), (-14.0, -21.0), h=1.4, step=0.12, seed=5)   # (the lane's fence)
FN.build('fences')

PALMS, PF = MB(), [MB(), MB(), MB()]
PALM_TOPS = []


def palm(x, y, h, seed, L=3.8, n=13, lean=None):
    if in_k5_wedge(x, y, 6.0) and seed != 77:
        return None
    r_ = random.Random(seed)
    a = r_.uniform(0, 6.283)
    lean = r_.uniform(0.05, 0.18) if lean is None else lean
    dv = Vector((math.cos(a), math.sin(a), 0))
    P_ = lambda s: Vector((x, y, -0.1 + h * s)) + dv * (lean * h * s ** 1.7)
    for k in range(7):
        PALMS.cyl(P_(k / 7), P_((k + 1) / 7), 0.2 - 0.06 * k / 7, 0.2 - 0.06 * (k + 1) / 7, TRUNK[k % 2], n=6, caps=False)
    top = P_(1.0)
    PALM_TOPS.append(top.copy())
    for k in range(n):
        ang = 6.283 * k / n + r_.uniform(-0.25, 0.25)
        up = r_.uniform(-0.45, 0.6)
        ca, sa = math.cos(ang), math.sin(ang)
        Lk = L * r_.uniform(0.8, 1.1)
        S_ = PF[2] if r_.random() < 0.07 else PF[k % 2]
        if S_ is PF[2]:
            up = -1.2
        vs, fs = [], []
        seg = 7
        for i in range(seg + 1):
            s = i / seg
            px, pz = Lk * s, Lk * (up * s - 0.72 * s * s)
            w = (0.48 * math.sin(math.pi * min(1, s * 1.08)) + 0.03) * (1.0 if i % 2 else 0.7)
            for dy, dz in ((-w, -0.35 * w), (0.0, 0.06), (w, -0.35 * w)):
                vs.append((top.x + px * ca - dy * sa, top.y + px * sa + dy * ca, top.z + pz + dz))
        for i in range(seg):
            b = i * 3
            fs += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]
        S_.poly(vs, fs, FROND[k % 3] if S_ is not PF[2] else '#8a7448')
    return top


BST, BLF = MB(), MB()


def banana(x, y, h, seed):
    if in_k5_wedge(x, y, 6.0):
        return
    rb = random.Random(seed)
    top = Vector((x + rb.uniform(-0.1, 0.1), y + rb.uniform(-0.1, 0.1), h * 0.58))
    BST.cyl((x, y, -0.05), top, 0.13, 0.09, '#7d8a52', n=6)
    for k in range(rb.randint(6, 9)):
        a = 6.283 * k / 7 + rb.uniform(-0.3, 0.3)
        L = h * rb.uniform(0.55, 0.8)
        up, droop = rb.uniform(0.5, 1.4), rb.uniform(0.7, 1.4)
        ca, sa = math.cos(a), math.sin(a)
        base = top + Vector((0, 0, rb.uniform(-0.2, 0.15)))
        vs, fs = [], []
        seg = 7
        torn = rb.random() < 0.5
        for i in range(seg + 1):
            s = i / seg
            px, pz = L * (0.25 + 0.75 * s), L * (0.25 * up + up * 0.75 * s - droop * s * s)
            w = 0.36 * math.sin(math.pi * min(1.0, 0.12 + s * 0.95)) ** 0.6 * (h / 3.0)
            for dy, dz in ((-w, -0.25 * w), (0.0, 0.04), (w, -0.25 * w)):
                vs.append((base.x + px * ca - dy * sa, base.y + px * sa + dy * ca, base.z + pz + dz))
        for i in range(seg):
            b = i * 3
            fs.append((b, b + 3, b + 4, b + 1))
            if not (torn and i % 2 and i > 2):
                fs.append((b + 1, b + 4, b + 5, b + 2))
        BLF.poly(vs, fs, BANANA[k % 3])


canopy = [Lumps() for _ in TREE]
TRK = MB()


def tree(x, y, h, s, seed):
    if in_k5_wedge(x, y, 6.0):
        return
    r_ = random.Random(seed)
    TRK.cyl((x, y, -0.1), (x, y, h * 0.45), 0.2 * s, 0.13 * s, WOOD_DK, n=5)
    for j in range(r_.randint(3, 5)):
        canopy[(seed + j) % len(canopy)].add((x + r_.uniform(-1, 1) * s, y + r_.uniform(-1, 1) * s, h * r_.uniform(0.55, 0.8)),
                                             1.0, (2.0 * s * r_.uniform(0.8, 1.2), 2.0 * s * r_.uniform(0.8, 1.2), 1.6 * s), seed=seed * 7 + j, sub=1, jit=0.2)


HUT = MB()
HUTS = []


def nipa_hut(x, y, yaw, w=4.2, d=4.6, fl=1.9, seed=0):
    """a small nipa house on stilts (balangiga.py's): bamboo floor, sawali walls, a thatched hip roof"""
    r_ = random.Random(seed)
    HUTS.append((x, y, yaw))
    Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    T = lambda px, py, pz: tuple(Vector((x, y, 0)) + Rm @ Vector((px, py, pz)))
    for i in range(4):
        for j in range(4):
            px, py = -w / 2 + w * i / 3, -d / 2 + d * j / 3
            HUT.cyl(T(px, py, 0.0), T(px, py, fl + 2.2), 0.09, 0.08, STILT, n=5)
    fv = [T(-w / 2 - 0.1, -d / 2 - 0.1, fl), T(w / 2 + 0.1, -d / 2 - 0.1, fl), T(w / 2 + 0.1, d / 2 + 0.1, fl), T(-w / 2 - 0.1, d / 2 + 0.1, fl)]
    HUT.poly(fv + [(v[0], v[1], v[2] + 0.12) for v in fv], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], BAMBOO)
    ww = 2.1
    for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        p0, p1 = (a[0] * w / 2, a[1] * d / 2), (b[0] * w / 2, b[1] * d / 2)
        vs = [T(p0[0], p0[1], fl + 0.12), T(p1[0], p1[1], fl + 0.12), T(p1[0], p1[1], fl + 0.12 + ww), T(p0[0], p0[1], fl + 0.12 + ww)]
        HUT.poly(vs, [(0, 1, 2, 3), (3, 2, 1, 0)], SAWALI)
        for t in (0.33, 0.66):
            HUT.cyl(T(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, fl + 0.12),
                    T(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, fl + 0.12 + ww), 0.045, 0.045, BAMBOO, n=4)
    HUT.poly([T(-0.5, -d / 2 - 0.02, fl + 0.15), T(0.4, -d / 2 - 0.02, fl + 0.15), T(0.4, -d / 2 - 0.02, fl + 1.9), T(-0.5, -d / 2 - 0.02, fl + 1.9)], [(0, 1, 2, 3)], '#2f2720')
    HUT.poly([T(1.0, -d / 2 - 0.02, fl + 0.9), T(1.7, -d / 2 - 0.02, fl + 0.9), T(1.7, -d / 2 - 0.02, fl + 1.6), T(1.0, -d / 2 - 0.02, fl + 1.6)], [(0, 1, 2, 3)], '#2f2720')
    for s_ in (-0.3, 0.3):
        HUT.cyl(T(s_ - 0.05, -d / 2 - 1.3, 0.0), T(s_ - 0.05, -d / 2 - 0.1, fl + 0.1), 0.04, 0.04, BAMBOO, n=4)
    for k in range(6):
        t = (k + 0.5) / 6
        HUT.cyl(T(-0.35, -d / 2 - 1.3 + 1.2 * t, fl * t), T(0.25, -d / 2 - 1.3 + 1.2 * t, fl * t), 0.03, 0.03, BAMBOO, n=4)
    ze, zr = fl + 0.12 + ww, fl + 0.12 + ww + 2.4
    for layer in range(2):
        t0 = layer / 2.6
        oh = 0.9 * (1 - t0) + 0.15
        z0_ = ze - 0.3 + (zr - ze) * t0
        z1_ = ze + (zr - ze) * min(1.0, t0 + 0.42)
        sh = 1 - min(1.0, t0 + 0.42)
        a_, b_ = w / 2 + oh, d / 2 + oh
        c_, e_ = (w / 2 + 0.15) * sh + 0.05, (d / 2 + 0.15) * sh + 0.4 * (1 - sh)
        base = [T(-a_, -b_, z0_), T(a_, -b_, z0_), T(a_, b_, z0_), T(-a_, b_, z0_)]
        topr = [T(-c_, -e_, z1_), T(c_, -e_, z1_), T(c_, e_, z1_), T(-c_, e_, z1_)]
        HUT.poly(base + topr, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], THATCH[(layer + seed) % 3])
        if layer == 0:
            for i in range(28):
                s = i / 28
                for (p0, p1) in ((base[0], base[1]), (base[1], base[2]), (base[2], base[3]), (base[3], base[0])):
                    p = Vector(p0).lerp(Vector(p1), s + r_.uniform(0, 0.02))
                    q_ = Vector(p0).lerp(Vector(p1), s + 1 / 28)
                    HUT.poly([tuple(p), tuple(q_), tuple((p + q_) / 2 + Vector((0, 0, -r_.uniform(0.15, 0.4))))], [(0, 1, 2), (2, 1, 0)], THATCH[(i + seed) % 3])


# K5's sightline: from the window (K4's end camera) out over the band to the open bay, WNW. Nothing tall stands in it
K5_EYE = Vector((0.75, 1.0))


def in_k5_wedge(x, y, r=9.0):
    v = Vector((x, y)) - K5_EYE
    if v.length < r:
        return False
    a = math.degrees(math.atan2(v.y, -v.x))
    return -26.0 < a < 46.0


# the neighbours' houses round the yard and along the lane; the town spreads north-east to the church
HOUSE_AT = [(-34, -6, 80), (-36, 9, 100), (-30, 20, 140), (-14, 22, 180), (2, 23, 190), (16, 18, 230), (18, 4, 270), (19, -10, 280),
            (14, -28, 350), (-2, -29, 0), (-18, -30, 10), (-40, -24, 60), (-50, -42, 50), (-24, -44, 20), (2, -44, 0),
            (26, -26, 300), (32, 10, 260), (30, -6, 270), (40, 22, 230), (8, 36, 200), (22, 46, 220), (44, 2, 270),
            (48, -18, 280), (36, -40, 330), (-8, -58, 10), (-36, -60, 30), (56, 18, 250), (52, 40, 220)]
for k, (x, y, yw) in enumerate(HOUSE_AT):
    if in_k5_wedge(x, y, 6.0):
        continue
    nipa_hut(x, y, yw, w=rr.uniform(3.8, 5.0), d=rr.uniform(4.2, 5.4), fl=rr.uniform(1.7, 2.1), seed=k)
HUT.build('nipa_houses')
# the stone church to the north-east, its tower at the facade's north corner (a little way off, kw4)
CH = MB()
CX0, CX1, CY0, CY1 = 30.0, 54.0, 27.0, 38.0
CH.box(CX0, CY0, 0.0, CX1, CY1, 9.0, STONE)
CH.box(CX0 - 0.6, CY0 + 3.5, 0.0, CX0, CY1 - 3.5, 12.5, STONE)   # the facade front, with a pediment
CH.poly([(CX0 - 0.62, CY0 + 3.5, 12.5), (CX0 - 0.62, CY1 - 3.5, 12.5), (CX0 - 0.62, (CY0 + CY1) / 2, 14.6)], [(0, 1, 2), (2, 1, 0)], STONE)
CH.box(CX0 - 0.7, (CY0 + CY1) / 2 - 1.3, 0.0, CX0 - 0.6, (CY0 + CY1) / 2 + 1.3, 4.8, '#3a2e26')   # the door
for k in range(4):
    CH.box(CX0 + 3 + k * 5, CY0 - 0.05, 4.5, CX0 + 4.2 + k * 5, CY0, 7.2, '#3a2e26')
for side in (-1, 1):                                           # the nave roof, red tile
    ym = (CY0 + CY1) / 2
    ya = CY0 - 0.6 if side < 0 else CY1 + 0.6
    CH.poly([(CX0, ya, 8.8), (CX1 + 0.6, ya, 8.8), (CX1 + 0.6, ym, 12.6), (CX0, ym, 12.6)], [(0, 1, 2, 3), (3, 2, 1, 0)], TILE)
TWX0, TWY0 = CX0 - 0.6, CY1 - 0.5
for (z0, z1, inset) in ((0.0, 12.0, 0.0), (12.0, 16.5, 0.35), (16.5, 18.8, 0.7)):
    CH.box(TWX0 - inset * 0 + inset, TWY0 + inset, z0, TWX0 + 5.6 - inset, TWY0 + 5.6 - inset, z1, STONE if z0 < 16 else STONE_DK)
for (a, b) in ((0, 1), (1, 0)):                                 # the belfry openings
    for s_ in range(2):
        if a:
            CH.box(TWX0 + 1.1 + s_ * 2.2, TWY0 + 0.3, 13.0, TWX0 + 2.3 + s_ * 2.2, TWY0 + 0.32, 15.6, '#2e2620')
        else:
            CH.box(TWX0 + 0.3, TWY0 + 1.1 + s_ * 2.2, 13.0, TWX0 + 0.32, TWY0 + 2.3 + s_ * 2.2, 15.6, '#2e2620')
CH.poly([(TWX0 + 0.7, TWY0 + 0.7, 18.8), (TWX0 + 4.9, TWY0 + 0.7, 18.8), (TWX0 + 4.9, TWY0 + 4.9, 18.8), (TWX0 + 0.7, TWY0 + 4.9, 18.8),
         (TWX0 + 2.8, TWY0 + 2.8, 21.6)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], TILE_DK)
CH.build('church')
# plants: bananas round the yard, palms through the town and along the shore, mango trees behind
BAN_AT = [(-22.5, -14.2), (-21.0, 14.5), (-23, 10), (-6, 15), (-2, -15), (6, -14.5), (8.5, 12.5), (-23, -9), (-12, 15.2), (-17, -15),
          (9.0, -6), (-26, 5), (-27, -6), (-25, 13), (-28, -15)]
for k, (x, y) in enumerate(BAN_AT):
    banana(x, y, rr.uniform(2.6, 3.6), 600 + k)
PALM_AT = [(-20, 18.5), (-8, 19), (11, 17), (12, -18), (-17.5, -18.6), (-27, 16), (13, 2), (12, 8), (-29, -26), (-38, -14), (-40, 2),
           (-44, 16), (-33, 30), (24, 22), (26, -14), (-4, 30), (6, -36), (-20, -38)]
for k, (x, y) in enumerate(PALM_AT):
    palm(x, y, rr.uniform(10, 14), 50 + k)
for k in range(120):                                           # palms along the shore and through the town
    t = rr.uniform(-140, 200)
    o = rr.uniform(-22, -6)
    x, y = shore_pt(t, o)
    if abs(t - 30) < 5:                                        # keep the K5 sightline (WNW from the window) clear
        continue
    if -32 < x < 14 and -24 < y < 24:
        continue
    palm(x, y, rr.uniform(10, 15), 200 + k)
for k in range(150):
    a, d = rr.uniform(0, 6.283), rr.uniform(32, 160)
    x, y = 4 + math.cos(a) * d, math.sin(a) * d
    if sea_d(x, y) > -10:
        continue
    palm(x, y, rr.uniform(10, 15), 400 + k)
for k in range(110):
    a, d = rr.uniform(-1.6, 1.6), rr.uniform(45, 170)
    x, y = 10 + math.cos(a) * d, math.sin(a) * d
    if sea_d(x, y) > -14:
        continue
    tree(x, y, rr.uniform(6, 10), rr.uniform(1.5, 2.6), 1000 + k)
# K1: the hero palm whose fronds the crane drops through (its crown on the move's path; see the cameras)
K1_PALM = Vector((-29.6, -24.2))
palm(K1_PALM.x, K1_PALM.y, 11.6, 77, L=4.4, n=15, lean=0.04)
palm_ob = PALMS.build('palm_trunks')
frond_obs = [m.build(f'palm_fronds{i}') for i, m in enumerate(PF)]
ban_obs = [BST.build('banana_stems'), BLF.build('banana_leaves')]
TRK.build('tree_trunks')
for i, c in enumerate(canopy):
    c.build(f'canopy{i}', TREE[i])
# bancas: on the beach and a few out on the water (small outrigger canoes; no ships anywhere in the bay)
BN = MB()


def banca(x, y, z, yaw, L=6.0):
    R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    T = lambda a, b, c: tuple(Vector((x, y, z)) + R_ @ Vector((a, b, c)))
    n = 8
    vs = []
    for i in range(n + 1):
        s = i / n
        a = -L / 2 + L * s
        w = 0.38 * math.sin(math.pi * s) ** 0.7 + 0.02
        dz = 0.18 * (2 * s - 1) ** 4
        vs += [T(a, -w, 0.12 + dz), T(a, 0.0, -0.18 + dz * 0.5), T(a, w, 0.12 + dz)]
    fs = []
    for i in range(n):
        b = i * 3
        fs += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2), (b + 2, b + 5, b + 3, b)]
    BN.poly(vs, fs, HULL)
    for a in (-L * 0.22, L * 0.22):                             # cross booms and the bamboo floats
        BN.cyl(T(a, -1.7, 0.2), T(a, 1.7, 0.2), 0.035, 0.035, BAMBOO_DK, n=4)
    for s_ in (-1.7, 1.7):
        BN.cyl(T(-L * 0.38, s_, 0.02), T(L * 0.38, s_, 0.02), 0.06, 0.06, BAMBOO, n=5)


for k in range(9):
    t = -40 + k * 9 + rr.uniform(-2, 2)
    x, y = shore_pt(t, rr.uniform(-5.5, -2.0))
    banca(x, y, 0.05 - 0.02 * k % 2, math.degrees(math.atan2(SH_N.y, SH_N.x)) + rr.uniform(-15, 15), rr.uniform(5, 7))
BANCA_WATER = [(30, 140), (55, 330), (-10, 520), (80, 760), (20, 1100)]   # (along the shore t, out from it): small, far
for k, (t, o) in enumerate(BANCA_WATER):
    x, y = shore_pt(t, o)
    banca(x, y, -0.3, rr.uniform(0, 180), 6.0)
BN.build('bancas')

# ================================================================ life: wind, smoke, birds, clouds, a dog (K0)
L = {'__name__': 'life'}
exec(compile(open(os.path.join(EP2, 'life.py'), encoding='utf-8').read(), os.path.join(EP2, 'life.py'), 'exec'), L)
L['setup'](sc, FPS, NK, empty=empty, ico=ico, cyl=cyl, mesh_from=mesh_from)
WIND = 1.0 if LOOK_ != 'morning' else 0.6
for i, ob in enumerate(frond_obs):                              # the crowns toss in the sea breeze, gusts crossing the town
    L['wind'](ob, L['height_w'](14.0, p=2.5), 0.55 * WIND, 9.0, 3.2, axis='X', seed=10 + i)
    L['wind'](ob, L['height_w'](14.0, p=2.5), 0.4 * WIND, 7.0, 2.6, axis='Y', seed=20 + i)
L['wind'](palm_ob, L['height_w'](14.0, p=3.0), 0.25 * WIND, 12.0, 3.2, axis='X', seed=30)
for i, ob in enumerate(ban_obs):
    L['wind'](ob, L['height_w'](3.5, p=1.6), 0.18 * WIND, 3.0, 2.4, axis='X', seed=40 + i)
FXG = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FXG)
CLOUD = {'morning': ('#f8f0e0', '#b8bcc6'), 'afternoon': ('#f8e6c6', '#b9b0a6'), 'golden': ('#f9dcb2', '#b49f98')}[LOOK_]
cm = FXG['soft_mat']('cloud', CLOUD[0], CLOUD[1], shadows=False)
FXG['bank']('cloudbank', (-9000, 3000, 900), 30000, cm, seed=3, n=8, height=420)    # a bank low over the far shore
for k in range(9):
    a = math.radians(rr.uniform(-60, 260))
    FXG['cloud'](f'cloud{k}', (math.cos(a) * 3200, math.sin(a) * 3200, rr.uniform(700, 1100)), rr.uniform(500, 900), rr.uniform(110, 200), cm, seed=20 + k)
smk = FXG['soft_mat']('smoke', '#e9e0d2', '#a8a197', alpha=0.24, shadows=False)
PLUMES = []
for k, i in enumerate((0, 3, 6, 9, 13, 17)):                    # cooking fires behind the neighbours' houses: thin threads
    x, y, yw = HUTS[i]
    fx_, fy_ = -math.sin(math.radians(yw)), math.cos(math.radians(yw))
    PLUMES.append(FXG['Plume'](f'cook{k}', (x + fx_ * 4.0, y + fy_ * 4.0, 0.3), smk, n=10, r0=0.12, r1=1.1, rise=13.0,
                               drift=(4.5, 2.0, 0.0), life=9.0, seed=20 + k, sub=1))
for pm in PLUMES:
    pm.key(KF, [30.0 + TQ[f] for f in KF])
BIRDS = []
if CAMN in ('k4', 'k5'):                                        # K5: a gull or two over the empty water; small waves
    BIRDS.append(L['flyer']('gull0', (-120, 70, 16), (-240, 150, 22), 2.6, 9.5, col='#e9e6de', span=1.0, flap=0.7, rate=2.2))
    BIRDS.append(L['flyer']('gull1', (-300, 60, 26), (-200, 190, 30), 0.0, 9.0, col='#e2ded5', span=1.0, flap=0.7, rate=2.0))
elif CAMN == 'k1':
    for k in range(5):
        BIRDS.append(L['flyer'](f'egret{k}', (-60 + k * 3, -10 + k * 4, 18 + k), (30 + k * 2, 30 + k * 3, 24), 0.2 * k, 7.0 + 0.3 * k,
                                col='#f1eee6', span=0.9, flap=0.8, rate=2.4))
elif CAMN in ('k2', 'k6'):
    for k in range(3):
        BIRDS.append(L['flyer'](f'bird{k}', (-30, -40 + 9 * k, 20 + k * 2), (30, 40 + 5 * k, 26), 0.5 + k, 14.0, col='#3a3532', span=0.5, flap=0.9, rate=3.5))
if CAMN == 'k0':                                                # K0: the quiet yard: a dog wandering, hens pecking
    dg = L['dog']('dog', col='#b39470', scale=1.0)
    L['trot'](dg, [(-12.0, -8.5), (-9.5, -6.2), (-8.0, -6.0)], 0.6, 0.55, vary=7)
    for k, (x, y) in enumerate(((-5.5, -9.0), (-4.3, -10.2), (-7.2, -11.0))):
        hn, hd = L['chicken'](f'hen{k}', col=('#c9b08a', '#8a5a3c', '#e8e0cc')[k], scale=1.0)
        L['peck'](hn, hd, x, y, rr.uniform(0, 360), 50 + k)

# ================================================================ the flag (the K2-K3 push and K6): hi-res cloth behind the card
FLAG_IMG = bpy.data.images.load(os.path.join(HERE, 'assets', 'ph_flag_1898.png'))

# ================================================================ people (cards)
C_ = P['COSTUMES']
SKIRT = lambda: P['skirt'](0.42, 1.0)
C_['ph_man'] = dict(coat='#ece6d6', skin='#9a6f4e', hair='#2a2420', legs='#d9d2c0', shoes='#9a6f4e', parts=[])
C_['ph_woman'] = dict(coat='#efe8d6', skin='#9a6f4e', hair='#2a2420', legs='#7a4f5a', shoes='#9a6f4e', parts=[('dress', 'Hips', SKIRT, '#7a4f5a')])
C_['ph_child'] = dict(coat='#e6dcc4', skin='#9a6f4e', hair='#2a2420', legs='#b9ae94', shoes='#9a6f4e', parts=[])
C_['ph98_man'] = dict(coat='#e8dcbc', skin='#9a6f4e', hair='#2a2420', legs='#33403f', shoes='#3a2c24', parts=[])
C_['ph98_woman'] = dict(coat='#ece4cc', skin='#9a6f4e', hair='#2a2420', legs='#a2594a', shoes='#3a2c24', parts=[('dress', 'Hips', SKIRT, '#a2594a')])
C_['bautista98'] = dict(coat='#2d2a2e', skin='#8c6448', hair='#b9b4ac', legs='#2a272b', shoes='#1d1b1c', parts=[])
C_['aguinaldo98'] = dict(coat='#34303a', skin='#9a6f4e', hair='#1f1a18', legs='#2e2a32', shoes='#1d1b1c', parts=[])
for b_ in ('cornet', 'tuba', 'clarinet', 'drum'):
    C_['band98_' + b_] = dict(coat='#ece6d6', skin='#8c6448', hair='#1f1a18', legs='#e2dccb', shoes='#1d1b1c', parts=[])
# heights: the hook draws a card at 0.93 x the figure's height, so these are the visible heights / 0.93
PH = {'ph98_man': 1.66 / 0.93, 'ph98_woman': 1.56 / 0.93, 'bautista98': 1.65 / 0.93, 'aguinaldo98': 1.60 / 0.93,
      'ph_man': 1.64 / 0.93, 'ph_woman': 1.54 / 0.93, 'ph_child': 1.2 / 0.93}
for b_ in ('cornet', 'tuba', 'clarinet', 'drum'):
    PH['band98_' + b_] = 1.65 / 0.93
PEOPLE = []


def stander(name, costume, x, y, face, k=0.0, z=0.0, size=1.0):
    root, arm = person(name, costume, (x, y, z), -face)
    s_ = PH.get(costume, 1.7) / 1.7 * size
    root.scale = tuple(v * s_ for v in root.scale)
    stand(arm, max(NK, 2), pose=None, k=k)
    PEOPLE.append((name, root, arm))
    return root


def walker(name, costume, path, t0, speed, phase=0, size=1.0):
    pts = [Vector((p[0], p[1], 0.0)) for p in path]
    d = pts[1] - pts[0]
    root = stander(name, costume, pts[0].x, pts[0].y, math.degrees(math.atan2(d.x, d.y)), k=phase, size=size)
    root['walk_phase'] = phase
    segs = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
    total = sum(s[2] for s in segs)
    for f in range(NK):
        s = min(total, max(0.0, (f / FPS - t0) * speed))
        for a, b, l_ in segs:
            if s <= l_:
                root.location = a + (b - a) * (s / l_)
                break
            s -= l_
        else:
            root.location = pts[-1]
        root.keyframe_insert('location', frame=f)
    return root


def life(name, breath=None, roll=None, beats=None, **kw):
    r_ = random.Random(zlib.crc32(name.encode()))
    rule = POSE.setdefault(name, {})
    rule['breath'] = breath or (r_.uniform(0.005, 0.01), r_.uniform(3.4, 5.0), r_.uniform(0, 6.28))
    if roll is not False:
        rule['roll'] = roll or (r_.uniform(0.4, 1.0), r_.uniform(4.5, 7.5), r_.uniform(0, 6.28))
    if beats:
        rule['beats'] = beats
    rule.update(kw)
    return rule


def face_to(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, ty - y))


WIN = Vector((0.0, 0.0, 4.1))                                    # the window, where every eye in the yard goes
CROWD_ON = CAMN in ('k1', 'k2', 'k3', 'k4', 'k5', 'k6')
STAFF_ON = CAMN in ('k2', 'k3', 'k4', 'k5', 'k6')
T_RAISE = BT.get('raise_', (1.9, 2.15, 2.4)) if CAMN == 'k2' else None
HATS = BT.get('hats', (2.4, 3.0)) if CAMN == 'k2' else None
# the camera positions (for clearing the crowd off the lens; the rigs are keyed below)
CAM0 = {'k1': Vector((-21.5, -13.6, 3.4)), 'k2': Vector((-9.6, -1.75, 1.12)), 'k6': Vector((-10.4, -1.5, 2.2)),
        'k4': Vector((3.2, -0.4, 4.25))}.get(CAMN)
# --- Bautista and Aguinaldo at the centre window (standing on the hall floor; the wall below the sill hides their legs)
BAU = Vector((0.5, -0.15, FL))                                    # (the flag's hoist reaches north of him, image-left in K2)
AGU = Vector((0.55, -1.25, FL))
if STAFF_ON:
    stander('bautista', 'bautista98', BAU.x, BAU.y, -90.0, z=FL)
    stander('aguinaldo', 'aguinaldo98', AGU.x, AGU.y, -90.0, z=FL)
    if CAMN == 'k2':
        f1, f2 = F_(T_RAISE[0]), F_(T_RAISE[1])
        life('bautista', roll=False, cell='pb1', flip=False, beats=[(f1, f2, {'cell': 'pb2'}), (f2, NK + 1, {'cell': 'pb3f'})])
        life('aguinaldo', roll=False, cell='pa1', flip=False, beats=[(F_(HATS[0] + 0.3), NK + 1, {'cell': 'pa2'})])
    elif CAMN == 'k4':
        life('bautista', roll=False, cell='pc3', flip=False)
        life('aguinaldo', roll=False, cell='pa4', flip=False)
    else:                                                       # k6: the moment held
        life('bautista', roll=False, cell='pb3f', flip=False)
        life('aguinaldo', roll=False, cell='pa2', flip=False)
# --- the band of San Francisco de Malabon, in the yard's north-west, facing the house
BAND = []
if CROWD_ON:
    kinds = ['tuba', 'drum', 'cornet', 'clarinet', 'cornet', 'clarinet', 'tuba', 'cornet', 'clarinet', 'drum', 'cornet', 'clarinet']
    # (K5 finds the bay due west over the band's heads: the band stands 12-14 m out, a little north of the window)
    rows = [(-11.5, 0.9), (-11.5, 2.0), (-11.5, 3.1), (-11.5, 4.2), (-12.6, 0.6), (-12.6, 1.7), (-12.6, 2.8), (-12.6, 3.9),
            (-13.7, 1.1), (-13.7, 2.2), (-13.7, 3.3), (-13.7, 4.4)]
    for i, ((x, y), kd) in enumerate(zip(rows, kinds)):
        x, y = x + rr.uniform(-0.12, 0.12), y + rr.uniform(-0.12, 0.12)
        nm = f'band{i}'
        if CAMN == 'k1':                                        # forming up: a little scattered
            x, y = x - 1.5 - rr.uniform(0, 2.5), y + rr.uniform(-1.0, 1.0)
        stander(nm, 'band98_' + kd, x, y, face_to(x, y, WIN.x, WIN.y) + rr.uniform(-8, 8), k=rr.uniform(0, 4))
        BAND.append((nm, Vector((x, y, 0))))
        start = {'k1': None, 'k2': F_(T_RAISE[2]) if T_RAISE else 0}.get(CAMN, 0)
        beats = []
        if start is not None:                                   # the playing loop: front A / B on twos
            ph = rr.randint(0, 1) * 2
            beats = [(f, f + 2, {'swap': {'ta1': 'pa1'}}) for f in range(start + ph, NK, 4)]
        life(nm, roll=(rr.uniform(0.3, 0.8), rr.uniform(1.2, 2.0), rr.uniform(0, 6.28)), beats=beats)
# --- the crowd: dense across the yard in front of the window; Ep 2 villagers fill the back and walk in along the lane
CROWD = []
if CROWD_ON:
    rp = random.Random(612)
    pts = [(b[1].x, b[1].y) for b in BAND]

    def free(x, y, r):
        return all((x - a) ** 2 + (y - b) ** 2 > r * r for a, b in pts)
    NCROWD = int(os.environ.get('CROWD', '230'))
    tries = 0
    while len(CROWD) < NCROWD and tries < 30000:
        tries += 1
        # denser toward the window: x biased toward the house
        x = -2.2 - 14.5 * rp.random() ** 1.35
        y = rp.uniform(-12.5, 12.5) * (0.55 + 0.45 * (-x / 16.7))
        if -14.4 < x < -10.8 and -0.1 < y < 5.1:                # the band's ground
            continue
        if x > -3.2 and abs(y) < 1.0:                           # under the window: a little space before the house
            continue
        if not free(x, y, 0.5):
            continue
        if CAM0 is not None and CAMN != 'k4':                   # off the lens: clear round the camera and its sightline
            c2 = CAM0.to_2d()
            d_ = Vector((x, y)) - c2
            if d_.length < 1.5:
                continue
            sl = (WIN.to_2d() - c2).normalized()
            along = d_.dot(sl)
            if 0 < along < 3.2 and abs(d_.cross(sl)) < 0.25 + along * 0.18:
                continue
        pts.append((x, y))
        kind = rp.choice(('ph98_man', 'ph98_man', 'ph98_woman', 'ph98_woman', 'ph98_woman')) if x > -12.5 else \
            rp.choice(('ph98_man', 'ph98_woman', 'ph_man', 'ph_woman', 'ph_child'))
        near_c = False                                          # close to the lens and near the frame's centre: no raised arms
        if CAM0 is not None and CAMN != 'k4':
            d_ = Vector((x, y)) - CAM0.to_2d()
            near_c = d_.length < 2.8 and abs(math.degrees(d_.angle_signed((WIN.to_2d() - CAM0.to_2d())))) < 17
        CROWD.append((f'c{len(CROWD)}', kind, x, y, near_c))
    if CAMN == 'k1':                                            # arriving: only part of the yard is full yet
        CROWD = [c for i, c in enumerate(CROWD) if i % 5 in (0, 2) or c[2] > -6]
    for nm, kind, x, y, near_c in CROWD:
        face = face_to(x, y, WIN.x, WIN.y) + rp.uniform(-14, 14)
        stander(nm, kind, x, y, face, k=rp.uniform(0, 4), size=rp.uniform(0.93, 1.05))
        man, wom = kind == 'ph98_man', kind == 'ph98_woman'
        rule = life(nm, flip=rp.choice((None, None, True, False)) if kind.startswith('ph98') else None)
        # the poses: before the raise they look up at the window; on the raise the hats go up, kerchiefs wave, hands clap
        if man:
            up = {'tb2': rp.choice(('pa4', 'pa4', 'pa2', 'pa3')), 'tb1': rp.choice(('pa2', 'pa3')), 'ta1': rp.choice(('pa1', 'pa1', 'pb1')),
                  'ta2': rp.choice(('pa1', 'pb1')), 'ta3': rp.choice(('pa1', 'ta2'))}
            before = {'tb2': rp.choice(('tb2', 'tb2', 'tb1')), 'ta1': rp.choice(('ta1', 'ta2', 'pc1'))}
        elif wom:
            up = {'tb2': rp.choice(('pa4', 'pa4', 'pb3', 'pa3')), 'tb1': rp.choice(('pa2', 'pb4', 'pa3')), 'ta1': rp.choice(('pa1', 'pb1', 'pb2')),
                  'ta2': rp.choice(('pb2', 'pa1', 'pb1')), 'ta3': rp.choice(('pb2', 'ta2'))}
            before = {'tb2': rp.choice(('tb2', 'pb3', 'tb1')), 'ta1': rp.choice(('ta1', 'ta2'))}
        else:
            up, before = {}, {}
        if near_c:
            up = {}
        if CAMN == 'k2':
            t_ = F_(rp.uniform(*HATS)) if rp.random() < 0.85 else F_(HATS[1] + rp.uniform(0.2, 1.4))
            rule['swap'] = before
            if up:
                rule['beats'] = [(t_, NK + 1, {'swap': up})]
        elif CAMN in ('k4', 'k6'):
            if up and rp.random() < 0.8:
                rule['swap'] = up
            elif up:
                rule['swap'] = before
        elif CAMN == 'k1':
            rule['swap'] = before
        CROWD_PTS = pts
    # K1: Ep 2 villagers (and a few of the townspeople in their best) walking in along the lane to the gate
    if CAMN == 'k1':
        lane = [(x, y) for x, y in LANE]
        for k in range(26):
            off = rp.uniform(-1.1, 1.1)
            path = [(x + off * 0.7, y + off * 0.7) for x, y in lane[1:]] + [(-20.0 + rp.uniform(-2, 2), rp.uniform(-3, 3))]
            kind = rp.choice(('ph_man', 'ph_woman', 'ph_child', 'ph_man', 'ph_woman'))
            t0 = -k * 1.25 + rp.uniform(-0.4, 0.4)              # already strung out along the lane at frame 0
            walker(f'lane{k}', kind, path, t0, rp.uniform(1.0, 1.35), phase=k % 4)
            life(f'lane{k}', roll=False)
print('KAWIT people:', len(PEOPLE), 'crowd', len(CROWD), 'band', len(BAND), flush=True)

# ================================================================ light: the looks (late afternoon, low gold from the WSW, over the bay)
LOOKS = {
    # sun travel direction, energy, colour, angle; sky top, horizon; haze (start, depth, amount), haze colour; shadow fill, fill strength
    'afternoon': ((0.90, 0.33, -0.29), 3.9, (1.0, 0.8, 0.56), 1.8, '#8fa8be', '#f0d4a8', (60.0, 1100.0, 0.5), '#efd7b4', '#a2aec4', 0.72),
    'golden': ((0.92, 0.30, -0.24), 3.8, (1.0, 0.72, 0.45), 2.0, '#8ea0b8', '#f4c896', (60.0, 1000.0, 0.52), '#f2cfa4', '#a8a8c0', 0.75),
    'morning': ((-0.86, 0.22, -0.46), 3.2, (1.0, 0.9, 0.76), 3.0, '#9ab4c8', '#eee2c8', (50.0, 900.0, 0.55), '#e9e2d2', '#aab8c6', 0.85),
}
SD, SE, SCOL, SANG, SKY0, SKY1, HAZE, HAZEC, FILLC, FILL = LOOKS[LOOK_]
sun = bpy.data.objects['sun']
sun.rotation_euler = Vector(SD).normalized().to_track_quat('-Z', 'Y').to_euler()
sun.data.energy, sun.data.color, sun.data.angle = SE, SCOL, math.radians(SANG)
sun.data.shadow_cascade_max_distance = {'k1': 140, 'k0': 60}.get(CAMN, 70)
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8
ramp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
ramp.color_ramp.elements[0].color = lin(SKY0)
ramp.color_ramp.elements[1].color = lin(SKY1)
ramp.color_ramp.elements[1].position = 0.6
LK = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
RULES = {EARTH: (0.1, 0.12, None, 1.0), EARTH_LT: (0.06, 0.3, None, 1.0), EARTH_DK: (0.06, 0.3, None, 1.0), GRASS: (0.1, 0.05, None, 1.0),
         STONE: (0.14, 1.4, 0.36, 0.84), STONE_DK: (0.12, 1.4, 0.36, 0.84), PLANK: (0.1, 1.2, None, 1.0), WOOD: (0.12, 2.0, None, 1.0),
         WOOD_LT: (0.1, 1.6, None, 1.0), MTN: (0.06, 0.002, None, 1.0), MTN2: (0.06, 0.002, None, 1.0), RANGE: (0.04, 0.002, None, 1.0),
         SEA: (0.04, 0.01, None, 1.0), CAPIZ: (0.05, 3.0, None, 0.9), TILE: (0.12, 0.6, 0.3, 0.86)}
for c in THATCH:
    RULES[c] = (0.12, 2.4, 0.1, 0.84)
LK['finish'](sc, rules=RULES, haze=HAZE, shadow_fill=FILLC, fill_strength=FILL)
for c, e_ in ((CAPIZ, 0.35), (CAPIZ_DK, 0.3)):                 # capiz shell glows a little (it is translucent)
    m_ = bpy.data.materials.get(c)
    if m_ and m_.use_nodes and 'Principled BSDF' in m_.node_tree.nodes:
        b_ = m_.node_tree.nodes['Principled BSDF']
        b_.inputs['Emission Color'].default_value = lin('#f4e6c4')
        b_.inputs['Emission Strength'].default_value = e_
sc.view_layers[0].use_pass_z = True
ct = sc.node_tree
rlay = [n for n in ct.nodes if n.type == 'R_LAYERS'][0]
mmul = [n for n in ct.nodes if n.type == 'MATH'][0]
mixn = [n for n in ct.nodes if n.type == 'MIX_RGB'][0]
mixn.inputs[2].default_value = lin(HAZEC)
gt = ct.nodes.new('CompositorNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 30000.0
ct.links.new(rlay.outputs['Depth'], gt.inputs[0])
k1 = ct.nodes.new('CompositorNodeMath'); k1.operation = 'MULTIPLY_ADD'; k1.inputs[1].default_value = -0.75; k1.inputs[2].default_value = 1.0
ct.links.new(gt.outputs[0], k1.inputs[0])
k2 = ct.nodes.new('CompositorNodeMath'); k2.operation = 'MULTIPLY'
ct.links.new(mmul.outputs[0], k2.inputs[0]); ct.links.new(k1.outputs[0], k2.inputs[1])
ct.links.new(k2.outputs[0], mixn.inputs['Fac'])
ee = sc.eevee
ee.use_soft_shadows = True
ee.use_gtao_bent_normals = False
ee.gtao_distance = 0.8
ee.shadow_cascade_size = '4096'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '32'))
# the hall: a dim warm bounce off the sunlit floor by the window (the room reads dark, the yard bright)
ld = bpy.data.lights.new('hall_bounce', 'AREA')
ld.shape, ld.size, ld.size_y = 'RECTANGLE', 3.0, 5.0
ld.energy, ld.color, ld.use_shadow = (60 if CAMN == 'k4' else 25), (1.0, 0.82, 0.62), False
lo = bpy.data.objects.new('hall_bounce', ld)
sc.collection.objects.link(lo)
lo.location, lo.rotation_euler = (1.6, 0.0, FL + 0.1), (0, 0, 0)
lo.rotation_euler = (math.pi, 0, 0)

# ================================================================ cameras (COLD_OPEN_SHOTS.md rigs)
# The camera is parented to a rig empty that a Track To aims at an aim empty. The rig, the aim and the lens are keyed
# with Bezier (auto handles; clamped at the clip ends, the 1 s handles keep the move alive through the cut). Focus is
# keyed per frame (focus distance) so a rack is its own curve. Motion blur on.
cam, aim = sc.camera, bpy.data.objects['target']
for ob in (cam, aim):
    ob.animation_data_clear()
cam.constraints.clear()
rig = empty('cam_rig', (0, 0, 0))
cam.parent = rig
cam.location, cam.rotation_euler = (0, 0, 0), (0, 0, 0)
tt = rig.constraints.new('TRACK_TO')
tt.target, tt.track_axis, tt.up_axis = aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
cam.data.clip_start, cam.data.clip_end = 0.03, 60000
cam.data.sensor_fit, cam.data.sensor_width = 'HORIZONTAL', 36.0
cam.data.dof.use_dof = True
cam.data.dof.focus_object = None


def card_h(costume, cell):
    """the card's height as the hook will draw it (0.93 x height x cell h / stand h)"""
    d = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_' + costume)
    cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
    st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
    return PH[costume] * 0.93 * cells[cell]['h'] / cells[st['stand']]['h'], cells[cell]['w'] / cells[cell]['h'], st


FLAG_GROW = 1.035                                               # the cloth a touch bigger than the sprite's flag it replaces


def flag_sun(cam_p):
    """the hi-res flag's sun in the world, for a camera at cam_p (the card turns to face it)"""
    h, asp, st = card_h('bautista98', 'pb3f')
    w = h * asp
    x0, y0, x1, y1 = st['flag_rect']['pb3f']
    d_ = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_bautista98')
    iw, ih = (c for c in [(c_['w'], c_['h']) for c_ in json.load(open(os.path.join(d_, 'cells.json'))) if c_['name'] == 'pb3f'][0])
    su, sv = st['flag_sun_uv']
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    px = cx + (su - 0.5) * (x1 - x0) * FLAG_GROW
    py = cy + (sv - 0.5) * (y1 - y0) * FLAG_GROW
    to_cam = (cam_p - BAU).to_2d().normalized()
    right = Vector((-to_cam.y, to_cam.x, 0.0))
    back = -Vector((to_cam.x, to_cam.y, 0.0))
    return BAU + right * ((px / iw - 0.5) * w) + Vector((0, 0, (1 - py / ih) * h)) + back * 0.05


# shot keys: (t s, rig position, aim, lens); focus: (t, distance m or a point) eased between
SHOTS, FOCUS, FSTOP = {}, {}, {}
if CAMN == 'k0':
    SHOTS['k0'] = [(0.0, tuple(K0_CAM), (2.0, -1.0, 3.6), 35.0), (BT['len'], tuple(K0_CAM), (2.0, -1.0, 3.6), 35.0)]
    FOCUS['k0'] = [(0.0, Vector((2.0, -1.0, 3.6)))]
    FSTOP['k0'] = 2.8                                         # (the fence soft, the house sharp)
elif CAMN == 'k1':
    # high over the palms at the edge of town (the lane, the yard, the house, the church beyond), descending forward
    # through the hero palm's crown (a frond wipes the lens, soft) and easing out at eye-ish level on the centre window
    tF, tL = BT['fronds'], BT['land']
    top = K1_PALM.to_3d() + Vector((0, 0, 11.6))
    SHOTS['k1'] = [(0.0, (-46.0, -46.0, 27.0), (0.0, 0.0, 4.0), 28.0),
                   (tF, (top.x + 0.9, top.y + 1.4, top.z - 0.2), (0.0, 0.0, 4.2), 28.0),
                   (tL, (-21.5, -13.6, 3.4), (0.0, 0.0, 4.3), 28.0),
                   (BT['len'], (-21.1, -13.3, 3.3), (0.0, 0.0, 4.3), 28.0)]
    FOCUS['k1'] = [(0.0, Vector((0.0, 0.0, 4.0)))]
    FSTOP['k1'] = 4.0
elif CAMN in ('k2', 'k3'):
    # K2: low among heads (1.12 m), a slow push (0.6 m over the K2 beat); focus crowd (2.4 m) -> window as the flag rises.
    # K3: the rig continues: craning up and in to the flag until its sun fills the frame (lens 37 -> 50 -> 85)
    A = CAM0.copy()
    to_w = (WIN - A).normalized()
    A2 = A + Vector((to_w.x, to_w.y, 0)).normalized() * 0.6
    k3_0, t_sun = BT['k3']
    # the end: 0.8 m from the sun, square on to the line from the crowd camera (the card turns as the rig closes in, so
    # the aim is locked onto the sun frame by frame below; an iterated end point ran away at close range)
    S0 = flag_sun(A2)
    back = (A - S0)
    back.z = 0
    back = back.normalized()
    C = S0 + back * 0.8 + Vector((0, 0, -0.06))
    S = flag_sun(C)
    SUN_END = S
    Cmid = A2.lerp(C, 0.42) + Vector((0, 0, 0.55))
    SHOTS['k2'] = [(0.0, tuple(A), tuple(WIN + Vector((0.2, -0.1, -0.15))), 35.0),
                   (k3_0 - 0.4, tuple(A2), tuple(WIN + Vector((0.3, -0.15, 0.1))), 37.0),
                   (k3_0 + (t_sun - k3_0) * 0.55, tuple(Cmid), tuple(S), 52.0),          # (aimed at the sun from here: a straight push in, no whip)
                   (t_sun, tuple(C), tuple(S), 85.0),
                   (BT['len'], tuple(C + (S - C).normalized() * 0.04), tuple(S), 85.0)]
    r0, r1 = BT['raise_'][0] - 0.2, BT['raise_'][2] + 0.25
    FOCUS['k2'] = [(0.0, 2.6), (r0, 2.6), (r1, Vector((0.5, -0.3, 4.1))), (k3_0, Vector((0.5, -0.3, 4.1))), (t_sun - 0.6, 'SUN')]
    FSTOP['k2'] = 2.4
elif CAMN in ('k4', 'k5'):
    # K4: inside the main hall over Bautista's shoulder (soft, dark: the window frame and capiz panels), out over the
    # crowd; drift right along the window line (1.3 m), past the band (the front row soft, close), until the frame finds
    # the empty bay before "It didn't come"; the focus racks band -> horizon across the line; 1.5 s on the water
    # (kw3: from 3.2 m back in the hall, eye height 1.5 m, the open window frames the yard; the drift is horizontal along
    # the window line, 1.3 m right; Bautista's back and raised flag soft at frame right at first, at the left edge by the
    # end; the view levels out from the crowd (-6 deg) to the horizon 2.5 deg above centre, due west over the band)
    tb = BT['find_bay']

    def _dir(p, a, pt, d=20.0):                                 # a: degrees north of west; pt: pitch
        a, pt = math.radians(a), math.radians(pt)
        return tuple(Vector(p) + Vector((-math.cos(a) * math.cos(pt), math.sin(a) * math.cos(pt), math.sin(pt))) * d)
    P0, P1, P2, P3, P4 = (3.2, -0.4, 4.25), (3.2, 0.25, 4.25), (3.2, 0.82, 4.25), (3.2, 0.92, 4.25), (3.2, 0.95, 4.25)
    band_c = sum((b[1] for b in BAND[:4]), Vector()) / 4 + Vector((0, 0, 1.4))
    SHOTS['k4'] = [(0.0, P0, _dir(P0, -8.0, -6.0), 35.0),
                   (BT['vo'][1] - 1.0, P1, _dir(P1, -3.0, -5.0), 40.0),
                   (tb, P2, _dir(P2, 0.0, -2.5), 50.0),
                   (BT['hold'][1], P3, _dir(P3, 0.8, -2.4), 50.0),
                   (BT['len'], P4, _dir(P4, 1.0, -2.4), 50.0)]
    ra, rb_ = BT['rack']
    FOCUS['k4'] = [(0.0, 13.0), (BT['vo'][1] - 1.0, band_c), (ra, band_c), (rb_, 3000.0)]
    FSTOP['k4'] = 2.0                                         # (Bautista and Aguinaldo, 2.7 m off, soft)
elif CAMN == 'k6':
    # ch 15: K2's angle, higher (2.5 m) and closer, 50 mm; a slow crane back and up over the whole line; deep focus
    # (aimed below the window so the raised hats nearest the house come into the bottom of the frame)
    W6 = Vector((0.4, 0.0, 2.95))
    SHOTS['k6'] = [(0.0, tuple(CAM0), tuple(W6), 50.0),
                   (BT['len'], tuple(CAM0 + Vector((-2.2, -0.4, 1.05))), tuple(W6 + Vector((0, 0, 0.35))), 50.0)]
    FOCUS['k6'] = [(0.0, Vector((0.5, -0.15, 4.1)))]
    FSTOP['k6'] = 9.0
SK = SHOTS['k2' if CAMN == 'k3' else 'k4' if CAMN == 'k5' else CAMN]
for t, p, l, n in SK:
    f = F_(t)
    rig.location, aim.location, cam.data.lens = p, l, n
    rig.keyframe_insert('location', frame=f)
    aim.keyframe_insert('location', frame=f)
    cam.data.keyframe_insert('lens', frame=f)
for idb in (rig, aim, cam.data):
    for fc in idb.animation_data.action.fcurves:
        for i, kp in enumerate(fc.keyframe_points):
            kp.interpolation = 'BEZIER'
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED' if i in (0, len(fc.keyframe_points) - 1) else 'AUTO'
        fc.update()
if CAMN in ('k4', 'k5'):
    # K4 pans a long way (crowd -> band -> the bay 60 m off): Bezier keys on the aim's location swing it about between
    # near and far keys (round 1 looked back into the hall). Instead the view's yaw and pitch are eased between the keys
    # with a monotone cubic (no overshoot, no stop between keys) and the aim is set 20 m along that direction each frame.
    def _pchip(ts, ys, t):
        n = len(ts)
        if t <= ts[0]:
            return ys[0]
        if t >= ts[-1]:
            return ys[-1]
        d = [(ys[i + 1] - ys[i]) / (ts[i + 1] - ts[i]) for i in range(n - 1)]
        m = [0.0] * n                                           # (clamped ends: the clip's handles ease in and out)
        for i in range(1, n - 1):
            m[i] = 0.0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i])
        i = max(j for j in range(n - 1) if ts[j] <= t)
        h_ = ts[i + 1] - ts[i]
        u = (t - ts[i]) / h_
        h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
        return h00 * ys[i] + h10 * h_ * m[i] + h01 * ys[i + 1] + h11 * h_ * m[i + 1]
    kt = [t for t, p, l, n in SK]
    yaws, pits = [], []
    for t, p, l, n in SK:
        d = Vector(l) - Vector(p)
        yaws.append(math.atan2(d.y, d.x))
        pits.append(math.atan2(d.z, d.to_2d().length))
    for i in range(1, len(yaws)):                               # (unwrapped)
        while yaws[i] - yaws[i - 1] > math.pi:
            yaws[i] -= 2 * math.pi
        while yaws[i] - yaws[i - 1] < -math.pi:
            yaws[i] += 2 * math.pi
    aim.animation_data_clear()
    for f in range(NK):
        t = f / FPS
        p_ = Vector(_ev(rig, 'location', f)) if False else None
        rig_p = Vector([rig.animation_data.action.fcurves.find('location', index=i).evaluate(f) for i in range(3)])
        yw, pt = _pchip(kt, yaws, t), _pchip(kt, pits, t)
        aim.location = rig_p + Vector((math.cos(yw) * math.cos(pt), math.sin(yw) * math.cos(pt), math.sin(pt))) * 20.0
        aim.keyframe_insert('location', frame=f)
def _ev(idb, path, f):
    act = idb.animation_data.action
    return [act.fcurves.find(path, index=i).evaluate(f) for i in range(3)]


if CAMN in ('k2', 'k3'):
    # K3: the card turns to face the moving camera, so the cloth's sun swings as the rig closes in (round 2 whipped past
    # his face). From the start of K3 the aim eases onto the sun's true position for each frame, so the push stays locked on it.
    k3a = BT['k3'][0] - 0.2
    pts_ = [Vector(_ev(aim, 'location', f)) for f in range(NK)]
    aim.animation_data_clear()
    for f in range(NK):
        w_ = smoother((f / FPS - k3a) / 1.6)
        aim.location = pts_[f].lerp(flag_sun(Vector(_ev(rig, 'location', f))), w_) if w_ > 0 else pts_[f]
        aim.keyframe_insert('location', frame=f)
cam.data.dof.aperture_fstop = float(os.environ.get('FSTOP', FSTOP.get(CAMN if CAMN in FSTOP else {'k3': 'k2', 'k5': 'k4'}[CAMN], 5.6)))
sc.render.use_motion_blur = not os.environ.get('NOMB')
sc.eevee.motion_blur_shutter = 0.5
sc.eevee.motion_blur_position = 'CENTER'


def _ev(idb, path, f):
    act = idb.animation_data.action
    return [act.fcurves.find(path, index=i).evaluate(f) for i in range(3)]


def cam_pos(f):
    return Vector(_ev(rig, 'location', f))


FK = FOCUS['k2' if CAMN == 'k3' else 'k4' if CAMN == 'k5' else CAMN]
for f in range(NK):                                             # focus distance, eased between the focus beats
    t = f / FPS
    p_ = cam_pos(f)
    dist = lambda v: v if isinstance(v, (int, float)) else max(0.3, ((flag_sun(p_) if isinstance(v, str) else v) - p_).length)
    if t <= FK[0][0] or len(FK) == 1:
        d_ = dist(FK[0][1])
    elif t >= FK[-1][0]:
        d_ = dist(FK[-1][1])
    else:
        i = max(j for j in range(len(FK)) if FK[j][0] <= t)
        (ta, va), (tb_, vb) = FK[i], FK[i + 1]
        u = smoother((t - ta) / max(1e-6, tb_ - ta))
        da, db = dist(va), dist(vb)
        d_ = math.exp(math.log(da) + (math.log(db) - math.log(da)) * u)   # (eased in log distance: a natural rack)
    cam.data.dof.focus_distance = d_
    cam.data.dof.keyframe_insert('focus_distance', frame=f)

# ================================================================ render
CX_ = {'__name__': 'card_extras'}
exec(compile(open(os.path.join(EP2, 'card_extras.py'), encoding='utf-8').read(), os.path.join(EP2, 'card_extras.py'), 'exec'), CX_)
if os.environ.get('CARDS'):
    CX_['install']()
CP['install']()
W_, H_ = (int(v) for v in os.environ.get('PX', '1920x1080').split('x'))
sc.render.resolution_x, sc.render.resolution_y = W_, H_
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
# the flag: the cards are swapped in now; step the frames, and wherever Bautista's card shows pb3f hang the hi-res flag
# just behind it, over where the sprite's flag was (its corners in his fists). Keyed per frame (it follows the card).
FLAG_INFO = {}
if STAFF_ON and CAMN in ('k2', 'k3', 'k6'):
    _G = CP['_hook']()
    _bc = None
    if _G:
        _G['_before_render']()
        _bc = next((c for c in _G['_state']['cards'] if c['root'].name == 'bautista'), None)
    if _bc:
        st = json.load(open(os.path.join(_bc['ss']['dir'], 'set.json'), encoding='utf-8'))
        x0, y0, x1, y1 = st['flag_rect']['pb3f']
        fl = None
        t_ = time.time()
        for f in range(NK):
            sc.frame_set(f)
            card = _bc['card']
            node = card.data.materials[0].node_tree.nodes['sprite']
            cell = os.path.splitext(os.path.basename(node.image.filepath))[0] if node.image else ''
            on = cell == 'pb3f' and not card.hide_render
            if on and fl is None:                              # build the cloth in the card's own frame (its size now)
                iw, ih = node.image.size
                vs = card.data.vertices
                w, h = vs[1].co.x - vs[0].co.x, vs[3].co.z
                cx, cz = ((x0 + x1) / 2 / iw - 0.5) * w, (1 - (y0 + y1) / 2 / ih) * h
                fw, fh = (x1 - x0) / iw * w * FLAG_GROW, (y1 - y0) / ih * h * FLAG_GROW
                bpy.ops.mesh.primitive_grid_add(x_subdivisions=32, y_subdivisions=16, size=1)
                fl = bpy.context.active_object
                fl.name = 'flag_ph1898'
                for v in fl.data.vertices:
                    u_, v_ = v.co.x + 0.5, v.co.y + 0.5
                    sag = 0.035 * fh * math.sin(math.pi * u_) * (1 - v_)          # the cloth bellies a little between the fists
                    uf = st.get('flag_fist_u', 0.0)                               # the free hoist beyond his fist drops a little
                    drop = 0.1 * fh * max(0.0, (uf - u_) / max(uf, 1e-3)) ** 1.6 * (0.4 + 0.6 * v_)
                    v.co = Vector((cx + (u_ - 0.5) * fw, 0.05 + sag, cz + (v_ - 0.5) * fh - drop))
                m = bpy.data.materials.new('flag_ph1898')
                m.use_nodes = True
                nt = m.node_tree
                b = nt.nodes['Principled BSDF']
                tx = nt.nodes.new('ShaderNodeTexImage')
                tx.image, tx.interpolation = FLAG_IMG, 'Cubic'
                nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
                nt.links.new(tx.outputs['Color'], b.inputs['Emission Color'])
                b.inputs['Emission Strength'].default_value = 0.4
                b.inputs['Roughness'].default_value = 0.95
                b.inputs['Specular IOR Level'].default_value = 0.0
                m.use_backface_culling = False
                fl.data.materials.append(m)
                wv = fl.modifiers.new('ripple', 'WAVE')
                wv.use_x, wv.use_y, wv.use_normal = True, False, True
                wv.height, wv.width, wv.speed, wv.narrowness = 0.012, fw * 0.35, 0.02, 1.2
                FLAG_INFO['first'] = f
            if fl is not None:
                fl.matrix_world = card.matrix_world.copy()
                fl.hide_render = not on
                for path in ('location', 'rotation_euler', 'scale', 'hide_render'):
                    fl.keyframe_insert(path, frame=f)
        if fl is not None:
            if FLAG_INFO['first'] > 0:                          # (hidden before the frame it was made on)
                fl.hide_render = True
                fl.keyframe_insert('hide_render', frame=0)
                fl.keyframe_insert('hide_render', frame=FLAG_INFO['first'] - 1)
            _const(fl)
            for f in KF:
                fl.modifiers['ripple'].time_offset = TQ[f] * 24
                fl.modifiers['ripple'].keyframe_insert('time_offset', frame=f)
        sc.frame_set(0)
        print('KAWIT flag cloth from frame', FLAG_INFO.get('first'), 'pre-pass', round(time.time() - t_, 1), 's', flush=True)
    else:
        print('KAWIT WARNING: no Bautista card (CARDS off?): no hi-res flag', flush=True)
if CAMN in ('k2', 'k3'):                                        # the flag-sun frame for the desk match (TRANSITIONS.md #1)
    fs = F_(BT['sun'])
    p_ = cam_pos(fs)
    S_w = flag_sun(p_)
    a_ = Vector(_ev(aim, 'location', fs))
    off = math.degrees((S_w - p_).angle(a_ - p_))
    lens_ = cam.data.animation_data.action.fcurves.find('lens').evaluate(fs)
    frac = 2 * 0.15 * 0.66 * FLAG_GROW / ((S_w - p_).length * 20.25 / lens_)
    print(f'KAWIT FLAG-SUN frame {fs} (t {BT["sun"]:.2f} s): sun {tuple(round(v, 2) for v in S_w)}, {off:.2f} deg off centre, '
          f'sun with rays ~{frac:.2f} of frame height, lens {lens_:.1f}', flush=True)
if MODE == 'still':
    jobs = [(FRAME, os.path.join(OUT, f'kaw_{CAMN}_f{FRAME:03d}.png'))]
else:
    d_ = os.path.join(OUT, CAMN)
    os.makedirs(d_, exist_ok=True)
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(0, N, int(os.environ.get('STEP', '1')))
    jobs = [(f, os.path.join(d_, f'{f:04d}.png')) for f in FR]
print('KAWIT built:', CAMN, LOOK_, MODE, 'frames', N, 'objects', len(bpy.data.objects),
      'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render), flush=True)
for f, path in jobs:
    if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t, 2), flush=True)
