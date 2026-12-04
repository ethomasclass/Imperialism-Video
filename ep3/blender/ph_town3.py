# EP 3 COPY (ep3/blender/ph_town3.py, Dec 2 2026) of ep2/blender/ph_town.py (the Ep 2 file is untouched). Run it with
# WAR=0. New switches (ch8_BUILDSPEC.md section 5; ep3/blender/NOTES_ch8.md):
#   CH8V=1     the ch 8 hero cluster (HA HB HC HD, stone steps), the lane L0-L4, the bamboo fence, the foreground bananas,
#              the pot and the rice mortar by HA; removes kit hut 0, the plaza market people, the well sweep and the boys
#   BURNED=1   the burned treatment for EVERY hut in the scene: ash beds, charred posts, fallen beams, fence stubs, brown
#              bananas, singed palms, the church sooted with its nave roof half open, the convento roof down to rafters
#   FLEE=1     the family walking away up the lane (c_ph_flee_man + c_ph_flee_pair)
#   VOLCANO=0  hides the volcano mesh (the low ranges stay). Off for ch 8 and ch 12
#   LOOK=ash   the flat burned light (also morning / day / evening as before)
#   VEIL=1, EMBER=1   (ch 12) a smoke sheet in front of the start position that the push passes through; one ember glow
#   CAM=ch8v | ch8step | samar   the locked view K (BV clock, 541 frames), the B3 insert (144), ch 12's push (SAMAR_* env)
#   F0, F1     (move) render only frames F0..F1 of the clock (B1 = 0..216, B2 = 180..540)
# Every BURNED / CH8V / FLEE addition draws from its OWN random.Random: the shared rr / rl streams are consumed the same
# way with and without BURNED, so B1 and B2 match pixel for pixel where things survive.
# Ep 2, end of chapter 11 (and Ep 3, reused): a provincial town in Luzon, the Philippines, about 1901. A whitewashed
# stone church with a square bell tower and red tiles facing a dusty plaza, nipa huts (bahay kubo) on stilts round it,
# coconut palms and bananas, and flooded rice paddies with dikes on every side, a carabao in the water, a hazy volcano
# beyond. In wartime (WAR=1, the default) a bamboo stockade rings the town with a timber gate and a wooden watchtower
# flying the 45-star American flag, American sentries at the gate and families being brought in along the causeway:
#   "Within three years, families there were being ordered out of the countryside and into guarded camps.
#    This time, the soldiers at the gate were American."
# Built in the diorama style of the Ep 2 sets (santiago.py, countryside.py) with the shared people kit, look.py and fx.py.
#
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/ph_town.py -- <out_dir> [scale%] [mode]
#   (Blender 4.1, EEVEE legacy; CARDS=1 in the environment swaps the kit people for flat cards)
#   mode (or $MODE): still (default)  one frame from camera $CAM -> <out_dir>/ph_town_<cam>_<look>[_prewar].png
#                    move             the camera's move -> <out_dir>/<cam>[_prewar]/0000.png ... (resumable)
#   environment:
#     CAM     wide   (Ep 2 #16a) the guarded town from the south-west, high, as in the concept plate; move: a slow push, 8 s
#             gate   (Ep 2 #16b) eye level on the causeway: the sentry, the gate, the tower and its flag; move: a push, 7 s
#             tower  the tower and the flag from below, long lens (still)
#             plaza  (Ep 3) the church across the plaza at eye level; move: a slow drift, 8 s
#             paddy  low over the paddy water: the carabao, the dikes, the town beyond
#             high   (Ep 3) a high three-quarter view of the whole town (maps, establishing)
#     LOOK    day (default: the plate's hazy, soft light) | morning (low gold sun) | evening (low orange sun, long shadows)
#     WAR     1 (default) | 0   0 is the town before the war: no stockade, no tower or flag, no soldiers, market life
#     STOCKADE, TOWER  1 | 0   switch the fence and gate, or the watchtower and flag, on their own (default: = WAR)
#     STANDIN 1 (default) | 0   villagers are the Filipino sprite cards (costumes ph_man, ph_woman, ph_child -> c_ph_man,
#             c_ph_woman, c_ph_child in render/cards_hook.py SPRITE_SETS). If a set is missing, the Cuban farm card stands
#             in (farm_m, farm_w, child) and the log says so; STANDIN=0 shows plain silhouettes instead; FINAL=1 refuses
#             to render while any stand-in is in use.
#     FRAME   the timeline frame a still is taken at; FRAMES=a,b,c or STEP=n thin a move; FORCE=1 re-renders frames on disk
#     PX      widthxheight of the full frame (default 1920x1080; previews: scale 50)
#
# Layout (metres): the gate at the origin in the south side of the stockade, +y north into the town. The stockade runs
# x -34 to 44, y 0 to 74. The plaza fills x -8 to 30, y 14 to 38; the church faces it from the north (facade at y 40,
# centred on x 12) with its bell tower on the east of the facade. The watchtower stands inside, left of the gate, at
# (-7, 4.8). The causeway road runs south from the gate across the paddies and bends away to the south-west. The town
# stands on a platform of dry ground (z 0); the paddies all round are one sheet of water at z -0.34 between dikes.
# A volcano stands about 4 km to the north-north-west with low ranges either side.
#
# Sources and assumptions (an illustrative staging after the concept plate, not a documented town):
#   - Reference: C:/15minhistorystyle/projects/American_Imperialism/ep2/flow/in/concept_ph_town_1901.jpg (mood, palette,
#     layout). Concentration zones of 1901-02 (Batangas, Laguna, Tayabas; Bell's and Smith's orders) gathered people into
#     towns behind "dead lines"; a bamboo stockade, gate and watchtower are a plausible, simplified picture of one.
#   - The church after the earthquake baroque of Luzon (thick walls, buttresses, a stepped pediment, a square tower),
#     whitewashed and stained; its size and details are invented. The volcano is a generic cone (the plate's), not a
#     particular mountain.
#   - The flag is the 45-star flag (ep1/blender/assets/us_flag_45.png); it had 45 stars until July 1908.
#   - U.S. infantry use the c_us_inf cards (blue shirt, campaign hat, Krag). The real 1901 garrison would wear khaki or
#     blue; the cards are the series' American soldier.
#   - Carabao (water buffalo): a low-poly 3D animal, slate grey, the swept-back horns; egrets about it.
import bpy, bmesh, math, os, sys, random, time, zlib
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep2_preview', 'ph_town'))
SCALE = int(argv[1]) if len(argv) > 1 else 100
MODE = os.environ.get('MODE') or (argv[2] if len(argv) > 2 else 'still')
LOOK_ = os.environ.get('LOOK', 'day')
CAMN = os.environ.get('CAM', 'wide')
WAR = os.environ.get('WAR', '1') == '1'
STOCKADE = os.environ.get('STOCKADE', '1' if WAR else '0') == '1'
TOWER = os.environ.get('TOWER', '1' if WAR else '0') == '1'
STANDIN = os.environ.get('STANDIN', '1') == '1'
CH8V = os.environ.get('CH8V', '0') == '1'
BURNED = os.environ.get('BURNED', '0') == '1'
FLEE = os.environ.get('FLEE', '0') == '1'
VOLCANO = os.environ.get('VOLCANO', '1') == '1'
VEIL = os.environ.get('VEIL', '0') == '1'
EMBER = os.environ.get('EMBER', '0') == '1'
EP1 = os.path.join(ROOT, 'ep1', 'blender')
EP2 = os.path.join(ROOT, 'ep2', 'blender')
KIT = os.path.join(ROOT, 'tests', 'blender_church')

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
CP = {'__name__': 'card_poses'}                                # named sprite poses, breathing, sways, beats
exec(compile(open(os.path.join(EP2, 'card_poses.py'), encoding='utf-8').read(), os.path.join(EP2, 'card_poses.py'), 'exec'), CP)
POSE = CP['POSE']
sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target', 'Human Armature', 'Human_Mesh'}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
FPS = 24
sc.render.fps = FPS
MOVES = {'wide': 8.0, 'gate': 7.0, 'plaza': 8.0, 'ch8v': 541 / FPS, 'ch8step': 144 / FPS,
         'samar': float(os.environ.get('SAMAR_SECS', '8.0'))}
if MODE == 'move' and CAMN not in MOVES:
    MODE = 'still'
N = int(round(MOVES[CAMN] * FPS)) if MODE == 'move' else 1
FRAME = os.environ.get('FRAME', '0')
FRAME = int(round(MOVES.get(CAMN, 1) * FPS)) - 1 if FRAME == 'last' else int(FRAME)
sc.frame_start, sc.frame_end = 0, max(N - 1, FRAME)
NK = max(N, FRAME + 1)                                        # frames that get keys
TQ = [math.floor(f / FPS * 12) / 12 for f in range(NK)]      # animation time, stepped at 12 fps (the series' life on twos)
KF = list(range(0, NK, 2)) if NK > 1 else [0]                # keys on twos, held
rr = random.Random(1901)

# ---- palette (after the plate: sandy dust, pale bamboo, golden-brown thatch, silver water, whitewash, red tile)
DUST, DUST_LT, DUST_DK, RUT = '#c9ad84', '#d8c19a', '#b39470', '#a88b66'
DIKE_TOP, DIKE_SIDE, MUD = '#7f8c54', '#8c7759', '#6a5a47'
RICE = ['#7f9a4c', '#93ab58', '#6f8a44']
FARPLAIN, FARPLAIN2 = '#aaa57f', '#9d9a72'
BAMBOO = ['#c9a868', '#b8955a', '#d4b67a', '#a8946c']
TIMBER, TIMBER_DK = '#7a5c40', '#5a4330'
THATCH = ['#b49a62', '#a88f58', '#c2a96f', '#9a8352']
SAWALI = ['#a88d5e', '#b59a68', '#9c8254', '#8d7650']
STILT, FLOORC, DARK = '#6e5438', '#7d6242', '#2c2620'
WHITE, WHITE_LT, STAIN, STONE = '#e8e3d6', '#f1ede2', '#bdb7a8', '#a69c88'
TILE, TILE_DK = ['#c46a4e', '#b25d44', '#cf7a5a', '#a8533e'], '#8a4434'
PALM_TRUNK = ['#8f8170', '#7d705f']
FROND = ['#5f7a3c', '#6f8a44', '#56703a']
BANANA = ['#6f9a46', '#86ad52', '#5a8440']
TREE = ['#55683a', '#62733f', '#4d5e36']
MTN, RANGE = '#a7a395', '#b3ae9f'
G_BUF, G_BUF2, MUDC, HORN = '#5f5b58', '#6d6864', '#6b5a48', '#3b3630'


def _mixhex(a, b, t):
    a, b = a.lstrip('#'), b.lstrip('#')
    return '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}' for i in (0, 2, 4))


