# Ep 2, chapter 7 ("A Splendid Little War"): the coast and the hills of the Santiago campaign, June and July 1898. Four
# small sets in one file, one built per run (the ZONE is taken from the camera):
#   coast  the ridge above the landing beach at Daiquiri, 22 June: Cuban soldiers on the crest watching the American boats
#          come in to an empty beach, the transports and warships offshore (shot 7.3, plate S7)
#   road   the jungle road inland: dismounted cavalry walking on a hot road (shot 7.4)
#   hills  the climb up Kettle Hill, 1 July, seen from behind and below, Rough Riders and 9th/10th Cavalry troopers
#          mixed, the San Juan blockhouse on the heights beyond, the observation balloon up (shot 7.5, plate S8); and the top
#   ward   a fever ward: rows of cots in a hospital tent in the rain, an orderly with a bucket (shot 7.8, plate S9)
# Built in the method of santiago.py: the shared people kit, ep1/blender/look.py and fx.py, card people (cards_hook.py)
# helped by ep2/blender/card_extras.py (walk phases so a column is not in lock step, and the drawn poses).
#
#   CARDS=1 CAM=<cam> blender -b --python render/utf8.py --python render/cards_hook.py --python ep2/blender/hills.py -- <out_dir> [scale%] [mode]
#   mode: still (default)  one frame from $CAM -> <out_dir>/hills_<cam>_<look>.png
#         charge           the climb from behind, 8 s at 24 fps (192 frames) -> <out_dir>/charge/0000.png ... (CAM ignored)
#         march            the road, the column crossing, 4 s (96 frames) -> <out_dir>/march/0000.png ... (CAM ignored)
#   environment:
#     CAM     coast: ridge | beach    road: road | trail    hills: climb | crest    ward: ward | cots
#     LOOK    the zone's own light by default: coast morning (hard sun, clear), road noon (hard high sun, dappled),
#             hills noon (early afternoon, hot haze), ward rain (overcast, rain); any of these names forces it
#     FRAME   the frame a still is taken at (default 0); FRAMES=a,b,c or STEP=n thin a move; FORCE=1 re-renders
#
# Layout (metres, +z up; each zone has its own ground):
#   coast  the sea is +y; the shore runs along x and swings out to sea at both ends (shore_y). The beach is 25 m deep,
#          then scrub climbs to a ridge crest about 105 m inland and 40 m up. Daiquiri's mining-company town sits in a
#          valley mouth at x = -190 with the high iron ore pier running out from it; coastal mountains rise west (-x).
#          The 'ridge' camera stands behind the Cubans on the crest at x = 50 looking west-north-west down at the pier and
#          the fleet; 'beach' stands on the empty sand looking east up at the crest.
#   road   the road runs along x through scrub and woods, flat for |x| < 70, then climbing east (+x). A clearing opens
#          on its far side (+y) for 'road' (side-on, the column crossing left to right); 'trail' looks east along it
#          from behind the column.
#   hills  Kettle Hill's top is at (0, 125), 30 m up, the slope facing the camera (south, -y). San Juan Heights run
#          north-west, crest about 55 m, the blockhouse at (-230, 380); the pond lies between. 'climb' is low behind
#          the line on the slope; 'crest' stands on the top by the kettle looking across at the blockhouse.
#   ward   a long ward tent along +y, 6.4 m wide, 22 m long, its sides rolled up; seven cots a side, the duckboard aisle
#          down the middle, the poles in it. 'ward' looks down the aisle (plate S9); 'cots' is low along the right row.
# Reference plates: tests/ep2_preview/flow_in/plate_S7_landing_beach.png (coast), plate_S8_hills_kettle_san_juan.png
# (hills), plate_S9_fever_ward.png (ward); people from tests/lookdev/assets/sprites/c_* (Flow sheets of Nov 27).
#
# Sources and assumptions (an illustrative staging; invented details are marked *):
#   - Daiquiri: the U.S. V Corps landed there on 22 June 1898, unopposed; Cuban troops had moved in behind the beaches and
#     the Spanish garrison had withdrawn. The place was the Spanish-American Iron Company's ore port: a high iron loading
#     pier and a small wooden one, shops and sheds, an ore railway. Ships' boats in strings, towed by steam launches,
#     carried the men in. The coast west toward Santiago is mountainous and the shore scrub is dry (cactus, agave).
#     * The pier's length and height, the sheds, the ore cars, the smoke of buildings burning in the town (accounts say
#     the garrison fired some company buildings as it left) and the number and places of ships and boats are illustrative.
#     * The Cubans' places on the crest, their number and the flag are invented for the shot; the script's "ridge above
#     an empty beach".
#   - The cavalry division fought dismounted: there was no room for the horses on the transports (officers' horses
#     excepted; Roosevelt had his). * Roosevelt walking beside the column on the road is invented. The road's woods,
#     clearing, palms and far hills are generic eastern-Cuba scrub and royal palms.
#   - Kettle Hill (named for a large iron sugar kettle on its top) was carried on 1 July by the 1st Volunteer Cavalry
#     (Rough Riders) with the 9th and 10th Cavalry mixed in among them, on foot, through tall grass and wire fences;
#     Roosevelt wrote that the 9th was right in front of him. San Juan Heights to the west carried a blockhouse with a
#     tiled roof and trenches; a pond lay in the hollow between. The Signal Corps balloon was up over the river ford.
#     * Distances are compressed (the blockhouse is about 400 m from the kettle here); the balloon is a round silk gas
#     balloon on a tether, placed in the trees left of Kettle Hill so it reads in the frame; the white shell bursts over
#     the heights stand for the American artillery firing from El Pozo; the flag on the crest, the ranch shed by the
#     kettle and the fence lines are illustrative.
#   - Disease killed more Americans than battle. The ward follows plate S9: a hospital tent with its walls rolled up in
#     the rain, cots in two rows, duckboards, buckets and basins, bottles on crates. * The mosquito bars tied up over the
#     cots are dressing (no one yet knew mosquitoes carried yellow fever); the sick men are blanket shapes, not cards.
#     The orderly is c_orderly (blue shirt, white apron, Red Cross brassard): pa1 with a basin walking the aisle in 'ward',
#     pa2 bending to offer a cup in 'cots' (drawn offering to image-left, so mirrored toward his patient). The 'cots' shot
#     uses the drawn prop cards in c_cots: two cots seen from their feet with a sleeping man (da2; the far one mirrored, so
#     it is the same man twice) and a stool with basin and bottles (da3); 'ward' keeps 3D cots with blanket shapes (seen
#     side-on down the aisle, where the foot-on drawing does not fit) and two da3 stools.
#   - Light: the sun is put behind the camera's left shoulder in every shot (flat cards want the key from the camera's
#     side), so no compass direction is fixed between shots.
#   - Uniforms come from the sprite sheets: Rough Riders in dark blue flannel shirts, brown trousers, leggings, slouch
#     hats, Krag carbines; 10th Cavalry troopers in blue shirts, light blue trousers, campaign hats, yellow kerchiefs;
#     Roosevelt in khaki with a blue polka-dot kerchief; the mambises in off-white cotton and straw hats. The kit's
#     costumes here only give the placeholders and the 3D stand-ins the same colours.
import bpy, bmesh, math, os, sys, random, time
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else '/tmp/hills')
SCALE = int(argv[1]) if len(argv) > 1 else 100
MODE = argv[2] if len(argv) > 2 else 'still'
# SEC=<seconds> renders $CAM as a motion clip for the cut (mode 'motion'): 24 fps, a gentle camera move (MOTION below) and
# the life pass (wind, rain, cloud shadows, walkers, birds, flies, the boats running in), frames to <out_dir>/<cam>/0000.png
MOT_SEC = float(os.environ.get('SEC', '0') or 0)
if MOT_SEC:
    MODE = 'motion'
CAMN = {'charge': 'climb', 'march': 'road'}.get(MODE, os.environ.get('CAM', 'ridge'))
# DBG=nofix,noshallow,nowash,nossr,noao,nocontact: switches for the shoreline-flicker tests (Nov 28)
DBG = set(filter(None, os.environ.get('DBG', '').split(',')))
WFIX = 'nofix' not in DBG
ZONES = {'ridge': 'coast', 'beach': 'coast', 'road': 'road', 'trail': 'road', 'climb': 'hills', 'crest': 'hills', 'ward': 'ward', 'cots': 'ward'}
ZONE = ZONES[CAMN]
LOOK_ = os.environ.get('LOOK', {'coast': 'morning', 'road': 'noon', 'hills': 'noon', 'ward': 'rain'}[ZONE])
EP1 = os.path.join(HERE, '..', '..', 'ep1', 'blender')
KIT = os.path.join(HERE, '..', '..', 'tests', 'blender_church')
print('HILLS zone', ZONE, 'cam', CAMN, 'look', LOOK_, 'mode', MODE, flush=True)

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
person, stand, bake = PG['person'], PG['stand'], PG['bake']
P = PG
sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target', 'Human Armature', 'Human_Mesh'}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
FPS = 24
sc.render.fps = FPS
N = {'charge': 8 * FPS, 'march': 4 * FPS, 'motion': int(round(MOT_SEC * FPS))}.get(MODE, 1)
FRAME = int(os.environ.get('FRAME', '0'))
sc.frame_start, sc.frame_end = 0, max(N - 1, FRAME)
NK = max(N, FRAME + 1)
TQ = [math.floor(f / FPS * 12) / 12 for f in range(NK)]      # animation time, stepped at 12 fps
rr = random.Random(1898)


def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def smoother(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def gauss2(x, y, cx, cy, sx, sy):
    return math.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)


class Soup:
    """many small pieces in one mesh: quads, boxes and thin tubes"""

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
    """many low-poly lumps in one mesh (bushes, canopies, stones, blanket shapes)"""

    def __init__(s):
        s.bm = bmesh.new()
        s.n = 0

    def add(s, loc, r, sq=(1, 1, 1), seed=0, yaw=0.0, sub=1, jit=0.15):
        rq = random.Random(seed)
        ca, sa = math.cos(yaw), math.sin(yaw)
        for v in bmesh.ops.create_icosphere(s.bm, subdivisions=sub, radius=r)['verts']:
            x, y, z = (v.co[i] * sq[i] * (1 + rq.uniform(-jit, jit)) for i in range(3))
            v.co = Vector((loc[0] + x * ca - y * sa, loc[1] + x * sa + y * ca, loc[2] + z))
        s.n += 1

    def build(s, name, col):
        return CG['obj_from_bm'](name, s.bm, col) if s.n else s.bm.free()


def _axis(steps):
    out, x = [0.0], 0.0
    for lim, st in steps:
        while x < lim - 1e-6:
            x += st
            out.append(x)
    return out


def sym(steps):
    p = _axis(steps)
    return [-v for v in p[:0:-1]] + p


