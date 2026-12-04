# Ep 3 ch 3 (scenes/ch3_SHOTS.md): Hong Kong harbour, May 1898 (HK1), and Manila from outside, August 1898 (M1-M5).
#
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep3/blender/ch3.py -- <out_dir> [scale%] [mode]
#   (Blender 4.1, EEVEE legacy; CARDS=1 swaps the kit people for the flat cards)
#   mode (or $MODE): still (default)  one frame of $CAM -> <out_dir>/ch3_<cam>_f<frame>.png ($FRAME, or FRAME=last)
#                    move             the whole move -> <out_dir>/<cam>/0000.png ... (resumable; FORCE=1 redoes)
#   CAM   hk1  the rail: the cutter's aft deck, the Aguinaldo card at the starboard rail, back to us; the Praya, City
#              Hall, the clock tower and the Peak beyond; two junks crossing; 35 mm lateral track left past the shrouds
#         m1   outside: from the Filipino breastwork in the paddies east of the city, looking west down the Pasig to the
#              walls on the horizon; 85 mm push forward and up until the parapet drops out on "trapped"
#         m2   the wall: over two Spanish sentries' shoulders on the south-east bastion; arc right from the land (the
#              Filipino line, left) to the bay (the American ships, right), landing on the flagpole on "honor"
#         m3   the fort: Fort San Antonio Abad on the Malate shore from the beach to its south; the ships' puffs, dust on
#              the parapet, one answering puff; 50 mm slow push; a palm frond soft at right
#         m4   the white flag: M1's line of sight, 135 mm, locked, from 1.4 km (a closer stand-in for M1's spot, so the
#              flag reads); a white flag runs up a staff on the east bastion on "raised"
#         m5   the road in: an American column marches up the causeway toward the city; a Filipino soldier stands in the
#              breastwork, soft, watching; 50 mm push on him, rack column -> soldier on "stay out"
#   environment: FRAME, FRAMES=a,b,c, STEP=n, FORCE=1, PX=1920x1080, SAMPLES, NOMB=1
#
# Layouts (metres, z up).
#  HK1: the cutter's deck is z 0, bow +x, the hull x -33.5..33, beam 10 (the McCulloch: 219 ft, three-masted barkentine,
#    one funnel; war grey, unconfirmed). The harbour is built in its own frame (shore along X at Y -340, the Peak to -Y,
#    sun from the WSW) on the empty 'harbour', turned so the shore faces the camera; the empty slides and turns a little
#    over the shot (the ship getting under way).
#  Manila: +x east, +y north, ground 0. M1's camera at the origin. The walled city's centre C = (-2600, -120) (the real
#    trenches were 3-5 km out: STAGING COMPRESSION, a long lens down the Pasig); the Pasig runs west north of the walls to
#    the bay; the bay shore at about x C-620; Fort San Antonio Abad 2 km south of the city on that shore. The Filipino
#    line is a ring of breastworks about 2.5 km round the city (M1's stretch close in front of the camera), the
#    causeway runs west from the camera to the city's east gate. American ships 3-5 km off the shore.
# Timing: ep3/blender/ch3_edit.py. Log: ep3/blender/NOTES_ch3.md.
import bpy, bmesh, math, os, sys, random, time, zlib, json
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep3_preview', 'ch3'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE') or (argv[2] if len(argv) > 2 else 'still')
CAMN = os.environ.get('CAM', 'hk1')
HK = CAMN == 'hk1'
EP1 = os.path.join(ROOT, 'ep1', 'blender')
EP2 = os.path.join(ROOT, 'ep2', 'blender')
KIT = os.path.join(ROOT, 'tests', 'blender_church')

# ---- the kit (as kawit.py): helpers, light, sky and compositor from the church scene, the people library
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
ED = {'__name__': 'ch3_edit'}
exec(compile(open(os.path.join(HERE, 'ch3_edit.py'), encoding='utf-8').read(), os.path.join(HERE, 'ch3_edit.py'), 'exec'), ED)
BT = ED['BEATS'][CAMN]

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

# ---- palette (after the plates ch3_hk1/hk2, mn1, mn3 and the detail sheet)
SEA, SEA2, SEA_LT, FOAM = '#6f9aa0', '#5f8c94', '#8fb4b2', '#dfe2d6'
PLANK, PLANK2, PLANK_DK = '#c4a676', '#b8996a', '#8e7450'
GREY, GREY_DK, GREY_LT, GREY_IN = '#8d9298', '#6c7177', '#a9adb0', '#9aa0a4'
BUFF, BLACK = '#a38c5c', '#2a2826'
ROPE, CANVAS, CANVAS_DK, SAILC = '#b5a07a', '#8f9178', '#767863', '#ddd3bb'
MAST, IRON = '#6b5a45', '#3a3634'
STONE, STONE_DK, STONE_LT, MOSS = '#a39a86', '#857c6b', '#b8ae98', '#7d8a55'
PLASTER = ['#e3d6b8', '#d9c7a3', '#e8dcc4', '#d6b99a', '#ccb48e']
TILE, TILE_DK = '#a8573f', '#8a4634'
ARCH = '#5b4b3e'
PEAK = ['#7f9058', '#8d9a62', '#6f8150', '#99a26e', '#a8a674']
PEAK_DK, PEAK_ROCK = '#5d6b4a', '#c47a4a'
JUNK, JUNK_DK, JSAIL, JSAIL_DK = '#6a4a32', '#4c3424', '#7e604a', '#5a4434'
EARTH, EARTH_LT, EARTH_DK = '#a48a62', '#b89c72', '#7e6648'
GRASS, GRASS2, DIKE = '#8a9a5a', '#7a8a4c', '#93955e'
PADDY_W, PADDY_W2, RICE, RICE2 = '#8ea8a6', '#86a19e', '#7f9a52', '#93aa5e'
RIVER, MUD = '#a99a7c', '#9a8a6a'
SAND, SAND_WET = '#cdb88e', '#ae9c76'
THATCH = ['#b49a62', '#a88f58', '#c2a96f']
BAMBOO, SAWALI, STILT = '#c2a468', '#a88d5e', '#6e5438'
TRUNK = ['#8a7d6a', '#776b5a']
FROND = ['#5c7740', '#6b8646', '#53703b']
TREE = ['#4f6338', '#5d703f', '#47592f', '#66783f']
WAR, WAR_DK = '#8e949a', '#5f646a'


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


ALL = []                                                        # every scenery object (HK: parented to the harbour or the ship)


class MB:
    """one mesh from many coloured boxes and polygons (several materials) - as kawit.py"""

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

    def hip(s, x0, y0, x1, y1, z0, h, col, over=0.4):
        """a hipped roof over a rectangle"""
        x0, y0, x1, y1 = x0 - over, y0 - over, x1 + over, y1 + over
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = (x1 - x0) / 2, (y1 - y0) / 2
        if dx > dy:
            a, b = (cx - dx + dy, cy, z0 + h), (cx + dx - dy, cy, z0 + h)
        else:
            a, b = (cx, cy - dy + dx, z0 + h), (cx, cy + dy - dx, z0 + h)
        vs = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), a, b]
        if dx > dy:
            fs = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)]
        else:
            fs = [(1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5)]
        s.poly(vs, fs, col)

    def build(s, name, smooth=False):
        if not s.f:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        for c in s.cols:
            me.materials.append(mat(c) if isinstance(c, str) else c)
        for p, mi in zip(me.polygons, s.m):                    # (before validate(): it drops doubled and empty faces,
            p.material_index = mi                               #  which used to shift every later face's colour)
            p.use_smooth = smooth
        me.validate()
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        ALL.append(ob)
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
        if not s.n:
            s.bm.free()
            return None
        ob = CG['obj_from_bm'](name, s.bm, col)
        ALL.append(ob)
        return ob