def _grey(h, t):
    """h toward its own grey (luma) by t"""
    v = [int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    g = round(0.3 * v[0] + 0.59 * v[1] + 0.11 * v[2])
    return _mixhex(h, f'#{g:02x}{g:02x}{g:02x}', t)


if BURNED:                                                    # (ch 8 B2 / ch 12) the lane and the yards greyed 40 %, ash on them
    DUST, DUST_LT, DUST_DK, RUT = (_mixhex(_grey(c_, 0.55), '#b9b6ae', 0.3) for c_ in (DUST, DUST_LT, DUST_DK, RUT))
    RICE = [_grey(c_, 0.35) for c_ in RICE]
    DIKE_TOP = _grey(DIKE_TOP, 0.35)
ASH, ASH_W, CHAR, SCORCH = '#b9b6ae', '#d8d6cf', '#3a3633', '#5a5148'
CHARRED, CHARRED2, SOOT = '#1e1b1a', '#3a2c22', '#2b2826'
BAN_BURN = ['#6b5a45', '#4f4338', '#5d4e3e']
FROND_BURN = '#7a5f3e'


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


def _const(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


class Soup:
    """many small pieces in one mesh, one colour: quads, boxes and thin tubes"""

    def __init__(s):
        s.v, s.f = [], []

    def face(s, pts):
        a = len(s.v)
        s.v += [tuple(p) for p in pts]
        s.f.append(tuple(range(a, a + len(pts))))

    def tube(s, p0, p1, r, n=4, r1=None):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        if d.length < 1e-6:
            return
        rot = d.to_track_quat('Z', 'Y').to_matrix()
        a = len(s.v)
        for p, rad in ((p0, r), (p1, r if r1 is None else r1)):
            for k in range(n):
                s.v.append(tuple(p + rot @ Vector((rad * math.cos(2 * math.pi * k / n), rad * math.sin(2 * math.pi * k / n), 0))))
        s.f += [(a + k, a + (k + 1) % n, a + n + (k + 1) % n, a + n + k) for k in range(n)]

    def build(s, name, col):
        return mesh_from(name, s.v, s.f, col) if s.f else None


class Lumps:
    """many low-poly lumps in one mesh (canopies, stones)"""

    def __init__(s):
        s.bm = bmesh.new()
        s.n = 0

    def add(s, loc, r, sq=(1, 1, 1), seed=0, yaw=0.0, sub=1, jit=0.15):
        r_ = random.Random(seed)
        ca, sa = math.cos(yaw), math.sin(yaw)
        for v in bmesh.ops.create_icosphere(s.bm, subdivisions=sub, radius=r)['verts']:
            x, y, z = (v.co[i] * sq[i] * (1 + r_.uniform(-jit, jit)) for i in range(3))
            v.co = Vector((loc[0] + x * ca - y * sa, loc[1] + x * sa + y * ca, loc[2] + z))
        s.n += 1

    def build(s, name, col):
        return CG['obj_from_bm'](name, s.bm, col) if s.n else s.bm.free()


class MB:
    """one mesh from many coloured boxes and polygons (several materials), so the scene stays light"""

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
        vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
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

    def prism_y(s, pts, y0, y1, col, side=None):
        """a polygon in (x, z) extruded along y from y0 (front) to y1"""
        n = len(pts)
        vs = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
        fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        s.poly(vs, fs, col)

    def build(s, name, loc=(0, 0, 0)):
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        me.validate()
        for c in s.cols:
            me.materials.append(mat(c))
        for p, mi in zip(me.polygons, s.m):
            p.material_index = mi
            p.use_smooth = False
        ob = bpy.data.objects.new(name, me)
        ob.location = loc
        sc.collection.objects.link(ob)
        return ob


def inst(src, name, loc, rz=0.0, sc_=(1, 1, 1)):
    ob = src.copy()
    ob.name = name
    sc.collection.objects.link(ob)
    ob.location, ob.rotation_euler, ob.scale = loc, (0, 0, rz), sc_
    ob.hide_render = False
    return ob


def thatch(mb, a0, a1, b0, b1, ze, zr, over=0.45, layers=4, cols=THATCH, seed=0, ridge='x', strip=0.22, rag=0.1,
           core=DARK, cap=True, lift=0.05, capcol=None):
    """a gable roof in overlapping layers of strips with ragged lower edges (thatch; with rag near 0, rows of tiles).
    a = along the ridge, b = across it (countryside.py's)"""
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
        mb.cyl(Pp(a0 - over * 0.9, bm_, zr + lift + 0.1), Pp(a1 + over * 0.9, bm_, zr + lift + 0.1), 0.13, 0.13, capcol or cols[0], n=6)


# ================================================================ the ground: the town's platform, the causeway, the paddies
TX0, TX1, TY0, TY1 = -34.0, 44.0, 0.0, 74.0                   # the stockade
PLAT = (TX0 - 6.0, TX1 + 6.0, TY0 - 6.0, TY1 + 6.0)          # the dry ground the town stands on
WATER_Z, MUD_Z, FAR_Z = -0.34, -0.6, 0.06
WATER_R = 430.0                                               # the paddy sheet's half width; the dry far plain beyond
PLAZA = (-8.0, 30.0, 14.0, 38.0)
CX, FY = 12.0, 40.0                                           # the church: facade centre, facade line
TWX, TWY, TP = -7.0, 4.8, 5.0                                 # the watchtower and its platform height
RD = [(0.0, -3.0), (0.0, -34.0), (-5.0, -66.0), (-16.0, -110.0), (-34.0, -170.0), (-56.0, -260.0), (-80.0, -460.0)]   # the causeway


def plat_d(x, y):
    dx = max(PLAT[0] - x, 0.0, x - PLAT[1])
    dy = max(PLAT[2] - y, 0.0, y - PLAT[3])
    return math.hypot(dx, dy)


# (CH8V) the lane past the hero cluster, 3 m wide: up from the paddy south of the platform, past the houses, on past the
# church to the trees (L0 .. L4 and on)
LANE = [(-28.0, -16.0), (-17.0, -5.0), (-6.0, 2.0), (8.0, 16.0), (28.0, 36.0), (44.0, 54.0), (70.0, 90.0)]   # (round 2: the first leg runs
#   straight away from K at bearing 45, through the fence's gate, so the family walks it clear of the posts)


# the kit's huts (x, y, facing bearing of the front: toward the plaza or the lane), defined here (not with the hut
# meshes) so the BURNED trees know where the fires were
HUTS = [(-16.5, 8.5, 20), (9.0, 7.5, 0), (21.0, 7.0, 10), (33.5, 9.5, -40),
        (-24.0, 21.0, 80), (-22.5, 34.0, 95), (-21.0, 47.5, 110), (-26.5, 60.0, 120), (-13.0, 64.0, 160),
        (37.0, 20.0, -95), (36.5, 33.5, -90), (34.5, 49.0, -120), (24.0, 63.0, -160), (-5.0, 54.0, 170),
        (-30.0, 6.0, 30)]
if not STOCKADE:                                              # before the war the town spreads out past where the fence would be
    HUTS += [(-44.0, 12.0, 70), (-46.0, 50.0, 100), (55.0, 30.0, -90), (52.0, 70.0, -150), (-38.0, 80.0, 160)]
# (CH8V) the hero cluster for camera K: name, x, y, template, front bearing (ch8_BUILDSPEC 5.1)
HERO = [('HA', -24.9, 3.4, 0, 110), ('HB', -17.6, 10.0, 2, 120), ('HC', -8.0, 17.1, 3, 150), ('HD', -13.8, 23.7, 1, 130)] if CH8V else []
SITES = [(x, y) for k, (x, y, f) in enumerate(HUTS) if not (CH8V and k == 0)] + [(x, y) for _, x, y, _, _ in HERO]


def near_hut(x, y):
    return min(math.hypot(x - a, y - b) for a, b in SITES)


def lane_d(x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(LANE, LANE[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def road_d(x, y):
    best = lane_d(x, y) + 0.4 if CH8V else 1e9
    for (ax, ay), (bx, by) in zip(RD, RD[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def Hgt(x, y):
    """dry ground on the platform and the causeway, mud under the water elsewhere"""
    z = MUD_Z
    pd = plat_d(x, y)
    z = max(z, 0.04 * math.sin(x * 0.21) * math.sin(y * 0.17) * (1 - sstep(0, 2, pd)) - 0.62 * sstep(0.0, 3.2, pd))
    z = max(z, 0.06 - 0.66 * sstep(2.7, 4.6, road_d(x, y)))
    return z


def _axis(steps):
    out, x = [0.0], 0.0
    for lim, st in steps:
        while x < lim - 1e-6:
            x += st
            out.append(x)
    return out


def ground_nu(name, xs, ys, hfun, col, seed=5, jit=0.28):
    r_ = random.Random(seed)
    nx, ny = len(xs) - 1, len(ys) - 1
    verts, faces = [], []
    for j, y0 in enumerate(ys):
        for i, x0 in enumerate(xs):
            x = x0 + (r_.uniform(-jit, jit) * min(xs[i + 1] - x0, x0 - xs[i - 1]) if 0 < i < nx else 0.0)
            y = y0 + (r_.uniform(-jit, jit) * min(ys[j + 1] - y0, y0 - ys[j - 1]) if 0 < j < ny else 0.0)
            verts.append((x, y, hfun(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            if (i + j) % 2:
                faces += [(a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)]
            else:
                faces += [(a, a + 1, a + nx + 1), (a + 1, a + nx + 2, a + nx + 1)]
    return mesh_from(name, verts, faces, col)


_xp = _axis([(80, 2.0), (150, 4.0), (260, 8.0), (WATER_R + 5, 15.0)])
XS = [5.0 - v for v in _xp[:0:-1]] + [5.0 + v for v in _xp]
_yp = _axis([(90, 2.0), (160, 4.0), (260, 8.0), (WATER_R + 40, 15.0)])
YS = [30.0 - v for v in _yp[:0:-1] if 30.0 - v > -WATER_R - 40] + [30.0 + v for v in _yp if 30.0 + v < WATER_R + 40]
ground_nu('ground', XS, YS, Hgt, DUST)

# the paddies' water: one sheet, a mirror for the town and the sky, its surface shimmering (an animated noise bump)
wm = bpy.data.materials.new('paddy_water')
wm.use_nodes = True
nt = wm.node_tree
bs = nt.nodes['Principled BSDF']
bs.inputs['Roughness'].default_value = 0.05
bs.inputs['Specular IOR Level'].default_value = 0.6
tc_, nz, bump, cr_ = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeBump'), nt.nodes.new('ShaderNodeRGB')
cr_.outputs[0].default_value = lin('#8f8a7c')                 # (a linked base colour: look.py leaves the water alone)
nt.links.new(cr_.outputs[0], bs.inputs['Base Color'])
nz.noise_dimensions = '4D'
nz.inputs['Scale'].default_value = 0.9
nz.inputs['Detail'].default_value = 3.0
mp_ = nt.nodes.new('ShaderNodeMapping')
mp_.inputs['Scale'].default_value = (1.0, 2.6, 1.0)           # ripples stretched across the wind
nt.links.new(tc_.outputs['Object'], mp_.inputs['Vector'])
nt.links.new(mp_.outputs['Vector'], nz.inputs['Vector'])
nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
bump.inputs['Strength'].default_value = 0.16
bump.inputs['Distance'].default_value = 0.05
nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
for f in KF:                                                  # the shimmer: the noise field drifts and boils
    nz.inputs['W'].default_value = 0.35 * TQ[f]
    nz.inputs['W'].keyframe_insert('default_value', frame=f)
    mp_.inputs['Location'].default_value = (0.12 * TQ[f], 0.05 * TQ[f], 0.0)
    mp_.inputs['Location'].keyframe_insert('default_value', frame=f)
water = mesh_from('paddy_water', [(-WATER_R, -WATER_R, WATER_Z), (WATER_R, -WATER_R, WATER_Z), (WATER_R, WATER_R, WATER_Z), (-WATER_R, WATER_R, WATER_Z)], [(0, 1, 2, 3)], '#8f8a7c')
water.data.materials[0] = wm
# the far plain: dry fields to the horizon (four slabs round the water sheet)
fp = MB()
E = 9000.0
for (x0, y0, x1, y1) in ((-E, -E, E, -WATER_R), (-E, WATER_R, E, E), (-E, -WATER_R, -WATER_R, WATER_R), (WATER_R, -WATER_R, E, WATER_R)):
    fp.poly([(x0, y0, FAR_Z), (x1, y0, FAR_Z), (x1, y1, FAR_Z), (x0, y1, FAR_Z)], [(0, 1, 2, 3)], FARPLAIN)
for k in range(260):                                          # strips of darker and greener field far off
    x, y = rr.uniform(-4000, 4000), rr.uniform(-3000, 3800)
    if abs(x) < WATER_R + 20 and abs(y) < WATER_R + 20:
        continue
    w_, h_ = rr.uniform(60, 400), rr.uniform(30, 160)
    fp.poly([(x, y, FAR_Z + 0.05), (x + w_, y, FAR_Z + 0.05), (x + w_, y + h_, FAR_Z + 0.05), (x, y + h_, FAR_Z + 0.05)], [(0, 1, 2, 3)],
            rr.choice((FARPLAIN2, '#a7a885', '#b4ab84', '#98a074')))
fp.build('far_plain')

# ---- the dikes: a wandering grid of low earth banks, grass on their tops, across the whole sheet
XL = []
x = -WATER_R
while x < WATER_R:
    XL.append(x)
    x += rr.uniform(19, 26)
YL = []
y = -WATER_R
while y < WATER_R:
    YL.append(y)
    y += rr.uniform(13, 17)
NODE = [[(xx + rr.uniform(-1.6, 1.6), yy + rr.uniform(-1.6, 1.6)) for yy in YL] for xx in XL]
dtop, dside = Soup(), Soup()
DIKE_TOPS = []                                                # (midpoint) for tufts and walkers


def excluded(x, y, pad=0.0):
    return plat_d(x, y) < 3.6 + pad or road_d(x, y) < 4.8 + pad


def dike(p0, p1, wt=0.55, wb=1.5):
    p0, p1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    d = p1 - p0
    if d.length < 0.5:
        return
    u = d.normalized()
    p0, p1 = p0 - u * 0.5, p1 + u * 0.5
    nr = Vector((-u.y, u.x, 0))
    zt = 0.02 + rr.uniform(-0.03, 0.03)
    T = lambda p, s: (p.x + nr.x * s, p.y + nr.y * s, zt)
    B = lambda p, s: (p.x + nr.x * s, p.y + nr.y * s, MUD_Z)
    dtop.face([T(p0, -wt / 2), T(p1, -wt / 2), T(p1, wt / 2), T(p0, wt / 2)])
    dside.face([B(p0, -wb / 2), B(p1, -wb / 2), T(p1, -wt / 2), T(p0, -wt / 2)])
    dside.face([T(p0, wt / 2), T(p1, wt / 2), B(p1, wb / 2), B(p0, wb / 2)])


def seg_ok(a, b):
    return not any(excluded(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (0.0, 0.25, 0.5, 0.75, 1.0))


for i in range(len(XL)):
    for j in range(len(YL)):
        a = NODE[i][j]
        for b in ((NODE[i + 1][j] if i + 1 < len(XL) else None), (NODE[i][j + 1] if j + 1 < len(YL) else None)):
            if b is not None and seg_ok(a, b):
                dike(a, b)
                DIKE_TOPS.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
# a dike round the town's platform, so the paddies meet it with a bank
for (a, b) in (((PLAT[0] - 5, PLAT[2] - 5), (-4.6, PLAT[2] - 5)), ((4.6, PLAT[2] - 5), (PLAT[1] + 5, PLAT[2] - 5)),
               ((PLAT[1] + 5, PLAT[2] - 5), (PLAT[1] + 5, PLAT[3] + 5)), ((PLAT[1] + 5, PLAT[3] + 5), (PLAT[0] - 5, PLAT[3] + 5)),
               ((PLAT[0] - 5, PLAT[3] + 5), (PLAT[0] - 5, PLAT[2] - 5))):
    dike(a, b, 0.7, 1.7)
dtop.build('dike_tops', DIKE_TOP)
dside.build('dike_sides', DIKE_SIDE)

# ---- the paddies: flooded mirrors, rows of young rice, a few in fuller green; far off, a tint of green
rice = [Soup(), Soup(), Soup()]
greens, tints = MB(), MB()
CELLS = []
NEAR_C = Vector((0.0, -12.0, 0))
for i in range(len(XL) - 1):
    for j in range(len(YL) - 1):
        q = [NODE[i][j], NODE[i + 1][j], NODE[i + 1][j + 1], NODE[i][j + 1]]
        cx_, cy_ = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
        if excluded(cx_, cy_, 6.0):
            continue
        dist = (Vector((cx_, cy_, 0)) - NEAR_C).length
        rc = random.Random(i * 977 + j * 131)
        u_ = rc.random()
        if dist < 115:
            state = 'flood' if u_ < 0.36 else ('rows' if u_ < 0.82 else 'green')
        else:
            state = 'flood' if u_ < 0.45 else 'tint'
        if (i * 977 + j) % 9 == 0 and dist < 60:
            state = 'flood'
        CELLS.append((cx_, cy_, state))

        def bil(u, v):
            a = Vector((*q[0], 0)).lerp(Vector((*q[1], 0)), u)
            b = Vector((*q[3], 0)).lerp(Vector((*q[2], 0)), u)
            return a.lerp(b, v)
        m_ = 0.9 / max(1.0, (Vector((*q[1], 0)) - Vector((*q[0], 0))).length)
        mv = 0.9 / max(1.0, (Vector((*q[3], 0)) - Vector((*q[0], 0))).length)
        if state == 'rows':
            lu = (Vector((*q[1], 0)) - Vector((*q[0], 0))).length
            lv = (Vector((*q[3], 0)) - Vector((*q[0], 0))).length
            nu, nv = int(lu / 0.55), int(lv / 0.45)
            hgt = rc.uniform(0.16, 0.3)
            for a_ in range(nu):
                for b_ in range(nv):
                    if rc.random() < 0.05:
                        continue
                    p = bil(m_ + (1 - 2 * m_) * (a_ + 0.5) / nu, mv + (1 - 2 * mv) * (b_ + 0.5) / nv)
                    p.x += rc.uniform(-0.06, 0.06)
                    p.y += rc.uniform(-0.06, 0.06)
                    for k in range(3):
                        an = rc.uniform(0, 6.28)
                        tip = (p.x + 0.07 * math.cos(an), p.y + 0.07 * math.sin(an), WATER_Z + hgt * rc.uniform(0.75, 1.1))
                        rice[k].face([(p.x - 0.02 * math.sin(an), p.y + 0.02 * math.cos(an), WATER_Z - 0.03), (p.x + 0.02 * math.sin(an), p.y - 0.02 * math.cos(an), WATER_Z - 0.03), tip])
        elif state == 'green':
            n_ = 5
            vs, fs = [], []
            for b_ in range(n_ + 1):
                for a_ in range(n_ + 1):
                    p = bil(m_ * 0.5 + (1 - m_) * a_ / n_, mv * 0.5 + (1 - mv) * b_ / n_)
                    vs.append((p.x, p.y, WATER_Z + 0.32 + (rc.uniform(-0.05, 0.07) if 0 < a_ < n_ and 0 < b_ < n_ else -0.06)))
            for b_ in range(n_):
                for a_ in range(n_):
                    k = b_ * (n_ + 1) + a_
                    fs.append((k, k + 1, k + n_ + 2, k + n_ + 1))
            greens.poly(vs, fs, rc.choice(('#86994e', '#7c9248', '#91a457')))
        elif state == 'tint':
            p = [bil(m_, mv), bil(1 - m_, mv), bil(1 - m_, 1 - mv), bil(m_, 1 - mv)]
            tints.poly([(v.x, v.y, WATER_Z + 0.015) for v in p], [(0, 1, 2, 3)], rc.choice(('#8f9470', '#97986f', '#8a9068', '#a09d7a')))
for k in range(3):
    rice[k].build(f'rice{k}', RICE[k])
greens.build('rice_green')
tints.build('rice_far')
print('PH_TOWN paddies', len(CELLS), 'rows', sum(1 for c in CELLS if c[2] == 'rows'), flush=True)

# ---- the causeway road: packed dust, two ruts, grass on its shoulders
RV, RF = [], []
pts = []
for (ax, ay), (bx, by) in zip(RD, RD[1:]):
    L = math.hypot(bx - ax, by - ay)
    n = max(1, int(L / 4.0))
    for k in range(n):
        pts.append((ax + (bx - ax) * k / n, ay + (by - ay) * k / n))
pts.append(RD[-1])
for k, (x, y) in enumerate(pts):
    if k + 1 < len(pts):
        d = Vector((pts[k + 1][0] - x, pts[k + 1][1] - y, 0)).normalized()
    nr = Vector((-d.y, d.x, 0))
    for s in (-2.5 - rr.uniform(0, 0.3), -0.9, 0.9, 2.5 + rr.uniform(0, 0.3)):
        RV.append((x + nr.x * s, y + nr.y * s, 0.08))
    if k:
        a = (k - 1) * 4
        RF += [(a + i, a + i + 1, a + i + 5, a + i + 4) for i in range(3)]
mesh_from('road', RV, RF, DUST)
if CH8V:                                                      # the lane: packed dust, two ruts, a grass shoulder (own random)
    rlane = random.Random(801)
    lp = []
    for (ax, ay), (bx, by) in zip(LANE, LANE[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 1.5))
        lp += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
    lp.append(LANE[-1])
    LV, LF, lruts, lgrass, lprint = [], [], Soup(), Soup(), Soup()
    for k, (x, y) in enumerate(lp):
        d = Vector((lp[min(k + 1, len(lp) - 1)][0] - lp[max(k - 1, 0)][0], lp[min(k + 1, len(lp) - 1)][1] - lp[max(k - 1, 0)][1], 0)).normalized()
        nr = Vector((-d.y, d.x, 0))
        for s in (-1.75 - rlane.uniform(0, 0.25), -0.7, 0.7, 1.75 + rlane.uniform(0, 0.25)):
            LV.append((x + nr.x * s, y + nr.y * s, max(Hgt(x + nr.x * s, y + nr.y * s), -0.1) + 0.07))
        if k:
            a = (k - 1) * 4
            LF += [(a + i, a + i + 1, a + i + 5, a + i + 4) for i in range(3)]
        if k + 1 < len(lp):
            for s in (-0.55, 0.55):                           # two ruts, broken where the cart wheels wandered
                if rlane.random() < 0.85:
                    p0 = Vector((x, y, 0)) + nr * (s + rlane.uniform(-0.05, 0.05))
                    p1 = Vector((lp[k + 1][0], lp[k + 1][1], 0)) + nr * s
                    z0_, z1_ = max(Hgt(p0.x, p0.y), -0.1) + 0.085, max(Hgt(p1.x, p1.y), -0.1) + 0.085
                    lruts.face([(p0.x - nr.x * 0.09, p0.y - nr.y * 0.09, z0_), (p0.x + nr.x * 0.09, p0.y + nr.y * 0.09, z0_),
                                (p1.x + nr.x * 0.09, p1.y + nr.y * 0.09, z1_), (p1.x - nr.x * 0.09, p1.y - nr.y * 0.09, z1_)])
            for j in range(10):                               # grass on the shoulders
                s = rlane.choice((-1, 1)) * rlane.uniform(1.7, 2.6)
                p = Vector((x, y, 0)) + d * rlane.uniform(0, 1.5) + nr * s
                z = max(Hgt(p.x, p.y), -0.3) + 0.03
                for b in range(3):
                    an, h = rlane.uniform(0, 6.28), rlane.uniform(0.12, 0.36)
                    lgrass.face([(p.x - 0.03 * math.cos(an), p.y - 0.03 * math.sin(an), z), (p.x + 0.03 * math.cos(an), p.y + 0.03 * math.sin(an), z),
                                 (p.x + rlane.uniform(-0.1, 0.1), p.y + rlane.uniform(-0.1, 0.1), z + h)])
            for j in range(3):                                # foot and hoof prints: small dark ovals
                p = Vector((x, y, 0)) + d * rlane.uniform(0, 1.5) + nr * rlane.uniform(-1.2, 1.2)
                z = max(Hgt(p.x, p.y), -0.1) + 0.088
                an = math.atan2(d.y, d.x)
                lprint.face([(p.x + 0.11 * math.cos(an + 6.283 * i / 6) * (1 if i % 3 else 0.7), p.y + 0.07 * math.sin(an + 6.283 * i / 6), z) for i in range(6)])
    mesh_from('lane', LV, LF, DUST)
    lruts.build('lane_ruts', RUT)
    lprint.build('lane_prints', DUST_DK)
    LANE_GRASS = lgrass.build('lane_grass', '#9a9a60' if not BURNED else '#7d776a')
ruts, tufts_l, tufts_d = Soup(), Soup(), Soup()
for k, (x, y) in enumerate(pts[:-1]):
    d = Vector((pts[k + 1][0] - x, pts[k + 1][1] - y, 0))
    nr = Vector((-d.y, d.x, 0)).normalized()
    for s in (-0.75, 0.75):
        a, b = Vector((x, y, 0.09)) + nr * s, Vector((pts[k + 1][0], pts[k + 1][1], 0.09)) + nr * s
        ruts.face([a - nr * 0.1, a + nr * 0.1, b + nr * 0.1, b - nr * 0.1])
    if k < 70:
        for j in range(14):                                   # grass on the shoulders
            s = rr.choice((-1, 1)) * rr.uniform(2.3, 3.6)
            p = Vector((x, y, 0)) + d * rr.random() + nr * s
            z = Hgt(p.x, p.y) + 0.02
            if z < WATER_Z - 0.02:
                continue
            for b in range(3):
                an, h, w = rr.uniform(0, 6.28), rr.uniform(0.15, 0.42), 0.03
                (tufts_l if (j + b) % 2 else tufts_d).face([(p.x - w * math.cos(an), p.y - w * math.sin(an), z), (p.x + w * math.cos(an), p.y + w * math.sin(an), z),
                                                            (p.x + rr.uniform(-0.12, 0.12), p.y + rr.uniform(-0.12, 0.12), z + h)])
for (mx, my) in DIKE_TOPS:                                    # tufts along the dikes near the town
    if math.hypot(mx, my - 20) > 140:
        continue
    for j in range(5):
        x, y = mx + rr.uniform(-6, 6), my + rr.uniform(-6, 6)
        for b in range(3):
            an, h = rr.uniform(0, 6.28), rr.uniform(0.15, 0.4)
            (tufts_l if b % 2 else tufts_d).face([(x - 0.03, y, 0.0), (x + 0.03, y, 0.0), (x + rr.uniform(-0.1, 0.1), y + rr.uniform(-0.1, 0.1), h)])
ruts.build('ruts', RUT)
TUFTS = [tufts_l.build('tufts_lt', '#a9a865'), tufts_d.build('tufts_dk', '#7f8a4c')]

# ---- the town's ground: worn paths, the plaza's paler dust, stones, a few weeds
pl, pd_, pe = Soup(), Soup(), Soup()
for k in range(300):
    x, y = rr.uniform(PLAT[0] + 3, PLAT[1] - 3), rr.uniform(PLAT[2] + 3, PLAT[3] - 3)
    r_, a0, n = rr.uniform(1.0, 4.5), rr.uniform(0, 6.28), rr.randint(5, 7)
    inpl = PLAZA[0] < x < PLAZA[1] and PLAZA[2] < y < PLAZA[3]
    S_ = pl if inpl and k % 3 else (pd_, pe, pl)[k % 3]
    S_.face([(x + r_ * rr.uniform(0.6, 1.0) * math.cos(a0 + 6.283 * i / n), y + r_ * rr.uniform(0.6, 1.0) * math.sin(a0 + 6.283 * i / n), 0.03 + 0.003 * (k % 4)) for i in range(n)])
for k in range(60):                                           # the path worn from the gate to the plaza
    y = 0.5 + k * 0.25
    x = 0.6 * math.sin(y * 0.15)
    pl.face([(x - 1.6, y, 0.05), (x + 1.6, y, 0.05), (x + 1.6, y + 0.3, 0.05), (x - 1.6, y + 0.3, 0.05)])
pl.build('ground_lt', DUST_LT)
pd_.build('ground_dk', DUST_DK)
pe.build('ground_grass', '#a39c6c')
stones = Lumps()
for k in range(220):
    x, y = rr.uniform(PLAT[0] + 3, PLAT[1] - 3), rr.uniform(PLAT[2] + 2, PLAT[3] - 3)
    r_ = rr.uniform(0.04, 0.14)
    stones.add((x, y, r_ * 0.25), r_, (1.2, 1.0, 0.6), 700 + k, rr.uniform(0, 3))
stones.build('stones', '#a89c86')
weeds = Soup()
for k in range(500):
    if k % 2:                                                 # along the inside of the fence and round hut posts
        side = rr.randrange(4)
        x = (TX0 + 0.6, TX1 - 0.6, rr.uniform(TX0, TX1), rr.uniform(TX0, TX1))[side]
        y = (rr.uniform(TY0, TY1), rr.uniform(TY0, TY1), TY0 + 0.6, TY1 - 0.6)[side]
    else:
        x, y = rr.uniform(PLAT[0] + 1, PLAT[1] - 1), rr.uniform(PLAT[2] + 1, PLAT[3] - 1)
        if PLAZA[0] < x < PLAZA[1] and PLAZA[2] < y < PLAZA[3]:
            continue
    if abs(x) < 3 and y < 16:
        continue
    for b in range(3):
        an, h = rr.uniform(0, 6.28), rr.uniform(0.12, 0.38)
        weeds.face([(x - 0.03 * math.cos(an), y - 0.03 * math.sin(an), 0.0), (x + 0.03 * math.cos(an), y + 0.03 * math.sin(an), 0.0),
                    (x + rr.uniform(-0.12, 0.12), y + rr.uniform(-0.12, 0.12), h)])
weeds.build('weeds', '#8d9150')

# ================================================================ the volcano and the ranges, haze-pale
VX, VY, VH, VR = -150.0, 5600.0, 950.0, 1900.0
vv, vf = [], []
NS, NR_ = 64, 22
vr = random.Random(9)
for j in range(NR_ + 1):
    u = j / NR_
    r = VR * 1.45 * u
    for i in range(NS):
        a = 2 * math.pi * i / NS
        if u == 0:
            z = VH - 40
        else:
            rn = r / VR
            z = VH * max(0.0, 1 - rn) ** 1.65 + 60 * math.exp(-((rn - 1.05) / 0.3) ** 2) - (45 if rn < 0.025 else 0)
            z *= 1 + 0.05 * math.sin(7 * a + j) * min(1.0, rn * 3) + vr.uniform(-0.02, 0.02)   # gullies down the flanks
        vv.append((VX + r * math.cos(a), VY + r * math.sin(a), z - 25))
for j in range(NR_):
    for i in range(NS):
        a, b = j * NS + i, j * NS + (i + 1) % NS
        vf.append((a, b, b + NS, a + NS))
_vol = mesh_from('volcano', vv, vf, MTN)
if not VOLCANO:                                               # (ch 8 / ch 12: no such cone; built anyway, so rr is not disturbed)
    _vol.hide_render = True
    _vol.hide_viewport = True


def ranges(x, y):
    r = -12.0
    for cx, cy, sx, sy, h in ((-4200, 5200, 1700, 700, 420), (2600, 5000, 2200, 800, 520), (5200, 4200, 1800, 900, 380), (-6200, 4300, 1500, 900, 300),
                              (900, 6200, 2500, 900, 600), (7200, 2600, 1500, 1500, 360), (-7000, 1800, 1600, 1300, 280)):
        r += h * math.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
    return r + 18 * math.sin(x * 0.003) * math.sin(y * 0.004)


ground_nu('ranges', [-10000 + 500 * i for i in range(41)], [1500 + 400 * j for j in range(15)], ranges, RANGE, seed=11, jit=0.3)

# ================================================================ trees: coconut palms, bananas, a mango, far groves
ptr = [Soup(), Soup(), Soup()]                                # (ep3: the third is the charred lower trunk)
pf = [Soup(), Soup(), Soup(), Soup()]                         # (ep3: the fourth, singed brown fronds)
nuts = Lumps()
PALM_TOPS = []


MOUNDS = Lumps()


def coco_palm(x, y, h, seed, lean=None, L=3.8, n=14, far=False, z0=None):
    rp = random.Random(seed)
    z0 = Hgt(x, y) if z0 is None else z0
    if z0 < 0.0 and not (abs(x) > WATER_R or abs(y) > WATER_R):          # out in the paddies: on a little island of earth
        MOUNDS.add((x, y, WATER_Z), 1.6 if far else 1.3, (1.3, 1.3, 0.35), seed)
        z0 = WATER_Z + 0.35
    z0 -= 0.15
    a = rp.uniform(0, 6.283)
    lean = rp.uniform(0.06, 0.2) if lean is None else lean
    dvec = Vector((math.cos(a), math.sin(a), 0))
    P_ = lambda s: Vector((x, y, z0 + h * s)) + dvec * (lean * h * s ** 1.7)
    segs = 4 if far else 7
    singe = BURNED and not far and near_hut(x, y) < 20.0
    for k in range(segs):                                     # a slender grey trunk, curving, ringed (bands of two greys)
        s0, s1 = k / segs, (k + 1) / segs
        S_ = ptr[2] if (BURNED and not far and h * s0 < 3.0 and near_hut(x, y) < 60) else ptr[k % 2]   # (the lower 3 m darkened)
        S_.tube(P_(s0), P_(s1), 0.2 - 0.06 * s0, n=5 if far else 6, r1=0.2 - 0.06 * s1)
    top = P_(1.0)
    PALM_TOPS.append((top.copy(), L))
    if singe:                                                 # the crown cut to 5-7 brown fronds hanging down (own random)
        rq = random.Random(seed * 31 + 7)
        for k in range(rq.randint(5, 7)):
            ang = 6.283 * k / 6 + rq.uniform(-0.4, 0.4)
            ca, sa = math.cos(ang), math.sin(ang)
            Lk, S = L * rq.uniform(0.7, 1.0), pf[3]
            a_ = len(S.v)
            for i in range(7):
                s = i / 6
                px, pz = Lk * 0.35 * s, -Lk * (0.15 * s + 0.85 * s * s)
                w = (0.3 * math.sin(math.pi * min(1, s * 1.1)) + 0.02) * (1.0 if i % 2 else 0.45)
                for dy, dz in ((-w, 0.05), (0.0, 0.0), (w, 0.05)):
                    S.v.append((top.x + px * ca - dy * sa, top.y + px * sa + dy * ca, top.z + pz + dz))
            for i in range(6):
                b = a_ + i * 3
                S.f += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]
        return
    for k in range(n):
        ang = 6.283 * k / n + rp.uniform(-0.25, 0.25)
        up = rp.uniform(-0.45, 0.6)
        ca, sa = math.cos(ang), math.sin(ang)
        Lk = L * rp.uniform(0.8, 1.1)
        S = pf[2] if (not far and rp.random() < 0.08) else pf[k % 2]   # now and then a dead brown frond
        if S is pf[2]:
            up = -1.2
        a_ = len(S.v)
        seg = 4 if far else 7
        for i in range(seg + 1):
            s = i / seg
            px, pz = Lk * s, Lk * (up * s - 0.72 * s * s)
            w = (0.48 * math.sin(math.pi * min(1, s * 1.08)) + 0.03) * (1.0 if i % 2 else 0.7)   # (a toothed edge: the leaflets)
            for dy, dz in ((-w, -0.35 * w), (0.0, 0.06), (w, -0.35 * w)):
                S.v.append((top.x + px * ca - dy * sa, top.y + px * sa + dy * ca, top.z + pz + dz))
        for i in range(seg):
            b = a_ + i * 3
            S.f += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]
    if not far:
        for k in range(rp.randint(3, 7)):                     # coconuts under the crown
            an = rp.uniform(0, 6.28)
            nuts.add((top.x + 0.24 * math.cos(an), top.y + 0.24 * math.sin(an), top.z - 0.25 - rp.uniform(0, 0.2)), 0.14, (1, 1, 1.1), 9000 + seed * 10 + k)


bstem, bleaf = Soup(), [Soup(), Soup(), Soup()]
bleaf_b = [Soup(), Soup(), Soup()]                            # (ep3: the burned, browned leaves)
BAN_TOPS = []


def banana(x, y, h, seed, z0=None, burn=None):
    rb = random.Random(seed)
    burn = (BURNED and near_hut(x, y) < 15.0) if burn is None else burn
    rt = random.Random(seed * 17 + 3)                         # (the burned tatters: their own random)
    z0 = Hgt(x, y) if z0 is None else z0
    top = Vector((x + rb.uniform(-0.1, 0.1), y + rb.uniform(-0.1, 0.1), z0 + h * 0.58))
    bstem.tube((x, y, z0 - 0.05), top, 0.13, n=6, r1=0.09)
    for k in range(rb.randint(6, 9)):
        a = 6.283 * k / 7 + rb.uniform(-0.3, 0.3)
        L = h * rb.uniform(0.55, 0.8)
        up = rb.uniform(0.5, 1.4)
        droop = rb.uniform(0.7, 1.4)
        ca, sa = math.cos(a), math.sin(a)
        base = top + Vector((0, 0, rb.uniform(-0.2, 0.15)))
        BAN_TOPS.append((base.copy(), L))
        S = bleaf[k % 3]
        if burn:                                              # browned, drooped 40-70 deg, tattered; one in three gone
            if rt.random() < 0.33:
                continue
            if rt.random() < 0.4:                             # (more gone: a burned plant is a stem with a few hanging rags)
                continue
            up, droop, S = rt.uniform(0.6, 1.1), droop + rt.uniform(2.2, 3.2), bleaf_b[k % 3]
            L *= rt.uniform(0.45, 0.7)
        a_ = len(S.v)
        seg = 7
        torn = rb.random() < 0.5
        for i in range(seg + 1):
            s = i / seg
            px, pz = L * (0.25 + 0.75 * s), L * (0.25 * up + up * 0.75 * s - droop * s * s)
            w = 0.36 * math.sin(math.pi * min(1.0, 0.12 + s * 0.95)) ** 0.6 * (h / 3.0)
            for dy, dz in ((-w, -0.25 * w), (0.0, 0.04), (w, -0.25 * w)):
                S.v.append((base.x + px * ca - dy * sa, base.y + px * sa + dy * ca, base.z + pz + dz))
        bs_ = base + Vector((0, 0, 0))
        bstem.tube(bs_, bs_ + Vector((ca, sa, 0)) * L * 0.27 + Vector((0, 0, 0.25 * up * L)), 0.03, n=3)   # the petiole
        for i in range(seg):
            b = a_ + i * 3
            S.f.append((b, b + 3, b + 4, b + 1))
            if not ((torn or burn) and i % 2 and i > 2) and not (burn and i > 4 and rt.random() < 0.4):   # a leaf split by the wind
                S.f.append((b + 1, b + 4, b + 5, b + 2))
    if rb.random() < 0.4:                                     # a hanging bunch on its stalk
        bstem.tube(top, top + Vector((0.3, 0.1, -0.45)), 0.04, n=4)
        nuts.add((top.x + 0.32, top.y + 0.1, top.z - 0.65), 0.16, (1, 1, 1.5), 8000 + seed)


def mango(x, y, h, spread, seed):
    rm = random.Random(seed)
    cyl(f'mango_trunk{seed}', (x, y, -0.1), (x + 0.2, y, h * 0.45), 0.42, 0.3, '#5e4a3a' if not BURNED else '#2a2421', n=8)
    for k in range(5):
        a = 6.283 * k / 5 + rm.uniform(-0.3, 0.3)
        cyl(f'mango_limb{seed}_{k}', (x + 0.2, y, h * 0.4), (x + spread * 0.6 * math.cos(a), y + spread * 0.6 * math.sin(a), h * 0.62), 0.22, 0.08, '#5e4a3a' if not BURNED else '#2a2421', n=5)
    can = [Lumps(), Lumps(), Lumps()]
    for k in range(26):
        a, d = rm.uniform(0, 6.283), spread * math.sqrt(rm.random())
        can[k % 3].add((x + d * math.cos(a), y + d * math.sin(a), h * rm.uniform(0.62, 0.9) + 1.2 * (1 - d / spread)), rm.uniform(1.8, 2.8), (1.3, 1.3, 0.85), seed * 50 + k)
    for c in range(3):
        if BURNED:                                            # (burned: the canopy gone, the limbs charred)
            can[c].bm.free()
            continue
        can[c].build(f'mango_canopy{seed}_{c}', ('#3f5a2f', '#4a6534', '#557040')[c])


# palms in the town, round the huts and the church, the stockade's corners; outside on the dikes and the platform's edge
IN_PALMS = [(-14.0, 7.5, 13), (-27.0, 17.0, 15), (-19.0, 47.0, 14), (-29.0, 66.0, 16), (-8.0, 67.0, 13), (31.0, 51.0, 15), (39.0, 28.0, 14),
            (37.0, 64.0, 16), (-24.0, 33.0, 12), (27.0, 4.5, 13), (35.0, 6.0, 15), (2.0, 70.0, 15)]
OUT_PALMS = [(-22.0, -9.0, 14), (-37.0, -4.0, 16), (24.0, -8.5, 13), (49.0, 10.0, 15), (48.0, 44.0, 14), (-42.0, 36.0, 15), (-41.0, 74.0, 13),
             (50.0, 78.0, 16), (16.0, 82.0, 14), (-12.0, 82.0, 15), (-6.0, -14.0, 12)]
for k, (x, y, h) in enumerate(IN_PALMS + OUT_PALMS):
    if CH8V and (x, y) in ((-22.0, -9.0), (-14.0, 7.5)):     # (ch 8: they stood in front of the church tower from K)
        continue
    coco_palm(x, y, h, 40 + k, z0=0.0 if plat_d(x, y) < 1.0 else None)
for k in range(150):                                          # groves and lines of palms out on the plain and along far dikes
    a, d = rr.uniform(0, 6.283), rr.uniform(120, 1400)
    x, y = 10 + d * math.cos(a), 30 + d * math.sin(a)
    if road_d(x, y) < 12:
        continue
    for j in range(rr.randint(1, 6)):
        xx, yy = x + rr.uniform(-25, 25), y + rr.uniform(-25, 25)
        coco_palm(xx, yy, rr.uniform(10, 17), 400 + k * 7 + j, far=True, n=9, z0=FAR_Z if (abs(xx) > WATER_R or abs(yy) > WATER_R) else None)
for c in range(2):
    ptr[c].build(f'palm_trunk{c}', PALM_TRUNK[c])
ptr[2].build('palm_trunk_charred', '#3a3430')
for c in range(3):
    pf[c].build(f'palm_fronds{c}', (FROND[0], FROND[1], '#9a8458')[c])
pf[3].build('palm_fronds_singed', FROND_BURN)
BANANAS = [(-12.0, 10.5), (-13.2, 11.6), (-20.0, 25.5), (-30.0, 44.0), (-29.0, 45.5), (5.0, 58.5), (6.6, 59.4), (30.5, 44.0), (33.0, 43.5),
           (36.0, 40.0), (40.5, 15.0), (39.5, 13.4), (-16.0, 55.0), (24.5, 12.0), (19.0, 5.0), (-2.0, 48.0), (-25.5, 4.5),
           (47.0, 24.0), (47.8, 26.0), (-38.0, 20.0), (-38.6, 22.4), (8.0, -6.5), (-10.5, -6.8), (-11.8, -7.6)]
for k, (x, y) in enumerate(BANANAS):
    h_ = rr.uniform(2.6, 3.6)
    if CH8V and min(math.hypot(x - a, y - b) for _, a, b, _, _ in HERO) < 3.2:
        continue                                              # (inside a hero house's footprint)
    banana(x, y, h_, 600 + k)
bstem.build('banana_stems', '#7f8f4a')
for c in range(3):
    bleaf[c].build(f'banana_leaves{c}', BANANA[c])
    bleaf_b[c].build(f'banana_leaves_burned{c}', BAN_BURN[c])
nuts.build('coconuts', '#6b6a3a')
MOUNDS.build('palm_mounds', DIKE_TOP)
mango(-3.0, 33.5, 9.0, 5.5, 3)
far = [Lumps(), Lumps(), Lumps()]                             # tree lines and clumps far out on the plain (bamboo, mango, acacia)
for k in range(700):
    a, d = rr.uniform(0, 6.283), rr.uniform(WATER_R + 30, 3200)
    x, y = 10 + d * math.cos(a), 30 + d * math.sin(a)
    if road_d(x, y) < 15:
        continue
    for j in range(3):
        r_ = rr.uniform(3, 6)
        far[(k + j) % 3].add((x + rr.uniform(-6, 6), y + rr.uniform(-6, 6), FAR_Z + r_ * 0.55), r_, (1.3, 1.2, 0.7), 3000 + k * 3 + j, jit=0.25)
for k in range(45):                                           # and a few out among the paddies, on the dikes
    mx, my = DIKE_TOPS[rr.randrange(len(DIKE_TOPS))]
    if math.hypot(mx, my - 20) < 90 or road_d(mx, my) < 10:
        continue
    for j in range(3):
        r_ = rr.uniform(1.6, 2.8)
        far[(k + j) % 3].add((mx + rr.uniform(-2, 2), my + rr.uniform(-2, 2), r_ * 0.8 + 0.5 * j), r_, (1.2, 1.2, 0.85), 3900 + k * 3 + j, jit=0.25)
for c in range(3):
    far[c].build(f'far_trees{c}', TREE[c])

# ================================================================ the nipa huts (bahay kubo)
def wall_run(mb, axis, c, a0, a1, z0, z1, holes, r_, t=0.045):
    """a wall of woven bamboo panels (sawali): vertical strips of a few tones, cut round the openings"""
    n = max(2, int((a1 - a0) / 0.5))
    da = (a1 - a0) / n
    for k in range(n):
        s0, s1 = a0 + k * da, a0 + (k + 1) * da
        mid = (s0 + s1) / 2
        col = SAWALI[r_.randrange(len(SAWALI))]
        segs = [(z0, z1)]
        for (h0, h1, hz0, hz1) in holes:
            if h0 < mid < h1:
                segs = [(z0, hz0), (hz1, z1)]
        for (za, zb) in segs:
            if zb - za > 0.02:
                if axis == 'x':
                    mb.box(s0 + 0.006, c - t, za, s1 - 0.006, c + t, zb, col)
                else:
                    mb.box(c - t, s0 + 0.006, za, c + t, s1 - 0.006, zb, col)


def hut_mesh(name, seed, w, d, fl, porch=False):
    """a house on stilts: posts, a slatted floor, sawali walls with a door and propped window shutters, a steep thatch,
    a bamboo ladder to the door; its front faces -y"""
    r2 = random.Random(seed)
    mb = MB()
    wall = 1.95
    ze = fl + wall
    zr = ze + d * 0.62 + r2.uniform(-0.1, 0.25)
    for ix in (-1, 0, 1):
        for iy in (-1, 0, 1):
            x, y = ix * (w / 2 - 0.08), iy * (d / 2 - 0.08)
            corner = ix != 0 and iy != 0
            mb.cyl((x + r2.uniform(-0.04, 0.04), y + r2.uniform(-0.04, 0.04), -0.15), (x, y, ze if corner else fl), 0.085, 0.07, STILT, n=6)
    for k in range(5):                                        # the floor's joists, and the floor
        y = -d / 2 + k * d / 4
        mb.box(-w / 2 - 0.18, y - 0.05, fl - 0.3, w / 2 + 0.18, y + 0.05, fl - 0.16, STILT)
    mb.box(-w / 2 - 0.12, -d / 2 - 0.12, fl - 0.16, w / 2 + 0.12, d / 2 + 0.12, fl, FLOORC)
    mb.box(-w / 2 + 0.08, -d / 2 + 0.08, fl, w / 2 - 0.08, d / 2 - 0.08, ze, DARK)        # the dark inside
    dx = r2.uniform(-0.25, 0.35) * w / 2                      # the door, off centre; a wide window beside it
    door = (dx - 0.42, dx + 0.42, fl + 0.02, fl + 1.75)
    wx0 = -w / 2 + 0.35 if dx > 0 else dx + 0.65
    wx1 = dx - 0.65 if dx > 0 else w / 2 - 0.35
    win = (wx0, wx1, fl + 0.75, fl + 1.45)
    wall_run(mb, 'x', -d / 2, -w / 2, w / 2, fl, ze, [door, win], r2)
    wall_run(mb, 'x', d / 2, -w / 2, w / 2, fl, ze, [], r2)
    side_win = (-d * 0.25, d * 0.25, fl + 0.75, fl + 1.45)
    wall_run(mb, 'y', -w / 2, -d / 2, d / 2, fl, ze, [side_win], r2)
    wall_run(mb, 'y', w / 2, -d / 2, d / 2, fl, ze, [side_win] if r2.random() < 0.6 else [], r2)
    for z in (fl + 0.06, fl + 0.72, ze - 0.06):               # bamboo rails round the walls
        for (a, b) in (((-w / 2 - 0.06, -d / 2 - 0.06), (w / 2 + 0.06, -d / 2 - 0.06)), ((-w / 2 - 0.06, d / 2 + 0.06), (w / 2 + 0.06, d / 2 + 0.06)),
                       ((-w / 2 - 0.06, -d / 2 - 0.06), (-w / 2 - 0.06, d / 2 + 0.06)), ((w / 2 + 0.06, -d / 2 - 0.06), (w / 2 + 0.06, d / 2 + 0.06))):
            mb.cyl((a[0], a[1], z), (b[0], b[1], z), 0.04, 0.04, BAMBOO[1], n=5)
    # the shutters: woven panels hinged at the top of the window and propped out on a stick (tukod)
    for (x0, x1, y_, out) in ((win[0], win[1], -d / 2 - 0.06, -1),):
        ang = math.radians(r2.uniform(35, 55))
        dz, dy = 0.75 * math.cos(ang), 0.75 * math.sin(ang)
        mb.poly([(x0, y_, win[3] + 0.06), (x1, y_, win[3] + 0.06), (x1, y_ + out * dy, win[3] + 0.06 - dz), (x0, y_ + out * dy, win[3] + 0.06 - dz)],
                [(0, 1, 2, 3), (3, 2, 1, 0)], SAWALI[2])
        mb.cyl(((x0 + x1) / 2, y_, win[2]), ((x0 + x1) / 2, y_ + out * dy, win[3] + 0.06 - dz), 0.02, 0.02, STILT, n=3)
    for sx in (-1, 1):
        if sx == 1 or r2.random() < 0.5:
            x_ = sx * (w / 2 + 0.06)
            ang = math.radians(r2.uniform(35, 55))
            dz, dx_ = 0.7 * math.cos(ang), 0.7 * math.sin(ang)
            mb.poly([(x_, side_win[0], side_win[3] + 0.06), (x_, side_win[1], side_win[3] + 0.06), (x_ + sx * dx_, side_win[1], side_win[3] + 0.06 - dz),
                     (x_ + sx * dx_, side_win[0], side_win[3] + 0.06 - dz)], [(0, 1, 2, 3), (3, 2, 1, 0)], SAWALI[3])
    # the roof: steep thatch, ridge along x, deep eaves
    thatch(mb, -w / 2, w / 2, -d / 2, d / 2, ze, zr, over=0.62, layers=4, cols=THATCH, seed=seed, ridge='x', strip=0.21, rag=0.16,
           core=SAWALI[3], lift=0.06, capcol='#8f7a4c')
    # the ladder up to the door
    for s in (-0.28, 0.28):
        mb.cyl((dx + s, -d / 2 - 1.35, -0.05), (dx + s, -d / 2 - 0.12, fl + 0.05), 0.045, 0.04, BAMBOO[0], n=5)
    for k in range(5):
        u = (k + 0.8) / 6
        mb.cyl((dx - 0.3, -d / 2 - 1.35 + 1.23 * u, fl * u), (dx + 0.3, -d / 2 - 1.35 + 1.23 * u, fl * u), 0.03, 0.03, BAMBOO[2], n=4)
    if porch:                                                 # an open slatted platform (batalan) at the side, jars on it
        px0, px1 = w / 2 + 0.1, w / 2 + 1.7
        for (x, y) in ((px1, -d / 2 + 0.2), (px1, 0.4), (px0 + 0.1, -d / 2 + 0.2)):
            mb.cyl((x, y, -0.1), (x, y, fl - 0.3), 0.06, 0.055, STILT, n=5)
        for k in range(9):
            y = -d / 2 + 0.15 + k * 0.08 * (d / 2) / 0.8
            mb.box(px0, -d / 2 + 0.1 + k * 0.28, fl - 0.42, px1 + 0.1, -d / 2 + 0.3 + k * 0.28, fl - 0.34, BAMBOO[k % 3])
        mb.cyl((px1 - 0.4, -d / 2 + 0.6, fl - 0.34), (px1 - 0.4, -d / 2 + 0.6, fl + 0.1), 0.2, 0.14, '#8a5a3c', n=7)
        mb.cyl((px1 - 0.9, -d / 2 + 1.0, fl - 0.34), (px1 - 0.9, -d / 2 + 1.0, fl - 0.05), 0.16, 0.12, '#9a6a48', n=7)
    for k in range(r2.randint(1, 3)):                         # things kept under the house: jars, firewood
        x, y = r2.uniform(-w / 2 + 0.5, w / 2 - 0.5), r2.uniform(-d / 2 + 0.6, d / 2 - 0.4)
        if r2.random() < 0.5:
            mb.cyl((x, y, 0), (x, y, 0.55), 0.24, 0.18, '#8a5a3c', n=7)
        else:
            for i in range(4):
                mb.cyl((x - 0.5, y + i * 0.09, 0.06 + 0.04 * (i % 2)), (x + 0.6, y + i * 0.08, 0.07), 0.04, 0.035, '#7a6a52', n=4)
    ob = mb.build(name)
    ob.hide_render = True
    ob['dims'] = (w, d, fl, ze, zr)                             # (ep3: the burned treatment and the stone steps read these)
    ob['dx'] = dx
    ob['porch'] = porch
    return ob


HUT_T = [hut_mesh('hut_t0', 200, 4.0, 4.6, 1.55, porch=True), hut_mesh('hut_t1', 201, 3.6, 4.2, 1.45),
         hut_mesh('hut_t2', 202, 4.6, 5.2, 1.65), hut_mesh('hut_t3', 203, 3.8, 4.4, 1.5, porch=True)]
for h_ in HUT_T:
    h_.location = (0, 0, -500)                                # (the templates kept out of every view)
# (HUTS, HERO and SITES are defined with the ground, above)
HUT_INST = []                                                 # (name, x, y, z, face, template index, scale)
for k, (x, y, face) in enumerate(HUTS):
    t_ = HUT_T[(k * 3 + 1) % 4]
    s_ = (rr.uniform(0.92, 1.08), rr.uniform(0.92, 1.08), rr.uniform(0.95, 1.06))
    if CH8V and k == 0:                                       # (removed for the ch 8 view; rr consumed all the same)
        continue
    HUT_INST.append((f'hut{k}', x, y, Hgt(x, y) if plat_d(x, y) > 0 else 0.0, face, (k * 3 + 1) % 4, s_))
for nm, x, y, ti, face in HERO:
    HUT_INST.append((nm, x, y, 0.0, face, ti, (1.0, 1.0, 1.0)))
if not BURNED:
    for nm, x, y, z, face, ti, s_ in HUT_INST:
        inst(HUT_T[ti], nm, (x, y, z), math.radians(-face) + math.pi, s_)
        # (the template's front faces -y; turned so it faces the bearing `face`)
exec(compile(open(os.path.join(HERE, 'ph_town3_ch8.py'), encoding='utf-8').read(), os.path.join(HERE, 'ph_town3_ch8.py'), 'exec'))
WL = {'__name__': 'walk_lock'}                                 # (ep3 FIXES_V2 #16: stride-locked walks, installed last)
exec(compile(open(os.path.join(HERE, 'walk_lock.py'), encoding='utf-8').read(), os.path.join(HERE, 'walk_lock.py'), 'exec'), WL)

# ---- small things of living in the yards: drying racks, jars, firewood, a cart, a well, the plaza cross
mb = MB()
for k, (x, y, face) in enumerate(HUTS):
    rk = random.Random(500 + k)
    fx, fy = math.sin(math.radians(face)), math.cos(math.radians(face))
    px, py = x + fx * 3.2 + fy * 2.4 + rk.uniform(-0.6, 0.6), y + fy * 3.2 - fx * 2.4 + rk.uniform(-0.6, 0.6)
    kind = k % 4
    if (CH8V and k == 0) or (BURNED and kind in (1, 2)):
        continue
    if kind == 0:                                             # a clay jar (banga) and a basket
        mb.cyl((px, py, 0), (px, py, 0.5), 0.22, 0.26, '#a8643f' if not BURNED else '#4a3f38', n=8)
        mb.cyl((px, py, 0.5), (px, py, 0.62), 0.26, 0.12, '#a8643f' if not BURNED else '#4a3f38', n=8)
        mb.cyl((px + 0.6, py + 0.2, 0), (px + 0.6, py + 0.2, 0.28), 0.22, 0.26, '#b89a5a', n=8)
    elif kind == 1:                                           # a rack of bamboo with mats drying
        for s in (-0.9, 0.9):
            mb.cyl((px + s, py, 0), (px + s, py, 1.1), 0.035, 0.03, BAMBOO[1], n=4)
        mb.cyl((px - 0.95, py, 1.08), (px + 0.95, py, 1.08), 0.03, 0.03, BAMBOO[0], n=4)
        mb.poly([(px - 0.8, py, 1.08), (px + 0.8, py, 1.08), (px + 0.8, py + 0.1, 0.3), (px - 0.8, py + 0.1, 0.3)], [(0, 1, 2, 3), (3, 2, 1, 0)], '#c9b07a')
    elif kind == 2:                                           # a stack of firewood
        for i in range(8):
            mb.cyl((px - 0.6, py + (i % 4) * 0.12, 0.06 + 0.11 * (i // 4)), (px + 0.6, py + (i % 4) * 0.12, 0.06 + 0.11 * (i // 4)), 0.055, 0.05, '#7a6a52', n=5)
    else:                                                     # a mortar for pounding rice (lusong) and its pestle
        mb.cyl((px, py, 0), (px, py, 0.55), 0.3, 0.34, '#6e5438', n=8)
        mb.cyl((px, py, 0.55), (px, py, 0.57), 0.28, 0.28, '#3a3027', n=8)
        mb.cyl((px + 0.25, py, 0.4), (px + 0.35, py + 0.1, 2.0), 0.05, 0.05, '#8a7050', n=5)
# a two-wheeled cart (kariton) by the plaza, its shafts down
CRX, CRY = 27.5, 17.0
mb.box(CRX - 0.8, CRY - 1.2, 0.75, CRX + 0.8, CRY + 1.2, 0.85, TIMBER)
for s in (-0.8, 0.8):
    mb.box(CRX + s - 0.04, CRY - 1.2, 0.85, CRX + s + 0.04, CRY + 1.2, 1.25, TIMBER_DK)
    mb.cyl((CRX + s * 0.55, CRY - 1.2, 0.8), (CRX + s * 0.4, CRY - 3.8, 0.05), 0.05, 0.04, TIMBER, n=5)
for s in (-1, 1):
    mb.cyl((CRX + s * 0.95, CRY, 0.62), (CRX + s * 1.05, CRY, 0.62), 0.62, 0.62, '#6e5438', n=14)
# the well in the plaza: a ring of stone and a bamboo sweep
WEX, WEY = 22.0, 27.0
mb.cyl((WEX, WEY, 0), (WEX, WEY, 0.8), 0.9, 0.9, STONE, n=12)
mb.cyl((WEX, WEY, 0.8), (WEX, WEY, 0.84), 0.6, 0.6, DARK, n=12)
if not CH8V:                                                  # (the well sweep: not in the ch 8 view)
    mb.cyl((WEX + 1.3, WEY, 0), (WEX + 1.3, WEY, 2.2), 0.08, 0.07, TIMBER_DK, n=5)
    mb.cyl((WEX + 3.0, WEY + 0.2, 0.9), (WEX - 0.2, WEY, 3.0), 0.05, 0.04, BAMBOO[0], n=5)
# the plaza cross: a stone base and a timber cross
mb.box(CX - 1.0, 31.0, 0, CX + 1.0, 33.0, 0.5, STONE)
mb.box(CX - 0.7, 31.3, 0.5, CX + 0.7, 32.7, 0.95, STONE)
mb.box(CX - 0.1, 31.9, 0.95, CX + 0.1, 32.1, 4.2, TIMBER_DK)
mb.box(CX - 0.75, 31.9, 3.3, CX + 0.75, 32.1, 3.5, TIMBER_DK)
mb.build('props')

# ================================================================ the church
ch = MB()
CW, CL, CHH = 13.0, 30.0, 10.0                                # nave width, length, wall height
X0, X1 = CX - CW / 2, CX + CW / 2
# the nave and its buttresses (thick, sloped, against earthquakes)
if not BURNED:
    ch.box(X0, FY + 0.4, 0, X1, FY + CL, CHH - 0.4, WHITE)
else:                                                         # (burned: the nave is a shell, open to the sky; a dark floor of fallen roof)
    for (a0, b0, a1, b1) in ((X0, FY + 0.4, X0 + 0.9, FY + CL), (X1 - 0.9, FY + 0.4, X1, FY + CL), (X0, FY + CL - 0.9, X1, FY + CL)):
        ch.box(a0, b0, 0, a1, b1, CHH - 0.4, WHITE)
    ch.box(X0 + 0.9, FY + 0.4, 0, X1 - 0.9, FY + CL - 0.9, 0.5, '#3a3430')
ch.box(X0 - 0.12, FY + 0.4, CHH - 0.6, X1 + 0.12, FY + CL, CHH - 0.3, WHITE_LT)
for k in range(5):
    by = FY + 5.0 + k * 6.0
    for sx in (-1, 1):
        xw = X0 if sx < 0 else X1
        ch.prism_y([(xw, 0), (xw + sx * 2.0, 0), (xw + sx * 0.45, CHH - 1.4), (xw, CHH - 1.0)], by - 0.65, by + 0.65, WHITE if k % 2 else WHITE_LT)
    for sx in (-1, 1):                                        # small high windows between them
        xw = (X0 - 0.03) if sx < 0 else (X1 + 0.03)
        ch.box(xw - 0.02, by + 2.4, 6.2, xw + 0.02, by + 3.4, 7.8, DARK)
if not BURNED:
    thatch(ch, FY + 0.2, FY + CL, X0 - 0.1, X1 + 0.1, CHH - 0.4, CHH + 4.4, over=0.55, layers=7, cols=TILE, seed=77, strip=0.48, rag=0.01,
           core=TILE_DK, lift=0.03, ridge='y', capcol=TILE_DK)
else:                                                         # the southern two-fifths still tiled, blackened; the rest burned open
    thatch(ch, FY + 0.2, FY + 0.4 * CL, X0 - 0.1, X1 + 0.1, CHH - 0.4, CHH + 4.4, over=0.55, layers=7,
           cols=['#4a3a34', '#3c302b', '#5a4840', '#352a26'], seed=77, strip=0.48, rag=0.05, core=None, lift=0.03, ridge='y', capcol='#2b2826')
# the facade: a tall front, two tiers of pilasters and cornices, a stepped and scrolled pediment
FT = 1.1                                                      # its thickness, standing proud of the nave
FW = CW / 2 + 0.6
ch.box(CX - FW, FY - FT, 0, CX + FW, FY + 0.4, CHH, WHITE)
ped = [(-FW, CHH), (-FW + 1.4, CHH), (-FW + 1.4, CHH + 0.9), (-4.4, CHH + 1.5), (-3.6, CHH + 2.6), (-2.5, CHH + 3.0), (-2.2, CHH + 4.2),
       (-1.2, CHH + 4.5), (-0.7, CHH + 5.3), (0.0, CHH + 5.6)]
ped = ped + [(-x, z) for x, z in reversed(ped[:-1])]
ch.prism_y([(CX + x, z) for x, z in ped], FY - FT + 0.15, FY + 0.4, WHITE)
for z0, z1, out in ((CHH - 0.25, CHH + 0.2, 0.45), (5.6, 6.0, 0.35), (0.0, 0.7, 0.2)):      # cornices and the plinth
    ch.box(CX - FW - out * 0.6, FY - FT - out, z0, CX + FW + out * 0.6, FY + 0.4, z1, WHITE_LT if z0 > 1 else STONE)
for x in (-FW + 0.45, -2.6, 2.6, FW - 0.45):                  # pilasters, lower and upper tiers
    ch.box(CX + x - 0.45, FY - FT - 0.28, 0.7, CX + x + 0.45, FY - FT, 5.6, WHITE_LT)
    if abs(x) < 3:
        ch.box(CX + x - 0.38, FY - FT - 0.24, 6.0, CX + x + 0.38, FY - FT, CHH - 0.25, WHITE_LT)
    else:
        ch.box(CX + x - 0.38, FY - FT - 0.24, 6.0, CX + x + 0.38, FY - FT, CHH - 0.25, WHITE)
    ch.box(CX + x - 0.55, FY - FT - 0.34, 5.35, CX + x + 0.55, FY - FT, 5.6, WHITE_LT)    # capitals


def arch_pts(x0, x1, z0, zs, n=10):
    """a round-headed opening: straight jambs from z0 to zs, a semicircle on top"""
    r = (x1 - x0) / 2
    pts = [(x0, z0), (x1, z0), (x1, zs)]
    for k in range(1, n):
        a = math.pi * k / n
        pts.append(((x0 + x1) / 2 + r * math.cos(a), zs + r * math.sin(a)))
    pts.append((x0, zs))
    return pts


yfront = FY - FT
ch.prism_y([(CX + x, z) for x, z in arch_pts(-1.75, 1.75, 0.7, 3.9)], yfront - 0.08, yfront + 0.02, STONE)        # the door's stone frame
if BURNED:                                                    # the door burned out: an empty dark opening
    ch.prism_y([(CX + x, z) for x, z in arch_pts(-1.35, 1.35, 0.7, 3.7)], yfront - 0.12, yfront - 0.06, '#151312')
else:
    ch.prism_y([(CX + x, z) for x, z in arch_pts(-1.35, 1.35, 0.7, 3.7)], yfront - 0.12, yfront - 0.06, '#5a4232')     # the door
    ch.box(CX - 0.03, yfront - 0.14, 0.7, CX + 0.03, yfront - 0.1, 4.9, '#3f2f24')
    for k in range(6):                                        # studs on the door leaves
        for sx in (-1, 1):
            ch.box(CX + sx * 0.7 - 0.05, yfront - 0.15, 1.2 + k * 0.55, CX + sx * 0.7 + 0.05, yfront - 0.11, 1.28 + k * 0.55, '#3f2f24')
ch.prism_y([(CX + x, z) for x, z in arch_pts(-0.75, 0.75, 6.6, 8.1)], yfront - 0.06, yfront + 0.02, DARK)          # the choir window
ch.prism_y([(CX + x, z) for x, z in arch_pts(-0.95, 0.95, 6.45, 8.1)], yfront - 0.03, yfront + 0.02, STONE)
for sx in (-1, 1):                                            # niches for saints, and a small window over each
    ch.prism_y([(CX + sx * 4.5 + x, z) for x, z in arch_pts(-0.5, 0.5, 1.6, 3.0)], yfront - 0.05, yfront + 0.02, '#9f998b')
    ch.prism_y([(CX + sx * 4.5 + x, z) for x, z in arch_pts(-0.32, 0.32, 6.9, 7.8)], yfront - 0.05, yfront + 0.02, DARK)
oc = [(CX + 0.6 * math.cos(6.283 * k / 14), CHH + 2.25 + 0.6 * math.sin(6.283 * k / 14)) for k in range(14)]     # the oculus in the pediment
ch.prism_y(oc, yfront + 0.1, yfront + 0.2, DARK)
ch.box(CX - 0.07, yfront + 0.2, CHH + 5.5, CX + 0.07, yfront + 0.4, CHH + 7.2, '#3a3632')                     # the cross
ch.box(CX - 0.45, yfront + 0.2, CHH + 6.5, CX + 0.45, yfront + 0.4, CHH + 6.65, '#3a3632')
for k in range(3):                                            # steps
    ch.box(CX - 3.2 + k * 0.4, yfront - 2.4 + k * 0.7, 0, CX + 3.2 - k * 0.4, yfront, 0.2 * (k + 1), STONE)
# the bell tower on the east of the facade: four stages, belfry openings with bells, a tiled cap, a cross
BX0, BX1, BY0 = X1 + 0.6, X1 + 6.0, FY - FT - 0.4
BY1 = BY0 + (BX1 - BX0)
ch.box(BX0, BY0, 0, BX1, BY1, CHH + 0.3, WHITE)
ch.box(BX0 - 0.15, BY0 - 0.15, 0, BX1 + 0.15, BY1 + 0.15, 0.8, STONE)
STG = [(CHH + 0.3, CHH + 0.75, 0.25, WHITE_LT), (CHH + 0.75, CHH + 5.4, -0.35, WHITE), (CHH + 5.4, CHH + 5.85, -0.1, WHITE_LT),
       (CHH + 5.85, CHH + 9.4, -0.8, WHITE), (CHH + 9.4, CHH + 9.8, -0.6, WHITE_LT)]
for z0, z1, g, col in STG:                                    # (g: how far each stage stands out from the body, negative = set in)
    ch.box(BX0 - g, BY0 - g, z0, BX1 + g, BY1 + g, z1, col)
BCX, BCY = (BX0 + BX1) / 2, (BY0 + BY1) / 2
for (z0, zs, hw, ins) in ((CHH + 1.6, CHH + 3.8, 0.75, 0.35), (CHH + 6.5, CHH + 8.2, 0.55, 0.8)):
    half = (BX1 - BX0) / 2 - ins
    for face in range(4):                                     # an arched opening on each face, a bell hanging in it
        ang = face * math.pi / 2
        R_ = Matrix.Rotation(ang, 3, 'Z')
        pts2 = arch_pts(-hw, hw, z0, zs)
        poly = [tuple(Vector((BCX, BCY, 0)) + R_ @ Vector((u, -half - 0.03, z))) for u, z in pts2]
        ch.poly(poly, [tuple(range(len(poly)))[::-1]], DARK)
    bsz = 0.5 if z0 < CHH + 3 else 0.36                      # a bell in the south and the west opening, half out of the dark
    ico(f'bell_s{int(z0)}', (BCX, BCY - half - 0.02, zs - 0.15), bsz, '#6b5a3a', 1, (0.8, 0.35, 1.0))
    ico(f'bell_w{int(z0)}', (BCX - half - 0.02, BCY, zs - 0.15), bsz * 0.85, '#6b5a3a', 1, (0.35, 0.8, 1.0))
TZ = CHH + 9.8
for (ax, ay, bx, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
    e = (BX1 - BX0) / 2 - 0.3
    ch.poly([(BCX + ax * e, BCY + ay * e, TZ), (BCX + bx * e, BCY + by * e, TZ), (BCX, BCY, TZ + 3.0)], [(0, 1, 2)], TILE[(ax > 0) + (ay > 0)] if not BURNED else ('#5a4a44', '#4e403b', '#5e4c45', '#4a3d38')[(ax > 0) + (ay > 0)])
ch.box(BCX - 0.06, BCY - 0.06, TZ + 2.9, BCX + 0.06, BCY + 0.06, TZ + 4.4, '#3a3632')
ch.box(BCX - 0.4, BCY - 0.06, TZ + 3.8, BCX + 0.4, BCY + 0.06, TZ + 3.92, '#3a3632')
# the convento / sacristy behind the tower: lower, whitewashed, a tiled roof, shuttered windows
KX0, KX1, KY0, KY1 = X1 + 0.6, X1 + 12.0, FY + 6.0, FY + 21.0
ch.box(KX0, KY0, 0, KX1, KY1, 6.2, WHITE)
ch.box(KX0 - 0.1, KY0 - 0.1, 0, KX1 + 0.1, KY1 + 0.1, 0.7, STONE)
if not BURNED:
    thatch(ch, KY0, KY1, KX0, KX1, 6.2, 8.6, over=0.5, layers=5, cols=TILE, seed=78, strip=0.48, rag=0.01, core=TILE_DK, lift=0.03, ridge='y', capcol=TILE_DK)
for k in range(4):
    y = KY0 + 1.8 + k * 3.6
    ch.box(KX1 + 0.01, y, 3.2, KX1 + 0.05, y + 1.2, 5.0, '#6e5a44')
    ch.box(KX1 + 0.01, y, 0.9, KX1 + 0.05, y + 1.2, 2.4, '#3f4a44')
# weathering: grey streaks under the cornices and patches where the lime has fallen off the stone (as in the plate)
rw = random.Random(31)
for k in range(30):
    if k < 16:
        x = CX + rw.uniform(-FW + 0.3, FW - 0.3)
        z1 = rw.choice((CHH - 0.3, 5.5, CHH + 1.5))
        y_ = yfront - 0.012 + (0.15 if z1 > CHH else 0.0)
        z0 = z1 - rw.uniform(0.8, 2.6)
        w_ = rw.uniform(0.15, 0.5)
        if abs(x - CX) < 2.0 and z0 < 4.6:
            continue
        ch.poly([(x - w_, y_, z1), (x + w_, y_, z1), (x + w_ * 0.5, y_, z0), (x - w_ * 0.3, y_, z0 + 0.3)], [(0, 3, 2, 1)], STAIN)
    else:
        z1 = rw.uniform(1.0, CHH + 8.0)
        g_ = 0.0 if z1 < CHH + 0.3 else (0.35 if z1 < CHH + 5.4 else 0.8)
        x = rw.uniform(BX0 + g_ + 0.3, BX1 - g_ - 0.3)
        y_ = BY0 + g_ - 0.012
        w_ = rw.uniform(0.3, 0.9)
        h_ = rw.uniform(0.5, 1.8)
        col = STAIN if k % 3 else STONE
        n = 7
        ch.poly([(x + w_ * math.cos(6.283 * i / n) * rw.uniform(0.6, 1), y_, z1 + h_ * 0.5 * math.sin(6.283 * i / n) * rw.uniform(0.6, 1)) for i in range(n)],
                [tuple(range(n))[::-1]], col)
for k in range(8):                                            # bare stone low on the facade
    x = CX + rw.choice((-1, 1)) * rw.uniform(2.3, FW - 0.6)
    z = rw.uniform(0.9, 4.5)
    w_, h_ = rw.uniform(0.3, 0.8), rw.uniform(0.3, 0.7)
    n = 6
    ch.poly([(x + w_ * math.cos(6.283 * i / n) * rw.uniform(0.6, 1), yfront - 0.012, z + h_ * math.sin(6.283 * i / n) * rw.uniform(0.6, 1)) for i in range(n)],
            [tuple(range(n))[::-1]], STONE)
if BURNED:
    church_burn(ch)                                           # (ph_town3_ch8.py: soot tongues, eave bands, rafters)
ch.build('church')

# ================================================================ the stockade, the gate, the watchtower
FLAG_OB = None
if STOCKADE:
    poles = [Soup() for _ in BAMBOO]
    rails, knots = Soup(), Soup()
    rs = random.Random(41)
    GX = 2.2                                                  # the gate's half width
    for (a, b) in (((TX0, TY0), (-GX - 0.3, TY0)), ((GX + 0.3, TY0), (TX1, TY0)), ((TX1, TY0), (TX1, TY1)), ((TX1, TY1), (TX0, TY1)), ((TX0, TY1), (TX0, TY0))):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        L = (b - a).length
        u = (b - a).normalized()
        out = Vector((u.y, -u.x, 0))                          # the outside of the fence (the walk round is anticlockwise)
        n = int(L / 0.135)
        for k in range(n + 1):
            p = a + u * (L * k / n) + out * rs.uniform(-0.02, 0.02)
            h = 2.95 + rs.uniform(-0.25, 0.25) + 0.1 * math.sin(k * 0.7)
            r_ = rs.uniform(0.05, 0.068)
            poles[rs.randrange(len(BAMBOO))].tube((p.x, p.y, -0.2), (p.x + rs.uniform(-0.03, 0.03), p.y + rs.uniform(-0.03, 0.03), h), r_, n=5, r1=r_ * 0.9)
            if p.length < 18 or rs.random() < 0.08:           # the nodes of the canes, near the gate where they are seen
                for z in (0.45, 0.95, 1.45, 1.95, 2.45):
                    zz = z + rs.uniform(-0.12, 0.12)
                    knots.tube((p.x, p.y, zz - 0.02), (p.x, p.y, zz + 0.02), r_ * 1.15, n=5)
        nposts = int(L / 3.0)
        for k in range(nposts + 1):                           # the heavier posts and two rails, on the inside
            p = a + u * (L * k / nposts) - out * 0.14
            rails.tube((p.x, p.y, -0.2), (p.x, p.y, 2.7), 0.1, n=6)
        for z in (0.7, 2.25):
            rails.tube(a - out * 0.13 + Vector((0, 0, z)), b - out * 0.13 + Vector((0, 0, z)), 0.06, n=5)
    for c in range(len(BAMBOO)):
        poles[c].build(f'stockade{c}', BAMBOO[c])
    rails.build('stockade_rails', '#8a6f4a')
    knots.build('stockade_knots', '#9a7f4c')
    # the gate: two heavy posts, a lintel with a little thatched cap, two leaves of bamboo on timber frames;
    # the left leaf swung open inward, the right one shut
    gm = MB()
    for s in (-1, 1):
        gm.box(s * (GX + 0.3) - 0.18, -0.18, -0.2, s * (GX + 0.3) + 0.18, 0.18, 4.0, TIMBER_DK)
    gm.box(-GX - 0.9, -0.22, 3.6, GX + 0.9, 0.22, 3.92, TIMBER)
    gm.box(-GX - 0.6, -0.16, 3.25, GX + 0.6, 0.16, 3.45, TIMBER)
    thatch(gm, -GX - 0.9, GX + 0.9, -0.42, 0.42, 3.92, 4.3, over=0.15, layers=2, cols=THATCH, seed=91, ridge='x', strip=0.2, rag=0.12, core=SAWALI[3], lift=0.04)

    def leaf(hinge_x, sgn, ang):
        R_ = Matrix.Rotation(ang, 3, 'Z')
        h0 = Vector((hinge_x, 0.05, 0))
        T = lambda x, z: tuple(h0 + R_ @ Vector((sgn * x, 0, z)))
        W = GX - 0.05
        for z0 in (0.25, 1.4, 2.55):
            q = [T(0, z0), T(W, z0), T(W, z0 + 0.14), T(0, z0 + 0.14)]
            gm.poly(q + [tuple(Vector(v) + R_ @ Vector((0, 0.1, 0))) for v in q], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (3, 2, 6, 7)], TIMBER)
        for k in range(16):
            x = (k + 0.5) * W / 16
            gm.cyl(T(x, 0.05), T(x, 2.95 + 0.06 * math.sin(k * 1.7)), 0.06, 0.055, BAMBOO[k % 3], n=5)
        gm.cyl(T(0.1, 0.35), T(W - 0.1, 2.55), 0.06, 0.06, TIMBER, n=5)
    leaf(-GX, 1, math.radians(78))                            # open, into the town
    leaf(GX, -1, 0.0)                                         # shut
    gm.build('gate')
    # inside the wall: the camp. Lean-to shelters of thatch along the west fence for the families brought in
    lm = MB()
    for k in range(7):
        y0 = 14.0 + k * 6.6
        x0 = TX0 + 0.6
        for (y, h) in ((y0, 2.2), (y0 + 5.0, 2.2)):
            lm.cyl((x0 + 3.4, y, -0.05), (x0 + 3.4, y, 1.5), 0.05, 0.045, STILT, n=4)
            lm.cyl((x0 + 0.1, y, -0.05), (x0 + 0.1, y, 2.3), 0.05, 0.045, STILT, n=4)
        for L_ in range(3):
            t0, t1 = L_ / 3, (L_ + 1) / 3 + 0.08
            lm.poly([(x0 + 0.1 + 3.6 * t0, y0 - 0.3, 2.4 - 0.95 * t0), (x0 + 0.1 + 3.6 * t0, y0 + 5.3, 2.4 - 0.95 * t0),
                     (x0 + 0.1 + 3.6 * t1, y0 + 5.3, 2.4 - 0.95 * t1 - 0.05), (x0 + 0.1 + 3.6 * t1, y0 - 0.3, 2.4 - 0.95 * t1 - 0.05)],
                    [(0, 1, 2, 3), (3, 2, 1, 0)], THATCH[(k + L_) % 4])
        rl = random.Random(70 + k)
        for i in range(rl.randint(2, 4)):                     # bundles and mats under them
            bx_, by_ = x0 + rl.uniform(0.6, 2.8), y0 + rl.uniform(0.5, 4.5)
            if rl.random() < 0.5:
                lm.box(bx_ - 0.3, by_ - 0.22, 0, bx_ + 0.3, by_ + 0.22, 0.32, rl.choice(('#cfc6b0', '#b3aa92', '#a8836a')))
            else:
                lm.poly([(bx_ - 0.7, by_ - 0.9, 0.04), (bx_ + 0.7, by_ - 0.9, 0.04), (bx_ + 0.7, by_ + 0.9, 0.04), (bx_ - 0.7, by_ + 0.9, 0.04)], [(0, 1, 2, 3)], '#c9b07a')
    lm.build('leantos')
if TOWER:
    # the watchtower: four timber legs splayed, cross-braced, a planked platform and parapet, a thatched cap, a ladder,
    # and the flagpole rising from its corner
    tm = MB()
    TW = 1.4
    for sx in (-1, 1):
        for sy in (-1, 1):
            tm.cyl((TWX + sx * (TW + 0.45), TWY + sy * (TW + 0.45), -0.2), (TWX + sx * TW, TWY + sy * TW, TP + 2.3), 0.12, 0.09, TIMBER_DK, n=6)
    for (ax, ay, bx, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        for (za, zb) in ((0.4, 2.4), (2.4, 0.4), (2.6, 4.7), (4.7, 2.6)):
            ka, kb = 1 + 0.32 * (1 - za / TP), 1 + 0.32 * (1 - zb / TP)
            tm.cyl((TWX + ax * TW * ka, TWY + ay * TW * ka, za), (TWX + bx * TW * kb, TWY + by * TW * kb, zb), 0.045, 0.045, TIMBER, n=4)
        k2 = 1 + 0.32 * (1 - 2.5 / TP)
        tm.cyl((TWX + ax * TW * k2, TWY + ay * TW * k2, 2.5), (TWX + bx * TW * k2, TWY + by * TW * k2, 2.5), 0.055, 0.055, TIMBER_DK, n=4)
    tm.box(TWX - TW - 0.3, TWY - TW - 0.3, TP - 0.14, TWX + TW + 0.3, TWY + TW + 0.3, TP, TIMBER)
    for k in range(9):
        x = TWX - TW - 0.25 + k * (2 * TW + 0.5) / 8
        tm.box(x - 0.045, TWY - TW - 0.38, TP - 0.24, x + 0.045, TWY + TW + 0.38, TP - 0.14, TIMBER_DK)
    for (ax, ay, bx, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        for k in range(10):                                   # the parapet: bamboo, waist high
            u0 = (k + 0.5) / 10
            xa, ya = TWX + (ax + (bx - ax) * u0) * (TW + 0.25), TWY + (ay + (by - ay) * u0) * (TW + 0.25)
            tm.cyl((xa, ya, TP), (xa, ya, TP + 1.05 + 0.04 * math.sin(k * 2.1)), 0.06, 0.055, BAMBOO[k % 3], n=5)
        tm.cyl((TWX + ax * (TW + 0.27), TWY + ay * (TW + 0.27), TP + 1.0), (TWX + bx * (TW + 0.27), TWY + by * (TW + 0.27), TP + 1.0), 0.05, 0.05, TIMBER_DK, n=4)
        tm.cyl((TWX + ax * (TW + 0.27), TWY + ay * (TW + 0.27), TP + 0.45), (TWX + bx * (TW + 0.27), TWY + by * (TW + 0.27), TP + 0.45), 0.045, 0.045, TIMBER, n=4)
    for sx in (-1, 1):                                        # corner posts up to the roof
        for sy in (-1, 1):
            tm.cyl((TWX + sx * TW, TWY + sy * TW, TP), (TWX + sx * TW, TWY + sy * TW, TP + 2.35), 0.07, 0.06, TIMBER_DK, n=5)
    RZ = TP + 2.35                                            # the cap: a pyramid of thatch in three layers
    for L_ in range(3):
        k0, k1 = L_ / 3, (L_ + 1) / 3 + 0.07
        for (ax, ay, bx, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            e = TW + 0.85
            lf = 0.05 * (2 - L_)
            q = [(TWX + ax * e * (1 - k0), TWY + ay * e * (1 - k0), RZ + 2.0 * k0 + lf), (TWX + bx * e * (1 - k0), TWY + by * e * (1 - k0), RZ + 2.0 * k0 + lf),
                 (TWX + bx * e * (1 - k1), TWY + by * e * (1 - k1), RZ + 2.0 * k1 + lf), (TWX + ax * e * (1 - k1), TWY + ay * e * (1 - k1), RZ + 2.0 * k1 + lf)]
            tm.poly(q, [(0, 1, 2, 3), (3, 2, 1, 0)], THATCH[(L_ + (ax > 0)) % 4])
    tm.poly([(TWX - TW - 0.7, TWY - TW - 0.7, RZ - 0.03), (TWX + TW + 0.7, TWY - TW - 0.7, RZ - 0.03), (TWX + TW + 0.7, TWY + TW + 0.7, RZ - 0.03),
             (TWX - TW - 0.7, TWY + TW + 0.7, RZ - 0.03)], [(3, 2, 1, 0)], '#4a4234')
    for s in (-0.27, 0.27):                                   # the ladder up the back
        tm.cyl((TWX + s, TWY + TW + 1.6, -0.1), (TWX + s, TWY + TW + 0.32, TP), 0.045, 0.04, TIMBER_DK, n=4)
    for k in range(12):
        u = (k + 0.5) / 12
        tm.cyl((TWX - 0.27, TWY + TW + 1.6 - 1.28 * u, TP * u), (TWX + 0.27, TWY + TW + 1.6 - 1.28 * u, TP * u), 0.028, 0.028, TIMBER, n=4)
    FPX, FPY = TWX + TW + 0.35, TWY - TW - 0.35
    FPZ = TP + 7.4                                            # the pole's top: the flag clears the thatch
    tm.cyl((FPX, FPY, TP - 1.6), (FPX, FPY, FPZ), 0.055, 0.035, '#d8d0bc', n=6)
    tm.cyl((FPX, FPY, FPZ), (FPX, FPY, FPZ + 0.12), 0.07, 0.07, '#b8923e', n=6)
    tm.build('watchtower')

# ================================================================ the flag (santiago.py's waving plane), smoke, clouds
def flag(name, img, L, H, loc, rot_z=0.0, wave=0.05, phase=0.0):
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
    nt_ = fm.node_tree
    tex = nt_.nodes.new('ShaderNodeTexImage')
    tex.image = img
    b = nt_.nodes['Principled BSDF']
    nt_.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 1.0
    b.inputs['Specular IOR Level'].default_value = 0.0
    nt_.links.new(tex.outputs['Color'], b.inputs['Emission Color'])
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
    _const(fl)
    return fl


if TOWER:
    US_IMG = bpy.data.images.load(os.path.join(EP1, 'assets', 'us_flag_45.png'))
    FL_L = 2.3
    FL_H = FL_L * US_IMG.size[1] / max(1, US_IMG.size[0])
    FLAG_OB = flag('us_flag', US_IMG, FL_L, FL_H, (FPX + 0.05, FPY - 0.02, FPZ - 0.05), math.radians(-14), wave=0.06, phase=4.0)
    FLAGC = Vector((FPX + FL_L / 2, FPY, FPZ - FL_H / 2))

FX = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FX)
CLOUDS = {'day': ('#f1ece0', '#c2bdb2'), 'morning': ('#fbefd8', '#b9bcc4'), 'evening': ('#f6c9a0', '#8d8fae'), 'ash': ('#e4e0d8', '#c4c0b8')}[LOOK_]
cm = FX['soft_mat']('cloud', CLOUDS[0], CLOUDS[1], shadows=False)
FX['bank']('cloudbank', (-800, 7600, 1300), 15000, cm, seed=3, n=9, height=900)        # stacked bands behind the volcano (the plate)
for k, (x, y, z, w, h) in enumerate(((-3600, 5200, 1900, 2400, 420), (1800, 5600, 2100, 2800, 460), (-200, 4600, 2500, 1800, 360),
                                     (4200, 4800, 1700, 2000, 380), (-5600, 4400, 1500, 1800, 340), (2600, 3400, 1500, 1400, 300),
                                     (-2400, 3000, 1300, 1300, 260))):
    FX['cloud'](f'cloud{k}', (x, y, z), w, h, cm, seed=20 + k)
for k, (x, y, z, w, h) in enumerate(((-1800, -3800, 1100, 1800, 380), (1500, -4200, 1300, 1600, 360), (3600, -3000, 1000, 1500, 320))):
    FX['cloud'](f'cloud_s{k}', (x, y, z), w, h, cm, seed=40 + k)
sm = FX['soft_mat']('smoke', '#ddd8cc' if LOOK_ != 'evening' else '#e9c3a4', '#a39f95' if LOOK_ != 'evening' else '#8a86a0', alpha=0.5, shadows=False)
PLUMES = []
for k, (hx, hy, face) in enumerate([HUTS[i] for i in (4, 8, 11, 13)] if not (CH8V or BURNED) else []):    # cooking fires behind houses: thin threads of smoke
    fx_, fy_ = math.sin(math.radians(face)), math.cos(math.radians(face))
    x, y = hx - fx_ * 4.2, hy - fy_ * 4.2
    for i in range(3):
        ico(f'fire_stone{k}_{i}', (x + 0.25 * math.cos(i * 2.1), y + 0.25 * math.sin(i * 2.1), 0.08), 0.13, '#7a7262', 1, (1.2, 1, 0.7))
    ico(f'ember{k}', (x, y, 0.06), 0.12, '#3a2a20', 1, (1.2, 1.2, 0.4))
    PLUMES.append(FX['Plume'](f'cook{k}', (x, y, 0.4), sm, n=12, r0=0.12, r1=1.4, rise=14.0, drift=(6.0, 1.5, 0.0), life=9.0, seed=20 + k, sub=1))
for pm in PLUMES:
    pm.key(KF, [30.0 + TQ[f] for f in KF])

# ================================================================ people
BLUE_SHIRT, KERSEY, LEGGING, DRAB = '#27324b', '#8ea2b9', '#b79f6f', '#8a7a5f'
STRAW = '#d2bd88'


def hat(col, brim=1.55, crown=None):
    return [('crown', 'Head', crown or P['boater'], col), ('brim', 'Head', lambda: P['boater_brim'](brim), col)]


def campaign_crown():
    return P['capped']([P['R0'], P['scaled'](P['R0'], 0.92, P['C0'], 0.34), P['scaled'](P['R0'], 0.6, P['C0'], 0.5)])


C_ = P['COSTUMES']
US_PARTS = [('legL', 'LeftLeg', lambda: P['legging']('Left'), LEGGING), ('legR', 'RightLeg', lambda: P['legging']('Right'), LEGGING),
            ('belt', 'Hips', lambda: P['band'](P['ZW'] - 0.05, 0.2), '#5b6672')] + hat(DRAB, 1.5, campaign_crown)
C_['us_infantry98'] = dict(coat=BLUE_SHIRT, skin='#d6ae8a', hair=DRAB, legs=KERSEY, shoes='#3a2f26', parts=US_PARTS + [('roll', 'Spine2', P['sash'], '#8d8f8b')])
SKIRT = lambda: P['skirt'](0.42, 1.0)
# the Filipino villagers (their kit bodies: what shows without CARDS, and the placeholder silhouettes' colours)
C_['ph_man'] = dict(coat='#ece6d6', skin='#9a6f4e', hair='#c9b07a', legs='#d9d2c0', shoes='#9a6f4e',
                    parts=hat('#c9b07a', 1.9) + [('belt', 'Hips', lambda: P['band'](P['ZW'], 0.1), '#7a6a52')])
C_['ph_woman'] = dict(coat='#efe8d6', skin='#9a6f4e', hair='#2a2420', legs='#7a4f5a', shoes='#9a6f4e', parts=[('dress', 'Hips', SKIRT, '#7a4f5a')])
C_['ph_child'] = dict(coat='#e6dcc4', skin='#9a6f4e', hair='#2a2420', legs='#b9ae94', shoes='#9a6f4e', parts=[])
# the Cuban farm people stand in for them until the Filipino sprites exist (their kit bodies, as in countryside.py)
C_['farm_m'] = dict(C_['ph_man'], coat='#ece6d6', legs='#e2dccb')
C_['farm_w'] = dict(C_['ph_woman'], coat='#e6dcc0', legs='#6f8aa3', parts=[('dress', 'Hips', SKIRT, '#6f8aa3')])
C_['farm_child'] = dict(C_['ph_child'])
PH = {'ph_man': 1.76, 'ph_woman': 1.64, 'ph_child': 1.32, 'farm_m': 1.86, 'farm_w': 1.92, 'farm_child': 1.2, 'us_infantry98': 1.7}
STANDIN_OF = {'man': 'farm_m', 'woman': 'farm_w', 'child': 'farm_child'}
STANDINS = set()


def villager_costume(kind):
    """the Filipino sprite if it exists; otherwise the Cuban farm card while STANDIN=1 (never in a final render)"""
    c = 'ph_' + kind
    if not os.environ.get('CARDS') or CP['has_sprite'](c) or not STANDIN:
        return c
    STANDINS.add(c)
    return STANDIN_OF[kind]


PEOPLE = []


def stander(name, costume, x, y, face, k=0.0, z=0.0, size=1.0, pose=None):
    """a standing figure facing the compass bearing `face` (0 = +y, north, into the town)"""
    root, arm = person(name, costume, (x, y, z), -face)
    s_ = PH.get(costume, 1.7) / 1.7 * size
    root.scale = tuple(v * s_ for v in root.scale)
    stand(arm, max(NK, 2), pose=pose, k=k)
    PEOPLE.append((name, root, arm))
    return root


def walker(name, costume, path, t0, speed, phase=0, size=1.0, hold_face=None):
    """a figure walking a straight path at `speed` m/s from t0 s; he waits at the far end (the hook draws him walking
    while he moves, standing once he stops)"""
    a, b = Vector((*path[0], 0.0)), Vector((*path[1], 0.0))
    d = b - a
    root = stander(name, costume, a.x, a.y, math.degrees(math.atan2(d.x, d.y)), k=phase, size=size)
    root['walk_phase'] = phase                                # (card_extras: not in step with the next one)
    for f in range(NK):
        u = min(1.0, max(0.0, (f / FPS - t0) * speed / d.length))
        root.location = a + d * u
        root.keyframe_insert('location', frame=f)
    return root


def life(name, breath=None, roll=None, beats=None, rnd=None):
    """breathing (card height, feet fixed), a sway in the card's plane, timed changes of drawing (card_poses.py)"""
    r_ = rnd or random.Random(zlib.crc32(name.encode()))
    rule = POSE.setdefault(name, {})
    rule['breath'] = breath or (r_.uniform(0.005, 0.01), r_.uniform(3.4, 5.0), r_.uniform(0, 6.28))
    if roll is not False:
        rule['roll'] = roll or (r_.uniform(0.5, 1.2), r_.uniform(4.5, 7.5), r_.uniform(0, 6.28))
    if beats:
        rule['beats'] = beats


def turns(rnd, t_end, swap):
    """a few short head-turns (a swap of drawing for 1.8 to 3.4 s, every 6 to 12 s)"""
    beats, t = [], rnd.uniform(0.8, 4.5)
    while t < t_end - 1.0:
        d_ = rnd.uniform(1.8, 3.4)
        beats.append((int(t * FPS), int((t + d_) * FPS), dict(swap=swap, flip=rnd.random() < 0.5)))
        t += d_ + rnd.uniform(6.0, 12.0)
    return beats


T_END = NK / FPS
rl = random.Random(1902)
if CH8V:                                                      # (the ch 8 view: no kit villagers; the family is in ph_town3_ch8.py)
    INSIDE = []
elif WAR:
    # the American sentries at the gate, square on to the causeway; one more on the tower, one at the church steps
    for k, (x, y, face) in enumerate(((3.3, -4.6, 182), (-2.7, -3.4, 196))):   # a pace out on the causeway, either side of the way in
        stander(f'sentry{k}', 'us_infantry98', x, y, face, k=k * 1.3)
    life('sentry0', breath=(0.006, 4.2, 0.4), roll=(0.4, 6.5, 1.0),
         beats=[(int(2.2 * FPS), int(4.6 * FPS), dict(swap={'ta1': 'ta2'}, flip=True))] if T_END > 5 else None)    # he glances at the family going in
    life('sentry1', breath=(0.006, 4.7, 2.0), roll=(0.5, 7.0, 0.0), beats=turns(rl, T_END, {'ta2': 'ta1', 'ta1': 'ta2', 'ta3': 'tb3'}))
    if TOWER:
        stander('tower_sentry', 'us_infantry98', TWX + 0.4, TWY - 0.75, 150, z=TP, k=0.7)
        life('tower_sentry', breath=(0.006, 4.4, 1.1), roll=(0.5, 8.0, 0.4), beats=turns(rl, T_END, {'ta2': 'ta3', 'ta3': 'ta2', 'ta1': 'ta2'}))
    stander('church_guard', 'us_infantry98', CX + 4.0, FY - FT - 2.6, 185, k=2.2)
    life('church_guard', beats=turns(rl, T_END, {'ta1': 'ta2', 'ta2': 'ta1'}))
    walker('patrol0', 'us_infantry98', ((TX0 + 7.5, 16.0), (TX0 + 7.5, 54.0)), 0.0, 1.1, 2)   # along the lean-tos
    # families being brought in along the causeway, a soldier walking behind them; the head reaches the gate as the
    # gate shot ends (7 s). Man, woman, children with their bundles, seen from behind as they go.
    FAM = [('man', -0.6, -7.5, 1.0), ('woman', 0.5, -8.6, 1.0), ('child', -0.2, -9.4, 1.0), ('woman', -0.8, -11.6, 0.98),
           ('man', 0.7, -12.4, 1.0), ('child', 0.1, -13.6, 0.95), ('man', -0.5, -15.8, 0.97), ('woman', 0.6, -17.0, 1.0),
           ('child', -0.4, -18.4, 1.0), ('woman', 0.0, -21.0, 0.96), ('man', -0.7, -22.6, 1.0), ('woman', 0.6, -24.6, 1.0),
           ('man', 0.2, -27.0, 0.98), ('child', -0.6, -28.0, 1.0)]
    for i, (kind, x, y, s_) in enumerate(FAM):
        r_ = walker(f'family{i}', villager_costume(kind), ((x, y), (x * 0.4 - 0.3, y + 1.0 * 7.6)), 0.0, 1.0, phase=(i * 3) % 5, size=s_)
        life(r_.name, roll=(1.0, 3.2, i * 1.3))
    walker('escort', 'us_infantry98', ((1.9, -31.0), (1.9, -23.0)), 0.0, 1.05, 3)
    # inside: families waiting by the lean-tos and in the plaza with their bundles; a few townspeople about the huts
    INSIDE = [('woman', TX0 + 5.0, 18.5, 90), ('child', TX0 + 5.6, 19.2, 80), ('man', TX0 + 5.4, 26.0, 70), ('woman', TX0 + 5.0, 33.0, 100),
              ('woman', TX0 + 5.2, 39.0, 85), ('man', TX0 + 4.9, 46.5, 95), ('child', TX0 + 5.5, 47.2, 90),
              ('man', 2.5, 24.0, 20), ('woman', 3.4, 23.2, 10), ('child', 4.2, 23.8, 30), ('woman', 16.0, 20.0, 160),
              ('man', 7.5, 30.5, 120), ('woman', -14.0, 14.0, 60), ('man', 29.0, 33.0, 200), ('woman', 31.0, 14.5, 250),
              ('child', -9.5, 26.0, 140)]
else:
    # before the war: market morning in the plaza, people at their houses, a man on the causeway with a pole and baskets
    INSIDE = [('woman', 4.0, 22.0, 30), ('woman', 5.2, 22.6, 200), ('child', 6.0, 21.0, 90), ('man', 16.0, 19.0, 160), ('woman', 18.5, 30.5, 220),
              ('man', 24.0, 25.5, 260), ('child', 23.0, 28.0, 120), ('woman', -2.0, 28.0, 80), ('man', -1.0, 29.5, 110),
              ('woman', 11.0, 34.5, 180), ('child', 9.5, 35.0, 170), ('man', -14.0, 14.0, 60), ('woman', 31.0, 14.5, 250),
              ('man', 29.0, 33.0, 200), ('woman', -18.0, 40.0, 100), ('child', -17.0, 41.0, 120)]
    walker('market0', villager_costume('woman'), ((-6.0, 16.0), (22.0, 24.0)), 0.0, 0.9, 1)
    walker('market1', villager_costume('man'), ((0.3, -30.0), (0.0, -16.0)), 0.0, 1.0, 3)
    walker('market2', villager_costume('child'), ((26.0, 36.0), (8.0, 16.0)), 1.5, 1.1, 2)
for i, (kind, x, y, face) in enumerate(INSIDE):
    r_ = stander(f'town{i}', villager_costume(kind), x, y, face, k=i * 0.7, size=rl.uniform(0.95, 1.02))
    life(r_.name, beats=turns(rl, T_END, {'tb2': 'tb1', 'tb1': 'tb2', 'ta2': 'ta3', 'ta3': 'ta2'}) if rl.random() < 0.5 else None)
for i, (kind, path, t0) in enumerate((('man', ((-2.0, 14.0), (18.0, 36.0)), 0.5), ('woman', ((26.0, 36.5), (6.0, 15.0)), 0.0)) if not CH8V else ()):   # crossing the plaza
    walker(f'crosser{i}', villager_costume(kind), path, t0, 0.95, phase=i * 2)
# named drawings (c_ph_man pa1 hoeing, pa2 rice sack, pa3 squatting; c_ph_woman pa1 winnowing, pa2 with a little one by the
# hand, pa3 hand at chest). Each is held with a slow rhythm in the card's plane: the hoe's swing, the winnowing tray's toss
POSED = [('farmer0', 'man', -19.0, -19.5, WATER_Z - 0.03, 70, 'pa1', (3.0, 1.6, 0.0)),      # hoeing in the paddy by the carabao
         ('farmer1', 'man', 33.0, -24.0, WATER_Z - 0.03, -60, 'pa1', (3.0, 1.75, 1.4)),     # and another out on the right
         ('winnow0', 'woman', -4.5, 10.5, 0.0, 120, 'pa1', (2.4, 1.1, 0.0)),                # winnowing by the path in from the gate
         ('winnow1', 'woman', 19.5, 33.5, 0.0, 200, 'pa1', (2.4, 1.2, 2.0)),                # and in the plaza
         ('sackman', 'man', 3.4, -27.0, 0.06, 20, 'pa2', None),                             # a man with his rice sack on the causeway's edge
         ('rest0', 'man', 26.5, 15.5, 0.0, 220, 'pa3', None),                               # squatting by the cart
         ('mother0', 'woman', 14.5, 24.0, 0.0, 20, 'pa2', None),                            # a mother with her little one
         ('chest0', 'woman', -12.5, 16.0, 0.0, 120, 'pa3', None)]
if not WAR:
    POSED = [p_ for p_ in POSED if p_[0] != 'sackman'] + [('sackman', 'man', 0.0, 16.0, 0.0, 30, 'pa2', None)]
if CH8V:
    POSED = []
for name, kind, x, y, z, face, cell, rock in POSED:
    c_ = villager_costume(kind)
    r_ = stander(name, c_, x, y, face, z=z, k=rl.uniform(0, 5))
    if c_.startswith('ph_'):
        life(name, roll=rock if rock else (0.5, 6.0, rl.uniform(0, 6)))
        POSE[name]['cell'] = cell
        POSE[name]['flip'] = 'face'
# boys running: across the plaza, and along the causeway toward the gate (the c_ph_child walk is a run)
if not CH8V:
  walker('boy0', villager_costume('child'), ((-7.0, 18.5), (29.0, 27.0)), 0.6, 2.6, phase=1)
  walker('boy1', villager_costume('child'), ((2.2, -40.0), (1.2, -4.5)), 0.0, 2.4, phase=3) if not WAR else     walker('boy1', villager_costume('child'), ((-24.0, 10.0), (-24.0, 44.0)), 0.0, 2.4, phase=3)
if STANDINS:
    print('PH_TOWN STAND-INS: Cuban farm cards are drawing', sorted(STANDINS), '(not for final renders)', flush=True)
    if os.environ.get('FINAL'):
        raise SystemExit('PH_TOWN: FINAL=1 but the Filipino sprites are missing: ' + ', '.join(sorted(STANDINS)))

# ================================================================ animals: two carabao, egrets, chickens, swallows
CARABAO = []


def carabao(name, x, y, z, heading, seed, sink=0.0):
    """a water buffalo, about 1.4 m at the shoulder: a barrel body with a hump, a heavy head on a short neck, wide horns
    sweeping back, mud to the knees. Head, ears and tail have their own pivots for the life pass. Faces +y before turning."""
    b4 = set(bpy.data.objects)
    ico(name + '_body', (0, 0, 1.0), 0.62, G_BUF, 2, (0.88, 1.8, 0.8), seed=seed)
    ico(name + '_hump', (0, 0.62, 1.3), 0.42, G_BUF, 1, (1.0, 1.1, 0.62), seed=seed + 1)
    ico(name + '_rump', (0, -0.8, 1.12), 0.4, G_BUF, 1, (1.15, 0.9, 0.8), seed=seed + 2)
    ico(name + '_belly', (0, 0.0, 0.66), 0.5, MUDC, 1, (0.85, 1.5, 0.42), seed=seed + 3)
    for sx in (-1, 1):
        for sy in (0.72, -0.78):
            cyl(f'{name}_leg{sx}{sy}', (sx * 0.3, sy, 0.95), (sx * 0.3, sy + 0.04, 0.45), 0.14, 0.1, G_BUF, n=6)
            cyl(f'{name}_shin{sx}{sy}', (sx * 0.3, sy + 0.04, 0.45), (sx * 0.3, sy, 0.0), 0.1, 0.085, MUDC, n=6)
    cyl(name + '_neck', (0, 0.9, 1.2), (0, 1.38, 1.08), 0.34, 0.27, G_BUF, n=7)
    head = empty(name + '_headpiv', (0, 1.32, 1.12))
    hp = []
    hp.append(ico(name + '_head', (0, 0.42, -0.16), 0.28, G_BUF2, 1, (0.85, 1.45, 0.85), seed=seed + 4))
    hp.append(ico(name + '_muzzle', (0, 0.78, -0.34), 0.17, '#4a4644', 1, (1.05, 0.9, 0.8), seed=seed + 5))
    for sx in (-1, 1):
        pts_ = [(sx * 0.14, 0.3, 0.1), (sx * 0.48, 0.26, 0.2), (sx * 0.8, 0.06, 0.24), (sx * 0.96, -0.24, 0.16), (sx * 0.86, -0.52, 0.06)]
        for k in range(4):
            hp.append(cyl(f'{name}_horn{sx}{k}', pts_[k], pts_[k + 1], 0.085 - 0.018 * k, 0.085 - 0.018 * (k + 1), HORN, n=6))
        ear = empty(f'{name}_earpiv{sx}', (sx * 0.24, 0.2, -0.02), parent=head)
        e_ = ico(f'{name}_ear{sx}', (sx * 0.14, 0.0, 0.0), 0.11, G_BUF2, 1, (1.6, 0.4, 0.8), seed=seed + 6, parent=ear)
    for ob in hp:
        ob.parent = head
    tail = empty(name + '_tailpiv', (0, -1.1, 1.28))
    cyl(name + '_tail', (0, 0, 0), (0, -0.12, -0.72), 0.045, 0.03, G_BUF, n=4, parent=tail)
    ico(name + '_tuft', (0, -0.13, -0.8), 0.07, '#2f2c2a', 1, (0.8, 0.8, 1.4), parent=tail)
    root = empty(name, (0, 0, 0))
    adopt(root, b4)
    root.location = (x, y, z - sink)
    root.rotation_euler[2] = math.radians(-heading)
    CARABAO.append((root, head, tail, [o for o in bpy.data.objects if o.name.startswith(name + '_earpiv')], random.Random(seed)))
    return root


if CH8V:                                                      # (ch 8: in the paddy in front of camera K, frame x 0.6, low)
    carabao('carabao0', -29.5, -9.5, MUD_Z + 0.06, 200, 11, sink=0.8)
else:
    carabao('carabao0', -15.5, -23.5, MUD_Z + 0.06, 60, 11)                 # standing in a flooded paddy by the causeway (the plate)
carabao('carabao1', 27.0, -32.0, MUD_Z + 0.06, -110, 12, sink=0.55)     # wallowing deep, only its back and head out
for f in KF:
    t = TQ[f]
    for root, head, tail, ears, rc in CARABAO:
        ph = rc.uniform(0, 6) if f == 0 else head.get('ph', 0.0)
        if f == 0:
            head['ph'] = ph
        graze = max(0.0, math.sin(2 * math.pi * t / 7.5 + ph)) ** 2               # head down to the water and up again
        head.rotation_euler = (-0.12 - 0.42 * graze + 0.04 * math.sin(2 * math.pi * t / 2.3 + ph), 0.0, 0.22 * math.sin(2 * math.pi * t / 9.0 + ph * 2))
        flick = max(0.0, math.sin(2 * math.pi * t / 3.4 + ph)) ** 8
        tail.rotation_euler = (0.25 * flick, 0.7 * flick * math.sin(2 * math.pi * t * 1.6), 0.0)
        for k, e in enumerate(ears):
            e.rotation_euler = (0.0, 0.0, (0.6 if k else -0.6) * max(0.0, math.sin(2 * math.pi * t / 2.7 + ph + k * 1.3)) ** 10)
        root.rotation_euler[1] = 0.025 * math.sin(2 * math.pi * t / 6.0 + ph)    # the weight shifting from leg to leg
        for ob, dp in ((head, 'rotation_euler'), (tail, 'rotation_euler'), (root, 'rotation_euler')):
            ob.keyframe_insert(dp, frame=f)
        for e in ears:
            e.keyframe_insert('rotation_euler', frame=f)
for root, head, tail, ears, rc in CARABAO:
    for ob in [root, head, tail] + ears:
        _const(ob)

# egrets: white, some standing in the water near the carabao (one on its back), pecking; some flying slow arcs
EGRET = '#f3f1ea'


def egret(name, loc, heading, parent=None):
    b4 = set(bpy.data.objects)
    ico(name + '_body', (0, 0, 0.42), 0.1, EGRET, 1, (0.8, 1.9, 0.9))
    for sx in (-1, 1):
        cyl(f'{name}_leg{sx}', (sx * 0.03, -0.02, 0.36), (sx * 0.03, 0.0, 0.0), 0.012, 0.01, '#3a3632', n=3)
    neck = empty(name + '_neck', (0, 0.15, 0.46))
    cyl(name + '_n', (0, 0, 0), (0, 0.06, 0.2), 0.035, 0.03, EGRET, n=4, parent=neck)
    ico(name + '_head', (0, 0.08, 0.22), 0.045, EGRET, 1, (0.9, 1.3, 0.9), parent=neck)
    cyl(name + '_bill', (0, 0.12, 0.22), (0, 0.24, 0.2), 0.014, 0.004, '#d9b13a', n=3, parent=neck)
    root = empty(name, (0, 0, 0))
    adopt(root, b4)
    root.location = loc
    root.rotation_euler[2] = math.radians(-heading)
    if parent:
        M = root.matrix_world.copy()
        root.parent = parent
        root.matrix_parent_inverse = parent.matrix_world.inverted()
    return root, neck


EGRETS = []
for k, (x, y, hd) in enumerate(((-13.2, -21.8, 120), (-17.5, -25.4, -40), (-12.0, -25.6, 200), (25.0, -29.5, 80), (-26.0, -16.0, 10), (14.0, -18.5, -70))):
    EGRETS.append(egret(f'egret{k}', (x, y, WATER_Z - 0.02), hd))
bpy.context.view_layer.update()
EGRETS.append(egret('egret_back', (0, 0, 0), 0))              # the one riding the carabao, placed on its back below
eb, _ = EGRETS[-1]
cb = bpy.data.objects['carabao0']
eb.parent = cb
eb.location = (0.05, -0.3, 1.45)
eb.rotation_euler = (0, 0, math.radians(170))
for f in KF:
    t = TQ[f]
    for k, (r_, neck) in enumerate(EGRETS):
        peck = max(0.0, math.sin(2 * math.pi * t / (2.2 + 0.4 * k) + k * 1.7)) ** 6
        neck.rotation_euler = (-1.1 * peck + 0.1 * math.sin(2 * math.pi * t / 3.0 + k), 0, 0.3 * math.sin(2 * math.pi * t / 5.0 + k * 2))
        neck.keyframe_insert('rotation_euler', frame=f)
for r_, neck in EGRETS:
    _const(neck)
FLYERS = []
for k, (cx, cy, cz, rad, per, ph, col, sz) in enumerate(((-30.0, -40.0, 9.0, 26.0, 16.0, 0.3, EGRET, 1.0), (-22.0, -48.0, 12.0, 30.0, 19.0, 2.4, EGRET, 1.0),
                                                        (40.0, -20.0, 10.0, 24.0, 17.0, 4.2, EGRET, 1.0), (60.0, -60.0, 15.0, 34.0, 22.0, 1.0, EGRET, 1.0),
                                                        (BCX, BCY, 26.0, 9.0, 4.5, 0.0, '#2b2725', 0.35), (BCX + 2.0, BCY - 3.0, 23.0, 12.0, 5.5, 2.1, '#2b2725', 0.35),
                                                        (BCX - 4.0, BCY + 1.0, 29.0, 7.0, 3.9, 4.0, '#2b2725', 0.35), (6.0, 20.0, 18.0, 16.0, 6.5, 1.3, '#2b2725', 0.35),
                                                        (-60.0, 40.0, 22.0, 40.0, 24.0, 3.0, '#2b2725', 1.6), (-40.0, 70.0, 30.0, 34.0, 21.0, 5.1, '#2b2725', 1.6))):
    piv = empty(f'flyer_pivot{k}', (cx, cy, cz))
    body = mesh_from(f'flyer{k}', [(0, 0.45 * sz, 0.02 * sz), (0.06 * sz, -0.3 * sz, 0), (-0.06 * sz, -0.3 * sz, 0)], [(0, 1, 2)], col)
    body.parent = piv
    body.location = (rad, 0, 0)
    wings = []
    for sx in (-1, 1):
        w_ = mesh_from(f'flyer{k}_w{sx}', [(0, 0.15 * sz, 0), (0, -0.12 * sz, 0), (sx * 0.75 * sz, -0.05 * sz, 0)], [(0, 1, 2)], col)
        w_.parent = body
        wings.append((w_, sx))
    FLYERS.append((piv, body, wings, per, ph, sz))
for f in KF:
    t = f / FPS
    for piv, body, wings, per, ph, sz in FLYERS:
        piv.rotation_euler = (0, 0, ph + 2 * math.pi * t / per)
        piv.keyframe_insert('rotation_euler', frame=f)
        body.rotation_euler = (0, math.radians(-12), 0)
        rate = 1.4 if sz >= 1.0 else 4.0
        for w_, sx in wings:
            w_.rotation_euler = (0, sx * 0.55 * math.sin(2 * math.pi * t * rate), 0)
            w_.keyframe_insert('rotation_euler', frame=f)
for piv, body, wings, per, ph, sz in FLYERS:
    for fc in piv.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    for w_, sx in wings:
        _const(w_)
# chickens scratching about the yards and the plaza, pecking
HENS = []
HEN_AT = ((5.5, 12.0), (6.3, 12.8), (-10.0, 20.0), (19.0, 24.0), (20.2, 23.3), (-19.0, 30.0), (31.0, 40.0), (2.6, 33.0))
if CH8V:                                                      # (ch 8: three hens by HA, on the camera's side)
    HEN_AT = ((-26.4, -1.0), (-25.0, -1.7), (-23.4, -0.6))
for k, (x, y) in enumerate(HEN_AT):
    b4 = set(bpy.data.objects)
    col = ('#8a4a2c', '#d9d0bc', '#5a3a28', '#b07040')[k % 4]
    ico(f'hen{k}_body', (0, 0, 0.2), 0.12, col, 1, (0.85, 1.3, 0.9))
    mesh_from(f'hen{k}_tail', [(0, -0.12, 0.22), (0.03, -0.25, 0.38), (-0.03, -0.25, 0.38)], [(0, 1, 2)], '#2f2a26' if k % 2 else col)
    for sx in (-1, 1):
        cyl(f'hen{k}_leg{sx}', (sx * 0.04, 0, 0.12), (sx * 0.04, 0.01, 0.0), 0.012, 0.01, '#c9a24a', n=3)
    neck = empty(f'hen{k}_neck', (0, 0.12, 0.26))
    ico(f'hen{k}_head', (0, 0.05, 0.06), 0.055, col, 1, (0.9, 1.1, 1.0), parent=neck)
    ico(f'hen{k}_comb', (0, 0.05, 0.12), 0.03, '#b8322a', 1, (0.5, 1.2, 0.8), parent=neck)
    root = empty(f'hen{k}', (0, 0, 0))
    adopt(root, b4)
    root.location = (x, y, 0.0)
    root.rotation_euler[2] = rr.uniform(0, 6.28)
    HENS.append((root, neck, random.Random(k), (x, y)))
for f in KF:
    t = TQ[f]
    for root, neck, rc, (x0, y0) in HENS:
        ph = (zlib.crc32(root.name.encode()) % 100) / 16.0
        peck = max(0.0, math.sin(2 * math.pi * t / 1.3 + ph)) ** 4
        neck.rotation_euler = (-1.0 * peck, 0, 0)
        root.location = (x0 + 0.35 * math.sin(t * 0.21 + ph), y0 + 0.35 * math.cos(t * 0.17 + ph), 0.0)
        root.rotation_euler[2] = ph + 0.6 * math.sin(t * 0.4 + ph)
        neck.keyframe_insert('rotation_euler', frame=f)
        root.keyframe_insert('location', frame=f)
        root.keyframe_insert('rotation_euler', frame=f)
for root, neck, rc, _ in HENS:
    _const(root)
    _const(neck)

# ================================================================ life: wind, cloud shadows, dust
from mathutils import kdtree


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


def kd_of(tops):
    kd = kdtree.KDTree(len(tops))
    for i, (t_, L_) in enumerate(tops):
        kd.insert(t_, i)
    kd.balance()
    return kd


_kp, _kb = kd_of(PALM_TOPS), kd_of(BAN_TOPS)


def _frond_w(p):
    co, i, d = _kp.find(p)
    return (d / PALM_TOPS[i][1]) ** 1.4


def _ban_w(p):
    co, i, d = _kb.find(p)
    return (d / BAN_TOPS[i][1]) ** 1.2


for c in range(3):                                            # the palms' fronds swing about their crowns, tips most
    wind(bpy.data.objects.get(f'palm_fronds{c}'), _frond_w, 0.6, 9.0, 3.2, seed=1)
    wind(bpy.data.objects.get(f'palm_fronds{c}'), _frond_w, 0.32, 11.0, 2.6, axis='Y', mid=0.5, seed=2)
for c in range(3):                                            # the banana leaves flap and lift
    wind(bpy.data.objects.get(f'banana_leaves{c}'), _ban_w, 0.28, 2.4, 3.0, axis='Z', mid=0.45, seed=3)
    wind(bpy.data.objects.get(f'banana_leaves{c}'), _ban_w, 0.2, 2.8, 2.4, axis='X', mid=0.5, seed=4)
    wind(bpy.data.objects.get(f'banana_leaves_burned{c}'), _ban_w, 0.1, 2.4, 2.0, axis='Z', mid=0.45, seed=3)
wind(bpy.data.objects.get('palm_fronds_singed'), _frond_w, 0.2, 9.0, 2.0, seed=1)
_rice_w = lambda p: max(0.0, (p.z - WATER_Z) / 0.3) ** 1.3    # the young rice and the grass ripple as the breeze crosses
for k in range(3):
    wind(bpy.data.objects.get(f'rice{k}'), _rice_w, 0.1, 2.2, 2.8, mid=0.4, seed=5)
for ob in TUFTS + [bpy.data.objects.get('weeds')]:
    wind(ob, lambda p: max(0.0, p.z - (Hgt(p.x, p.y) if plat_d(p.x, p.y) > 2 else 0.0)) / 0.4, 0.1, 1.6, 2.6, mid=0.4, seed=6)
for c in range(3):
    wind(bpy.data.objects.get(f'mango_canopy3_{c}'), lambda p: max(0.0, (p.z - 6.0) / 4.0), 0.12, 6.0, 2.0, seed=7)

# cloud shadows: flat blobs that only the sun sees (alpha 0 to the camera), drifting slowly downwind over town and paddies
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
nt.links.new(lp.outputs['Is Camera Ray'], inv.inputs[1])
nt.links.new(inv.outputs[0], mul.inputs[0])
nt.links.new(mr.outputs['Result'], mul.inputs[1])
mixs, trn, dif = nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeBsdfTransparent'), nt.nodes.new('ShaderNodeBsdfDiffuse')
nt.links.new(mul.outputs[0], mixs.inputs['Fac'])
nt.links.new(trn.outputs[0], mixs.inputs[1])
nt.links.new(dif.outputs[0], mixs.inputs[2])
nt.links.new(mixs.outputs[0], [n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL'][0].inputs['Surface'])
csm.blend_method, csm.shadow_method = 'CLIP', 'OPAQUE'
csm.alpha_threshold = 0.5
rcs = random.Random(77)
CSH = ((-28, -30, 16, 10), (60, 30, 22, 14), (-90, 60, 26, 16), (40, -70, 24, 15), (-10, 110, 30, 18))
for k, (x, y, rx, ry) in enumerate(CSH):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=6, radius=1.0, location=(x, y, 30.0))
    cs_ = bpy.context.active_object
    cs_.name = f'cloud_shadow{k}'
    cs_.scale = (rx, ry, 1.5)
    cs_.rotation_euler[2] = rcs.uniform(-0.5, 0.5)
    cs_.data.materials.append(csm)
    for f in KF:
        cs_.location.x = x + 2.6 * TQ[f]
        cs_.location.y = y + 1.0 * TQ[f]
        cs_.keyframe_insert('location', frame=f)
    _const(cs_)

# dust: low puffs lifted off the plaza and the causeway when the breeze gusts, and kicked up behind the walking families
dm = FX['soft_mat']('dust', '#e6d4b0' if LOOK_ != 'evening' else '#e8bf98', '#bfa27a', alpha=0.26, shadows=False)
DUSTS = [(6.0, 26.0, 9.0, 0.3), (20.0, 18.0, 11.0, 2.9), (0.0, 6.0, 10.0, 5.1), (-1.5, -20.0, 12.0, 1.7), (-3.0, -50.0, 9.5, 4.0)]
for k, (bx, by, per, ph) in enumerate(DUSTS):
    pl_ = FX['Plume'](f'dust{k}', (bx, by, 0.2), dm, n=6, r0=0.2, r1=1.1, rise=0.9, drift=(5.0, 1.5, 0.0), life=3.2, seed=60 + k)
    for f in KF:
        t = 20.0 + TQ[f]
        g = max(0.0, math.sin(2 * math.pi * t / per + ph)) ** 3
        for ob, ph_, wob, sz, side in pl_.puffs:
            pos, r, fade = pl_.state(t, ph_, wob, sz, side)
            ob.location, ob.scale, ob.color = pos, (r, r, r * 0.55), (1, 1, 1, fade * g)
            for dp in ('location', 'scale', 'color'):
                ob.keyframe_insert(dp, frame=f)
    for ob, *_ in pl_.puffs:
        _const(ob)
ch8_late()                                                    # (ep3: ph_town3_ch8.py - laundry, smokes, the family, B2's bird, B3's ash)
print('PH_TOWN life: wind on palms, bananas, rice, grass, mango; 7 cloud shadows;', len(DUSTS), 'dust gusts;', len(PLUMES),
      'cooking smokes; 2 carabao; egrets; swallows and kites; hens; flag' if TOWER else '', flush=True)

# ================================================================ light: the looks
LOOKS = {
    # sun travel direction, energy, colour, angle (softness); sky top, sky horizon; haze (start, depth, amount), haze colour; shadow fill, fill strength
    'day': ((0.5, 0.62, -0.6), 3.3, (1.0, 0.94, 0.84), 5.0, '#a9b0ad', '#e2dac6', (60.0, 1400.0, 0.5), '#dcd4c0', '#b4b6aa', 1.0),
    'morning': ((-0.55, 0.62, -0.42), 4.2, (1.0, 0.84, 0.64), 2.0, '#93abc0', '#f0d8b2', (40.0, 800.0, 0.55), '#ecd8b8', '#9fb1c6', 0.6),
    'evening': ((0.72, 0.52, -0.3), 3.4, (1.0, 0.64, 0.4), 2.0, '#7b88a6', '#f1bb8c', (40.0, 800.0, 0.6), '#ecbd9b', '#7d92c6', 0.7),
    # (ep3) the burned morning after: a weak flat sun, pale sky, close haze, shadows nearly gone, no warm accent
    'ash': ((-0.80, 0.25, -0.55), 1.0, (1.0, 0.975, 0.93), 14.0, '#cfcac2', '#e2ddd3', (25.0, 150.0, 0.62), '#d6d1c6', '#c4c0ba', 1.25),
}
if CH8V and LOOK_ == 'morning':                               # (ch 8 B1) the sun at bearing 100, 14 deg up: front-right of K, rim-lit thatch
    LOOKS['morning'] = ((-0.956, 0.168, -0.242), 4.4, (1.0, 0.83, 0.6), 2.0, '#93abc0', '#f0d8b2', (40.0, 700.0, 0.5), '#ecd8b8', '#9fb1c6', 0.6)
SD, SE, SCOL, SANG, SKY0, SKY1, HAZE, HAZEC, FILLC, FILL = LOOKS[LOOK_]
sun = bpy.data.objects['sun']
sun.rotation_euler = Vector(SD).normalized().to_track_quat('-Z', 'Y').to_euler()
sun.data.energy, sun.data.color, sun.data.angle = SE, SCOL, math.radians(SANG)
sun.data.shadow_cascade_max_distance = 260
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8
ramp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
ramp.color_ramp.elements[0].color = lin(SKY0)
ramp.color_ramp.elements[1].color = lin(SKY1)
ramp.color_ramp.elements[1].position = 0.6

LK = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
RULES = {DUST: (0.1, 0.12, None, 1.0), DUST_LT: (0.06, 0.3, None, 1.0), DUST_DK: (0.06, 0.3, None, 1.0), RUT: (0.05, 0.3, None, 1.0),
         DIKE_TOP: (0.12, 0.4, None, 1.0), DIKE_SIDE: (0.1, 0.5, None, 1.0), FARPLAIN: (0.12, 0.004, None, 1.0), FARPLAIN2: (0.1, 0.01, None, 1.0),
         WHITE: (0.2, 0.55, None, 1.0), WHITE_LT: (0.14, 0.6, None, 1.0), STAIN: (0.1, 0.8, None, 1.0), STONE: (0.16, 1.5, 0.36, 0.8),
         TIMBER: (0.1, 0.8, None, 1.0), TIMBER_DK: (0.1, 0.8, None, 1.0), MTN: (0.06, 0.0015, None, 1.0), RANGE: (0.06, 0.002, None, 1.0)}
for c in TILE:
    RULES[c] = (0.12, 0.6, 0.32, 0.86)
for c in THATCH + SAWALI:
    RULES[c] = (0.12, 2.4, 0.1, 0.84)
for c in BAMBOO:
    RULES[c] = (0.08, 1.5, None, 1.0)
LK['finish'](sc, rules=RULES, haze=HAZE, shadow_fill=FILLC, fill_strength=FILL)
sc.view_layers[0].use_pass_z = True                           # the sky keeps its colour: the haze is held off infinite depth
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
ee.taa_render_samples = int(os.environ.get('SAMPLES', '24'))
# the paddies mirror the town: a planar reflection probe on the water's plane round the town
bpy.ops.object.lightprobe_add(type='PLANE', location=(5.0, 10.0, WATER_Z + 0.002))
probe = bpy.context.active_object
probe.name = 'paddy_mirror'
probe.scale = (160.0, 160.0, 1.0)
probe.data.influence_distance = 0.3
probe.data.falloff = 0.1

# ================================================================ cameras
cam, tgt = sc.camera, bpy.data.objects['target']
for ob in (cam, tgt):
    ob.animation_data_clear()
cam.data.clip_start, cam.data.clip_end = 0.25, 40000
GATE_LOOK = Vector((-2.6, 2.0, 4.3))
CAMS = {
    # name: ((pos0, look0, lens0), (pos1, look1, lens1) or None, focus point, f-stop)
    'wide': (((-27.0, -80.0, 19.0), (6.0, 24.0, 7.0), 30.0), ((-24.0, -70.5, 17.0), (5.5, 24.0, 7.0), 32.0), (0.0, 10.0, 2.0), 8.0),
    'gate': (((9.0, -16.5, 1.55), (-2.4, 2.0, 5.2), 28.0), ((8.4, -15.0, 1.55), (-2.8, 2.0, 5.1), 29.5), (3.3, -4.6, 1.2), 5.6),   # (flag top and sentries' feet both in)
    'tower': (((-15.0, -15.0, 1.5), (TWX + 0.5, TWY, 8.3), 38.0), None, (TWX, TWY, 7.0), 5.6),
    'plaza': (((4.0, 9.0, 1.7), (13.0, 40.0, 7.0), 26.0), ((5.5, 10.2, 1.7), (13.6, 40.0, 7.2), 27.5), (CX, FY - 6, 2.0), 8.0),
    'paddy': (((-31.0, -36.0, 0.75), (2.0, 8.0, 3.4), 30.0), None, (-15.5, -23.5, 1.0), 5.6),
    'high': (((75.0, -55.0, 62.0), (4.0, 32.0, 0.0), 30.0), None, None, 8.0),
}
if CAMN in CH8_CAMS:                                          # (ep3: the ch 8 / ch 12 cameras, ph_town3_ch8.py)
    CAMS[CAMN] = CH8_CAMS[CAMN]
(p0, l0, lens0), end_, FOC, FST = CAMS[CAMN]


def set_cam(pos, look, lens, frame=None):
    cam.location, tgt.location, cam.data.lens = pos, look, lens
    if FOC is not None:
        cam.data.dof.focus_distance = (Vector(FOC) - Vector(pos)).length
    if frame is not None:
        cam.keyframe_insert('location', frame=frame)
        tgt.keyframe_insert('location', frame=frame)
        cam.data.keyframe_insert('lens', frame=frame)
        cam.data.dof.keyframe_insert('focus_distance', frame=frame)


cam.data.dof.use_dof = FOC is not None
cam.data.dof.aperture_fstop = FST
if CAMN in CH8_CAMS:
    ch8_camera_keys(set_cam)
elif MODE == 'move' and end_ is not None:
    p1, l1, lens1 = end_
    for f in range(N):
        u = smoother(f / max(1, N - 1)) * 0.85 + (f / max(1, N - 1)) * 0.15      # eased, but never quite still
        set_cam(Vector(p0).lerp(Vector(p1), u), Vector(l0).lerp(Vector(l1), u), lens0 + (lens1 - lens0) * u, frame=f)
    for idb in (cam, tgt, cam.data):
        for fc in idb.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
else:
    set_cam(p0, l0, lens0)

# ================================================================ render
CX_ = {'__name__': 'card_extras'}                             # walk phases (no lock step) and smooth filtering of the drawings
exec(compile(open(os.path.join(EP2, 'card_extras.py'), encoding='utf-8').read(), os.path.join(EP2, 'card_extras.py'), 'exec'), CX_)
if os.environ.get('CARDS'):
    CX_['install']()
CP['install']()                                               # (after the hook: breathing, sways, beats)
if os.environ.get('CARDS') and WL['LOCK']:
    WL['install']()                                           # (after card_extras and card_poses: the last word)
W_, H_ = (int(v) for v in os.environ.get('PX', '1920x1080').split('x'))
sc.render.resolution_x, sc.render.resolution_y = W_, H_
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
TAG = ('' if WAR else '_prewar') + os.environ.get('TAG', '')
if MODE == 'still':
    jobs = [(FRAME, os.path.join(OUT, f'ph_town_{CAMN}_{LOOK_}{TAG}.png'))]
else:
    MDIR = os.environ.get('MOVEDIR', CAMN + TAG)              # (ep3: ch 8 renders B1 to 'bv', B2 to 'bv2')
    os.makedirs(os.path.join(OUT, MDIR), exist_ok=True)
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else         range(int(os.environ.get('F0', '0')), min(N, int(os.environ.get('F1', str(N - 1))) + 1), int(os.environ.get('STEP', '1')))
    jobs = [(f, os.path.join(OUT, MDIR, f'{f:04d}.png')) for f in FR]
print('PH_TOWN built:', CAMN, LOOK_, MODE, 'war' if WAR else 'prewar', 'objects', len(bpy.data.objects),
      'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render), flush=True)
for f, path in jobs:
    if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):   # resumable
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t, 2), flush=True)
