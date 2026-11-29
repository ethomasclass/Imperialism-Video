# Ep 2, chapter 3, "Cuba's War": the Cuban countryside, 1895 to 1897. One palette (red-brown earth, green cane and
# tobacco, pale palm thatch, royal palms, hazy blue hills) and four staged areas, each built around the origin of the
# same kind of ground and ringed by the same hills:
#   farm     a peaceful morning in 1895: a bohio (palm-board walls, steep palm-thatch roof, a porch), a packed-earth yard,
#            a well, an open tobacco-drying shed with leaves hanging on poles, a vegetable plot, banana plants, a
#            split-rail fence, an ox cart, chickens, tobacco rows and cane beyond, royal palms. Three farm people at work.
#   burning  the same farm on an afternoon in 1896: the house and shed on fire (layered cut-paper flames, a tall smoke
#            column), four Spanish soldiers standing by, and a column of farm families walking away from the lens up the
#            dirt road with their bundles (seen from behind).
#   town     a grey day in 1897, the edge of a reconcentration town: a ditch, a barbed-wire fence on wooden posts, a
#            square wooden watchtower with one sentry and a Spanish flag, and inside the wire about 80 palm-leaf huts
#            (3 m by 4.5 m) crowded in rough rows on bare trampled ground, thin smoke from cooking fires, a few small
#            still figures seen from behind; behind them the town's tiled houses and church tower; burned fields outside.
#   tent     the night of May 18, 1895: a small canvas tent open at one end, a candle in a bottle on an ammunition box
#            used as a desk, paper, pen and ink, a machete, boots, a hammock between palms, stars. One seated figure
#            writing, seen from behind (Jose Marti the night before he was killed; his face is never shown).
#   surround dusk, 1874 (Ten Years' War, shot 3.2): a clearing in the manigua (tall grass and scrub) below low hills,
#            cane and palms beyond. Calixto Garcia stands alone in the middle, seen from behind; Spanish soldiers close
#            in from the brush on three sides, bayonets levelled. The moment before: nothing happens in the picture.
# The pictures are meant to be sombre, plain and respectful: no faces, nobody shown sick or dead, figures small and mostly
# seen from behind.
#
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/countryside.py -- <out_dir> [scale%] [mode]
#   (Blender 4.1, EEVEE legacy; set CARDS=1 so the kit people become flat cards)
#   mode: still (default)  one frame from camera $CAM, written to <out_dir>/countryside_<area>_<cam>.png
#         anim             the move $CAM, frames to <out_dir>/<cam>/0000.png ... (resumable; $FORCE=1 re-renders)
#   $CAM   farm: wide | detail      burning: road | far | walk (anim, 8 s)
#          town: wire | high | tower | push (anim, 8 s)      tent: desk | close | candle (anim, 6 s: black, the match, the
#          candle takes, the camera pulls back from the candle to the desk view)      surround: ring | closing (anim, 6 s)
#   $AREA  farm | burning | town | tent | surround (optional: taken from $CAM when left out)
#   $STEP  render every n-th frame of a move (previews); $FRAMES=a,b,c renders just those frames; $FRAME the still's frame
#   $PX    widthxheight of the full frame (default 1920x1080; previews use 960x540 at scale 50)
#
# Cards: farm_w, farm_m, spanish and garcia have real Ep 2 sprite sets (render/cards_hook.py SPRITE_SETS); the people in
# the camp use the farm sets too. Poses the hook cannot choose by itself (the sentry in profile, the bayonet advance,
# the soldier leaning on his rifle, people kept turned away) are pinned per person with the shared helper
# ep2/blender/card_poses.py (POSE[root name] = cell, mirrored to the way the figure faces; see put()). Marti (marti_back) has no sprite yet: this script paints a placeholder under the
# name the hook looks up (ph_marti_back_<k>), a seated man from behind. Garcia's sprite is the 1898 general (white
# hair); in the 1874 scene he is only seen from behind, small, against the dusk. Without CARDS=1 the plain 3D kit
# figures show: the set is designed for cards.
#
# Sources and assumptions (see the chapter notes for the narration's sources):
#   - bohio and tobacco shed: the common 1890s country house of western and central Cuba, palm-board (tabla de palma)
#     or yagua walls under a steep guano thatch; the layout of this one farm is invented.
#   - reconcentration (Weyler's orders, 1896 to 1897): palm-leaf huts of about 10 by 15 feet with dirt floors, crowded
#     inside a trench and a barbed-wire fence guarded by Spanish troops (the description the script uses). The
#     watchtower's design, the number and arrangement of the huts, the town and its church are invented; real towns
#     were usually guarded from small forts (fortines) of wood, stone or earth.
#   - Spanish troops: rayadillo (blue-and-white striped cotton), straw hats, Mauser rifles. The flag is the plain
#     red-yellow-red without the arms.
#   - Marti wrote his unfinished letter to Manuel Mercado in camp at Dos Rios on May 18, 1895. The tent, the candle in a
#     bottle and the ammunition box are staging; the record does not describe his shelter that night. No moon is shown.
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(HERE, '..', '..', 'tests', 'ep2_preview', 'countryside'))
SCALE = int(argv[1]) if len(argv) > 1 else 100
MODE = argv[2] if len(argv) > 2 else 'still'
CAMN = os.environ.get('CAM', 'wide')
CAM_AREA = {'wide': 'farm', 'detail': 'farm', 'road': 'burning', 'far': 'burning', 'walk': 'burning',
            'wire': 'town', 'high': 'town', 'tower': 'town', 'push': 'town', 'desk': 'tent', 'close': 'tent', 'candle': 'tent',
            'ring': 'surround', 'closing': 'surround'}
AREA = os.environ.get('AREA') or CAM_AREA[CAMN]
MOVES = {'walk': 8.0, 'push': 8.0, 'candle': 6.0, 'closing': 6.0}
HOLDS = {'candle': 2.0}                                      # seconds the camera holds its first framing before it moves
if CAMN in MOVES and len(argv) <= 2:
    MODE = 'anim'
KIT = os.path.join(HERE, '..', '..', 'tests', 'blender_church')
EP1 = os.path.join(HERE, '..', '..', 'ep1', 'blender')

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
person, stand, bake, WALK = PG['person'], PG['stand'], PG['bake'], PG['WALK']
sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target', 'Human Armature', 'Human_Mesh'}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
# SEC=<seconds> renders $CAM as a motion clip for the cut: 24 fps, a gentle camera drift (MOTION_CAMS below) and the
# life pass (wind, embers, walkers, animals, flicker; see 'life' below), frames to <out_dir>/<cam>/0000.png ...
MOT_SEC = float(os.environ.get('SEC', '0') or 0)
if MOT_SEC:
    MODE = 'anim'
FPS = 24 if MOT_SEC else 30
RND = random.Random(1896)
FX = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FX)
BURN, TOWN, TENT, FARM = AREA == 'burning', AREA == 'town', AREA == 'tent', AREA in ('farm', 'burning')
SURR = AREA == 'surround'
N = (int(round(MOT_SEC * FPS)) if MOT_SEC else int(MOVES.get(CAMN, 8.0) * FPS)) if MODE == 'anim' else 1
sc.frame_start, sc.frame_end = 0, max(0, N - 1)
TQ = [math.floor(f / FPS * 12) / 12 for f in range(max(N, 1))]       # scene time stepped at 12 fps
if MODE == 'anim':
    st_ = int(os.environ.get('STEP', '1'))
    FRS = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else list(range(0, N, st_))
else:
    FRS = [int(os.environ.get('FRAME', '0'))]

# ---- cameras (position, look-at, lens, what to focus on, f-stop); moves go from the first to the second pair, eased
RX = 22.0                                                    # the farm's road runs north-south along x = RX
CAMS = {
    'farm': {'wide': ((0.5, -20.0, 2.6), (0.2, 6.0, 2.5), 24, (0.0, 2.0, 2.0), 4.0),          # plate S3's view
             'detail': ((-1.5, -17.5, 1.5), (5.2, 4.0, 2.1), 50, (3.6, -8.6, 1.2), 4.0)},
    'burning': {'road': ((RX + 0.6, -52.0, 1.3), (8.0, 3.0, 4.6), 42, (RX, -34.0, 1.2), 4.0),
                'far': ((-60.0, -99.0, 1.6), (0.0, 5.0, 9.5), 50, (-9.0, 3.0, 3.0), 2.8),
                'walk': (((RX + 0.6, -55.0, 1.3), (8.0, 0.0, 4.4)), ((RX + 0.6, -51.5, 1.3), (8.0, 3.5, 4.6)), 42, (RX, -34.0, 1.2), 4.0)},
    'town': {'wire': ((0.0, -7.0, 1.5), (-8.0, 20.0, 3.4), 28, (-4.0, 2.0, 1.2), 4.0),
             'high': ((30.0, -9.0, 10.5), (-6.0, 22.0, 3.0), 26, (4.0, 10.0, 0.0), 8.0),         # plate S4's view
             'tower': ((-7.4, -8.4, 1.45), (-12.0, 3.6, 5.9), 40, (-12.4, 3.6, 5.5), 5.6),
             'push': (((5.0, -9.0, 1.55), (-4.4, 20.0, 3.6)), ((-1.0, -9.0, 1.55), (-10.4, 20.0, 3.6)), 28, (-4.0, 0.0, 1.2), 4.0)},
    'tent': {'desk': ((0.4, -2.8, 1.4), (-0.4, 1.0, 1.0), 26, (-0.72, 0.95, 1.0), 4.0),       # plate S12's view; Marti behind, left
             'close': ((0.05, -0.2, 1.08), (-0.51, 1.09, 1.02), 45, (-0.6, 1.0, 1.0), 2.8),     # over his shoulder onto the candle
             'candle': (((0.05, -0.2, 1.08), (-0.51, 1.09, 1.02)), ((0.4, -2.8, 1.4), (-0.4, 1.0, 1.0)), 34, (-0.66, 0.97, 1.0), 4.0)},
    'surround': {'ring': ((2.4, -10.5, 1.2), (1.6, 10.0, 2.6), 32, (0.0, 0.0, 1.0), 5.6),      # behind Garcia, the soldiers closing
                 'closing': (((2.4, -10.5, 1.2), (1.6, 10.0, 2.6)), ((1.6, -6.6, 1.3), (1.2, 10.0, 2.6)), 32, (0.0, 0.0, 1.0), 5.6)},
}
CSPEC = CAMS[AREA][CAMN]
EYE = Vector(CSPEC[0][0] if isinstance(CSPEC[0][0], tuple) else CSPEC[0])

# ---- palette
EARTH, EARTH_DK, EARTH_LT, ROADC, RUT = '#a5553a', '#7d3f2c', '#b96a48', '#b0603f', '#6b3626'
GRASS, GRASS_DK, GRASS_DRY, PASTURE = '#77893f', '#5b6e34', '#a59a58', '#7f9a4a'
MOGOTE = '#7d927c'
CANE, CANE_LT, CANE_DK, STALK = '#5f7a38', '#86a04c', '#3a4a2c', '#9a8f55'
TOB, TOB_LT, TOB_DK = '#4f7a3c', '#6f9a4a', '#3b5d32'
THATCH = ['#c4ad70', '#b9a164', '#cfba82', '#a58d55']
THATCH_OLD = ['#a39878', '#8f8468', '#b3a888', '#7d735c']
THATCH_BURNT = ['#4a3f33', '#2f2823', '#6b5a44']
BOARD, BOARD_DK, BATTEN = '#d2cdbd', '#b5b0a0', '#9a9584'
WOOD, WOOD_DK, WOOD_GREY = '#8a6a48', '#5e4632', '#8f8676'
CHAR, ASH = '#2a2420', '#57504a'
PALM_TRUNK, PALM_SHAFT = '#b9b3a2', '#6f8f4a'
FROND = ['#4f6d38', '#5d7d3e', '#6b8a44']
BANANA = ['#6f9a46', '#86ad52', '#5a8440']
STONE, STONE_DK = '#a39d8e', '#7f796c'
HILL_NEAR, HILL_FAR = '#6f8e7c', '#8fa6b8'
TILE = ['#b0664a', '#9a563e', '#bd7a5a', '#8a5240']
LIME = ['#e4dcc8', '#d9c9a2', '#cfd3c6', '#dcc0a0']
WIRE, POST = '#4a4640', '#7a6a55'
RAY, RAY_DK = '#aab7c2', '#7f90a3'
CANVAS = '#d8cdb0'
DARK = '#2a241d'