def terrain(mb, x0, x1, y0, y1, nx, ny, hfun, colfun, seed=0, jit=0.35):
    """a hand-sculpted faceted height field: jittered grid, two triangles a cell, a colour per facet"""
    r_ = random.Random(seed)
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    P_ = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = x0 + i * dx + (r_.uniform(-jit, jit) * dx if 0 < i < nx else 0)
            y = y0 + j * dy + (r_.uniform(-jit, jit) * dy if 0 < j < ny else 0)
            P_[i, j] = Vector((x, y, hfun(x, y)))
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = P_[i, j], P_[i + 1, j], P_[i + 1, j + 1], P_[i, j + 1]
            for tri in ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d)):
                nrm = (tri[1] - tri[0]).cross(tri[2] - tri[0]).normalized()
                cen = (tri[0] + tri[1] + tri[2]) / 3
                mb.poly(tri, [(0, 1, 2)], colfun(cen, nrm, r_))


def palm(mbt, mbf, x, y, h, seed, L=3.8, n=13, lean=None, z0=0.0, la=None):
    r_ = random.Random(seed)
    a = r_.uniform(0, 6.283)
    a = a if la is None else la
    lean = r_.uniform(0.05, 0.18) if lean is None else lean
    dv = Vector((math.cos(a), math.sin(a), 0))
    P_ = lambda s: Vector((x, y, z0 - 0.1 + h * s)) + dv * (lean * h * s ** 1.7)
    for k in range(6):
        mbt.cyl(P_(k / 6), P_((k + 1) / 6), 0.2 - 0.06 * k / 6, 0.2 - 0.06 * (k + 1) / 6, TRUNK[k % 2], n=5, caps=False)
    top = P_(1.0)
    for k in range(n):
        ang = 6.283 * k / n + r_.uniform(-0.25, 0.25)
        up = r_.uniform(-0.45, 0.6)
        ca, sa = math.cos(ang), math.sin(ang)
        Lk = L * r_.uniform(0.8, 1.1)
        vs, fs = [], []
        seg = 6
        for i in range(seg + 1):
            s = i / seg
            px, pz = Lk * s, Lk * (up * s - 0.72 * s * s)
            w = (0.48 * math.sin(math.pi * min(1, s * 1.08)) + 0.03) * (1.0 if i % 2 else 0.7)
            for dy, dz in ((-w, -0.35 * w), (0.0, 0.06), (w, -0.35 * w)):
                vs.append((top.x + px * ca - dy * sa, top.y + px * sa + dy * ca, top.z + pz + dz))
        for i in range(seg):
            b = i * 3
            fs += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]
        mbf.poly(vs, fs, FROND[k % 3])
    return top


def nipa_hut(mb, x, y, yaw, w=4.2, d=4.6, fl=1.9, seed=0):
    """a small nipa house on stilts (simplified from kawit.py's): bamboo floor, sawali walls, a thatched hip roof"""
    Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    T = lambda px, py, pz: tuple(Vector((x, y, 0)) + Rm @ Vector((px, py, pz)))
    for i in (0, 1):
        for j in (0, 1):
            mb.cyl(T((i - 0.5) * w, (j - 0.5) * d, 0.0), T((i - 0.5) * w, (j - 0.5) * d, fl + 0.2), 0.1, 0.09, STILT, n=4)
    fv = [T(-w / 2, -d / 2, fl), T(w / 2, -d / 2, fl), T(w / 2, d / 2, fl), T(-w / 2, d / 2, fl)]
    hv = [(v[0], v[1], v[2] + 2.1) for v in fv]
    mb.poly(fv + hv, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)], SAWALI)
    mb.poly([T(-0.5, -d / 2 - 0.02, fl + 0.15), T(0.4, -d / 2 - 0.02, fl + 0.15), T(0.4, -d / 2 - 0.02, fl + 1.8), T(-0.5, -d / 2 - 0.02, fl + 1.8)],
            [(0, 1, 2, 3)], '#2f2720')
    ze, oh = fl + 2.1, 0.8
    base = [T(-w / 2 - oh, -d / 2 - oh, ze - 0.3), T(w / 2 + oh, -d / 2 - oh, ze - 0.3), T(w / 2 + oh, d / 2 + oh, ze - 0.3), T(-w / 2 - oh, d / 2 + oh, ze - 0.3)]
    rid = [T(0, -d * 0.22, ze + 2.4), T(0, d * 0.22, ze + 2.4)]
    mb.poly(base + rid, [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], THATCH[seed % 3])


def flag_obj(name, hoist_top, width, height, bands, yaw, amp=0.06, speed=0.06, nx=20, ny=12):
    """a cloth flag: a grid hoisted from hoist_top, flying along yaw (degrees, 0 = +x); bands [(v0, v1, colour)] top->down
    by fraction of the height. A Wave modifier ripples it (stepped on twos)"""
    mb = MB()
    vs, fs, cols = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            vs.append((i / nx * width, 0.0, -j / ny * height))
    R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    vs = [tuple(Vector(hoist_top) + R_ @ Vector(v)) for v in vs]
    for j in range(ny):
        for i in range(nx):
            v = (j + 0.5) / ny
            col = next(c for v0, v1, c in bands if v0 <= v < v1 + 1e-6)
            a = j * (nx + 1) + i
            mb.poly([vs[a], vs[a + 1], vs[a + nx + 2], vs[a + nx + 1]], [(0, 1, 2, 3)], col)
    ob = mb.build(name)
    for m in ob.data.materials:
        m.use_backface_culling = False
    # the hoist edge stays put: weight the wave by the distance from the hoist
    vg = ob.vertex_groups.new(name='fly')
    for k, v in enumerate(ob.data.vertices):
        i = k % (nx + 1)
        vg.add([k], (i / nx) ** 0.8, 'REPLACE')
    wv = ob.modifiers.new('ripple', 'WAVE')
    wv.use_x, wv.use_y, wv.use_normal = True, False, True
    wv.height, wv.width, wv.speed, wv.narrowness = amp * width, width * 0.45, speed, 1.0
    wv.vertex_group = 'fly'
    wv.start_position_object = None
    for f in KF:
        wv.time_offset = TQ[f] * 24
        wv.keyframe_insert('time_offset', frame=f)
    _const(ob)
    return ob


SPAIN = [(0.0, 0.25, '#b0302a'), (0.25, 0.75, '#e2b64a'), (0.75, 1.0, '#b0302a')]
WHITE = [(0.0, 1.0, '#ece8dc')]

# ---- life and fx kits
L = {'__name__': 'life'}
exec(compile(open(os.path.join(EP2, 'life.py'), encoding='utf-8').read(), os.path.join(EP2, 'life.py'), 'exec'), L)
L['setup'](sc, FPS, NK, empty=empty, ico=ico, cyl=cyl, mesh_from=mesh_from)
FXG = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FXG)


class Puff:
    """a one-off smoke or dust puff: born at t0, swelling to r1 over `grow` s while drifting, fading over `life` s"""
    def __init__(s, name, base, m, t0, r1, drift=(0, 0, 0), life=4.0, grow=1.2, n=4, seed=0, rise=0.0):
        r_ = random.Random(seed)
        s.obs = []
        for k in range(n):
            bm = bmesh.new()
            FXG['_ball'](bm, (0, 0, 0), 1.0, (1.0, 1.0, 0.85), r_, 2)
            ob = FXG['_obj'](f'{name}{k}', bm, m)
            off = Vector((r_.uniform(-0.6, 0.6), r_.uniform(-0.6, 0.6), r_.uniform(-0.2, 0.5))) * r1
            sz = r_.uniform(0.55, 0.9)
            for f in range(NK):
                t = TQ[f] - t0
                if f % 2:
                    continue
                if t < 0:
                    ob.location, ob.scale, ob.color = Vector(base), (0.001,) * 3, (1, 1, 1, 0)
                else:
                    g = 1 - (1 - min(1.0, t / grow)) ** 3
                    ob.location = Vector(base) + off * g + Vector(drift) * t + Vector((0, 0, rise * g))
                    r = r1 * sz * (0.15 + 0.85 * g) * (1 + 0.15 * t / life)
                    ob.scale = (r, r, r * 0.85)
                    ob.color = (1, 1, 1, max(0.0, 1 - max(0.0, t - grow * 0.5) / life) ** 1.4)
                for p in ('location', 'scale', 'color'):
                    ob.keyframe_insert(p, frame=f)
            _const(ob)
            s.obs.append(ob)