def ground_nu(name, xs, ys, hfun, col, seed=5, jit=0.28):
    rq = random.Random(seed)
    nx, ny = len(xs) - 1, len(ys) - 1
    verts, faces = [], []
    for j, y0 in enumerate(ys):
        for i, x0 in enumerate(xs):
            x = x0 + (rq.uniform(-jit, jit) * min(xs[i + 1] - x0, x0 - xs[i - 1]) if 0 < i < nx else 0.0)
            y = y0 + (rq.uniform(-jit, jit) * min(ys[j + 1] - y0, y0 - ys[j - 1]) if 0 < j < ny else 0.0)
            verts.append((x, y, hfun(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            if (i + j) % 2:
                faces += [(a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)]
            else:
                faces += [(a, a + 1, a + nx + 1), (a + 1, a + nx + 2, a + nx + 1)]
    return mesh_from(name, verts, faces, col)


def Hgt(x, y):                                                # replaced by each zone
    return 0.0


# ================================================================ shared dressing: palms, trees, scrub, grass, agave, cactus
PALM_TRUNK, PALM_SHAFT, FROND = '#b9b2a2', '#7f9a55', ['#4f6d37', '#5f7c3e']
TREE = ['#55683a', '#62733f', '#70803f']
SCRUB = ['#6a7340', '#7a7f47', '#5d673a']
ptr, psh, pf = Soup(), Soup(), (Soup(), Soup())
FOL = [Lumps(), Lumps(), Lumps()]                             # tree canopies
BUSH = [Lumps(), Lumps(), Lumps()]                            # low scrub
TRUNKS = Soup()
TWIGS = Soup()                                                # dry bare shrubs (plate S7's dark twiggy bushes)
AGAVE = Soup()
CACTUS = Soup()
TALL = (Soup(), Soup())                                       # tall grass blades
TUFT = (Soup(), Soup())
PALM_TOPS = []


def royal_palm(x, y, h, seed, L=4.3, n=13, lean=None, z0=None):
    rp = random.Random(seed)
    z0 = (Hgt(x, y) if z0 is None else z0) - 0.2
    prof = [(0.0, 0.34), (0.12, 0.3), (0.45, 0.33), (0.75, 0.26), (1.0, 0.2)]
    lx, ly = (rp.uniform(-0.01, 0.01), 0.0) if lean is None else lean
    for (s0, r0), (s1, r1) in zip(prof, prof[1:]):
        a = len(ptr.v)
        for s, r in ((s0, r0), (s1, r1)):
            for k in range(7):
                ptr.v.append((x + lx * h * s + r * math.cos(6.283 * k / 7), y + ly * h * s + r * math.sin(6.283 * k / 7), z0 + h * s))
        ptr.f += [(a + k, a + (k + 1) % 7, a + 7 + (k + 1) % 7, a + 7 + k) for k in range(7)]
    top = Vector((x + lx * h, y + ly * h, z0 + h))
    psh.tube(top, top + Vector((0, 0, 1.7)), 0.2, n=7)
    top = top + Vector((0, 0, 1.6))
    PALM_TOPS.append((top.copy(), L))                         # (the wind's pivots)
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


def tree(x, y, r, th, seed, flat=1.0):
    """a broadleaf tree: a trunk and a crown of four or five lumps (flat < 1 spreads it like an acacia)"""
    rq = random.Random(seed)
    z = Hgt(x, y)
    TRUNKS.tube((x, y, z - 0.3), (x + rq.uniform(-0.5, 0.5), y + rq.uniform(-0.5, 0.5), z + th + r * 0.3), 0.12 + r * 0.05, n=5, r1=0.08 + r * 0.03)
    for j in range(5):
        a_ = 1.257 * j + rq.uniform(-0.4, 0.4)
        d = r * (0.0 if j == 0 else 0.8)
        FOL[(seed + j) % 3].add((x + d * math.cos(a_), y + d * math.sin(a_), z + th + r * (0.55 if j else 0.95) * flat), r * rq.uniform(0.6, 0.85),
                                (1.3, 1.25, 0.75 * flat), seed * 7 + j, jit=0.22)


def bush(x, y, r, seed, sq=(1.2, 1.1, 0.75)):
    rq = random.Random(seed)
    for j in range(rq.randint(1, 3)):
        BUSH[(seed + j) % 3].add((x + rq.uniform(-1, 1) * r, y + rq.uniform(-1, 1) * r, Hgt(x, y) + r * 0.4), r * rq.uniform(0.6, 1.0), sq, seed * 5 + j, sub=2, jit=0.2)


def twig(x, y, h, seed):
    rq = random.Random(seed)
    z = Hgt(x, y)
    for k in range(rq.randint(5, 9)):
        a, lean = rq.uniform(0, 6.283), rq.uniform(0.2, 0.8)
        p0 = Vector((x, y, z))
        p1 = p0 + Vector((math.cos(a) * lean * h * 0.5, math.sin(a) * lean * h * 0.5, h * rq.uniform(0.5, 0.75)))
        TWIGS.tube(p0, p1, 0.025 * h, n=3, r1=0.014 * h)
        for b in range(2):
            a2 = a + rq.uniform(-0.9, 0.9)
            p2 = p1 + Vector((math.cos(a2) * h * 0.3, math.sin(a2) * h * 0.3, h * rq.uniform(0.15, 0.35)))
            TWIGS.tube(p1, p2, 0.012 * h, n=3, r1=0.005 * h)


def agave(x, y, sz, seed):
    ra = random.Random(seed)
    z = Hgt(x, y)
    for j in range(11):
        a_ = 6.283 * j / 11 + ra.uniform(-0.2, 0.2)
        up = ra.uniform(0.35, 1.25)
        L_, w_ = sz * ra.uniform(0.7, 1.0), sz * 0.11
        ca, sa = math.cos(a_), math.sin(a_)
        mid = (x + ca * L_ * 0.5 * math.cos(up), y + sa * L_ * 0.5 * math.cos(up), z + L_ * 0.5 * math.sin(up) + 0.04)
        tip = (x + ca * L_ * math.cos(up * 0.8), y + sa * L_ * math.cos(up * 0.8), z + L_ * math.sin(up * 0.8))
        AGAVE.face([(x - sa * w_, y + ca * w_, z), (x + sa * w_, y - ca * w_, z), (mid[0] + sa * w_, mid[1] - ca * w_, mid[2]), (mid[0] - sa * w_, mid[1] + ca * w_, mid[2])])
        AGAVE.face([(mid[0] - sa * w_, mid[1] + ca * w_, mid[2]), (mid[0] + sa * w_, mid[1] - ca * w_, mid[2]), tip])


def cactus(x, y, h, seed):
    """a columnar cactus (the dry south coast's tall organ-pipe kind): a stem and two to four upturned arms"""
    rq = random.Random(seed)
    z = Hgt(x, y) - 0.1
    r = 0.11 * h / 3
    CACTUS.tube((x, y, z), (x, y, z + h), r, n=7, r1=r * 0.85)
    for k in range(rq.randint(1, 4)):
        a = rq.uniform(0, 6.283)
        zb = z + h * rq.uniform(0.25, 0.55)
        out = Vector((math.cos(a), math.sin(a), 0)) * rq.uniform(0.35, 0.6) * h / 3
        p0 = Vector((x, y, zb))
        p1 = p0 + out + Vector((0, 0, 0.12))
        CACTUS.tube(p0, p1, r * 0.75, n=6)
        CACTUS.tube(p1 - Vector((0, 0, 0.1)), p1 + Vector((0, 0, h * rq.uniform(0.3, 0.5))), r * 0.75, n=6, r1=r * 0.6)


def grass(x, y, sz, seed, blades=16, spread=0.16):
    rg = random.Random(seed)
    z = Hgt(x, y)
    for b in range(blades):
        a_, lean = rg.uniform(0, 6.283), rg.uniform(0.05, 0.45)
        bx, by = x + rg.gauss(0, spread) * sz, y + rg.gauss(0, spread) * sz
        h_, w_ = sz * rg.uniform(0.55, 1.0), 0.022 * sz + 0.008
        TALL[b % 2].face([(bx - w_, by, z), (bx + w_, by, z), (bx + math.cos(a_) * lean * h_, by + math.sin(a_) * lean * h_, z + h_)])


def tufts(x, y, seed):
    rg = random.Random(seed)
    z = Hgt(x, y)
    for b in range(4):
        a, h, w = rg.uniform(0, 6.28), rg.uniform(0.12, 0.34), rg.uniform(0.02, 0.04)
        bx, by = x + rg.uniform(-0.12, 0.12), y + rg.uniform(-0.12, 0.12)
        TUFT[b % 2].face([(bx - w * math.cos(a), by - w * math.sin(a), z), (bx + w * math.cos(a), by + w * math.sin(a), z),
                          (bx + rg.uniform(-0.15, 0.15), by + rg.uniform(-0.15, 0.15), z + h)])


def patches(n, area, cols, seed, rmin=3, rmax=12, keep=lambda x, y: True, lift=0.05):
    """flat irregular patches draped on the ground (fans, so they follow a slope)"""
    rq = random.Random(seed)
    S = [Soup() for _ in cols]
    for k in range(n):
        x, y = rq.uniform(area[0], area[1]), rq.uniform(area[2], area[3])
        if not keep(x, y):
            continue
        r, a0, m = rq.uniform(rmin, rmax), rq.uniform(0, 6.28), rq.randint(5, 7)
        pts = [(x + r * rq.uniform(0.6, 1.0) * math.cos(a0 + 6.283 * i / m), y + r * rq.uniform(0.6, 1.0) * math.sin(a0 + 6.283 * i / m)) for i in range(m)]
        c = (x, y, Hgt(x, y) + lift + 0.02)
        T = S[k % len(cols)]
        for i in range(m):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % m]
            T.face([c, (ax, ay, Hgt(ax, ay) + lift), (bx, by, Hgt(bx, by) + lift)])
    for T, c in zip(S, cols):
        T.build(f'patch_{c[1:]}', c)


def build_dressing():
    ptr.build('palm_trunks', PALM_TRUNK)
    psh.build('palm_shafts', PALM_SHAFT)
    for c in range(2):
        pf[c].build(f'palm_fronds{c}', FROND[c])
    for c in range(3):
        FOL[c].build(f'canopy{c}', TREE[c])
        BUSH[c].build(f'scrub{c}', SCRUB[c])
    TRUNKS.build('trunks', '#6f5d4b')
    TWIGS.build('twigs', '#4a3c30')
    AGAVE.build('agaves', '#7f9c84')
    CACTUS.build('cactus', '#5f7f4a')
    TALL[0].build('tallgrass_lt', '#d9c57f')
    TALL[1].build('tallgrass_dk', '#b3a05c')
    TUFT[0].build('tufts_lt', '#d6c27c')
    TUFT[1].build('tufts_dk', '#a39a58')


# ================================================================ flags (images made in code)
def _img(name, w, h, fn):
    img = bpy.data.images.new(name, w, h, alpha=False)
    px = [0.0] * (w * h * 4)
    for j in range(h):
        v = (j + 0.5) / h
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


def flag(name, img, L, H, loc, rot_z=0.0, wave=0.045, phase=0.0):
    """a flag on a subdivided plane (hoist at local x = 0, its top at the origin, flying toward +x), waving at 12 fps"""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=12, size=1)
    fl = bpy.context.active_object
    fl.name = name
    for v in fl.data.vertices:
        x, y = v.co.x + 0.5, v.co.y + 0.5
        v.co = Vector((x * L, (y - 1.0) * H, 0.0))
    fm = bpy.data.materials.new('flag_' + name)
    fm.use_nodes = True
    nt = fm.node_tree
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    b = nt.nodes['Principled BSDF']
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 1.0
    b.inputs['Specular IOR Level'].default_value = 0.0
    nt.links.new(tex.outputs['Color'], b.inputs['Emission Color'])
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


def _in_star(x, y, cx, cy, r):
    dx, dy = x - cx, y - cy
    pts = [(r * (1.0 if k % 2 == 0 else 0.382) * math.sin(math.pi * k / 5), r * (1.0 if k % 2 == 0 else 0.382) * math.cos(math.pi * k / 5)) for k in range(10)]
    inside = False
    for k in range(10):
        (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % 10]
        if (y0 > dy) != (y1 > dy) and dx < x0 + (dy - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


C_BLUE, C_WHITE, C_RED = _rgb('#27408a'), _rgb('#efe9da'), _rgb('#b5342c')


def cuba_px(u, v):
    x, y = u * 2.0, v
    if x < 0.866 * (1 - abs(2 * y - 1)):
        return C_WHITE if _in_star(x, y, 0.289, 0.5, 0.19) else C_RED
    return C_BLUE if int(v * 5) % 2 == 0 else C_WHITE


# ================================================================ people
P['WALKERS'] = []
BLUE_SHIRT, KERSEY, LEGGING, DRAB, STRAW = '#27324b', '#8ea2b9', '#b79f6f', '#8a7a5f', '#d2bd88'
K = PG['K']


def hat(col, brim=1.55, crown=None):
    return [('crown', 'Head', crown or P['boater'], col), ('brim', 'Head', lambda: P['boater_brim'](brim), col)]


def campaign_crown():
    return P['capped']([P['R0'], P['scaled'](P['R0'], 0.92, P['C0'], 0.34), P['scaled'](P['R0'], 0.6, P['C0'], 0.5)])


def machete():
    hx, hy = P['HIPS'].x, P['HIPS'].y
    return P['tube']((hx - 0.1, hy + 0.74, P['ZW'] - 0.1), (hx - 0.75, hy + 0.84, P['ZW'] - 2.2), [(0, 0.05), (0.12, 0.09), (1.0, 0.06)], n=4, caps=True)


LEGS_ = [('legL', 'LeftLeg', lambda: P['legging']('Left'), LEGGING), ('legR', 'RightLeg', lambda: P['legging']('Right'), LEGGING)]
US_PARTS = LEGS_ + [('belt', 'Hips', lambda: P['band'](P['ZW'] - 0.05, 0.2), '#5b6672')] + hat(DRAB, 1.5, campaign_crown)
C = P['COSTUMES']
C['us_infantry98'] = dict(coat=BLUE_SHIRT, skin='#d6ae8a', hair=DRAB, legs=KERSEY, shoes='#3a2f26', parts=US_PARTS + [('roll', 'Spine2', P['sash'], '#8d8f8b')])
C['rider'] = dict(coat='#2a3550', skin='#d6ae8a', hair='#7d6c54', legs='#7a5e3e', shoes='#3a2f26',          # Rough Rider: blue flannel, brown duck
                  parts=LEGS_ + [('belt', 'Hips', lambda: P['band'](P['ZW'] - 0.05, 0.2), '#a08a5c'), ('kerchief', 'Spine2', lambda: P['collar'](0.12), '#2b3a6b')]
                  + hat('#7d6c54', 1.6, campaign_crown))
C['buffalo'] = dict(coat='#27324b', skin='#5a3d2b', hair=DRAB, legs=KERSEY, shoes='#3a2f26',                # 10th Cavalry
                    parts=US_PARTS + [('kerchief', 'Spine2', lambda: P['collar'](0.12), '#e0b43a')])
C['roosevelt'] = dict(coat='#b59e70', skin='#dcb08c', hair='#7d6c54', legs='#a8916a', shoes='#5a3e2a',        # khaki, blue kerchief
                      parts=LEGS_ + [('belt', 'Hips', lambda: P['band'](P['ZW'] - 0.05, 0.18), '#6e4a2e'), ('kerchief', 'Spine2', lambda: P['collar'](0.13), '#2b3a6b')]
                      + hat('#7d6c54', 1.6, campaign_crown))
MAMBI = [('#ddd6c4', '#c4bca6', '#6a4936', '#6a4936'), ('#a9bdca', '#d6cfbc', '#8e694b', '#8e694b'), ('#cfc7b2', '#aea68f', '#b18562', '#6b5136'),
         ('#d8d1be', '#bbb39c', '#583d2d', '#583d2d'), ('#c4bca6', '#d0c8b3', '#7b573f', '#5f452f')]
for k, (coat, legs, skin, shoes) in enumerate(MAMBI):
    C['mambi' if k == 0 else f'mambi{k + 1}'] = dict(
        coat=coat, skin=skin, hair=STRAW, legs=legs, shoes=shoes,
        parts=hat(STRAW, 1.75 if k % 2 else 1.55) + [('belt', 'Hips', lambda: P['band'](P['ZW'], 0.14), '#6b5a48'), ('machete', 'Hips', machete, '#4a4038')])
C['orderly'] = dict(coat='#2f3c5c', skin='#d4aa86', hair='#3a2e25', legs='#8ea2b9', shoes='#5a3e2a',         # Hospital Corps: blue shirt, white apron
                    parts=[('apron', 'Hips', lambda: P['skirt'](0.9, 0.6), '#ece6d6')])
C['surgeon'] = dict(coat='#e8e4d8', skin='#d9b08c', hair='#4a3a2c', legs='#4a5060', shoes='#2a2420',            # (cards: c_surgeon, c_nurse)
                    parts=[('apron', 'Hips', lambda: P['skirt'](0.9, 0.6), '#ece6d6')])
C['nurse'] = dict(coat='#8f9296', skin='#e0bc9a', hair='#5a4232', legs='#8f9296', shoes='#2a2420',
                  parts=[('dress', 'Hips', lambda: P['skirt'](0.42, 1.04), '#8f9296'), ('apron', 'Hips', lambda: P['skirt'](0.6, 0.62), '#f0ece2')])

PEOPLE = []


def _place(name, costume, x, y, face, size, z=None):
    root, arm = person(name, costume, (x, y, Hgt(x, y) if z is None else z), -face)
    root.scale = (K * size, K * size, K * size)
    PEOPLE.append((name, root, arm))
    return root, arm


def stander(name, costume, x, y, face, size=1.0, k=0.0, pose=None, z=None):
    """a standing figure facing the compass bearing `face` (0 = +y, 90 = +x)"""
    root, arm = _place(name, costume, x, y, face, size, z)
    stand(arm, NK, pose=pose, k=k)
    return root, arm


def posed(name, costume, cell, x, y, face, at=None, flip=None, size=1.0):
    """a figure shown in one of its set's drawn poses (card_extras.py swaps the drawing in)"""
    root, arm = stander(name, costume, x, y, face, size)
    root['pose_cell'] = cell
    if at is not None:
        root['pose_at'] = tuple(at)
    if flip is not None:
        root['pose_flip'] = flip
    return root, arm


def walker(name, costume, x, y, face, speed=1.2, size=1.0, phase=0, path=None):
    """a figure walking straight on bearing `face` at `speed` m/s, its feet on the ground (path(t) -> (x, y) overrides)"""
    root, arm = _place(name, costume, x, y, face, size)
    a = math.radians(face)
    dx, dy = math.sin(a), math.cos(a)
    for f in range(NK):
        px, py = path(TQ[f]) if path else (x + dx * speed * TQ[f], y + dy * speed * TQ[f])
        root.location = (px, py, Hgt(px, py))
        root.keyframe_insert('location', frame=f)
    for fc in root.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    rate = PG['RATE'] * speed / PG['V'] / size
    bake(arm, PG['WALK'], TQ[:NK], rate, phase=phase * 4.8 + 1.3)
    root['walk_phase'] = phase
    return root, arm


def prop_with(root, ob):
    """a 3D prop carried with a figure: parented to its root and kept beside its card"""
    M = ob.matrix_world.copy()
    ob.parent = root
    bpy.context.view_layer.update()
    ob.matrix_world = M
    ob['keep_with_card'] = True


SPRITES = os.path.join(HERE, '..', '..', 'tests', 'lookdev', 'assets', 'sprites')


def prop_card(name, sset, cell, foot, width, cam_pos, flip=False):
    """a flat drawn prop (tests/lookdev/assets/sprites/<sset>/<cell>.png) standing at `foot`, `width` metres wide, turned
    square to the camera, lit like the hook's cards (a little emission so it never goes black) and casting its shadow"""
    img = bpy.data.images.load(os.path.join(SPRITES, sset, cell + '.png'), check_existing=True)
    h = width * img.size[1] / img.size[0]
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-width / 2, 0, 0), (width / 2, 0, 0), (width / 2, 0, h), (-width / 2, 0, h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='uv')
    for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = co
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image, t.interpolation = img, 'Cubic'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    b.inputs['Specular IOR Level'].default_value = 0.0
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 0.3
    nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    m.blend_method, m.shadow_method = 'HASHED', 'HASHED'
    m.use_backface_culling = False
    me.materials.append(m)
    ob.location = foot
    to_cam = Vector(cam_pos) - Vector(foot)
    ob.rotation_euler = (0, 0, math.atan2(to_cam.y, to_cam.x) + math.pi / 2)
    ob.scale = (-1 if flip else 1, 1, 1)
    return ob


# ================================================================ birds, smoke, clouds (fx)
FX = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FX)


def birds(spec, col='#2b2725', span=1.5):
    """vultures (or frigatebirds) wheeling: (cx, cy, cz, radius, period s, phase)"""
    for k, (cx, cy, cz, r, per, ph) in enumerate(spec):
        piv = empty(f'bird_pivot{k}', (cx, cy, cz))
        s = span
        b = mesh_from(f'bird{k}', [(-s, 0, 0.35 * s / 1.5), (-0.25, 0.35, 0), (-0.25, -0.3, 0), (0.25, 0.35, 0), (0.25, -0.3, 0), (s, 0, 0.35 * s / 1.5), (0, 0.55, 0), (0, -0.6, 0)],
                      [(0, 2, 1), (3, 4, 5), (1, 2, 4, 3), (1, 3, 6), (2, 7, 4)], col)
        b.parent = piv
        b.location = (r, 0, 0)
        b.rotation_euler = (0, math.radians(-14), 0)
        for f in (0, max(1, NK - 1)):
            piv.rotation_euler = (0, 0, ph + 2 * math.pi * (f / FPS) / per)
            piv.keyframe_insert('rotation_euler', frame=f)
        for fc in piv.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'


PLUMES = []


def key_plumes():
    kf = list(range(0, NK, 2)) if NK > 1 else [0]
    for pm in PLUMES:
        pm.key(kf, [20.0 + TQ[f] for f in kf])


def puffs(name, pts, m, seed=0):
    """static soft smoke heaps (shell bursts, gun smoke hanging in the air)"""
    for k, (x, y, z, r) in enumerate(pts):
        FX['cloud'](f'{name}{k}', (x, y, z - r * 0.5), r * 2.2, r * 1.5, m, seed=seed + k)


CAMS = {}
ZONE_RULES = {}