class MB:
    """one mesh from many coloured boxes and polygons, so the scene stays light"""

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

    def box(s, x0, y0, z0, x1, y1, z1, col, R=None, piv=None):
        vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        if R is not None:
            p = Vector(piv) if piv else Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
            vs = [tuple(p + R @ (Vector(v) - p)) for v in vs]
        s.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)

    def cyl(s, p0, p1, r0, r1, col, n=6, caps=True):
        p0, p1 = Vector(p0), Vector(p1)
        rot = (p1 - p0).to_track_quat('Z', 'Y').to_matrix()
        vs = [p0 + rot @ Vector((r0 * math.cos(2 * math.pi * k / n), r0 * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        vs += [p1 + rot @ Vector((r1 * math.cos(2 * math.pi * k / n), r1 * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        fs = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        if caps:
            fs += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        s.poly(vs, fs, col)

    def rock(s, x, y, r, col, rr, z=0.0):
        k = [rr.uniform(0.7, 1.3) for _ in range(6)]
        vs = [(x + r * k[0], y, z + r * 0.2), (x - r * k[1], y, z + r * 0.2), (x, y + r * k[2], z + r * 0.2), (x, y - r * k[3], z + r * 0.2),
              (x + r * 0.1, y, z + r * 0.75 * k[4]), (x, y, z - r * 0.3)]
        s.poly(vs, [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], col)

    def build(s, name, loc=(0, 0, 0), mats=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        me.validate()
        for c in s.cols:
            me.materials.append((mats or {}).get(c) or mat(c))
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


_EM = {}


def emis(hexcol, strength):
    k = (hexcol, strength)
    if k not in _EM:
        m = bpy.data.materials.new(f'em_{hexcol}_{strength}')
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        e = nt.nodes.new('ShaderNodeEmission')
        e.inputs['Color'].default_value = lin(hexcol)
        e.inputs['Strength'].default_value = strength
        o = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(e.outputs[0], o.inputs['Surface'])
        _EM[k] = m
    return _EM[k]


def glow(ob, hexcol, strength):
    ob.data.materials.clear()
    ob.data.materials.append(emis(hexcol, strength))
    return ob


def axis(lo, hi, near, fine, coarse):
    """grid lines from lo to hi: `fine` apart within `near` of zero, growing coarser outside"""
    out, v = [0.0], 0.0
    while v < hi:
        v += fine if v < near else min(coarse, fine + (v - near) * 0.35)
        out.append(min(v, hi))
    v = 0.0
    while v > lo:
        v -= fine if -v < near else min(coarse, fine + (-v - near) * 0.35)
        out.insert(0, max(v, lo))
    return out


def ground(name, xs, ys, hfun, col):
    nx = len(xs)
    verts = [(x, y, hfun(x, y)) for y in ys for x in xs]
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(ys) - 1) for i in range(nx - 1)]
    return mesh_from(name, verts, faces, col)


def hills(name, r0, r1, hmax, col, seed, na=110, nr=6, zb=-2.0):
    """a ring of hills round the stage: a ragged ridge line between r0 and r1"""
    rr = random.Random(seed)
    ph = [rr.uniform(0, 6.28) for _ in range(5)]
    verts, faces = [], []
    for j in range(nr + 1):
        u = j / nr
        r = r0 + (r1 - r0) * u
        for i in range(na):
            a = 2 * math.pi * i / na
            p = 0.5 + 0.26 * math.sin(3 * a + ph[0]) + 0.2 * math.sin(7 * a + ph[1]) + 0.12 * math.sin(13 * a + ph[2]) + 0.07 * math.sin(29 * a + ph[3])
            z = hmax * max(0.1, p) * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.8 * rr.uniform(0.86, 1.14)
            verts.append((r * math.cos(a), r * math.sin(a), zb + z))
    for j in range(nr):
        for i in range(na):
            a, b = j * na + i, j * na + (i + 1) % na
            faces += [(a, b, b + na), (a, b + na, a + na)] if (i + j) % 2 else [(a, b, a + na), (b, b + na, a + na)]
    return mesh_from(name, verts, faces, col)


def patch(mb, x, y, r, col, rr, z=0.03, n=10, sq=1.0):
    a0 = rr.uniform(0, 6.28)
    vs = []
    for k in range(n):
        q = r * rr.uniform(0.45, 1.25)
        vs.append((x + q * math.cos(a0 + 2 * math.pi * k / n), y + sq * q * math.sin(a0 + 2 * math.pi * k / n), z))
    mb.poly(vs, [tuple(range(n))], col)


def tuft(mb, x, y, h, rr, cols, z=0.0, n=5):
    for k in range(n):
        a = rr.uniform(0, 6.28)
        d = Vector((math.cos(a), math.sin(a), 0))
        s_ = Vector((-d.y, d.x, 0)) * 0.035
        b = Vector((x, y, z)) + d * rr.uniform(0, 0.08)
        tip = b + d * h * rr.uniform(0.25, 0.7) + Vector((0, 0, h * rr.uniform(0.6, 1.1)))
        mb.poly([b - s_, b + s_, tip], [(0, 1, 2)], cols[rr.randrange(len(cols))])


def thatch(mb, a0, a1, b0, b1, ze, zr, over=0.45, layers=4, cols=THATCH, seed=0, keep=1.0, ridge='x', strip=0.22, rag=0.1,
           core=DARK, cap=True, lift=0.05):
    """a gable roof in overlapping layers of strips with ragged lower edges (thatch; with rag near 0, rows of tiles).
    a = along the ridge, b = across it. keep < 1 leaves strips out (a roof half burned away)."""
    rr = random.Random(seed)
    P = (lambda a, b, z: (a, b, z)) if ridge == 'x' else (lambda a, b, z: (b, a, z))
    bm_, half = (b0 + b1) / 2, (b1 - b0) / 2
    tmax = 1 + over / half
    n = max(2, int((a1 - a0 + 2 * over) / strip))
    wa = (a1 - a0 + 2 * over) / n
    for side in (-1, 1):
        for L in range(layers):
            t0 = max(0.0, tmax * L / layers - 0.08)
            lf = lift + 0.045 * (layers - 1 - L)
            for k in range(n):
                if rr.random() > keep:
                    continue
                aa = a0 - over + k * wa
                t1 = tmax * (L + 1) / layers + rr.uniform(0, rag)
                t1b = t1 + rr.uniform(-rag, rag) * 0.6
                l2 = lf + rr.uniform(0, 0.03)
                q = [P(aa, bm_ + side * half * t0, zr - (zr - ze) * t0 + l2), P(aa + wa, bm_ + side * half * t0, zr - (zr - ze) * t0 + l2),
                     P(aa + wa, bm_ + side * half * t1b, zr - (zr - ze) * t1b + l2 - 0.02), P(aa, bm_ + side * half * t1, zr - (zr - ze) * t1 + l2 - 0.02)]
                mb.poly(q, [(0, 1, 2, 3)], cols[min(len(cols) - 1, int(rr.random() ** 1.6 * len(cols)))])
    if core:
        mb.poly([P(a0, b0, ze), P(a0, b1, ze), P(a0, bm_, zr), P(a1, b0, ze), P(a1, b1, ze), P(a1, bm_, zr)],
                [(0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 2), (3, 5, 4)], core)
    if cap:
        mb.cyl(P(a0 - over * 0.9, bm_, zr + lift + 0.1), P(a1 + over * 0.9, bm_, zr + lift + 0.1), 0.13, 0.13, cols[0], n=6)


def fence(mb, pts, rr, h=1.15, rails=3, col=WOOD_GREY, gap=None):
    """a split-rail fence along a line of points: rough posts, crooked rails"""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(L / 2.6))
        for k in range(n + 1):
            u = k / n
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            hh = h + rr.uniform(-0.08, 0.14)
            mb.cyl((x, y, 0), (x + rr.uniform(-0.04, 0.04), y + rr.uniform(-0.04, 0.04), hh), 0.075, 0.06, WOOD_DK if k % 3 == 0 else col, n=5)
            if k < n:
                xb, yb = x0 + (x1 - x0) * (k + 1) / n, y0 + (y1 - y0) * (k + 1) / n
                for j in range(rails):
                    z = 0.3 + j * (h - 0.42) / max(1, rails - 1)
                    mb.cyl((x, y, z + rr.uniform(-0.05, 0.05)), (xb, yb, z + rr.uniform(-0.05, 0.05)), 0.04, 0.035, col if (j + k) % 2 else '#a0947f', n=4)


MOVERS = []                                                  # (object, phase, amplitude): palm crowns, banana leaves, flags


def frond_geo(mb, origin, ang, L, up, col, droop=0.6, wd=0.5):
    ox, oy, oz = origin
    ca, sa = math.cos(ang), math.sin(ang)
    verts, faces, seg = [], [], 6
    for i in range(seg + 1):
        s = i / seg
        px, pz = L * s, L * (up * s - droop * s * s)
        w_ = wd * math.sin(math.pi * min(1, s * 1.1)) + 0.05
        for dy, dz in ((-w_, -0.3 * w_), (0, 0.1), (w_, -0.3 * w_)):
            verts.append((ox + px * ca - dy * sa, oy + px * sa + dy * ca, oz + pz + dz))
    for i in range(seg):
        a = i * 3
        faces += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    mb.poly(verts, faces, col)


def royal_palm(mb, x, y, h, seed, name=None, n=13, L=4.2):
    """a royal palm: a pale, smooth, slightly swollen trunk, a green crownshaft, a head of arching fronds. With a name
    the crown is its own object (it sways); otherwise it goes into the same mesh."""
    rr = random.Random(seed)
    prof = [(0.0, 0.34), (0.08, 0.27), (0.35, 0.25), (0.6, 0.3), (0.85, 0.24), (1.0, 0.2)]
    lean = rr.uniform(-0.03, 0.03)
    P = lambda s: Vector((x + lean * h * s * s, y, h * s))
    for (s0, r0), (s1, r1) in zip(prof, prof[1:]):
        mb.cyl(P(s0), P(s1), r0, r1, PALM_TRUNK, n=7, caps=False)
    top = P(1.0)
    mb.cyl(top, top + Vector((0, 0, 1.5)), 0.2, 0.13, PALM_SHAFT, n=7)
    cmb = MB() if name else mb
    o = (0, 0, 0) if name else tuple(top + Vector((0, 0, 1.4)))
    for k in range(n):
        frond_geo(cmb, o, 2 * math.pi * k / n + rr.uniform(-0.2, 0.2), L * rr.uniform(0.85, 1.1), rr.uniform(0.05, 0.75), FROND[k % 3], droop=rr.uniform(0.5, 0.75))
    cmb.poly([(o[0], o[1], o[2]), (o[0] + 0.05, o[1], o[2] + 1.6), (o[0] - 0.05, o[1] + 0.05, o[2] + 1.6)], [(0, 1, 2)], FROND[2])   # the unopened spear
    if name:
        ob = cmb.build(name, tuple(top + Vector((0, 0, 1.4))))
        MOVERS.append((ob, rr.uniform(0, 6), 0.03))


def banana(mb, x, y, h, seed):
    rr = random.Random(seed)
    mb.cyl((x, y, 0), (x + rr.uniform(-0.1, 0.1), y, h * 0.55), 0.13, 0.08, '#8a9a5a', n=6, caps=False)
    for k in range(7):
        a = 2 * math.pi * k / 7 + rr.uniform(-0.3, 0.3)
        frond_geo(mb, (x, y, h * 0.5), a, h * rr.uniform(0.55, 0.8), rr.uniform(0.7, 1.5), BANANA[k % 3], droop=rr.uniform(0.9, 1.5), wd=0.36)
    if rr.random() < 0.6:                                     # a hanging bunch
        mb.cyl((x + 0.2, y + 0.1, h * 0.5), (x + 0.3, y + 0.15, h * 0.28), 0.1, 0.13, '#8fa03e', n=6)


def tobacco_plant(mb, x, y, rr, h=1.0):
    mb.poly([(x - 0.02, y, 0), (x + 0.02, y, 0), (x, y, h)], [(0, 1, 2)], TOB_DK)
    for k in range(6):
        a = k * 2.4 + rr.uniform(-0.3, 0.3)
        z = h * (0.15 + 0.14 * k)
        L = 0.5 * (1 - 0.09 * k) * rr.uniform(0.85, 1.15)
        d = Vector((math.cos(a), math.sin(a), 0))
        s_ = Vector((-d.y, d.x, 0)) * L * 0.3
        b = Vector((x, y, z))
        mb.poly([b, b + d * L * 0.5 + s_ + Vector((0, 0, 0.12)), b + d * L - Vector((0, 0, 0.06)), b + d * L * 0.5 - s_ + Vector((0, 0, 0.12))], [(0, 1, 2, 3)],
                (TOB, TOB_LT, TOB_DK)[(k + rr.randrange(2)) % 3])


def tobacco_field(name, x0, y0, x1, y1, seed, rs=1.15, ps=0.75, skip=None):
    rr = random.Random(seed)
    mb = MB()
    for i in range(int((x1 - x0) / rs)):
        x = x0 + (i + 0.5) * rs
        mb.poly([(x - 0.3, y0, 0.03), (x + 0.3, y0, 0.03), (x + 0.3, y1, 0.09), (x - 0.3, y1, 0.09)], [(0, 1, 2, 3)], EARTH_DK)      # the hilled row
        for j in range(int((y1 - y0) / ps)):
            y = y0 + (j + 0.5) * ps + rr.uniform(-0.1, 0.1)
            if rr.random() < 0.06 or (skip and skip(x, y)):
                continue
            tobacco_plant(mb, x + rr.uniform(-0.08, 0.08), y, rr, rr.uniform(0.8, 1.15))
    return mb.build(name)


def cane_clump(mb, x, y, H, rr, cols):
    for k in range(3):
        bx, by = x + rr.uniform(-0.18, 0.18), y + rr.uniform(-0.18, 0.18)
        h = H * rr.uniform(0.75, 1.0)
        lx, ly = rr.uniform(-0.15, 0.15), rr.uniform(-0.15, 0.15)
        mb.poly([(bx - 0.03, by, 0), (bx + 0.03, by, 0), (bx + lx * h + 0.02, by + ly * h, h), (bx + lx * h - 0.02, by + ly * h, h)], [(0, 1, 2, 3)], STALK)
        top = Vector((bx + lx * h, by + ly * h, h))
        for j in range(3):
            a = rr.uniform(0, 2 * math.pi)
            L, up = rr.uniform(0.9, 1.5), rr.uniform(0.3, 0.9)
            d = Vector((math.cos(a), math.sin(a), 0))
            s_ = Vector((-d.y, d.x, 0)) * 0.07
            base = top - Vector((0, 0, rr.uniform(0.0, 0.6)))
            mid = base + d * L * 0.5 + Vector((0, 0, up * L * 0.55))
            tip = base + d * L + Vector((0, 0, up * L * 0.25 - 0.35 * L))
            mb.poly([base - s_ * 0.4, base + s_ * 0.4, mid + s_, mid - s_, tip], [(0, 1, 2, 3), (3, 2, 4)], cols[(k + j) % len(cols)])


def cane_field(name, x0, y0, x1, y1, H, seed, edges='SWEN', cols=(CANE, CANE_LT, '#6e8c40')):
    """a block of cane: a dark core, a jagged top, and stools of real stalks and blades along the edges that are seen"""
    rr = random.Random(seed)
    mb = MB()
    mb.box(x0 + 1.0, y0 + 1.0, 0, x1 - 1.0, y1 - 1.0, H * 0.62, CANE_DK)
    nx, ny = max(2, int((x1 - x0) / 2.6)), max(2, int((y1 - y0) / 2.6))
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            e = i in (0, nx) or j in (0, ny)
            verts.append((x0 + 0.6 + (x1 - x0 - 1.2) * i / nx, y0 + 0.6 + (y1 - y0 - 1.2) * j / ny, H * (0.6 if e else rr.uniform(0.82, 1.12))))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces += [(a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)] if (i + j) % 2 else [(a, a + 1, a + nx + 1), (a + 1, a + nx + 2, a + nx + 1)]
    mb.poly(verts, faces, cols[0])
    for row in range(3):
        d = 0.5 + row * 1.2
        if 'S' in edges:
            for k in range(int((x1 - x0) / 0.8)):
                cane_clump(mb, x0 + (k + 0.5) * 0.8, y0 + d, H * rr.uniform(0.9, 1.1), rr, cols)
        if 'N' in edges:
            for k in range(int((x1 - x0) / 0.8)):
                cane_clump(mb, x0 + (k + 0.5) * 0.8, y1 - d, H * rr.uniform(0.9, 1.1), rr, cols)
        if 'W' in edges:
            for k in range(int((y1 - y0) / 0.8)):
                cane_clump(mb, x0 + d, y0 + (k + 0.5) * 0.8, H * rr.uniform(0.9, 1.1), rr, cols)
        if 'E' in edges:
            for k in range(int((y1 - y0) / 0.8)):
                cane_clump(mb, x1 - d, y0 + (k + 0.5) * 0.8, H * rr.uniform(0.9, 1.1), rr, cols)
    return mb.build(name)


def road(mb, pts, w, rr, tufts=None):
    """a dirt road: the bed, two wheel ruts, a strip of grass down the middle, stones and tufts along the verges"""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = Vector((x1 - x0, y1 - y0, 0))
        L = d.length
        d.normalize()
        nr = Vector((-d.y, d.x, 0))
        n = max(1, int(L / 6))
        for k in range(n):
            a, b = Vector((x0, y0, 0)) + d * L * k / n, Vector((x0, y0, 0)) + d * L * (k + 1) / n
            w0, w1 = w / 2 + rr.uniform(-0.2, 0.25), w / 2 + rr.uniform(-0.2, 0.25)
            Z = Vector((0, 0, 0.035))
            mb.poly([a - nr * w0 + Z, a + nr * w0 + Z, b + nr * w1 + Z, b - nr * w1 + Z], [(0, 1, 2, 3)], ROADC if k % 3 else EARTH_LT)
            for side in (-0.72, 0.72):
                o = nr * side
                Z2 = Vector((0, 0, 0.06))
                mb.poly([a + o - nr * 0.2 + Z2, a + o + nr * 0.2 + Z2, b + o + nr * 0.22 + Z2, b + o - nr * 0.22 + Z2], [(0, 1, 2, 3)], RUT)
            if (tufts is None or tufts(a)) and L * k / n < 160:
                for j in range(5):
                    p = a + d * rr.uniform(0, L / n) + nr * rr.uniform(-0.2, 0.2)
                    tuft(mb, p.x, p.y, rr.uniform(0.1, 0.22), rr, (GRASS, GRASS_DRY), z=0.05, n=4)
                for j in range(8):
                    p = a + d * rr.uniform(0, L / n) + nr * rr.choice((-1, 1)) * (w / 2 + rr.uniform(0.0, 0.9))
                    tuft(mb, p.x, p.y, rr.uniform(0.2, 0.55), rr, (GRASS, GRASS_DK, GRASS_DRY), n=6)
                for j in range(5):
                    p = a + d * rr.uniform(0, L / n) + nr * rr.uniform(-1, 1) * (w / 2 + 0.3)
                    mb.rock(p.x, p.y, rr.uniform(0.05, 0.16), STONE if j % 2 else STONE_DK, rr, z=0.04)


def birds(name, centre, n, spread, seed, size=0.7):
    rr = random.Random(seed)
    vs, fs = [], []
    for k in range(n):
        c = Vector((rr.uniform(-1, 1) * spread, rr.uniform(-1, 1) * spread, rr.uniform(-0.2, 0.2) * spread))
        a = rr.uniform(0, 6.28)
        d, s_ = Vector((math.cos(a), math.sin(a), 0)) * size, Vector((-math.sin(a), math.cos(a), 0)) * size
        i = len(vs)
        up = rr.uniform(0.15, 0.5) * size
        vs += [tuple(c + d * 0.25), tuple(c - d * 0.25), tuple(c + s_ * 1.6 + Vector((0, 0, up))), tuple(c - s_ * 1.6 + Vector((0, 0, up)))]
        fs += [(i, i + 1, i + 2), (i + 1, i, i + 3)]
    ob = mesh_from(name, vs, fs, '#2b2a2c')
    ob.location = centre
    return ob


# ================================================================ the ground, the hills, the sky's furniture
def flat(x, y):
    d = math.hypot(x, y)
    return 0.0 if d < 170 else min(1.0, (d - 170) / 200) * (2.5 * math.sin(x * 0.011) * math.cos(y * 0.013) + 1.2 * math.sin(x * 0.03 + y * 0.02))


PROF = ((-4.6, 0.0), (-4.2, -0.1), (-3.3, -1.25), (-2.5, -1.3), (-1.6, 0.05), (-1.1, 0.4), (-0.4, 0.05), (0.0, 0.0))
WX0 = -16.0                                                  # the wire's west side (the south side is y = 0)


def trench(x, y):
    """the town's ditch outside the wire, along the south and west sides: about 3 m wide, 1.3 m deep, the spoil banked
    on the inner side"""
    d = min(y, x - WX0)
    k = max(0.0, min(1.0, (84 - x) / 6)) * max(0.0, min(1.0, (70 - y) / 6))
    z = 0.0
    for (ya, za), (yb, zb) in zip(PROF, PROF[1:]):
        if ya <= d <= yb:
            z = za + (zb - za) * (d - ya) / (yb - ya)
    return z * k + flat(x, y) + (0.05 * math.sin(x * 1.3 + y * 0.9) if -4.6 < d < 0 else 0.0)


if TOWN:
    ys = sorted(set(axis(-900, 900, 100, 6, 150) + [-4.6, -4.2, -3.3, -2.5, -1.6, -1.1, -0.4]))
    xs = sorted(set(axis(-900, 900, 96, 3, 150) + [WX0 + p for p, _ in PROF]))
    ground('ground', xs, ys, trench, '#857c6a')
elif not TENT:
    ground('ground', axis(-900, 900, 120, 8, 150), axis(-900, 900, 120, 8, 150), flat, PASTURE)
else:
    ground('ground', axis(-900, 900, 30, 5, 150), axis(-900, 900, 30, 5, 150), flat, '#4a4a34')
hills('hills_near', 520, 900, 28 if FARM else 70, HILL_NEAR, 5)
hills('hills_far', 1100, 1900, 300, HILL_FAR, 9, zb=-10)

# the middle distance: a patchwork of fields, lines of palms and clumps of trees, shared by the daylight areas
if not TENT:
    mb = MB()
    rr = random.Random(77)
    for k in range(150):
        a, r = rr.uniform(0, 6.28), rr.uniform(150, 520)
        x, y = r * math.cos(a), r * math.sin(a)
        w_, d_ = rr.uniform(30, 80), rr.uniform(20, 50)
        if TOWN:
            col = rr.choice(('#5a5046', '#6b5d4c', '#7d6e58', '#4a443e', '#8a7a62', '#6f6a4e'))          # burned and abandoned
            hh = 0.05
        else:
            col = rr.choice((CANE, CANE_LT, '#6e8c40', TOB, EARTH, GRASS_DRY, '#8e9e55', CANE))
            hh = 0.05 if col in (EARTH, GRASS_DRY) else rr.uniform(0.8, 3.2)
        zf = flat(x, y)
        mb.box(x - w_ / 2, y - d_ / 2, zf - 1, x + w_ / 2, y + d_ / 2, zf + hh, col)
    for k in range(70):
        a, r = rr.uniform(0, 6.28), rr.uniform(190, 560)
        x, y = r * math.cos(a), r * math.sin(a)
        if TOWN and rr.random() < 0.5:
            continue
        ico(f'tree{k}', (x, y, flat(x, y) + 3.5), rr.uniform(4, 7), rr.choice(('#4a6238', '#55703c', '#3f5533')) if not TOWN else '#4d5a40', 1, (1.3, 1.2, 0.9), seed=k)
    mb.build('fields_far')
    pm = MB()
    royal_palm(pm, 0, 0, 16, 500)
    PALM_T = pm.build('palm_template')
    PALM_T.hide_render = True
    for k in range(90 if not TOWN else 30):
        a, r = rr.uniform(0, 6.28), rr.uniform(130, 520)
        s_ = rr.uniform(0.8, 1.25)
        inst(PALM_T, f'fpalm{k}', (r * math.cos(a), r * math.sin(a), flat(r * math.cos(a), r * math.sin(a))), rr.uniform(0, 6.28), (s_, s_, s_))

CLOUDS = []


def clouds(light, shadow, spots, seed=3, hk=0.4):
    cm = FX['soft_mat']('cloud', light, shadow, lo=0.15, hi=1.25, feather=0.6, shadows=False)
    for ci, (cx, cy, cz, cw) in enumerate(spots):
        CLOUDS.extend(FX['bank'](f'cl{ci}', (cx, cy, cz), cw * 2.0, cm, seed=ci + seed, n=3, height=cw * hk))


# ================================================================ the farm (peaceful, or burning)
HX0, HX1, HY0, HY1, HWALL, HRIDGE = -12.6, -5.2, 1.0, 6.0, 2.35, 5.6       # the bohio
SX0, SX1, SY0, SY1, SPOST, SRIDGE = 2.4, 9.8, 6.5, 12.5, 2.7, 5.2      # the tobacco shed
FLAMES = []
if FARM:
    rr = random.Random(11)
    # ---- the yard (after plate S3: red earth running from the lens back between the house and the shed), the road
    # along the east side (x = RX, the families' road), the cart track across the south, the lane out to the road
    mb = MB()
    yard = [(-4.6, -27), (6.6, -27), (6.4, -5.4), (13.5, -1.0), (12.5, 6.0), (10.6, 6.2), (10.6, 14), (1.6, 14), (1.8, 5.4), (-4.6, 1.0), (-13.6, 0.0), (-14.0, -5.2), (-4.8, -5.6)]
    mb.poly([(x, y, 0.03) for x, y in yard], [tuple(range(len(yard)))], EARTH)
    mb.poly([(-14.0, -0.6, 0.03), (-4.2, -0.6, 0.03), (-4.2, 7.2, 0.03), (-14.0, 7.2, 0.03)], [(0, 1, 2, 3)], EARTH)
    inyard = lambda x, y: (-4.6 < x < 6.4 and -27 < y < 1) or (-14 < x < 13 and -5.4 < y < 0.8) or (-4.6 < x < 10.4 and 0.8 <= y < 6.4)
    for k in range(300):                                     # trampled, swept and damp patches
        x, y = rr.uniform(-14, 13), rr.uniform(-26, 8)
        if inyard(x, y):
            patch(mb, x, y, rr.uniform(0.3, 1.5), rr.choice(('#ad5c40', '#9c4f36', ROADC, '#a0553a', '#b26244')), rr, z=0.045 + 0.004 * (k % 4), sq=0.5)
    for k in range(160):
        x, y = rr.uniform(-14, 13), rr.uniform(-26, 8)
        if inyard(x, y):
            mb.rock(x, y, rr.uniform(0.03, 0.11), STONE if k % 2 else STONE_DK, rr, z=0.04)
    for k in range(26):
        x, y = rr.uniform(-4.4, 6.2), rr.uniform(-25, 2)
        tuft(mb, x, y, rr.uniform(0.15, 0.4), rr, (GRASS, GRASS_DRY), z=0.03, n=6)
    road(mb, [(RX, -260), (RX, 300)], 3.6, rr)
    road(mb, [(-240, -100), (RX - 2, -100)], 3.0, rr, tufts=lambda p: p.x > -110)
    road(mb, [(8.0, 0.0), (14.5, 5.6), (RX - 1.6, 8.0)], 2.6, rr)
    for k in range(900):                                     # grass round the yard, along the fences, in the pasture
        x, y = rr.uniform(-30, 21), rr.uniform(-30, 20)
        if inyard(x, y) or (HX0 - 1.5 < x < HX1 + 1 and HY0 - 1.6 < y < HY1 + 1) or (SX0 - 1 < x < SX1 + 1 and SY0 - 1 < y < SY1 + 1) or (-13.8 < x < -5.2 and -17 < y < -6.2):
            continue
        tuft(mb, x, y, rr.uniform(0.2, 0.6), rr, (GRASS, GRASS_DK, GRASS_DRY), n=6)
    for k in range(60):
        x, y = rr.uniform(-34, 21), rr.uniform(-32, 20)
        if not inyard(x, y):
            patch(mb, x, y, rr.uniform(1.5, 5), rr.choice((GRASS, '#8aa24e', '#6f8a40', GRASS_DRY)), rr, z=0.02)
    mb.build('yard')

    # ---- the bohio: palm-board walls on a pole frame, a steep thatch, a porch on the south front
    mb = MB()
    roofc = THATCH_BURNT if BURN else THATCH
    wallc, wall2 = (BOARD, BOARD_DK) if not BURN else ('#a39478', '#6b5c48')
    mb.box(HX0, HY0, 0, HX1, HY1, HWALL, wallc)
    mb.box(HX0 - 0.06, HY0 - 0.06, 0, HX1 + 0.06, HY1 + 0.06, 0.22, '#8a7a62')            # the earth-stained foot of the wall
    nb = int((HX1 - HX0) / 0.34)
    for k in range(nb + 1):                                   # boards and battens, some darker, on the front and back
        x = HX0 + k * (HX1 - HX0) / nb
        mb.box(x - 0.035, HY0 - 0.05, 0.2, x + 0.035, HY0, HWALL, BATTEN)
        mb.box(x - 0.035, HY1, 0.2, x + 0.035, HY1 + 0.05, HWALL, BATTEN)
        if rr.random() < 0.3 and k < nb:
            mb.box(x + 0.04, HY0 - 0.02, 0.22, x + (HX1 - HX0) / nb - 0.04, HY0, HWALL - 0.02, wall2)
    nb = int((HY1 - HY0) / 0.34)
    for k in range(nb + 1):
        y = HY0 + k * (HY1 - HY0) / nb
        mb.box(HX0 - 0.05, y - 0.035, 0.2, HX0, y + 0.035, HWALL + 1.2, BATTEN)
        mb.box(HX1, y - 0.035, 0.2, HX1 + 0.05, y + 0.035, HWALL + 1.2, BATTEN)
    for x in (HX0, HX1):                                      # gable ends boarded up to the roof
        s = -1 if x == HX0 else 1
        ym = (HY0 + HY1) / 2
        mb.poly([(x, HY0, HWALL), (x, HY1, HWALL), (x, ym, HRIDGE - 0.1)], [(0, 1, 2)], wall2)
    for x in (HX0, HX1, (HX0 + HX1) / 2):
        for y in (HY0, HY1):
            mb.cyl((x, y, 0), (x, y, HWALL + 0.1), 0.09, 0.08, WOOD_DK, n=6)
    DOORX = HX1 - 2.1
    mb.box(DOORX - 0.5, HY0 - 0.07, 0.05, DOORX + 0.5, HY0 + 0.03, 2.0, DARK)                 # the open doorway
    mb.box(DOORX - 0.58, HY0 - 0.1, 0.0, DOORX - 0.5, HY0, 2.08, WOOD_DK)
    mb.box(DOORX + 0.5, HY0 - 0.1, 0.0, DOORX + 0.58, HY0, 2.08, WOOD_DK)
    mb.box(DOORX - 0.58, HY0 - 0.1, 2.0, DOORX + 0.58, HY0, 2.1, WOOD_DK)
    Rz = Matrix.Rotation(math.radians(-70), 3, 'Z')
    mb.box(DOORX + 0.5, HY0 - 0.1, 0.08, DOORX + 1.45, HY0 - 0.05, 1.98, WOOD, R=Rz, piv=(DOORX + 0.5, HY0 - 0.08, 1.0))   # the door, standing open
    for wx in (HX0 + 1.7,):                                    # windows: no glass, a board shutter propped open
        mb.box(wx - 0.4, HY0 - 0.07, 1.0, wx + 0.4, HY0 + 0.03, 1.8, DARK)
        mb.box(wx - 0.47, HY0 - 0.1, 0.93, wx + 0.47, HY0 - 0.02, 1.0, WOOD_DK)
        Rx = Matrix.Rotation(math.radians(-50), 3, 'X')
        mb.box(wx - 0.42, HY0 - 0.1, 1.0, wx + 0.42, HY0 - 0.06, 1.8, WOOD, R=Rx, piv=(wx, HY0 - 0.08, 1.8))
        mb.cyl((wx + 0.3, HY0 - 0.08, 1.02), (wx + 0.3, HY0 - 0.66, 1.28), 0.02, 0.02, WOOD_DK, n=4)
    mb.box(HX1 - 0.02, 6.4, 1.0, HX1 + 0.07, 7.2, 1.8, DARK)
    thatch(mb, HX0, HX1, HY0, HY1, HWALL, HRIDGE, over=0.6, layers=7, cols=roofc, seed=3, rag=0.13, keep=0.4 if BURN else 1.0,
           core=None if BURN else '#6b5d44', cap=not BURN)
    if BURN:                                                  # the roof frame showing through, black
        for k in range(8):
            x = HX0 + 0.2 + k * (HX1 - HX0 - 0.4) / 7
            ym = (HY0 + HY1) / 2
            mb.cyl((x, HY0 - 0.5, HWALL - 0.25), (x, ym, HRIDGE), 0.06, 0.05, CHAR, n=4)
            mb.cyl((x, HY1 + 0.5, HWALL - 0.25), (x, ym, HRIDGE), 0.06, 0.05, CHAR, n=4)
        mb.cyl((HX0 - 0.4, (HY0 + HY1) / 2, HRIDGE), (HX1 + 0.4, (HY0 + HY1) / 2, HRIDGE - 0.25), 0.08, 0.08, CHAR, n=5)
        for k in range(26):                                   # scorch creeping down the boards
            x = rr.uniform(HX0, HX1 - 0.4)
            mb.box(x, HY0 - 0.03, rr.uniform(0.9, 1.7), x + rr.uniform(0.3, 0.9), HY0 - 0.01, HWALL, rr.choice((CHAR, '#4a3f33', '#6b5a44')))
    else:
        for k in range(4):                                    # poles laid over the ridge to hold the thatch
            x = HX0 + 0.6 + k * (HX1 - HX0 - 1.2) / 3
            ym = (HY0 + HY1) / 2
            mb.cyl((x, ym - 1.3, HRIDGE - 1.5), (x, ym + 0.25, HRIDGE + 0.42), 0.035, 0.03, WOOD_DK, n=4)
            mb.cyl((x + 0.1, ym + 1.3, HRIDGE - 1.5), (x + 0.1, ym - 0.25, HRIDGE + 0.42), 0.035, 0.03, WOOD_DK, n=4)
    mb.build('bohio')

    # ---- the tobacco shed (its gable to the south, as in plate S3): posts, tie beams and king posts, a thatch roof,
    # rails along the back and one side, poles (cujes) of leaves hanging to cure
    mb = MB()
    pc = WOOD_DK if not BURN else CHAR
    xm = (SX0 + SX1) / 2
    for y in (SY0, (SY0 + SY1) / 2, SY1):
        for x in (SX0, SX1):
            mb.cyl((x, y, 0), (x + rr.uniform(-0.05, 0.05), y, SPOST), 0.1, 0.08, pc, n=6)
            mb.cyl((x, y, SPOST), (xm, y, SRIDGE), 0.06, 0.055, pc, n=5)
        mb.cyl((SX0 - 0.25, y, SPOST), (SX1 + 0.25, y, SPOST), 0.075, 0.075, pc, n=5)
        mb.cyl((xm, y, SPOST), (xm, y, SRIDGE), 0.065, 0.065, pc, n=5)
        for s in (-1, 1):
            mb.cyl((xm, y, SPOST + 0.1), (xm + s * (SX1 - SX0) / 4, y, (SPOST + SRIDGE) / 2), 0.045, 0.045, pc, n=4)
    for x in (SX0, SX1):
        mb.cyl((x, SY0 - 0.35, SPOST), (x, SY1 + 0.35, SPOST), 0.07, 0.07, pc, n=5)
    mb.cyl((xm, SY0 - 0.4, SRIDGE), (xm, SY1 + 0.4, SRIDGE), 0.06, 0.06, pc, n=5)
    thatch(mb, SY0, SY1, SX0, SX1, SPOST, SRIDGE, over=0.75, layers=4, cols=THATCH if not BURN else THATCH_BURNT, seed=8,
           keep=0.45 if BURN else 1.0, core=None, cap=not BURN, ridge='y')
    if not BURN:                                              # the dark underside of the roof
        mb.poly([(SX0, SY0, SPOST), (SX0, SY1, SPOST), (xm, SY1, SRIDGE - 0.03), (xm, SY0, SRIDGE - 0.03), (SX1, SY0, SPOST), (SX1, SY1, SPOST)], [(0, 1, 2, 3), (3, 2, 5, 4)], '#6b5a3c')
    for z in (0.45, 0.9, 1.35):
        mb.cyl((SX1, SY0, z), (SX1, SY1, z + rr.uniform(-0.04, 0.04)), 0.04, 0.035, WOOD_GREY if not BURN else CHAR, n=4)
        mb.cyl((SX0, SY1, z), (SX1, SY1, z + rr.uniform(-0.04, 0.04)), 0.04, 0.035, WOOD_GREY if not BURN else CHAR, n=4)
    LEAF = ['#8fa348', '#b3a64a', '#c2a04a', '#b08640', '#96703a']
    for j, z in enumerate((1.95, 2.5)):
        for i in range(5):
            y = SY0 + 0.6 + i * (SY1 - SY0 - 1.2) / 4
            if BURN and rr.random() < 0.5:
                continue
            mb.cyl((SX0 - 0.1, y, z), (SX1 + 0.1, y, z + rr.uniform(-0.04, 0.04)), 0.03, 0.03, WOOD if not BURN else CHAR, n=4)
            for k in range(17):
                x = SX0 + 0.3 + k * (SX1 - SX0 - 0.6) / 16 + rr.uniform(-0.05, 0.05)
                L = rr.uniform(0.5, 0.7)
                c = LEAF[min(4, int((i + j * 2 + rr.random() * 2) * 0.7))] if not BURN else rr.choice(('#5a4a36', CHAR))
                for sgn in (-1, 1):
                    yy = y + sgn * 0.06
                    mb.poly([(x, yy, z), (x - 0.11, yy + sgn * 0.03, z - L * 0.45), (x + rr.uniform(-0.04, 0.04), yy + sgn * 0.05, z - L), (x + 0.11, yy + sgn * 0.03, z - L * 0.45)], [(0, 1, 2, 3)], c)
    for k in range(4):                                        # bales and baskets under the shed
        x, y = SX0 + 1.0 + k * 1.4, SY1 - 0.8 + rr.uniform(-0.2, 0.2)
        mb.box(x - 0.4, y - 0.3, 0.0, x + 0.4, y + 0.3, 0.45 + 0.1 * (k % 2), '#9a8452' if not BURN else '#5a4a36')
        mb.box(x - 0.42, y - 0.06, 0.0, x + 0.42, y + 0.06, 0.47 + 0.1 * (k % 2), '#6b5a3a')
    mb.poly([(SX0 - 0.6, SY0 - 0.8, 0.045), (SX1 + 0.6, SY0 - 0.8, 0.045), (SX1 + 0.6, SY1 + 0.6, 0.045), (SX0 - 0.6, SY1 + 0.6, 0.045)], [(0, 1, 2, 3)], EARTH_DK)
    mb.build('shed')

    # ---- the well (a square crib of planks, a windlass, a bucket), the cart, the vegetable plot, small things
    mb = MB()
    WX, WY = 3.6, -8.6
    for k in range(5):
        o = 0.02 * (k % 2)
        mb.box(WX - 0.75 - o, WY - 0.75 - o, k * 0.17, WX + 0.75 + o, WY + 0.75 + o, k * 0.17 + 0.155, WOOD if k % 2 else '#7a5c40')
    mb.box(WX - 0.62, WY - 0.62, 0.8, WX + 0.62, WY + 0.62, 0.86, '#1f1c18')
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box(WX + sx * 0.8 - 0.06, WY + sy * 0.8 - 0.06, 0, WX + sx * 0.8 + 0.06, WY + sy * 0.8 + 0.06, 0.92, WOOD_DK)
        mb.box(WX + sx * 0.86 - 0.07, WY - 0.07, 0, WX + sx * 0.86 + 0.07, WY + 0.07, 2.15, WOOD_DK)
    mb.cyl((WX - 0.95, WY, 1.9), (WX + 0.95, WY, 1.9), 0.075, 0.075, WOOD, n=7)                 # the windlass
    mb.cyl((WX - 0.25, WY, 1.9), (WX + 0.25, WY, 1.9), 0.1, 0.1, '#c9b98d', n=7)                # rope wound on it
    mb.cyl((WX + 0.95, WY, 1.9), (WX + 1.3, WY, 1.9), 0.025, 0.025, '#3a3632', n=4)
    mb.cyl((WX + 1.3, WY, 1.9), (WX + 1.3, WY - 0.05, 1.58), 0.025, 0.025, '#3a3632', n=4)
    mb.cyl((WX + 1.3, WY - 0.05, 1.58), (WX + 1.5, WY - 0.05, 1.58), 0.025, 0.025, '#3a3632', n=4)
    mb.cyl((WX + 0.05, WY, 1.85), (WX + 0.05, WY, 1.32), 0.012, 0.012, '#c9b98d', n=4)
    mb.cyl((WX + 0.05, WY, 1.08), (WX + 0.05, WY, 1.32), 0.11, 0.14, '#8f9496', n=8)             # the bucket
    for k in range(9):
        a = k * 0.7
        mb.rock(WX + 1.15 * math.cos(a), WY + 1.15 * math.sin(a), 0.12, STONE_DK if k % 2 else STONE, rr, z=0.03)
    patch(mb, WX, WY - 0.3, 1.9, EARTH_DK, rr, z=0.065)                                          # damp earth round it
    # the ox cart (carreta): two big spoked wheels, a bed with stake sides, the pole resting on the ground
    CX_, CY_ = -1.4, 8.2
    CR = Matrix.Rotation(math.radians(200), 3, 'Z')
    cp = Vector((CX_, CY_, 0))
    T = lambda x, y, z: tuple(cp + CR @ Vector((x, y, z)))
    for sy in (-0.82, 0.82):
        for k in range(12):
            a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
            mb.cyl(T(0.78 * math.cos(a0), sy, 0.8 + 0.78 * math.sin(a0)), T(0.78 * math.cos(a1), sy, 0.8 + 0.78 * math.sin(a1)), 0.05, 0.05, WOOD_DK, n=4)
        for k in range(8):
            a0 = 2 * math.pi * k / 8
            mb.cyl(T(0, sy, 0.8), T(0.76 * math.cos(a0), sy, 0.8 + 0.76 * math.sin(a0)), 0.03, 0.025, WOOD, n=4)
        mb.cyl(T(0, sy - 0.07, 0.8), T(0, sy + 0.07, 0.8), 0.1, 0.1, WOOD_DK, n=6)
    mb.cyl(T(0, -0.9, 0.8), T(0, 0.9, 0.8), 0.045, 0.045, '#3a3632', n=5)
    vs = [T(x, y, z) for z in (0.9, 1.0) for y in (-0.66, 0.66) for x in (-1.3, 1.3)]
    mb.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], WOOD)
    for x in (-1.2, -0.4, 0.4, 1.2):
        for sy in (-0.64, 0.64):
            mb.cyl(T(x, sy, 1.0), T(x, sy * 1.12, 1.75), 0.03, 0.025, WOOD_DK, n=4)
    for sy in (-0.7, 0.7):
        mb.cyl(T(-1.3, sy, 1.55), T(1.3, sy, 1.55), 0.025, 0.025, WOOD, n=4)
    mb.cyl(T(1.3, 0, 0.95), T(4.0, 0, 0.06), 0.05, 0.045, WOOD_DK, n=5)                          # the pole
    mb.cyl(T(3.8, -0.7, 0.1), T(3.8, 0.7, 0.1), 0.05, 0.05, WOOD, n=5)                          # the yoke
    if not BURN:
        for k in range(8):                                    # a few cut cane stalks left in the bed
            mb.cyl(T(-1.2, -0.45 + k * 0.12, 1.04 + 0.03 * (k % 2)), T(1.5, -0.4 + k * 0.11, 1.08), 0.03, 0.03, STALK if k % 2 else '#8a8a4a', n=4)
    # the vegetable plot (front left): hilled rows of greens, a few bean poles
    mb.poly([(-13.6, -17.0, 0.04), (-5.4, -17.0, 0.04), (-5.4, -6.4, 0.04), (-13.6, -6.4, 0.04)], [(0, 1, 2, 3)], EARTH_DK)
    for i in range(8):
        x = -13.0 + i * 1.02
        mb.box(x - 0.3, -16.7, 0.0, x + 0.3, -6.7, 0.13, '#7d3f2c')
        for j in range(18):
            y = -16.4 + j * 0.55
            if BURN and rr.random() < 0.6:
                continue
            if i == 2 and j % 2 == 0:
                mb.cyl((x, y, 0.1), (x + rr.uniform(-0.05, 0.05), y, 1.5), 0.015, 0.012, WOOD_GREY, n=3, caps=False)
                tuft(mb, x, y, 1.1, rr, (TOB_LT, GRASS), z=0.12, n=5)
            else:
                for q in range(5):                            # a rosette of broad leaves
                    a = q * 1.26 + rr.uniform(-0.3, 0.3)
                    d = Vector((math.cos(a), math.sin(a), 0))
                    s_ = Vector((-d.y, d.x, 0)) * 0.11
                    b = Vector((x, y, 0.14))
                    mb.poly([b, b + d * 0.16 + s_ + Vector((0, 0, 0.1)), b + d * 0.32 + Vector((0, 0, 0.07)), b + d * 0.16 - s_ + Vector((0, 0, 0.1))], [(0, 1, 2, 3)],
                            ('#5f9a46', '#7fb357', '#4f8440')[(q + i) % 3] if not BURN else '#6b6a42')
    # round the house: a bench, a water jar, a broom, a chopping block, baskets, a hoe
    bx = HX0 + 0.6
    mb.box(bx, HY0 - 0.5, 0.38, bx + 1.5, HY0 - 0.14, 0.44, WOOD)
    for x in (bx + 0.1, bx + 1.4):
        mb.box(x - 0.04, HY0 - 0.46, 0.0, x + 0.04, HY0 - 0.18, 0.38, WOOD_DK)
    jx = HX1 - 0.5
    mb.cyl((jx, HY0 - 0.5, 0.0), (jx, HY0 - 0.5, 0.5), 0.2, 0.27, '#a8643f', n=8)
    mb.cyl((jx, HY0 - 0.5, 0.5), (jx, HY0 - 0.5, 0.74), 0.27, 0.13, '#a8643f', n=8)
    mb.cyl((DOORX + 1.1, HY0 - 0.12, 0.0), (DOORX + 0.95, HY0 - 0.02, 1.5), 0.02, 0.02, WOOD_DK, n=4)
    mb.cyl((DOORX + 1.1, HY0 - 0.12, 0.0), (DOORX + 1.12, HY0 - 0.1, 0.35), 0.1, 0.03, '#b8a679', n=5)
    mb.cyl((-3.2, 2.2, 0), (-3.2, 2.2, 0.5), 0.26, 0.24, WOOD, n=8)
    mb.cyl((-3.1, 2.2, 0.5), (-2.6, 2.5, 1.1), 0.02, 0.02, WOOD_DK, n=4)
    for (x, y, r) in ((-3.8, 0.2, 0.3), (-3.2, -0.2, 0.24), (1.4, 5.0, 0.3), (5.4, -9.6, 0.28)):
        mb.cyl((x, y, 0), (x, y, 0.3), r * 0.8, r, '#b89a5a', n=8)
        mb.cyl((x, y, 0.28), (x, y, 0.33), r * 0.9, r * 0.9, '#8a9a4a' if not BURN else '#6b5a3a', n=8)
    mb.cyl((-4.7, -8.0, 0.0), (-4.85, -8.4, 1.45), 0.02, 0.02, WOOD, n=4)                         # a hoe against the plot's fence
    mb.cyl((HX1 + 2.2, HY1 - 0.4, 0), (HX1 + 2.2, HY1 - 0.4, 1.9), 0.04, 0.035, WOOD_DK, n=4)       # the wash line
    mb.cyl((HX1 + 2.2, HY1 - 0.4, 1.85), (HX1 + 0.05, HY1 - 0.8, 2.0), 0.008, 0.008, '#d8cdb0', n=3)
    mb.build('yard_things')
    if not BURN:                                               # the washing, and a few chickens
        cl = MB()
        for k, c in enumerate(('#e9e2d0', '#6f8aa3', '#e9e2d0', '#b05a48')):
            x = HX1 + 0.4 + k * 0.45
            z = 1.98 - 0.03 * k
            cl.poly([(x - 0.18, HY1 - 0.72 + 0.08 * k, z), (x + 0.18, HY1 - 0.66 + 0.08 * k, z), (x + 0.17, HY1 - 0.66 + 0.08 * k, z - 0.8 + 0.2 * (k % 2)), (x - 0.17, HY1 - 0.72 + 0.08 * k, z - 0.75 + 0.2 * (k % 2))], [(0, 1, 2, 3)], c)
        cl.build('washing')
        for k, (x, y, c) in enumerate(((-2.4, -4.6, '#e9e2d0'), (-1.3, -5.4, '#8a5a35'), (-3.6, -2.2, '#3a3632'), (1.2, -1.0, '#c9a27a'), (-6.2, -1.4, '#e9e2d0'), (6.4, 2.4, '#8a5a35'))):
            ico(f'hen{k}', (x, y, 0.2), 0.15, c, 1, (1.3, 0.9, 0.9), seed=k)
            ico(f'henh{k}', (x + 0.16, y + 0.03, 0.34), 0.06, c, 1, seed=k + 9)
            box(f'henc{k}', x + 0.14, y + 0.01, 0.38, x + 0.2, y + 0.05, 0.43, '#a8382c')

    # ---- fences: split rails round the vegetable plot, round the bananas, between the house and the shed, by the roads
    mb = MB()
    fence(mb, [(-18.0, -5.6), (-4.8, -5.8), (-4.9, -20.0)], rr)
    fence(mb, [(6.6, -5.0), (5.0, -10.5), (5.0, -22.0)], rr)                                  # the banana patch, right of the path
    fence(mb, [(5.0, -17.0), (RX - 2.2, -17.0)], rr)
    fence(mb, [(-1.4, -6.6), (-1.4, -22.0)], rr)                                              # the field rows, left of the path
    fence(mb, [(-1.4, -6.6), (-4.8, -5.8)], rr)
    fence(mb, [(-4.8, 4.2), (2.0, 6.0)], rr)
    fence(mb, [(RX - 2.2, -17.0), (RX - 2.0, -47.0)], rr, h=1.05, rails=2)                    # along the road, toward the road camera
    fence(mb, [(RX - 4, -98.0), (-64.0, -97.6)], rr, h=1.05, rails=2)                         # along the cart track
    mb.build('fences')

    # ---- planting: bananas, bushes, royal palms, tobacco and cane
    mb = MB()
    for k, (x, y, h) in enumerate(((8.6, -14.6, 3.0), (11.0, -14.0, 3.6), (13.6, -14.8, 3.1), (9.2, -11.4, 3.5), (12.0, -11.0, 3.0), (14.8, -11.6, 3.6),
                                   (8.4, -8.2, 3.2), (11.4, -7.6, 3.5), (14.2, -8.2, 3.0), (17.0, -13.0, 3.3), (-14.4, 6.6, 3.2), (-3.6, 9.6, 3.4),
                                   (6.2, -13.5, 3.4), (6.6, -10.4, 3.0), (7.8, -12.0, 3.7), (6.0, -15.8, 3.2), (7.4, -17.0, 3.5))):   # up close, as in plate S3
        banana(mb, x, y, h, 40 + k)
    # the foreground field left of the path (plate S3's crop rows): hilled rows running away from the lens, young
    # tobacco and greens; the path of red earth between it and the bananas stays clear
    mb.poly([(-10.0, -22.0, 0.04), (-1.7, -22.0, 0.04), (-1.7, -7.0, 0.04), (-10.0, -7.0, 0.04)], [(0, 1, 2, 3)], EARTH_DK)
    for i in range(7):
        x = -2.5 - i * 1.1
        mb.box(x - 0.32, -21.8, 0.0, x + 0.32, -7.3, 0.14, '#7d3f2c')
        for j in range(26):
            y = -21.5 + j * 0.55 + rr.uniform(-0.08, 0.08)
            if rr.random() < 0.08:
                continue
            if i % 3 == 2:
                tobacco_plant(mb, x + rr.uniform(-0.05, 0.05), y, rr, rr.uniform(0.5, 0.75))
            else:
                for q in range(5):                            # a rosette of broad leaves
                    a = q * 1.26 + rr.uniform(-0.3, 0.3)
                    d = Vector((math.cos(a), math.sin(a), 0))
                    s_ = Vector((-d.y, d.x, 0)) * 0.12
                    b = Vector((x, y, 0.15))
                    mb.poly([b, b + d * 0.18 + s_ + Vector((0, 0, 0.12)), b + d * 0.34 + Vector((0, 0, 0.08)), b + d * 0.18 - s_ + Vector((0, 0, 0.12))], [(0, 1, 2, 3)],
                            ('#5f9a46', '#7fb357', '#4f8440')[(q + i) % 3] if not BURN else '#6b6a42')
    for k in range(40):                                       # grass along the fence lines and the path's edges
        tuft(mb, rr.choice((-1.2, -1.6, 4.8, 5.2)) + rr.uniform(-0.2, 0.2), rr.uniform(-22, -7), rr.uniform(0.25, 0.6), rr, (GRASS, GRASS_DK, GRASS_DRY), n=6)
    for k in range(260):                                       # pasture south of the yard and east to the road: tufts
        x, y = rr.uniform(-22, RX - 2.5), rr.uniform(-96, -28)
        tuft(mb, x, y, rr.uniform(0.25, 0.7), rr, (GRASS, GRASS_DK, GRASS_DRY), n=6)
    for k in range(40):
        x, y = rr.uniform(-22, RX - 3), rr.uniform(-96, -30)
        patch(mb, x, y, rr.uniform(2, 7), rr.choice((GRASS, GRASS_DRY, '#8aa24e', EARTH)), rr, z=0.03)
    plants = mb.build('plants')
    for k, (x, y, r) in enumerate(((-19.5, 6.5, 3.2), (-23.5, 3.5, 2.8), (-16.5, 10.5, 3.0), (-26.0, 8.5, 3.4), (-22.0, 11.0, 2.6), (-27.5, 0.0, 2.4))):
        ico(f'bush{k}', (x, y, r * 0.75), r, ('#3f5a34', '#4a6a3a', '#355030')[k % 3], 1, (1.2, 1.1, 0.9), seed=k)
    pm = MB()
    for k, (x, y, h) in enumerate(((-20.5, 4.0, 9.5), (-17.0, 8.0, 11.5), (-3.4, 8.8, 12.5), (-0.4, 6.2, 10.0), (12.4, -2.4, 12.5), (14.8, 1.6, 10.5), (RX + 3.5, -21.0, 13),
                                   (-6.0, -20.0, 12), (RX + 4, 30.0, 12), (-66.0, -105.0, 13), (-30.0, -50.0, 11), (-12.0, 44.0, 13), (40.0, -60.0, 12), (-40.0, 30.0, 12))):
        royal_palm(pm, x, y, h, 60 + k, name=f'crown{k}')
    pm.build('palm_trunks')
    tobacco_field('tobacco_n', -6.0, 16.5, 13.0, 60.0, 5)
    tobacco_field('tobacco_sw', -62.0, -94.0, -25.0, -20.0, 6)
    cane_field('cane_e', RX + 3.0, -44.0, 92.0, 58.0, 2.4, 3, edges='SW', cols=('#7f9a48', '#9ab05a', '#6e8c40'))
    cane_field('cane_n', -70.0, 68.0, 96.0, 124.0, 3.4, 2, edges='S')
    cane_field('cane_w', -84.0, 10.0, -36.0, 60.0, 3.2, 1, edges='SE')
    fm_ = MB()                                                 # young fields between: flat stripes of two greens
    for k in range(24):
        fm_.poly([(-34 + k * 1.1, 11, 0.04), (-33.4 + k * 1.1, 11, 0.04), (-33.4 + k * 1.1, 62, 0.04), (-34 + k * 1.1, 62, 0.04)], [(0, 1, 2, 3)], '#86a04c' if k % 2 else '#6f8a40')
    fm_.build('young_field')
    # the flat-topped limestone hills (mogotes) of the tobacco country, as in the plate
    for k, (x, y, r, h) in enumerate(((-360, 620, 110, 62), (-130, 760, 130, 58), (190, 680, 100, 70), (400, 800, 150, 62), (620, 560, 110, 55), (-640, 500, 130, 66),
                                      (40, 980, 170, 75), (-860, 140, 140, 66), (800, 70, 130, 62), (-480, -560, 130, 66), (340, -700, 150, 66),
                                      (-170, 330, 60, 44), (70, 400, 75, 52), (250, 320, 55, 40), (-330, 380, 70, 48))):   # nearer ones, in the farm view
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        r2 = random.Random(700 + k)
        for v in bm.verts:
            j = 1 + r2.uniform(-0.12, 0.12)
            z = v.co.z * h * 1.35
            z = h + (z - h) * 0.12 if z > h else z
            v.co = Vector((v.co.x * r * j * (1.0 if z > 0 else 1.1), v.co.y * r * 0.8 * j, max(-3.0, z) + (r2.uniform(-5, 5) if z > h * 0.9 else 0)))
        ob = CG['obj_from_bm'](f'mogote{k}', bm, MOGOTE)
        ob.location = (x, y, 0)
        ob.rotation_euler[2] = r2.uniform(0, 3.1)
    if not BURN:
        clouds('#fbf3df', '#c9b99a', ((-700, 1500, 330, 260), (200, 1700, 420, 300), (900, 1300, 300, 220), (-1400, 900, 380, 260)))
        birds('birds', (-10, 60, 26), 5, 9, 4)
    else:
        clouds('#f1dcb4', '#9a8f8a', ((-900, 1400, 380, 300), (-200, 1800, 460, 260), (-1500, 600, 340, 240), (900, 1500, 400, 240)))
        birds('birds', (-40, 30, 30), 7, 12, 4)

# ---- the fire: tongues of flame in three flat layers (orange, yellow, pale core) set toward the lens like cut paper,
# sparks, a glow on the yard, and a tall column of smoke leaning downwind
def flame(name, base, h, r, seed, lean=(0.25, 0.1)):
    rr = random.Random(seed)
    base = Vector(base)
    to_eye = (EYE - base)
    to_eye.z = 0
    to_eye.normalize()
    root = empty(name, tuple(base))
    ph = rr.uniform(0, 6.28)
    prof = [(0.0, 0.6), (0.14, 1.0), (0.32, 0.92), (0.5, 0.66), (0.68, 0.42), (0.84, 0.2)]
    for li, (col, st, ks, kh) in enumerate((('#d2571c', 2.2, 1.0, 1.0), ('#eb9a2c', 3.2, 0.68, 0.74), ('#f7e3a6', 4.5, 0.38, 0.46))):
        bm = bmesh.new()
        rings = []
        for s, rk in prof:
            cx = lean[0] * h * s * s + 0.16 * r * math.sin(5 * s + ph + li)
            cy = lean[1] * h * s * s + 0.16 * r * math.cos(4 * s + ph)
            rings.append([bm.verts.new((cx + r * ks * rk * math.cos(2 * math.pi * k / 6) * (1 + 0.25 * rr.uniform(-1, 1)),
                                        cy + r * ks * rk * math.sin(2 * math.pi * k / 6) * (1 + 0.25 * rr.uniform(-1, 1)), h * kh * s)) for k in range(6)])
        tip = bm.verts.new((lean[0] * h + 0.2 * r * math.sin(ph), lean[1] * h, h * kh))
        for a, b in zip(rings, rings[1:]):
            for k in range(6):
                bm.faces.new((a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k]))
        for k in range(6):
            bm.faces.new((rings[-1][k], rings[-1][(k + 1) % 6], tip))
        ob = CG['obj_from_bm'](f'{name}_{li}', bm, col)
        glow(ob, col, st)
        ob.parent = root
        ob.location = to_eye * (r * 0.55 * li)
    FLAMES.append((root, ph, rr.uniform(0.7, 1.3)))
    return root


PLUMES = []
if BURN:
    ym = (HY0 + HY1) / 2
    fr = random.Random(96)
    for k in range(9):                                        # along the house's ridge and through the roof
        x = HX0 + 0.3 + k * (HX1 - HX0 - 0.6) / 8
        flame(f'fl_h{k}', (x, ym + fr.uniform(-1.2, 0.6), HWALL + fr.uniform(0.2, 1.6)), fr.uniform(4.4, 8.4), fr.uniform(0.85, 1.3), 100 + k)
    flame('fl_door', (DOORX, HY0 - 0.15, 0.7), 2.4, 0.5, 131, lean=(0.05, -0.25))
    flame('fl_win', (HX0 + 1.7, HY0 - 0.15, 1.3), 1.9, 0.42, 132, lean=(0.05, -0.3))
    flame('fl_win2', (HX1 - 0.5, HY0 - 0.3, 2.1), 2.1, 0.45, 133, lean=(0.1, -0.3))
    flame('fl_gable', (HX1 + 0.2, ym, 2.2), 4.6, 0.9, 134)
    for k in range(5):                                        # the shed
        y = SY0 + 0.5 + k * (SY1 - SY0 - 1.0) / 4
        flame(f'fl_s{k}', ((SX0 + SX1) / 2 + fr.uniform(-1.2, 1.2), y, SPOST + fr.uniform(-0.3, 0.9)), fr.uniform(3.0, 5.4), fr.uniform(0.65, 1.0), 150 + k)
    vs, fs = [], []
    for k in range(70):                                       # sparks carried up
        c = Vector((fr.uniform(HX0 - 1, HX1 + 4), ym + fr.uniform(-2, 2), fr.uniform(5, 16)))
        i = len(vs)
        vs += [tuple(c), tuple(c + Vector((0.09, 0, 0.05))), tuple(c + Vector((0.02, 0.05, 0.16)))]
        fs.append((i, i + 1, i + 2))
    SPARKS = glow(mesh_from('sparks', vs, fs, '#eb9a2c'), '#f2b84a', 5.0)
    mb = MB()                                                 # embers and scorched ground
    for k in range(40):
        patch(mb, fr.uniform(HX0 - 3, HX1 + 3), fr.uniform(HY0 - 3.5, HY1 + 2), fr.uniform(0.3, 1.3), fr.choice((CHAR, ASH, '#4a3f33')), fr, z=0.06)
    for k in range(14):
        patch(mb, fr.uniform(SX0 - 1, SX1 + 1), fr.uniform(SY0 - 1, SY1 + 1), fr.uniform(0.3, 1.0), fr.choice((CHAR, ASH)), fr, z=0.06)
    mb.build('scorch')
    for k, (p, e, r_) in enumerate(((((HX0 + HX1) / 2, HY0 - 1.2, 3.0), 60000.0, 4.0), (((SX0 + SX1) / 2, SY0 - 1.2, 2.5), 25000.0, 3.0))):
        ld = bpy.data.lights.new(f'fire{k}', 'POINT')
        ld.energy, ld.color, ld.shadow_soft_size = e, (1.0, 0.55, 0.22), r_
        lo = bpy.data.objects.new(f'fire{k}', ld)
        sc.collection.objects.link(lo)
        lo.location = p
    SM1 = FX['soft_mat']('smoke_fire', '#7d726a', '#1c1817', lo=0.1, hi=1.1, feather=0.45, alpha=0.97)
    SM2 = FX['soft_mat']('smoke_shed', '#8f857a', '#2a2523', lo=0.1, hi=1.1, feather=0.45, alpha=0.92)
    PLUMES.append(FX['Plume']('smk_h', ((HX0 + HX1) / 2, ym, HRIDGE + 0.5), SM1, n=44, r0=2.0, r1=20.0, rise=125.0, drift=(-55.0, 30.0, 0.0), life=18.0, seed=1))
    PLUMES.append(FX['Plume']('smk_s', ((SX0 + SX1) / 2, (SY0 + SY1) / 2, SRIDGE), SM2, n=26, r0=1.3, r1=11.0, rise=70.0, drift=(-36.0, 20.0, 0.0), life=15.0, seed=2))

# ================================================================ the town behind the wire
FLAG = None
if TOWN:
    rr = random.Random(97)
    LEAFW = ['#8c7650', '#7a6646', '#9a8458', '#6b5a3e', '#857150']               # after plate S4: brown leaf walls, a warmer old thatch
    HUT_TH = (['#8a7a58', '#76694c', '#978763', '#665b44'], ['#82765a', '#6e634a', '#8f8264', '#5c5240'])      # old thatch, weathered grey-brown

    def hut_mesh(name, seed):
        """a palm-leaf hut, 3 m by 4.5 m: a pole frame, low walls of leaf panels, a ragged thatch down nearly to the ground"""
        r2 = random.Random(seed)
        mb = MB()
        w, d, wall, zr = 3.0, 4.5, 1.15 + r2.uniform(-0.1, 0.12), 2.45 + r2.uniform(-0.15, 0.2)
        mb.box(-w / 2 + 0.12, -d / 2 + 0.12, 0, w / 2 - 0.12, d / 2 - 0.12, wall, DARK)                # the dark inside
        for sx in (-1, 1):                                    # long walls: leaf panels, uneven
            n_ = 9
            for k in range(n_):
                y0 = -d / 2 + k * d / n_
                mb.box(sx * w / 2 - 0.04, y0 + 0.02, 0, sx * w / 2 + 0.04, y0 + d / n_, wall + r2.uniform(-0.12, 0.08), LEAFW[r2.randrange(5)],
                       R=Matrix.Rotation(r2.uniform(-0.06, 0.06), 3, 'Y'))
        for sy in (-1, 1):                                    # gable ends: panels up to the roof line, a doorway in the front
            n_ = 7
            for k in range(n_):
                x0 = -w / 2 + k * w / n_
                xc = x0 + w / n_ / 2
                if sy == -1 and abs(xc - 0.25) < 0.42:
                    continue
                top = zr - (zr - wall) * abs(xc) / (w / 2) - 0.05 + r2.uniform(-0.1, 0.02)
                mb.box(x0 + 0.02, sy * d / 2 - 0.04, 0, x0 + w / n_, sy * d / 2 + 0.04, top, LEAFW[r2.randrange(5)])
        for sx in (-1, 1):
            for sy in (-1, 0, 1):
                mb.cyl((sx * w / 2, sy * d / 2, 0), (sx * w / 2, sy * d / 2, wall + 0.1), 0.05, 0.045, WOOD_DK, n=4)
        for sy in (-1, 1):                                    # forked ridge posts standing proud of the thatch, crossed poles
            mb.cyl((0, sy * (d / 2 + 0.05), 0), (0, sy * (d / 2 + 0.05), zr + 0.25), 0.055, 0.045, WOOD_DK, n=4)
            mb.cyl((-0.5, sy * (d / 2 + 0.3), zr - 0.45), (0.3, sy * (d / 2 + 0.3), zr + 0.5), 0.03, 0.025, WOOD_GREY, n=4)
            mb.cyl((0.5, sy * (d / 2 + 0.34), zr - 0.45), (-0.3, sy * (d / 2 + 0.34), zr + 0.5), 0.03, 0.025, WOOD_GREY, n=4)
        thatch(mb, -d / 2, d / 2, -w / 2, w / 2, wall - 0.25, zr, over=0.42, cols=HUT_TH[seed % 2],
               seed=seed, ridge='y', strip=0.2, rag=0.2, core='#4a4234', keep=0.98, layers=4)
        for sx in (-1, 1):                                    # poles laid on the thatch to hold it down
            mb.cyl((sx * 0.75, -d / 2 - 0.3, (zr + wall) / 2 + 0.22), (sx * 0.8, d / 2 + 0.3, (zr + wall) / 2 + 0.24), 0.03, 0.03, WOOD_GREY, n=4)
        if seed % 3 == 0:                                     # a lean-to of leaves on one side
            mb.poly([(w / 2 + 0.2, -1.0, 1.2), (w / 2 + 0.2, 1.0, 1.25), (w / 2 + 1.4, 1.0, 0.75), (w / 2 + 1.4, -1.0, 0.7)], [(0, 1, 2, 3)], LEAFW[1])
            mb.cyl((w / 2 + 1.35, -0.9, 0), (w / 2 + 1.35, -0.9, 0.74), 0.035, 0.03, WOOD_DK, n=4)
            mb.cyl((w / 2 + 1.35, 0.9, 0), (w / 2 + 1.35, 0.9, 0.78), 0.035, 0.03, WOOD_DK, n=4)
        ob = mb.build(name)
        ob.hide_render = True
        return ob

    dm = MB()                                                 # the ditch's faces, darker and damper than the trampled ground
    DCOL = ('#857c6a', '#6f6758', '#59524a', '#6a6254', '#8f8672', '#9c9480', '#8f8672')
    for run in ('s', 'w'):
        for k in range(40 if run == 's' else 24):
            a, b = -20.6 + k * 2.6, -20.6 + (k + 1) * 2.6
            for (da, za), (db, zb), c in zip(PROF, PROF[1:], DCOL):
                if run == 's':
                    q = [(a, da, trench(a, da) + 0.02), (b, da, trench(b, da) + 0.02), (b, db, trench(b, db) + 0.02), (a, db, trench(a, db) + 0.02)]
                else:
                    q = [(WX0 + da, a + 16, trench(WX0 + da, a + 16) + 0.02), (WX0 + da, b + 16, trench(WX0 + da, b + 16) + 0.02),
                         (WX0 + db, b + 16, trench(WX0 + db, b + 16) + 0.02), (WX0 + db, a + 16, trench(WX0 + db, a + 16) + 0.02)]
                dm.poly(q, [(0, 1, 2, 3)], c)
    dm.build('ditch')
    HUT_T = [hut_mesh(f'hut_t{k}', 200 + k) for k in range(4)]
    HUTS = []
    # packed in rough rows, "so tightly together that nothing could be kept clean": a metre or so between huts, a
    # narrow alley between rows, a wider lane every third row; denser toward the old town, thinning only by the tower
    ROWS, y = [], 6.2
    while y < 61:
        ROWS.append(y)
        y += rr.uniform(5.0, 5.5) + (2.0 if len(ROWS) % 3 == 0 else 0.0)
    for j, y in enumerate(ROWS):
        x = -13.0 + rr.uniform(0, 2.0)
        while x < 73:
            side = rr.random() < 0.25
            half = (2.25 if side else 1.5) + 0.1
            if rr.random() < 0.95 and not (x < -6.0 and y < 11) and not (36.5 < x < 47.5 and y < 9):   # the tower's foot; the gate's lane
                yy = y + rr.uniform(-0.8, 0.8)
                rz = (math.pi / 2 if side else 0.0) + rr.uniform(-0.18, 0.18) + (math.pi if rr.random() < 0.25 else 0)
                s_ = (rr.uniform(0.88, 1.1), rr.uniform(0.9, 1.1), rr.uniform(0.85, 1.12))
                inst(HUT_T[rr.randrange(4)], f'hut{len(HUTS)}', (x + half, yy, 0), rz, s_)
                HUTS.append((x + half, yy, side))
            x += 2 * half + rr.uniform(0.6, 1.3) + (1.8 if rr.random() < 0.06 else 0)
    print('HUTS', len(HUTS))

    # ---- the compound's ground: bare, trampled, with paths worn pale down the lanes
    mb = MB()
    mb.poly([(-15.4, 0.6, 0.03), (76, 0.6, 0.03), (76, 64, 0.03), (-15.4, 64, 0.03)], [(0, 1, 2, 3)], '#857c6a')
    TR = ['#8f8672', '#7a7262', '#9c9480', '#6a6356', '#85796a', '#958c7a']
    for k in range(520):
        x, y = rr.uniform(-14, 74), rr.uniform(1.5, 62)
        patch(mb, x, y, rr.uniform(0.6, 2.6), TR[rr.randrange(6)], rr, z=0.05 + 0.004 * (k % 5), sq=0.6)
    for j in range(len(ROWS) - 1):                           # the lanes between the rows
        y = (ROWS[j] + ROWS[j + 1]) / 2
        for k in range(19):
            patch(mb, -13 + k * 4.6 + rr.uniform(-1, 1), y + rr.uniform(-0.5, 0.5), rr.uniform(1.6, 2.8), '#a39a86' if k % 2 else '#958c7a', rr, z=0.08, sq=0.35)
    for k in range(300):
        x, y = rr.uniform(-14, 74), rr.uniform(1, 60)
        mb.rock(x, y, rr.uniform(0.04, 0.12), STONE_DK if k % 2 else '#8f8676', rr, z=0.05)
    # ---- small things of living: cooking fires, pots, jars, bundles, lines of rags
    FIRES = []
    for k, (hx, hy, side) in enumerate(HUTS):
        if rr.random() < 0.5:
            x, y = hx + rr.uniform(-1, 1) * 0.6, hy - 3.0 + rr.uniform(-0.3, 0.3)
            kind = rr.randrange(4)
            if kind == 0:
                mb.cyl((x, y, 0), (x, y, 0.42), 0.17, 0.22, '#a8643f', n=7)
                mb.cyl((x, y, 0.42), (x, y, 0.55), 0.22, 0.1, '#a8643f', n=7)
            elif kind == 1:
                mb.box(x - 0.3, y - 0.22, 0, x + 0.3, y + 0.22, 0.3, '#cfc6b0')            # a bundle of belongings
                mb.box(x - 0.1, y - 0.24, 0.28, x + 0.1, y + 0.24, 0.36, '#b3aa92')
            elif kind == 2:
                mb.cyl((x, y, 0), (x, y, 0.26), 0.2, 0.24, '#b89a5a', n=7)                 # a basket
            else:
                for i in range(3):
                    mb.cyl((x - 0.5, y + i * 0.09, 0.05 + 0.03 * i), (x + 0.6, y + i * 0.08, 0.06), 0.03, 0.025, WOOD_GREY, n=4)   # firewood
        if k % 7 == 3 and 6 < hy < 52:                        # a cooking fire: three stones, a pot, embers
            x, y = hx + rr.uniform(-0.9, 0.9), hy - 2.9
            for i in range(3):
                mb.rock(x + 0.26 * math.cos(i * 2.1), y + 0.26 * math.sin(i * 2.1), 0.14, STONE_DK, rr, z=0.05)
            mb.cyl((x, y, 0.2), (x, y, 0.42), 0.16, 0.2, '#2f2e2b', n=7)
            patch(mb, x, y, 0.7, CHAR, rr, z=0.1)
            FIRES.append((x, y))
    for k in range(7):                                        # lines of washing between poles
        hx, hy, _ = HUTS[(k * 11 + 3) % len(HUTS)]
        x, y = hx - 2.9, hy - 1.5
        mb.cyl((x, y, 0), (x, y, 1.6), 0.03, 0.03, WOOD_GREY, n=4)
        mb.cyl((x, y + 3.0, 0), (x, y + 3.0, 1.6), 0.03, 0.03, WOOD_GREY, n=4)
        mb.cyl((x, y, 1.55), (x, y + 3.0, 1.55), 0.008, 0.008, '#d8cdb0', n=3)
        for i in range(3):
            yy = y + 0.5 + i * 0.85
            mb.poly([(x, yy, 1.55), (x, yy + 0.55, 1.55), (x + 0.03, yy + 0.5, 1.0 + 0.15 * (i % 2)), (x + 0.03, yy + 0.05, 0.95)], [(0, 1, 2, 3)], ('#d9d2c0', '#b9b2a0', '#8f9aa3')[i])
    mb.build('compound')
    for k, (x, y) in enumerate(FIRES):
        glow(ico(f'ember{k}', (x, y, 0.12), 0.13, '#eb9a2c', 1, (1, 1, 0.5), seed=k), '#f08a2c', 4.0)
    SMC = FX['soft_mat']('smoke_cook', '#a9a59c', '#5a5853', lo=0.1, hi=1.1, feather=0.55, alpha=0.66, shadows=False)
    for k, (x, y) in enumerate(FIRES[:22]):                  # thin grey threads of smoke leaning off with the wind
        PLUMES.append(FX['Plume'](f'cook{k}', (x, y, 0.5), SMC, n=14, r0=0.1, r1=1.1, rise=13.0, drift=(6.0, 2.0, 0.0), life=9.0, seed=20 + k, sub=1))
    # puddles: the rain stands in the lanes and the low places, a pale grey sky in each, rimmed with darker mud
    pmat = bpy.data.materials.new('puddle')
    pmat.use_nodes = True
    pb_ = pmat.node_tree.nodes['Principled BSDF']
    pb_.inputs['Base Color'].default_value = lin('#7d8482')
    pb_.inputs['Roughness'].default_value = 0.12
    pud = MB()
    for k in range(90):
        if k < 60:
            j = rr.randrange(len(ROWS) - 1)
            x, y = rr.uniform(-12, 72), (ROWS[j] + ROWS[j + 1]) / 2 + rr.uniform(-0.4, 0.4)
        else:
            x, y = rr.uniform(-40, 40), rr.uniform(-30, -6)
        r_ = rr.uniform(0.4, 1.6)
        patch(pud, x, y, r_ * 1.35, '#5f574a', rr, z=0.085, sq=0.45)
        patch(pud, x, y, r_, '#7d8482', rr, z=0.095, sq=0.4)
    for k in range(3):                                        # a rivulet winding down a lane toward the ditch
        x0_ = (-2.0, 18.0, 52.0)[k]
        for i in range(14):
            yy = 2.0 + i * 1.6
            xx = x0_ + 1.2 * math.sin(i * 0.8 + k)
            pud.poly([(xx - 0.25, yy, 0.09), (xx + 0.25, yy, 0.09), (xx + 0.25 + 1.2 * (math.sin((i + 1) * 0.8 + k) - math.sin(i * 0.8 + k)), yy + 1.7, 0.09),
                      (xx - 0.25 + 1.2 * (math.sin((i + 1) * 0.8 + k) - math.sin(i * 0.8 + k)), yy + 1.7, 0.09)], [(0, 1, 2, 3)], '#7d8482')
    pud.build('puddles', mats={'#7d8482': pmat})

    # ---- the wire: posts every 3 m, five strands with barbs, a gate; along the south side and up both ends
    mb = MB()
    WR = random.Random(5)

    def wire_run(p0, p1, barbs):
        (x0, y0), (x1, y1) = p0, p1
        L = math.hypot(x1 - x0, y1 - y0)
        n_ = int(L / 3.0)
        prev = None
        for k in range(n_ + 1):
            u = k / n_
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            top = Vector((x + WR.uniform(-0.06, 0.06), y + WR.uniform(-0.06, 0.06), 1.75 + WR.uniform(-0.08, 0.1)))
            mb.cyl((x, y, 0), top, 0.07, 0.055, POST if k % 4 else WOOD_DK, n=5)
            if k % 5 == 2:
                mb.cyl((x, y + 1.0, 0), (top.x, top.y, 1.3), 0.045, 0.04, POST, n=4)              # a brace
            if prev is not None:
                for j in range(5):
                    z = 0.3 + j * 0.33
                    a, b = Vector((prev.x, prev.y, z + WR.uniform(-0.02, 0.02))), Vector((top.x, top.y, z + WR.uniform(-0.02, 0.02)))
                    mid = (a + b) / 2 - Vector((0, 0, 0.035))
                    mb.cyl(a, mid, 0.011, 0.011, WIRE, n=3, caps=False)
                    mb.cyl(mid, b, 0.011, 0.011, WIRE, n=3, caps=False)
                    if barbs and mid.x < 30 and mid.y < 30:
                        for i in range(7):
                            q = a.lerp(b, (i + 0.5) / 7) - Vector((0, 0, 0.03 * math.sin(math.pi * (i + 0.5) / 7)))
                            mb.cyl(q + Vector((0, -0.035, -0.03)), q + Vector((0, 0.035, 0.03)), 0.007, 0.007, WIRE, n=3, caps=False)
                            mb.cyl(q + Vector((-0.03, 0.02, -0.03)), q + Vector((0.03, -0.02, 0.03)), 0.007, 0.007, WIRE, n=3, caps=False)
            prev = top

    GX0, GX1 = 40.0, 44.0
    wire_run((WX0, 0), (GX0, 0), True)
    wire_run((GX1, 0), (76, 0), True)
    wire_run((WX0, 0), (WX0, 64), True)
    wire_run((76, 0), (76, 64), False)
    for x in (GX0, GX1):                                      # the gate: two tall posts, a bar, a wired frame
        mb.cyl((x, 0, 0), (x, 0, 2.9), 0.11, 0.09, WOOD_DK, n=6)
    mb.cyl((GX0 - 0.4, 0, 2.75), (GX1 + 0.4, 0, 2.75), 0.07, 0.07, WOOD_DK, n=5)
    for z in (0.3, 1.0, 1.7):
        mb.cyl((GX0 + 0.1, -0.05, z), (GX1 - 0.1, -0.05, z), 0.035, 0.035, POST, n=4)
    mb.cyl((GX0 + 0.1, -0.05, 0.3), (GX1 - 0.1, -0.05, 1.7), 0.03, 0.03, POST, n=4)
    for i in range(6):
        mb.cyl((GX0 + 0.4 + i * 0.65, -0.05, 0.3), (GX0 + 0.4 + i * 0.65, -0.05, 1.7), 0.011, 0.011, WIRE, n=3, caps=False)
    mb.box(GX0 - 0.6, -4.7, -1.3, GX1 + 0.6, -0.2, 0.06, '#857c6a')                              # the causeway over the ditch at the gate
    mb.build('wire')

    # ---- the watchtower: four legs, braces, a planked platform and parapet, a thatched cap, a ladder, the flag
    mb = MB()
    TX, TY, TP, TW = -12.2, 3.8, 4.6, 1.35
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.cyl((TX + sx * (TW + 0.35), TY + sy * (TW + 0.35), 0), (TX + sx * TW, TY + sy * TW, TP + 2.3), 0.11, 0.08, WOOD_DK, n=6)
    for (ax, ay, bx, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        for (za, zb) in ((0.4, 2.2), (2.2, 0.4), (2.4, 4.3), (4.3, 2.4)):
            ka, kb = 1 + 0.26 * (1 - za / TP), 1 + 0.26 * (1 - zb / TP)
            mb.cyl((TX + ax * TW * ka, TY + ay * TW * ka, za), (TX + bx * TW * kb, TY + by * TW * kb, zb), 0.04, 0.04, WOOD, n=4)
        k2 = 1 + 0.26 * (1 - 2.3 / TP)
        mb.cyl((TX + ax * TW * k2, TY + ay * TW * k2, 2.3), (TX + bx * TW * k2, TY + by * TW * k2, 2.3), 0.05, 0.05, WOOD_DK, n=4)
    mb.box(TX - TW - 0.25, TY - TW - 0.25, TP - 0.12, TX + TW + 0.25, TY + TW + 0.25, TP, WOOD)
    for k in range(9):                                        # the deck's joists showing underneath, its board ends
        x = TX - TW - 0.2 + k * (2 * TW + 0.4) / 8
        mb.box(x - 0.04, TY - TW - 0.32, TP - 0.2, x + 0.04, TY + TW + 0.32, TP - 0.12, WOOD_DK)
    for (ax, ay, bx, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):      # the parapet: planks with gaps, a rail
        for k in range(8):
            u0, u1 = k / 8 + 0.01, (k + 1) / 8 - 0.01
            xa, ya = TX + (ax + (bx - ax) * u0) * (TW + 0.2), TY + (ay + (by - ay) * u0) * (TW + 0.2)
            xb, yb = TX + (ax + (bx - ax) * u1) * (TW + 0.2), TY + (ay + (by - ay) * u1) * (TW + 0.2)
            hh = 0.98 + WR.uniform(-0.05, 0.05)
            x0_, x1_, y0_, y1_ = min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb)
            mb.box(x0_ - 0.02 * (ax == bx), y0_ - 0.02 * (ay == by), TP, x1_ + 0.02 * (ax == bx), y1_ + 0.02 * (ay == by), TP + hh, WOOD if k % 3 else WOOD_GREY)
        mb.cyl((TX + ax * (TW + 0.22), TY + ay * (TW + 0.22), TP + 1.04), (TX + bx * (TW + 0.22), TY + by * (TW + 0.22), TP + 1.04), 0.045, 0.045, WOOD_DK, n=4)
    RZ = TP + 2.3                                             # the roof: a low pyramid of thatch on a frame
    for L in range(3):
        k0, k1 = L / 3, (L + 1) / 3 + 0.06
        for (ax, ay, bx, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            e = TW + 0.7
            lf = 0.05 * (2 - L)
            q = [(TX + ax * e * k0, TY + ay * e * k0, RZ + 2.0 * (1 - k0) + lf), (TX + bx * e * k0, TY + by * e * k0, RZ + 2.0 * (1 - k0) + lf),
                 (TX + bx * e * k1, TY + by * e * k1, RZ + 2.0 * (1 - k1) + lf), (TX + ax * e * k1, TY + ay * e * k1, RZ + 2.0 * (1 - k1) + lf)]
            mb.poly(q, [(0, 1, 2, 3)], THATCH_OLD[(L + (ax > 0)) % 4])
    mb.poly([(TX - TW - 0.6, TY - TW - 0.6, RZ - 0.02), (TX + TW + 0.6, TY - TW - 0.6, RZ - 0.02), (TX + TW + 0.6, TY + TW + 0.6, RZ - 0.02), (TX - TW - 0.6, TY + TW + 0.6, RZ - 0.02)], [(0, 1, 2, 3)], '#4a4234')
    for s in (-0.25, 0.25):                                   # the ladder up the back
        mb.cyl((TX + s, TY + TW + 1.5, 0), (TX + s, TY + TW + 0.3, TP), 0.04, 0.035, WOOD_DK, n=4)
    for k in range(11):
        u = (k + 0.5) / 11
        mb.cyl((TX - 0.25, TY + TW + 1.5 - 1.2 * u, TP * u), (TX + 0.25, TY + TW + 1.5 - 1.2 * u, TP * u), 0.025, 0.025, WOOD, n=4)
    FPX, FPY, FPZ = TX + TW + 0.3, TY - TW - 0.3, TP + 4.9
    mb.cyl((FPX, FPY, TP), (FPX, FPY, FPZ), 0.035, 0.025, WOOD_GREY, n=5)
    mb.build('tower')
    fm = MB()                                                  # the flag: red, yellow (double), red
    nx_, ny_ = 14, 8
    for j in range(ny_):
        col = '#a8322a' if j in (0, 1, 6, 7) else '#d9a62e'
        for i in range(nx_):
            fm.poly([(i * 0.1, 0, j * 0.1125), ((i + 1) * 0.1, 0, j * 0.1125), ((i + 1) * 0.1, 0, (j + 1) * 0.1125), (i * 0.1, 0, (j + 1) * 0.1125)], [(0, 1, 2, 3)], col)
    FLAG = fm.build('flag', (FPX + 0.03, FPY, FPZ - 0.95))
    bm = bmesh.new()
    bm.from_mesh(FLAG.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bm.to_mesh(FLAG.data)
    bm.free()
    wv = FLAG.modifiers.new('wave', 'WAVE')
    wv.use_x, wv.use_y, wv.use_normal = True, False, False
    wv.height, wv.width, wv.narrowness, wv.speed, wv.time_offset = 0.09, 0.5, 1.6, 0.035, -40
    wv.start_position_x = 0.0
    wv.falloff_radius = 0
    vg = FLAG.vertex_groups.new(name='free')
    for v in FLAG.data.vertices:
        vg.add([v.index], min(1.0, v.co.x / 0.5), 'REPLACE')
    wv.vertex_group = 'free'

    # ---- the town behind: low tiled houses on a street, a church with a tower
    mb = MB()

    def house(x0, y0, w, d, h, wallc, seed, ridge='x'):
        r2 = random.Random(seed)
        x1, y1 = x0 + w, y0 + d
        mb.box(x0, y0, 0, x1, y1, h, wallc)
        mb.box(x0 - 0.05, y0 - 0.05, 0, x1 + 0.05, y1 + 0.05, 0.7, '#b0a58c')                    # a stained foot
        mb.box(x0 - 0.12, y0 - 0.12, h - 0.18, x1 + 0.12, y1 + 0.12, h, '#c9bfa8')                # the cornice
        n_ = max(2, int(w / 2.6))
        for k in range(n_):
            xc = x0 + (k + 0.5) * w / n_
            if k == n_ // 2:
                mb.box(xc - 0.55, y0 - 0.08, 0, xc + 0.55, y0 + 0.02, 2.5, '#4a3a2c')             # the door
                mb.box(xc - 0.68, y0 - 0.1, 2.5, xc + 0.68, y0, 2.66, '#b0a58c')
            else:
                mb.box(xc - 0.45, y0 - 0.08, 0.9, xc + 0.45, y0 + 0.02, 2.6, r2.choice(('#3f4a44', '#4a4234', '#5a6a66')))   # tall shuttered windows
                mb.box(xc - 0.55, y0 - 0.16, 0.78, xc + 0.55, y0, 0.9, '#b0a58c')
                for i in range(4):
                    mb.box(xc - 0.4 + i * 0.22, y0 - 0.14, 0.9, xc - 0.36 + i * 0.22, y0 - 0.1, 2.6, '#3a3632')            # window bars (rejas)
        if ridge == 'x':
            thatch(mb, x0, x1, y0, y1, h, h + d * 0.26, over=0.35, layers=6, cols=TILE, seed=seed, strip=0.5, rag=0.01, core='#7a4a38', lift=0.03)
        else:
            thatch(mb, y0, y1, x0, x1, h, h + w * 0.26, over=0.35, layers=6, cols=TILE, seed=seed, strip=0.5, rag=0.01, core='#7a4a38', lift=0.03, ridge='y')

    x = -78.0
    k = 0
    while x < 86:
        w = rr.uniform(8, 14)
        if not (-19 < x + w / 2 < 9):                          # the plaza's gap is the church's
            house(x, 66.0 + rr.uniform(-0.6, 0.6), w, rr.uniform(7, 10), rr.uniform(3.9, 5.0), LIME[k % 4], 300 + k)
        x += w + rr.uniform(0.0, 2.0)
        k += 1
    x = -84.0
    while x < 90:
        w = rr.uniform(8, 15)
        house(x, 84.0 + rr.uniform(-1, 1), w, rr.uniform(8, 11), rr.uniform(4.4, 6.0), LIME[(k + 1) % 4], 340 + k, 'x')
        x += w + rr.uniform(0.5, 3.0)
        k += 1
    # the church: a nave under tiles, a square tower with a belfry and a low tiled cap
    CHX0, CHY0 = -13.0, 70.0
    mb.box(CHX0, CHY0, 0, CHX0 + 11, CHY0 + 24, 8.0, '#e4dcc8')
    mb.box(CHX0 - 0.1, CHY0 - 0.1, 0, CHX0 + 11.1, CHY0 + 24.1, 1.0, '#b9ae96')
    thatch(mb, CHY0, CHY0 + 24, CHX0, CHX0 + 11, 8.0, 11.2, over=0.4, layers=7, cols=TILE, seed=77, strip=0.55, rag=0.01, core='#7a4a38', lift=0.03, ridge='y')
    mb.poly([(CHX0, CHY0 - 0.02, 8.0), (CHX0 + 11, CHY0 - 0.02, 8.0), (CHX0 + 5.5, CHY0 - 0.02, 11.6)], [(0, 1, 2)], '#e4dcc8')
    mb.box(CHX0 + 4.3, CHY0 - 0.1, 0, CHX0 + 6.7, CHY0 + 0.05, 4.2, '#4a3a2c')
    mb.box(CHX0 + 4.9, CHY0 - 0.1, 5.6, CHX0 + 6.1, CHY0 + 0.05, 7.2, '#3f4a44')
    TWX, TWY = CHX0 + 11.0, CHY0
    mb.box(TWX, TWY, 0, TWX + 4.6, TWY + 4.6, 13.5, '#dcd3bd')
    for z in (4.5, 9.0, 13.5):
        mb.box(TWX - 0.12, TWY - 0.12, z - 0.25, TWX + 4.72, TWY + 4.72, z, '#c9bfa8')
    mb.box(TWX + 0.4, TWY + 0.4, 13.5, TWX + 4.2, TWY + 4.2, 17.0, '#dcd3bd')
    for (ax, ay, bx, by) in ((1.4, 0.3, 3.2, 0.45), (0.3, 1.4, 0.45, 3.2), (1.4, 4.15, 3.2, 4.3), (4.15, 1.4, 4.3, 3.2)):
        mb.box(TWX + ax, TWY + ay, 14.1, TWX + bx, TWY + by, 16.3, '#2f2e2b')                      # the belfry openings
    mb.box(TWX + 1.9, TWY + 0.2, 6.0, TWX + 2.7, TWY + 0.0 - 0.05, 7.6, '#3f4a44')
    c_ = (TWX + 2.3, TWY + 2.3)
    for (ax, ay, bx, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        mb.poly([(c_[0] + ax * 2.3, c_[1] + ay * 2.3, 17.0), (c_[0] + bx * 2.3, c_[1] + by * 2.3, 17.0), (c_[0], c_[1], 19.4)], [(0, 1, 2)], TILE[(ax > 0) + (ay > 0)])
    mb.box(c_[0] - 0.05, c_[1] - 0.05, 19.3, c_[0] + 0.05, c_[1] + 0.05, 20.7, '#3a3632')
    mb.box(c_[0] - 0.4, c_[1] - 0.05, 20.1, c_[0] + 0.4, c_[1] + 0.05, 20.2, '#3a3632')
    mb.build('town')
    pm = MB()
    for k, (x, y, h) in enumerate(((24, 63, 16), (56, 64, 18), (-26, 66, 17), (70, 80, 15), (8, 100, 19), (-36, 34, 15), (-48, 12, 17), (-31, 54, 14), (-64, 44, 16))):
        royal_palm(pm, x, y, h, 80 + k, name=f'crown{k}')
    pm.build('palm_trunks')

    # ---- outside the wire: burned fields. Charred ground, stubble, the stumps of trees, a farm's black posts
    mb = MB()
    outside = lambda x, y: not (x > WX0 - 5.0 and y > -5.0)
    for k in range(460):
        x, y = rr.uniform(-90, 90), rr.uniform(-75, 70)
        if outside(x, y):
            patch(mb, x, y, rr.uniform(0.8, 4.5), rr.choice((CHAR, '#3a3430', ASH, '#6b655a', '#4a443e', '#7d7566')), rr, z=0.03 + 0.004 * (k % 5))
    for k in range(1500):
        x, y = rr.uniform(-70, 70), rr.uniform(-50, 66)
        if not outside(x, y):
            continue
        if rr.random() < 0.6:
            mb.cyl((x, y, 0), (x + rr.uniform(-0.1, 0.1), y + rr.uniform(-0.1, 0.1), rr.uniform(0.12, 0.5)), 0.022, 0.015, CHAR if k % 3 else '#5a4a36', n=3, caps=False)
        else:
            tuft(mb, x, y, rr.uniform(0.12, 0.4), rr, ('#6b655a', '#8a8262', CHAR), n=4)
    for k, (x, y, h) in enumerate(((-6.6, -5.4, 1.3), (6.0, -12.0, 2.6), (11.2, -4.6, 2.2), (6.8, -2.6, 0.9), (14.6, -3.4, 1.5), (1.5, -9.8, 0.8), (-5.0, -15.0, 3.2), (-11.0, -8.5, 1.6), (-25.0, -6.0, 2.2), (-28.0, 9.0, 3.0),
                                   (-24.5, 21.0, 1.4), (-33.0, -14.0, 3.6), (18.0, -11.0, 1.2), (-40.0, 30.0, 2.6), (9.5, -8.4, 0.7))):   # the stumps of burned trees
        mb.cyl((x, y, 0), (x + 0.12, y, h), 0.2 + 0.03 * (k % 3), 0.11, CHAR, n=6)
        if h > 1.5:
            mb.cyl((x + 0.1, y, h * 0.6), (x + 0.9, y + 0.3, h * 0.95), 0.07, 0.03, CHAR, n=4)
            mb.cyl((x + 0.05, y, h * 0.45), (x - 0.7, y - 0.2, h * 0.8), 0.06, 0.02, CHAR, n=4)
        patch(mb, x, y, 0.8, CHAR, rr, z=0.06)
    for k, (x, y) in enumerate(((9.0, -13.4), (-8.4, -11.6), (-1.2, -7.0), (-22.0, 2.0), (3.6, -15.5), (9.0, -2.4), (-0.4, -4.6), (13.0, -6.0))):      # dead, leafless bushes
        for i in range(9):
            a, el = rr.uniform(0, 6.28), rr.uniform(0.5, 1.3)
            L = rr.uniform(0.6, 1.3)
            tip = Vector((x + L * math.cos(a) * math.cos(el), y + L * math.sin(a) * math.cos(el), L * math.sin(el)))
            mb.cyl((x, y, 0), tip, 0.025, 0.01, '#3a322b', n=3, caps=False)
            t2 = tip + Vector((rr.uniform(-0.4, 0.4), rr.uniform(-0.4, 0.4), rr.uniform(0.1, 0.4)))
            mb.cyl(tip * 0.6 + Vector((x, y, 0)) * 0.4, t2, 0.012, 0.006, '#3a322b', n=3, caps=False)
    for k, (x, y) in enumerate(((-2.4, -12.2), (-16.0, -12.5), (12.5, -10.5), (7.6, -5.0), (3.4, -2.6))):                      # heaps of broken, dry stalks
        for i in range(26):
            a = rr.uniform(0, 6.28)
            p = Vector((x + rr.uniform(-0.8, 0.8), y + rr.uniform(-0.6, 0.6), 0.05))
            mb.cyl(p, p + Vector((math.cos(a) * rr.uniform(0.5, 1.2), math.sin(a) * rr.uniform(0.5, 1.2), rr.uniform(0.0, 0.35))), 0.015, 0.008, rr.choice(('#a39762', '#8a7d52', '#6b6248')), n=3, caps=False)
    for k in range(34):                                       # the burned land west of the wire, as in plate S4: charred trunks, some forked
        x, y, h = rr.uniform(-75, -21), rr.uniform(-25, 50), rr.uniform(0.6, 3.8)
        mb.cyl((x, y, 0), (x + rr.uniform(-0.3, 0.3), y, h), rr.uniform(0.12, 0.26), 0.07, CHAR, n=5)
        if h > 2.2:
            mb.cyl((x, y, h * 0.6), (x + rr.uniform(-1, 1), y + rr.uniform(-0.4, 0.4), h * 1.05), 0.06, 0.02, CHAR, n=4)
        patch(mb, x, y, rr.uniform(0.8, 2.0), rr.choice((CHAR, '#3a3430')), rr, z=0.06)
    for (x, y) in ((-46, 6), (-42.5, 5.8), (-46.2, 9.5), (-42.4, 9.7)):                         # the posts of a burned house, far off
        mb.cyl((x, y, 0), (x + rr.uniform(-0.15, 0.15), y, rr.uniform(1.2, 2.3)), 0.1, 0.07, CHAR, n=5)
    for k in range(40):                                       # stones and clods thrown out of the ditch
        if k % 2:
            mb.rock(rr.uniform(-14, 40), rr.uniform(-1.3, -0.7), rr.uniform(0.08, 0.2), '#7a7262' if k % 4 == 1 else STONE_DK, rr, z=0.3)
        else:
            mb.rock(WX0 + rr.uniform(-1.3, -0.7), rr.uniform(2, 50), rr.uniform(0.08, 0.2), '#7a7262' if k % 4 else STONE_DK, rr, z=0.3)
    mb.build('burned')
    clouds('#959893', '#464c50', ((-900, 1300, 300, 520), (300, 1500, 360, 600), (1300, 900, 300, 480), (-1500, 500, 320, 520), (-300, 1000, 520, 700),
                                  (900, 1700, 620, 700), (-1100, 1700, 660, 640), (-1700, 1300, 450, 600), (200, 2000, 800, 800),
                                  (-520, 460, 85, 240), (-230, 720, 110, 300), (-780, 160, 80, 240), (80, 820, 130, 320), (-420, 980, 150, 360), (-900, 600, 120, 320)), hk=0.2)   # low banks in the high view
    BIRDS = birds('vultures', (10, 45, 42), 4, 16, 8, size=1.1)

# ================================================================ the clearing, dusk, 1874 (shot 3.2)
if SURR:
    rr = random.Random(1874)
    mb = MB()
    # the clearing: trampled grass and bare earth round Garcia's mark (the origin), opening toward the lens
    for k in range(120):
        a, r = rr.uniform(0, 6.28), 9.0 * rr.random() ** 0.6
        patch(mb, r * math.cos(a), r * math.sin(a) * 1.3, rr.uniform(0.6, 2.2), rr.choice(('#7f7a48', '#8a8450', '#74703f', '#8f8a52')), rr, z=0.03 + 0.003 * (k % 4), sq=0.7)
    for k in range(900):                                     # grass in the clearing, longer toward its edges and the lens
        x, y = rr.uniform(-16, 16), rr.uniform(-14, 12)
        d = math.hypot(x, y * 1.2)
        tuft(mb, x, y, rr.uniform(0.15, 0.4) * (1 + max(0.0, d - 6) * 0.12), rr, (GRASS_DRY, GRASS, '#8f8a4e', GRASS_DK), n=6)
    # the manigua: tall grass and scrub on three sides, thick behind the soldiers, thinner toward the lens
    for k in range(2600):
        a, r = rr.uniform(0, 6.28), rr.uniform(10.5, 60)
        x, y = r * math.cos(a), r * math.sin(a) + 4
        if y < -6 and abs(x) < 14:                           # the lens's side stays open
            continue
        h = rr.uniform(0.6, 1.5) * (1.0 if r > 14 else 0.7)
        tuft(mb, x, y, h, rr, (GRASS, GRASS_DK, GRASS_DRY, '#8f8a4e'), n=7)
    for k in range(160):                                     # tall grass framing the lower corners, close to the lens
        x, y = rr.choice((-1, 1)) * rr.uniform(3.0, 8.0), rr.uniform(-5.0, -1.5)
        tuft(mb, x + 2.0, y, rr.uniform(0.7, 1.4), rr, (GRASS_DK, GRASS, '#8f8a4e'), n=7)
    for k in range(18):                                      # a few stones, a fallen trunk
        mb.rock(rr.uniform(-9, 9), rr.uniform(-7, 9), rr.uniform(0.08, 0.3), STONE if k % 2 else STONE_DK, rr, z=0.02)
    mb.cyl((-7.5, 3.0, 0.18), (-3.8, 4.6, 0.14), 0.2, 0.15, WOOD_GREY, n=7)
    mb.cyl((-4.6, 4.2, 0.15), (-4.2, 5.2, 0.5), 0.06, 0.03, WOOD_GREY, n=4)
    for k in range(7):                                       # a dead tree at the clearing's edge, bare branches against the sky
        a, el = 0.9 * k - 2.5, 0.5 + 0.12 * (k % 3)
        mb.cyl((12.5, 15.0, 3.0 + 0.4 * k), (12.5 + 2.6 * math.cos(a), 15.0 + 1.0 * math.sin(a), 3.0 + 0.4 * k + 2.4 * math.sin(el)), 0.09, 0.03, '#4a4038', n=4)
    mb.cyl((12.5, 15.0, 0), (12.7, 15.0, 6.0), 0.3, 0.16, '#4a4038', n=6)
    mb.build('manigua')
    for k, (x, y, r) in enumerate(((-19, 16, 2.4), (-24, 23, 2.8), (-12, 25, 2.2), (7, 25, 2.4), (16, 23, 2.0), (21, 12, 2.2), (26, 18, 2.8), (-26, 8, 2.4),
                                   (-4, 29, 2.6), (11, 31, 2.2), (-16, 32, 2.8), (29, 28, 3.0), (-31, 21, 2.8), (23, 0, 2.0), (-22, -1, 2.2))):
        for j in range(4):                                    # scrub: clumps of small rounded bushes, not single domes
            ico(f'scrub{k}_{j}', (x + rr.uniform(-1.6, 1.6) * r, y + rr.uniform(-0.8, 0.8) * r, r * rr.uniform(0.35, 0.6)), r * rr.uniform(0.45, 0.7),
                ('#3a4f30', '#43593a', '#4d6236', '#34482c')[(k + j) % 4], 2, (1.2, 1.0, 0.9), seed=k * 7 + j)
    cane_field('cane_s', -70.0, 36.0, 70.0, 90.0, 3.2, 7, edges='S')
    pm = MB()
    for k, (x, y, h) in enumerate(((-13.5, 26.0, 13.0), (8.0, 33.0, 15.0), (22.0, 27.0, 12.0), (-28.0, 34.0, 14.0), (2.0, 48.0, 16.0), (32.0, 40.0, 13.0),
                                   (-40.0, 22.0, 12.0), (-6.0, 60.0, 15.0))):
        royal_palm(pm, x, y, h, 90 + k, name=f'crown{k}')
    pm.build('palm_trunks')
    clouds('#f2b98a', '#6f5a6a', ((-900, 1500, 260, 300), (300, 1700, 330, 340), (1100, 1200, 240, 260), (-1500, 900, 300, 300)), hk=0.25)
    birds('birds', (-14, 40, 24), 6, 10, 4)

# ================================================================ the tent, the night of May 18, 1895
CANDLE = None
if TENT:
    # after plate S12: seen from the open south end, the desk and candle left of centre, the hammock slung across the
    # back, the east side's flap drawn back in a long diagonal, the night, palms and stars beyond it on the right
    rr = random.Random(18)
    def cloth(name, c0, c1, trans=0.3, scale=1.6):
        """cloth the candle shines through: lit from inside, it glows outside; mottled between two tones"""
        cm = bpy.data.materials.new(name)
        cm.use_nodes = True
        nt = cm.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        df, tl, mx, o = nt.nodes.new('ShaderNodeBsdfDiffuse'), nt.nodes.new('ShaderNodeBsdfTranslucent'), nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeOutputMaterial')
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        vor = nt.nodes.new('ShaderNodeTexVoronoi')
        vor.inputs['Scale'].default_value = scale
        nt.links.new(geo.outputs['Position'], vor.inputs['Vector'])
        rmp_ = nt.nodes.new('ShaderNodeValToRGB')
        rmp_.color_ramp.elements[0].color, rmp_.color_ramp.elements[1].color = lin(c0), lin(c1)
        nt.links.new(vor.outputs['Color'], rmp_.inputs['Fac'])
        nt.links.new(rmp_.outputs['Color'], df.inputs['Color'])
        nt.links.new(rmp_.outputs['Color'], tl.inputs['Color'])
        mx.inputs['Fac'].default_value = trans
        nt.links.new(df.outputs[0], mx.inputs[1]); nt.links.new(tl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface'])
        return cm
    cm = cloth('canvas', '#b79d6a', '#d2b981')
    CM = {CANVAS: cm}
    TW2, WALLH, TRZ, TY0, TY1, FY = 2.0, 1.0, 2.7, -2.2, 2.6, 0.6    # half width, wall height, ridge, south (open) end, back, where the east side opens
    mb = MB()

    def roof(sx, ya, yb, ny_=8):
        vs, fs = [], []
        for j in range(ny_ + 1):
            y = ya + (yb - ya) * j / ny_
            for i in range(5):
                u = i / 4
                sag = (0.07 * math.sin(math.pi * j / ny_) + 0.05) * math.sin(math.pi * u)
                vs.append((sx * TW2 * u, y, TRZ + (WALLH - TRZ) * u - sag + 0.02 * math.sin(j * 2.1 + i * 1.3)))
        for j in range(ny_):
            for i in range(4):
                a = j * 5 + i
                fs.append((a, a + 1, a + 6, a + 5))
        mb.poly(vs, fs, CANVAS)

    def wall(sx, ya, yb, n_=6):
        vs, fs = [], []
        for j in range(n_ + 1):
            y = ya + (yb - ya) * j / n_
            b = 0.05 * math.sin(j * 1.9)
            vs += [(sx * (TW2 + b), y, 0.0), (sx * (TW2 + b * 0.5), y, WALLH)]
        for j in range(n_):
            fs.append((2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1))
        mb.poly(vs, fs, CANVAS)

    roof(-1, TY0, TY1); wall(-1, TY0, TY1)
    roof(1, FY, TY1, 5); wall(1, FY, TY1, 4)
    mb.poly([(-TW2, TY1, 0), (TW2, TY1, 0), (TW2, TY1, WALLH), (0, TY1, TRZ), (-TW2, TY1, WALLH)], [(0, 1, 2, 3, 4)], CANVAS)      # the back
    # the east flap, drawn back: from the ridge it sweeps down and forward to a peg, gathered and tied half way
    P0, RG, EV, GD, PG_, MID = (0.03, -0.9, TRZ - 0.03), (0.03, FY, TRZ - 0.03), (TW2, FY, WALLH), (TW2 + 0.05, FY, 0.0), (2.05, -1.25, 0.0), (1.2, -0.2, 1.3)
    mb.poly([P0, RG, EV, MID, GD, PG_, (0.7, -0.6, 2.0)], [(0, 1, 2, 3, 6), (3, 2, 4, 5), (6, 3, 5)], CANVAS)
    tent = mb.build('tent', mats=CM)
    mb = MB()
    mb.cyl((0, TY1 - 0.06, 0), (0, TY1 - 0.06, TRZ + 0.1), 0.045, 0.04, WOOD_DK, n=6)                 # the back pole
    mb.cyl((0, TY0 - 0.2, TRZ + 0.02), (0, TY1 + 0.1, TRZ + 0.02), 0.035, 0.035, WOOD_DK, n=5)         # the ridge pole
    for sx in (-1, 1):
        mb.cyl((sx * TW2, TY0 if sx < 0 else FY, WALLH), (sx * TW2, TY1, WALLH), 0.03, 0.03, WOOD_DK, n=5)     # eave poles
        for y in ((TY0, 0.2, TY1) if sx < 0 else (FY, TY1)):
            mb.cyl((sx * TW2, y, 0), (sx * TW2, y, WALLH + 0.05), 0.04, 0.035, WOOD_DK, n=5)
            mb.cyl((sx * TW2, y, WALLH), (sx * (TW2 + 1.3), y, 0.0), 0.006, 0.006, '#b8a679', n=3)
            mb.cyl((sx * (TW2 + 1.3), y, -0.05), (sx * (TW2 + 1.36), y, 0.18), 0.02, 0.02, WOOD, n=4)
    mb.cyl(MID, (3.3, -1.9, 0.0), 0.008, 0.008, '#b8a679', n=3)                                        # the flap's tie
    mb.cyl((3.3, -1.9, -0.05), (3.36, -1.94, 0.2), 0.02, 0.02, WOOD, n=4)
    # the floor: trodden earth, stones
    mb.poly([(-TW2, TY0 - 2.4, 0.02), (TW2 + 0.4, TY0 - 2.4, 0.02), (TW2 + 0.4, TY1, 0.02), (-TW2, TY1, 0.02)], [(0, 1, 2, 3)], '#6b4a30')
    for k in range(50):
        patch(mb, rr.uniform(-1.9, 2.2), rr.uniform(-4.4, 2.5), rr.uniform(0.15, 0.6), rr.choice(('#5e4028', '#7a5636', '#553a26')), rr, z=0.03 + 0.003 * (k % 4))
    for k in range(40):
        mb.rock(rr.uniform(-1.8, 2.2), rr.uniform(-4.2, 2.4), rr.uniform(0.015, 0.05), '#8a6a48' if k % 2 else '#4a3626', rr, z=0.03)
    mb.build('tent_floor')
    mb = MB()                                                 # the desk is its own object: Marti's card draws its own desk and hides it
    # the ammunition box as a desk: boards, cleats, rope handles
    DX0, DX1, DY0, DY1, DZ = -1.3, -0.1, 0.85, 1.42, 0.55
    for k in range(4):
        mb.box(DX0, DY0, 0.02 + k * 0.13, DX1, DY1, 0.02 + k * 0.13 + 0.122, '#8a6238' if k % 2 else '#7a5630')
    mb.box(DX0 - 0.03, DY0 - 0.03, DZ - 0.02, DX1 + 0.03, DY1 + 0.03, DZ + 0.02, '#946a3c')
    for x in (DX0 + 0.14, DX1 - 0.14):
        mb.box(x - 0.05, DY0 - 0.03, 0.02, x + 0.05, DY0, DZ, '#5e4024')
        mb.box(x - 0.05, DY0 - 0.02, DZ + 0.02, x + 0.05, DY1 + 0.02, DZ + 0.035, '#5e4024')
    mb.cyl((DX1 + 0.01, DY0 + 0.12, 0.34), (DX1 + 0.08, DY0 + 0.28, 0.24), 0.012, 0.012, '#b8a679', n=4)
    mb.cyl((DX1 + 0.08, DY0 + 0.28, 0.24), (DX1 + 0.01, DY0 + 0.44, 0.34), 0.012, 0.012, '#b8a679', n=4)
    PX_, PY_ = -0.68, 1.08                                   # the pages already written, stacked by the candle where its light falls
    for k, (px, py, a) in enumerate(((PX_, PY_, 0.25), (PX_ + 0.04, PY_ + 0.03, 0.12), (PX_ - 0.12, PY_ + 0.1, 0.55), (PX_ + 0.02, PY_ - 0.02, 0.3))):
        Rz = Matrix.Rotation(a, 3, 'Z')
        mb.box(px - 0.105, py - 0.15, DZ + 0.037 + 0.003 * k, px + 0.105, py + 0.15, DZ + 0.04 + 0.003 * k, '#efe6cf', R=Rz)
    for k in range(7):                                         # lines of handwriting on the top sheet
        Rz = Matrix.Rotation(0.3, 3, 'Z')
        mb.box(PX_ - 0.07, PY_ - 0.1 + k * 0.03, DZ + 0.053, PX_ + 0.07 - 0.03 * (k == 6), PY_ - 0.093 + k * 0.03, DZ + 0.055, '#5a5048', R=Rz, piv=(PX_, PY_, DZ + 0.05))
    mb.box(-0.28, 0.9, DZ + 0.037, -0.07, 1.2, DZ + 0.04, '#efe6cf', R=Matrix.Rotation(-0.1, 3, 'Z'))   # the sheet in front of him
    mb.cyl((-0.86, 1.3, DZ + 0.035), (-0.86, 1.3, DZ + 0.095), 0.032, 0.032, '#1d1f24', n=7)        # the ink bottle
    mb.cyl((-0.86, 1.3, DZ + 0.095), (-0.86, 1.3, DZ + 0.115), 0.015, 0.015, '#1d1f24', n=6)
    mb.cyl((-0.56, 0.98, DZ + 0.05), (-0.4, 1.1, DZ + 0.054), 0.006, 0.004, '#2a2420', n=4)        # a spare pen
    CX0, CY0 = -1.02, 1.14                                    # the candle in a bottle
    mb.cyl((CX0, CY0, DZ + 0.035), (CX0, CY0, DZ + 0.21), 0.04, 0.04, '#55683e', n=8)
    mb.cyl((CX0, CY0, DZ + 0.21), (CX0, CY0, DZ + 0.27), 0.04, 0.016, '#55683e', n=8)
    mb.cyl((CX0, CY0, DZ + 0.27), (CX0, CY0, DZ + 0.31), 0.016, 0.018, '#55683e', n=8)
    mb.cyl((CX0, CY0, DZ + 0.3), (CX0, CY0, DZ + 0.41), 0.012, 0.011, '#efe2c0', n=6)
    mb.build('desk')
    mb = MB()
    MX, MY = -0.72, 0.95                                      # where Marti's card stands (its drawn desk over the 3D one's place)
    # a crate with a folded dark coat, front left; a crate, the machete and the boots under the hammock
    for k in range(3):
        mb.box(-1.9, -1.0, 0.02 + k * 0.15, -1.2, -0.35, 0.02 + k * 0.15 + 0.14, '#7a5630' if k % 2 else '#6b4a2a')
    mb.box(-1.86, -0.98, 0.46, -1.26, -0.4, 0.55, '#2f3547')
    mb.box(-1.8, -1.03, 0.2, -1.3, -0.97, 0.52, '#1d212b', R=Matrix.Rotation(0.12, 3, 'X'))
    mb.box(-1.7, -0.9, 0.55, -1.36, -0.5, 0.6, '#3a4156')
    for k in range(3):
        mb.box(0.7, 1.05, 0.02 + k * 0.15, 1.45, 1.6, 0.02 + k * 0.15 + 0.14, '#7a5630' if k % 2 else '#6b4a2a')
    mb.poly([(0.86, 1.0, 0.03), (0.94, 1.0, 0.03), (1.0, 1.04, 0.75), (0.9, 1.04, 0.8)], [(0, 1, 2, 3)], '#aeb2b0')    # the machete, leaning
    mb.cyl((0.95, 1.04, 0.76), (0.98, 1.05, 0.95), 0.022, 0.02, '#5a3a22', n=5)
    for k, x in enumerate((1.55, 1.78)):                      # boots
        mb.cyl((x, 0.75 - 0.08 * k, 0.02), (x + 0.02, 0.75 - 0.08 * k, 0.4), 0.065, 0.075, '#2b2420', n=7)
        mb.box(x - 0.065, 0.5 - 0.08 * k, 0.02, x + 0.065, 0.78 - 0.08 * k, 0.12, '#2b2420')
    # the hammock, a net slung from the back pole to the corner post
    HA, HB = Vector((0.03, TY1 - 0.1, 1.72)), Vector((TW2 - 0.02, FY + 0.05, 1.62))
    d_ = (HB - HA)
    side_ = Vector((-d_.y, d_.x, 0)).normalized()
    hv, hf, ne = [], [], 9
    for i in range(ne):
        u = 0.2 + 0.6 * i / (ne - 1)
        c_ = HA + d_ * u - Vector((0, 0, 0.62 * max(0.0, math.sin(math.pi * (u - 0.2) / 0.6)) ** 0.8 + 0.3))
        wd_ = 0.34 * max(0.0, math.sin(math.pi * (u - 0.2) / 0.6)) ** 0.5 + 0.12
        hv += [tuple(c_ - side_ * wd_ + Vector((0, 0, 0.2 * wd_ / 0.46))), tuple(c_), tuple(c_ + side_ * wd_ + Vector((0, 0, 0.2 * wd_ / 0.46)))]
    for i in range(ne - 1):
        a = i * 3
        hf += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    mb.poly(hv, hf, '#a8905e')
    for end, P_ in ((0, HA), (ne - 1, HB)):
        for q in range(3):
            for t in (0.0, 0.5, 1.0):
                a_, b_ = Vector(hv[end * 3 + (0 if q == 0 else 1 if q == 1 else 2)]), Vector(hv[end * 3 + (1 if q == 0 else 2 if q == 1 else 1)])
                mb.cyl(P_, a_.lerp(b_, t), 0.006, 0.006, '#c9b98d', n=3, caps=False)
    things = mb.build('tent_things', mats={'#a8905e': cloth('hammock', '#c4a572', '#dcc08a', trans=0.7, scale=6.0)})
    la = bpy.data.lights.new('hammock_fill', 'POINT')         # the candle's light thrown back off the floor, under the hammock
    la.energy, la.color, la.shadow_soft_size = 9.0, (1.0, 0.62, 0.32), 0.6
    lo_ = bpy.data.objects.new('hammock_fill', la)
    sc.collection.objects.link(lo_)
    lo_.location = (1.1, 1.2, 0.5)
    # outside: dark ground, grass, palms and brush as shapes against the sky
    mb = MB()
    for k in range(420):
        x, y = rr.uniform(2.6, 16), rr.uniform(-6, 14)
        tuft(mb, x, y, rr.uniform(0.15, 0.6), rr, ('#26301f', '#1f281b', '#2f3a24'), n=5)
    for k in range(60):
        tuft(mb, rr.uniform(2.3, 4.2), rr.uniform(-2.6, 0.2), rr.uniform(0.3, 0.7), rr, ('#3a4028', '#2f3a24'), n=6)
    mb.build('outside')
    pm = MB()
    for k, (x, y, h) in enumerate(((12.9, 48.3, 10), (18.7, 46.4, 12), (22.7, 44.5, 9), (12.4, 38.0, 8), (26.4, 59.4, 13), (11.0, 22.5, 6.5), (30.0, 36.0, 10),
                                   (7.0, 62.0, 12), (20.0, 70.0, 11), (36.0, 52.0, 12))):
        royal_palm(pm, x, y, h, 30 + k, name=f'crown{k}', L=3.8)
    pm.build('palm_trunks')
    for ob in bpy.data.objects:                                # the palms are flat dark shapes against the night, as in the plate
        if ob.name == 'palm_trunks' or ob.name.startswith('crown'):
            n_ = len(ob.data.materials)
            ob.data.materials.clear()
            for _ in range(n_):
                ob.data.materials.append(mat('#0d1418'))
    for k in range(9):
        ico(f'brush{k}', (6 + k * 3.2 + rr.uniform(-1, 1), 16 + rr.uniform(-5, 6), 1.4), rr.uniform(2.4, 3.8), '#1d2a1f', 1, (1.5, 1.0, 0.8), seed=k)
    # the candle's flame and its light
    fl = glow(ico('flame', (CX0, CY0, DZ + 0.455), 0.02, '#f7e3a6', 2, (0.75, 0.75, 2.4)), '#ffd98a', 14.0)
    ld = bpy.data.lights.new('candle', 'POINT')
    ld.energy, ld.color, ld.shadow_soft_size = 70.0, (1.0, 0.6, 0.27), 0.03
    CANDLE = bpy.data.objects.new('candle', ld)
    sc.collection.objects.link(CANDLE)
    CANDLE.location = (CX0, CY0, DZ + 0.48)
    CFLAME = fl
    if fl.location.length < 1e-6:                             # ico() leaves the origin at the world's: put it in the flame, so the
        c_ = sum((v.co for v in fl.data.vertices), Vector()) / len(fl.data.vertices)   # candle move's scale-up grows it in place
        for v in fl.data.vertices:
            v.co -= c_
        fl.location = c_
    # plate S12 paints the whole tent warm: the canvas throws the candle's light back. Two soft warm lights cheat that
    # bounce (one up under the ridge, one low from the open end, the camera's side, so the seated card is not a black
    # cut-out), and they follow the candle when it is lit (see the candle move)
    BOUNCE = []
    for nm, loc, e, sz, rot in (('bounce_roof', (-0.5, 0.9, 2.1), 34.0, 2.2, (0, 0, 0)), ('bounce_front', (0.3, -1.9, 1.1), 16.0, 2.0, (math.radians(80), 0, 0))):
        la = bpy.data.lights.new(nm, 'AREA')
        la.energy, la.color, la.size = e, (1.0, 0.62, 0.32), sz
        la.shadow_soft_size = sz
        lo_ = bpy.data.objects.new(nm, la)
        sc.collection.objects.link(lo_)
        lo_.location = loc
        lo_.rotation_euler = rot if nm == 'bounce_front' else (math.pi, 0, 0)       # the roof light shines down
        BOUNCE.append(lo_)
    BOUNCE.append(bpy.data.objects['hammock_fill'])           # it follows the candle too
    # the halo round the flame, a soft disc of light as the plate paints it (faces the lens, fades to nothing)
    hm = bpy.data.materials.new('halo')
    hm.use_nodes = True
    nt = hm.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tc, gr, mr_, em_, tr_, mx_, out_ = (nt.nodes.new(t) for t in ('ShaderNodeTexCoord', 'ShaderNodeTexGradient', 'ShaderNodeMapRange', 'ShaderNodeEmission',
                                                              'ShaderNodeBsdfTransparent', 'ShaderNodeMixShader', 'ShaderNodeOutputMaterial'))
    gr.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])
    mr_.inputs['From Min'].default_value, mr_.inputs['From Max'].default_value = 0.0, 1.0
    mr_.inputs['To Min'].default_value, mr_.inputs['To Max'].default_value = 0.0, 0.55
    mr_.interpolation_type = 'SMOOTHSTEP'
    nt.links.new(gr.outputs['Fac'], mr_.inputs['Value'])
    em_.inputs['Color'].default_value = lin('#f2a94a')
    em_.inputs['Strength'].default_value = 4.5
    nt.links.new(mr_.outputs['Result'], mx_.inputs['Fac'])
    nt.links.new(tr_.outputs[0], mx_.inputs[1]); nt.links.new(em_.outputs[0], mx_.inputs[2]); nt.links.new(mx_.outputs[0], out_.inputs['Surface'])
    hm.blend_method, hm.shadow_method = 'BLEND', 'NONE'
    hv_ = [(math.cos(2 * math.pi * k / 24), 0, math.sin(2 * math.pi * k / 24)) for k in range(24)]
    HALO = mesh_from('halo', hv_ + [(0, 0, 0)], [(k, (k + 1) % 24, 24) for k in range(24)], '#f2a94a')
    HALO.data.materials.clear(); HALO.data.materials.append(hm)
    HALO.location, HALO.scale = (CX0, CY0 + 0.06, DZ + 0.46), (0.34, 0.34, 0.34)
    HALO.visible_shadow = False
    tcon = HALO.constraints.new('TRACK_TO')
    tcon.target, tcon.track_axis, tcon.up_axis = sc.camera, 'TRACK_NEGATIVE_Y', 'UP_Z'
    # the stars: small flat lights on a far dome, thicker along a band
    vs, fs_ = [], []
    sr = random.Random(1895)
    for k in range(1600):
        az = sr.uniform(0, 2 * math.pi)
        el = math.asin(sr.uniform(0.02, 1.0))
        if k > 900:
            el = max(0.03, min(1.5, 0.55 + 0.45 * math.sin(az - 0.2) + sr.gauss(0, 0.1)))         # the Milky Way's band
        d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
        c = d * 1500
        s_ = (2.0 + 5.0 * sr.random() ** 5) * (1.0 if k <= 900 else 0.7)
        u = d.cross(Vector((0, 0, 1))).normalized() * s_
        v = d.cross(u).normalized() * s_
        i = len(vs)
        vs += [tuple(c - u), tuple(c - v), tuple(c + u), tuple(c + v)]
        fs_.append((i, i + 1, i + 2, i + 3))
    STARS = glow(mesh_from('stars', vs, fs_, '#ffffff'), '#e6ecf5', 3.0)

# ================================================================ people: four new costumes for the kit, and their cards
C = PG['COSTUMES']
R0, C0, scaled, capped, disc_, band = PG['R0'], PG['C0'], PG['scaled'], PG['capped'], PG['disc'], PG['band']
straw_crown = lambda: capped([R0, scaled(R0, 1.02, C0, 0.3), scaled(R0, 0.85, C0, 0.38)])
straw_brim = lambda: disc_(scaled(R0, 0.98, C0), scaled(R0, 2.0, C0, -0.1, 1.9), curl=-0.06)


def head_cloth():
    rb, c = PG['hring'](PG['ZB'] + 0.05, 0.06)
    return capped([rb, scaled(rb, 1.0, c, 0.18), scaled(rb, 0.7, c, 0.3)])


def head_bundle():
    v, f = PG['dome'](PG['HZTOP'] + 0.05, 0.8, 0.7, 8, 3, C0[0], C0[1])
    return v, f


def shoulder_sack():
    sh = PG['bone_head']('RightArm')
    return PG['dome'](sh.z + 0.1, 0.7, 1.2, 8, 3, sh.x - 0.2, sh.y)


BELT = lambda: band(PG['ZW'], 0.1, off=0.04)
C['farm_w'] = dict(coat='#e6dcc0', skin='#9a6f4e', hair='#a8382c', legs='#6f8aa3', shoes='#5a4636',
                   parts=[('dress', 'Hips', lambda: PG['skirt'](0.42, 1.0), '#6f8aa3'), ('cloth', 'Head', head_cloth, '#a8382c'),
                          ('bundle', 'Head', head_bundle, '#efe9dc')])
C['farm_m'] = dict(coat='#ece6d6', skin='#9a6f4e', hair='#2a2622', legs='#e2dccb', shoes='#5a4636',
                   parts=[('crown', 'Head', straw_crown, '#cdb98a'), ('brim', 'Head', straw_brim, '#cdb98a'), ('belt', 'Hips', BELT, '#5a4636'),
                          ('sack', 'Spine2', shoulder_sack, '#a08a62')])
C['spanish'] = dict(coat=RAY, skin='#c99a74', hair='#2a2622', legs=RAY, shoes='#efe9dc',
                    parts=[('crown', 'Head', straw_crown, '#e2c98a'), ('brim', 'Head', straw_brim, '#e2c98a'), ('belt', 'Hips', BELT, '#7a4a2c'),
                           ('stock', 'Spine2', PG['rifle_stock'], '#6b4028'), ('barrel', 'Spine2', PG['rifle_barrel'], '#2b2622')])
C['marti_back'] = dict(coat='#2a2622', skin='#d9b38f', hair='#2a2420', legs='#2b2824', shoes='#1d1b18',
                       parts=[('tails', 'Hips', lambda: PG['tails'](1.3, 0.8), '#25221f'), ('collar', 'Spine2', lambda: PG['collar'](0.14), '#efe9dc')])

# ---- placeholder cards, painted here under the names render/cards_hook.py looks up (ph_<costume>_<k>; k: 0 standing
# from the front, 1 and 2 the two walk drawings, 3 seated, 4 standing from behind). Faceless flat shapes with a dark
# outline. The farm people's walk drawings are back views (they only ever walk away from the lens).
import numpy as np
PPM = 230
INK = (0.1, 0.085, 0.08)


class Cv:
    def __init__(s, wm, hm):
        s.W, s.H = int(wm * PPM), int(hm * PPM)
        xs = (np.arange(s.W) + 0.5) / PPM - wm / 2
        ys = (np.arange(s.H) + 0.5) / PPM
        s.X, s.Y = np.meshgrid(xs, ys)
        s.rgb = np.zeros((s.H, s.W, 3))
        s.a = np.zeros((s.H, s.W), bool)

    def put(s, mask, col):
        h = col.lstrip('#')
        s.rgb[mask] = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        s.a |= mask

    def rect(s, x0, y0, x1, y1, col):
        s.put((s.X >= x0) & (s.X <= x1) & (s.Y >= y0) & (s.Y <= y1), col)

    def ell(s, cx, cy, rx, ry, col, top=None):
        m = ((s.X - cx) / rx) ** 2 + ((s.Y - cy) / ry) ** 2 <= 1
        if top is not None:
            m &= s.Y >= top
        s.put(m, col)

    def trap(s, y0, y1, w0, w1, col, c0=0.0, c1=0.0):
        u = np.clip((s.Y - y0) / max(1e-6, y1 - y0), 0, 1)
        m = (s.Y >= y0) & (s.Y <= y1) & (np.abs(s.X - (c0 + (c1 - c0) * u)) <= (w0 + (w1 - w0) * u) / 2)
        s.put(m, col)

    def limb(s, x0, y0, x1, y1, w, col):
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        t = np.clip(((s.X - x0) * dx + (s.Y - y0) * dy) / L2, 0, 1)
        m = (s.X - x0 - t * dx) ** 2 + (s.Y - y0 - t * dy) ** 2 <= (w / 2) ** 2
        s.put(m, col)
        return m

    def stripes(s, mask_col, col2, pitch=0.022):
        h = mask_col.lstrip('#')
        base = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
        m = s.a & (np.abs(s.rgb - base).sum(axis=2) < 0.01) & (((s.X / pitch).astype(int) % 2) == 0)
        h2 = col2.lstrip('#')
        s.rgb[m] = [int(h2[i:i + 2], 16) / 255 for i in (0, 2, 4)]

    def rim(s, col, dx=0, dy=0, mix=0.65):
        """light caught along one side of the drawing: the pixels whose neighbour dx, dy pixels away is outside it"""
        m = s.a & ~np.roll(np.roll(s.a, -dy, 0), dx, 1)
        h = col.lstrip('#')
        c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
        s.rgb[m] = s.rgb[m] * (1 - mix) + c * mix

    def image(s, name):
        a = s.a
        d = a.copy()
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                d |= np.roll(np.roll(a, dy, 0), dx, 1)
        px = np.zeros((s.H, s.W, 4), dtype=np.float32)
        px[d & ~a] = (*INK, 1.0)
        px[a, :3] = s.rgb[a]
        px[a, 3] = 1.0
        img = bpy.data.images.get(name) or bpy.data.images.new(name, s.W, s.H, alpha=True)
        img.alpha_mode = 'STRAIGHT'
        img.pixels.foreach_set(px.ravel())
        img.update()
        img.pack()
        return img


def paint(costume, k):
    c = C[costume]
    base = c.get('base', costume)                              # the reconcentrados are drawn as the farm people, in worn, faded clothes
    back = k == 4 or (k in (1, 2) and base in ('farm_w', 'farm_m'))
    sw = (0.0, 0.07, -0.07, 0.0, 0.0)[k]
    skin, hairc = c['skin'], c['hair']
    if costume == 'marti_back':                               # seated on a box, seen from behind, bent a little to his writing
        cv = Cv(1.0, PH['marti_back'])
        cv.rect(-0.27, 0.0, 0.27, 0.4, '#4a3a28')                                    # the box he sits on
        cv.rect(-0.27, 0.36, 0.27, 0.4, '#3a2e20')
        cv.rect(-0.25, 0.04, -0.2, 0.36, '#3a2e20'); cv.rect(0.2, 0.04, 0.25, 0.36, '#3a2e20')
        for sx in (-1, 1):                                    # legs either side, boots
            cv.limb(sx * 0.2, 0.42, sx * 0.34, 0.1, 0.13, c['legs'])
            cv.ell(sx * 0.36, 0.045, 0.09, 0.045, c['shoes'])
        cv.trap(0.36, 0.52, 0.62, 0.5, c['coat'])                                    # the coat's skirt spread on the seat
        cv.trap(0.5, 1.0, 0.44, 0.5, c['coat'], 0.0, 0.01)                           # the back
        cv.ell(0.0, 1.0, 0.25, 0.07, c['coat'])                                      # the shoulders
        cv.limb(-0.24, 0.98, -0.3, 0.7, 0.12, c['coat'])                             # the left arm, down to the paper
        cv.limb(0.24, 0.98, 0.36, 0.74, 0.12, c['coat'])                             # the right arm out, writing
        cv.limb(0.36, 0.74, 0.28, 0.66, 0.1, c['coat'])
        cv.rect(-0.005, 0.42, 0.005, 0.95, '#1a1816')                                # the coat's centre seam
        cv.rect(-0.06, 1.03, 0.06, 1.09, skin)                                       # the neck
        cv.rect(-0.075, 1.03, 0.075, 1.05, '#e6dfcf')                                # a line of collar
        cv.ell(0.0, 1.16, 0.09, 0.105, hairc)                                        # the back of the head
        cv.rect(-0.16, 0.6, 0.16, 0.92, '#2e2925')                                   # the coat's back, a shade lighter between the seams
        cv.rim('#c98a46', dx=-7, mix=0.6)                                            # the candle (on his right, ahead of him) edges him in warm light
        cv.rim('#b07a40', dy=5, mix=0.35)
        return cv.image(f'ph_{costume}_{k}')
    cv = Cv(1.0, PH[costume])
    if base == 'farm_w':
        blue, cream, red = c['legs'], c['coat'], c.get('accent', '#a8382c')
        cv.trap(0.04, 0.95, 0.74 + abs(sw), 0.34, blue)                              # the skirt
        cv.trap(0.04, 0.1, 0.74 + abs(sw), 0.72 + abs(sw), c.get('hem', '#5a748c'))
        cv.ell(-0.08 - sw, 0.03, 0.06, 0.03, skin); cv.ell(0.1 + sw, 0.03, 0.06, 0.03, skin)   # bare feet
        cv.trap(0.93, 1.36, 0.34, 0.4, cream)                                        # the blouse
        cv.limb(-0.21, 1.33, -0.25, 0.98, 0.09, cream)                               # one arm down, a small bundle in the hand
        cv.ell(-0.26, 0.93, 0.04, 0.04, skin)
        if c.get('bundle', True):
            cv.limb(0.21, 1.33, 0.33, 1.5, 0.09, cream)                              # the other up to steady the load
            cv.limb(0.33, 1.5, 0.2, 1.72, 0.07, skin)
        else:
            cv.limb(0.21, 1.33, 0.24, 0.98, 0.09, cream)                             # both arms down, close in
            cv.ell(0.24, 0.93, 0.04, 0.04, skin)
        cv.rect(-0.045, 1.35, 0.045, 1.42, skin)
        cv.ell(0.0, 1.5, 0.095, 0.105, skin if not back else red)
        cv.ell(0.0, 1.53, 0.1, 0.09, red, top=1.5 if not back else None)             # the headscarf
        if back:
            cv.trap(1.36, 1.44, 0.05, 0.12, red)                                     # its knot and tail
        if c.get('bundle', True):
            cv.ell(0.0, 1.72, 0.27, 0.15, '#efe9dc')                                 # the white bundle on her head
            cv.ell(0.02, 1.84, 0.06, 0.04, '#d9d2c0')
            cv.rect(-0.2, 1.66, 0.2, 1.675, '#cfc6b0')
    else:
        stripes = costume == 'spanish'
        coat, legs = c['coat'], c['legs']
        for side, s in ((-1, sw), (1, -sw)):                  # trousers and feet
            cx = side * 0.095 + s
            cv.rect(cx - 0.075, 0.05, cx + 0.075, 0.86, legs)
            if base == 'farm_m':
                cv.ell(cx + 0.01, 0.03, 0.075, 0.03, skin)
            else:
                cv.rect(cx - 0.085, 0.0, cx + 0.1, 0.07, c['shoes'])
        cv.trap(0.8, 0.9, 0.36, 0.34, legs)
        cv.trap(0.86, 1.4, 0.36, 0.44, coat)                                         # shirt or tunic
        cv.limb(-0.24, 1.36, -0.27, 0.92, 0.095, coat)
        cv.ell(-0.27, 0.88, 0.04, 0.045, skin)
        if base == 'farm_m' and c.get('sack', True):
            cv.limb(0.24, 1.36, 0.34, 1.52, 0.095, coat)                             # the arm up, holding the sack on the shoulder
            cv.limb(0.34, 1.52, 0.24, 1.62, 0.07, skin)
        else:
            cv.limb(0.24, 1.36, 0.3, 0.98, 0.095, coat)
            cv.ell(0.3, 0.95, 0.04, 0.045, skin)
        if stripes:                                           # after concept_spanish.png
            cv.stripes(coat, RAY_DK)
            cv.limb(-0.2, 0.98, 0.19, 1.36, 0.1, '#8f8c7e')                          # the grey blanket roll across the body
            cv.limb(0.2, 1.36, -0.17, 0.95, 0.025, '#7a4a2c')                        # a brown strap the other way
            cv.rect(-0.2, 0.86, 0.2, 0.91, '#7a4a2c')                                # belt, cartridge pouches
            cv.rect(-0.16, 0.83, -0.06, 0.94, '#6b3f24'); cv.rect(0.06, 0.83, 0.16, 0.94, '#6b3f24')
            for cx in (-0.095, 0.095):
                cv.rect(cx - 0.085, 0.0, cx + 0.1, 0.045, '#efe9dc')                  # white rope sandals
            cv.rect(0.345, 0.0, 0.375, 1.25, '#6b4028')                              # the rifle at the order
            cv.rect(0.352, 1.25, 0.368, 1.62, '#2b2622')
        cv.rect(-0.05, 1.39, 0.05, 1.46, skin)
        cv.ell(0.0, 1.54, 0.095, 0.105, skin if not back else hairc)
        hat = c.get('hatc', '#cdb98a' if base == 'farm_m' else '#e2c98a')
        cv.ell(0.0, 1.6, 0.27, 0.035, hat)                                           # the straw hat: brim and crown
        cv.trap(1.6, 1.72, 0.2, 0.15, hat)
        cv.rect(-0.1, 1.615, 0.1, 1.64, '#5a4130' if base == 'farm_m' else '#8a6a3a')
        if stripes and not back:
            cv.ell(0.07, 1.68, 0.028, 0.028, '#c8322a'); cv.ell(0.07, 1.68, 0.013, 0.013, '#e9b82e')   # the cockade
        if base == 'farm_m':
            if c.get('sack', True):
                cv.ell(0.2, 1.58, 0.21, 0.19, '#a08a62')                             # the sack on his shoulder
                cv.ell(0.3, 1.52, 0.12, 0.15, '#8f7a56')
                cv.limb(0.08, 1.74, 0.13, 1.8, 0.05, '#8f7a56')
    return cv.image(f'ph_{costume}_{k}')


C['recon_w'] = dict(C['farm_w'], coat='#b3a88e', legs='#5b666b', hair='#4a3a30', base='farm_w', accent='#6e4a3e', bundle=False, hem='#4a5458')
C['recon_m'] = dict(C['farm_m'], coat='#a39a84', legs='#8f866f', base='farm_m', hatc='#9c8e66', sack=False)
PH = {'farm_w': 1.92, 'farm_m': 1.86, 'spanish': 1.82, 'marti_back': 1.3, 'recon_w': 1.66, 'recon_m': 1.8}       # the height of each drawing, metres
if 'garcia' not in C:                                       # the kit body under Garcia's card (cards_hook maps 'garcia' to c_garcia)
    C['garcia'] = dict(C['spanish'], coat='#e2dccb', legs='#e2dccb')
PH['garcia'] = 1.8
C['garcia1874'] = C['garcia']                               # Garcia in 1874: dark hair and beard, hat on (c_garcia1874)
PH['garcia1874'] = 1.8
C['farm_child'] = dict(C['farm_w'], base='farm_w', bundle=False)       # a girl of about seven (c_child)
PH['farm_child'] = 1.2
PH['marti_back'] = 1.42                                     # c_marti pa2: Marti seated with the crate desk and candle drawn in
for cos in PH:
    for k in range(5):
        paint(cos, k)
K = PG['K']
PEOPLE = []
CP = {'__name__': 'card_poses'}                              # pinned sprite cells (ep2/blender/card_poses.py)
exec(compile(open(os.path.join(HERE, 'card_poses.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_poses.py'), 'exec'), CP)


def put(name, costume, x, y, heading, z=0.0, size=1.0, walk=False, phase=0.0, pose=None, face_to=None):
    """a kit person scaled so the card is the drawing's height; walkers walk straight on their heading. pose pins a
    sprite cell (card_poses.py); face_to mirrors the drawing (made facing image-right) toward that point"""
    if face_to is not None:                                   # turn to face the point; the pinned drawing mirrors to match
        heading = math.degrees(math.atan2(-(face_to[0] - x), face_to[1] - y))
    root, arm = person(name, costume, (x, y, z), heading)
    k = K * PH[costume] / 1.7 * size
    root.scale = (k, k, k)
    if pose:
        CP['POSE'][root.name] = dict(cell=pose, flip='face' if face_to is not None else False)
    if walk:
        v = PG['V'] * 0.92                                    # a slow, tired walk; small people step faster to keep up
        rate = PG['RATE'] * 0.92 / (PH[costume] / 1.7 * size)
        a = math.radians(heading)
        for f in range(N):
            root.location = (x - math.sin(a) * v * TQ[f], y + math.cos(a) * v * TQ[f], z)
            root.keyframe_insert('location', frame=f)
        if root.animation_data:
            for fc in root.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'
        bake(arm, WALK, TQ[:N], rate, phase=phase)
    else:
        stand(arm, max(N, 2), k=phase)
    PEOPLE.append(root)
    return root


if AREA == 'farm':
    put('woman', 'farm_w', -3.4, -3.2, 25)                    # by the vegetable plot, her back to the yard
    put('man_field', 'farm_m', 3.6, 21.0, -6)                 # among the tobacco
    put('man_shed', 'farm_m', 5.4, 5.4, 4)                    # at the drying shed, looking up at the leaves
if BURN:
    pr = random.Random(1896)
    # two girls walk on their mothers' left, the raised right hand in the mother's (the child is image-left of her)
    COL = [('farm_m', 0.6, -37.0, 1.0), ('farm_w', -0.4, -35.2, 1.0), ('farm_child', -0.95, -35.2, 1.0), ('farm_m', 1.1, -32.6, 0.97),
           ('farm_w', -1.0, -31.0, 0.96), ('farm_w', 1.0, -28.0, 1.0), ('farm_m', -0.8, -26.4, 1.0),
           ('farm_w', 0.6, -24.6, 0.94), ('farm_child', 0.08, -24.6, 1.0), ('farm_m', 1.1, -22.0, 1.0), ('farm_w', -1.0, -20.2, 1.0),
 ('farm_w', 0.8, -16.4, 0.98), ('farm_m', -0.7, -14.2, 1.0), ('farm_w', 0.2, -12.0, 0.97),
           ('farm_m', 1.0, -9.6, 0.95), ('farm_w', -0.6, -7.4, 1.0)]
    for i, (cos, x, y, s) in enumerate(COL):
        ph = pr.uniform(0, 24) if cos != 'farm_child' else ph
        put(f'fam{i}', cos, RX + x, y, 0, size=s, walk=True, phase=ph)
    HOUSE_C = ((HX0 + HX1) / 2, (HY0 + HY1) / 2, 2.0)
    for i, (x, y, pose) in enumerate(((9.4, -4.4, 'pa1'), (6.6, -2.6, 'pa3'), (2.4, -4.6, 'pa1'), (-1.6, -3.4, 'tb2'))):
        put(f'sold{i}', 'spanish', x, y, 30, phase=i * 0.7, pose=pose, face_to=HOUSE_C)       # standing by, watching it burn
if TOWN:
    # the camp's people are the farm families' sprites (the same people, a year on); all turned away from the lenses or
    # in profile, never facing out at us
    put('sentry', 'spanish', TX + 0.35, TY - TW + 0.3, 180, z=TP, pose='pa1', face_to=(30.0, -20.0, TP))   # in profile at the rail, watching the wire
    pr = random.Random(1897)
    near = sorted(HUTS, key=lambda h: (h[1], h[0]))
    picks = [h for h in near if h[1] < 40 and -8 < h[0] < 66]
    pr.shuffle(picks)
    n_ = 0
    for (x, y, cos, pose) in ((-3.5, 2.6, 'farm_w', 'tb2'), (3.8, 3.0, 'farm_m', 'tb2'), (9.5, 2.4, 'farm_w', 'tb1'), (15.2, 3.1, 'farm_w', 'tb2'),
                              (22.5, 2.6, 'farm_m', 'ta3'), (29.0, 3.2, 'farm_w', 'tb2'), (34.5, 2.5, 'farm_m', 'tb2'), (41.0, 5.5, 'farm_w', 'tb1'),
                              (42.6, 9.5, 'farm_m', 'tb2'), (55.0, 3.0, 'farm_w', 'tb2'), (0.5, 2.2, 'farm_m', 'ta3')):
        put(f'strip{n_}', cos, x, y, 0, size=pr.uniform(0.94, 1.0), phase=n_ * 0.7, pose=pose, face_to=(x - 5.0, y, 0.0))
        n_ += 1
    put('girl0', 'farm_child', -4.1, 2.75, 0, pose='tb2')     # two girls beside their mothers, turned away from the wire
    put('girl1', 'farm_child', 28.4, 3.3, 0, pose='tb1')
    for (hx, hy, side) in picks[:44]:                         # a person by a door, in the alley; turned away, or in profile
        cos = pr.choice(('farm_w', 'farm_w', 'farm_m'))
        pose = pr.choice(('tb2', 'tb2', 'tb1', 'ta3'))
        x_ = hx + pr.uniform(-1.2, 1.2)
        put(f'town{n_}', cos, x_, hy - (1.6 if side else 2.25) - pr.uniform(0.35, 0.7), 0, size=pr.uniform(0.92, 1.0), phase=n_ * 0.9,
            pose=pose, face_to=(x_ + pr.choice((-5.0, 5.0)), hy, 0.0))
        n_ += 1
if TENT:
    MARTI = put('marti', 'marti_back', MX, MY, 0, pose='pa2')  # c_marti pa2: seated at the crate desk, full back view; the
                                                              # card carries the desk and the candle, so the 3D desk hides
if SURR:
    G0 = (0.0, 0.0, 1.2)
    put('garcia', 'garcia1874', 0.0, 0.0, 0, pose='tb2')          # alone in the clearing, his back to us
    for i, (x, y, pose) in enumerate(((-6.5, 4.0, 'pa2'), (-9.5, 8.5, 'pa2'), (-4.6, 10.5, 'pa1'), (-9.5, -2.0, 'pa2'),          # the left of the ring
                                      (7.0, 3.6, 'pa2'), (10.0, 8.0, 'pa2'), (5.0, 11.2, 'pa1'), (10.5, -2.5, 'pa2'),              # the right
                                      (-2.3, 10.0, 'pa2'), (2.9, 10.6, 'pa2'), (0.7, 13.2, 'ta1'), (-4.6, 13.0, 'pa1'),
                                      (5.8, 14.5, 'ta1'))):                                                                         # straight ahead
        put(f'esp{i}', 'spanish', x, y, 180, phase=i * 0.6, pose=pose, face_to=G0)
CP['install']()
print('CARD POSES', len(CP['POSE']))
if TENT and CP['has_sprite']('marti_back'):
    # c_marti carries the desk, the crate seat and the candle in a bottle: the 3D desk hides, and the 3D flame, its light
    # and its halo sit on the drawn wick (u, v of the drawing), turning with the card as the camera moves
    bpy.data.objects['desk'].hide_render = True
    HG = CP['_hook']()
    FU, FV = 0.856, 0.835
    up0 = HG['_update']

    def _candle_on_card(frame):
        up0(frame)
        c = next((c for c in HG['_state']['cards'] if c['root'] is MARTI), None)
        if c is None:
            return
        card = c['card']
        w, h = card.data.vertices[1].co.x * 2, card.data.vertices[2].co.z
        R = Matrix.Rotation(card.rotation_euler[2], 3, 'Z')
        p = card.location + R @ Vector((card.scale[0] * (FU - 0.5) * w, -0.03, FV * h))
        CFLAME.location = p
        HALO.location = p + R @ Vector((0, 0.05, 0.01))      # just behind the card: the glow rings him, his outline stays clean
        CANDLE.location = p + R @ Vector((0, 0.14, 0.03))    # the light is where the candle really is, beyond him on the desk
    HG['_update'] = _candle_on_card

# ================================================================ movement: fire, smoke, palms, birds, the candle
for f in (range(N) if MODE == 'anim' else [FRS[0]]):
    tq = TQ[f] if MODE == 'anim' else 0.0
    for ob, ph, amp in MOVERS:
        ob.rotation_euler = (amp * math.sin(tq * 1.3 + ph), amp * 0.7 * math.sin(tq * 0.9 + ph * 2), 0)
        ob.keyframe_insert('rotation_euler', frame=f)
    for root, ph, k in FLAMES:
        root.scale = (1 + 0.1 * math.sin(tq * 9 * k + ph), 1 + 0.1 * math.cos(tq * 7 * k + ph), 1 + 0.22 * math.sin(tq * 11 * k + ph * 2) + 0.1 * math.sin(tq * 23 + ph))
        root.rotation_euler[2] = 0.15 * math.sin(tq * 5 * k + ph)
        root.keyframe_insert('scale', frame=f)
        root.keyframe_insert('rotation_euler', frame=f)
for grp in ([ob for ob, *_ in MOVERS], [r for r, *_ in FLAMES]):
    for ob in grp:
        if ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'
T_SMOKE = 40.0                                                # the fire has been burning a while
for pl in PLUMES:
    pl.key(FRS, [T_SMOKE + (TQ[f] if MODE == 'anim' else 0.0) for f in FRS])
if MODE == 'anim':
    for name, drift in (('birds', (9.0, 3.0, 0.5)), ('vultures', (-6.0, 4.0, 0.0)), ('sparks', (3.0, 2.0, 5.0))):
        ob = bpy.data.objects.get(name)
        if ob:
            p0 = ob.location.copy()
            for f, u in ((0, 0.0), (N - 1, 1.0)):
                ob.location = p0 + Vector(drift) * u
                ob.keyframe_insert('location', frame=f)
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
    for k, ob in enumerate(CLOUDS):
        p0 = ob.location.copy()
        for f, u in ((0, 0.0), (N - 1, 1.0)):
            ob.location = p0 + Vector((30.0, 8.0, 0)) * u
            ob.keyframe_insert('location', frame=f)

# ================================================================ life (motion clips, SEC set): Ellis's rule, plenty of
# visible life in every 3D shot. The techniques of the Santiago set (ep2/blender/life.py): wind in the cane, grass and
# palms, embers, cloud shadows, walkers, animals, the candle's flicker, staggered turns and breathing in the crowds
if MOT_SEC:
    LF = {'__name__': 'life'}
    exec(compile(open(os.path.join(HERE, 'life.py'), encoding='utf-8').read(), os.path.join(HERE, 'life.py'), 'exec'), LF)
    LF['setup'](sc, FPS, N, empty, ico, cyl, mesh_from, ground=(trench if TOWN else flat))
    POSE = CP['POSE']
    rl = random.Random(31)
    T_END = N / FPS

    def turns(nm, a, b, flip_any=True, every=(6.0, 11.0), dur=(1.8, 3.4), t0=(0.8, 5.0)):
        """staggered drawing swaps for a standing figure: now and then a turn from drawing a to b and back"""
        r = POSE.setdefault(nm, {})
        beats, t = [], rl.uniform(*t0)
        while t < T_END - 1.0:
            d_ = rl.uniform(*dur)
            beats.append((int(t * FPS), int((t + d_) * FPS), dict(cell=b, flip=(rl.random() < 0.5) if flip_any else r.get('flip', False))))
            t += d_ + rl.uniform(*every)
        r['beats'] = beats

    def breathe(nm, amp=(0.012, 0.02), roll=(0.5, 1.1)):
        """every card lives (Ellis, Nov 28): the shoulders rise and fall and the figure sways a little about its feet"""
        r = POSE.setdefault(nm, {})
        r['breath'] = (rl.uniform(*amp), rl.uniform(3.4, 5.2), rl.uniform(0, 6.28))
        if roll:
            r['roll'] = (rl.uniform(*roll) * rl.choice((-1, 1)), rl.uniform(4.5, 7.5), rl.uniform(0, 6.28))

    MOTION_EYE = {'road': (RX + 0.6, -52.0, 1.3)}
    for c_ in range(12):                                      # every named palm crown takes the wind (the fronds' tips most)
        cr = bpy.data.objects.get(f'crown{c_}')
        if cr is not None and (cr.matrix_world.translation - Vector(MOTION_EYE.get(CAMN, EYE))).length > 25.0:   # (a crown by the lens would flick into frame)
            LF['wind'](cr, lambda q, o=cr.matrix_world.translation.copy(): min(1.0, ((q - o).length / 4.2) ** 1.4), 0.35, 7.0, 2.6, seed=1 + c_ % 3)
    if BURN:
        for nm, H_ in (('cane_e', 2.4), ('cane_n', 3.4), ('cane_w', 3.2)):
            LF['wind'](bpy.data.objects.get(nm), LF['height_w'](H_), 0.32, 4.0, 2.4, seed=4)
        for nm in ('tobacco_n', 'tobacco_sw', 'plants'):
            LF['wind'](bpy.data.objects.get(nm), LF['height_w'](1.1), 0.1, 1.8, 2.2, mid=0.45, seed=5)
        EM = emis('#f6b04a', 6.0)
        ym_ = (HY0 + HY1) / 2
        LF['embers']('ember_h', ((HX0 - 1, HX1 + 2), (ym_ - 2, ym_ + 2), (3.0, 7.0)), 70, EM, rise=(6.0, 16.0), life=(1.8, 3.6), drift=(-2.6, 1.4), size=0.12, seed=3)
        LF['embers']('ember_s', ((SX0, SX1), (SY0, SY1), (3.0, 5.5)), 30, EM, rise=(4.0, 10.0), life=(1.6, 3.0), drift=(-2.0, 1.0), size=0.1, seed=4)
        LF['cloud_shadows'](((-30, -40, 26, 16), (40, -90, 34, 22), (-90, 10, 40, 26), (60, 20, 30, 20), (-20, -130, 36, 24)), drift=(3.0, 1.2), lift=18.0)
        dm = FX['soft_mat']('dust', '#d9b48a', '#a67a58', alpha=0.34, shadows=False)
        for k, (bx, by, per, ph) in enumerate(((RX + 0.4, -42.0, 7.0, 0.4), (RX - 0.6, -26.0, 9.0, 2.6), (RX + 0.8, -12.0, 8.0, 4.4))):
            LF['dust'](FX, f'dust{k}', (bx, by, 0.15), dm, per, ph, drift=(-4.0, 2.0, 0.0), seed=60 + k)
        # three hens run across the road from the burning yard into the cane, ahead of the families; a dog trots with them
        for k, (y0, t0, sp) in enumerate(((-36.0, 0.6, 2.2), (-35.2, 1.1, 2.6), (-37.4, 1.5, 2.0))):
            hen, nk_ = LF['chicken'](f'hen{k}', ('#c9b08a', '#8a5a3a', '#e8e0cc')[k])
            LF['trot'](hen, ((RX - 5.0, y0), (RX + 5.5, y0 + 1.5)), t0, sp, hop=0.05, rate=4.0)
        dg = LF['dog']('dog', '#8a6a4a', 0.9)
        LF['trot'](dg, ((RX - 1.6, -40.0), (RX - 1.4, -26.0)), 0.0, 1.05, hop=0.04, rate=2.0)
        for i in range(4):
            breathe(f'sold{i}')
        LF['wheel']('hawk', (-40.0, 20.0, 46.0), 24.0, 16.0, 1.0, span=1.6)
        LF['wheel']('hawk2', (-10.0, 60.0, 60.0), 30.0, 21.0, 3.6, span=1.6)
    if TOWN:
        # the people along the wire: shoulders rise and fall, now and then one turns (the full back to the 3/4 back)
        for ob in list(bpy.data.objects):
            if ob.name.startswith(('strip', 'town', 'girl')) and ob.name in POSE:
                breathe(ob.name)
                if rl.random() < 0.45 and POSE[ob.name].get('cell') in ('tb2', 'tb1'):
                    turns(ob.name, POSE[ob.name]['cell'], 'tb1' if POSE[ob.name]['cell'] == 'tb2' else 'tb2')
        # the sentry glances along the wire once, then back to his watch
        GL = {'wire': (5.0, 7.5), 'high': (2.5, 4.5), 'tower': (4.0, 6.8)}.get(CAMN, (3.0, 5.0))
        POSE['sentry'] = dict(cell='pa1', flip='face', breath=(0.005, 4.2, 0.3),
                              beats=[(int(GL[0] * FPS), int(GL[1] * FPS), dict(cell='ta2', flip=False))])
        # new arrivals: a line of country people walking in along the inside of the wire, a soldier ahead and one behind
        X0 = {'wire': 4.5, 'high': 16.0, 'tower': -3.0}.get(CAMN, 8.0)
        line = [('spanish', 1.0), ('farm_m', 1.0), ('farm_w', 0.97), ('farm_child', 1.0), ('farm_w', 1.0), ('farm_m', 0.96), ('farm_w', 0.95),
                ('farm_m', 1.0), ('farm_w', 0.98), ('spanish', 1.0)]
        for i, (cos, s_) in enumerate(line):
            r_ = put(f'arrive{i}', cos, X0 + i * 1.35 + rl.uniform(-0.15, 0.15), 1.15 + rl.uniform(-0.12, 0.12), 90, size=s_, walk=True, phase=rl.uniform(0, 24))
            r_['walk_phase'] = i % 5                          # (the hook's facing v2 picks the walk kit for each one's bearing)
            POSE[r_.name] = dict(breath=(0.01, 1.1, i * 0.7))
        for k, (x, y) in enumerate(((-5.4, 1.9), (-4.6, 2.3), (-6.2, 1.6), (1.2, 1.8))):
            hen, nk_ = LF['chicken'](f'hen{k}', ('#8a7a62', '#6b5a44', '#a89a80', '#7a6a50')[k], 0.95)
            LF['peck'](hen, nk_, x, y, rl.uniform(0, 6.28), 40 + k, wander=0.5)
        dg = LF['dog']('dog', '#7a6a58', 0.85)
        LF['trot'](dg, ((-12.0, 0.75), (-2.0, 0.6), (3.0, 1.6)), 1.5, 0.9, hop=0.035, rate=2.0)
        for k, (cx, cy, cz, r_, per, ph) in enumerate(((10.0, 45.0, 42.0, 16.0, 17.0, 0.4), (-6.0, 30.0, 36.0, 12.0, 14.0, 2.5), (24.0, 60.0, 50.0, 20.0, 20.0, 4.4))):
            LF['wheel'](f'vult{k}', (cx, cy, cz), r_, per, ph, span=1.9)
        if CAMN == 'tower':                                   # two over the tower, in its frame
            LF['wheel']('vult_t0', (-14.0, 85.0, 52.0), 14.0, 15.0, 0.5, span=1.3, bank=-8.0)     # (far off: closer, they read as
            LF['wheel']('vult_t1', (-30.0, 110.0, 62.0), 16.0, 18.0, 3.0, span=1.3, bank=-8.0)   # black shards turning edge-on)
        bv = bpy.data.objects.get('vultures')
        if bv is not None:
            bv.hide_render = True
    if SURR:
        LF['wind'](bpy.data.objects.get('manigua'), LF['height_w'](1.4), 0.18, 1.6, 2.4, mid=0.4, seed=4)
        LF['wind'](bpy.data.objects.get('manigua'), LF['height_w'](1.4), 0.08, 2.1, 1.8, axis='Y', mid=0.5, seed=5)
        LF['wind'](bpy.data.objects.get('cane_s'), LF['height_w'](3.2), 0.28, 4.0, 2.2, seed=6)
        for ob in list(bpy.data.objects):                     # the scrub clumps stir (a Displace: rocking them about their
            if ob.name.startswith('scrub'):                   # origins, which sit at the world origin, made them bob like bubbles)
                LF['wind'](ob, LF['height_w'](3.0), 0.12, 3.0, 1.8, seed=7)
        # Garcia: he breathes, shifts his weight, and once turns his head toward the men on his left (the 3/4 back)
        POSE['garcia'] = dict(cell='tb2', flip=False, breath=(0.014, 4.4, 0.4), roll=(0.7, 6.2, 1.0),
                              beats=[(int(3.2 * FPS), int(5.0 * FPS), dict(cell='tb1', flip=False))])
        # the ring tightens: each soldier creeps in on Garcia in short advances (the bayonet advance pa2, drawn facing the
        # way he moves, with a step's bob) and pauses between them (standing, pa1, or square on for the men straight ahead),
        # not in step with the others; all breathe and sway
        for i in range(13):
            ob = bpy.data.objects.get(f'esp{i}')
            if ob is None:
                continue
            base = POSE.get(ob.name, {}).get('cell', 'pa2')
            ahead = base == 'ta1'                              # facing the lens, coming straight at it
            p0_ = ob.location.copy()
            d_ = (Vector((0, 0, 0)) - p0_)
            d_.z = 0
            d_.normalize()
            segs, t, adv = [], rl.uniform(0.0, 1.6), rl.random() < 0.5
            while t < T_END:
                dur = rl.uniform(1.0, 1.8) if adv else rl.uniform(1.0, 2.2)
                segs.append((t, t + dur, adv))
                t += dur
                adv = not adv
            # on an advance the men at the sides march: the hook's own walk (c_spanish ea1-4, the profile march, for their
            # bearing across the lens); the men straight ahead keep the bayonet advance (no toward walk is drawn)
            beats = [(int(a * FPS), int(b * FPS), dict(cell=None, flip=None) if not ahead else dict(cell='pa2', flip='face')) for a, b, m in segs if m]
            ob['walk_phase'] = i % 4
            POSE[ob.name] = dict(cell=base if ahead else 'pa1', flip=False if ahead else 'face', beats=beats,
                                 breath=(rl.uniform(0.012, 0.02), rl.uniform(3.4, 4.8), rl.uniform(0, 6.28)),
                                 roll=(rl.uniform(0.6, 1.2) * rl.choice((-1, 1)), rl.uniform(4.0, 6.5), rl.uniform(0, 6.28)))
            v_ = rl.uniform(0.42, 0.55)
            for f in range(0, N, 2):
                t = f / FPS
                went, moving = 0.0, False
                for a, b, m in segs:
                    if m and t > a:
                        went += (min(t, b) - a) * v_
                        moving = moving or t < b
                tq = math.floor(t * 12) / 12
                ob.location = p0_ + d_ * went + Vector((0, 0, 0.035 * abs(math.sin(math.pi * tq * 1.8)) if (moving and ahead) else 0.0))
                ob.keyframe_insert('location', frame=f)
            LF['const'](ob)
        LF['wheel']('hawk', (-20.0, 50.0, 30.0), 18.0, 15.0, 1.0, span=1.5)
        LF['wheel']('hawk2', (16.0, 70.0, 38.0), 22.0, 19.0, 3.6, span=1.5)
        LF['flyer']('bird_x', (-40.0, 30.0, 14.0), (40.0, 46.0, 18.0), 1.5, 7.5, span=0.35)
    if TENT:
        # the candle: an uneven flicker, every frame: a slow breathing, a quicker waver and now and then a gutter (a random
        # walk, smoothed), the light on the desk, the pages, the canvas and his back rising and falling with the flame
        fr_ = random.Random(9)
        wv_, gut, FL = 0.0, 0.0, []
        for f in range(N):
            t = f / FPS
            wv_ = 0.75 * wv_ + 0.25 * fr_.uniform(-1, 1)
            if fr_.random() < 0.012:
                gut = 1.0                                     # a draught: the flame ducks and recovers
            gut *= 0.86
            FL.append(1.0 + 0.09 * math.sin(t * 2.1) + 0.07 * math.sin(t * 7.7 + 1.3) + 0.16 * wv_ - 0.32 * gut)
        lights = [(CANDLE, CANDLE.data.energy, 1.0)] + [(b_, b_.data.energy, 0.8) for b_ in BOUNCE]
        hf_ = bpy.data.objects.get('hammock_fill')
        if hf_ is not None:
            lights.append((hf_, hf_.data.energy, 0.8))
        hs0 = HALO.scale.copy()
        for f in range(N):
            k = FL[f]
            for L_, e0, w_ in lights:
                L_.data.energy = e0 * (1.0 + (k - 1.0) * w_)
                L_.data.keyframe_insert('energy', frame=f)
            CFLAME.scale = (1.0 - 0.15 * (k - 1.0), 1.0, k)
            CFLAME.rotation_euler[1] = 0.12 * math.sin(f / FPS * 3.1) + 0.25 * (1.0 - k if k < 1 else 0.0)
            CFLAME.keyframe_insert('scale', frame=f)
            CFLAME.keyframe_insert('rotation_euler', index=1, frame=f)
            HALO.scale = hs0 * (0.92 + 0.08 * k)
            HALO.keyframe_insert('scale', frame=f)
        breathe('marti', (0.01, 0.014), roll=(0.3, 0.5))
        # two moths about the candle, and fireflies drifting in the dark outside the flap
        em_m = emis('#e8d6b0', 0.6)
        for k in range(2):
            mo = mesh_from(f'moth{k}', [(-0.012, 0, 0), (0.012, 0, 0), (0, 0.006, 0.01)], [(0, 1, 2)], '#d9c9a0')
            mo.data.materials.clear()
            mo.data.materials.append(em_m)
            mo.parent = CFLAME                                # (the flame is moved onto the drawn wick every frame)
            for f in LF['S']['kf']:
                t = LF['S']['tq'][f]
                a_ = t * (2.2 + 0.7 * k) + k * 2.4
                mo.location = (0.09 * math.cos(a_) + 0.03 * math.sin(t * 5.3), -0.05 + 0.07 * math.sin(a_), 0.06 + 0.05 * math.sin(t * 3.1 + k))
                mo.rotation_euler[2] = a_ + 1.57
                mo.scale = (1.0, 1.0, 1.0) if (f // 2) % 2 else (0.4, 1.0, 1.0)
                for dp in ('location', 'rotation_euler', 'scale'):
                    mo.keyframe_insert(dp, frame=f)
            LF['const'](mo)
        em_f = emis('#d8f07a', 14.0)
        for k in range(14):
            ff = ico(f'firefly{k}', (0, 0, 0), 0.06, '#d8f07a', 1)
            ff.data.materials.clear()
            ff.data.materials.append(em_f)
            T_ = Vector(rl.choice(((13.0, 48.0, 8.0), (19.0, 46.0, 10.0), (23.0, 44.0, 7.0), (12.0, 38.0, 6.0), (28.0, 40.0, 5.0))))
            C_ = Vector((0.4, -2.8, 1.4))
            q_ = C_ + (T_ - C_) * rl.uniform(0.16, 0.42) + Vector((rl.uniform(-0.8, 0.8), 0, rl.uniform(-0.6, 0.6)))
            bx_, by_, bz_ = q_
            ph_, per_ = rl.uniform(0, 6.28), rl.uniform(2.2, 4.0)
            for f in LF['S']['kf']:
                t = LF['S']['tq'][f]
                ff.location = (bx_ + 0.6 * math.sin(t * 0.4 + ph_), by_ + 0.5 * math.cos(t * 0.3 + ph_), bz_ + 0.25 * math.sin(t * 0.7 + ph_))
                on = max(0.0, math.sin(2 * math.pi * t / per_ + ph_)) ** 2
                ff.scale = (max(0.001, on),) * 3
                ff.keyframe_insert('location', frame=f)
                ff.keyframe_insert('scale', frame=f)
            LF['const'](ff)
    for i_, r_ in enumerate(PEOPLE):                          # every walker its own pace: drift, pauses, cadence, phase
        if r_.name.startswith(('fam', 'arrive')):
            LF['revary'](r_, 300 + i_, pauses=0.25)
    print('COUNTRYSIDE life pass on', AREA, flush=True)

# ================================================================ light, by area
so = bpy.data.objects['sun']
w = sc.world.node_tree
rmp = [n for n in w.nodes if n.type == 'VALTORGB'][0]
LOOKS = {  # sun direction (the way the light travels), energy, colour, angle; sky top, sky horizon; haze colour, (start, depth, amount); fill colour, fill
    'farm': ((-0.7, 0.4, -0.42), 5.2, (1.0, 0.88, 0.7), 1.5, '#7fb0cf', '#f3e6c6', '#dfe3d0', (70.0, 1700.0, 0.5), '#8fa3b8', 0.4),
    'burning': ((0.45, 0.76, -0.36), 5.0, (1.0, 0.72, 0.48), 1.5, '#8f9aa6', '#e9c79a', '#d9c2a0', (50.0, 1300.0, 0.6), '#857f88', 0.3),
    'town': ((-0.55, 0.62, -0.5), 2.9, (1.0, 0.93, 0.82), 9.0, '#5c6467', '#a4a69e', '#9c9e96', (55.0, 700.0, 0.6), '#7e8688', 0.36),
    'tent': ((0.2, 0.5, -0.8), 0.08, (0.5, 0.65, 1.0), 20.0, '#0b1733', '#2b4a78', '#0b101a', (200.0, 6000.0, 0.0), '#22304a', 0.14),
    'surround': ((0.38, -0.9, -0.13), 3.4, (1.0, 0.58, 0.32), 2.0, '#3f4a72', '#f0a466', '#c98f72', (40.0, 900.0, 0.6), '#5f5a7a', 0.36),   # low sun ahead
}
SD, SE, SCOL, SANG, SKY0, SKY1, HAZEC, HAZE, FILLC, FILL = LOOKS[AREA]
so.rotation_euler = Vector(SD).normalized().to_track_quat('-Z', 'Y').to_euler()
so.data.energy, so.data.color, so.data.angle = SE, SCOL, math.radians(SANG)
so.data.shadow_cascade_max_distance = 190
LK = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
RULES = {MOGOTE: (0.3, 0.014, None, 1.0), '#6b4a30': (0.2, 1.6, None, 1.0), EARTH: (0.22, 0.5, None, 1.0), EARTH_LT: (0.16, 0.6, None, 1.0), EARTH_DK: (0.16, 0.6, None, 1.0), ROADC: (0.2, 0.45, None, 1.0), RUT: (0.14, 0.8, None, 1.0),
         PASTURE: (0.2, 0.06, None, 1.0), '#857c6a': (0.24, 0.3, None, 1.0), '#8a7a62': (0.2, 0.4, None, 1.0), '#4a4a34': (0.25, 0.3, None, 1.0),
         HILL_NEAR: (0.2, 0.012, None, 1.0), HILL_FAR: (0.12, 0.005, None, 1.0), BOARD: (0.1, 1.2, None, 1.0), BOARD_DK: (0.1, 1.2, None, 1.0),
         PALM_TRUNK: (0.1, 1.0, 0.55, 0.86), STONE: (0.16, 2.2, 0.27, 0.8), CANE_DK: (0.12, 0.2, None, 1.0), CANE: (0.14, 0.15, None, 1.0),
         '#e4dcc8': (0.1, 0.4, None, 1.0), '#dcd3bd': (0.1, 0.4, None, 1.0), '#5e4a36': (0.2, 1.4, None, 1.0), '#7a6a48': (0.14, 2.5, 0.13, 0.8)}
for c_ in THATCH + THATCH_OLD + ['#8a7a58', '#76694c', '#978763', '#665b44', '#82765a', '#6e634a', '#8f8264', '#5c5240', '#b3a67f', '#9c8f6a', '#c2b48a', '#8a7d5c', '#a38a5a', '#8f774c', '#b39a66', '#7a6442', '#9a8558', '#866f48', '#a8915f', '#6f5c3e']:
    RULES[c_] = (0.12, 2.4, 0.1, 0.84)
for c_ in LIME:
    RULES.setdefault(c_, (0.12, 0.5, None, 1.0))
for c_ in ('#8f8672', '#7a7262', '#9c9480', '#6a6356', '#85796a', '#958c7a', '#a39a86'):
    RULES[c_] = (0.16, 1.1, None, 1.0)
LK['finish'](sc, fill_strength=FILL, shadow_fill=FILLC, haze=HAZE, default=(0.1, 0.9, None, 1.0), rules=RULES)
rmp.color_ramp.elements[0].color = lin(SKY0)
rmp.color_ramp.elements[1].color = lin(SKY1)
rmp.color_ramp.elements[1].position = 0.62 if not TENT else 0.9
mixc = [n for n in sc.node_tree.nodes if n.type == 'MIX_RGB'][0]
mixc.inputs[2].default_value = lin(HAZEC)
ee = sc.eevee
ee.use_bloom, ee.bloom_threshold, ee.bloom_radius = True, 1.0, 6.0
ee.bloom_intensity = {'farm': 0.03, 'burning': 0.09, 'town': 0.03, 'tent': 0.12, 'surround': 0.05}[AREA]
ee.use_soft_shadows = AREA in ('town', 'tent')
ee.taa_render_samples = 24
if TENT:
    ee.gtao_distance, ee.gtao_factor = 0.6, 1.2
    ee.light_threshold = 0.002

# ================================================================ camera
cam, tgt = sc.camera, bpy.data.objects['target']
for ob in (cam, tgt):
    ob.animation_data_clear()
cam.data.clip_start, cam.data.clip_end = 0.25, 6000
if isinstance(CSPEC[0][0], tuple):
    (p0, l0), (p1, l1), lens, FOC, FST = CSPEC
    hold = int(HOLDS.get(CAMN, 0.0) * FPS)
    for f, p, l in ((0, p0, l0),) + (((hold, p0, l0),) if hold else ()) + ((N - 1, p1, l1),):
        cam.location = p; cam.keyframe_insert('location', frame=f)
        tgt.location = l; tgt.keyframe_insert('location', frame=f)
    for ob in (cam, tgt):
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
else:
    p0, l0, lens, FOC, FST = CSPEC
    cam.location, tgt.location = p0, l0
cam.data.lens = lens
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = (Vector(FOC) - Vector(p0)).length
cam.data.dof.aperture_fstop = FST
ee.bokeh_max_size = 40

# ---- the motion clips' gentle moves (SEC set): (from position, look-at), (to position, look-at), lens from, lens to
MOTION_CAMS = {
    'ring': (((2.4, -10.5, 1.2), (1.6, 10.0, 2.6)), ((2.1, -8.7, 1.22), (1.4, 10.0, 2.6)), 32, 33),           # the ring tightening
    'close': (((0.05, -0.2, 1.08), (-0.51, 1.09, 1.02)), ((0.0, -0.08, 1.075), (-0.53, 1.09, 1.02)), 45, 47),
    'desk': (((0.4, -2.8, 1.4), (-0.4, 1.0, 1.0)), ((0.46, -2.4, 1.37), (-0.3, 1.0, 1.02)), 26, 26.5),   # (keeps the night past the flap in)
    'road': (((RX + 0.6, -53.5, 1.3), (8.0, 1.5, 4.5)), ((RX + 0.6, -50.5, 1.32), (8.0, 4.0, 4.6)), 42, 42),   # following the families
    'far': (((-60.0, -99.0, 1.6), (0.0, 5.0, 9.5)), ((-57.4, -99.6, 1.65), (2.2, 5.0, 9.5)), 50, 50),
    'wire': (((0.6, -7.0, 1.5), (-7.6, 20.0, 3.4)), ((-1.6, -7.3, 1.5), (-9.6, 20.0, 3.4)), 28, 28),
    'high': (((30.0, -9.0, 10.5), (-6.0, 22.0, 3.0)), ((28.0, -10.2, 10.2), (-7.0, 21.0, 3.0)), 26, 26.5),
    'tower': (((-7.3, -8.6, 1.45), (-12.0, 3.6, 6.7)), ((-7.7, -7.7, 1.5), (-12.0, 3.6, 6.9)), 37, 38),        # (the flag in frame)
}
if MOT_SEC and CAMN in MOTION_CAMS:
    (mp0, ml0), (mp1, ml1), mz0, mz1 = MOTION_CAMS[CAMN]
    LF['drift_cam'](cam, tgt, mp0, ml0, mp1, ml1, mz0, mz1, n=N)
    cam.data.dof.focus_distance = (Vector(FOC) - (Vector(mp0) + Vector(mp1)) / 2).length

# ---- the candle move: black, the flame catches, the light grows and steadies, the camera eases in
ct = sc.node_tree
if TENT:
    comp = [n for n in ct.nodes if n.type == 'COMPOSITE'][0]
    src = comp.inputs['Image'].links[0].from_socket
    fade = ct.nodes.new('CompositorNodeMixRGB')
    fade.blend_type = 'MULTIPLY'
    fade.inputs[0].default_value = 1.0
    fade.inputs[2].default_value = (1, 1, 1, 1)
    ct.links.new(src, fade.inputs[1])
    ct.links.new(fade.outputs['Image'], comp.inputs['Image'])
    if CAMN == 'candle':
        E0 = CANDLE.data.energy
        B0 = {b_.name: b_.data.energy for b_ in BOUNCE}
        cr = random.Random(5)
        for f in range(N):
            t = f / FPS
            if t < 0.6:
                k, g = 0.0, 0.0                                # black
            elif t < 1.0:
                k, g = 0.05 + 0.1 * (t - 0.6) / 0.4, min(1.0, (t - 0.6) / 0.25)        # the match: a point of flame, the dark still close round it
            else:
                u = min(1.0, (t - 1.0) / 1.4)
                k, g = 0.15 + 0.85 * (u * u * (3 - 2 * u)), 1.0                            # the wick takes: the tent fills with light
            if f % 3 == 0:
                fl_ = 1.0 + (0.07 * cr.uniform(-1, 1) if t > 1.0 else 0.25 * cr.uniform(-1, 1))
            CANDLE.data.energy = E0 * k * fl_
            CANDLE.data.keyframe_insert('energy', frame=f)
            CFLAME.scale = (g, g, g * (0.9 + 0.2 * (fl_ - 1.0) * 4)) if g > 0 else (0.001, 0.001, 0.001)
            CFLAME.keyframe_insert('scale', frame=f)
            hs = 0.34 * max(0.001, g * (0.35 + 0.65 * k))
            HALO.scale = (hs, hs, hs)
            HALO.keyframe_insert('scale', frame=f)
            for b_ in BOUNCE:
                b_.data.energy = B0[b_.name] * k * fl_
                b_.data.keyframe_insert('energy', frame=f)
            v = g
            fade.inputs[2].default_value = (v, v, v, 1)
            fade.inputs[2].keyframe_insert('default_value', frame=f)
            so.data.energy = SE * g
            so.data.keyframe_insert('energy', frame=f)

W_, H_ = (int(v) for v in os.environ.get('PX', '1920x1080').split('x'))
sc.render.resolution_x, sc.render.resolution_y = W_, H_
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
import time
print('COUNTRYSIDE', AREA, CAMN, MODE, 'frames', len(FRS), 'objects', len(bpy.data.objects), 'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render), flush=True)
for f in FRS:
    path = os.path.join(OUT, CAMN, f'{f:04d}.png') if MODE == 'anim' else os.path.join(OUT, f'countryside_{AREA}_{CAMN}.png')
    if MODE == 'anim' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(f)
    if os.environ.get('DIAG'):                                # name what covers a point of the frame: DIAG=u,v (0..1 from bottom left)
        from bpy_extras.object_utils import world_to_camera_view
        du, dv = (float(v_) for v_ in os.environ['DIAG'].split(','))
        dg = bpy.context.evaluated_depsgraph_get()
        for ob in sc.objects:
            if ob.type != 'MESH' or ob.hide_render:
                continue
            oe = ob.evaluated_get(dg)
            pts = [world_to_camera_view(sc, cam, oe.matrix_world @ v.co) for v in oe.data.vertices[:4000]]
            pts = [q for q in pts if q.z > 0]
            if pts and min(q.x for q in pts) < du < max(q.x for q in pts) and min(q.y for q in pts) < dv < max(q.y for q in pts):
                print('DIAG', ob.name, round(min(q.z for q in pts), 1), flush=True)
    sc.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', AREA, CAMN, f, round(time.time() - t0, 1), 's', flush=True)