def flash(name, pos, t0, r=1.5, col='#fff2c8'):
    """a muzzle flash: a small bright ball for two frames"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*tuple(lin(col))[:3], 1.0)
    em.inputs['Strength'].default_value = 6.0
    nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs[0])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=pos)
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(m)
    for f in range(NK):
        if f in (F_(t0) - 1, F_(t0), F_(t0) + 2, 0):
            pass
    ob.hide_render = True
    ob.keyframe_insert('hide_render', frame=0)
    ob.hide_render = False
    ob.keyframe_insert('hide_render', frame=F_(t0))
    ob.hide_render = True
    ob.keyframe_insert('hide_render', frame=F_(t0) + 2)
    _const(ob)
    return ob


C_ = P['COSTUMES']
C_['aguinaldo98v2'] = C_['aguinaldo98'] = dict(coat='#34303a', skin='#9a6f4e', hair='#1f1a18', legs='#2e2a32', shoes='#1d1b1c', parts=[])
C_['seaman'] = dict(coat='#28324a', skin='#c99a74', hair='#2a2420', legs='#28324a', shoes='#1d1b1c', parts=[])
C_['spanish'] = dict(coat='#c3c8cc', skin='#c99a74', hair='#2a2622', legs='#c3c8cc', shoes='#efe9dc', parts=[])
C_['us_infantry98'] = dict(coat='#3d4f6e', skin='#d0a07c', hair='#5a4632', legs='#9fb3c8', shoes='#b9a27a', parts=[])
C_['us_vol99'] = dict(coat='#3d4f6e', skin='#d0a07c', hair='#5a4632', legs='#9fb3c8', shoes='#b9a27a', parts=[])
C_['phsol98'] = dict(coat='#ece6d6', skin='#8c6448', hair='#1f1a18', legs='#e6e0d0', shoes='#8c6448', parts=[])
PH = {'aguinaldo98': 1.60 / 0.93, 'aguinaldo98v2': 1.60 / 0.93, 'seaman': 1.70 / 0.93, 'spanish': 1.66 / 0.93, 'us_infantry98': 1.74 / 0.93, 'us_vol99': 1.74 / 0.93, 'phsol98': 1.62 / 0.93}
PEOPLE = []


def stander(name, costume, x, y, face, k=0.0, z=0.0, size=1.0):
    root, arm = person(name, costume, (x, y, z), -face)
    s_ = PH.get(costume, 1.7) / 1.7 * size
    root.scale = tuple(v * s_ for v in root.scale)
    stand(arm, max(NK, 2), pose=None, k=k)
    PEOPLE.append((name, root, arm))
    return root


def walker(name, costume, path, t0, speed, phase=0, size=1.0, z=0.0):
    pts = [Vector((p[0], p[1], z)) for p in path]
    d = pts[1] - pts[0]
    root = stander(name, costume, pts[0].x, pts[0].y, math.degrees(math.atan2(d.x, d.y)), k=phase, size=size, z=z)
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


def sprite_cells(setname):
    d = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', setname)
    try:
        return {c['name'] for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
    except Exception:
        return set()


SOL = sprite_cells('c_phsol98')                                # empty until the cutting pass delivers phsol98
CLOUD = ('#f8e6c6', '#b9b0a6')
SHOTS, FOCUS, FSTOP = {}, {}, {}

# =====================================================================================================================
if HK:
    # ============================================================ the harbour (its own frame: shore along X, Peak to -Y)
    HARB = empty('harbour', (0, 0, 0))
    harb_obs = []
    WZ = -3.2                                                   # the water, 3.2 m below the deck
    SEAB = MB()
    SEAB.poly([(-9000, -339, WZ), (9000, -339, WZ), (9000, 9000, WZ), (-9000, 9000, WZ)], [(0, 1, 2, 3)], SEA)
    for k in range(60):                                         # long bands of darker and lighter water along the shore
        y0 = -335 + k * rr.uniform(6, 30) * (1 + k / 12)
        w = rr.uniform(2, 8) * (1 + k / 20)
        SEAB.poly([(-9000, y0, WZ + 0.01), (9000, y0, WZ + 0.01), (9000, y0 + w, WZ + 0.01), (-9000, y0 + w, WZ + 0.01)],
                  [(0, 1, 2, 3)], SEA2 if k % 3 else SEA_LT)
    for k in range(900):                                        # the plate's faceted chop: flat light slivers
        x, y = rr.uniform(-1600, 2400), rr.uniform(-330, 420)
        L_ = rr.uniform(3, 14) * (1 + max(0, y + 330) / 300)
        h_ = L_ * rr.uniform(0.06, 0.14)
        SEAB.poly([(x, y, WZ + 0.02), (x + L_, y + h_ * 0.3, WZ + 0.02), (x + L_ * 0.4, y + h_, WZ + 0.02)], [(0, 1, 2)],
                  rr.choice((SEA_LT, SEA_LT, '#9cc0bc', SEA2)))
    harb_obs.append(SEAB.build('hk_sea'))
    # the shore: the new sea wall (raw stone) and the bare reclaimed strip with cranes and lighters; the Praya behind
    SH = MB()
    SH.box(-1800, -352, WZ - 0.5, 3200, -340, 1.2, STONE)
    for k in range(80):                                         # courses of big raw blocks
        x = -1800 + k * 62.5
        SH.box(x, -340.2, WZ + 0.6, x + rr.uniform(20, 60), -340.0, WZ + 1.4 + rr.uniform(0, 1.2), STONE_DK)
    SH.box(-1800, -385, 1.0, 3200, -352, 1.25, SAND)               # the reclaimed ground
    SH.box(-1800, -395, 1.2, 3200, -385, 1.3, EARTH_LT)            # the Praya road
    for k in range(9):                                          # low cranes on the reclamation
        x = -900 + k * 380 + rr.uniform(-60, 60)
        SH.box(x - 2, -350, 1.2, x + 2, -346, 4.0, '#5a4330')
        SH.cyl((x, -348, 4.0), (x + 9 * math.cos(0.9), -348 + 1, 4.0 + 9 * math.sin(0.9)), 0.35, 0.25, '#4a3a2c', n=4)
    for k in range(14):                                         # lighters along the wall
        x = -1200 + k * 300 + rr.uniform(-80, 80)
        SH.box(x, -337, WZ - 0.2, x + rr.uniform(12, 20), -331, WZ + 1.0, '#4e3d2e')
    # the Praya's colonial blocks: 3-4 storeys, deep arcaded verandahs (rows of dark arches), red hipped roofs
    BLD = MB()
    LANDMARK = {}
    CHX, CTX = 60.0, -20.0                                      # City Hall and the clock tower (in the frame's centre)
    x = -1500.0
    k = 0
    while x < 3000:
        w = rr.uniform(26, 48)
        if CHX - w < x < CHX + 72:                              # City Hall's place
            x = CHX + 72
            continue
        if CTX - w < x < CTX + 8:
            x = CTX + 8
            continue
        fl = rr.choice((3, 3, 4, 4, 2))
        hz = fl * 4.4
        y0, y1 = -428 - rr.uniform(0, 10), -398
        col = rr.choice(PLASTER)
        BLD.box(x, y0, 1.2, x + w - 2, y1, 1.2 + hz, col)
        for st in range(fl):                                    # the arcades: dark arches on the front, a cornice per floor
            z0 = 1.2 + st * 4.4
            na = max(3, int((w - 2) / 3.6))
            for a in range(na):
                ax = x + 0.8 + a * (w - 3.6) / na
                BLD.box(ax, y1 + 0.01, z0 + 0.6, ax + (w - 3.6) / na * 0.62, y1 + 0.05, z0 + 3.7, ARCH)
            BLD.box(x - 0.3, y1, z0 + 4.1, x + w - 1.7, y1 + 0.5, z0 + 4.4, '#efe6d2')
        BLD.hip(x, y0, x + w - 2, y1, 1.2 + hz, rr.uniform(3.5, 5.5), rr.choice((TILE, TILE, TILE_DK)), over=0.8)
        x += w
        k += 1
    # City Hall (1869): a long pedimented block with a domed centre
    BLD.box(CHX, -440, 1.2, CHX + 70, -400, 17, PLASTER[2])
    for a in range(14):
        ax = CHX + 2 + a * 4.9
        for st in range(3):
            BLD.box(ax, -399.98, 2 + st * 5, ax + 2.8, -399.9, 5.6 + st * 5, ARCH)
    BLD.poly([(CHX + 25, -399.8, 17), (CHX + 45, -399.8, 17), (CHX + 35, -399.8, 23)], [(0, 1, 2), (2, 1, 0)], PLASTER[2])
    BLD.cyl((CHX + 35, -420, 17), (CHX + 35, -420, 25), 9, 9, PLASTER[0], n=12)
    dome = MB()
    for i in range(6):                                          # the dome: stacked rings
        a0, a1 = i / 6 * math.pi / 2, (i + 1) / 6 * math.pi / 2
        dome.cyl((CHX + 35, -420, 25 + 9 * math.sin(a0)), (CHX + 35, -420, 25 + 9 * math.sin(a1)), 9 * math.cos(a0), 9 * math.cos(a1) + 0.01,
                 '#6f7c86', n=12, caps=False)
    dome.cyl((CHX + 35, -420, 34), (CHX + 35, -420, 38), 1.2, 0.8, PLASTER[2], n=8)
    harb_obs.append(dome.build('hk_cityhall_dome'))
    LANDMARK['cityhall'] = Vector((CHX + 35, -420, 30))
    # the Pedder Street clock tower, set back from the water
    BLD.box(CTX, -420, 1.2, CTX + 6, -414, 30, PLASTER[0])
    BLD.box(CTX - 0.4, -420.4, 22, CTX + 6.4, -413.6, 25, '#efe6d2')
    for s_ in (0, 1):
        BLD.cyl((CTX + 3, -420.05 + s_ * 0, 26.5), (CTX + 3, -420.1, 26.5), 1.4, 1.4, '#f2ecdc', n=10)
    BLD.cyl((CTX + 3, -417, 30), (CTX + 3, -417, 33), 2.8, 2.2, PLASTER[1], n=8)
    BLD.cyl((CTX + 3, -417, 33), (CTX + 3, -417, 37), 2.2, 0.1, '#6f7c86', n=8)
    harb_obs.append(BLD.build('hk_praya'))
    harb_obs.append(SH.build('hk_shore'))
    # the Peak and the island's hills, hand sculpted: a ridge of named summits behind Central, faceted
    PEAKS = [(500, -1650, 552, 900), (-500, -1500, 430, 700), (-1400, -1300, 330, 650), (1500, -1500, 470, 750),
             (2400, -1200, 390, 700), (-200, -900, 180, 400), (1100, -950, 210, 420), (3200, -1400, 300, 700)]

    def hk_h(x, y):
        h = 0.0
        for px, py, ph, r in PEAKS:
            d = math.hypot((x - px) / r, (y - py) / (r * 0.9))
            h = max(h, ph * max(0.0, 1 - d) ** 1.25)
        return 1.5 + h + max(0.0, -430 - y) * 0.05

    def hk_c(cen, nrm, r_):
        if cen.z > 260 and nrm.x > 0.25 and r_.random() < 0.55:
            return PEAK_ROCK                                    # the sunlit (west) rock faces, as the plates' orange facets
        if nrm.x < -0.35:
            return PEAK_DK
        return PEAK[int(r_.random() * len(PEAK))]
    TER = MB()
    terrain(TER, -2600, 4200, -2600, -430, 34, 14, hk_h, hk_c, seed=5, jit=0.3)
    harb_obs.append(TER.build('hk_peak'))
    VIL, TRE = MB(), Lumps()
    for k in range(70):                                         # villas on the slopes, white with red roofs; trees
        x, y = rr.uniform(-1500, 3000), rr.uniform(-1300, -470)
        z = hk_h(x, y)
        if 25 < z < 330:
            w = rr.uniform(10, 18)
            VIL.box(x, y, z - 3, x + w, y + w * 0.7, z + 7, rr.choice(('#ece4d2', '#e6dcc4', '#f0e8d8')))
            VIL.hip(x, y, x + w, y + w * 0.7, z + 7, 3.5, TILE, over=0.6)
    for k in range(260):
        x, y = rr.uniform(-1800, 3400), rr.uniform(-1100, -440)
        z = hk_h(x, y)
        if z < 260:
            TRE.add((x, y, z + 3), 1.0, (rr.uniform(8, 18), rr.uniform(8, 16), rr.uniform(6, 11)), seed=k, sub=1)
    harb_obs.append(VIL.build('hk_villas'))
    harb_obs.append(TRE.build('hk_trees', TREE[1]))
    PT, PF_ = MB(), MB()
    for k in range(26):                                         # palms along the Praya
        palm(PT, PF_, -1200 + k * 160 + rr.uniform(-40, 40), -396 + rr.uniform(-2, 1), rr.uniform(9, 13), 300 + k, z0=1.2)
    harb_obs += [PT.build('hk_palm_trunks'), PF_.build('hk_palm_fronds')]

    # ---- ships at anchor (a grey warship, a merchant steamer), sampans; the two junks crossing close (animated)
    def steamer(mb, x, y, L_, col, upper, fun, nf=1, masts=2, yaw=0.0):
        R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        T = lambda a, b, c: tuple(Vector((x, y, 0)) + R_ @ Vector((a, b, c)))
        B_ = L_ * 0.13
        n = 10
        vs = []
        for i in range(n + 1):
            s = i / n
            a = -L_ / 2 + L_ * s
            w = B_ / 2 * (1 - max(0.0, (s - 0.7) / 0.3) ** 2) * (1 - max(0.0, (0.12 - s) / 0.12) ** 2 * 0.6)
            vs += [T(a, -w, WZ + L_ * 0.05), T(a, -w * 0.7, WZ - 0.5), T(a, w * 0.7, WZ - 0.5), T(a, w, WZ + L_ * 0.05)]
        fs = []
        for i in range(n):
            b = i * 4
            fs += [(b, b + 4, b + 5, b + 1), (b + 2, b + 6, b + 7, b + 3), (b + 3, b + 7, b + 4, b)]
        mb.poly(vs, fs, col)
        dz = WZ + L_ * 0.05
        mb.poly([T(-L_ * 0.32, -B_ * 0.3, dz), T(L_ * 0.12, -B_ * 0.3, dz), T(L_ * 0.12, -B_ * 0.3, dz + L_ * 0.05), T(-L_ * 0.32, -B_ * 0.3, dz + L_ * 0.05)],
                [(0, 1, 2, 3), (3, 2, 1, 0)], upper)
        mb.box(*T(-L_ * 0.3, -B_ * 0.3, dz)[:2], dz, *T(L_ * 0.1, B_ * 0.3, dz)[:2], dz + L_ * 0.05, upper)
        for i in range(nf):
            fx = -L_ * 0.05 - i * L_ * 0.1
            mb.cyl(T(fx, 0, dz), T(fx, 0, dz + L_ * 0.16), L_ * 0.022, L_ * 0.02, fun, n=8)
        for i in range(masts):
            mx = L_ * (0.3 if i == 0 else -0.35)
            mb.cyl(T(mx, 0, dz), T(mx, 0, dz + L_ * 0.3), 0.18, 0.12, IRON, n=4)
        return T(-L_ * 0.05, 0, dz + L_ * 0.16)

    SHP = MB()
    STACKS = [steamer(SHP, -60, -275, 85, WAR, WAR_DK, WAR_DK, nf=2), steamer(SHP, 200, -295, 70, '#2f2b2a', '#e9e2d0', BUFF),
              steamer(SHP, -330, -200, 60, '#2f2b2a', '#e9e2d0', BUFF, yaw=170), steamer(SHP, 520, -260, 75, WAR, WAR_DK, WAR_DK, nf=1)]
    for k in range(16):                                         # sampans
        x, y = rr.uniform(-300, 400), rr.uniform(-325, -90)
        SHP.obox((x, y, WZ + 0.2), (3.0, 0.8, 0.35), rr.uniform(0, 180), JUNK_DK)
        SHP.obox((x, y, WZ + 0.75), (1.2, 0.75, 0.3), rr.uniform(0, 180), '#8a7458')
    harb_obs.append(SHP.build('hk_ships'))

    def junk(name, L_=22.0):
        """a junk (detail sheet): a high-sterned hull, three ribbed lug sails; built at the origin facing +x"""
        mb = MB()
        n = 8
        vs = []
        for i in range(n + 1):
            s = i / n
            a = -L_ / 2 + L_ * s
            w = 2.8 * math.sin(math.pi * (0.1 + 0.85 * s)) ** 0.6 + 0.2
            top = WZ + 1.8 + 2.2 * (1 - s) ** 3 + 0.8 * s ** 4
            vs += [(a, -w, top), (a, -w * 0.6, WZ - 1.0), (a, w * 0.6, WZ - 1.0), (a, w, top)]
        fs = []
        for i in range(n):
            b = i * 4
            fs += [(b, b + 4, b + 5, b + 1), (b + 2, b + 6, b + 7, b + 3), (b + 1, b + 5, b + 6, b + 2), (b + 3, b + 7, b + 4, b)]
        mb.poly(vs, fs, JUNK)
        mb.box(-L_ / 2 + 1, -2.4, WZ + 2.2, -L_ / 2 + 6, 2.4, WZ + 4.6, JUNK_DK)            # the stern house
        mb.box(-L_ / 2 + 0.5, -2.6, WZ + 3.8, L_ / 2 - 1, 2.6, WZ + 3.9, '#3c2a1e')         # the rail line (a dark band)
        for (mx, h, w) in ((-L_ * 0.3, 11, 7.5), (L_ * 0.05, 15, 10), (L_ * 0.36, 9, 6)):
            mb.cyl((mx, 0, WZ + 2), (mx, 0, WZ + 2 + h), 0.18, 0.12, MAST, n=4)
            z0, z1 = WZ + 3.2, WZ + 2 + h
            sv = [(mx - w * 0.25, 0.3, z0), (mx + w * 0.75, 0.3, z0), (mx + w * 0.62, 0.3, z1), (mx - w * 0.15, 0.3, z1 + h * 0.08)]
            mb.poly(sv, [(0, 1, 2, 3), (3, 2, 1, 0)], JSAIL)
            for b_ in range(1, 7):                              # the battens
                t = b_ / 7
                p0 = Vector(sv[0]).lerp(Vector(sv[3]), t)
                p1 = Vector(sv[1]).lerp(Vector(sv[2]), t)
                mb.cyl(p0 + Vector((0, 0.35, 0)), p1 + Vector((0, 0.35, 0)), 0.09, 0.09, JSAIL_DK, n=4)
                mb.cyl(p0 + Vector((0, 0.25, 0)), p1 + Vector((0, 0.25, 0)), 0.09, 0.09, JSAIL_DK, n=4)
        return mb.build(name)

    JUNKS = []
    for k, (y, x0, x1, L_) in enumerate(((-125.0, 12.0, -22.0, 24.0), (-215.0, -40.0, -8.0, 20.0))):
        j = junk(f'hk_junk{k}', L_)
        j.rotation_euler[2] = math.pi if x1 < x0 else 0.0
        for f in (0, NK - 1):
            j.location = (x0 + (x1 - x0) * f / max(1, NK - 1), y, 0)
            j.keyframe_insert('location', frame=f)
        for fc in j.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
        harb_obs.append(j)
    # the harbour drifts past as the cutter gets under way; built facing the camera, the empty turned to the ship
    for ob in harb_obs:
        if ob:
            ob.parent = HARB
            if ob.name.startswith(('hk_shore', 'hk_praya', 'hk_cityhall', 'hk_peak', 'hk_villas', 'hk_trees', 'hk_palm')):
                ob.location = (0.0, 95.0, 0.0)                  # (the waterfront brought in closer: it reads bigger)
    HYAW = 66.0                                                 # the harbour's -Y (the shore) lies at the camera's bearing
    for f in (0, NK - 1):
        u = f / max(1, NK - 1)
        HARB.location = (-1.6 * u * NK / FPS, 0.0, 0.0)
        HARB.rotation_euler = (0, 0, math.radians(HYAW + 0.9 * u))
        HARB.keyframe_insert('location', frame=f)
        HARB.keyframe_insert('rotation_euler', frame=f)
    for fc in HARB.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

    # ============================================================ the cutter (deck z 0, bow +x)
    def hw(x):
        if x > 8:
            return 5.0 * max(0.0, 1 - ((x - 8) / 25.5) ** 2) ** 0.6
        if x < -24:
            return 5.0 * max(0.0, 1 - ((x + 24) / 9.6) ** 2) ** 0.5
        return 5.0
    SHIP, DECK = MB(), MB()
    xs = [-33.5 + i * 0.5 for i in range(134)]
    lanes = [i * 0.17 - 5.1 for i in range(61)]
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(lanes, lanes[1:]):
            h0, h1 = hw(x0), hw(x1)
            if min(abs(y0), abs(y1)) > min(h0, h1) - 0.1:
                continue
            k = int((x0 * 2 + 101) // 6 + y0 * 37) % 5
            DECK.poly([(x0, max(-h0, y0), 0.0), (x1, max(-h1, y0), 0.0), (x1, min(h1, y1), 0.0), (x0, min(h0, y1), 0.0)], [(0, 1, 2, 3)],
                      (PLANK, PLANK2, PLANK, PLANK2, '#c9ac7c')[k])
        for y0 in lanes[::1]:                                   # the caulked seams (thin dark lines along the planks)
            if abs(y0) < min(hw(x0), hw(x1)) - 0.2:
                DECK.poly([(x0, y0 - 0.008, 0.002), (x1, y0 - 0.008, 0.002), (x1, y0 + 0.008, 0.002), (x0, y0 + 0.008, 0.002)], [(0, 1, 2, 3)], PLANK_DK)
    # the bulwarks: the inner face, the cap rail, stanchions every 1.2 m; the hull side down to the water
    for s in (-1, 1):
        for x0, x1 in zip(xs, xs[1:]):
            h0, h1 = hw(x0), hw(x1)
            SHIP.poly([(x0, s * (h0 - 0.12), 0.0), (x1, s * (h1 - 0.12), 0.0), (x1, s * (h1 - 0.12), 1.0), (x0, s * (h0 - 0.12), 1.0)],
                      [(0, 1, 2, 3), (3, 2, 1, 0)], GREY_IN)
            SHIP.poly([(x0, s * h0, WZ - 0.3), (x1, s * h1, WZ - 0.3), (x1, s * h1, 1.0), (x0, s * h0, 1.0)], [(0, 1, 2, 3), (3, 2, 1, 0)], GREY)
            SHIP.poly([(x0, s * (h0 - 0.2), 1.0), (x1, s * (h1 - 0.2), 1.0), (x1, s * (h1 + 0.06), 1.0), (x0, s * (h0 + 0.06), 1.0)],
                      [(0, 1, 2, 3), (3, 2, 1, 0)], GREY_LT)
            SHIP.poly([(x0, s * (h0 - 0.2), 1.08), (x1, s * (h1 - 0.2), 1.08), (x1, s * (h1 + 0.06), 1.08), (x0, s * (h0 + 0.06), 1.08)],
                      [(0, 1, 2, 3), (3, 2, 1, 0)], GREY_LT)
            SHIP.poly([(x0, s * (h0 - 0.2), 1.0), (x1, s * (h1 - 0.2), 1.0), (x1, s * (h1 - 0.2), 1.08), (x0, s * (h0 - 0.2), 1.08)],
                      [(0, 1, 2, 3), (3, 2, 1, 0)], GREY_LT)
        for k in range(55):
            x = -32 + k * 1.2
            h = hw(x)
            if h > 0.5:
                SHIP.box(x - 0.05, s * (h - 0.12), 0.0, x + 0.05, s * (h - 0.24), 1.0, GREY_DK)
    # deckhouse amidships, funnel (buff-grey, black top), skylight, ventilators, the steering wheel aft
    SHIP.box(-5, -2.6, 0, 13, 2.6, 2.3, '#b4b6ae')
    SHIP.box(-5.3, -2.9, 2.3, 13.3, 2.9, 2.45, GREY_DK)
    for k in range(7):
        SHIP.box(-4 + k * 2.4, -2.61, 1.0, -3.3 + k * 2.4, -2.6, 1.7, '#3a3a38')
    SHIP.cyl((6, 0, 2.4), (6, 0, 11.5), 1.15, 1.1, BUFF, n=12)
    SHIP.cyl((6, 0, 10.4), (6, 0, 11.6), 1.12, 1.12, BLACK, n=12)
    SHIP.box(-15.5, -1.0, 0, -13.5, 1.0, 0.7, '#9a7e58')
    SHIP.box(-15.6, -1.1, 0.7, -13.4, 1.1, 0.8, GREY_DK)
    for (vx, vy) in ((-8, 1.9), (15, 1.8)):
        SHIP.cyl((vx, vy, 0), (vx, vy, 2.0), 0.22, 0.22, GREY_LT, n=8)
        SHIP.cyl((vx, vy, 2.0), (vx - 0.35, vy, 2.5), 0.38, 0.45, GREY_LT, n=8)
    SHIP.cyl((-27, 0, 0), (-27, 0, 1.0), 0.08, 0.08, MAST, n=6)
    SHIP.cyl((-27, -0.3, 1.25), (-27, 0.3, 1.25), 0.65, 0.65, MAST, n=12, caps=False)
    # the three masts (fore, main, mizzen: the McCulloch's barkentine rig; the detail sheet's two masts are wrong),
    # square yards furled on the fore, gaff booms with furled sails on the main and mizzen; shrouds and ratlines
    MASTS = [(21.0, 27.0), (-6.5, 28.0), (-19.0, 23.0)]
    RIG = MB()
    for mx, mh in MASTS:
        RIG.cyl((mx, 0, 0), (mx, 0, mh), 0.24, 0.12, MAST, n=8)
        for s in (-1, 1):
            top = Vector((mx, 0, mh * 0.62))
            base = [Vector((mx - 1.4 + k * 0.7, s * (hw(mx) + 0.05), 1.0)) for k in range(4)]
            for b in base:
                RIG.cyl(b, top + Vector((0, s * 0.2, 0)), 0.016, 0.013, IRON, n=4)
            for r in range(1, 22):                              # ratlines
                t = r / 23
                p0 = base[0].lerp(top, t)
                p1 = base[-1].lerp(top, t)
                RIG.cyl(p0, p1, 0.007, 0.007, IRON, n=3, caps=False)
    for z, Ly in ((12.5, 8.5), (17.0, 7.0), (21.0, 5.5)):       # the fore yards with their furled square sails
        RIG.cyl((21, -Ly, z), (21, Ly, z), 0.13, 0.13, MAST, n=6)
        RIG.cyl((21.15, -Ly * 0.92, z - 0.25), (21.15, Ly * 0.92, z - 0.25), 0.28, 0.28, SAILC, n=6)
    for mx, mh in MASTS[1:]:                                    # gaff booms and furled fore-and-aft sails
        RIG.cyl((mx, 0, 2.4), (mx - 11, 0, 2.9), 0.11, 0.09, MAST, n=6)
        RIG.cyl((mx - 0.5, 0, 2.75), (mx - 10.5, 0, 3.2), 0.32, 0.22, SAILC, n=6)
        RIG.cyl((mx, 0, mh * 0.55), (mx - 8, 0, mh * 0.55 + 2.4), 0.09, 0.08, MAST, n=6)
    RIG.cyl((21, 0, 26), (36, 0, 2.5), 0.03, 0.03, IRON, n=4)   # the forestay to the bowsprit
    RIG.cyl((33, 0, 1.2), (39, 0, 2.6), 0.16, 0.1, MAST, n=6)
    RIG.cyl((-19, 0, 22.5), (-33, 0, 1.2), 0.03, 0.03, IRON, n=4)
    RIG.cyl((-6.5, 0, 27.5), (-19, 0, 22.5), 0.025, 0.025, IRON, n=4)
    RIG.cyl((-6.5, 0, 27.5), (21, 0, 26.5), 0.025, 0.025, IRON, n=4)
    # the after sponson gun under canvas (no firing), a coil of line, a few deck boxes
    GUN = MB()                                                  # the 3-inch gun under a lashed canvas cover
    GUN.obox((-8.6, -3.9, 0.55), (0.9, 0.55, 0.55), 6, CANVAS, rx=4)
    GUN.obox((-8.4, -3.9, 1.12), (0.75, 0.42, 0.08), 6, CANVAS_DK)
    GUN.cyl((-7.8, -3.95, 0.95), (-6.0, -4.15, 1.05), 0.2, 0.15, CANVAS, n=6)
    for k in range(3):
        GUN.obox((-9.2 + k * 0.55, -3.9, 0.6), (0.04, 0.58, 0.58), 6, ROPE)
    GUN.build('hk_gun_canvas')
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.35, radius2=0.35, depth=0.12)
    coil = CG['obj_from_bm']('hk_coil_a', bm, ROPE)
    ALL.append(coil)
    for k, (cx, cy, rr0) in enumerate(((-17.5, -2.4, 0.62), (-17.5, -2.4, 0.48), (-17.5, -2.4, 0.34))):
        bpy.ops.mesh.primitive_torus_add(major_radius=rr0, minor_radius=0.05, major_segments=16, minor_segments=4, location=(cx, cy, 0.05 + k * 0.07))
        t_ = bpy.context.active_object
        t_.name = f'hk_coil{k}'
        t_.data.materials.append(mat(ROPE))
        ALL.append(t_)
    SHIP.box(-23.5, 2.6, 0, -22.3, 3.6, 0.6, '#7a6448')
    SHIP.box(-23.5, 2.6, 0.6, -22.8, 3.3, 1.0, '#6a563e')
    SHIP.build('hk_ship')
    DECK.build('hk_deck')
    rig_ob = RIG.build('hk_rig')
    for ob in (coil,):
        ob.location = (-17.5, -2.4, 0.02)
    # funnel smoke, drifting aft-to-starboard across the top of the frame
    smk = FXG['soft_mat']('smoke', '#d9d2c6', '#8f8a84', alpha=0.4, shadows=False)
    # (round 2: a following breeze carries it forward over the starboard bow, so it crosses the top of the frame)
    smk_f = FXG['soft_mat']('funnel_smoke', '#cfc8bc', '#77726c', alpha=0.42, shadows=False)
    PL = FXG['Plume']('funnel', (6, 0, 11.6), smk_f, n=18, r0=1.0, r1=4.6, rise=4.5, drift=(54.0, -24.0, 0.0), life=7.5, seed=8, sub=2)
    PL.key(KF, [20.0 + TQ[f] for f in KF])
    # the wake: the bow wave's feathered wavelets standing off the starboard side (two sets that change places, on fours)
    for wset in (0, 1):
        WK = MB()
        xw = 33.0 - wset * 1.3
        kk = 0
        while xw > -70.0:
            yw_ = -5.2 - (33.0 - xw) * math.tan(math.radians(38.0))
            Lw = rr.uniform(6.0, 12.0) * (1 + (33.0 - xw) / 90.0)
            aw = math.radians(205.0 + rr.uniform(-8, 8))
            ww = rr.uniform(0.35, 0.8)
            ex, ey = xw + math.cos(aw) * Lw, yw_ + math.sin(aw) * Lw - Lw * 0.25
            WK.poly([(xw, yw_, WZ + 0.05), (ex, ey, WZ + 0.05), (xw - ww * 2.2, yw_ - ww, WZ + 0.05)], [(0, 1, 2)], FOAM if kk % 3 else '#b9d0cc')
            if kk % 2:
                WK.poly([(xw - 1.0, yw_ - 2.0, WZ + 0.045), (ex - 2.5, ey - 1.6, WZ + 0.045), (xw - 2.4, yw_ - 2.6, WZ + 0.045)], [(0, 1, 2)], SEA_LT)
            xw -= rr.uniform(2.0, 3.2)
            kk += 1
        wk = WK.build(f'hk_wake{wset}')
        for f in range(0, NK, 4):
            wk.hide_render = ((f // 4) % 2) != wset
            wk.keyframe_insert('hide_render', frame=f)
        _const(wk)
    for k, st in enumerate(STACKS[1:2]):                        # a merchant steamer's thread of smoke on the far side
        pl = FXG['Plume'](f'stack{k}', st, smk, n=8, r0=1.5, r1=10, rise=40, drift=(60, 20, 0), life=12.0, seed=30 + k)
        pl.key(KF, [20.0 + TQ[f] for f in KF])
        for ob, *_ in pl.puffs:
            ob.parent = HARB
    cm = FXG['soft_mat']('cloud', '#f8e2c0', '#b9aaa0', shadows=False)
    for k in range(10):
        x, y = rr.uniform(-3000, 4500), rr.uniform(-5200, -2600)
        c_ = FXG['cloud'](f'cloud{k}', (x, y, rr.uniform(900, 1500)), rr.uniform(600, 1200), rr.uniform(120, 220), cm, seed=20 + k)
        if c_:
            c_.parent = HARB
    for ob in bpy.data.objects:                                 # (the bank clouds made above were parented already)
        if ob.name.startswith('cloud') and ob.parent is None:
            ob.parent = HARB
    BIRDS = [L['flyer']('gull0', (-40, -60, 14), (40, -30, 18), 0.0, 6.0, col='#ece9e2', span=0.9, flap=0.7, rate=2.4),
             L['flyer']('gull1', (30, -90, 22), (-50, -50, 16), 0.5, 6.5, col='#e4e0d8', span=0.9, flap=0.7, rate=2.1)]

    # ---- people: Aguinaldo at the starboard rail, back to us; a seaman coiling a line, far left (port side)
    AG = Vector((-12.9, -4.45, 0.0))
    AGC = 'aguinaldo98v2' if 's150' in sprite_cells('c_aguinaldo98v2') else 'aguinaldo98'
    stander('aguinaldo', AGC, AG.x, AG.y, 180.0 - 15.0)
    life('aguinaldo', roll=(0.25, 6.0, 0.0), cell='s150' if AGC.endswith('v2') else 'tb2', flip=False)
    stander('seaman', 'seaman', -7.0, -2.2, 120.0)
    life('seaman', roll=False, cell='pa3', flip=False)
    stander('seaman2', 'seaman', 16.0, -2.0, 60.0)
    life('seaman2', roll=False)

    # ---- camera: 35 mm at 1.6 m on the aft deck, a slow lateral track left (0.8 m); the harbour drifts
    CA = Vector((-22.3, -2.85, 1.6))
    view = Vector((math.cos(math.radians(-17)), math.sin(math.radians(-17)), 0))
    left = Vector((-view.y, view.x, 0))
    AIM = CA + view * 60 + Vector((0, 0, 2.4))
    SHOTS['hk1'] = [(0.0, tuple(CA), tuple(AIM), 35.0), (BT['len'], tuple(CA + left * 0.8 + view * 0.15), tuple(AIM + left * 2.0), 35.0)]
    FOCUS['hk1'] = [(0.0, AG + Vector((0, 0, 1.3)))]
    FSTOP['hk1'] = 2.2
    LOOK = ((0.86, 0.42, -0.30), 4.0, (1.0, 0.78, 0.55), 2.0, '#86a3bc', '#f2d2a2', (80.0, 2600.0, 0.42), '#f0d6b0', '#9fb0c8', 0.75)
    SUNYAW = HYAW                                               # (the sun is set in the harbour's frame: from the WSW)

# =====================================================================================================================
else:
    _MF = os.path.join(HERE, 'ch3_manila.py')                    # Manila (M1-M5): round 2's set, people and cameras
    exec(compile(open(_MF, encoding='utf-8').read(), _MF, 'exec'), globals())

print('CH3 people:', len(PEOPLE), flush=True)

# ================================================================ light
SD, SE, SCOL, SANG, SKY0, SKY1, HAZE, HAZEC, FILLC, FILL = LOOK
sun = bpy.data.objects['sun']
sd = Matrix.Rotation(math.radians(SUNYAW), 3, 'Z') @ Vector(SD).normalized() if HK else Vector(SD).normalized()
if HK:                                                          # (SD is in the harbour's frame, where -Y is south)
    sd = Matrix.Rotation(math.radians(SUNYAW), 3, 'Z') @ Vector((SD[0], -SD[1], SD[2])).normalized()
sun.rotation_euler = sd.to_track_quat('-Z', 'Y').to_euler()
sun.data.energy, sun.data.color, sun.data.angle = SE, SCOL, math.radians(SANG)
sun.data.shadow_cascade_max_distance = {'hk1': 60, 'm1': 260, 'm2': 380, 'm3': 260, 'm4': 420, 'm5': 140}[CAMN]
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8
ramp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
ramp.color_ramp.elements[0].color = lin(SKY0)
ramp.color_ramp.elements[1].color = lin(SKY1)
ramp.color_ramp.elements[1].position = 0.6
LK = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
RULES = {EARTH: (0.1, 0.12, None, 1.0), EARTH_LT: (0.06, 0.3, None, 1.0), EARTH_DK: (0.06, 0.3, None, 1.0), GRASS: (0.06, 0.01, None, 1.0),
         STONE: (0.14, 0.4, 0.5, 0.86), STONE_DK: (0.12, 0.4, 0.5, 0.86), PLANK: (0.05, 1.2, None, 1.0), PLANK2: (0.05, 1.2, None, 1.0),
         SEA: (0.04, 0.01, None, 1.0), SEA2: (0.04, 0.01, None, 1.0), GREY: (0.04, 0.6, None, 1.0), GREY_IN: (0.04, 0.6, None, 1.0),
         TILE: (0.1, 0.3, None, 1.0), PADDY_W: (0.05, 0.02, None, 1.0), RICE: (0.06, 0.05, None, 1.0)}
for c in PEAK:
    RULES[c] = (0.04, 0.003, None, 1.0)
for c in ('#b0302a', '#e2b64a', '#ece8dc'):                    # the flags: plain cloth, no facets
    RULES[c] = (0.0, 1.0, None, 1.0)
RULES.update(globals().get('EXTRA_RULES', {}))
LK['finish'](sc, rules=RULES, haze=HAZE, shadow_fill=FILLC, fill_strength=FILL)
sc.view_layers[0].use_pass_z = True
ct = sc.node_tree
rlay = [n for n in ct.nodes if n.type == 'R_LAYERS'][0]
mmul = [n for n in ct.nodes if n.type == 'MATH'][0]
mixn = [n for n in ct.nodes if n.type == 'MIX_RGB'][0]
mixn.inputs[2].default_value = lin(HAZEC)
gt = ct.nodes.new('CompositorNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 50000.0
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

# ================================================================ cameras (rig + aim empty, Bezier keys, focus per frame)
cam, aim = sc.camera, bpy.data.objects['target']
for ob in (cam, aim):
    ob.animation_data_clear()
cam.constraints.clear()
rig = empty('cam_rig', (0, 0, 0))
cam.parent = rig
cam.location, cam.rotation_euler = (0, 0, 0), (0, 0, 0)
tt = rig.constraints.new('TRACK_TO')
tt.target, tt.track_axis, tt.up_axis = aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
cam.data.clip_start, cam.data.clip_end = (0.05, 60000) if HK else (0.15, 40000)
cam.data.sensor_fit, cam.data.sensor_width = 'HORIZONTAL', 36.0
cam.data.dof.use_dof = True
cam.data.dof.focus_object = None
SK = SHOTS[CAMN]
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


def _ev(idb, path, f):
    act = idb.animation_data.action
    return [act.fcurves.find(path, index=i).evaluate(f) for i in range(3)]


if CAMN == 'm2':
    # the arc: a Bezier on the aim swings between near and far keys; ease the view's yaw and pitch instead (as kawit K4)
    kt = [t for t, p, l, n in SK]
    yaws, pits = [], []
    for t, p, l, n in SK:
        d = Vector(l) - Vector(p)
        yaws.append(math.atan2(d.y, d.x))
        pits.append(math.atan2(d.z, d.to_2d().length))
    for i in range(1, len(yaws)):
        while yaws[i] - yaws[i - 1] > math.pi:
            yaws[i] -= 2 * math.pi
        while yaws[i] - yaws[i - 1] < -math.pi:
            yaws[i] += 2 * math.pi

    def _ease(ts, ys, t):
        if t <= ts[0]:
            return ys[0]
        if t >= ts[-1]:
            return ys[-1]
        i = max(j for j in range(len(ts) - 1) if ts[j] <= t)
        u = (t - ts[i]) / (ts[i + 1] - ts[i])
        # (a gentle drift on the first and last legs, the full ease across the arc)
        return ys[i] + (ys[i + 1] - ys[i]) * (u if i in (0, len(ts) - 2) else smoother(u))
    aim.animation_data_clear()
    for f in range(NK):
        rp = Vector(_ev(rig, 'location', f))
        yw, pt = _ease(kt, yaws, f / FPS), _ease(kt, pits, f / FPS)
        aim.location = rp + Vector((math.cos(yw) * math.cos(pt), math.sin(yw) * math.cos(pt), math.sin(pt))) * 30.0
        aim.keyframe_insert('location', frame=f)
if HK:
    # the deck lifts and rolls a little as she gets under way (stepped smooth, no jitter)
    pts_ = [Vector(_ev(rig, 'location', f)) for f in range(NK)]
    rig.animation_data_clear()
    for f in range(NK):
        t = f / FPS
        rig.location = pts_[f] + Vector((0, 0.02 * math.sin(t * 0.9), 0.035 * math.sin(t * 1.3 + 0.6)))
        rig.keyframe_insert('location', frame=f)
cam.data.dof.aperture_fstop = float(os.environ.get('FSTOP', FSTOP[CAMN]))
sc.render.use_motion_blur = not os.environ.get('NOMB')
sc.eevee.motion_blur_shutter = 0.5
sc.eevee.motion_blur_position = 'CENTER'
FK = FOCUS[CAMN]
for f in range(NK):
    t = f / FPS
    p_ = Vector(_ev(rig, 'location', f))
    dist = lambda v: v if isinstance(v, (int, float)) else max(0.3, (v - p_).length)
    if t <= FK[0][0] or len(FK) == 1:
        d_ = dist(FK[0][1])
    elif t >= FK[-1][0]:
        d_ = dist(FK[-1][1])
    else:
        i = max(j for j in range(len(FK)) if FK[j][0] <= t)
        (ta, va), (tb_, vb) = FK[i], FK[i + 1]
        u = smoother((t - ta) / max(1e-6, tb_ - ta))
        da, db = dist(va), dist(vb)
        d_ = math.exp(math.log(da) + (math.log(db) - math.log(da)) * u)
    cam.data.dof.focus_distance = d_
    cam.data.dof.keyframe_insert('focus_distance', frame=f)

# ================================================================ render
CX_ = {'__name__': 'card_extras'}
exec(compile(open(os.path.join(EP2, 'card_extras.py'), encoding='utf-8').read(), os.path.join(EP2, 'card_extras.py'), 'exec'), CX_)
# Walk kits of six drawings alternate the legs (ep3/tools/SPRITES_EP3_STATUS.md): one pass is two steps. card_extras
# reads every kit as one step a pass (the Ep 2 kits), which would make these men patter at twice the pace of the ground
# they cover. For six-drawing kits the drawing is picked from the distance walked at a fixed stride, the same for every
# kit of the set, so a column keeps one cadence whatever angle each man is seen from.
STRIDE = float(os.environ.get('STRIDE', '0.43'))               # one step, in figure heights
_stepped0 = CX_['_stepped']


def _stepped6(root, tr, d, cells, st, key, seq, scene, card):
    n_ = len(seq)
    if n_ < 6:
        return _stepped0(root, tr, d, cells, st, key, seq, scene, card)
    f0, P_, S_ = tr
    i = max(0, min(len(S_) - 1, scene.frame_current - f0))
    fh = 1.7 * root.matrix_world.to_scale().z / CX_['K_KIT'] * 0.93
    cyc = 2.0 * STRIDE * fh
    u = (S_[i] + float(root.get('walk_phase', 0)) * cyc / n_) % cyc
    k = min(n_ - 1, int(u / (cyc / n_)))
    hold = 0.0 if os.environ.get('NOHOLD') else (u - k * cyc / n_)
    return seq[k], CX_['_at_s'](tr, S_[i] - hold)


CX_['_stepped'] = _stepped6
if os.environ.get('CARDS'):
    CX_['install']()
CP['install']()
W_, H_ = (int(v) for v in os.environ.get('PX', '1920x1080').split('x'))
sc.render.resolution_x, sc.render.resolution_y = W_, H_
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
if MODE == 'still':
    jobs = [(FRAME, os.path.join(OUT, f'ch3_{CAMN}_f{FRAME:03d}.png'))]
else:
    d_ = os.path.join(OUT, CAMN)
    os.makedirs(d_, exist_ok=True)
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(0, N, int(os.environ.get('STEP', '1')))
    jobs = [(f, os.path.join(d_, f'{f:04d}.png')) for f in FR]
print('CH3 built:', CAMN, MODE, 'frames', N, 'objects', len(bpy.data.objects),
      'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render), flush=True)
for f, path in jobs:
    if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t, 2), flush=True)