# ================================================================ COAST: the ridge above Daiquiri
def build_coast():
    global Hgt
    SAND, SAND_WET, SCRUBGRD, ROCK = '#dcc595', '#bfa477', '#a99a62', '#9b8b72'

    def shore_y(x):
        return 40.0 - 30.0 * math.exp(-((x + 120) / 260) ** 2) + 0.00025 * (x + 120) ** 2

    def ridge_h(x):
        r = 40.0 + 6.0 * math.sin(x * 0.013 + 0.6) + 3.0 * math.sin(x * 0.041)
        r *= 0.45 + 0.55 * sstep(-170, 30, x)                 # a lower shoulder west of the 'ridge' camera, so the coast shows
        r *= 1.0 - 0.9 * math.exp(-((x + 190) / 150) ** 2)    # the ridge falls west into the valley mouth where the town is
        return r

    def coast_h(x, y):
        d = shore_y(x) - y                                    # metres inland
        if d < 0:
            return max(-14.0, 0.09 * d)
        z = min(0.075 * d, 2.0)
        rh = ridge_h(x)
        crest = 105.0 + 6 * math.sin(x * 0.02)
        z += rh * sstep(24, crest - 4, d) + 4.0 * math.exp(-((d - crest) / 9) ** 2) * (rh / 40) - 9.0 * sstep(crest + 5, crest + 120, d)
        z += 15.0 * gauss2(x, y, -62, -27, 24, 17) * sstep(20, 34, d)      # a knoll on the lower slope (the 'beach' camera's Cubans)
        z += (0.8 * math.sin(x * 0.17 + 1.1) * math.sin(y * 0.13) + 0.4 * math.sin(x * 0.43) * math.sin(y * 0.37 + 1.0)) * sstep(20, 40, d)
        # coastal mountains to the west, plunging into the sea; hills inland behind the crest
        z += (520 * gauss2(x, y, -2100, -150, 600, 600) + 760 * gauss2(x, y, -3000, -500, 700, 700) + 160 * gauss2(x, y, -700, -300, 300, 260)
              + 900 * gauss2(x, y, -4200, -900, 1100, 900) + 160 * gauss2(x, y, -380, -420, 260, 200)
              + 300 * gauss2(x, y, -1800, 420, 420, 300) + 560 * gauss2(x, y, -2600, 800, 560, 420) + 760 * gauss2(x, y, -3500, 1500, 700, 500)) * sstep(0, 70, d)
        z += (140 * gauss2(x, y, 300, -700, 500, 300) + 260 * gauss2(x, y, -800, -1300, 900, 500) + 120 * gauss2(x, y, 900, -400, 400, 300)) * sstep(60, 200, d)
        return z

    Hgt = coast_h
    globals()['Hgt'] = coast_h
    xs = sym([(400, 5), (900, 15), (2000, 50), (5000, 200)])
    ys = sym([(250, 5), (600, 15), (1500, 50), (3000, 150)])
    ys = [y for y in sym([(250, 5), (600, 15), (1500, 40), (3000, 120)]) if y < 2500]
    XW = -440.0                                               # west of this the coastal mountains: forest green, not dry scrub
    ground_nu('terrain', [x for x in xs if x >= XW], ys, coast_h, SCRUBGRD)
    ground_nu('terrain_w', [x for x in xs if x <= XW], ys, coast_h, '#6d8549', seed=6)
    # the sea: shallow turquoise over the sand, deep blue beyond
    # (the shoreline flicker, Nov 28: with the deep sea's top 3 cm under the shallows the two fought in the depth buffer
    #  wherever the shore is far off - at 1 km a 24-bit depth step is ~5 cm - and the deep blue broke through the turquoise
    #  in streaks on some frames. The deep sea now sits 1.5 m down; the wet sand dips under the water instead of lying
    #  1.5 cm over it; from the ridge the foam and wash ride 0.3-0.4 m up.)
    if WFIX:
        box('sea_deep', -30000, -200, -1.55, 30000, 40000, -1.5, '#2c6c9c')
    else:
        box('sea_deep', -30000, -200, -0.05, 30000, 40000, 0.0, '#2c6c9c')
    sv, sf = [], []
    xs_s = [-1400 + 10 * i for i in range(261)]
    for i, x in enumerate(xs_s if not WFIX else [-4000 + 10 * i for i in range(561)]):   # (wider: the seabed above the lowered deep sea stays covered)
        y0 = shore_y(x) - 6
        for j, dd in enumerate((0.0, 30.0, 70.0)):
            sv.append((x, y0 + dd + 8 * math.sin(x * 0.02) * (dd > 40), 0.03 - 0.005 * j))
        if i:
            a = (i - 1) * 3
            sf += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    mesh_from('sea_shallow', sv, sf, '#4fa7ae')
    # foam: broken white lines where the swell breaks, and the wash on the sand
    foam, wash = Soup(), Soup()
    rq = random.Random(7)
    for line, off, w in ((0, 1.5, 1.6), (1, 9.0, 0.8), (2, 22.0, 0.6)):
        x = -1400.0
        while x < 1200:
            L = rq.uniform(8, 40) if line else rq.uniform(30, 90)
            if rq.random() < (0.9 if line == 0 else 0.6):
                pts = []
                for t in range(7):
                    xx = x + L * t / 6
                    pts.append((xx, shore_y(xx) + off + 0.8 * math.sin(xx * 0.07 + line)))
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    fz = 0.11 if not (WFIX and CAMN == 'ridge') else (0.3 if line == 0 else 0.4)
                    (wash if line == 0 else foam).face([(ax, ay - w / 2, fz), (bx, by - w / 2, fz), (bx, by + w / 2, fz), (ax, ay + w / 2, fz)])
            x += L + rq.uniform(3, 25)
    foam.build('foam', '#eef3ef')
    wash.build('wash', '#f4f1e6')
    # sea glints: small pale strokes on the water
    gl = Soup()
    for k in range(2600):
        x, y = rq.uniform(-1800, 1500), rq.uniform(60, 2600)
        if y < shore_y(x) + 30:
            continue
        L = rq.uniform(3, 9) * (1 + y / 900)
        gl.face([(x, y, 0.04), (x + L, y + 0.3, 0.04), (x + L * 0.9, y + 0.9 * (1 + y / 1500), 0.04)])
    gl.build('glints', '#6fa6c4')
    # the beach: a strip of sand from the water to the scrub, wet sand at the edge
    bv, bf, wv_, wf = [], [], [], []
    for i, x in enumerate(xs_s):
        ys_ = shore_y(x)
        for j, dd in enumerate((-1.0, -9.0, -19.0, -27.0)):
            bv.append((x, ys_ + dd, coast_h(x, ys_ + dd) + 0.05 + (0.05 if j == 0 else 0)))
        for j, dd in enumerate((1.5, -1.0, -3.5)):
            wv_.append((x, ys_ + dd, coast_h(x, ys_ + dd) + 0.07 if WFIX else max(0.045, coast_h(x, ys_ + dd) + 0.07)))
        if i:
            a = (i - 1) * 4
            bf += [(a + j, a + j + 1, a + j + 5, a + j + 4) for j in range(3)]
            a = (i - 1) * 3
            wf += [(a + j, a + j + 1, a + j + 4, a + j + 3) for j in range(2)]
    mesh_from('beach', bv, bf, SAND)
    mesh_from('wet_sand', wv_, wf, SAND_WET)
    patches(900, (-1400, 1000, -500, 300), ['#8f8a55', '#b3a46a', '#c2ad78', '#7d8450'], 11, 4, 18,
            keep=lambda x, y: shore_y(x) - y > 28)
    # --- the town in the valley mouth: sheds with corrugated roofs, the ore railway, the high pier and a low wooden one
    TX = -190.0
    SY = shore_y(TX)
    walls, roofs, dark = Soup(), Soup(), Soup()
    SHEDS = [(-232, SY - 34, 26, 11, 6.0, 0.15), (-196, SY - 40, 18, 9, 5.0, -0.1), (-160, SY - 30, 22, 10, 5.5, 0.05), (-215, SY - 58, 14, 8, 4.5, 0.2),
             (-176, SY - 62, 16, 8, 4.5, -0.05), (-140, SY - 52, 12, 7, 4.0, 0.1), (-250, SY - 70, 12, 7, 4.0, 0.0), (-120, SY - 36, 9, 6, 3.6, 0.0)]
    for k, (x, y, L, W, h, yaw) in enumerate(SHEDS):
        z = coast_h(x, y) - 0.3
        walls.box(-L / 2, -W / 2, 0, L / 2, W / 2, h, yaw, (x, y, z))
        ca, sa = math.cos(yaw), math.sin(yaw)
        ridge = h + W * 0.28
        for s in (-1, 1):                                     # two roof planes, overhanging a little
            q = [(-L / 2 - 0.4, s * (W / 2 + 0.5), h - 0.25), (L / 2 + 0.4, s * (W / 2 + 0.5), h - 0.25), (L / 2 + 0.4, 0, ridge), (-L / 2 - 0.4, 0, ridge)]
            roofs.face([(x + px * ca - py * sa, y + px * sa + py * ca, z + pz) for px, py, pz in q])
        for g in (-1, 1):                                     # gable ends
            px = g * L / 2
            walls.face([(x + px * ca - py * sa, y + px * sa + py * ca, z + pz) for py, pz in ((-W / 2, h), (W / 2, h), (0, ridge))])
        for j in range(int(L // 4)):                          # dark doorways and windows on the long side facing the sea
            px = -L / 2 + 2 + j * 4
            py = W / 2 + 0.04
            dh = 2.6 if j % 3 == 0 else 1.0
            dz0 = 0.0 if j % 3 == 0 else 1.6
            dark.face([(x + qx * ca - py * sa, y + qx * sa + py * ca, z + qz) for qx, qz in ((px - 0.7, dz0), (px + 0.7, dz0), (px + 0.7, dz0 + dh), (px - 0.7, dz0 + dh))])
    walls.build('shed_walls', '#b69f7e')
    roofs.build('shed_roofs', '#8e9594')
    dark.build('shed_openings', '#3a3430')
    # a chimney stack at the shops, and the blackened frame of a burnt building smoking
    cyl('stack', (-205, SY - 47, coast_h(-205, SY - 47)), (-205, SY - 47, coast_h(-205, SY - 47) + 18), 0.9, 0.7, '#7a5a48', n=8)
    burnt = Soup()
    bx_, by_ = -150.0, SY - 72
    bz = coast_h(bx_, by_)
    for i in range(5):
        for j in range(3):
            burnt.tube((bx_ + i * 3, by_ + j * 3, bz), (bx_ + i * 3 + 0.2, by_ + j * 3, bz + (3.5 if (i + j) % 3 else 1.6)), 0.15, n=4)
    burnt.build('burnt_frame', '#2c2724')
    sm = FX['soft_mat']('smoke', '#ddd8cc', '#8f8b86', alpha=0.6, shadows=False)
    smd = FX['soft_mat']('smoke_dark', '#a49f98', '#4f4a48', alpha=0.65, shadows=False)
    PLUMES.append(FX['Plume']('burn_smoke', (bx_ + 6, by_ + 3, bz + 2), smd, n=16, r0=1.5, r1=12.0, rise=70.0, drift=(-60.0, 30.0, 0.0), life=12.0, seed=2))
    PLUMES.append(FX['Plume']('burn_smoke2', (-236, SY - 74, coast_h(-236, SY - 74) + 2), sm, n=12, r0=1.0, r1=8.0, rise=45.0, drift=(-45.0, 25.0, 0.0), life=11.0, seed=3))
    # the ore railway: rails from the pier head back up the valley
    rails = Soup()
    PX0 = -172.0
    for k in range(70):
        y = SY + 6 - k * 2.0
        x = PX0 - 0.03 * k * k * 0.08
        z = coast_h(x, y) + 0.12
        rails.box(-1.2, -0.15, 0, 1.2, 0.15, 0.12, 0.0, (x, y, z))
    rails.build('rail_ties', '#5a4a3a')
    rl_ = Soup()
    for s in (-0.72, 0.72):
        pts = [(PX0 - 0.03 * k * k * 0.08 + s, SY + 6 - k * 2.0) for k in range(70)]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            rl_.face([(ax - 0.05, ay, coast_h(ax, ay) + 0.26), (ax + 0.05, ay, coast_h(ax, ay) + 0.26), (bx + 0.05, by, coast_h(bx, by) + 0.26), (bx - 0.05, by, coast_h(bx, by) + 0.26)])
    rl_.build('rails', '#3a3532')
    # the high iron pier: a lattice trestle 170 m out, deck 9 m up, a loading tower at the head
    pier = Soup()
    PL, PH_ = 175.0, 9.0
    for k in range(int(PL / 7) + 1):
        y = SY - 4 + k * 7
        zg = coast_h(PX0, y)
        top = PH_ + 0.4 * (k == 0)
        for s in (-2.4, 2.4):
            pier.tube((PX0 + s * 1.15, y, min(zg, 0.0) - 2), (PX0 + s, y, top), 0.16, n=4)
        pier.tube((PX0 - 2.4, y, 1.5), (PX0 + 2.4, y, top - 0.6), 0.06, n=3)
        pier.tube((PX0 + 2.4, y, 1.5), (PX0 - 2.4, y, top - 0.6), 0.06, n=3)
        if k:
            for s in (-2.4, 2.4):
                pier.tube((PX0 + s, y - 7, top - 0.5), (PX0 + s, y, 2.5), 0.05, n=3)
    pier.box(-3.0, 0, PH_, 3.0, PL, PH_ + 0.7, 0.0, (PX0, SY - 4, 0))
    tw = (PX0, SY - 4 + PL - 6, PH_ + 0.7)
    for i, (dx, dy) in enumerate(((-3, -3), (3, -3), (3, 3), (-3, 3))):
        pier.tube((tw[0] + dx, tw[1] + dy, tw[2]), (tw[0] + dx * 0.6, tw[1] + dy * 0.6, tw[2] + 12), 0.14, n=4)
    pier.box(-2.6, -2.6, 11.5, 2.6, 2.6, 14.0, 0.0, tw)
    pier.build('iron_pier', '#3b3634')
    for k in range(5):                                        # ore cars on the deck
        box(f'ore_car{k}', PX0 - 1.0, SY + 20 + k * 6.5, PH_ + 0.7, PX0 + 1.0, SY + 24.5 + k * 6.5, PH_ + 2.2, '#6d4a36')
    # the low wooden landing pier east of it, where the boats come in
    wpx = -112.0
    wsy = shore_y(wpx)
    wp = Soup()
    for k in range(13):
        y = wsy - 3 + k * 5
        for s in (-1.6, 1.6):
            wp.tube((wpx + s, y, -3), (wpx + s, y, 1.4), 0.13, n=5)
    wp.box(-2.0, 0, 1.3, 2.0, 63, 1.55, 0.0, (wpx, wsy - 4, 0))
    wp.build('wood_pier', '#7d6247')
    # --- the fleet: transports (black hulls, buff funnels) and grey warships, strung out offshore
    hulls, houses, funnels, greys, masts = Soup(), Soup(), Soup(), Soup(), Soup()

    def ship(x, y, L, yaw, war=False, smoke=False, seed=0):
        ca, sa = math.cos(yaw), math.sin(yaw)
        W = L * 0.13
        H = L * 0.07

        def P_(px, py, pz):
            return (x + px * ca - py * sa, y + px * sa + py * ca, pz)
        prof = [(-0.5, 0.75), (-0.35, 1.0), (0.25, 1.0), (0.42, 0.7), (0.5, 0.0)]
        a = len((greys if war else hulls).v)
        S = greys if war else hulls
        for px, w in prof:
            for py, pz in ((-w * W / 2, -0.5), (w * W / 2, -0.5), (w * W / 2 * 1.05, H), (-w * W / 2 * 1.05, H)):
                S.v.append(P_(px * L, py, pz))
        for i in range(len(prof) - 1):
            b = a + i * 4
            S.f += [(b + j, b + (j + 1) % 4, b + 4 + (j + 1) % 4, b + 4 + j) for j in range(4)]
        S.f.append(tuple(a + 4 * i + 3 for i in range(len(prof))) + tuple(a + 4 * i + 2 for i in reversed(range(len(prof)))))
        hs = greys if war else houses
        hs.box(-L * 0.16, -W * 0.32, H, L * 0.12, W * 0.32, H + L * 0.045, yaw, (x, y, 0))
        hs.box(-L * 0.08, -W * 0.25, H + L * 0.045, L * 0.06, W * 0.25, H + L * 0.075, yaw, (x, y, 0))
        nf = 2 if war else 1
        tops = []
        for j in range(nf):
            fx_ = -L * 0.03 + j * L * 0.09 - (L * 0.04 if nf == 2 else 0)
            p0 = Vector(P_(fx_, 0, H))
            p1 = p0 + Vector((0, 0, L * 0.16))
            (greys if war else funnels).tube(p0, p1, L * 0.022, n=6)
            tops.append(p1)
        for mx in (-0.3, 0.3):
            p0 = Vector(P_(mx * L, 0, H))
            masts.tube(p0, p0 + Vector((0, 0, L * 0.32)), L * 0.005, n=3)
        if smoke:
            m_ = smd if war else sm
            PLUMES.append(FX['Plume'](f'funnel{seed}', tuple(tops[0]), m_, n=10, r0=L * 0.02, r1=L * 0.12, rise=L * 0.35, drift=(-L * 1.1, L * 0.3, 0.0), life=9.0, seed=seed))

    FLEET = [(-420, 560, 95, 0.2, 0, 1), (-150, 720, 105, -0.15, 0, 1), (160, 640, 90, 0.35, 0, 0), (-640, 900, 110, 0.1, 0, 1), (420, 900, 100, -0.2, 0, 0),
             (-260, 1150, 115, 0.3, 0, 0), (60, 1400, 100, 0.0, 0, 1), (-900, 1500, 110, -0.25, 0, 0), (700, 1500, 105, 0.15, 0, 0), (-500, 1900, 120, 0.1, 0, 0),
             (300, 2100, 110, -0.1, 0, 0), (-1300, 2300, 115, 0.2, 0, 0), (900, 2600, 120, 0.0, 0, 0), (-100, 2900, 110, 0.3, 0, 0),
             (-820, 520, 85, 1.45, 1, 1), (-1050, 700, 95, 1.5, 1, 0), (620, 520, 80, 1.6, 1, 1), (-1500, 1100, 90, 1.4, 1, 0)]
    for k, (x, y, L, yaw, war, smk) in enumerate(FLEET):
        ship(x, y, L, yaw, bool(war), bool(smk), seed=30 + k)
    hulls.build('ship_hulls', '#2e2c2c')
    houses.build('ship_houses', '#e5dfcf')
    funnels.build('ship_funnels', '#c9a865')
    greys.build('warships', '#9aa3a6')
    masts.build('ship_masts', '#3a3532')
    # gun smoke hanging by the warships (the shelling of the shore before the boats went in)
    gm = FX['soft_mat']('gunsmoke', '#f1ede4', '#a7aab0', alpha=0.75, shadows=False)
    puffs('gunsmoke', [(-800, 480, 14, 18), (-760, 470, 10, 12), (600, 480, 12, 15), (-1030, 660, 12, 14)], gm, seed=60)
    # --- the boats: strings of ship's boats behind steam launches, heading for the wooden pier and the beach
    bh, men_b, men_h, launch = Soup(), Soup(), Soup(), Soup()
    wake = Soup()

    def boat(x, y, yaw, L=8.0, full=True, seed=0):
        rq_ = random.Random(seed)
        ca, sa = math.cos(yaw), math.sin(yaw)
        W = L * 0.27
        prof = [(-0.5, 0.0), (-0.38, 0.75), (0.0, 1.0), (0.35, 0.8), (0.5, 0.0)]
        a = len(bh.v)
        for px, w in prof:
            for py, pz in ((-w * W / 2, -0.2), (w * W / 2, -0.2), (w * W / 2, 0.55), (-w * W / 2, 0.55)):
                bh.v.append((x + px * L * ca - py * sa, y + px * L * sa + py * ca, pz))
        for i in range(len(prof) - 1):
            b = a + i * 4
            bh.f += [(b + j, b + (j + 1) % 4, b + 4 + (j + 1) % 4, b + 4 + j) for j in range(4)]
        if full:
            for i in range(int(L / 0.9) - 1):
                for j in (-1, 0, 1):
                    if abs(j) and abs(-0.38 * L + i * 0.9) > 0.3 * L:
                        continue
                    px, py = -0.38 * L + 0.45 + i * 0.9, j * W * 0.28
                    cx, cy = x + px * ca - py * sa, y + px * sa + py * ca
                    men_b.box(-0.2, -0.17, 0.3, 0.2, 0.17, 1.0, yaw, (cx, cy, 0))
                    men_h.box(-0.24, -0.24, 1.08, 0.24, 0.24, 1.22, yaw + rq_.uniform(-0.3, 0.3), (cx, cy, 0))
        # a wake trailing behind
        bx, by = x - 0.5 * L * ca, y - 0.5 * L * sa
        for s in (-1, 1):
            q0 = (bx, by)
            q1 = (bx - 9 * ca - s * 3 * sa, by - 9 * sa + s * 3 * ca)
            wake.face([(q0[0], q0[1], 0.07), (q1[0], q1[1], 0.07), (q1[0] - 0.8 * sa * s, q1[1] + 0.8 * ca * s, 0.07)])

    def string(x, y, yaw, n, seed):
        ca, sa = math.cos(yaw), math.sin(yaw)
        launch.box(-5, -1.3, -0.3, 5, 1.3, 1.1, yaw, (x, y, 0))
        launch.box(-2.4, -0.9, 1.1, 1.0, 0.9, 2.3, yaw, (x, y, 0))
        ftop = (x - 0.4 * ca, y - 0.4 * sa, 4.2)
        launch.tube((ftop[0], ftop[1], 1.0), ftop, 0.32, n=6)
        PLUMES.append(FX['Plume'](f'launch{seed}', ftop, smd, n=8, r0=0.3, r1=3.0, rise=10.0, drift=(-14 * ca, -14 * sa, 0.0), life=6.0, seed=seed))
        for s in (-1, 1):
            q1 = (x - 5 * ca - 16 * ca - s * 6 * sa, y - 5 * sa - 16 * sa + s * 6 * ca)
            wake.face([(x - 4 * ca, y - 4 * sa, 0.07), (q1[0], q1[1], 0.07), (q1[0] - 1.5 * sa * s, q1[1] + 1.5 * ca * s, 0.07)])
        for i in range(n):
            d = 10 + i * 10.5
            boat(x - d * ca + random.Random(seed + i).uniform(-0.6, 0.6), y - d * sa, yaw + random.Random(seed * 3 + i).uniform(-0.08, 0.08), seed=seed * 10 + i)

    def toward(x, y, tx, ty):
        return math.atan2(ty - y, tx - x)
    for k, (x, y) in enumerate(((-100, 160), (-40, 250), (-250, 300), (40, 380), (-160, 420), (120, 230))):
        string(x, y, toward(x, y, wpx + rq.uniform(-30, 60), wsy), 4 + k % 2, 100 + k)
    for k, (x, y) in enumerate(((-60, 62), (-20, 70), (10, 85), (-90, 95))):     # boats nearly in, pulled by oars
        boat(x, y, toward(x, y, x + 10, shore_y(x)), seed=200 + k)
    for k, (x, y) in enumerate(((-210, 34), (-235, 46), (-150, 40), (-262, 30), (-185, 58))):   # boats running in on the beach west of the piers
        boat(x, y, toward(x, y, x - 8, shore_y(x)), seed=250 + k)
    string(-240, 95, toward(-240, 95, -205, 30), 3, 120)
    # the foreground boat for the 'beach' camera: men seated, three standing in the bow looking at the shore
    FB = (-42.6, 64.0)
    boat(FB[0], FB[1], -math.pi / 2 - 0.06, L=8.5, full=False, seed=400)
    for k, (dx, dy) in enumerate(((-0.5, -2.9), (0.55, -2.5), (0.0, -1.6), (-0.6, -0.4), (0.6, 0.0), (0.0, 1.3), (-0.5, 2.4), (0.5, 2.6))):
        r_, a_ = stander(f'boat_inf{k}', 'us_infantry98', FB[0] + dx, FB[1] + dy, 182 + (k % 3) * 5, k=k, z=0.2, size=0.98 + 0.03 * (k % 2))
        r_['riding'] = True                                  # (carried by the boat: the cards hook must not read him as walking)
    for k, (x, y) in enumerate(((-108, wsy + 52), (-116, wsy + 58))):            # two at the wooden pier's head
        boat(x, y, 0.0, seed=300 + k)
    bh.build('boats', '#5a4636')
    men_b.build('boat_men', '#2d3a55')
    men_h.build('boat_hats', '#8a7a5f')
    launch.build('launches', '#3a3634')
    wake.build('wakes', '#e8eeec')
    # --- the scrub: cactus, agave, dry shrubs, bushes and tall grass on the slopes; trees and palms in the valley
    RC = (50.0, shore_y(50.0) - 111.0)                       # the 'ridge' camera: its foreground is placed by hand
    for k in range(1400):
        x, y = rq.uniform(-700, 600), rq.uniform(-400, 120)
        d = shore_y(x) - y
        if d < 30 or math.hypot(x - RC[0], y - RC[1]) < 30:
            continue
        if abs(x - TX) < 90 and d < 95 and rq.random() < 0.8:
            continue
        r = rq.random()
        if r < 0.35:
            bush(x, y, rq.uniform(0.8, 2.6), 900 + k)
        elif r < 0.5:
            cactus(x, y, rq.uniform(2.5, 5.0), 900 + k)
        elif r < 0.62:
            agave(x, y, rq.uniform(0.6, 1.2), 900 + k)
        elif r < 0.8:
            twig(x, y, rq.uniform(1.2, 2.4), 900 + k)
        else:
            tree(x, y, rq.uniform(1.8, 3.2), rq.uniform(1.5, 3.0), 900 + k, flat=0.6)
    for k in range(40):                                       # palms and trees along the stream in the valley
        x, y = TX + rq.uniform(-60, 60), shore_y(TX) - rq.uniform(30, 160)
        if rq.random() < 0.5:
            royal_palm(x, y, rq.uniform(12, 18), 400 + k, L=3.8, n=10)
        else:
            tree(x, y, rq.uniform(2.5, 4.0), rq.uniform(3, 5), 400 + k)
    for k in range(30):                                       # coconut palms leaning over the beach
        x = rq.uniform(-600, 500)
        y = shore_y(x) - rq.uniform(20, 32)
        if abs(x - TX) < 40:
            continue
        royal_palm(x, y, rq.uniform(9, 14), 500 + k, L=3.4, n=11, lean=(rq.uniform(-0.05, 0.05), 0.12))
    # far slopes: dense dark green lumps on the mountains
    farm = [Lumps(), Lumps(), Lumps()]
    for k in range(4200):
        x, y = rq.uniform(-3800, 900), rq.uniform(-1600, 1400)
        d = shore_y(x) - y
        if d < 15 or (x > -480 and d < 200):
            continue
        z = coast_h(x, y)
        r = rq.uniform(8, 18) * (1 + abs(x) / 3000)
        farm[k % 3].add((x, y, z + r * 0.05), r, (1.4, 1.3, 0.4), 5000 + k, jit=0.2)
    for c, col in enumerate(('#4f6b3c', '#5d7a44', '#456236')):
        farm[c].build(f'mtn_forest{c}', col)
    # --- people: Cuban soldiers on the crest (the 'ridge' camera stands behind them)
    CAM_R = Vector((50.0, shore_y(50.0) - 111.0, 0))
    CAM_R.z = coast_h(CAM_R.x, CAM_R.y) + 1.55
    LOOK_R = Vector((PX0 + 15, SY + 60, 2.0))
    dvec = (LOOK_R - CAM_R).to_2d().normalized()
    rgt = Vector((dvec.y, -dvec.x))

    def at(fwd, side):
        p = CAM_R.to_2d() + dvec * fwd + rgt * side
        return p.x, p.y
    bea = math.degrees(math.atan2(dvec.x, dvec.y))
    beach_pt = (wpx, wsy + 10, 0.5)
    # placed by where they fall in the frame (u = side / (1.125 x distance) + 0.5 for this 32 mm lens): spread across the
    # lower third, none behind another
    x, y = at(8.0, -3.2)
    stander('mambi_flag', 'mambi2', x, y, bea + 10, k=1.3)
    x, y = at(6.5, -1.3)
    posed('mambi_kneel0', 'mambi', 'pa3', x, y, bea, at=beach_pt)
    x, y = at(9.0, 0.1)
    stander('mambi_stand0', 'mambi4', x, y, bea - 8, k=0.7)
    x, y = at(6.2, 1.25)
    posed('mambi_kneel1', 'mambi3', 'pa3', x, y, bea, at=beach_pt)
    x, y = at(7.2, 3.0)
    posed('mambi_back', 'mambi5', 'pa1', x, y, bea + 5)
    x, y = at(12.0, 1.4)
    stander('mambi_stand1', 'mambi', x, y, bea - 15, k=2.1)
    # a few on the knoll above the beach, seen against the sky from the 'beach' camera, watching the boats
    for k, (dx, dy, cos, fc) in enumerate(((0, 0, 'mambi4', -20), (-2.2, 1.4, 'mambi', -35), (2.0, -1.2, 'mambi5', -5), (-4.3, -0.6, 'mambi3', -28))):
        if k == 3:
            posed('mambi_knoll3', cos, 'pa3', -62 + dx, -27 + dy, fc, at=(-200, 40, 0))
        else:
            stander(f'mambi_knoll{k}', cos, -62 + dx, -27 + dy, fc, k=k * 0.9)
    # more of them along the crest to the east, small from the beach
    for k in range(6):
        x = 70 + k * 7.5 + rq.uniform(-2, 2)
        y = shore_y(x) - 106 + rq.uniform(-2, 2)
        stander(f'mambi_crest{k}', ['mambi', 'mambi3', 'mambi4', 'mambi5'][k % 4], x, y, 300 + rq.uniform(-20, 20), k=k)
    # foreground at the ridge camera's feet: a cactus on the left, an agave, dry shrubs and grass
    for fwd, side, kind, s in ((5.0, -3.0, 'cactus', 3.6), (4.2, 2.3, 'agave', 1.1), (2.6, -1.3, 'grass', 0.9), (3.0, 1.45, 'grass', 0.8), (6.0, -3.6, 'twig', 1.8),
                               (7.5, 4.6, 'twig', 2.0), (12.0, 7.5, 'cactus', 4.2)):
        x, y = at(fwd, side)
        {'cactus': cactus, 'agave': agave, 'twig': twig, 'grass': lambda x_, y_, s_, sd: grass(x_, y_, s_, sd, blades=22)}[kind](x, y, s, 1500 + int(fwd * 10))
    for k in range(260):                                      # grass tufts on the crest
        x, y = at(rq.uniform(0, 24), rq.uniform(-12, 12))
        tufts(x, y, 1700 + k)
    stones = Lumps()
    for k in range(60):
        x, y = at(rq.uniform(1, 25), rq.choice((-1, 1)) * rq.uniform(4, 12))
        r = rq.uniform(0.1, 0.5)
        stones.add((x, y, coast_h(x, y) + r * 0.2), r, (1.3, 1.0, 0.6), 1800 + k, sub=2)
    for k in range(70):                                       # stones down the beach slope
        x, y = rq.uniform(-200, 150), rq.uniform(-80, 20)
        r = rq.uniform(0.3, 1.2)
        stones.add((x, y, coast_h(x, y) + r * 0.2), r, (1.3, 1.0, 0.6), 1900 + k, sub=1)
    stones.build('stones', ROCK)
    patches(700, (-260, 160, -170, 10), ['#8f8a55', '#9fa060', '#c2ad78', '#7d8450', '#b59f6a'], 14, 2, 9, keep=lambda x, y: shore_y(x) - y > 27)
    for k in range(1600):                                     # thicker scrub on the slopes facing the beach
        x, y = rq.uniform(-260, 200), rq.uniform(-170, 0)
        d = shore_y(x) - y
        if d < 28 or math.hypot(x - RC[0], y - RC[1]) < 30 or math.hypot(x + 62, y + 27) < 9:
            continue
        r = rq.random()
        if r < 0.45:
            bush(x, y, rq.uniform(0.6, 1.8), 12000 + k)
        elif r < 0.6:
            cactus(x, y, rq.uniform(2.0, 4.5), 12000 + k)
        elif r < 0.72:
            agave(x, y, rq.uniform(0.6, 1.1), 12000 + k)
        elif r < 0.88:
            twig(x, y, rq.uniform(1.0, 2.2), 12000 + k)
        else:
            grass(x, y, rq.uniform(0.6, 1.2), 12000 + k)
    for k in range(400):                                      # bushes and grass in the beach camera's foreground
        x, y = rq.uniform(-160, 120), rq.uniform(-60, 0)
        d = shore_y(x) - y
        if d < 28 or d > 90 or math.hypot(x - RC[0], y - RC[1]) < 30:
            continue
        (grass if k % 2 else bush)(x, y, rq.uniform(0.6, 1.4), 2000 + k)
    # birds: frigatebirds and vultures over the cove
    birds([(-60, 40, 60, 30, 18, 0.3), (-120, 120, 75, 40, 22, 2.0), (0, 0, 55, 22, 16, 4.1), (-30, -20, 70, 26, 20, 1.2), (-220, 60, 90, 35, 24, 5.0),
           (40, 160, 50, 25, 19, 3.0)], span=1.7)
    # clouds: a bank low over the sea, heaps over the mountains; the sky above the sea kept clean for words
    cm = FX['soft_mat']('cloud', '#f8f2e2', '#b2c0c8', shadows=False)
    FX['bank']('cloudbank', (-2000, 14000, 450), 26000, cm, seed=3, n=9, height=900)
    for k, (x, y, z, w, h) in enumerate(((-2600, -600, 1300, 1500, 500), (-4200, -300, 1500, 1800, 560), (-1700, 900, 1050, 900, 300),
                                         (-3400, 2600, 1200, 1400, 380), (2600, 6000, 1400, 1800, 420))):
        FX['cloud'](f'cloud{k}', (x, y, z), w, h, cm, seed=20 + k)
    # cameras
    LR = CAM_R + Vector((dvec.x, dvec.y, -math.tan(math.radians(9.5)))) * 100.0      # 9.5 degrees down: crest, beach and horizon
    CAMS['ridge'] = (32, tuple(CAM_R), tuple(LR), 10.0, 5.6)
    # 'beach': what the men in the boats saw. Low over the water behind a boat running in, the empty beach ahead, the
    # Cubans on the knoll and the crest above it against the sky
    BCAM = Vector((-41.6, 71.5, 2.1))
    CAMS['beach'] = (40, tuple(BCAM), (-56.0, -20.0, 9.0), 9.0, 5.6)
    ZONE_RULES.update({SAND: (0.06, 0.2, None, 1.0), SAND_WET: (0.05, 0.2, None, 1.0), SCRUBGRD: (0.16, 0.05, None, 1.0), '#2c6c9c': (0.04, 0.003, None, 1.0),
                       '#4fa7ae': (0.06, 0.02, None, 1.0), '#b69f7e': (0.08, 0.5, 0.35, 0.9), '#8e9594': (0.1, 0.6, None, 1.0)})


# ================================================================ ROAD: the jungle road inland
def build_road():
    global Hgt
    ROAD, ROAD_LT, RUT, EARTH, GRASS = '#c9a06a', '#dab983', '#a9875a', '#a5845a', '#9c9a5c'

    def road_h(x, y):
        rise = 0.07 * min(max(0.0, x - 70), 160.0) * sstep(70, 120, x)
        ay = abs(y)
        bank = (0.9 if y > 0 else 0.3) * sstep(2.3, 4.2, ay) + 0.4 * math.sin(x * 0.21 + y) * sstep(4, 8, ay) * (1 if y > 0 else 0.3)
        far = 4.0 * sstep(8 if y > 0 else 14, 60, ay) * (0.6 + 0.4 * math.sin(x * 0.03 + 1.0)) + 0.6 * math.sin(x * 0.11) * math.sin(y * 0.13) * sstep(4, 10, ay)
        clear = 1.0 - 0.85 * sstep(6, 12, y) * gauss2(x, y, 0, 30, 45, 30)   # the clearing on the far side
        hills = 140 * gauss2(x, y, 300, 700, 500, 260) + 220 * gauss2(x, y, -600, 900, 700, 300) + 90 * gauss2(x, y, 500, -600, 600, 200) \
            + 200 * gauss2(x, y, 1100, 200, 400, 600)
        return rise + (bank + far) * clear + hills

    Hgt = road_h
    globals()['Hgt'] = road_h
    xs = sym([(80, 1.5), (200, 5), (600, 20), (2500, 100)])
    ys = sym([(12, 0.75), (80, 3), (300, 10), (1200, 50), (3000, 200)])
    ground_nu('terrain', xs, ys, road_h, GRASS)
    # the road: a dirt strip with ruts, its edges ragged
    rq = random.Random(5)
    RV, RF = [], []
    xr = [-400 + 2.0 * k for k in range(351)]
    for k, x in enumerate(xr):
        wl, wr = 2.3 + rq.uniform(-0.2, 0.25), 2.3 + rq.uniform(-0.2, 0.25)
        for y in (-wl, -wl * 0.4, wr * 0.4, wr):
            RV.append((x, y, road_h(x, y) + 0.03))
        if k:
            a = (k - 1) * 4
            RF += [(a + i, a + i + 1, a + i + 5, a + i + 4) for i in range(3)]
    mesh_from('road', RV, RF, ROAD)
    ruts, tracks = Soup(), Soup()
    for s in (-0.75, 0.75):
        for k in range(300):
            x = -300 + k * 2.0
            y0, y1 = s + 0.1 * math.sin(x * 0.2 + s), s + 0.1 * math.sin((x + 2) * 0.2 + s)
            ruts.face([(x, y0 - 0.1, road_h(x, y0) + 0.045), (x + 2, y1 - 0.1, road_h(x + 2, y1) + 0.045), (x + 2, y1 + 0.1, road_h(x + 2, y1) + 0.045), (x, y0 + 0.1, road_h(x, y0) + 0.045)])
    for k in range(600):
        x, y = rq.uniform(-200, 150), rq.uniform(-1.9, 1.9)
        L, w = rq.uniform(1, 4), rq.uniform(0.05, 0.14)
        tracks.face([(x, y, road_h(x, y) + 0.04), (x + L * 0.3, y + w, road_h(x, y) + 0.04), (x + L, y + w * 0.4, road_h(x + L, y) + 0.04)])
    ruts.build('ruts', RUT)
    tracks.build('tracks', ROAD_LT)
    patches(500, (-200, 200, -80, 80), ['#b7a66c', '#88874f', EARTH], 12, 1.5, 7, keep=lambda x, y: abs(y) > 2.8)
    for k in range(2500):
        x, y = rq.uniform(-120, 120), rq.choice((-1, 1)) * (2.4 + abs(rq.gauss(0, 3.5)))
        tufts(x, y, 3000 + k)
    # dense scrub and woods both sides; a clearing on the far side for the 'road' camera
    for k in range(2600):
        x, y = rq.uniform(-260, 260), rq.choice((-1, 1)) * rq.uniform(4.2, 140)
        if 6 < y < 60 and abs(x) < 40 and gauss2(x, y, 0, 30, 45, 30) > 0.4:
            if rq.random() < 0.9:
                continue
        if y < 0 and -14 < x < 14 and y > -16 and rq.random() < 0.85:   # keep the near side open in front of the 'road' camera
            continue
        r = rq.random()
        if r < 0.45:
            tree(x, y, rq.uniform(2.2, 4.5), rq.uniform(2.5, 6.5), 4000 + k)
        elif r < 0.75:
            bush(x, y, rq.uniform(0.8, 2.0), 4000 + k)
        elif r < 0.85:
            royal_palm(x, y, rq.uniform(12, 20), 4000 + k, L=3.9, n=10)
        else:
            grass(x, y, rq.uniform(0.8, 1.4), 4000 + k)
    for k in range(60):                                       # grass and palms in the clearing
        x, y = rq.uniform(-38, 38), rq.uniform(9, 55)
        grass(x, y, rq.uniform(0.7, 1.3), 6000 + k)
    for k, (x, y, h) in enumerate(((-16, 24, 17), (-9, 36, 19), (14, 30, 16), (24, 45, 20), (4, 52, 18), (-26, 48, 21))):
        royal_palm(x, y, h, 6100 + k)
    for k in range(4000):                                     # far forest on the hills
        x, y = rq.uniform(-1600, 1600), rq.uniform(130, 1500) * rq.choice((1, 1, 1, -1))
        if rq.random() < 0.5:
            x, y = rq.uniform(150, 1400), rq.uniform(-500, 500)
        if abs(y) < 12:
            continue
        z = road_h(x, y)
        r = rq.uniform(6, 14)
        FOL[k % 3].add((x, y, z + r * 0.4), r, (1.4, 1.3, 0.6), 7000 + k, jit=0.2)
    # verge dressing at the road's edges, thick
    for k in range(260):
        x = rq.uniform(-120, 160)
        y = rq.choice((-1, 1)) * rq.uniform(2.6, 4.5)
        if -6 < x < 6 and y < 0:
            continue
        (grass if k % 3 else bush)(x, y, rq.uniform(0.5, 1.1), 6500 + k)
    # the 'road' camera's foreground: grass at the lens, a branch overhanging the top-left, a tree trunk at the right edge
    for k, (x, y, s) in enumerate(((-2.6, -6.4, 1.1), (-1.4, -6.1, 0.9), (2.3, -6.2, 1.0), (3.4, -5.9, 0.8), (-3.6, -5.2, 0.8), (0.4, -5.6, 0.6))):
        grass(x, y, s, 6700 + k, blades=26)
    tree(-7.0, -8.0, 3.2, 4.2, 6800)
    tree(9.5, -6.5, 2.6, 4.5, 6801)
    cyl('fg_trunk', (6.2, -7.4, -0.2), (6.6, -7.2, 9.0), 0.35, 0.28, '#6f5d4b', n=8)
    for k in range(8):
        FOL[k % 3].add((5.4 + k * 0.7, -6.4 + 0.3 * math.sin(k), 6.6 + 0.4 * math.cos(k * 1.3)), rq.uniform(1.0, 1.6), (1.4, 1.2, 0.6), 6900 + k, jit=0.25)
    # the 'trail' camera's foreground: bushes and grass framing the road
    for k, (x, y, s) in enumerate(((-45, -3.4, 1.2), (-44, 3.2, 1.0), (-42.5, -3.0, 0.9), (-43, 4.2, 1.4))):
        grass(x, y, s, 7100 + k, blades=24)
    # the column: Rough Riders in two files walking east (+x), Roosevelt beside them; more behind them out of the frame
    SPEED = 0.82 if MOT_SEC else 1.25                         # (motion: the drawn stride, ~0.4 m a step, at ~2 steps a second)
    rq2 = random.Random(77)
    k = 0
    for i in range(20 if CAMN == 'road' else 0):
        for fy, x0 in ((0.35, 0.0), (1.55, 0.8)):
            x = 11.0 - i * 1.75 - x0 + rq2.uniform(-0.25, 0.25)
            walker(f'rider{k}', 'rider', x, fy + rq2.uniform(-0.12, 0.12), 90, SPEED, size=rq2.uniform(0.97, 1.03), phase=rq2.randint(0, 4))
            k += 1
    if CAMN == 'road':
        walker('roosevelt', 'roosevelt', -3.2, -0.95, 90, SPEED, phase=2)
    # the 'trail' column, further on: troopers of the 10th and Rough Riders walking away up the road, a Cuban guide ahead
    for i in range(16 if CAMN == 'trail' else 0):
        for fy in (-0.7, 0.75):
            x = -36.0 + i * 2.2 + rq2.uniform(-0.3, 0.3) + (0.9 if fy > 0 else 0)
            costume = 'buffalo' if (i // 4) % 2 == 0 else 'rider'
            walker(f'trail{i}_{fy > 0}', costume, x, fy + rq2.uniform(-0.15, 0.15), 90, 1.15, size=rq2.uniform(0.97, 1.03), phase=rq2.randint(0, 4))
    if CAMN == 'trail':
        walker('guide', 'mambi', 0.5, 0.0, 90, 1.15, phase=1)
    # dust hanging over the road (soft, thin), vultures overhead
    dm = FX['soft_mat']('dust', '#e8d9b6', '#c2ad86', alpha=0.28, shadows=False)
    puffs('dust', [(28, 0.6, 1.0, 1.6), (45, 0.4, 1.4, 2.2), (70, 0.2, 2.0, 3.0)], dm, seed=90)
    birds([(10, 60, 40, 20, 18, 0.5), (-30, 90, 55, 26, 22, 2.2), (60, 40, 48, 18, 16, 4.0), (150, 10, 60, 30, 20, 1.0), (200, -20, 50, 25, 19, 3.1)])
    cm = FX['soft_mat']('cloud', '#f8f2e2', '#b2c0c8', shadows=False)
    for k, (x, y, z, w, h) in enumerate(((-500, 2200, 700, 900, 320), (700, 2600, 900, 1200, 380), (2200, 900, 800, 900, 300), (2600, -400, 900, 1100, 360),
                                         (200, 3400, 1100, 1500, 420), (1800, 2400, 1000, 900, 300))):
        FX['cloud'](f'cloud{k}', (x, y, z), w, h, cm, seed=20 + k)
    FX['bank']('cloudbank', (0, 5000, 500), 9000, cm, seed=3, n=6, height=700)
    CAMS['road'] = (32, (-1.8, -6.6, road_h(-1.8, -6.6) + 1.1), (-1.6, 2.0, 2.05), 7.0, 4.0)
    CAMS['trail'] = (45, (-47.0, 0.3, 1.55), (20.0, 0.6, 3.6), 14.0, 4.0)
    ZONE_RULES.update({ROAD: (0.12, 0.12, None, 1.0), ROAD_LT: (0.05, 0.2, None, 1.0), RUT: (0.05, 0.2, None, 1.0), GRASS: (0.16, 0.05, None, 1.0)})


# ================================================================ HILLS: Kettle Hill and San Juan Heights
def build_hills():
    global Hgt
    GRASS, GRASS_LT, EARTH = '#a8995a', '#c2b077', '#a88b5c'
    BH = (-230.0, 380.0)                                      # the San Juan blockhouse

    def hills_h(x, y):
        z = 30.0 * math.exp(-(x / 95) ** 2 - ((y - 125) / 105) ** 2)            # Kettle Hill
        z += 4.0 * math.exp(-((x - 30) / 60) ** 2 - ((y - 40) / 50) ** 2)
        z += 56.0 * math.exp(-(((x - BH[0]) * 0.8 + (y - BH[1]) * 0.6) / 260) ** 2 - ((-(x - BH[0]) * 0.6 + (y - BH[1]) * 0.8) / 70) ** 2)   # San Juan ridge
        z -= 3.0 * gauss2(x, y, -140, 230, 30, 22)            # the pond's hollow
        z += 0.5 * math.sin(x * 0.11 + 0.4) * math.sin(y * 0.09) + 0.25 * math.sin(x * 0.31) * math.sin(y * 0.27 + 1.0)
        z += 260 * gauss2(x, y, -700, 1500, 700, 300) + 420 * gauss2(x, y, 400, 1900, 900, 350) + 180 * gauss2(x, y, -1500, 1000, 500, 300) \
            + 120 * gauss2(x, y, 700, 700, 300, 250) + 520 * gauss2(x, y, -2000, 2600, 1200, 400) + 60 * gauss2(x, y, 260, -80, 120, 90)
        z -= 2.5 * gauss2(x, y, -60, -120, 400, 25)           # the river's shallow valley behind
        return z

    Hgt = hills_h
    globals()['Hgt'] = hills_h
    xs = sym([(80, 2), (250, 5), (700, 15), (3000, 100)])
    ys = sym([(60, 2), (220, 4), (500, 10), (1200, 30), (3500, 150)])
    ground_nu('terrain', xs, ys, hills_h, GRASS)
    rq = random.Random(9)
    patches(900, (-500, 300, -150, 600), ['#a4975b', GRASS_LT, '#8f8d52', '#c3ad73'], 21, 3, 14)
    box('pond', -175, 205, Hgt(-140, 230) + 0.9, -105, 255, Hgt(-140, 230) + 1.0, '#6c8f9a')
    # Kettle Hill's top: the great iron kettle, a ranch shed, the Spanish trench along the crest
    KT = (7.5, 129.0)
    kz = hills_h(*KT)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1.0)
    kt = bpy.context.active_object
    kt.name = 'kettle'
    for v in kt.data.vertices:
        if v.co.z > 0:
            v.co.z = 0.0
        v.co = Vector((v.co.x * 1.6, v.co.y * 1.6, v.co.z * 1.1))
    kt.location = (KT[0], KT[1], kz + 1.35)
    kt.data.materials.append(mat('#2a2826'))
    cyl('kettle_rim', (KT[0], KT[1], kz + 1.3), (KT[0], KT[1], kz + 1.45), 1.68, 1.68, '#3a3633', n=16)
    box('kettle_base', KT[0] - 1.3, KT[1] - 1.3, kz - 0.5, KT[0] + 1.3, KT[1] + 1.3, kz + 0.45, '#8a7c6a')
    box('ranch_walls', -22, 118, hills_h(-18, 122) - 0.5, -12, 126, hills_h(-18, 122) + 3.2, '#c2ae8c')
    prism('ranch_roof', [(-22.6, hills_h(-18, 122) + 3.0), (-11.4, hills_h(-18, 122) + 3.0), (-17, hills_h(-18, 122) + 5.0)], 117.4, 126.6, '#8f8a80')
    trench = Soup()
    for k in range(40):
        a = -0.9 + k * 0.045
        x, y = 70 * math.sin(a) + 5, 125 + 58 * math.cos(a) - 70
        x2, y2 = 70 * math.sin(a + 0.045) + 5, 125 + 58 * math.cos(a + 0.045) - 70
        for (px, py) in ((x, y),):
            pass
        trench.face([(x, y, hills_h(x, y) + 0.05), (x2, y2, hills_h(x2, y2) + 0.05), (x2, y2 + 1.6, hills_h(x2, y2 + 1.6) + 0.7), (x, y + 1.6, hills_h(x, y + 1.6) + 0.7)])
    # (the parapet: a low ridge of fresh earth along the crest)
    trench.build('kettle_parapet', EARTH)
    # San Juan blockhouse: masonry, loopholes, a red-tiled hip roof; the trench zigzag below it; wire fences on the slope
    bz = hills_h(*BH)
    box('blockhouse', BH[0] - 7, BH[1] - 5.5, bz - 1, BH[0] + 7, BH[1] + 5.5, bz + 5.0, '#cbb89a')
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in ((BH[0] - 8.0, BH[1] - 6.5, bz + 5.0), (BH[0] + 8.0, BH[1] - 6.5, bz + 5.0), (BH[0] + 8.0, BH[1] + 6.5, bz + 5.0),
                                    (BH[0] - 8.0, BH[1] + 6.5, bz + 5.0), (BH[0] - 2.0, BH[1], bz + 9.2), (BH[0] + 2.0, BH[1], bz + 9.2))]
    for f in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)):
        bm.faces.new([vs[i] for i in f])
    CG['obj_from_bm']('blockhouse_roof', bm, '#b4513a')
    lo = Soup()
    for i in range(6):
        lo.box(-0.2, -0.05, 2.6, 0.2, 0.05, 3.1, 0.0, (BH[0] - 5.0 + i * 2.0, BH[1] - 5.53, bz))
    lo.build('loopholes', '#2e2a26')
    zz = Soup()
    pts = []
    for k in range(16):
        t = k / 15
        x = BH[0] - 120 + 240 * t
        y = BH[1] - 40 + 90 * t + (8 if k % 2 else -8) - 50 * (t - 0.5) ** 2
        pts.append((x, y))
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        for off, h in ((0.0, 0.1), (2.2, 0.9)):
            pass
        zz.face([(ax, ay, Hgt(ax, ay) + 0.1), (bx, by, Hgt(bx, by) + 0.1), (bx, by - 2.5, Hgt(bx, by - 2.5) + 0.9), (ax, ay - 2.5, Hgt(ax, ay - 2.5) + 0.9)])
    zz.build('sj_trench', '#9c7a52')
    fence = Soup()

    def fence_line(p0, p1, step=3.0, broken=()):
        p0, p1 = Vector(p0), Vector(p1)
        n = int((p1 - p0).length / step)
        tops = []
        for i in range(n + 1):
            q = p0 + (p1 - p0) * (i / n)
            z = Hgt(q.x, q.y)
            fence.tube((q.x, q.y, z - 0.1), (q.x + 0.03, q.y, z + 1.25), 0.05, n=4)
            tops.append(Vector((q.x, q.y, z)))
        for i in range(n):
            if i in broken:
                continue
            for hz in (0.45, 0.8, 1.15):
                a, b = tops[i] + Vector((0, 0, hz)), tops[i + 1] + Vector((0, 0, hz - 0.05))
                fence.tube(a, b, 0.008, n=3)
    fence_line((-60, 14), (60, 22), broken=(17, 18, 21, 22))
    fence_line((-50, 62), (40, 70), step=3.5, broken=(10, 11))
    for k in range(5):
        fence_line((BH[0] - 100 + k * 45, BH[1] - 80 + k * 12), (BH[0] - 70 + k * 45, BH[1] - 76 + k * 12), step=3.0)
    fence.build('fences', '#4a4038')
    # tall guinea grass on the slope, thinned along the climbers' lanes; tufts; scattered trees; palms and woods by the river
    for k in range(4200):
        x, y = rq.uniform(-90, 90), rq.uniform(-40, 115)
        if -30 < x < 30 and -20 < y < 60 and rq.random() < 0.55:
            continue
        grass(x, y, rq.uniform(0.6, 1.1), 10000 + k, blades=12, spread=0.25)
    for k in range(9000):
        x, y = rq.uniform(-60, 60), rq.uniform(-35, 120)
        tufts(x, y, 15000 + k)
    for k in range(500):                                      # low green-brown clumps among the gold
        x, y = rq.uniform(-60, 60), rq.uniform(-30, 110)
        BUSH[k % 3].add((x, y, hills_h(x, y) + 0.1), rq.uniform(0.12, 0.3), (1.4, 1.2, 0.6), 16000 + k, sub=1, jit=0.25)
    for k in range(240):
        x, y = rq.uniform(-500, 400), rq.uniform(-200, 700)
        if math.hypot(x / 95, (y - 110) / 115) < 1.0 or (abs(x) < 40 and y < 40):
            continue
        tree(x, y, rq.uniform(2.5, 5.0), rq.uniform(3, 6), 20000 + k, flat=0.75)
    for k in range(160):                                      # the river's trees behind, and the woods in the hollow
        x, y = rq.uniform(-600, 500), -120 + rq.gauss(0, 18)
        if abs(x - 10) < 40 and y > -140:
            continue
        tree(x, y, rq.uniform(3.5, 6), rq.uniform(4, 8), 21000 + k)
    for k in range(120):
        x, y = rq.uniform(-260, -70), rq.uniform(150, 300)
        if math.hypot(x + 140, y - 230) < 40:
            continue
        if k % 3:
            tree(x, y, rq.uniform(3, 5), rq.uniform(3, 6), 21100 + k)
        else:
            royal_palm(x, y, rq.uniform(14, 19), 21100 + k)
    for k, (x, y, h) in enumerate(((-55, 20, 17), (-62, 34, 19), (58, 10, 16), (66, 30, 18), (-80, -30, 20), (80, -25, 17), (-36, -45, 18), (40, -50, 19))):
        royal_palm(x, y, h, 21500 + k)
    for k in range(1600):                                     # far forest toward Santiago
        x, y = rq.uniform(-2600, 1500), rq.uniform(500, 2600)
        if math.hypot((x - BH[0]) / 300, (y - BH[1]) / 120) < 1:
            continue
        z = hills_h(x, y)
        r = rq.uniform(6, 16)
        FOL[k % 3].add((x, y, z + r * 0.3), r, (1.4, 1.3, 0.55), 22000 + k, jit=0.2)
    # the observation balloon on its tether, over the trees left of the hill
    BAL = Vector((-150.0, 255.0, 105.0))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=7.0, location=BAL)
    bpy.context.active_object.name = 'balloon'
    bpy.context.active_object.data.materials.append(mat('#b9ab84'))
    for p in bpy.context.active_object.data.polygons:
        p.use_smooth = True
    net = Soup()
    for k in range(10):
        a = 6.283 * k / 10
        net.tube(BAL + Vector((6.9 * math.cos(a), 6.9 * math.sin(a), -1.5)), BAL + Vector((0.5 * math.cos(a), 0.5 * math.sin(a), -12.0)), 0.04, n=3)
    net.box(-0.8, -0.8, -13.4, 0.8, 0.8, -12.0, 0.0, tuple(BAL))
    gnd = Vector((-120.0, 215.0, hills_h(-120, 215)))
    for k in range(20):
        a, b = BAL + Vector((0, 0, -13.4)) + (gnd - BAL - Vector((0, 0, -13.4))) * (k / 20), BAL + Vector((0, 0, -13.4)) + (gnd - BAL - Vector((0, 0, -13.4))) * ((k + 1) / 20)
        sag = lambda u: -6.0 * math.sin(math.pi * u)
        net.tube(a + Vector((0, 0, sag(k / 20))), b + Vector((0, 0, sag((k + 1) / 20))), 0.06, n=3)
    net.build('balloon_net', '#4a4038')
    # smoke: white shell bursts over the heights, a haze of smoke drifting along their foot, the battery's smoke far back
    gm = FX['soft_mat']('gunsmoke', '#f3efe6', '#a9abb0', alpha=0.7, shadows=False)
    puffs('burst', [(BH[0] + 40, BH[1] - 20, bz + 30, 6), (BH[0] - 60, BH[1] - 5, bz + 24, 5), (BH[0] + 110, BH[1] - 60, 50, 5.5), (BH[0] - 20, BH[1] - 40, bz + 40, 4)], gm, seed=70)
    hm = FX['soft_mat']('haze_smoke', '#ebe6da', '#b1aea8', alpha=0.45, shadows=False)
    PLUMES.append(FX['Plume']('heights_smoke', (BH[0] + 80, BH[1] - 70, Hgt(BH[0] + 80, BH[1] - 70) + 2), hm, n=14, r0=3.0, r1=16.0, rise=25.0, drift=(-70.0, 10.0, 0.0), life=14.0, seed=8))
    PLUMES.append(FX['Plume']('heights_smoke2', (BH[0] - 40, BH[1] - 60, Hgt(BH[0] - 40, BH[1] - 60) + 2), hm, n=12, r0=3.0, r1=14.0, rise=22.0, drift=(-60.0, 5.0, 0.0), life=13.0, seed=9))
    PLUMES.append(FX['Plume']('grass_fire', (70, 160, Hgt(70, 160) + 1), hm, n=10, r0=1.5, r1=8.0, rise=30.0, drift=(-40.0, 10.0, 0.0), life=10.0, seed=10))
    birds([(-60, 200, 70, 30, 20, 0.5), (-100, 260, 85, 24, 18, 2.0), (60, 220, 60, 26, 22, 3.8), (-180, 300, 95, 34, 25, 1.3)])
    cm = FX['soft_mat']('cloud', '#f8f2e2', '#b4c1c8', shadows=False)
    FX['bank']('cloudbank', (-800, 5200, 420), 12000, cm, seed=4, n=8, height=800)
    for k, (x, y, z, w, h) in enumerate(((-2400, 3800, 900, 1300, 380), (-1200, 4200, 1100, 1200, 340), (-3600, 3000, 1000, 1500, 420),
                                         (1800, 3600, 1000, 1200, 360), (-1000, -3500, 1000, 1500, 400), (2200, -2600, 1100, 1300, 380))):
        FX['cloud'](f'cloud{k}', (x, y, z), w, h, cm, seed=30 + k)
    # --- the climb: Rough Riders and 9th/10th Cavalry troopers mixed, going up the slope away from the lens
    rq2 = random.Random(1901)
    LINE = []
    for k in range(44):
        x = rq2.uniform(-20, 24)
        y = rq2.uniform(-4, 42) + 0.015 * x * x
        if any(math.hypot(x - a, y - b) < 2.6 for a, b, _ in LINE):
            continue
        LINE.append((x, y, 'buffalo' if rq2.random() < 0.55 else 'rider'))
    for k, (x, y, cos) in enumerate(LINE):
        walker(f'climb{k}', cos, x, y, rq2.uniform(-12, 8), 0.85 + rq2.uniform(-0.08, 0.1), size=rq2.uniform(0.97, 1.04), phase=rq2.randint(0, 4))
    walker('roosevelt', 'roosevelt', 0.6, -8.0, -4.0, 0.92, phase=1)
    for k, (x, y) in enumerate(((3.0, -11.0), (-7.0, -12.5), (7.5, -9.5))):     # the nearest few, just ahead of the camera
        walker(f'near{k}', ['buffalo', 'rider', 'buffalo'][k], x, y, rq2.uniform(-6, 6), 0.9, phase=k + 2)
    # --- the top: Roosevelt waving his hat, troopers on the crest looking across at the blockhouse; a flag planted
    CC = Vector((14.0, 112.0, 0))                             # the 'crest' camera, a few paces below the top on the hill's east side
    CC.z = hills_h(CC.x, CC.y) + 1.5
    LOOKC = Vector((BH[0] + 10, BH[1] - 10, bz + 3.0))
    dvec = (LOOKC - CC).to_2d().normalized()
    rgt = Vector((dvec.y, -dvec.x))

    def at(fwd, side):
        p = CC.to_2d() + dvec * fwd + rgt * side
        return p.x, p.y
    bea = math.degrees(math.atan2(dvec.x, dvec.y))
    x, y = at(6.5, -0.6)
    posed('roosevelt_top', 'roosevelt', 'pa2', x, y, bea)
    x, y = at(9.0, 2.6)
    posed('buffalo_aim', 'buffalo', 'pa2', x, y, bea, at=(BH[0] - 80, BH[1] + 20, bz))
    x, y = at(5.0, 3.6)
    stander('rider_top0', 'rider', x, y, bea + 10, k=0.4)
    x, y = at(11.0, -4.0)
    stander('buffalo_top0', 'buffalo', x, y, bea - 5, k=1.4)
    x, y = at(13.5, 0.8)
    stander('rider_top1', 'rider', x, y, bea + 15, k=2.2)
    x, y = at(3.6, -3.2)
    posed('buffalo_top1', 'buffalo', 'pa1', x, y, bea - 30, at=LOOKC)
    fx_, fy_ = at(7.6, -2.6)
    fz = hills_h(fx_, fy_)
    cyl('flagstaff', (fx_, fy_, fz - 0.3), (fx_, fy_, fz + 3.6), 0.03, 0.025, '#6b5442', n=6)
    flag('us_flag', bpy.data.images.load(os.path.join(EP1, 'assets', 'us_flag_45.png')), 1.6, 0.85, (fx_ + 0.02, fy_, fz + 3.55),
         math.radians(bea + 90 + 160), wave=0.07, phase=4.0)
    for k in range(60):
        x, y = at(rq.uniform(1, 16), rq.uniform(-8, 8))
        tufts(x, y, 30000 + k)
    for k, (fw, sd, s) in enumerate(((1.6, -2.4, 0.9), (2.2, 2.8, 1.0), (1.2, 0.8, 0.6), (2.8, -5.0, 1.1))):
        x, y = at(fw, sd)
        grass(x, y, s, 30500 + k, blades=20)
    # cameras: the climb from behind and below; the top
    CZ = hills_h(4.0, -19.0)
    CAMS['climb'] = (35, (4.0, -19.0, CZ + 1.25), (-2.0, 60.0, 11.5), 14.0, 5.6)
    CAMS['crest'] = (35, tuple(CC), tuple(LOOKC + Vector((0, 0, 12.0))), 7.0, 5.6)
    ZONE_RULES.update({GRASS: (0.24, 0.12, None, 1.0), GRASS_LT: (0.1, 0.2, None, 1.0), '#cbb89a': (0.12, 0.9, 0.4, 0.86), '#b4513a': (0.12, 0.9, 0.3, 0.86)})


def charge_state(u):
    """the climb at u = 0..1: a slow push up the slope behind the line, rising a little, the aim lifting toward the top"""
    e = smoother(u)
    x, y = 4.0 - 1.0 * e, -19.0 + 6.5 * e
    pos = (x, y, Hgt(x, y) + 1.25 + 0.5 * e)
    look = (-2.0 - 1.0 * e, 60.0 + 6 * e, 11.5 + 2.0 * e)
    return pos, look, 35.0, 14.0 - 1.5 * e, 5.6


# ================================================================ WARD: the fever ward in the rain
def build_ward():
    global Hgt
    MUD, MUD_DK, CANVAS, CANVAS_DK, POLE, BOARD = '#5f5a44', '#4a4637', '#a9a98a', '#8c8d70', '#5b4330', '#4b3a2c'

    def ward_h(x, y):
        inside = abs(x) < 3.4 and -0.5 < y < 22.5
        z = 0.0 if inside else 0.08 * math.sin(x * 0.7) * math.sin(y * 0.5) + 0.05 * sstep(4, 8, abs(x))
        z += 30 * gauss2(x, y, -80, 160, 120, 60) + 45 * gauss2(x, y, 90, 220, 140, 70) + 4 * sstep(40, 90, abs(x))
        return z

    Hgt = ward_h
    globals()['Hgt'] = ward_h
    xs = sym([(10, 0.5), (60, 2), (300, 10), (1200, 60)])
    ys = [y for y in sym([(40, 0.5), (120, 3), (600, 15), (1500, 80)]) if y > -200]
    ground_nu('terrain', xs, ys, ward_h, MUD)
    rq = random.Random(11)
    patches(300, (-40, 40, -20, 60), ['#647a4a', '#56693f', MUD_DK], 31, 1.0, 4, keep=lambda x, y: not (abs(x) < 3.3 and -0.3 < y < 22.3), lift=0.02)
    # puddles: dark glossy shapes, inside by the aisle and outside
    pud = Soup()
    for k, (x, y, r) in enumerate(((0.95, 5.0, 0.45), (-1.0, 12.5, 0.35), (0.7, 17.0, 0.3), (-0.6, 2.2, 0.3), (4.5, 3.0, 1.2), (-5.0, 9.0, 1.6), (5.4, 15.0, 1.0),
                                   (-4.2, 20.0, 1.3), (0.0, 24.5, 1.8), (6.0, 26.0, 1.4))):
        n = 9
        c = (x, y, Hgt(x, y) + 0.012)
        pts = [(x + r * (1 + 0.3 * math.sin(i * 2.1 + k)) * math.cos(6.283 * i / n), y + 0.7 * r * (1 + 0.3 * math.cos(i * 1.7 + k)) * math.sin(6.283 * i / n)) for i in range(n)]
        for i in range(n):
            pud.face([c, (pts[i][0], pts[i][1], c[2]), (pts[(i + 1) % n][0], pts[(i + 1) % n][1], c[2])])
    pob = pud.build('puddles', '#39403e')
    pm = bpy.data.materials.new('puddle')
    pm.use_nodes = True
    b = pm.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin('#3a4241')
    b.inputs['Roughness'].default_value = 0.05
    b.inputs['Specular IOR Level'].default_value = 0.6
    pob.data.materials[0] = pm
    sc.eevee.use_ssr = True
    # the tent: poles down the aisle, the ridge pole, eave rails, the roof canvas sagging between the poles, rolled walls
    W, L, EAVE, RIDGE = 3.2, 22.0, 1.75, 4.3
    poles = Soup()
    for y in (0.0, 5.5, 11.0, 16.5, 22.0):
        poles.tube((0, y, -0.1), (0, y, RIDGE + 0.25), 0.07, n=6)
        for s in (-1, 1):
            poles.tube((s * W, y, -0.1), (s * W, y, EAVE + 0.05), 0.05, n=5)
    poles.tube((0, -0.3, RIDGE), (0, L + 0.3, RIDGE), 0.06, n=6)
    for s in (-1, 1):
        poles.tube((s * W, -0.3, EAVE), (s * W, L + 0.3, EAVE), 0.045, n=5)
    for y in (2.75, 8.25, 13.75, 19.25):                      # rafters
        for s in (-1, 1):
            poles.tube((0, y, RIDGE - 0.05), (s * W, y, EAVE + 0.02), 0.035, n=4)
    poles.build('tent_poles', POLE)
    rv, rf = [], []
    NY, NX = 88, 12
    for j in range(NY + 1):
        y = -0.6 + (L + 1.2) * j / NY
        sag = 0.12 * abs(math.sin(math.pi * y / 5.5))
        for i in range(NX + 1):
            u = -1 + 2 * i / NX
            x = u * (W + 0.35)
            z = RIDGE - (RIDGE - EAVE) * abs(u) * (W + 0.35) / W - sag * (1 - abs(u)) * math.sin(math.pi * abs(u)) * 2
            if abs(u) > 0.98:
                z -= 0.12
            rv.append((x, y, z + 0.06))
        if j:
            a = (j - 1) * (NX + 1)
            rf += [(a + i, a + i + 1, a + NX + 2 + i, a + NX + 1 + i) for i in range(NX)]
    roof = mesh_from('tent_roof', rv, rf, CANVAS)
    cm_ = bpy.data.materials.new('canvas_lit')                # light through the canvas: a faint glow of its own colour
    cm_.use_nodes = True
    b = cm_.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(CANVAS)
    b.inputs['Roughness'].default_value = 1.0
    b.inputs['Specular IOR Level'].default_value = 0.0
    b.inputs['Emission Color'].default_value = lin('#b9b48c')
    b.inputs['Emission Strength'].default_value = 0.22
    cm_.use_backface_culling = False
    roof.data.materials[0] = cm_
    for p in roof.data.polygons:
        p.use_smooth = True
    # seams on the canvas, darker stripes running down the slope
    seams = Soup()
    for y in [0.9 + 1.1 * k for k in range(20)]:
        for s in (-1, 1):
            seams.face([(0, y - 0.03, RIDGE + 0.02), (0, y + 0.03, RIDGE + 0.02), (s * (W + 0.3), y + 0.03, EAVE - 0.02), (s * (W + 0.3), y - 0.03, EAVE - 0.02)])
    seams.build('canvas_seams', CANVAS_DK)
    rolls = Soup()
    for s in (-1, 1):                                         # the walls rolled up under the eaves, tied with cord
        rolls.tube((s * (W + 0.2), -0.4, EAVE - 0.05), (s * (W + 0.2), L + 0.4, EAVE - 0.05), 0.14, n=8)
    rolls.build('wall_rolls', '#bdbb9c')
    ties = Soup()
    for y in [0.6 + 1.8 * k for k in range(12)]:
        for s in (-1, 1):
            ties.tube((s * (W + 0.05), y, EAVE + 0.1), (s * (W + 0.36), y, EAVE - 0.22), 0.012, n=3)
    ties.build('ties', '#8a7552')
    # the far end: flaps drawn back to the poles; a doorway framed in canvas
    for s in (-1, 1):
        mesh_from(f'flap{s}', [(s * 0.35, L + 0.05, 0.0), (s * W, L + 0.05, 0.0), (s * W, L + 0.05, EAVE), (s * 0.35, L + 0.05, RIDGE - 0.4 - 0.4)],
                  [(0, 1, 2, 3)], CANVAS_DK).data.materials[0] = cm_
    # guy ropes and stakes outside
    gr = Soup()
    for y in (0.0, 5.5, 11.0, 16.5, 22.0):
        for s in (-1, 1):
            gr.tube((s * W, y, EAVE), (s * (W + 2.6), y, 0.0), 0.012, n=3)
            gr.tube((s * (W + 2.6), y, -0.1), (s * (W + 2.6), y, 0.35), 0.035, n=4)
    gr.build('guys', '#8a7552')
    # the floor: duckboards down the aisle, mud under the cots
    db = Soup()
    for k in range(int(L / 0.32)):
        y = 0.2 + k * 0.32
        db.box(-0.72, y, 0.0, 0.72, y + 0.24, 0.07)
    for x in (-0.6, 0.0, 0.6):
        db.box(x - 0.04, 0.1, -0.02, x + 0.04, L - 0.1, 0.02)
    db.build('duckboards', BOARD)
    # the cots: wooden frames, canvas, pillows, blankets over the sick men's shapes; a few empty, one blanket thrown back
    frames, canv, pillows, blank, blank2, heads = Soup(), Soup(), Soup(), Lumps(), Lumps(), Lumps()
    COTY = [1.6 + 2.85 * k for k in range(7)]
    DRAWN_COTS = {(1, 2), (1, 3)} if CAMN == 'cots' else set()
    for s in (-1, 1):
        for k, y in enumerate(COTY):
            if (s, k) in DRAWN_COTS:
                continue
            x0, x1 = s * 1.0, s * 2.95
            xa, xb = min(x0, x1), max(x0, x1)
            for yy in (y - 0.36, y + 0.36):
                frames.box(xa, yy - 0.03, 0.38, xb, yy + 0.03, 0.45)
            for xx in (xa + 0.05, xb - 0.05):
                for yy in (y - 0.36, y + 0.36):
                    frames.box(xx - 0.03, yy - 0.03, 0.0, xx + 0.03, yy + 0.03, 0.42)
            canv.box(xa, y - 0.34, 0.42, xb, y + 0.34, 0.46)
            hx = s * 2.65                                     # head at the wall
            pillows.box(hx - 0.2, y - 0.26, 0.46, hx + 0.2, y + 0.26, 0.58)
            if (s, k) in DRAWN_COTS:                          # this cot is a drawn card (c_cots da2) in the 'cots' shot
                continue
            occupied = not ((s, k) in ((1, 1), (-1, 5)))
            if occupied:
                rq3 = random.Random(s * 10 + k)
                body = [(s * 2.15, 0.13, 0.28), (s * 1.75, 0.12, 0.26), (s * 1.35, 0.1, 0.22)]
                for j, (bx, bh, br) in enumerate(body):
                    (blank if (k + s) % 3 else blank2).add((bx, y + rq3.uniform(-0.05, 0.05), 0.46 + bh * 0.6), br, (1.3, 1.25, bh / br), 400 + s * 50 + k * 5 + j, sub=2, jit=0.08)
                heads.add((s * 2.5, y + rq3.uniform(-0.05, 0.05), 0.68), 0.11, (1.0, 0.9, 0.85), 600 + s * 50 + k, sub=2, jit=0.05)
                blank.add((s * 1.05, y, 0.36), 0.16, (0.4, 2.2, 0.9), 700 + s * 50 + k, sub=1, jit=0.1)   # the blanket's fold hanging at the foot
            else:
                (blank2 if k % 2 else blank).add((s * 1.3, y, 0.5), 0.2, (1.6, 1.6, 0.25), 800 + k, sub=1)
    frames.build('cot_frames', '#6a5038')
    canv.build('cot_canvas', '#c9c3ab')
    pillows.build('pillows', '#e6e3d6')
    blank.build('blankets', '#6b6b48')
    blank2.build('blankets_grey', '#7d7f78')
    heads.build('heads', '#c9a486')
    # mosquito bars tied up in bundles over each cot
    net = Lumps()
    for s in (-1, 1):
        for k, y in enumerate(COTY):
            net.add((s * 2.4, y, 2.3), 0.15, (0.7, 0.7, 2.6), 900 + s * 20 + k, sub=2, jit=0.3)
    nob = net.build('net_bundles', '#d6d3c4')
    # crates, bottles, basins and buckets down the aisle and at the cots' feet; a table at the far end
    crates, bottles, basins, buckets = Soup(), Soup(), Soup(), Soup()

    def bucket(x, y, z=0.0):
        buckets.tube((x, y, z), (x, y, z + 0.34), 0.15, n=10, r1=0.18)
        buckets.tube((x, y, z + 0.3), (x, y, z + 0.33), 0.185, n=10)
    for (x, y) in ((0.45, 6.5), (-0.5, 13.0), (0.4, 19.6)):
        crates.box(x - 0.3, y - 0.25, 0.07, x + 0.3, y + 0.25, 0.55)
        basins.tube((x, y, 0.55), (x, y, 0.68), 0.17, n=12, r1=0.23)
        for j in range(3):
            bx_, by_ = x - 0.18 + j * 0.15, y + 0.12
            bottles.tube((bx_, by_, 0.55), (bx_, by_, 0.78), 0.035, n=6)
            bottles.tube((bx_, by_, 0.78), (bx_, by_, 0.86), 0.012, n=4)
    bucket(-0.4, 4.0, 0.07)
    bucket(0.5, 10.0, 0.07)
    bucket(-1.3, 16.0)
    crates.box(-1.0, L - 1.3, 0.0, 1.0, L - 0.6, 0.8)
    for j in range(6):
        bx_, by_ = -0.7 + j * 0.25, L - 0.95
        bottles.tube((bx_, by_, 0.8), (bx_, by_, 1.06 + 0.04 * (j % 2)), 0.04, n=6)
        bottles.tube((bx_, by_, 1.06), (bx_, by_, 1.14 + 0.04 * (j % 2)), 0.014, n=4)
    basins.tube((0.55, L - 0.95, 0.8), (0.55, L - 0.95, 0.95), 0.2, n=12, r1=0.26)
    crates.build('crates', '#8b7552')
    bottles.build('bottles', '#6e3b1e')
    basins.build('basins', '#a9b8bb')
    buckets.build('buckets', '#7b5b3c')
    # a lantern hanging from the ridge (unlit: it is day)
    for y in (8.25, 16.5):
        cyl(f'lantern{y}', (0.12, y, RIDGE - 0.95), (0.12, y, RIDGE - 0.65), 0.09, 0.07, '#3a3532', n=8)
    # outside: other ward tents in the rain, palms, the jungle edge, the hills under cloud
    for k, (x, y, yaw) in enumerate(((-14.0, 10.0, 0.0), (14.5, 4.0, 0.05), (-15.0, 34.0, 0.0), (12.0, 36.0, -0.04), (-2.0, 42.0, 1.57))):
        ca, sa = math.cos(yaw), math.sin(yaw)

        def T(px, py, pz):
            return (x + px * ca - py * sa, y + px * sa + py * ca, pz)
        Lt = 14.0
        mesh_from(f'tent{k}_roof', [T(-3.3, 0, 1.7), T(0, 0, 4.2), T(3.3, 0, 1.7), T(-3.3, Lt, 1.7), T(0, Lt, 4.2), T(3.3, Lt, 1.7)],
                  [(0, 1, 4, 3), (1, 2, 5, 4), (0, 3, 4, 1)], CANVAS_DK)
        mesh_from(f'tent{k}_walls', [T(-3.3, 0, 0), T(3.3, 0, 0), T(3.3, 0, 1.7), T(-3.3, 0, 1.7), T(-3.3, Lt, 0), T(3.3, Lt, 0), T(3.3, Lt, 1.7), T(-3.3, Lt, 1.7)],
                  [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2)], '#8f8f74')
        mesh_from(f'tent{k}_gable', [T(-3.3, -0.01, 1.7), T(3.3, -0.01, 1.7), T(0, -0.01, 4.2)], [(0, 1, 2)], '#8f8f74')
    for k in range(70):
        x, y = rq.uniform(-60, 60), rq.uniform(-30, 120)
        if abs(x) < 22 and -8 < y < 50:
            continue
        if rq.random() < 0.5:
            royal_palm(x, y, rq.uniform(12, 20), 8000 + k)
        else:
            tree(x, y, rq.uniform(3, 5.5), rq.uniform(3, 6), 8000 + k)
    for k in range(500):
        x, y = rq.uniform(-160, 160), rq.uniform(60, 260)
        FOL[k % 3].add((x, y, Hgt(x, y) + 3), rq.uniform(4, 8), (1.4, 1.3, 0.8), 8500 + k, jit=0.2)
    for k in range(300):
        x, y = rq.uniform(-30, 30), rq.uniform(-10, 50)
        if abs(x) < 4.6 and -1.5 < y < 23.5:
            continue
        (grass if k % 2 else tufts)(x, y, *((rq.uniform(0.5, 0.9), 8900 + k) if k % 2 else (8900 + k,)))
    # rain: fine slanted streaks everywhere outside the tent, and drips off the eaves
    rain = Soup()
    for k in range(9000):
        x, y = rq.uniform(-30, 30), rq.uniform(-12, 60)
        if abs(x) < W + 0.4 and -0.8 < y < L + 0.6:
            continue
        z = rq.uniform(0, 14)
        Lr = rq.uniform(0.45, 0.9)
        w = 0.009 + 0.0006 * math.hypot(x, y - 5)
        rain.face([(x - w, y, z), (x + w, y, z), (x + w + 0.08, y + 0.03, z + Lr), (x - w + 0.08, y + 0.03, z + Lr)])
    for k in range(240 if not MOT_SEC else 0):
        s = rq.choice((-1, 1))
        y = rq.uniform(-0.4, L + 0.4)
        z = rq.uniform(0.2, EAVE - 0.3)
        rain.face([(s * (W + 0.45) - 0.006, y, z), (s * (W + 0.45) + 0.006, y, z), (s * (W + 0.45) + 0.006, y, z + 0.5), (s * (W + 0.45) - 0.006, y, z + 0.5)])
    rob = rain.build('rain', '#dfe4e2')
    rm = bpy.data.materials.new('rain_streak')
    rm.use_nodes = True
    nt = rm.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = lin('#e3e8e6')
    em.inputs['Strength'].default_value = 0.55
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    mx.inputs['Fac'].default_value = 0.62
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], [n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL'][0].inputs['Surface'])
    rm.blend_method = 'BLEND'
    rm.shadow_method = 'NONE'
    rm.use_backface_culling = False
    rob.data.materials[0] = rm
    # low cloud over everything
    cm = FX['soft_mat']('cloud', '#aab0a6', '#6e756f', shadows=False)
    FX['bank']('cloudbank', (0, 900, 140), 3000, cm, seed=5, n=9, height=260)
    for k, (x, y, z, w, h) in enumerate(((-300, 600, 160, 500, 140), (250, 500, 140, 420, 120), (0, 1100, 200, 700, 180))):
        FX['cloud'](f'cloud{k}', (x, y, z), w, h, cm, seed=40 + k)
    # the orderly in the aisle with his bucket (a placeholder card until he is drawn)
    # the orderly (c_orderly): down the aisle carrying a basin in 'ward'; bending to offer a sick man a cup in 'cots'
    CAMS['ward'] = (24, (0.6, -1.6, 1.5), (0.05, 20.0, 1.25), 9.0, 5.6)
    CAMS['cots'] = (28, (-2.45, 8.72, 1.25), (3.0, 8.6, 0.78), 3.4, 4.0)
    cp = CAMS[CAMN][1]
    if CAMN == 'cots':
        posed('orderly', 'orderly', 'pa2', 0.95, 8.1, 120, flip=True)      # (pa2 is drawn offering to image-left: mirrored to his patient)
        for k in (2, 3):                                      # the two cots in front of the lens, seen from their feet (the far one mirrored)
            prop_card(f'cot_card{k}', 'c_cots', 'da2', (1.75, COTY[k], 0.0), 0.88, cp, flip=(k == 3))
        prop_card('stool_card', 'c_cots', 'da3', (1.2, 9.35, 0.0), 0.42, cp)
    else:
        stander('orderly', 'orderly', 0.15, 2.4, 0, k=0.5)              # (walks away up the aisle in the motion clip)
        stander('surgeon', 'surgeon', 0.95, 3.9, 90, k=1.1)              # at the foot of the right-hand cot, facing it
        stander('nurse', 'nurse', -1.0, 7.0, 270, k=2.0)                 # by the left-hand cot, facing it
        for k, (x, y) in enumerate(((1.0, 6.0), (-1.05, 14.6))):   # stools with basins at the cots' feet
            prop_card(f'stool_card{k}', 'c_cots', 'da3', (x, y, 0.0), 0.42, cp, flip=bool(k))
    ZONE_RULES.update({MUD: (0.14, 0.4, None, 1.0), BOARD: (0.1, 1.2, None, 1.0), '#6a5038': (0.08, 1.0, None, 1.0), '#6b6b48': (0.12, 1.5, None, 1.0),
                       '#8b7552': (0.1, 1.5, 0.12, 0.85)})


{'coast': build_coast, 'road': build_road, 'hills': build_hills, 'ward': build_ward}[ZONE]()
build_dressing()
key_plumes()
print('HILLS people', len(PEOPLE), flush=True)

# ================================================================ life (motion clips, SEC set): Ellis's rule, plenty of
# visible life in every 3D shot. The Santiago set's techniques, shared in ep2/blender/life.py
LIFE_POSE = {}
MOT_DRIFT = {}
BEACH_CAM = []


def motion_state(f, p0, l0, lens):
    """the camera of a motion clip at frame f: a gentle eased move per shot (and the boat's ride in 'beach')"""
    u = f / max(1, N - 1)
    e = 0.5 - 0.5 * math.cos(math.pi * (0.06 + 0.88 * u))
    e = (e - 0.0089) / (0.9911 - 0.0089)
    p0, l0 = Vector(p0), Vector(l0)
    if CAMN == 'climb':
        pos, look, ln = charge_state(u)[:3]
        return pos, look, ln
    if CAMN == 'beach':                                       # low on the feet in the surf, then tilt up and pull back
        a0, b0, a1, b1 = BEACH_CAM
        k = smoother(min(1.0, max(0.0, (u - 0.08) / 0.92)))   # (a beat on the feet, then the reveal)
        kt = smoother(min(1.0, max(0.0, (u - 0.05) / 0.75)))  # (the tilt leads the pull-back a little)
        t = f / FPS
        hand = Vector((0.01 * math.sin(t * 1.3), 0.0, 0.012 * math.sin(t * 1.7 + 1.0)))
        return a0.lerp(a1, k) + hand, b0.lerp(b1, kt), 35.0 - 3.0 * k
    mv = {
        'ridge': (Vector((0.0, 0.0, 0.0)), Vector((0.0, 0.0, 0.0)), 1.0, 1.06),     # (filled below: a slow push along the view)
        'road': (Vector((2.6, 0.0, 0.0)), Vector((2.6, 0.0, 0.0)), 1.0, 1.0),       # trucking with the column, slower than its walk
        'trail': (Vector((1.5, 0.0, 0.0)), Vector((1.5, 0.0, 0.0)), 1.0, 1.0),
        'crest': (Vector((-0.6, 0.6, 0.0)), Vector((0.0, 0.0, 0.0)), 1.0, 1.04),
        'ward': (Vector((-0.12, 1.4, -0.02)), Vector((-0.05, 0.0, -0.05)), 1.0, 1.0), # a slow push down the aisle
        'cots': (Vector((0.14, -0.36, -0.03)), Vector((0.0, 0.22, 0.0)), 1.0, 1.0),  # a drift along the row
    }[CAMN]
    dp, dl, z0, z1 = mv
    if CAMN == 'ridge':
        fwd = (l0 - p0).normalized()
        dp, dl = Vector((fwd.x, fwd.y, 0.0)) * 0.9 + Vector((0, 0, -0.1)), Vector((fwd.y, -fwd.x, 0.0)) * 2.5
    return p0 + dp * e, l0 + dl * e, lens * (z0 + (z1 - z0) * e)


if MOT_SEC:
    LF = {'__name__': 'life'}
    exec(compile(open(os.path.join(HERE, 'life.py'), encoding='utf-8').read(), os.path.join(HERE, 'life.py'), 'exec'), LF)
    LF['setup'](sc, FPS, NK, empty, ico, cyl, mesh_from, ground=lambda x, y: Hgt(x, y))
    rl = random.Random(41)
    T_END = NK / FPS

    def breathe(nm, amp=(0.012, 0.02)):
        r = LIFE_POSE.setdefault(nm, {})
        r['breath'] = (rl.uniform(*amp), rl.uniform(3.4, 5.2), rl.uniform(0, 6.28))
        r.setdefault('roll', (rl.uniform(0.5, 1.0) * rl.choice((-1, 1)), rl.uniform(4.5, 7.5), rl.uniform(0, 6.28)))

    # wind: palm fronds about their crowns, the tall grass and tufts rippling as the breeze crosses, canopies barely
    if PALM_TOPS:
        from mathutils import kdtree
        _kd = kdtree.KDTree(len(PALM_TOPS))
        for i, (t_, L_) in enumerate(PALM_TOPS):
            _kd.insert(t_, i)
        _kd.balance()

        def _frond_w(q):
            co, i, d = _kd.find(q)
            return (d / PALM_TOPS[i][1]) ** 1.4
        for c in range(2):
            LF['wind'](bpy.data.objects.get(f'palm_fronds{c}'), _frond_w, 0.5, 9.0, 3.0, seed=1)
            LF['wind'](bpy.data.objects.get(f'palm_fronds{c}'), _frond_w, 0.28, 11.0, 2.5, axis='Y', mid=0.5, seed=2)
    WG = {'coast': 1.0, 'road': 0.7, 'hills': 1.25, 'ward': 0.8}[ZONE]
    for nm, h in (('tallgrass_lt', 1.0), ('tallgrass_dk', 1.0), ('tufts_lt', 0.35), ('tufts_dk', 0.35)):
        LF['wind'](bpy.data.objects.get(nm), LF['height_w'](h), 0.17 * WG * h, 1.6, 2.6, mid=0.38, seed=4)
        LF['wind'](bpy.data.objects.get(nm), LF['height_w'](h), 0.08 * WG * h, 1.9, 2.0, axis='Y', mid=0.5, seed=5)
    LF['wind'](bpy.data.objects.get('twigs'), LF['height_w'](2.0), 0.08 * WG, 2.0, 2.2, seed=6)
    for c in range(3):
        LF['wind'](bpy.data.objects.get(f'canopy{c}'), LF['height_w'](10.0, p=1.0), 0.18 * WG, 8.0, 2.0, seed=3)
        LF['wind'](bpy.data.objects.get(f'scrub{c}'), LF['height_w'](1.6), 0.07 * WG, 3.0, 2.0, seed=7)

    if ZONE == 'coast':
        # cloud shadows sliding over the slopes, the beach and the water below the ridge
        # (no cloud shadows here: on the water and the sand their hard edges read as dark lagoons)
        for nm in ('mambi_flag', 'mambi_stand0', 'mambi_stand1', 'mambi_kneel0', 'mambi_kneel1', 'mambi_back') + tuple(f'mambi_knoll{k}' for k in range(4)) \
                + tuple(f'mambi_crest{k}' for k in range(6)) + tuple(f'boat_inf{k}' for k in range(8)):
            if nm in bpy.data.objects:
                breathe(nm)
        LIFE_POSE['mambi_flag']['roll'] = (1.4, 5.5, 0.0)        # the colour sways (the drawn flag cannot wave)
        if CAMN == 'ridge':                                   # one man on the crest turns to look along it, then back
            LIFE_POSE['mambi_stand1']['beats'] = [(int(3.0 * FPS), int(5.6 * FPS), dict(cell='ta3', flip=True))]
        # the boats run in: the whole flotilla moves shoreward together (the beach camera rides the foreground boat)
        FLEET = [bpy.data.objects.get(n_) for n_ in ('boats', 'boat_men', 'boat_hats', 'launches', 'wakes')]
        FLEET += [bpy.data.objects.get(f'boat_inf{k}') for k in range(8)]
        DIRB = Vector((-0.06, -1.0, 0.0)).normalized()
        SPD = 2.0 if CAMN == 'beach' else 0.0
        MOT_DRIFT['beach'] = lambda t: DIRB * SPD * t
        for ob in FLEET:
            if ob is None:
                continue
            p0_ = ob.location.copy()
            isman = ob.name.startswith('boat_inf')
            for f in range(NK):
                t = f / FPS
                bob = 0.09 * math.sin(t * 2 * math.pi / 2.6 + 0.4) if (isman or ob.name in ('boats',)) and CAMN == 'beach' else 0.0
                ob.location = p0_ + DIRB * SPD * t + Vector((0, 0, bob))
                ob.keyframe_insert('location', frame=f)
            LF['const'](ob, 'LINEAR')
        # the surf: the wash and the foam lines slide up the sand and back (both coast shots)
        for k_, nm in enumerate(('wash', 'foam')):
            ob = bpy.data.objects.get(nm)
            if ob is not None:
                for f in LF['S']['kf']:
                    t = LF['S']['tq'][f]
                    ob.location.y = -0.9 * (0.5 + 0.5 * math.sin(2 * math.pi * t / 5.5 + k_ * 0.8))
                    ob.keyframe_insert('location', index=1, frame=f)
                LF['const'](ob)
        SHY = lambda x: 40.0 - 30.0 * math.exp(-((x + 120) / 260) ** 2) + 0.00025 * (x + 120) ** 2     # (build_coast's shore_y)
        pr, lr = Vector(CAMS['ridge'][1]), Vector(CAMS['ridge'][2])
        fw = (lr - pr)
        fw.z = 0
        fw.normalize()
        rg = Vector((fw.y, -fw.x, 0))
        if CAMN == 'ridge':
            # Ellis (Nov 28): "still no movement of people". The crest is a working line now, read at video size:
            #  - a file of five walking along the line behind the group, left to right (c_mambi's profile walk, ea);
            #  - two coming the other way, nearer, and two setting off down the slope toward the beach (the back walk, fa);
            #  - the group: men shifting, turning their heads, one getting up from his knee, one sitting down to rest;
            #  - far below: the boats running in, a file of U.S. infantry walking the sand by the landing pier.
            # (no pointing drawings: turns and pose swaps carry the looking)
            def _rat(fwd, side):
                p_ = pr + fw * fwd + rg * side
                return p_.x, p_.y
            WALKS = [  # name, costume, (fwd, side) start, (fwd, side) end, speed m/s, start s
                ('line0', 'mambi', (13.0, -3.0), (13.6, 30.0), 0.8, 0.0), ('line1', 'mambi3', (13.2, -4.8), (13.8, 28.0), 0.78, 0.0),
                ('line2', 'mambi4', (13.5, -6.7), (14.1, 26.0), 0.82, 0.0), ('line3', 'mambi5', (13.3, -8.5), (13.9, 24.0), 0.76, 0.0),
                ('line4', 'mambi', (13.6, -10.4), (14.2, 22.0), 0.8, 0.0),
                ('back0', 'mambi3', (11.0, 5.4), (10.6, -30.0), 0.78, 0.4), ('back1', 'mambi4', (11.3, 7.0), (10.9, -28.0), 0.75, 0.6),
                ('down0', 'mambi5', (8.2, 4.7), (34.0, 2.4), 0.75, 1.2), ('down1', 'mambi', (7.6, -4.3), (34.0, -2.8), 0.72, 2.6),
            ]
            for k_, (nm_, cos_, a0_, a1_, sp, t0_) in enumerate(WALKS):
                x0_, y0_ = _rat(*a0_)
                x1_, y1_ = _rat(*a1_)
                r_, a_ = stander(f'crest_{nm_}', cos_, x0_, y0_, math.degrees(math.atan2(x1_ - x0_, y1_ - y0_)))
                LF['trot'](r_, ((x0_, y0_), (x1_, y1_)), t0_, sp, hop=0.0, face=False, vary=600 + k_)
                r_['walk_moving'] = True
            # the group on the brow: shifting, glancing along the line and down at the beach, a man rising, a man sitting
            x_, y_ = _rat(10.6, 2.6)
            posed('mambi_rest', 'mambi3', 'pa2', x_, y_, 0)
            breathe('mambi_rest', (0.01, 0.014))
            LIFE_POSE['mambi_rest']['beats'] = [(0, int(2.2 * FPS), dict(cell='ta2', flip=True)), (int(2.2 * FPS), int(2.7 * FPS), dict(cell='pa3', flip=True))]
            LIFE_POSE['mambi_kneel0']['beats'] = [(int(4.2 * FPS), int(4.6 * FPS), dict(cell='pa1')), (int(4.6 * FPS), NK + 1, dict(cell='ta2', flip=True))]
            LIFE_POSE['mambi_kneel1']['beats'] = [(int(1.6 * FPS), int(3.4 * FPS), dict(cell='ta3', flip=True)), (int(6.0 * FPS), int(7.2 * FPS), dict(cell='ta3', flip=False))]
            LIFE_POSE['mambi_back']['beats'] = [(int(0.8 * FPS), int(2.4 * FPS), dict(cell='tb2')), (int(2.4 * FPS), int(3.4 * FPS), dict(cell='tb1')),
                                                (int(5.2 * FPS), int(6.6 * FPS), dict(cell='ta3', flip=True))]
            LIFE_POSE['mambi_stand0']['beats'] = [(int(1.2 * FPS), int(2.6 * FPS), dict(cell='ta2', flip=True)), (int(5.4 * FPS), int(7.4 * FPS), dict(cell='ta3', flip=False))]
            LIFE_POSE['mambi_stand1']['beats'] = [(int(3.0 * FPS), int(5.6 * FPS), dict(cell='ta3', flip=True)), (int(6.4 * FPS), int(7.6 * FPS), dict(cell='tb2'))]
            for nm_ in ('mambi_stand0', 'mambi_stand1', 'mambi_back', 'mambi_kneel0', 'mambi_kneel1', 'mambi_flag'):
                r = LIFE_POSE[nm_]
                r['breath'] = (rl.uniform(0.014, 0.02), rl.uniform(3.0, 4.2), rl.uniform(0, 6.28))
                if nm_ != 'mambi_flag':
                    r['roll'] = (rl.uniform(1.0, 1.6) * rl.choice((-1, 1)), rl.uniform(3.5, 5.5), rl.uniform(0, 6.28))
            # far below: the boats run in slowly, men walk the sand by the landing pier (tiny, but moving)
            for ob in FLEET:
                if ob is None:
                    continue
                fc_ = ob.animation_data.action.fcurves if ob.animation_data and ob.animation_data.action else []
                for c_ in list(fc_):
                    if c_.data_path == 'location':
                        fc_.remove(c_)
                p0_ = ob.location.copy()
                for f in range(NK):
                    ob.location = p0_ + DIRB * 1.6 * (f / FPS)
                    ob.keyframe_insert('location', frame=f)
                LF['const'](ob, 'LINEAR')
            for k_ in range(9):
                bx_ = -128.0 - k_ * 2.4
                by_ = SHY(bx_) - 9.0 - 0.6 * (k_ % 2)
                r_, a_ = stander(f'sand_inf{k_}', 'us_infantry98', bx_, by_, 90)
                LF['trot'](r_, ((bx_, by_), (bx_ + 60.0, SHY(bx_ + 60.0) - 9.0)), 0.0, 1.05, hop=0.0, face=False, vary=700 + k_)
            for k_ in range(5):
                bx_ = -96.0 + k_ * 2.6
                by_ = SHY(bx_) - 4.0
                r_, a_ = stander(f'sand_back{k_}', 'us_infantry98', bx_, by_, 270)
                LF['trot'](r_, ((bx_, by_), (bx_ - 40.0, SHY(bx_ - 40.0) - 4.0)), 0.5, 0.95, hop=0.0, face=False, vary=720 + k_)
        if CAMN == 'beach':
            # Ellis: open low on the men's feet coming up through the surf toward the lens, then tilt up and pull back on
            # the landing: boats grounding, men wading in and walking up the sand, the fleet running in behind.
            # The nearest card starts 4 m from a 35 mm lens: a 1.75 m figure about 1000 px tall at 1920x1080, 1.5x its
            # 670 px drawing (no tighter: the drawings soften beyond ~1.6x)
            SY_ = SHY(-42.0)
            BEACH_CAM[:] = [Vector((-42.0, SY_ - 3.0, 0.42)), Vector((-42.4, SY_ + 7.0, 0.62)), Vector((-40.6, SY_ - 15.5, 3.3)), Vector((-46.0, SY_ + 70.0, 4.8))]
            # a ship's boat run up on the sand, men out of it
            hv, hf = [], []
            HX, HY, L_, W_ = -47.5, SY_ + 6.5, 7.0, 1.9
            prof = [(-0.5, 0.0), (-0.38, 0.75), (0.0, 1.0), (0.35, 0.8), (0.5, 0.0)]
            for px_, w_ in prof:
                for py_, pz_ in ((-w_ * W_ / 2, -0.05), (w_ * W_ / 2, -0.05), (w_ * W_ / 2, 0.75), (-w_ * W_ / 2, 0.75)):
                    hv.append((HX + py_, HY + px_ * L_, pz_))
            for i in range(len(prof) - 1):
                b = i * 4
                hf += [(b + j, b + (j + 1) % 4, b + 4 + (j + 1) % 4, b + 4 + j) for j in range(4)]
            mesh_from('beach_boat', hv, hf, '#5a4636')
            SPL = FX['soft_mat']('splash', '#f6f8f4', '#b9cfd0', alpha=0.85, shadows=False)
            WALK_IN = [((-42.6, SY_ + 1.0), 0.8), ((-41.2, SY_ + 2.2), 0.75), ((-43.9, SY_ + 3.0), 0.8), ((-40.0, SY_ + 4.4), 0.72),
                       ((-45.2, SY_ + 5.2), 0.78), ((-41.9, SY_ + 6.8), 0.8), ((-46.2, SY_ + 8.5), 0.7), ((-43.5, SY_ + 9.6), 0.76)]
            for k_, ((x0, y0), sp) in enumerate(WALK_IN):          # toward the lens (the walk_toward kit when Flow's ga cells land)
                r_, a_ = stander(f'wade{k_}', 'us_infantry98', x0, y0, 180)
                LF['trot'](r_, ((x0, y0), (x0 + 0.3 * (k_ % 3 - 1), y0 - 40.0)), 0.0, sp, hop=0.0, face=False, vary=640 + k_)
                if k_ < 5:                                    # white water kicked up at his shins while he is in the surf
                    spl = ico(f'splash{k_}', (0, 0, 0), 0.22, '#f6f8f4', 2, (1.4, 0.7, 0.55))
                    spl.data.materials.clear()
                    spl.data.materials.append(SPL)
                    fcx = r_.animation_data.action.fcurves
                    gx = [c for c in fcx if c.data_path == 'location' and c.array_index == 0][0]
                    gy = [c for c in fcx if c.data_path == 'location' and c.array_index == 1][0]
                    for f in LF['S']['kf']:
                        x_, y_ = gx.evaluate(f), gy.evaluate(f)
                        wet = max(0.0, min(1.0, (y_ - SY_ + 0.3) / 1.0))
                        st_ = abs(math.sin(math.pi * LF['S']['tq'][f] * 1.7 + k_))
                        spl.location = (x_, y_ - 0.05, 0.05)
                        spl.scale = (0.6 + 0.6 * st_,) * 3
                        spl.color = (1, 1, 1, 0.9 * wet * (0.4 + 0.6 * st_))
                        for dp in ('location', 'scale', 'color'):
                            spl.keyframe_insert(dp, frame=f)
                    LF['const'](spl)
            for k_, (x0, y0) in enumerate(((-48.6, SY_ + 3.6), (-46.4, SY_ + 2.8))):   # two going back out to the boat (the back walk)
                r_, a_ = stander(f'unload{k_}', 'us_infantry98', x0, y0, 0)
                LF['trot'](r_, ((x0, y0), (x0 + 0.2, y0 + 3.2)), 0.5 + k_, 0.7, hop=0.0, face=False, vary=660 + k_)
            for k_, (x0, y0, sp) in enumerate(((-62.0, SY_ - 7.0, 1.1), (-64.0, SY_ - 8.2, 1.05), (-25.0, SY_ - 9.5, -1.0))):  # along the sand, in profile
                r_, a_ = stander(f'ashore{k_}', 'us_infantry98', x0, y0, 90)
                LF['trot'](r_, ((x0, y0), (x0 + (60.0 if sp > 0 else -60.0), y0)), 0.0, abs(sp), hop=0.0, face=False, vary=670 + k_)
            CAMS['beach'] = (35, tuple(BEACH_CAM[0]), tuple(BEACH_CAM[3]), 6.0, 5.6)
        # gulls and frigatebirds crossing low over the water
        for k, (a_, b_, t0, t1) in enumerate((((-80, 20, 14), (-10, -30, 20), 0.5, 6.0), ((-20, 10, 18), (-90, -40, 24), 2.0, 7.5),
                                               ((-60, 40, 10), (0, 0, 13), 3.5, 8.0))):
            LF['flyer'](f'gull{k}', a_, b_, t0, t1, col='#e8e8e2', span=0.55, rate=3.0)
    if ZONE == 'road':
        LF['cloud_shadows'](((-20, 10, 18, 12), (30, -20, 24, 15), (-60, -30, 26, 16), (70, 20, 22, 14)), drift=(3.4, 0.4), lift=22.0)
        dm = FX['soft_mat']('dust_gust', '#e8d9b6', '#c2ad86', alpha=0.22, shadows=False)
        for k, (bx, by, per, ph) in enumerate(((-3.0, 3.2, 5.0, 0.4), (4.0, 3.6, 6.0, 2.6), (12.0, 3.0, 5.5, 4.4), (-10.0, 3.4, 6.5, 1.1))):   # (kicked up behind the files)
            LF['dust'](FX, f'dustg{k}', (bx, by, Hgt(bx, by) + 0.05), dm, per, ph, r0=0.15, r1=0.8, rise=0.7, drift=(3.0, 1.2, 0.0), seed=60 + k)
        LF['flyer']('bird_x', (-30.0, 25.0, 9.0), (30.0, 12.0, 11.0), 1.0, 5.5, span=0.3)
        breathe('roosevelt', (0.004, 0.006))
    if ZONE == 'hills':
        LF['cloud_shadows'](((-10, 40, 30, 18), (-60, 120, 40, 26), (40, 90, 34, 22), (-160, 250, 50, 30), (-90, 330, 46, 28)), drift=(3.6, 1.0), lift=20.0)
        LF['bursts']([bpy.data.objects[n_] for n_ in ('burst0', 'burst1', 'burst2', 'burst3') if n_ in bpy.data.objects], period=(4.5, 7.5))
        bal = bpy.data.objects.get('balloon')
        net_ = bpy.data.objects.get('balloon_net')
        if bal is not None:                                   # the balloon rides its tether a little
            bp = bal.location.copy()
            for f in LF['S']['kf']:
                t = LF['S']['tq'][f]
                d_ = Vector((0.8 * math.sin(t * 0.5), 0.3 * math.sin(t * 0.37), 0.4 * math.sin(t * 0.61)))
                bal.location = bp + d_
                bal.keyframe_insert('location', frame=f)
                if net_ is not None:
                    net_.location = d_ * 0.6
                    net_.keyframe_insert('location', frame=f)
            LF['const'](bal)
            if net_ is not None:
                LF['const'](net_)
        for nm in ('roosevelt_top', 'buffalo_aim', 'rider_top0', 'buffalo_top0', 'rider_top1', 'buffalo_top1'):
            if nm in bpy.data.objects:
                breathe(nm)
    if ZONE == 'ward':
        # the rain falls (two stacked copies of the field wrap with no seam), drops gather and fall off the eaves, flies
        # worry the cots, the lanterns and the bundled nets stir, the sick men's blankets rise and fall, the orderly walks
        rob = bpy.data.objects.get('rain')
        if rob is not None:
            H_ = 14.0
            rob2 = rob.copy()
            rob2.data = rob.data
            rob2.name = 'rain_upper'
            sc.collection.objects.link(rob2)
            for f in range(NK):
                dz = (9.0 * f / FPS) % H_
                rob.location = (0, 0, -dz)
                rob2.location = (0, 0, H_ - dz)
                rob.keyframe_insert('location', frame=f)
                rob2.keyframe_insert('location', frame=f)
            LF['const'](rob, 'LINEAR')
            LF['const'](rob2, 'LINEAR')
            for ob, fr in ((rob, (0, H_)), (rob2, (H_, 2 * H_))):  # (the wrap jumps a whole tile: make it a hard step, not a slide)
                for fc in ob.animation_data.action.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = 'LINEAR'
            # a wrap is a jump of H_ between two frames: break the curve there
            for ob in (rob, rob2):
                for fc in ob.animation_data.action.fcurves:
                    kps = fc.keyframe_points
                    for i in range(len(kps) - 1):
                        if kps[i + 1].co.y - kps[i].co.y > 1.0:
                            kps[i].interpolation = 'CONSTANT'
        rdm = bpy.data.materials.get('rain_streak')
        W_, L_, EAVE_ = 3.2, 22.0, 1.75
        pts = []
        for k in range(46):
            s_ = rl.choice((-1, 1))
            pts.append((s_ * (W_ + 0.45), rl.uniform(-0.3, L_ + 0.3), EAVE_ - 0.02))
        LF['drips']('drip', pts, rdm, period=(0.5, 1.3), fall=EAVE_ - 0.02, size=0.022)
        for nm in ('lantern8.25', 'lantern16.5'):
            ob = bpy.data.objects.get(nm)
            if ob is not None:
                LF['recentre'](ob)
                ob.location.z += 0.15
                ob.data.transform(__import__('mathutils').Matrix.Translation((0, 0, -0.15)))
                LF['sway'](ob, 3.0, rl.uniform(2.6, 3.4), rl.uniform(0, 6), axis=0)
        LF['wind'](bpy.data.objects.get('net_bundles'), LF['height_w'](0.6, base=1.9), 0.03, 1.2, 0.6, seed=8)
        LF['wind'](bpy.data.objects.get('blankets'), lambda q: 1.0 if q.z > 0.42 else 0.0, 0.012, 0.9, 0.25, axis='Z', mid=0.5, seed=9)
        LF['wind'](bpy.data.objects.get('blankets_grey'), lambda q: 1.0 if q.z > 0.42 else 0.0, 0.012, 0.9, 0.25, axis='Z', mid=0.5, seed=10)
        # flies: dark specks darting about over the cots and the basins
        for k in range(14 if CAMN == 'ward' else 9):
            if CAMN == 'cots':
                c0 = Vector((rl.uniform(0.6, 2.6), rl.uniform(7.2, 10.2), rl.uniform(0.55, 1.3)))
            else:
                c0 = Vector((rl.choice((-1, 1)) * rl.uniform(0.6, 2.6), rl.uniform(0.5, 12.0), rl.uniform(0.6, 1.6)))
            fl_ = ico(f'fly{k}', (0, 0, 0), 0.012 if CAMN == 'cots' else 0.016, '#1d1b1a', 1)
            ph_ = rl.uniform(0, 100)
            for f in range(NK):
                t = f / FPS + ph_
                fl_.location = c0 + Vector((0.35 * math.sin(t * 2.3) + 0.12 * math.sin(t * 7.1), 0.3 * math.cos(t * 1.9) + 0.1 * math.sin(t * 6.3),
                                            0.12 * math.sin(t * 3.7)))
                fl_.keyframe_insert('location', frame=f)
        if CAMN == 'ward':
            # the staff at work (Ellis, Nov 28): the orderly walks away up the aisle with his basin (c_orderly's back walk,
            # its own pace); the surgeon kneels at the right-hand cot listening (pa1), gets up and crosses the aisle (his
            # 3/4 walk, across the lens) to the left-hand cot and writes on his clipboard (pa2); the nurse at the next
            # left-hand cot lays a cloth on a man's forehead (pa3), then kneels with a cup to his lips (pa1). Each faces the
            # man he or she is tending (the root turned to him, flip 'face' honouring the drawing's facing)
            orr = bpy.data.objects.get('orderly')
            if orr is not None:
                LF['trot'](orr, ((0.15, 2.4), (0.05, 30.0)), 0.6, 0.62, hop=0.0, face=False, vary=950)
                LIFE_POSE['orderly'] = dict(breath=(0.012, 3.8, 0.0))
            sg = bpy.data.objects.get('surgeon')
            if sg is not None:
                A_, B_, T1, V_ = Vector((0.95, 3.9, 0.0)), Vector((-1.0, 4.3, 0.0)), 4.4, 0.62
                T2 = T1 + (B_ - A_).length / V_
                for f in range(NK):
                    t = f / FPS
                    u = min(1.0, max(0.0, (t - T1) / (T2 - T1)))
                    p_ = A_.lerp(B_, u)
                    sg.location = (p_.x, p_.y, Hgt(p_.x, p_.y))
                    sg.keyframe_insert('location', frame=f)
                    sg.rotation_euler[2] = math.radians(-(90 if t < T1 + 0.5 else 270)) + math.pi
                    sg.keyframe_insert('rotation_euler', index=2, frame=f)
                LF['const'](sg)
                LIFE_POSE['surgeon'] = dict(breath=(0.012, 4.0, 0.3), beats=[(0, int((T1 - 0.4) * FPS), dict(cell='pa1', flip='face')),
                                                                              (int((T2 + 0.15) * FPS), NK + 1, dict(cell='pa2', flip='face'))])
            nu = bpy.data.objects.get('nurse')
            if nu is not None:
                LIFE_POSE['nurse'] = dict(breath=(0.012, 3.6, 1.2), roll=(0.6, 5.0, 0.4),
                                          beats=[(0, int(3.6 * FPS), dict(cell='pa3', flip='face')), (int(3.6 * FPS), int(4.3 * FPS), dict(cell='ta3', flip='face')),
                                                 (int(4.3 * FPS), NK + 1, dict(cell='pa1', flip='face'))])
        else:
            LIFE_POSE['orderly'] = dict(breath=(0.012, 3.8, 0.0), roll=(0.8, 4.6, 1.0))
            for k_, nm in enumerate(('cot_card2', 'cot_card3')):  # the sick men in the drawn cots breathe (slow, shallow)
                cc_ = bpy.data.objects.get(nm)
                if cc_ is None:
                    continue
                for f in LF['S']['kf']:
                    cc_.scale.z = 1.0 + 0.012 * math.sin(2 * math.pi * LF['S']['tq'][f] / (3.1 + 0.6 * k_) + k_ * 1.7)
                    cc_.keyframe_insert('scale', index=2, frame=f)
                LF['const'](cc_)
    for i_, (nm, root, arm) in enumerate(PEOPLE):              # every walker its own pace (drift, pauses, cadence, phase)
        if root.get('walk_phase') is not None and nm != 'roosevelt':
            LF['revary'](root, 500 + i_, pauses=0.2 if ZONE == 'road' else 0.3, zfix=lambda x, y: Hgt(x, y))
            root['walk_moving'] = True
    for nm, root, arm in PEOPLE:                              # every card lives: whoever is not walking breathes and sways
        if root.get('walk_phase') is None and 'breath' not in LIFE_POSE.get(nm, {}):
            breathe(nm)
    print('HILLS life pass on', ZONE, CAMN, flush=True)

# ================================================================ light: the looks
LOOKS = {
    # sun (tilt from overhead, turn from the camera's bearing), energy, colour, sky top, sky horizon, haze, haze colour, fill
    'morning': dict(sun=(42, 40), energy=5.0, col=(1.0, 0.95, 0.85), top='#8fb7c6', hor='#f0e6c8', haze=(150.0, 2600.0, 0.62), mist='#cfdcdc', fill='#b0c4c8', fs=0.8),
    'noon': dict(sun=(32, 38), energy=5.2, col=(1.0, 0.97, 0.9), top='#a3c3c9', hor='#f1e7c6', haze=(70.0, 1600.0, 0.45), mist='#e8e3cf', fill='#b5c6c8', fs=0.85),
    'afternoon': dict(sun=(55, 45), energy=4.7, col=(1.0, 0.89, 0.72), top='#86a9b6', hor='#ecdcb6', haze=(70.0, 1400.0, 0.55), mist='#e7dcc0', fill='#a9bcc4', fs=0.75),
    'rain': dict(sun=(25, 30), energy=0.9, col=(0.86, 0.9, 0.92), top='#7f8a86', hor='#b9bfb5', haze=(10.0, 160.0, 0.55), mist='#a9b1aa', fill='#b9c3bc', fs=1.5),
}
LK_ = LOOKS[LOOK_]
if MODE == 'charge':
    _p, _l = charge_state(0.5)[:2]
else:
    _p, _l = CAMS[CAMN][1], CAMS[CAMN][2]
CAM_BEARING = math.degrees(math.atan2(_l[0] - _p[0], _l[1] - _p[1]))
sun = bpy.data.objects['sun']
sun.rotation_euler = (math.radians(LK_['sun'][0]), 0, -math.radians(CAM_BEARING + LK_['sun'][1]))   # behind the camera's left shoulder
sun.data.energy = LK_['energy']
sun.data.color = LK_['col']
sun.data.shadow_cascade_max_distance = {'coast': 400, 'road': 120, 'hills': 260, 'ward': 60}[ZONE]
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8
if ZONE == 'ward':
    sun.data.angle = math.radians(20)
    sc.eevee.use_soft_shadows = True
ramp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
ramp.color_ramp.elements[0].color = lin(LK_['top'])
ramp.color_ramp.elements[1].color = lin(LK_['hor'])
ramp.color_ramp.elements[1].position = 0.62

LK = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
RULES = {'#6f5d4b': (0.1, 0.8, None, 1.0), PALM_TRUNK: (0.08, 1.0, 0.25, 0.9)}
RULES.update(ZONE_RULES)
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
cam.data.clip_start, cam.data.clip_end = 0.1, 60000
if ZONE == 'coast':                                           # (0.1 m against 60 km left the depth buffer too coarse at 200 m:
    cam.data.clip_start = 1.0 if CAMN == 'ridge' else 0.3     # the shallows, wet sand and foam a few cm apart flickered blue)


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


if MODE == 'charge':
    for f in range(N):
        set_cam(*charge_state(f / (N - 1)), frame=f)
elif MODE == 'march':
    lens, p0, l0, foc, fs = CAMS['road']
    for f in range(N):
        e = f / (N - 1)                                       # a slow truck along with the column, slower than its walk
        set_cam((p0[0] + 2.0 * e, p0[1], p0[2]), (l0[0] + 2.0 * e, l0[1], l0[2]), lens, foc, fs, frame=f)
elif MODE == 'motion':
    lens, p0, l0, foc, fs = CAMS[CAMN]
    for f in range(N):
        set_cam(*motion_state(f, p0, l0, lens), foc, fs, frame=f)
else:
    lens, p0, l0, foc, fs = CAMS[CAMN]
    set_cam(p0, l0, lens, foc, fs)
if cam.animation_data and cam.animation_data.action:
    for idb in (cam, tgt, cam.data):
        if idb.animation_data and idb.animation_data.action:
            for fc in idb.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'

if os.environ.get('WHERE'):                                    # print where each person lands in the frame (u, v, depth)
    from bpy_extras.object_utils import world_to_camera_view
    sc.frame_set(FRAME)
    bpy.context.view_layer.update()
    for nm, root, arm in PEOPLE:
        q = world_to_camera_view(sc, cam, root.matrix_world.translation)
        print('WHERE', nm, root.get('figure'), tuple(round(v, 2) for v in q), 'z', round(root.matrix_world.translation.z, 2), flush=True)
CE = {'__name__': 'card_extras'}
exec(compile(open(os.path.join(HERE, 'card_extras.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_extras.py'), 'exec'), CE)
CE['install']()
CP = {'__name__': 'card_poses'}                               # breathing, a sway, staggered turns (the life pass)
exec(compile(open(os.path.join(HERE, 'card_poses.py'), encoding='utf-8').read(), os.path.join(HERE, 'card_poses.py'), 'exec'), CP)
CP['POSE'].update(LIFE_POSE)
CP['install']()

# ================================================================ render
if DBG:                                                       # (shoreline-flicker tests)
    for nm in (('sea_shallow',) if 'noshallow' in DBG else ()) + (('wash', 'foam') if 'nowash' in DBG else ()):
        if nm in bpy.data.objects:
            bpy.data.objects[nm].hide_render = True
    if 'nossr' in DBG:
        sc.eevee.use_ssr = False
        sc.eevee.use_ssr_refraction = False
    if 'noao' in DBG:
        sc.eevee.use_gtao = False
    if 'nocontact' in DBG:
        for lt in bpy.data.lights:
            lt.use_contact_shadow = False
    print('HILLS DBG', sorted(DBG), 'ssr', sc.eevee.use_ssr, 'refr', sc.eevee.use_ssr_refraction, 'ao', sc.eevee.use_gtao, 'clip', cam.data.clip_start, flush=True)
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
if MODE == 'still':
    jobs = [(FRAME, os.path.join(OUT, f'hills_{CAMN}_{LOOK_}.png'))]
else:
    SUB = CAMN if MODE == 'motion' else MODE
    os.makedirs(os.path.join(OUT, SUB), exist_ok=True)
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(0, N, int(os.environ.get('STEP', '1')))
    jobs = [(f, os.path.join(OUT, SUB, f'{f:04d}.png')) for f in FR]
print('HILLS built: objects', len(bpy.data.objects), 'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), flush=True)
for f, path in jobs:
    if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t, 2), flush=True)
