# Ep 3 ch 4-5 (scenes/ch45_SHOTS.md): the coaling station (CS1-CS2), the stokehold and the coal hop (SH1), Manila Bay in
# the summer of 1898 (MB1-MB2).
#
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep3/blender/ch45.py -- <out_dir> [scale%] [mode]
#   (Blender 4.1, EEVEE legacy; CARDS=1 swaps the kit people for the flat cards)
#   mode (or $MODE): still (default)  one frame of $CAM -> <out_dir>/ch45_<cam>_f<frame>.png ($FRAME, or FRAME=last)
#                    move             the whole move -> <out_dir>/<cam>/0000.png ... (resumable; FORCE=1 redoes)
#   CAM   cs1  the station from the water: the rock island, lighthouse, coal shed and heaps, the plank pier, the white and
#              buff cruiser with a coal lighter alongside and the basket chain up her side; 35 mm truck right 1.2 m
#         cs2  the coal port: low in the lighter, up the stepped stages; the chain passes baskets up; at the top a sailor
#              in the port tips a basket in a black spill (cut on the tip); 50 mm crane up 0.8 m
#         sh1  the stokehold: behind the stoker as he throws coal into the open furnace door; the push follows the coal
#              in until the glow fills the frame and the flames flatten into the ember field (GLOW frame = the map dissolve)
#         mb1  Manila Bay from the deck of a grey American cruiser: the gun and rail soft; white German cruisers at anchor
#              across the hazy anchorage, Cavite beyond, a squall; 50 mm drift left 1 m
#         mb2  watching: 100 mm on the white three-funnel Kaiserin Augusta at 600 m, a launch crossing; rack from the
#              deck telescope (2 m) to the ship on "watching"
#   environment: FRAME, FRAMES=a,b,c, STEP=n, FORCE=1, PX=1920x1080, SAMPLES, NOMB=1
#
# Layouts (metres, z up, +x east, +y north).
#  CS: the sea at z 0. The cruiser (the shared model, peacetime white and buff, 84 m) lies along x, centre (20, 50), port
#    side (y 43.5) to the south and the camera. The island's centre (-66, 74), the shed on a shelf on its south-east side,
#    the pier from the shelf out to the ship's stern. A coal lighter lies along her port side (x -4..12) with three hung
#    stages up to a coal port at x 7.9. Sun from the south-west, morning (camera-left in both shots).
#  SH: the boiler face in the plane y 0, facing -y; furnace doors at x -1.25 (open), 0 (open, the hero), 1.25 (shut),
#    their centres at z 1.0. The stoker at (-0.62, -0.95) throws into the middle door. The fire chamber behind the doors
#    (x +-0.8, y 0.25..1.8); the ember sheet at y 1.75 fills the final frame. Floor z 0, deckhead 4.5.
#  MB: our grey cruiser (Olympia) along x at the origin, the camera on her port bow looking south across the anchorage:
#    Irene (-260, -520), Kaiserin Augusta (150, -950), Kaiser (520, -760), grey Baltimore (980, -1480) and Raleigh
#    (-820, -1350); Cavite's shore along y -2600; hills to y -9000; a squall to the south-east. MB2's camera sits on a
#    second grey ship's deck 590 m from the Kaiserin Augusta.
# Timing: ep3/blender/ch45_edit.py. Log: ep3/blender/NOTES_ch45.md.
import bpy, bmesh, math, os, sys, random, time, zlib, json
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep3_preview', 'ch45'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE') or (argv[2] if len(argv) > 2 else 'still')
CAMN = os.environ.get('CAM', 'cs1')
SET = CAMN[:2]
EP1 = os.path.join(ROOT, 'ep1', 'blender')
EP2 = os.path.join(ROOT, 'ep2', 'blender')
KIT = os.path.join(ROOT, 'tests', 'blender_church')

# ---- the kit (as kawit.py / ch3.py): helpers, light, sky and compositor from the church scene, the people library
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
ED = {'__name__': 'ch45_edit'}
exec(compile(open(os.path.join(HERE, 'ch45_edit.py'), encoding='utf-8').read(), os.path.join(HERE, 'ch45_edit.py'), 'exec'), ED)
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


def emat(name, col, s=1.0, alpha=None):
    """a flat emissive material (fire, glass, glints); alpha < 1 blends it"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = lin(col)
    em.inputs['Strength'].default_value = s
    out = nt.nodes['Material Output']
    if alpha is None:
        nt.links.new(em.outputs[0], out.inputs[0])
    else:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs['Fac'].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
        m.blend_method = 'BLEND'
        m.shadow_method = 'NONE'
    return m


ALL = []


class MB:
    """one mesh from many coloured boxes and polygons (several materials) - as kawit.py / ch3.py"""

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
        z0, z1 = min(z0, z1), max(z0, z1)
        vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        s.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)

    def obox(s, c, half, yaw, col, rx=0.0, ry=0.0):
        R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(ry), 3, 'Y') @ Matrix.Rotation(math.radians(rx), 3, 'X')
        vs = [Vector(c) + R_ @ Vector((x * half[0], y * half[1], z * half[2])) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
        s.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)

    def cyl(s, p0, p1, r0, r1, col, n=6, caps=True, sy=1.0):
        p0, p1 = Vector(p0), Vector(p1)
        if (p1 - p0).length < 1e-6:
            return
        rot = (p1 - p0).to_track_quat('Z', 'Y').to_matrix()
        vs = [p0 + rot @ Vector((r0 * math.cos(2 * math.pi * k / n), sy * r0 * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        vs += [p1 + rot @ Vector((r1 * math.cos(2 * math.pi * k / n), sy * r1 * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        fs = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        if caps:
            fs += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        s.poly(vs, fs, col)

    def ocyl(s, c, z0, z1, rx, ry, col, n=12, taper=1.0):
        """an upright oval column (a funnel, a turret)"""
        vs = [(c[0] + rx * math.cos(2 * math.pi * k / n), c[1] + ry * math.sin(2 * math.pi * k / n), z0) for k in range(n)]
        vs += [(c[0] + rx * taper * math.cos(2 * math.pi * k / n), c[1] + ry * taper * math.sin(2 * math.pi * k / n), z1) for k in range(n)]
        fs = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        s.poly(vs, fs, col)

    def gable(s, x0, y0, x1, y1, z0, h, col, over=0.3, gcol=None):
        """a gabled roof, ridge along x"""
        x0, x1, y0, y1 = x0 - over, x1 + over, y0 - over, y1 + over
        yc = (y0 + y1) / 2
        vs = [(x0, y0, z0), (x1, y0, z0), (x1, yc, z0 + h), (x0, yc, z0 + h), (x0, y1, z0), (x1, y1, z0)]
        s.poly(vs, [(0, 1, 2, 3), (3, 2, 5, 4)], col)
        if gcol:
            s.poly([(x0 + over, y0 + over, z0), (x0 + over, y1 - over, z0), (x0 + over, yc, z0 + h - over * 0.6)], [(0, 1, 2)], gcol)
            s.poly([(x1 - over, y0 + over, z0), (x1 - over, y1 - over, z0), (x1 - over, yc, z0 + h - over * 0.6)], [(0, 1, 2)], gcol)

    def build(s, name, smooth=False, normals=False, parent=None):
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
        if normals:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        if parent:
            ob.parent = parent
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
        ob = CG['obj_from_bm'](name, s.bm, col) if isinstance(col, str) else None
        if ob is None:
            me = bpy.data.meshes.new(name)
            s.bm.to_mesh(me)
            s.bm.free()
            ob = bpy.data.objects.new(name, me)
            sc.collection.objects.link(ob)
            ob.data.materials.append(col)
        ALL.append(ob)
        return ob


def coal_heap(lm, cx, cy, z0, rx, ry, h, n, seed, chunk=0.22):
    """a heap of coal: a mound of faceted lumps, big ones at the base"""
    r_ = random.Random(seed)
    for k in range(n):
        a, d = r_.uniform(0, 6.283), r_.random() ** 0.6
        x, y = cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d
        z = z0 + h * max(0.0, 1 - d * d) * r_.uniform(0.7, 1.0)
        r = chunk * r_.uniform(0.6, 1.4) * (1.2 - 0.5 * (z - z0) / max(h, 0.01))
        lm.add((x, y, z), r, (1.0, r_.uniform(0.7, 1.2), r_.uniform(0.55, 0.9)), seed=seed * 1000 + k, sub=0, jit=0.3)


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
                if max(v.z for v in tri) < -0.6:
                    continue
                nrm = (tri[1] - tri[0]).cross(tri[2] - tri[0]).normalized()
                cen = (tri[0] + tri[1] + tri[2]) / 3
                mb.poly(tri, [(0, 1, 2)], colfun(cen, nrm, r_))


TRUNK = ['#8a7d6a', '#776b5a']
FROND = ['#5c7740', '#6b8646', '#53703b']


def palm(mbt, mbf, x, y, h, seed, L=3.8, n=11, z0=0.0):
    r_ = random.Random(seed)
    a = r_.uniform(0, 6.283)
    lean = r_.uniform(0.05, 0.18)
    dv = Vector((math.cos(a), math.sin(a), 0))
    P_ = lambda s: Vector((x, y, z0 - 0.1 + h * s)) + dv * (lean * h * s ** 1.7)
    for k in range(4):
        mbt.cyl(P_(k / 4), P_((k + 1) / 4), 0.22 - 0.06 * k / 4, 0.22 - 0.06 * (k + 1) / 4, TRUNK[k % 2], n=5, caps=False)
    top = P_(1.0)
    for k in range(n):
        ang = 6.283 * k / n + r_.uniform(-0.25, 0.25)
        up = r_.uniform(-0.45, 0.6)
        ca, sa = math.cos(ang), math.sin(ang)
        Lk = L * r_.uniform(0.8, 1.1)
        vs, fs = [], []
        seg = 4
        for i in range(seg + 1):
            s = i / seg
            px, pz = Lk * s, Lk * (up * s - 0.72 * s * s)
            w = 0.48 * math.sin(math.pi * min(1, s * 1.08)) + 0.03
            for dy, dz in ((-w, -0.35 * w), (0.0, 0.06), (w, -0.35 * w)):
                vs.append((top.x + px * ca - dy * sa, top.y + px * sa + dy * ca, top.z + pz + dz))
        for i in range(seg):
            b = i * 3
            fs += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]
        mbf.poly(vs, fs, FROND[k % 3])
    return top


def flag_obj(name, hoist_top, width, height, colfun, yaw, amp=0.07, speed=0.07, nx=16, ny=10, parent=None):
    """a cloth flag: a grid hoisted from hoist_top, flying along yaw (deg, 0 = +x); colfun(u, v) -> colour (u along the fly,
    v down from the top). A Wave modifier ripples it, stepped on twos"""
    mb = MB()
    vs = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            vs.append((i / nx * width, 0.0, -j / ny * height))
    R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    vs = [tuple(Vector(hoist_top) + R_ @ Vector(v)) for v in vs]
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            mb.poly([vs[a], vs[a + 1], vs[a + nx + 2], vs[a + nx + 1]], [(0, 1, 2, 3)], colfun((i + 0.5) / nx, (j + 0.5) / ny))
    ob = mb.build(name)
    for m in ob.data.materials:
        m.use_backface_culling = False
    vg = ob.vertex_groups.new(name='fly')
    for k, v in enumerate(ob.data.vertices):
        vg.add([k], ((k % (nx + 1)) / nx) ** 0.8, 'REPLACE')
    wv = ob.modifiers.new('ripple', 'WAVE')
    wv.use_x, wv.use_y, wv.use_normal = True, False, True
    wv.height, wv.width, wv.speed, wv.narrowness = amp * width, width * 0.45, speed, 1.0
    wv.vertex_group = 'fly'
    for f in KF:
        wv.time_offset = TQ[f] * 24
        wv.keyframe_insert('time_offset', frame=f)
    _const(ob)
    if parent:
        ob.parent = parent
    return ob


def us_flag(u, v):
    if u < 0.4 and v < 0.54:
        return '#33406a'
    return '#b23a32' if int(v * 13) % 2 == 0 else '#ece6d8'


def de_ensign(u, v):
    """the Imperial naval ensign as plain shapes: white field, black cross, a black-white-red canton (no eagle)"""
    if u < 0.3 and v < 0.4:
        return ('#2a2826', '#ece6d8', '#b0302a')[min(2, int(v / 0.4 * 3))]
    if abs(u - 0.3) < 0.045 or abs(v - 0.5) < 0.07:
        return '#2a2826'
    return '#ece6d8'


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
            for f in KF:
                t = TQ[f] - t0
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


def specks(name, box_, n, m, size=0.012, drift=(0.05, 0.02, -0.02), seed=9):
    """dust motes hanging in the light: tiny flat flecks drifting slowly, on twos"""
    r_ = random.Random(seed)
    obs = []
    for k in range(n):
        s_ = size * r_.uniform(0.5, 1.6)
        ob = mesh_from(f'{name}{k}', [(0, 0, 0), (s_, 0, s_ * 0.4), (s_ * 0.3, 0, s_)], [(0, 1, 2)], '#2a2826')
        ob.data.materials.clear()
        ob.data.materials.append(m)
        b = Vector((r_.uniform(*box_[0]), r_.uniform(*box_[1]), r_.uniform(*box_[2])))
        ph = r_.uniform(0, 6.28)
        for f in KF:
            t = TQ[f]
            ob.location = b + Vector(drift) * t + Vector((0.03 * math.sin(t * 0.9 + ph), 0.02 * math.cos(t * 0.7 + ph), 0.03 * math.sin(t * 0.5 + ph)))
            ob.rotation_euler = (t * 0.8 + ph, ph, t * 0.6)
            ob.keyframe_insert('location', frame=f)
            ob.keyframe_insert('rotation_euler', frame=f)
        _const(ob)
        obs.append(ob)
    return obs


C_ = P['COSTUMES']
C_['porter98_m'] = dict(coat='#3e4670', skin='#b88a62', hair='#1f1a18', legs='#2a2a2c', shoes='#b88a62', parts=[])
C_['stoker98'] = dict(coat='#d8d2c2', skin='#c99a74', hair='#2a2420', legs='#2c3550', shoes='#1d1b1c', parts=[])
C_['seaman'] = dict(coat='#28324a', skin='#c99a74', hair='#2a2420', legs='#28324a', shoes='#1d1b1c', parts=[])
PH = {'porter98_m': 1.62 / 0.93, 'stoker98': 1.72 / 0.93, 'seaman': 1.70 / 0.93}
PEOPLE = []


def stander(name, costume, x, y, face, k=0.0, z=0.0, size=1.0):
    root, arm = person(name, costume, (x, y, z), -face)
    s_ = PH.get(costume, 1.7) / 1.7 * size
    root.scale = tuple(v * s_ for v in root.scale)
    stand(arm, max(NK, 2), pose=None, k=k)
    PEOPLE.append((name, root, arm))
    return root


def walker(name, costume, path, t0, speed, phase=0, size=1.0, z=None):
    pts = [Vector(p) if len(p) == 3 else Vector((p[0], p[1], z or 0.0)) for p in path]
    d = pts[1] - pts[0]
    root = stander(name, costume, pts[0].x, pts[0].y, math.degrees(math.atan2(d.x, d.y)), k=phase, size=size, z=pts[0].z)
    root['walk_phase'] = phase
    segs = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
    total = sum(s[2] for s in segs)
    for f in range(NK):
        s = (f / FPS - t0) * speed
        s = s % total if s > 0 else (s % total)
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


def bob(ob, amp_z, amp_roll, per, ph=0.0, base=None):
    """a hull riding the swell: rise and roll, on twos"""
    base = Vector(base or ob.location)
    r0 = ob.rotation_euler.copy()
    for f in KF:
        t = TQ[f]
        ob.location = base + Vector((0, 0, amp_z * math.sin(2 * math.pi * t / per + ph)))
        ob.rotation_euler = (r0.x + math.radians(amp_roll) * math.sin(2 * math.pi * t / per + ph + 1.1), r0.y, r0.z)
        ob.keyframe_insert('location', frame=f)
        ob.keyframe_insert('rotation_euler', frame=f)
    _const(ob)


def basket(mb, c, r=0.3, h=0.3, full=True, seed=0, tilt=None):
    """a round coal basket: woven bands, a dark rim, a crown of coal lumps (c = the bottom centre)"""
    c = Vector(c)
    bands = ('#a8865a', '#94744c', '#b39265', '#8a6c46')
    for k in range(4):
        z0, z1 = h * k / 4, h * (k + 1) / 4
        mb.cyl(c + Vector((0, 0, z0)), c + Vector((0, 0, z1)), r * (0.72 + 0.28 * k / 4), r * (0.72 + 0.28 * (k + 1) / 4), bands[k], n=10, caps=(k == 0))
    mb.cyl(c + Vector((0, 0, h - 0.01)), c + Vector((0, 0, h + 0.035)), r * 1.04, r * 1.04, '#6e5536', n=10, caps=False)
    if full:
        r_ = random.Random(seed)
        mb.cyl(c + Vector((0, 0, h - 0.04)), c + Vector((0, 0, h + 0.02)), r * 0.98, r * 0.9, '#25252a', n=10)
        for k in range(9):
            a, d = r_.uniform(0, 6.283), r_.uniform(0, 0.75) * r
            mb.obox(c + Vector((math.cos(a) * d, math.sin(a) * d, h + 0.03 + r_.uniform(0, 0.08))), (0.06, 0.05, 0.045),
                    r_.uniform(0, 180), r_.choice(('#2a2a2e', '#36363c', '#1e1e22')), rx=r_.uniform(-30, 30))


# =====================================================================================================================
# CS2 round 2 (Dec 3): the basket chain with real handoffs (NOTES_ch45.md "Round 2"). The porters are cards built
# here, not the hook's kit people: c_porter98_m ph1 RECEIVE / ph2 CARRY / ph3 PASS UP (sprite round 8: empty hands
# round a rim) and, for the loader in the lighter, the drawn-basket pc1-pc3. set.json carries each cell's drawn grips
# ('hand'), the rim centre they hold ('rim') and the feet's centre ('foot_x', the anchor: a pose change never moves
# the feet). A basket is a 3D prop that always sits in its holder's drawn hands. It changes holder only inside a grip
# window with both men's hands on it: the receiver's card leans so his rim lands on the giver's (solved per frame
# from the real camera, eased in and out). The basket sits on the camera ray through the hands, just behind the card
# planes, so the drawn hands are always in front of it, on the rim. Cycle per man (one basket every CH_P s):
#   RECEIVE ph1 mirrored (facing down the chain, leaning to the man below) - grip window - CARRY ph2 mirrored -
#   turn: CARRY ph2 facing up the chain - PASS UP ph3 (the man above's grip window) - release: back to ph1 mirrored.
# The top man hands into the coal port with ph1 facing up (his low reach is the port's height); the sailor (c_seaman
# pa1, the hook's card) holds the hero basket at the pivot where the old shot's tip starts, so the tip and the
# spill play as before. The loader in the lighter keeps the drawn basket (pc1 stoop, out of frame > pc2 > pc3
# overhead); halfway through his grip window he lets go (crossfade to ph1) and the 3D basket takes the drawn one's
# place in the receiver's hands. CHAIN1=1 brings back the round 1 chain (cell swaps).
CHAIN2 = CAMN == 'cs2' and not os.environ.get('CHAIN1')
CH_SET = CAMN in ('cs1', 'cs2') and not os.environ.get('CHAIN1')   # (r3: CS1 hangs the same stages, its far men on them)
BASK_R, BASK_H = 0.19, 0.2              # the drawn baskets measure ~0.36 m across, ~0.18 m deep at 1.62 m per 678 px
CH_P, CH_D, CH_GW = 1.8, 0.9, 0.3       # a basket enters every 1.8 s, climbs one man every 0.9 s; grip window 0.3 s
CH_HERO_T = 4.4                         # the hero basket reaches the sailor (the tip is BT['tip'] = 5.67 s)
CH_TOP = 4                              # men 0 (the loader in the lighter, below the frame) .. 4 (the top man); 5 = the sailor
_PS, _PCM = {}, {}


def pset():
    if not _PS:
        d = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_porter98_m')
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
        rim = dict(st['rim'])
        rim['pc3'] = [187, 40]          # the drawn basket's rim centre in pc3 (measured at 3x)
        _PS.update(dir=d, st=st, cells=cells, rim=rim, spx=PH['porter98_m'] * 0.93 / cells[st['stand']]['h'])
    return _PS


CH_PHI = math.radians(float(os.environ.get('CH_PHI', 20)))


def ch_basis(foot, campt):
    """(right, normal toward the camera side, yaw) of a chain card: turned to the camera, then CH_PHI (20 deg) back
    toward the hull's line. Seen from the low camera the chain climbs away from the lens, so a giver's forward grip
    sits nearer the lens than the receiver's backward one and reads higher; the turn puts both grips at one depth
    (with the stages' small step toward the lens) at a 6 % narrower card"""
    to_c = Vector(campt) - Vector(foot)
    yaw = math.atan2(to_c.y, to_c.x) + math.pi / 2 + CH_PHI
    return Vector((math.cos(yaw), math.sin(yaw), 0.0)), Vector((math.sin(yaw), -math.cos(yaw), 0.0)), yaw


def ch_px(foot, cell, flip, px, py, campt):
    """the world point of a cell's pixel (x right, y down) for a card standing with its feet' centre at foot"""
    P = pset()
    right = ch_basis(foot, campt)[0]
    sg = -1 if flip else 1
    return Vector(foot) + right * sg * (px - P['st']['foot_x'][cell]) * P['spx'] + Vector((0, 0, (P['cells'][cell]['h'] - py) * P['spx']))


def ch_rim(foot, cell, flip, campt):
    return ch_px(foot, cell, flip, *pset()['rim'][cell], campt)


def chain2_layout(HY, PORTX, PORTZ0):
    """the feet, solved from the port back down: each giver's PASS rim and the receiver's RECEIVE rim on one line of
    sight from the shot's mid camera (horizontal); the vertical misfit is printed (the per-frame lean takes it)"""
    campt = Vector((0.9, HY - 4.58, 1.8))
    look = Vector((5.8, HY, 3.2))
    fwd = (look - campt).normalized()
    rgt = fwd.cross(Vector((0, 0, 1))).normalized()
    up = rgt.cross(fwd)

    def uv(p):
        d = Vector(p) - campt
        return d.dot(rgt) / d.dot(fwd), d.dot(up) / d.dot(fwd)
    H4 = Vector((PORTX - 0.40, HY - 0.12, PORTZ0 + 0.12 + 0.1))   # the sailor's grip = the hero basket's rim at the tip pivot's start
    # men 0 (the loader, below the frame) .. 4 (the top man); z is solved, so the stages hang where the grips need them
    Z = [-0.8, 0.3, 1.2, 2.1, 3.0]
    Y = [HY - float(v) for v in os.environ.get('CH_Y', '0.75,0.5,0.36,0.44,0.52').split(',')]

    def solve(target, k, cell, flip, x):
        """x so the grip lands on target's line of sight, and z (the stage height) so it lands on it vertically too"""
        tu = uv(target)
        for _ in range(4):
            for _ in range(10):
                f0 = uv(ch_rim((x, Y[k], Z[k]), cell, flip, campt))[0] - tu[0]
                f1 = uv(ch_rim((x + 1e-3, Y[k], Z[k]), cell, flip, campt))[0] - tu[0]
                x -= f0 * 1e-3 / (f1 - f0)
            Z[k] -= (uv(ch_rim((x, Y[k], Z[k]), cell, flip, campt))[1] - tu[1]) * (Vector(target) - campt).dot(fwd)
        foot = Vector((x, Y[k], Z[k]))
        return foot, (uv(ch_rim(foot, cell, flip, campt))[1] - tu[1]) * (Vector(target) - campt).dot(fwd)
    feet, mis = [None] * (CH_TOP + 1), {}
    feet[CH_TOP], mis[CH_TOP] = solve(H4, CH_TOP, 'ph1', False, 7.0)
    for k in range(CH_TOP - 1, -1, -1):
        feet[k], mis[k] = solve(ch_rim(feet[k + 1], 'ph1', True, campt), k, 'pc3' if k == 0 else 'ph3', False, feet[k + 1].x - 0.9)
    # (r3) each stage only under its own man (+-0.4 m): a longer one ran over the man below and through his body;
    # its front edge 5 cm in front of his feet, so from the low lens his feet stand on the edge, not behind it
    stages = [(feet[k].x - 0.4, feet[k].x + 0.42, Z[k], feet[k].y) for k in range(CH_TOP - 2, CH_TOP + 1)]
    print('CHAIN2 feet', [tuple(round(v, 3) for v in f) for f in feet], 'residual m', {k: round(v, 4) for k, v in mis.items()}, flush=True)
    return dict(feet=feet, stages=stages, H4=H4, campt=campt)


def ch_card_mat(cell):
    """the series' flat card (base colour + 0.45 emission, alpha cut-out, hashed) with the object's colour alpha as
    the crossfade (as ch67's card_mat); look_v2 finds it by its 'sprite' node"""
    if cell not in _PCM:
        img = bpy.data.images.load(os.path.join(pset()['dir'], cell + '.png'), check_existing=True)
        m = bpy.data.materials.new(f'card_porter98_m_{cell}')
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        t = nt.nodes.new('ShaderNodeTexImage')
        t.name = 'sprite'
        t.image = img
        t.interpolation = 'Cubic'
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.9
        for k in ('Specular IOR Level', 'Specular'):
            if k in b.inputs:
                b.inputs[k].default_value = 0.0
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(t.outputs['Color'], em.inputs['Color'])
        em.inputs['Strength'].default_value = 0.45
        add = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(b.outputs['BSDF'], add.inputs[0])
        nt.links.new(em.outputs['Emission'], add.inputs[1])
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mix = nt.nodes.new('ShaderNodeMixShader')
        oi = nt.nodes.new('ShaderNodeObjectInfo')
        am = nt.nodes.new('ShaderNodeMath')
        am.operation = 'MULTIPLY'
        nt.links.new(t.outputs['Alpha'], am.inputs[0])
        nt.links.new(oi.outputs['Alpha'], am.inputs[1])
        nt.links.new(am.outputs[0], mix.inputs['Fac'])
        nt.links.new(tr.outputs['BSDF'], mix.inputs[1])
        nt.links.new(add.outputs['Shader'], mix.inputs[2])
        nt.links.new(mix.outputs['Shader'], nt.nodes['Material Output'].inputs['Surface'])
        m.blend_method = 'HASHED'
        m.shadow_method = 'HASHED'
        m.use_backface_culling = False
        _PCM[cell] = m
    return _PCM[cell]


def ch_card(nm, cell, flip, foot, campt):
    P = pset()
    c, s = P['cells'][cell], P['spx']
    w, h = c['w'] * s, c['h'] * s
    me = bpy.data.meshes.new(nm)
    me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        ul.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    me.materials.append(ch_card_mat(cell))
    ob = bpy.data.objects.new(nm, me)
    sc.collection.objects.link(ob)
    right, nrm, yaw = ch_basis(foot, campt)
    sg = -1 if flip else 1
    ob.rotation_euler = (0, 0, yaw)
    ob.scale = (sg, 1, 1)
    ob['base'] = tuple(Vector(foot) - right * sg * (P['st']['foot_x'][cell] - c['w'] / 2) * s)
    return ob


def ch_samples(cell):
    """(r3) the cell's opaque pixels on an 8 px grid, and its soles' x extent (for the clipping check and the lift)"""
    P = pset()
    if 'samp' not in P:
        P['samp'] = {}
    if cell not in P['samp']:
        import numpy as np
        img = bpy.data.images.load(os.path.join(P['dir'], cell + '.png'), check_existing=True)
        W, H = img.size
        a = np.empty(W * H * 4, np.float32)
        img.pixels.foreach_get(a)
        al = a.reshape(H, W, 4)[::-1, :, 3]                       # rows top-down
        ys, xs = np.where(al[::8, ::8] > 0.5)
        pts = [(float(x) * 8, float(y) * 8) for x, y in zip(xs, ys)]
        bot = np.where(al[H - 8:].max(0) > 0.5)[0]
        P['samp'][cell] = (pts, (float(bot.min()), float(bot.max())))
    return P['samp'][cell]


def chain2_build(CH2, HY, PORTX, PORTZ0, CPOS, BOXES, LY1):
    """r3. Every man's card is placed per frame by a pivot at his feet: a tilt in the card's plane, a squash / stretch
    and a small slide, solved so his drawn rim lands where it must (the giver's grip in a window, the basket's eased
    path through a pose change), clamped, and lifted so the lower sole never dips under the plank. Swaps are hard cuts
    on the twos (no crossfade ghosts). The basket rides an eased path through every pose change (2-6 frames each side)
    and the new drawing leans to meet it. The turn goes through pb2 (3/4, the basket drawn at the chest)."""
    P = pset()
    S = P['spx']
    campt, feet, H4 = CH2['campt'], CH2['feet'], CH2['H4']
    TOP, SAIL = CH_TOP, CH_TOP + 1
    T = [f / FPS for f in range(NK)]
    R = lambda k, n: CH_HERO_T + n * CH_P + (k - SAIL) * CH_D
    F2 = lambda t: 2 * int(round(t * FPS / 2))                    # every swap on the twos
    NS = range(-3, 5)
    rimpx = dict(P['rim'])
    rimpx['pb2'] = [210, 125]                                     # pb2's drawn basket rim (measured at 2x)
    MEN = list(range(0, TOP + 1))
    # ---- the drawings: (frame, cell, flip, ease) - ease (pre, post) frames when the man carries a basket through it
    ev = {0: [(-999, 'pc3', False, None)]}
    ev.update({k: [(-999, 'ph1', True, None)] for k in range(1, TOP + 1)})
    for n in NS:
        r = R(1, n)
        ev[0] += [(F2(r - 1.3), 'pc1', False, None), (F2(r - 0.85), 'pc2', False, None), (F2(r - 0.45), 'pc3', False, None),
                  (F2(r + CH_GW / 2), 'ph1', False, None)]
        for k in range(1, TOP + 1):
            r = R(k, n)
            seq = [(r + CH_GW, 'ph2', True, (0, 4)), (r + 0.5, 'pb2', False, (2, 2))]
            if k == TOP:
                if n > 0:
                    if n == 1:
                        ev[k] += [(F2(t), c, fl, e) for t, c, fl, e in seq]
                    continue
                seq += [(r + CH_D - 0.12, 'ph1', False, (6, 3))]            # the drop: he bends over 6 frames first
            elif k == TOP - 1 and n > 1:                 # the top man still holds the one after the hero: wait at the chest
                ev[k] += [(F2(t), c, fl, e) for t, c, fl, e in seq]
                continue
            else:
                seq += [(r + CH_D - 0.2, 'ph3', False, (2, 3))]
            seq += [(R(k + 1, n) + CH_GW, 'ph1', True, None)]                # release (the next man's window ends)
            ev[k] += [(F2(t), c, fl, e) for t, c, fl, e in seq]
    for k in ev:
        ev[k].sort(key=lambda e: e[0])
    idx = {k: [max(j for j in range(len(ev[k])) if ev[k][j][0] <= f) for f in range(NK)] for k in MEN}
    cellat = lambda k, f: ev[k][idx[k][f]][1:3]
    # ---- per-man card geometry
    BAS = {k: ch_basis(feet[k], campt) for k in MEN}

    def loc_rim(cell, flip):
        sg = -1 if flip else 1
        return sg * (rimpx[cell][0] - P['st']['foot_x'][cell]) * S, (P['cells'][cell]['h'] - rimpx[cell][1]) * S

    def soles(cell, flip):
        sg = -1 if flip else 1
        b = ch_samples(cell)[1]
        return [sg * (x - P['st']['foot_x'][cell]) * S for x in b]

    def uv_pt(cell, flip, tf, a, b):
        th, sz, sl = tf
        u, v = a * math.cos(th) - b * sz * math.sin(th), a * math.sin(th) + b * sz * math.cos(th)
        lift = max([0.0] + [-x * math.sin(th) for x in soles(cell, flip)]) + 0.004
        return u + sl, v + lift

    def world(k, cell, flip, tf, a, b):
        u, v = uv_pt(cell, flip, tf, a, b)
        return feet[k] + BAS[k][0] * u + Vector((0, 0, v))

    def rimw(k, f, cell=None, tf=None):
        c, fl = cell or cellat(k, f)
        return world(k, c, fl, tf or TF[k][f], *loc_rim(c, fl))

    def to_plane(k, f, Pw):
        C = CPOS[f]
        d = (Pw - C).normalized()
        nn = BAS[k][1]
        X = C + d * ((feet[k] - C).dot(nn) / d.dot(nn))
        return (X - feet[k]).dot(BAS[k][0]), X.z - feet[k].z

    def solve(k, f, cell, flip, target, cap=(0.17, 0.88, 1.1, 0.07)):
        """the tilt / squash / slide that puts the rim on target's line of sight (clamped)"""
        ut, vt = to_plane(k, f, target)
        a, b = loc_rim(cell, flip)
        th, sz = 0.0, 1.0
        for _ in range(8):
            u0, v0 = uv_pt(cell, flip, (th, sz, 0), a, b)
            e = (ut - u0, vt - v0)
            ua, va = uv_pt(cell, flip, (th + 1e-4, sz, 0), a, b)
            ub, vb = uv_pt(cell, flip, (th, sz + 1e-4, 0), a, b)
            J = ((ua - u0) / 1e-4, (ub - u0) / 1e-4, (va - v0) / 1e-4, (vb - v0) / 1e-4)
            det = J[0] * J[3] - J[1] * J[2]
            if abs(det) < 1e-9:
                break
            th += (J[3] * e[0] - J[1] * e[1]) / det
            sz += (-J[2] * e[0] + J[0] * e[1]) / det
        th = max(-cap[0], min(cap[0], th))
        sz = max(cap[1], min(cap[2], sz))
        u0, _ = uv_pt(cell, flip, (th, sz, 0), a, b)
        return (th, sz, max(-cap[3], min(cap[3], ut - u0)))
    # ---- pass 1: the dips (a squash about the feet: the soles never leave the plank)
    LIFT = {('ph1', 'ph2'), ('ph2', 'ph3'), ('pb2', 'ph3'), ('pc1', 'pc2'), ('pc2', 'pc3')}
    TF = {k: [(0.0, 1.0, 0.0) for _ in range(NK)] for k in MEN}
    for k in MEN:
        for j in range(1, len(ev[k])):
            f0, c1 = ev[k][j][0], ev[k][j][1]
            c0 = ev[k][j - 1][1]
            for f in range(max(0, f0 - 4), min(NK, f0 + 6)):
                c, fl = cellat(k, f)
                hc = P['cells'][c]['h'] * S
                d = 0.0
                if (c0, c1) in LIFT and f < f0:
                    d = -0.022 * math.sin(math.pi * (f - f0 + 4) / 4)
                if c1 == 'ph1' and c0 in ('ph3', 'pc3', 'ph1') and f >= f0:
                    d = -0.012 * math.sin(math.pi * (f - f0 + 1) / 7)
                if d:
                    TF[k][f] = (0.0, 1.0 + d / hc, 0.0)
    EASED = {k: {} for k in MEN}                                   # frame -> the basket's eased rim point

    def ease_swaps(window_end):
        for k in MEN:
            for j in range(1, len(ev[k])):
                fs, c, fl, e = ev[k][j]
                if not e or (e[0] == 0) != window_end or fs - e[0] < 1 or fs >= NK:
                    continue
                pre, post = e
                A = rimw(k, fs - pre - 1) if fs - pre - 1 >= 0 else rimw(k, 0)
                if k == TOP and c == 'ph1':
                    B = H4.copy()                                     # the drop ends on the sailor's grip
                else:
                    B = rimw(k, min(NK - 1, fs + post), (c, fl), (0.0, 1.0, 0.0))
                cap = (0.28, 0.82, 1.12, 0.08) if (k == TOP and c == 'ph1') else (0.17, 0.88, 1.1, 0.07)
                for f in range(max(0, fs - pre), min(NK, fs + post)):
                    u = smoother((f - (fs - pre) + 1) / (pre + post + 1))
                    Pt = A.lerp(B, u)
                    EASED[k][f] = Pt
                    cc, ff = cellat(k, f)
                    TF[k][f] = solve(k, f, cc, ff, Pt, cap)
    ease_swaps(False)
    # ---- the grip windows: the receiver (the top man at the port) leans onto the giver's actual rim
    WIN = []
    for n in NS:
        for k in range(1, SAIL + 1):
            if (k == SAIL and n > 0) or (k == TOP and n > 1):
                continue
            WIN.append((F2(R(k, n)), F2(R(k, n) + CH_GW), k - 1, k, n))
    WIN.sort()
    worst = 0.0

    def grip(gv, rc, f):
        if rc == SAIL:
            return H4
        if gv == 0:
            return rimw(0, f, ('pc3', False), TF[0][f])
        return rimw(gv, f, ('ph3', False))
    for g0, g1, gv, rc, n in WIN:
        lk = rc if rc < SAIL else TOP
        cell = ('ph1', True) if rc < SAIL else ('ph1', False)
        for f in range(max(0, g0 - 6), min(NK, g1)):
            if f in EASED[lk] and f < g0:
                continue
            if f < g0:
                home = rimw(lk, f, cell, (0.0, 1.0, 0.0))
                Pt = home.lerp(grip(gv, rc, min(NK - 1, g0)), smoother((f - (g0 - 6) + 1) / 7))
            else:
                Pt = grip(gv, rc, f)
            TF[lk][f] = solve(lk, f, cell[0], cell[1], Pt, (0.21, 0.86, 1.12, 0.08))
            if f >= g0:
                worst = max(worst, (rimw(lk, f, cell) - Pt).length if False else 0.0)
    ease_swaps(True)
    # misfit report: the drawn rims vs their targets on screen (m, at the target)
    mf = []
    for g0, g1, gv, rc, n in WIN:
        lk = rc if rc < SAIL else TOP
        for f in range(max(0, g0), min(NK, g1)):
            G = grip(gv, rc, f)
            ut, vt = to_plane(lk, f, G)
            c, fl = cellat(lk, f)
            u, v = uv_pt(c, fl, TF[lk][f], *loc_rim(c, fl))
            mf.append((round(math.hypot(ut - u, vt - v), 3), f, gv, rc, c, cellat(gv, f)[0] if rc < SAIL else '-'))
    mf.sort(reverse=True)
    print('CHAIN2 window misfit (m, frame, giver, receiver, cells) worst', mf[:6], 'mean', round(sum(m[0] for m in mf) / len(mf), 3), flush=True)
    # ---- the cards (one object per drawing, a hard cut between them)
    for k in MEN:
        obs = {}
        for _, cell, flip, _e in ev[k]:
            if (cell, flip) not in obs:
                obs[(cell, flip)] = ch_card(f'chain{k}_{cell}{"m" if flip else ""}', cell, flip, feet[k], campt)
        right, _, yaw = BAS[k]
        for f in range(NK):
            cur = cellat(k, f)
            th, sz, sl = TF[k][f]
            for key, ob in obs.items():
                vis = key == cur
                ob.hide_render = not vis
                ob.hide_viewport = not vis
                if vis:
                    c, fl = key
                    sg = -1 if fl else 1
                    xf = (P['st']['foot_x'][c] - P['cells'][c]['w'] / 2) * S
                    lift = max([0.0] + [-x * math.sin(th) for x in soles(c, fl)]) + 0.004
                    ob.rotation_euler = (0.0, -th, yaw)
                    ob.scale = (sg, 1.0, sz)
                    ob.location = feet[k] + right * sl + Vector((0, 0, lift)) - (right * (sg * xf * math.cos(th)) + Vector((0, 0, sg * xf * math.sin(th))))
                for p_ in ('hide_render', 'hide_viewport', 'location', 'rotation_euler', 'scale'):
                    ob.keyframe_insert(p_, frame=f)
        for ob in obs.values():
            _const(ob)
    if feet[1].z > 0.4:
        lm = Lumps()
        coal_heap(lm, feet[1].x, feet[1].y, 0.3, 0.75, 0.55, feet[1].z - 0.3 + 0.05, 60, seed=81, chunk=0.16)
        lm.build('cs_loader_coal', COAL[0])
    # ---- the clipping check: every opaque 8 px sample of every visible man in every frame against the stages, the
    # lighter's side and the hull (man 0, the loader, stands below the frame inside the lighter: not checked)
    hits = {}
    for k in range(1, TOP + 1):
        for f in range(NK):
            c, fl = cellat(k, f)
            H_ = P['cells'][c]['h']
            W_ = P['cells'][c]['w']
            for px, py in ch_samples(c)[0]:
                a = (-1 if fl else 1) * (px - P['st']['foot_x'][c]) * S
                q = world(k, c, fl, TF[k][f], a, (H_ - py) * S)
                bad = q.y > HY - 0.005 and 0.5 < q.z < 5.3
                for x0, y0, z0, x1, y1, z1 in BOXES:
                    if x0 < q.x < x1 and y0 < q.y < y1 and z0 < q.z < z1 - 0.003:
                        bad = True
                if k == 1 and q.y > LY1 - 0.12 and q.z < 1.27:
                    bad = True
                if bad:
                    hits.setdefault(k, set()).add(f)
    print('CHAIN2 clip check (man: frames with a card sample inside a plank / the hull)', {k: sorted(v)[:12] for k, v in hits.items()} or 'none', flush=True)
    # ---- the baskets: n = -2 .. 3 (n = 0 is the hero: the tip's own basket and pivot)
    hero_piv, hero_ob = bpy.data.objects['hero_piv'], bpy.data.objects['hero_basket']
    rb = random.Random(4)
    bclip = []
    for n in range(-2, 4):
        if n == 0:
            ob = hero_ob
        else:
            mb_ = MB()
            basket(mb_, (0, 0, 0), r=BASK_R, h=BASK_H, seed=20 + n)
            ob = mb_.build(f'chain_basket{n}')
            ob.rotation_euler = (0, 0, rb.uniform(0, 6.28))
        appear = F2(R(1, n) + CH_GW / 2)
        end4 = F2(R(SAIL, n) + CH_GW)
        pos, ext, fixed, vis = {}, {}, set(), {}
        for f in range(NK):
            C = CPOS[f]
            if f < appear:
                vis[f] = False
                continue
            if n == 0 and f >= end4:
                break
            if n < 0 and f >= end4:
                u = smoother((f - end4) / 13)
                vis[f] = f < end4 + 14
                pos[f] = H4 + Vector((0.35, 0.65, -0.45)) * u
                ext[f] = None
                fixed.add(f)
                continue
            w = next((w_ for w_ in WIN if w_[4] == n and w_[0] <= f < w_[1]), None)
            vis[f] = True
            if w:
                g0, g1, gv, rc, _ = w
                G = grip(gv, rc, f)
                pls = [rc if rc < SAIL else TOP] + ([gv] if rc < SAIL else [])
                if rc == SAIL:
                    fixed.add(f)
            else:
                hk = max(k for k in range(1, TOP + 1) if F2(R(k, n) + CH_GW) <= f)
                G = EASED[hk].get(f) or rimw(hk, f)
                pls = [hk]
                if cellat(hk, f)[0] == 'pb2':
                    vis[f] = False                                  # the drawn basket in pb2 stands for it
            d = (G - C).normalized()
            dmax = max((feet[k] - C).dot(BAS[k][1]) / d.dot(BAS[k][1]) for k in pls)
            e = max(0.0, dmax - (G - C).length) + BASK_R + 0.03
            if f in fixed:
                e = max(0.0, dmax - (G - C).length + BASK_R + 0.03)
            pos[f], ext[f] = G, e
        fs_ = [f for f in ext if ext[f] is not None]
        sm = {}
        for f in fs_:
            nb = [ext[g] for g in range(f - 3, f + 4) if ext.get(g) is not None and g not in fixed]
            sm[f] = ext[f] if (f in fixed or not nb) else sum(nb) / len(nb)
        for f in range(NK):
            if f not in vis and not (n == 0 and f >= end4):
                vis[f] = False
        for f in sorted(vis):
            if f in pos:
                if ext.get(f) is None:
                    pr = pos[f]
                else:
                    C = CPOS[f]
                    d = (pos[f] - C).normalized()
                    dist = (pos[f] - C).length + sm[f]
                    if d.y > 0:                                     # never into the hull plating
                        dist = min(dist, (HY - BASK_R - 0.02 - C.y) / d.y)
                    pr = C + d * dist
                q = pr - Vector((0, 0, BASK_H * 0.5))
                if vis[f] and any(x0 - BASK_R * 0.7 < q.x < x1 + BASK_R * 0.7 and y0 - BASK_R * 0.7 < q.y < y1 and z0 < q.z < z1
                                  for x0, y0, z0, x1, y1, z1 in BOXES):
                    bclip.append((n, f))
                if n == 0:
                    hero_piv.location = pr - Vector((0, 0, 0.1))
                    hero_piv.rotation_euler = (0, 0, 0)
                    hero_piv.keyframe_insert('location', frame=f)
                    hero_piv.keyframe_insert('rotation_euler', frame=f)
                else:
                    ob.location = pr - Vector((0, 0, BASK_H))
                    ob.keyframe_insert('location', frame=f)
            ob.hide_render = not vis[f]
            ob.hide_viewport = not vis[f]
            ob.keyframe_insert('hide_render', frame=f)
            ob.keyframe_insert('hide_viewport', frame=f)
        if n == 0:
            for fc in hero_piv.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    if kp.co.x < end4:
                        kp.interpolation = 'CONSTANT'
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'
        else:
            _const(ob)
    print('CHAIN2 basket in a plank (n, frame)', bclip[:20] or 'none', flush=True)
    print('CHAIN2 baskets (n, appears f, at the sailor f)', [(n, F2(R(1, n) + CH_GW / 2), F2(R(SAIL, n))) for n in range(-2, 4)], flush=True)
    return ev

# =====================================================================================================================
# the cruiser: one model for the station's peacetime cruiser (white and buff) and the grey squadron, and (with other
# funnels, masts and guns) the German cruisers and the old ironclad. Built in its own frame: bow +x, waterline z 0.
SCHEMES = {
    'us_white': dict(hull='#ece6d6', boot='#9e3b2c', sheer='#ddd5c2', deck='#c4ab80', upper='#c9a868', funnel='#cfa75c',
                     ftop='#2a2826', mast='#a88c5c', dark='#2b2a28', streak='#b3a68e', port='#2b2a28', boat='#efe9dc', gun='#3a3836'),
    'us_grey': dict(hull='#8e949a', boot='#7a3b2e', sheer='#82888e', deck='#a29f94', upper='#899096', funnel='#878d93',
                    ftop='#2e2c2b', mast='#7d838a', dark='#2b2a2a', streak='#73706a', port='#26292c', boat='#9aa0a6', gun='#4a4e52'),
    'de_white': dict(hull='#ebe6da', boot='#8e3d2e', sheer='#dcd5c4', deck='#bba684', upper='#c8a864', funnel='#c9a35a',
                     ftop='#2c2a28', mast='#a38a5c', dark='#2c2a28', streak='#b5aa94', port='#2c2a28', boat='#efe9dc', gun='#3a3836'),
}


def cruiser(name, S, L=104.0, B=16.0, D=5.2, funnels=(0.42, 0.6), kind='olympia', loc=(0, 0, 0), yaw=0.0, train=0.0,
            skip=(), detail=2, hf=8.6, flag=None, smoke=False):
    """returns (root empty, info). kind: 'olympia' (twin turrets fore and aft), 'german' (single shielded guns, two tops
    per mast), 'ironclad' (high hull, a central casemate). skip: x ranges (local) with no portholes (a coal port)"""
    root = empty(name, loc)
    root.rotation_euler[2] = math.radians(yaw)
    H, U, R = MB(), MB(), MB()
    iron = kind == 'ironclad'

    def hb(u):
        if u > 0.64:
            s = ((1 - u) / 0.36) ** (0.75 if not iron else 0.6)
        elif u < 0.18:
            s = 0.6 + 0.4 * math.sin(u / 0.18 * math.pi / 2)
        else:
            s = 1.0
        return max(0.03, s) * B / 2

    def dz(u):
        return D + max(0.0, (u - 0.72) / 0.28) ** 1.6 * 1.0 + max(0.0, (0.12 - u) / 0.12) * 0.3

    X = lambda u: (u - 0.5) * L
    ZB, ZT = -1.2, 0.45
    NS = 40
    rings = []
    for k in range(NS + 1):
        u = k / NS
        x, b, z = X(u), hb(u), dz(u)
        xt = x + (-1.9 if k == NS else 0.0) + (-1.3 if k == 0 else 0.0)
        xm = x + (-0.35 if k == NS else 0.0) + (-0.5 if k == 0 else 0.0)
        rings.append([(x + (0.6 if k == 0 else 0), -b * 0.86, ZB), (xm, -b, ZT), (xt, -b, z - 0.42), (xt, -b * 0.97, z),
                      (xt, b * 0.97, z), (xt, b, z - 0.42), (xm, b, ZT), (x + (0.6 if k == 0 else 0), b * 0.86, ZB)])
    cols = [S['boot'], S['hull'], S['sheer'], S['deck'], S['sheer'], S['hull'], S['boot']]
    for k in range(NS):
        a, b = rings[k], rings[k + 1]
        for j in range(7):
            H.poly([a[j], a[j + 1], b[j + 1], b[j]], [(0, 1, 2, 3)], cols[j])
    H.poly(rings[0], [tuple(range(8))], S['hull'])
    H.poly(rings[NS], [tuple(range(8))], S['hull'])
    # the waterline: a thin pale lap of water round the hull (contact)
    for k in range(NS):
        for sgn in (-1, 1):
            ua, ub = k / NS, (k + 1) / NS
            ba, bb = hb(ua) * 0.955, hb(ub) * 0.955
            H.poly([(X(ua), sgn * ba, 0.03), (X(ub), sgn * bb, 0.03), (X(ub), sgn * (bb + 0.45), 0.03), (X(ua), sgn * (ba + 0.45), 0.03)],
                   [(0, 1, 2, 3)], '#dfe2d6')
    r_ = random.Random(zlib.crc32(name.encode()))
    # the plating: faint strake lines along the side, butts here and there, a grimy band at the waterline
    if detail > 1:
        import colorsys
        def shade(hx, k):
            c = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            return '#%02x%02x%02x' % tuple(int(max(0, min(1, v * k)) * 255) for v in c)
        line, grime = shade(S['hull'], 0.92), shade(S['hull'], 0.84)
        for k in range(NS):
            ua, ub = k / NS, (k + 1) / NS
            if not (0.03 < ua < 0.97):
                continue
            for sgn in (-1, 1):
                ya, yb = sgn * (hb(ua) + 0.008), sgn * (hb(ub) + 0.008)
                for zl in (1.55, 2.75, 3.95):
                    za, zb = min(zl, dz(ua) - 0.5), min(zl, dz(ub) - 0.5)
                    H.poly([(X(ua), ya, za), (X(ub), yb, zb), (X(ub), yb, zb + 0.05), (X(ua), ya, za + 0.05)], [(0, 1, 2, 3)], line)
                H.poly([(X(ua), ya * 1.0, 0.45), (X(ub), yb, 0.45), (X(ub), yb, 0.75 + 0.15 * math.sin(k * 1.7)), (X(ua), ya, 0.75 + 0.15 * math.sin(k * 1.7 - 1.7))],
                       [(0, 1, 2, 3)], grime)
                if k % 3 == 1:
                    H.poly([(X(ua), ya, 0.45), (X(ua) + 0.05, ya, 0.45), (X(ua) + 0.05, ya, dz(ua) - 0.5), (X(ua), ya, dz(ua) - 0.5)], [(0, 1, 2, 3)], line)
    # portholes (one row under the deck edge, a sparse lower row), rust and coal streaks under some, the hawse pipes
    for row, (zoff, step, u0, u1) in enumerate(((-1.25, 2.3, 0.08, 0.9), (None, 4.6, 0.25, 0.75))):
        x = X(u0)
        while x < X(u1):
            u = x / L + 0.5
            z = dz(u) + zoff if zoff is not None else 1.7
            if not any(a <= x <= b for a, b in skip):
                for sgn in (-1, 1):
                    y = sgn * (hb(u) + 0.015)
                    H.box(x - 0.15, y - 0.02, z - 0.15, x + 0.15, y + 0.02, z + 0.15, S['port'])
                    if detail > 1 and r_.random() < 0.3:
                        ln = r_.uniform(0.5, 1.8)
                        H.box(x - 0.05, y - 0.012 * sgn, z - 0.15 - ln, x + 0.05, y + 0.006 * sgn, z - 0.15, S['streak'])
            x += step
    for sgn in (-1, 1):
        u = 0.93
        y = sgn * (hb(u) + 0.03)
        H.box(X(u) - 0.35, y - 0.03, dz(u) - 1.4, X(u) + 0.35, y + 0.03, dz(u) - 0.8, S['dark'])
        H.box(X(u) - 0.08, y - 0.012 * sgn, 0.6, X(u) + 0.08, y + 0.008 * sgn, dz(u) - 1.4, S['streak'])
        H.box(X(0.9) - 0.5, sgn * (hb(0.9) + 0.06), dz(0.9) - 1.6, X(0.9) + 0.5, sgn * (hb(0.9) + 0.1), dz(0.9) - 0.9, S['dark'])   # the anchor
    # a gilt bow crest (the German ships) / a plain stem
    if kind == 'german':
        H.box(X(1) - 2.4, -0.25, dz(1) - 1.2, X(1) - 1.6, 0.25, dz(1) - 0.5, '#c9a24a')
    # the rail round the deck edge: thin stanchions and a top rail
    if detail > 1:
        for sgn in (-1, 1):
            for k in range(NS + 1):
                u = k / NS
                if 0.04 < u < 0.97:
                    U.box(X(u) - 0.03, sgn * hb(u) * 0.97 - 0.03, dz(u), X(u) + 0.03, sgn * hb(u) * 0.97 + 0.03, dz(u) + 1.0, S['sheer'])
            for k in range(NS):
                ua, ub = k / NS, (k + 1) / NS
                if 0.04 < ua < 0.96:
                    U.cyl((X(ua), sgn * hb(ua) * 0.97, dz(ua) + 1.0), (X(ub), sgn * hb(ub) * 0.97, dz(ub) + 1.0), 0.03, 0.03, S['sheer'], n=4)
    # the superstructure
    hw = 0.3 * B
    if iron:
        U.box(X(0.36), -hb(0.5) - 0.15, D - 3.4, X(0.62), hb(0.5) + 0.15, D + 2.6, S['hull'])        # the central battery
        for x in (X(0.39), X(0.45), X(0.53), X(0.59)):
            for sgn in (-1, 1):
                U.box(x - 0.5, sgn * (hb(0.5) + 0.17), D - 1.6, x + 0.5, sgn * (hb(0.5) + 0.22), D - 0.6, S['dark'])
                U.cyl((x, sgn * (hb(0.5) + 0.2), D - 1.1), (x, sgn * (hb(0.5) + 2.4), D - 1.1), 0.14, 0.12, S['gun'], n=6)
        U.box(X(0.4), -hw * 0.8, D + 2.6, X(0.6), hw * 0.8, D + 4.4, S['upper'])
        dh_top = D + 2.6
    else:
        U.box(X(0.31), -hw, D, X(0.7), hw, D + 2.4, S['upper'])
        for x in range(int(X(0.31)) + 1, int(X(0.7)), 3):                     # dark doors and scuttles along the house
            for sgn in (-1, 1):
                U.box(x, sgn * hw - 0.02, D + 0.9, x + 0.5, sgn * hw + 0.02, D + 1.5, S['dark'])
        dh_top = D + 2.4
    # the forward bridge: conning tower, chart house, the bridge's wings; the aft bridge
    xb = X(0.745 if kind != 'ironclad' else 0.7)
    U.ocyl((xb + 1.5, 0), D, D + 2.3, 1.2, 1.2, S['upper'], n=10)
    U.box(xb - 1.4, -2.3, dh_top, xb + 1.0, 2.3, dh_top + 2.2, S['upper'])
    U.box(xb - 1.38, -2.32, dh_top + 1.2, xb + 1.02, 2.32, dh_top + 1.75, S['dark'])
    U.box(xb - 1.6, -hw * 1.9, dh_top + 2.2, xb + 1.2, hw * 1.9, dh_top + 2.4, S['upper'])
    U.box(xb - 1.6, -hw * 1.9, dh_top + 2.4, xb - 1.5, hw * 1.9, dh_top + 3.3, S['sheer'])
    U.box(xb - 0.8, -1.2, dh_top + 2.4, xb + 0.6, 1.2, dh_top + 3.6, S['upper'])
    xa = X(0.28)
    U.box(xa - 1.0, -2.0, dh_top, xa + 1.0, 2.0, dh_top + 1.4, S['upper'])
    U.box(xa - 1.2, -hw * 1.4, dh_top + 1.4, xa + 1.2, hw * 1.4, dh_top + 1.55, S['upper'])
    # funnels (oval, a black cap band), steam pipes, the ventilator cowls beside them
    for k, u in enumerate(funnels):
        x = X(u)
        rx, ry = 0.11 * B, 0.085 * B
        top = dh_top + hf
        U.ocyl((x, 0), dh_top - 0.2, dh_top + 1.0, rx * 1.35, ry * 1.3, S['upper'], n=12)
        U.ocyl((x, 0), dh_top + 1.0, top - 1.0, rx, ry, S['funnel'], n=14)
        U.ocyl((x, 0), top - 1.0, top, rx * 1.02, ry * 1.02, S['ftop'], n=14)
        U.ocyl((x, 0), top - 0.2, top + 0.02, rx * 0.86, ry * 0.86, '#141312', n=14)
        U.cyl((x - rx - 0.25, 0, dh_top + 1), (x - rx - 0.25, 0, top - 0.6), 0.14, 0.14, S['funnel'], n=6)
        for dx_, sgn in ((-rx - 1.4, -1), (rx + 1.4, 1)):
            for side in (-1, 1):
                if detail < 2 and side > 0:
                    continue
                vx, vy = x + dx_, side * (ry + 0.6)
                U.cyl((vx, vy, dh_top), (vx, vy, dh_top + 2.6), 0.3, 0.3, S['upper'], n=8)
                d_ = Vector((1.0 if r_.random() < 0.5 else -1.0, 0.25 * side, 0.6)).normalized()
                p0 = Vector((vx, vy, dh_top + 2.5))
                U.cyl(p0, p0 + d_ * 0.8, 0.36, 0.55, S['upper'], n=8, caps=False)
                U.cyl(p0 + d_ * 0.78, p0 + d_ * 0.8, 0.5, 0.5, S['dark'], n=8)
    # boats on the house between the funnels, on chocks, with davits
    if not iron:
        for u, side in ((0.5, -1), (0.5, 1), (0.36, -1), (0.36, 1), (0.64, -1)):
            if any(abs(u - fu) < 0.035 for fu in funnels) and len(funnels) > 2:
                u += 0.05
            cx, cy = X(u), side * (hw - 1.1)
            bl, bw, bd = 7.4, 1.0, 0.75
            vs = [(cx - bl / 2, cy, dh_top + 0.6), (cx - bl / 2 + 0.8, cy - bw, dh_top + 0.6), (cx + bl / 2 - 1.4, cy - bw, dh_top + 0.6),
                  (cx + bl / 2, cy, dh_top + 0.6), (cx + bl / 2 - 1.4, cy + bw, dh_top + 0.6), (cx - bl / 2 + 0.8, cy + bw, dh_top + 0.6)]
            bt = [(v[0] * 0.92 + cx * 0.08, cy + (v[1] - cy) * 0.6, dh_top + 0.6 - bd) for v in vs]
            U.poly(vs + bt, [(0, 1, 2, 3, 4, 5), (6, 11, 10, 9, 8, 7)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], S['boat'])
            U.poly([(v[0], v[1], v[2] + 0.02) for v in vs], [(0, 1, 2, 3, 4, 5)], '#8a6c4a')
            for ex in (cx - bl / 2 + 0.8, cx + bl / 2 - 0.9):
                U.cyl((ex, side * hw, dh_top), (ex, side * hw, dh_top + 2.3), 0.07, 0.07, S['dark'], n=4)
                U.cyl((ex, side * hw, dh_top + 2.3), (ex, cy, dh_top + 2.5), 0.07, 0.07, S['dark'], n=4)
    # guns: Olympia's twin 8-inch turrets fore and aft, the German shielded guns; sponson guns along the sides
    if kind == 'olympia':
        for u, sgn in ((0.86, 1), (0.14, -1)):
            x = X(u)
            U.ocyl((x, 0), dz(u) - 0.1, dz(u) + 0.7, 2.5, 2.5, S['upper'], n=14)
            U.ocyl((x, 0), dz(u) + 0.7, dz(u) + 2.7, 2.6, 2.4, S['upper'], n=10, taper=0.82)
            a = math.radians(train if sgn > 0 else -train * 0.3)
            fwd = Vector((math.cos(a) * sgn, math.sin(a) * sgn, 0.0))
            for side in (-0.7, 0.7):
                p0 = Vector((x, 0, dz(u) + 1.6)) + fwd * 1.8 + Vector((-fwd.y, fwd.x, 0)) * side
                U.cyl(p0, p0 + fwd * 7.8, 0.24, 0.19, S['gun'], n=8)
                U.cyl(p0 + fwd * 7.6, p0 + fwd * 7.85, 0.23, 0.23, '#1a1918', n=8)
    else:
        for u, sgn in ((0.88, 1), (0.13, -1)):
            x = X(u)
            U.box(x - 1.3, -1.4, dz(u), x + 1.3, 1.4, dz(u) + 2.0, S['upper'])
            U.cyl((x + sgn * 1.2, 0, dz(u) + 1.0), (x + sgn * 7.0, 0, dz(u) + 1.15), 0.18, 0.14, S['gun'], n=6)
    for u in ((0.32, 0.5, 0.68) if kind == 'olympia' else ((0.36, 0.6) if kind == 'german' else ())):
        for sgn in (-1, 1):
            x, y = X(u), sgn * (hb(u) + 0.25)
            H.cyl((x, y, D - 2.5), (x, y, D - 0.7), 1.1, 1.1, S['sheer'], n=10)
            H.box(x + 0.1, y + sgn * 0.6, D - 1.75, x + 0.8, y + sgn * 1.12, D - 1.05, S['dark'])
            H.cyl((x, y, D - 0.7), (x, y, D - 0.55), 1.15, 1.15, S['sheer'], n=10)
            H.cyl((x + 0.3, sgn * (hb(u) + 0.9), D - 1.4), (x + 2.6, sgn * (hb(u) + 1.6), D - 1.35), 0.12, 0.1, S['gun'], n=6)
    # masts: military masts with fighting tops, topmasts, yards, a gaff; the rigging
    MASTS = (0.79, 0.24) if kind != 'ironclad' else (0.76, 0.27)
    tops = []
    for k, u in enumerate(MASTS):
        x = X(u)
        z0 = dz(u)
        mh = 14.0 if kind != 'ironclad' else 12.0
        U.cyl((x, 0, z0), (x, 0, z0 + mh), 0.62, 0.5, S['mast'], n=8)
        for tz in ((z0 + mh - 2.6,) + ((z0 + mh - 7.0,) if kind == 'german' else ())):
            U.cyl((x, 0, tz), (x, 0, tz + 1.3), 1.55, 1.7, S['mast'], n=12)
            U.cyl((x, 0, tz + 1.25), (x, 0, tz + 1.35), 1.72, 1.72, S['dark'], n=12)
            if detail > 1:
                for a in range(4):
                    ang = a * math.pi / 2 + 0.5
                    U.cyl((x + 1.6 * math.cos(ang), 1.6 * math.sin(ang), tz + 0.7), (x + 1.7 * math.cos(ang), 1.7 * math.sin(ang), tz + 0.7),
                          0.1, 0.1, S['gun'], n=4)
        topz = z0 + mh + 10.5
        U.cyl((x, 0, z0 + mh - 0.5), (x, 0, topz), 0.22, 0.1, S['mast'], n=6)
        U.cyl((x, -4.6, z0 + mh + 4.0), (x, 4.6, z0 + mh + 4.0), 0.1, 0.1, S['mast'], n=4)
        U.cyl((x, -3.0, z0 + mh + 7.0), (x, 3.0, z0 + mh + 7.0), 0.07, 0.07, S['mast'], n=4)
        if k == 1:
            U.cyl((x - 0.4, 0, z0 + mh - 1.0), (x - 7.5, 0, z0 + mh + 1.8), 0.08, 0.08, S['mast'], n=4)
        tops.append((x, z0 + mh, topz))
        for sgn in (-1, 1):                                             # shrouds
            for dx_ in (-1.4, 0.0, 1.4):
                R.cyl((x + dx_ * 0.3, sgn * 0.6, z0 + mh - 2.6), (x + dx_ - 1.0, sgn * hb(u) * 0.95, dz(u) + 0.9), 0.035, 0.035, S['dark'], n=3, caps=False)
            R.cyl((x, sgn * 0.2, z0 + mh + 4.0), (x - 1.5, sgn * hb(u) * 0.9, dz(u) + 1.0), 0.025, 0.025, S['dark'], n=3, caps=False)
    (xf, zf, tf), (xm, zm, tm) = tops
    R.cyl((xf, 0, tf - 0.5), (X(1) - 2.0, 0, dz(1) + 0.8), 0.03, 0.03, S['dark'], n=3, caps=False)      # forestay
    R.cyl((xm, 0, tm - 0.5), (X(0) - 0.5, 0, dz(0) + 0.8), 0.03, 0.03, S['dark'], n=3, caps=False)      # backstay
    R.cyl((xf, 0, tf - 1.0), (xm, 0, tm - 1.0), 0.025, 0.025, S['dark'], n=3, caps=False)               # the triatic stay
    for sgn in (-1, 1):                                                                                 # signal halyards
        R.cyl((xf, sgn * 4.4, zf + 4.0), (xb - 1.0, sgn * 2.2, dh_top + 2.6), 0.018, 0.018, S['dark'], n=3, caps=False)
    hull = H.build(name + '_hull', normals=True, parent=root)
    up = U.build(name + '_upper', normals=True, parent=root)
    rig = R.build(name + '_rig', parent=root)
    info = dict(root=root, X=X, hb=hb, dz=dz, D=D, L=L, B=B, dh_top=dh_top, funnels=[X(u) for u in funnels], hf=hf, tops=tops,
                parts=[hull, up, rig], xb=xb)
    if flag:
        stx = X(0) - 1.6
        st = MB()
        st.cyl((stx + 0.4, 0, dz(0)), (stx, 0, dz(0) + 5.5), 0.06, 0.05, S['mast'], n=5)
        st.build(name + '_staff', parent=root)
        info['flag'] = flag_obj(name + '_ensign', (stx - 0.05, 0, dz(0) + 5.4), 3.6 if flag == 'us' else 4.0, 2.0 if flag == 'us' else 2.4,
                                us_flag if flag == 'us' else de_ensign, 180.0, amp=0.08, parent=root)
        jx = X(1) - 2.2
        st2 = MB()
        st2.cyl((jx, 0, dz(1)), (jx, 0, dz(1) + 3.2), 0.05, 0.04, S['mast'], n=5)
        st2.build(name + '_jackstaff', parent=root)
    return root, info


def world_of(info, p):
    return info['root'].matrix_world @ Vector(p)


def smoke_mat(name='smoke', light='#d9d2c6', shadow='#8f8a84', alpha=0.4):
    return FXG['soft_mat'](name, light, shadow, alpha=alpha, shadows=False)


SHOTS, FOCUS, FSTOP = {}, {}, {}
CUSTOM = {}                                                     # cam -> per-frame (pos, aim, lens) list, overrides SHOTS
EMIT = None                                                     # card emission override (the dark stokehold)

# =====================================================================================================================
if SET == 'cs':
    SEA, SEA2, SEA_LT, SEA_DK = '#5f8a8c', '#56808a', '#8db1ac', '#466f75'
    ROCK = ['#c79a74', '#b4876a', '#9a8a80', '#a99482', '#8a7e78', '#c4a284']
    GREEN = ['#7c8a4c', '#93a05a', '#6a7b44', '#a2a866']
    PLANK, PLANK2, PLANK3, PILE = '#8a6a48', '#7a5c3e', '#94744e', '#5e4632'
    COAL = ['#2a2a2e', '#36363b', '#1f1f23']
    SHED, SHED_DK, SHED_RF = '#9a7650', '#7d5e3e', '#6e5236'
    LH_W, LH_R = '#ece6d8', '#a8483a'
    # ---- the sea: a big plane, bands of tone, the plate's faceted chop (the near chop drifts with the swell)
    SB = MB()
    SB.poly([(-6000, -6000, 0), (6000, -6000, 0), (6000, 6000, 0), (-6000, 6000, 0)], [(0, 1, 2, 3)], SEA)
    for k in range(40):
        y0 = -200 + k * rr.uniform(8, 40)
        w = rr.uniform(3, 12)
        SB.poly([(-6000, y0, 0.01), (6000, y0, 0.01), (6000, y0 + w, 0.01), (-6000, y0 + w, 0.01)], [(0, 1, 2, 3)], SEA2 if k % 3 else SEA_DK)
    SB.build('cs_sea')
    CH = MB()
    for k in range(2600):
        x, y = rr.uniform(-220, 220), rr.uniform(-60, 300)
        d = math.hypot(x - 4, y + 42)
        L_ = rr.uniform(1.2, 3.6) * (1 + d / 30)
        h_ = L_ * rr.uniform(0.08, 0.16)
        CH.poly([(x, y, 0.02), (x + L_, y + h_ * 0.3, 0.02), (x + L_ * 0.45, y + h_, 0.02)], [(0, 1, 2)],
                rr.choice((SEA_LT, SEA_LT, '#8db0ac', SEA_DK, SEA2)))
    chop = CH.build('cs_chop')
    for f in KF:
        chop.location = (0.35 * TQ[f], 0.12 * math.sin(TQ[f] * 0.8), 0)
        chop.keyframe_insert('location', frame=f)
    _const(chop)
    # ---- the island: a faceted rock, green on top, a shelf for the shed on its south-east side
    IC = Vector((-56.0, 80.0))

    def isl_h(x, y):
        d = math.hypot((x - IC.x) / 30.0, (y - IC.y) / 26.0)
        h = 27.0 * max(0.0, 1 - d ** 1.5) - 2.5
        h += 6.0 * max(0.0, 1 - math.hypot((x - IC.x - 14) / 13, (y - IC.y + 8) / 11) ** 2)
        h += 1.6 * math.sin(x * 0.31 + y * 0.17) * max(0.0, 1 - d)
        sh = max(0.0, 1 - max(abs(x + 31) / 11.0, abs(y - 60) / 8.0) ** 4)          # the shelf at z 1.8
        h = h * (1 - sh) + 1.8 * sh
        return h

    def isl_c(cen, nrm, r_):
        if 1.6 < cen.z < 2.1 and nrm.z > 0.9:
            return '#a89474'
        if cen.z > 9 and nrm.z > 0.55:
            return r_.choice(GREEN)
        if cen.z > 15 and nrm.z > 0.35 and r_.random() < 0.6:
            return r_.choice(GREEN)
        return r_.choice(ROCK)
    TB = MB()
    terrain(TB, IC.x - 40, IC.x + 40, IC.y - 36, IC.y + 34, 26, 22, isl_h, isl_c, seed=4)
    TB.build('cs_island')
    BL = MB()                                                       # boulders on the waterline
    for k in range(60):
        a = rr.uniform(0, 6.283)
        x, y = IC.x + math.cos(a) * 31 * rr.uniform(0.95, 1.12), IC.y + math.sin(a) * 27 * rr.uniform(0.95, 1.12)
        if abs(x + 31) < 10 and abs(y - 52) < 6:
            continue
        BL.obox((x, y, rr.uniform(-0.4, 0.4)), (rr.uniform(0.8, 2.6), rr.uniform(0.7, 2.0), rr.uniform(0.5, 1.4)), rr.uniform(0, 180),
                rr.choice(ROCK), rx=rr.uniform(-15, 15))
    BL.build('cs_boulders', normals=True)
    # the lighthouse on the summit, a keeper's hut
    LHP = Vector((IC.x + 6.0, IC.y + 1.0, isl_h(IC.x + 6.0, IC.y + 1.0) - 0.6))
    LB = MB()
    LB.cyl(LHP, LHP + Vector((0, 0, 9.5)), 1.7, 1.25, LH_W, n=10)
    LB.cyl(LHP + Vector((0, 0, 9.5)), LHP + Vector((0, 0, 9.8)), 1.8, 1.8, '#3a3634', n=10)
    LB.cyl(LHP + Vector((0, 0, 9.8)), LHP + Vector((0, 0, 11.2)), 1.0, 1.0, '#e8dfb8', n=8)
    LB.cyl(LHP + Vector((0, 0, 11.2)), LHP + Vector((0, 0, 12.6)), 1.25, 0.12, LH_R, n=8)
    for z in (3.0, 6.2):
        LB.box(LHP.x - 0.25, LHP.y - 1.62 - 0.05, LHP.z + z, LHP.x + 0.25, LHP.y - 1.5, LHP.z + z + 0.7, '#3a3634')
    LB.box(LHP.x + 2.0, LHP.y - 2.0, LHP.z - 0.5, LHP.x + 5.5, LHP.y + 1.0, LHP.z + 2.4, LH_W)
    LB.gable(LHP.x + 2.0, LHP.y - 2.0, LHP.x + 5.5, LHP.y + 1.0, LHP.z + 2.4, 1.3, LH_R, over=0.25)
    LB.build('cs_lighthouse', normals=True)
    IT, IFR = MB(), MB()
    for k, (dx, dy) in enumerate(((10, -16), (14, -12), (-6, -20), (18, -6), (4, -22))):
        x, y = IC.x + dx, IC.y + dy
        palm(IT, IFR, x, y, rr.uniform(6, 9), 300 + k, L=3.0, n=9, z0=isl_h(x, y) - 0.3)
    for k in range(40):
        a = rr.uniform(-1.2, 2.4)
        d = rr.uniform(6, 24)
        x, y = IC.x + math.cos(a) * d, IC.y + math.sin(a) * d * 0.9
        z = isl_h(x, y)
        if z > 3:
            IFR.obox((x, y, z + 0.3), (rr.uniform(0.6, 1.4), rr.uniform(0.5, 1.1), rr.uniform(0.35, 0.7)), rr.uniform(0, 180), rr.choice(GREEN + ['#5f7040']))
    for k in range(24):                                              # a path up to the lighthouse
        u = k / 23
        x, y = -31 + (LHP.x + 31) * u + 4 * math.sin(u * 7), 60 + (LHP.y - 60) * u
        IFR.obox((x, y, isl_h(x, y) + 0.05), (0.9, 0.5, 0.06), math.degrees(u * 7), '#c9b48a')
    IT.build('cs_island_trunks')
    IFR.build('cs_island_green')
    # the coal shed on the shelf: plank walls, a dark open front, a gabled roof; heaps, crates, barrels, a barrow
    SHX0, SHX1, SHY0, SHY1 = -40.0, -30.0, 58.0, 65.0
    SD_ = MB()
    SD_.box(SHX0, SHY0, 1.8, SHX1, SHY1, 6.0, SHED)
    for k in range(int((SHX1 - SHX0) / 0.5)):
        x = SHX0 + k * 0.5
        SD_.box(x, SHY0 - 0.04, 1.8, x + 0.06, SHY0, 6.0, SHED_DK)
    SD_.box(SHX0 + 2.5, SHY0 - 0.05, 1.8, SHX1 - 2.5, SHY0 - 0.01, 5.0, '#2a2420')
    SD_.gable(SHX0, SHY0, SHX1, SHY1, 6.0, 2.4, SHED_RF, over=0.5, gcol=SHED)
    for k, (x, y) in enumerate(((-29.0, 57.0), (-28.0, 58.2), (-28.6, 56.0))):
        SD_.box(x, y, 1.8, x + 0.8, y + 0.8, 2.6, PLANK3 if k % 2 else PLANK)
    for k, (x, y) in enumerate(((-26.5, 59.5), (-25.8, 60.3))):
        SD_.cyl((x, y, 1.8), (x, y, 2.75), 0.32, 0.32, '#6e5236', n=8)
        SD_.cyl((x, y, 2.2), (x, y, 2.3), 0.34, 0.34, '#3a3634', n=8)
    SD_.build('cs_shed', normals=True)
    HEAPS = Lumps()
    for k, (cx, cy, rx, ry, h) in enumerate(((-45.5, 59.0, 4.5, 3.2, 3.6), (-26.0, 63.5, 3.5, 2.8, 2.8), (-36.0, 55.5, 2.6, 1.8, 1.4),
                                             (-22.5, 57.0, 2.0, 1.6, 1.1))):
        coal_heap(HEAPS, cx, cy, 1.7, rx, ry, h, 140, seed=10 + k, chunk=0.4)
    heaps = HEAPS.build('cs_heaps', COAL[0])
    # ---- the pier: from the shelf out to the ship's stern, on piles, planked across, braces, bollards, coal tubs
    PA, PB = Vector((-24.0, 53.5)), Vector((-3.0, 29.0))
    PD = (PB - PA).normalized()
    PN = Vector((-PD.y, PD.x))
    PZ, PW = 2.1, 3.6
    PR = MB()
    plen = (PB - PA).length
    k = 0
    s = 0.0
    while s < plen:
        w = rr.uniform(0.24, 0.3)
        a, b = PA + PD * s, PA + PD * (s + w - 0.03)
        jog = rr.uniform(-0.1, 0.1)
        vs = [(*(a - PN * (PW / 2 + jog)), PZ), (*(b - PN * (PW / 2 + jog)), PZ), (*(b + PN * (PW / 2 - jog)), PZ), (*(a + PN * (PW / 2 - jog)), PZ)]
        top = [(v[0], v[1], v[2] + 0.07) for v in vs]
        PR.poly(vs + top, [(4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)], rr.choice((PLANK, PLANK2, PLANK3, PLANK)))
        s += w
        k += 1
    for sgn in (-1, 1):
        a, b = PA + PN * sgn * (PW / 2 - 0.2), PB + PN * sgn * (PW / 2 - 0.2)
        PR.cyl((a.x, a.y, PZ - 0.2), (b.x, b.y, PZ - 0.2), 0.14, 0.14, PILE, n=4)
    npile = int(plen / 3.0) + 1
    for i in range(npile):
        c = PA + PD * (i * plen / (npile - 1))
        for sgn in (-1, 1):
            p = c + PN * sgn * (PW / 2 - 0.15)
            PR.cyl((p.x, p.y, -2.0), (p.x + rr.uniform(-0.05, 0.05), p.y, PZ), 0.17, 0.15, PILE, n=6)
            PR.box(p.x - 0.18, p.y - 0.18, -0.15, p.x + 0.18, p.y + 0.18, 0.25, '#3e4a44')                 # the wet weed line
        if i < npile - 1:
            c2 = PA + PD * ((i + 1) * plen / (npile - 1))
            for sgn in (-1, 1):
                p, q = c + PN * sgn * (PW / 2 - 0.15), c2 + PN * sgn * (PW / 2 - 0.15)
                PR.cyl((p.x, p.y, 0.4), (q.x, q.y, PZ - 0.3), 0.06, 0.06, PILE, n=4)
            p, q = c - PN * (PW / 2 - 0.15), c + PN * (PW / 2 - 0.15)
            PR.cyl((p.x, p.y, 0.5), (q.x, q.y, PZ - 0.3), 0.06, 0.06, PILE, n=4)
    for i in (0.3, 0.65, 0.98):
        c = PA + PD * plen * i - PN * (PW / 2 - 0.35)
        PR.cyl((c.x, c.y, PZ), (c.x, c.y, PZ + 0.5), 0.16, 0.13, '#2e2a26', n=8)
    end = PB - PD * 0.2
    for z in range(5):                                                             # a ladder down at the end
        PR.box(end.x - 0.4, end.y - 0.04, PZ - 0.4 - z * 0.45, end.x + 0.4, end.y + 0.04, PZ - 0.35 - z * 0.45, PLANK2)
    TUBS = Lumps()
    for k, d in enumerate((plen - 3.0, plen - 5.5)):
        c = PA + PD * d + PN * 0.6
        PR.box(c.x - 0.6, c.y - 0.45, PZ + 0.07, c.x + 0.6, c.y + 0.45, PZ + 0.85, PLANK3)
        coal_heap(TUBS, c.x, c.y, PZ + 0.8, 0.5, 0.35, 0.25, 18, seed=40 + k, chunk=0.12)
    PR.build('cs_pier', normals=True)
    TUBS.build('cs_tubs', COAL[1])
    # ---- the cruiser (peacetime white and buff), port side to us; a coal port amidships over the lighter
    CX0, CY0 = 14.0, 50.0
    shipy = CY0 + (0.9 if CAMN == 'cs2' else 0.0)                 # (cs2: the hull steps back behind the plated patch)
    ship, SI = cruiser('cs_ship', SCHEMES['us_white'], L=76.0, B=12.5, D=5.4, funnels=(0.43, 0.6), kind='olympia',
                       loc=(CX0, shipy, 0), skip=((-9.0, -3.0),), hf=8.0, flag='us')
    HY = CY0 - 6.25                                                # her port side (y 43.5) along the lighter
    smk = smoke_mat()
    fx_ = CX0 + SI['funnels'][1]
    PL = FXG['Plume']('funnel', (fx_, shipy, SI['dh_top'] + SI['hf'] + 0.3), smk, n=14, r0=0.8, r1=5.0, rise=10.0,
                      drift=(-26.0, 18.0, 2.0), life=7.0, seed=8, sub=2)
    PL.key(KF, [20.0 + TQ[f] for f in KF])
    # a gangway stage from the pier's end up to her quarterdeck
    GW = MB()
    g0, g1 = Vector((PB.x + 0.5, PB.y + 0.6, PZ + 0.07)), Vector((PB.x + 3.5, HY - 0.2, 5.4))
    gd = (g1 - g0)
    gl = gd.length
    gn = Vector((-gd.y, gd.x, 0)).normalized()
    for sgn in (-1, 1):
        GW.cyl(g0 + gn * sgn * 0.45, g1 + gn * sgn * 0.45, 0.06, 0.06, PLANK2, n=4)
        GW.cyl(g0 + gn * sgn * 0.45 + Vector((0, 0, 1.0)), g1 + gn * sgn * 0.45 + Vector((0, 0, 1.0)), 0.025, 0.025, '#3a3430', n=3)
    for i in range(int(gl / 0.35)):
        c = g0 + gd * (i / int(gl / 0.35))
        GW.obox(c, (0.06, 0.48, 0.03), math.degrees(math.atan2(gd.y, gd.x)), PLANK if i % 2 else PLANK3)
    GW.build('cs_gangway', normals=True)
    # ---- the coal lighter alongside: a heavy wooden barge, strakes, ribs, thwarts, a heap of coal, shovels
    LX0, LX1, LY0, LY1 = -6.0, 11.0, HY - 5.3, HY - 0.15
    LGT = empty('lighter', (0, 0, 0))

    def lighter(name, x0, x1, y0, y1, parent, coal=True, seed=0):
        lb = MB()
        r_ = random.Random(seed)
        zf, zg = 0.3, 1.15
        lb.box(x0 + 0.6, y0 + 0.3, -0.6, x1 - 0.6, y1 - 0.3, zf, '#4a3a2c')
        for k in range(5):                                                       # strakes on both sides and the ends
            z0, z1 = -0.5 + k * (zg + 0.5) / 5, -0.5 + (k + 1) * (zg + 0.5) / 5
            col = ('#6e543a', '#62492f', '#765a3e', '#5a4430', '#6a5036')[k]
            sl = (4 - k) * 0.09
            lb.poly([(x0 + 0.6 - sl, y0 + sl * 0.4, z0), (x1 - 0.6 + sl, y0 + sl * 0.4, z0), (x1 - 0.4, y0, z1), (x0 + 0.4, y0, z1)], [(0, 1, 2, 3)], col)
            lb.poly([(x0 + 0.6 - sl, y1 - sl * 0.4, z0), (x1 - 0.6 + sl, y1 - sl * 0.4, z0), (x1 - 0.4, y1, z1), (x0 + 0.4, y1, z1)], [(3, 2, 1, 0)], col)
            lb.poly([(x0 + 0.6 - sl, y0 + sl, z0), (x0 + 0.6 - sl, y1 - sl, z0), (x0 + 0.4, y1, z1), (x0 + 0.4, y0, z1)], [(0, 1, 2, 3)], col)
            lb.poly([(x1 - 0.6 + sl, y0 + sl, z0), (x1 - 0.6 + sl, y1 - sl, z0), (x1 - 0.4, y1, z1), (x1 - 0.4, y0, z1)], [(3, 2, 1, 0)], col)
        for x in (x0 + 0.4, x1 - 0.4):                                           # the gunwale caps
            lb.box(x - 0.12, y0, zg, x + 0.12, y1, zg + 0.12, '#7e6446')
        for y in (y0, y1):
            lb.box(x0 + 0.4, y - 0.12, zg, x1 - 0.4, y + 0.12, zg + 0.12, '#7e6446')
        x = x0 + 1.0
        while x < x1 - 0.8:                                                      # ribs inside
            for y in (y0 + 0.14, y1 - 0.14):
                lb.box(x - 0.06, y - 0.06, zf, x + 0.06, y + 0.06, zg, '#4e3c2c')
            x += 0.9
        for x in (x0 + 2.0, x1 - 2.0):
            lb.box(x - 0.15, y0, zg - 0.25, x + 0.15, y1, zg - 0.1, '#5e4832')
        for x in (x0 + 1.0, x1 - 1.0):                                           # mooring posts
            lb.cyl((x, (y0 + y1) / 2, zf), (x, (y0 + y1) / 2, zg + 0.5), 0.12, 0.11, '#4a3a2a', n=6)
        ob = lb.build(name, normals=True, parent=parent)
        if coal:
            lm = Lumps()
            coal_heap(lm, x0 + (x1 - x0) * 0.22, (y0 + y1) / 2 - 0.4, zf, (x1 - x0) * 0.2, (y1 - y0) * 0.36, 1.25, 220, seed=seed + 1, chunk=0.2)
            coal_heap(lm, x1 - 2.5, (y0 + y1) / 2, zf, 1.6, 1.2, 0.8, 60, seed=seed + 2, chunk=0.17)
            hp = lm.build(name + '_coal', COAL[0])
            hp.parent = parent
        return ob
    lighter('cs_lighter', LX0, LX1, LY0, LY1, LGT, seed=50)
    bob(LGT, 0.03, 0.4, 4.6)
    # ---- the stepped stages hung on her side: landings with cleats, inclined ladders between them, the ropes up
    STAGES = [(2.6, 4.4, 1.55), (4.0, 5.8, 2.4), (5.4, 7.2, 3.25)]
    PORTX, PORTZ0, PORTZ1 = 7.95, 3.85, 4.7
    if CH_SET:
        # round 2: the porters' feet are solved from the coal port back down the chain (each giver's grip lands on the
        # receiver's grip, seen from the shot's mid camera), and the three stages are hung under them
        CH2 = chain2_layout(HY, PORTX, PORTZ0)
        STAGES = CH2['stages']
    ST = MB()
    STAGE_BOXES = []
    for i, (x0, x1, z, *fy) in enumerate(STAGES):
        # (r3: the front edge 5 cm in front of the man's feet; the ropes at the very ends, clear of him)
        y0, y1 = (fy[0] - 0.05 if fy else HY - 0.62), HY - 0.06
        STAGE_BOXES.append((x0, y0, z - 0.2, x1, y1, z))
        ST.box(x0, y0, z - 0.08, x1, y1, z, PLANK if i % 2 else PLANK3)
        for xx in (x0 + 0.1, (x0 + x1) / 2, x1 - 0.1):
            ST.box(xx - 0.05, y0, z - 0.2, xx + 0.05, y1, z - 0.08, PLANK2)
        for xx in ((x0 + 0.03, x1 - 0.03) if fy else (x0 + 0.15, x1 - 0.15)):     # hanging ropes up to the rail
            ST.cyl((xx, y0 + 0.03, z), (xx + (0.0 if fy else 0.1), HY - 0.02, 5.4 + 0.9), 0.02, 0.02, '#b5a07a', n=3, caps=False)
        if i < len(STAGES) - 1 and not fy:                                       # a short inclined tread ladder to the next
            nx0, nx1, nz = STAGES[i + 1][:3]
            for k in range(3):
                u = (k + 1) / 4
                ST.box(x1 - 0.5 + u * 0.4, y0 + 0.05, z + u * (nz - z) - 0.03, x1 - 0.2 + u * 0.4, y1 - 0.05, z + u * (nz - z) + 0.02, PLANK2)
            for yy in (y0 + 0.05, y1 - 0.05):
                ST.cyl((x1 - 0.5, yy, z), (nx0 + 0.3, yy, nz), 0.03, 0.03, PLANK2, n=4)
    ST.box(1.4, LY1 - 0.1, 0.3, 2.8, HY - 0.06, 1.15 + 0.12, PLANK3)                     # a step up from the coal onto stage 1
    ST.build('cs_stages', normals=True)
    # the coal port: a dark square opening in a heavy frame, a hinged lid propped open above it
    CPB = MB()
    if CAMN != 'cs2':
        CPB.box(PORTX - 0.55, HY - 0.06, PORTZ0 - 0.12, PORTX + 0.55, HY - 0.0, PORTZ1 + 0.12, '#d2cab6')
        CPB.box(PORTX - 0.45, HY - 0.08, PORTZ0, PORTX + 0.45, HY - 0.05, PORTZ1, '#1a1816')
    CPB.obox((PORTX, HY - 0.32, PORTZ1 + 0.28), (0.5, 0.04, 0.45), 0.0, '#e2dccb', rx=-58)
    CPB.cyl((PORTX - 0.4, HY - 0.05, PORTZ1 + 0.1), (PORTX - 0.4, HY - 0.6, PORTZ1 + 0.55), 0.015, 0.015, '#3a3430', n=3)
    CPB.build('cs_coalport', normals=True)
    # a second lighter moored off the pier, a sampan, a far steamer and islands; clouds; gulls
    LG2 = empty('lighter2', (0, 0, 0))
    lighter('cs_lighter2', -31.0, -19.0, 41.0, 45.6, LG2, seed=60)
    bob(LG2, 0.035, 0.5, 5.3, ph=1.0)
    FAR = MB()
    for k, (x, y, w, h) in enumerate(((-900, 1900, 900, 70), (-200, 2600, 1300, 120), (700, 2100, 800, 55), (1500, 2800, 1400, 140),
                                      (-1700, 2500, 1000, 90))):
        def hf_(xx, yy, x=x, y=y, w=w, h=h):
            return h * max(0.0, 1 - ((xx - x) / w) ** 2 - ((yy - y) / (w * 0.35)) ** 2) ** 0.8 - 2
        terrain(FAR, x - w, x + w, y - w * 0.35, y + w * 0.35, 14, 4, hf_, lambda c, n_, r_: r_.choice(('#8fa59a', '#88a094', '#9aada0')), seed=70 + k)
    FAR.build('cs_far_islands')
    FS = MB()                                                       # a far steamer, hull down, and a junk under sail
    FS.box(380, 900, 0, 440, 908, 5, '#4a4644')
    FS.box(395, 901, 5, 425, 907, 8, '#d8d0c0')
    FS.ocyl((410, 904), 8, 15, 1.6, 1.6, '#3a3634', n=8)
    FS.box(-260, 420, 0, -248, 424, 1.6, '#5a4434')
    FS.poly([(-255, 422, 1.6), (-250, 422, 1.6), (-251, 422, 10), (-258, 422, 9)], [(0, 1, 2, 3), (3, 2, 1, 0)], '#7e604a')
    FS.build('cs_far_ships')
    pl2 = FXG['Plume']('farsmoke', (410, 904, 15.5), smk, n=8, r0=1.5, r1=9, rise=24, drift=(-50, 10, 0), life=10.0, seed=31)
    pl2.key(KF, [20.0 + TQ[f] for f in KF])
    cm = FXG['soft_mat']('cloud', '#f6e8cc', '#c2b49e', shadows=False)
    for k, (x, y, z, w, h) in enumerate(((-700, 1500, 160, 700, 190), (300, 1700, 180, 900, 220), (1300, 1500, 170, 700, 180),
                                         (-1500, 1300, 150, 600, 170), (-200, 2400, 260, 900, 200))):
        FXG['cloud'](f'cloud{k}', (x, y, z), w, h, cm, seed=20 + k)
    BIRDS = [L['flyer']('gull0', (-30, 30, 14), (40, 70, 22), 0.0, 7.0, col='#ece9e2', span=0.9, flap=0.7, rate=2.4),
             L['flyer']('gull1', (30, 20, 18), (-40, 60, 15), 0.6, 7.5, col='#e4e0d8', span=0.9, flap=0.7, rate=2.1),
             L['flyer']('gull2', (-60, 50, 26), (10, 90, 30), 1.2, 8.0, col='#e8e4dc', span=0.8, flap=0.7, rate=2.6)]

    # ---- people: the basket chain (porter98_m passing up: pa1 front, pa2 3/4, pa3 profile), porters on the pier with
    # baskets on their shoulders (the walk kit), two at the heaps; sailors far up on her deck (c_seaman, far only)
    CHAIN = [('ch0', (3.0, HY - 0.9, 0.3), 'pa1'), ('ch1', (3.4, HY - 0.36, 1.55), 'pa2'), ('ch2', (4.8, HY - 0.36, 2.4), 'pa3'),
             ('ch3', (6.3, HY - 0.36, 3.25), 'pa2')]
    per = 1.6
    if CH_SET and not CHAIN2:                          # (r3: CS1's far chain on the round 2 stages)
        CHAIN = [(nm, tuple(CH2['feet'][k + 1]), cell) for k, (nm, _, cell) in enumerate(CHAIN)]
    for k, (nm, (x, y, z), cell) in enumerate(CHAIN if not CHAIN2 else []):      # (cs2 round 2: chain2_build below)
        fc = face_to(x, y, PORTX, HY) if k else face_to(x, y, 3.4, HY)
        stander(nm, 'porter98_m', x, y, fc, z=z)
        alt = {'pa1': 'pa2', 'pa2': 'pa1', 'pa3': 'pa2'}[cell]
        beats = []
        t = (k * 0.4) % per
        while t < NK / FPS + per:
            beats.append((F_(t), F_(t + 0.5), {'cell': alt}))
            t += per
        life(nm, roll=False, cell=cell, flip='face', beats=beats)
    LOADERS = [('ld0', (-2.3, HY - 2.8, 1.45)), ('ld1', (-0.4, HY - 3.6, 1.15))]
    if CHAIN2:                                         # (round 2: the chain climbs from frame centre; the next man in the
        LOADERS = [('ld0', (2.05, HY - 0.85, 0.3)), ('ld1', (-0.4, HY - 3.6, 1.15))]   # queue fills the lower left)
    for nm, (x, y, z) in LOADERS:
        stander(nm, 'porter98_m', x, y, face_to(x, y, 2.0, HY - 1.0), z=z)
        if CHAIN2 and nm == 'ld0':                     # (r3) he waits, then lowers the basket and sets it down on the coal
            life(nm, roll=False, cell='pa2', flip='face', breath=(0.008, 2.6, 0.4),
                 beats=[(F_(2.3), F_(3.3), {'cell': 'pb3'}), (F_(3.3), F_(4.9), {'cell': 'pb2'}), (F_(4.9), NK + 10, {'cell': 'pb1'})])
        else:
            life(nm, roll=False, cell='pa1', flip='face')
    if CAMN == 'cs1':
        for k in range(5):
            walker(f'pw{k}', 'porter98_m', [(*PA, PZ + 0.07), (*(PB - PD * 1.5), PZ + 0.07)], -k * 3.3, 1.05, phase=k * 0.27)
            POSE.setdefault(f'pw{k}', {})
        for k, (x, y) in enumerate(((-37.5, 51.0), (-53.0, 50.0))):
            stander(f'heap{k}', 'porter98_m', x, y, face_to(x, y, -40, 40), z=1.8)
            life(f'heap{k}', roll=False)
        for k, x in enumerate((-30.0, 6.0, 30.0)):
            stander(f'sail{k}', 'seaman', CX0 + x, HY + 1.2, 180.0 + rr.uniform(-40, 40), z=SI['dz'](0.5 + x / 76.0))
            life(f'sail{k}', roll=False)
    # the sailor in the coal port (cs2): only his chest, arms and head show over the sill (c_seaman pa1, arms forward)
    SEAMAN_PORT = Vector((PORTX + 0.12, HY + 0.32, PORTZ0 - 0.5))
    if CAMN == 'cs2':
        stander('portman', 'seaman', SEAMAN_PORT.x, SEAMAN_PORT.y, -90.0, z=SEAMAN_PORT.z)
        life('portman', roll=False, cell='pa1', flip='face', breath=(0.006, 2.2, 0.0))
    # ---- cs2: the plated hull patch in front of her real side (rivets, seams, streaks, the boot-top, the port's hole)
    if CAMN == 'cs2':
        PT = MB()
        x0, x1 = -8.0, 16.0
        zt = 5.4
        yP = HY
        hx0, hx1, hz0, hz1 = PORTX - 0.45, PORTX + 0.45, PORTZ0, PORTZ1
        # the plating as quads, leaving the port's hole: rows of plates (strakes) with staggered butts, alternate tones
        z = -0.6
        row = 0
        HULLW = ['#ece6d6', '#e6dfcd', '#efe9da', '#e2dbc8']
        while z < zt:
            zh = min(zt, z + 1.15)
            col_b = '#9e3b2c' if zh <= 0.5 else None
            x = x0 + (0.0 if row % 2 else 1.6)
            if row % 2 == 0:
                PT.poly([(x0, yP, z), (x, yP, z), (x, yP, zh), (x0, yP, zh)], [(3, 2, 1, 0)], col_b or HULLW[row % 4])
            while x < x1:
                xw = min(x1, x + 3.2)
                c_ = col_b or HULLW[(row + int(x)) % 4]
                if zh > hz0 and z < hz1 and xw > hx0 and x < hx1:            # split round the hole
                    for (a0, a1, b0, b1) in ((x, hx0, z, zh), (hx1, xw, z, zh), (hx0, hx1, z, hz0), (hx0, hx1, hz1, zh)):
                        if a1 > a0 and b1 > b0:
                            PT.poly([(a0, yP, b0), (a1, yP, b0), (a1, yP, b1), (a0, yP, b1)], [(3, 2, 1, 0)], c_)
                else:
                    PT.poly([(x, yP, z), (xw, yP, z), (xw, yP, zh), (x, yP, zh)], [(3, 2, 1, 0)], c_)
                # rivet rows along the butt and the seam
                for zz in [z + 0.06 + i * 0.16 for i in range(int((zh - z) / 0.16))]:
                    if not (hx0 - 0.1 < xw < hx1 + 0.1 and hz0 - 0.1 < zz < hz1 + 0.1):
                        PT.box(xw - 0.04, yP - 0.018, zz - 0.013, xw - 0.014, yP, zz + 0.013, '#cfc7b2')
                x = xw
            for xx in [x0 + 0.1 + i * 0.17 for i in range(int((x1 - x0) / 0.17))]:
                if not (hx0 - 0.1 < xx < hx1 + 0.1 and hz0 - 0.15 < zh < hz1 + 0.15):
                    PT.box(xx - 0.013, yP - 0.018, zh - 0.045, xx + 0.013, yP, zh - 0.019, '#cfc7b2')
            PT.box(x0, yP - 0.012, zh - 0.012, x1, yP, zh + 0.006, '#b9b19c')            # the seam's shadow line
            z = zh
            row += 1
        # the sheer strake, the rail and its stanchions along the top; portholes; streaks of rust and coal dust
        PT.box(x0, yP - 0.06, zt - 0.1, x1, yP + 0.3, zt + 0.08, '#ddd5c2')
        for xx in [x0 + i * 1.2 for i in range(int((x1 - x0) / 1.2) + 1)]:
            PT.box(xx - 0.03, yP + 0.05, zt + 0.08, xx + 0.03, yP + 0.11, zt + 1.05, '#ddd5c2')
        PT.cyl((x0, yP + 0.08, zt + 1.05), (x1, yP + 0.08, zt + 1.05), 0.035, 0.035, '#ddd5c2', n=4)
        PT.cyl((x0, yP + 0.08, zt + 0.55), (x1, yP + 0.08, zt + 0.55), 0.015, 0.015, '#ddd5c2', n=3)
        for xx in (-5.0, -2.6, 0.0, 2.4, 11.2, 13.6):
            PT.cyl((xx, yP - 0.05, 4.15), (xx, yP + 0.01, 4.15), 0.17, 0.17, '#b9b19c', n=10)
            PT.cyl((xx, yP - 0.06, 4.15), (xx, yP - 0.04, 4.15), 0.12, 0.12, '#2b2a28', n=10)
            if xx in (0.0, 11.2):
                PT.box(xx - 0.04, yP - 0.03, 2.9, xx + 0.04, yP - 0.02, 3.98, '#b0a088')
        for k in range(26):
            xx = rr.uniform(x0, x1)
            if hx0 - 0.6 < xx < hx1 + 0.6:
                continue
            ln = rr.uniform(0.4, 2.2)
            z0_ = rr.uniform(0.6, 4.6)
            PT.box(xx - rr.uniform(0.02, 0.07), yP - 0.03, z0_ - ln, xx + 0.03, yP - 0.02, z0_, rr.choice(('#c9bfa8', '#b8ab90', '#a99c86')))
        for k in range(22):                                                         # coal dust under the port and the stages
            xx = rr.uniform(hx0 - 1.0, hx1 + 0.4)
            ln = rr.uniform(0.3, 1.8)
            PT.box(xx - rr.uniform(0.02, 0.06), yP - 0.035, max(0.6, hz0 - 0.2 - ln), xx + 0.02, yP - 0.028, hz0 - 0.1 - rr.uniform(0, 0.4),
                   rr.choice(('#a39d92', '#968f84', '#b0aa9e')))
        PT.box(-8.0, yP - 0.04, 0.42, 16.0, yP - 0.03, 0.5, '#7a3a2e')
        # the opening's frame and the dark bunker behind it (the sailor stands in it)
        PT.box(hx0 - 0.1, yP - 0.09, hz0 - 0.1, hx0, yP + 0.02, hz1 + 0.1, '#d6cfbc')
        PT.box(hx1, yP - 0.09, hz0 - 0.1, hx1 + 0.1, yP + 0.02, hz1 + 0.1, '#d6cfbc')
        PT.box(hx0 - 0.1, yP - 0.09, hz0 - 0.12, hx1 + 0.1, yP + 0.02, hz0, '#c9c1ac')
        PT.box(hx0 - 0.1, yP - 0.09, hz1, hx1 + 0.1, yP + 0.02, hz1 + 0.1, '#d6cfbc')
        PT.box(hx0, yP + 0.02, hz0 - 1.4, hx1, yP + 0.85, hz0 - 1.38, '#141210')
        PT.box(hx0 - 0.02, yP + 0.84, hz0 - 1.4, hx1 + 0.02, yP + 0.86, hz1 + 0.3, '#16130f')
        PT.box(hx0 - 0.02, yP + 0.02, hz1, hx1 + 0.02, yP + 0.86, hz1 + 0.02, '#1c1814')
        for sx in (hx0 - 0.02, hx1):
            PT.box(sx, yP + 0.02, hz0 - 1.4, sx + 0.02, yP + 0.86, hz1, '#1a1612')
        PT.build('cs_hullpatch', normals=True)
        lt = bpy.data.lights.new('bunker', 'POINT')
        lt.energy, lt.color, lt.shadow_soft_size = 8.0, (1.0, 0.85, 0.65), 0.2
        lo = bpy.data.objects.new('bunker', lt)
        sc.collection.objects.link(lo)
        lo.location = (PORTX - 0.2, HY + 0.2, PORTZ1 - 0.1)
        # the hero basket at the port: held at the sill, then tipped in (a black spill into the port, a few lumps over
        # the edge and down the hull), a puff of dust
        tip = BT['tip']
        hb_ = MB()
        if CHAIN2:                                     # (round 2: the chain's basket size; the pivot 0.1 under the rim)
            basket(hb_, (0, 0, -0.1), r=BASK_R, h=BASK_H, seed=5)
        else:
            basket(hb_, (0, 0, -0.15), r=0.3, h=0.3, seed=5)
        hbo = hb_.build('hero_basket')
        piv = empty('hero_piv', (PORTX - 0.05, HY - 0.12, PORTZ0 + 0.15))
        hbo.parent = piv
        for f in range(NK):
            t = f / FPS
            u = smoother((t - tip) / 0.45)
            piv.location = Vector((PORTX - 0.05 - 0.35 * (1 - smoother((t - tip + 0.6) / 0.5)), HY - 0.12 + 0.05 * u, PORTZ0 + 0.12 + 0.12 * u))
            piv.rotation_euler = (math.radians(-105 * u), math.radians(6 * u), 0)
            piv.keyframe_insert('location', frame=f)
            piv.keyframe_insert('rotation_euler', frame=f)
        r2 = random.Random(77)
        cm_ = [mat(c) for c in COAL]
        for k in range(46):
            ob = ico(f'spill{k}', (0, 0, 0), r2.uniform(0.035, 0.08), COAL[k % 3], sub=0, sq=(1, 0.8, 0.7), seed=k)
            outside = k < 9
            t0 = tip + 0.12 + r2.uniform(0, 0.3)
            p0 = Vector((PORTX + r2.uniform(-0.2, 0.2), HY - 0.15 + r2.uniform(-0.05, 0.1), PORTZ0 + 0.3 + r2.uniform(0, 0.15)))
            v0 = Vector((r2.uniform(-0.3, 0.3), (r2.uniform(-0.5, -0.1) if outside else r2.uniform(0.9, 1.8)), r2.uniform(0.2, 0.9)))
            spin = Vector((r2.uniform(-9, 9), r2.uniform(-9, 9), r2.uniform(-9, 9)))
            for f in range(NK):
                t = f / FPS - t0
                if t < 0:
                    ob.location, ob.scale = p0, (0.001,) * 3
                else:
                    p = p0 + v0 * t + Vector((0, 0, -4.9 * t * t))
                    if not outside and p.y > HY + 0.6:
                        p.y = HY + 0.6
                    if outside and p.z < 1.2:
                        p.z = 1.2
                    ob.location, ob.scale = p, (1, 1, 1)
                    ob.rotation_euler = tuple(spin * t)
                ob.keyframe_insert('location', frame=f)
                ob.keyframe_insert('scale', frame=f)
                ob.keyframe_insert('rotation_euler', frame=f)
        dm = FXG['soft_mat']('coaldust', '#7a746c', '#3e3a36', alpha=0.55, shadows=False)
        Puff('tipdust', (PORTX, HY - 0.1, PORTZ0 + 0.3), dm, tip + 0.2, 0.22, drift=(0.15, -0.25, 0.25), life=2.0, grow=0.5, n=5, seed=3)
        # coal dust drifting in the sun along the stages; the soft foreground basket swung past the lens early
        dmat = FXG['soft_mat']('mote', '#5a564e', '#2e2a26', alpha=0.8, shadows=False)
        specks('mote', ((1.0, 8.5), (HY - 2.5, HY - 0.4), (1.0, 5.2)), 70, dmat, size=0.018, drift=(0.06, -0.02, 0.03))
        fb = MB()
        basket(fb, (0, 0, 0), r=0.24, h=0.24, seed=9)
        fbo = fb.build('fg_basket')

    # ---- cameras and looks
    if CAMN == 'cs1':
        A = Vector((4.0, -46.0, 9.5))
        aim = A + Vector((math.sin(math.radians(-2.5)), math.cos(math.radians(-2.5)), 0.0)) * 90 + Vector((0, 0, -4.0))
        view = (aim - A).normalized()
        right = Vector((view.y, -view.x, 0)).normalized()
        SHOTS['cs1'] = [(0.0, tuple(A), tuple(aim), 35.0), (BT['len'], tuple(A + right * 1.2), tuple(aim + right * 1.2), 35.0)]
        FOCUS['cs1'] = [(0.0, 92.0)]
        FSTOP['cs1'] = 0.9
        # the soft foreground: we watch from a collier's deck; its bulwark and the edge of its coal heap close at lower
        # left (the camera trucks right, they slide away left)
        FG = empty('collier', (0, 0, 0))
        fz = A.z - 1.75
        fm = MB()
        b0, b1 = A + view * 4.0 - right * 4.2, A + view * 7.5 - right * 1.6
        bd = (b1 - b0).normalized()
        bn = Vector((bd.y, -bd.x, 0))
        for k in range(int((b1 - b0).length / 0.5) + 1):
            p = b0 + bd * k * 0.5
            fm.box(p.x - 0.06, p.y - 0.06, fz, p.x + 0.06, p.y + 0.06, fz + 1.0, PILE)
        for zz, col in ((fz + 0.3, PLANK2), (fz + 0.62, PLANK)):
            fm.poly([(*(b0.xy), zz), (*(b1.xy), zz), (*(b1.xy), zz + 0.28), (*(b0.xy), zz + 0.28)], [(0, 1, 2, 3), (3, 2, 1, 0)], col)
        fm.obox(((b0 + b1) / 2).to_2d().to_3d() + Vector((0, 0, fz + 1.02)), ((b1 - b0).length / 2 + 0.1, 0.11, 0.05), math.degrees(math.atan2(bd.y, bd.x)), '#7e6446')
        fm.build('cs_collier', normals=True, parent=FG)
        lm = Lumps()
        hc = A + view * 5.2 - right * 1.5
        coal_heap(lm, hc.x, hc.y, fz, 1.3, 1.0, 0.85, 130, seed=90, chunk=0.15)
        lm.build('cs_collier_coal', COAL[0]).parent = FG
        bob(FG, 0.04, 0.25, 5.0, ph=0.4)
        # a sampan crossing the near water at right, sculled from the stern; a near gull
        SP = MB()
        SP.poly([(-3.2, 0, 0.5), (-2.4, -0.8, 0.0), (2.4, -0.7, 0.0), (3.4, 0, 0.6), (2.4, 0.7, 0.0), (-2.4, 0.8, 0.0)], [(0, 1, 2, 3, 4, 5)], '#6a5038')
        SP.poly([(-3.2, 0, 0.5), (-2.4, -0.8, 0.0), (-2.4, -0.8, 0.45), (2.4, -0.7, 0.4), (2.4, -0.7, 0.0), (3.4, 0, 0.6)], [(0, 1, 2), (1, 4, 3, 2), (4, 5, 3)], '#5a4430')
        SP.poly([(-3.2, 0, 0.5), (-2.4, 0.8, 0.0), (-2.4, 0.8, 0.45), (2.4, 0.7, 0.4), (2.4, 0.7, 0.0), (3.4, 0, 0.6)], [(2, 1, 0), (2, 3, 4, 1), (3, 5, 4)], '#5a4430')
        SP.box(-0.8, -0.75, 0.3, 1.2, 0.75, 1.3, '#8a7050')
        SP.gable(-0.8, -0.75, 1.2, 0.75, 1.3, 0.35, '#7a6040', over=0.15)
        SP.cyl((-3.0, 0.1, 0.6), (-5.2, 0.6, -0.3), 0.04, 0.04, '#5a4430', n=4)
        samp = SP.build('cs_sampan', normals=True)
        sp0 = A + view * 30 + right * 9
        for f in KF:
            t = TQ[f]
            samp.location = (sp0.x - 0.7 * t, sp0.y + 0.1 * t, 0.04 * math.sin(t * 2.1))
            samp.rotation_euler = (math.radians(1.5 * math.sin(t * 1.9)), 0, math.radians(172))
            samp.keyframe_insert('location', frame=f)
            samp.keyframe_insert('rotation_euler', frame=f)
        _const(samp)
        L['flyer']('gullnear', tuple(A + view * 14 - right * 8 + Vector((0, 0, 3))), tuple(A + view * 18 + right * 12 + Vector((0, 0, 5))), 0.3, 5.5,
                   col='#f0ede6', span=0.9, flap=0.7, rate=2.2)
        LOOK = ((0.72, 0.42, -0.55), 3.4, (1.0, 0.93, 0.8), 2.0, '#7fa3a8', '#ece0c4', (120.0, 1800.0, 0.32), '#e4dccb', '#9fb6bc', 0.75)
    else:
        A = Vector((0.6, HY - 4.65, 1.3))
        a0 = Vector((3.8, HY, 2.5))
        a1 = Vector((PORTX - 0.2, HY, PORTZ0 + 0.35))
        SHOTS['cs2'] = [(0.0, tuple(A), tuple(a0), 50.0), (1.0, tuple(A + Vector((0.05, 0, 0.04))), tuple(a0 + Vector((0.2, 0, 0.12))), 50.0),
                        (4.0, tuple(A + Vector((0.4, 0.1, 0.8))), tuple(a1), 50.0), (BT['len'], tuple(A + Vector((0.5, 0.12, 0.88))), tuple(a1 + Vector((0.05, 0, 0.05))), 50.0)]
        FOCUS['cs2'] = [(0.0, Vector((4.8, HY - 0.4, 3.6))), (1.0, Vector((4.8, HY - 0.4, 3.6))), (4.0, a1)]
        FSTOP['cs2'] = 2.8
        # the foreground basket swings up past the lens, lower left to lower right, early in the shot
        for f in range(NK):
            t = f / FPS
            u = min(1.0, max(0.0, (t - 0.55) / 1.3))
            view = (a0 - A).normalized()
            right = Vector((view.y, -view.x, 0)).normalized()
            upv = right.cross(view)
            fbo.location = A + view * 1.45 + right * (-0.95 + 1.9 * u) + upv * (-0.62 + 0.2 * math.sin(math.pi * u))
            fbo.rotation_euler = (0.3 * math.sin(4 * u), 0.2, 0.5 * u)
            fbo.hide_render = not (0.0 < u < 1.0)
            fbo.keyframe_insert('location', frame=f)
            fbo.keyframe_insert('rotation_euler', frame=f)
            fbo.keyframe_insert('hide_render', frame=f)
        _const(fbo)
        LOOK = ((0.78, 0.36, -0.5), 3.6, (1.0, 0.92, 0.78), 1.6, '#7fa3a8', '#ece0c4', (60.0, 1500.0, 0.25), '#e4dccb', '#a4b8bc', 0.7)

# =====================================================================================================================
elif SET == 'sh':
    IRON, IRON2, IRON_DK, IRON_LT = '#384854', '#42525e', '#262e36', '#5a6a76'
    RUST, RIVET = '#5a4436', '#6a7478'
    FLOOR_A, FLOOR_B, FLOOR_D = '#3a3e40', '#2f3335', '#4a4e50'
    COAL = ['#1c1c20', '#26262b', '#141417']
    EMIT = 0.07
    # the ember field (the map match): a full-frame warm glow on dark paper with ember points, one bright ember where the
    # map's U.S. west coast will sit (frame x 0.80, y 0.42 from the top; the sheet is 1.6x the frame, so the image has it at 0.6875, 0.45). Drawn once to ep3/blender/assets/ch45_ember_field.png
    EPNG = os.path.join(HERE, 'assets', 'ch45_ember_field.png')
    if not os.path.exists(EPNG) or os.environ.get('REDRAW'):
        import numpy as np
        W_, H_ = 3072, 1728
        K_ = 1.6
        yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
        u, v = xx / W_, yy / H_
        rad = np.sqrt(((u - 0.5 - 0.02 / K_) * 1.5 * K_) ** 2 + ((v - 0.5) * 1.1 * K_) ** 2)
        g = np.clip(1.0 - rad / 0.95, 0, 1) ** 1.3
        c0, c1, c2 = np.array([0.16, 0.07, 0.04]), np.array([0.55, 0.20, 0.06]), np.array([0.96, 0.52, 0.17])
        img = c0 + (c1 - c0) * np.clip(g * 1.6, 0, 1)[..., None] + (c2 - c1) * np.clip(g * 1.6 - 0.8, 0, 1)[..., None] * 0.9
        rng = np.random.default_rng(12)
        img *= (1 + 0.05 * (rng.random((H_, W_)) - 0.5))[..., None]
        for k in range(14):                                      # soft darker paper fibres / cloud in the glow
            cx_, cy_, rr_ = rng.random() * W_, rng.random() * H_, (80 + rng.random() * 260) * K_ * 0.6
            img *= (1 - 0.14 * np.exp(-(((xx - cx_) ** 2 + (yy - cy_) ** 2) / (rr_ ** 2))))[..., None]
        pts = [(0.5 + 0.3 / K_, 0.5 - 0.08 / K_, 9.0 * 0.96, 1.0)] + [(rng.random(), rng.random(), (1.5 + rng.random() * 3.5) * 0.96, 0.35 + rng.random() * 0.55) for _ in range(190)]
        for px_, py_, s_, a_ in pts:
            d2 = (xx - px_ * W_) ** 2 + (yy - py_ * H_) ** 2
            core = np.exp(-d2 / (2 * s_ ** 2))
            halo = np.exp(-d2 / (2 * (s_ * 4) ** 2)) * 0.35
            k_ = (core + halo) * a_
            img += k_[..., None] * np.array([1.0, 0.72, 0.36])
        img = np.clip(img, 0, 1)
        im = bpy.data.images.new('ember_field', W_, H_, alpha=True)
        rgba = np.concatenate([img[::-1], np.ones((H_, W_, 1), np.float32)], axis=2)
        im.pixels.foreach_set(rgba.astype(np.float32).ravel())
        im.filepath_raw = EPNG
        im.file_format = 'PNG'
        im.save()
        bpy.data.images.remove(im)
    # ---- the room: chequered floor plates, side bulkheads with stiffeners, the deckhead with beams and pipes
    RM = MB()
    for i in range(-10, 12):
        for j in range(-12, 2):
            x0, y0 = i * 0.6, j * 0.6
            RM.poly([(x0, y0, 0), (x0 + 0.59, y0, 0), (x0 + 0.59, y0 + 0.59, 0), (x0, y0 + 0.59, 0)], [(0, 1, 2, 3)], FLOOR_A if (i + j) % 2 else FLOOR_B)
            for a in range(3):
                for b in range(3):
                    cx_, cy_ = x0 + 0.1 + a * 0.2, y0 + 0.1 + b * 0.2
                    RM.poly([(cx_ - 0.05, cy_, 0.005), (cx_, cy_ - 0.02, 0.005), (cx_ + 0.05, cy_, 0.005), (cx_, cy_ + 0.02, 0.005)], [(0, 1, 2, 3)],
                            FLOOR_D if (a + b) % 2 else FLOOR_A)
    RM.box(-6.0, -7.2, 4.5, 7.2, 1.2, 4.7, IRON_DK)                          # the deckhead
    for y in (-6.0, -4.2, -2.4, -0.6):
        RM.box(-6.0, y - 0.1, 4.2, 7.2, y + 0.1, 4.5, IRON)
    for x, z, r in ((-2.0, 4.05, 0.12), (-1.6, 3.95, 0.08), (2.2, 4.1, 0.15)):
        RM.cyl((x, -7.0, z), (x, 1.0, z), r, r, IRON2, n=8)
    RM.box(-3.4, -7.2, 0, -3.25, 1.2, 4.5, IRON)                             # port bulkhead, stiffeners
    for y in (-6.0, -4.8, -3.6, -2.4, -1.2):
        RM.box(-3.25, y - 0.06, 0, -3.05, y + 0.06, 4.5, IRON2)
    RM.box(6.5, -7.2, 0, 6.65, 1.2, 4.5, IRON)
    RM.box(-3.4, 2.05, 0, 6.6, 2.2, 4.5, '#1e2224')                         # the darkness behind the boilers
    RM.build('sh_room')
    # the bunker door in the port bulkhead: an open sliding plate, coal spilling out to the floor
    BK = MB()
    BK.box(-3.26, -3.3, 0.3, -3.2, -2.3, 1.5, '#0e0e10')
    BK.box(-3.24, -3.42, 0.2, -3.18, -3.3, 1.65, IRON_LT)
    BK.box(-3.24, -2.3, 0.2, -3.18, -2.18, 1.65, IRON_LT)
    BK.box(-3.24, -3.42, 1.5, -3.18, -2.18, 1.65, IRON_LT)
    BK.box(-3.18, -2.1, 0.2, -3.12, -1.0, 1.5, IRON2)
    BK.build('sh_bunker', normals=True)
    CL = Lumps()
    coal_heap(CL, -2.6, -2.8, 0.0, 0.9, 0.8, 0.75, 120, seed=3, chunk=0.12)
    coal_heap(CL, -1.6, -0.6, 0.0, 0.9, 0.5, 0.35, 90, seed=4, chunk=0.1)
    coal_heap(CL, 1.4, -2.3, 0.0, 1.0, 0.8, 0.55, 110, seed=5, chunk=0.12)          # the near heap, soft foreground at right
    coal_heap(CL, -0.7, -1.5, 0.0, 0.55, 0.45, 0.22, 50, seed=6, chunk=0.09)         # the stoker's shovelling heap
    CL.build('sh_coal', COAL[0])
    # ---- the boiler front: a riveted disc in the plane y 0, holes for the open doors (tessellated with holes)
    BC = Vector((0.0, 0.0, 2.2))
    BR = 2.25
    DOORS = [(-1.25, True), (0.0, True), (1.25, False)]
    DW, DH, DZ0 = 0.66, 0.82, 0.62

    def door_outline(cx, n=14):
        pts = [(cx - DW / 2, DZ0), (cx + DW / 2, DZ0)]
        for k in range(n + 1):
            a = math.pi * k / n
            pts.append((cx + DW / 2 * math.cos(a), DZ0 + DH - DW / 2 + DW / 2 * math.sin(a)))
        return pts[:1] + pts[1:]

    outer = [(BC.x + BR * math.cos(2 * math.pi * k / 40), BC.z + BR * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    outer = [(x, max(0.02, z)) for x, z in outer]
    loops = [outer] + [door_outline(cx)[::-1] for cx, op in DOORS if op]
    flat = [Vector((x, z, 0)) for lp in loops for x, z in lp]
    tris = tessellate_polygon([[Vector((x, z, 0)) for x, z in lp] for lp in loops])
    BF = MB()
    BF.poly([(v.x, -0.0, v.y) for v in flat], [tuple(t) for t in tris], IRON2)
    # the face's plating: lighter and darker plates (overlaid quads), seams, rows of rivets, the rim
    r_ = random.Random(7)
    for k in range(9):
        a0 = 2 * math.pi * k / 9
        a1 = a0 + 2 * math.pi / 9
        ps = [(BC.x + 1.55 * math.cos(a0), BC.z + 1.55 * math.sin(a0)), (BC.x + BR * 0.98 * math.cos(a0), BC.z + BR * 0.98 * math.sin(a0)),
              (BC.x + BR * 0.98 * math.cos(a1), BC.z + BR * 0.98 * math.sin(a1)), (BC.x + 1.55 * math.cos(a1), BC.z + 1.55 * math.sin(a1))]
        if min(p[1] for p in ps) > 1.55:
            BF.poly([(x, -0.006, max(0.03, z)) for x, z in ps], [(3, 2, 1, 0)], r_.choice((IRON, IRON2, '#404a4e', '#4c5458')))
    for k in range(72):
        a = 2 * math.pi * k / 72
        for rad in (BR - 0.09, 1.55):
            x, z = BC.x + rad * math.cos(a), BC.z + rad * math.sin(a)
            if z > 0.1 and not (rad < 2 and z < 1.7):
                BF.cyl((x, -0.0, z), (x, -0.035, z), 0.025, 0.02, RIVET, n=5)
    BF.cyl((BC.x, 0.02, BC.z), (BC.x, -0.05, BC.z), BR + 0.04, BR + 0.04, IRON_DK, n=40, caps=False)
    for zz in (1.72, 2.85):                                                       # horizontal seams with rivets
        hw_ = math.sqrt(max(0.0, BR ** 2 - (zz - BC.z) ** 2)) - 0.1
        BF.box(-hw_, -0.02, zz - 0.02, hw_, -0.0, zz + 0.02, IRON_DK)
        for x in [-hw_ + 0.05 + i * 0.12 for i in range(int(2 * hw_ / 0.12))]:
            BF.cyl((x, 0, zz + 0.06), (x, -0.03, zz + 0.06), 0.02, 0.016, RIVET, n=5)
    # door frames, door leaves (open: swung toward the camera's left; shut: with vents and latch), ash-pit doors
    for cx, op in DOORS:
        ol = door_outline(cx)
        for a, b in zip(ol, ol[1:] + ol[:1]):
            pa, pb = Vector((a[0], -0.04, a[1])), Vector((b[0], -0.04, b[1]))
            d = pb - pa
            if d.length < 1e-4:
                continue
            nrm = Vector((-d.z, 0, d.x)).normalized() * 0.07
            BF.poly([pa, pb, pb + nrm, pa + nrm, pa + Vector((0, -0.05, 0)), pb + Vector((0, -0.05, 0)), pb + nrm + Vector((0, -0.05, 0)), pa + nrm + Vector((0, -0.05, 0))],
                    [(4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)], IRON_DK)
        leaf = [(x, z) for x, z in ol]
        if op:
            hx = cx - DW / 2 - 0.05
            ang = math.radians(118 if cx == 0 else 100)
            vs = [(hx + (x - hx) * math.cos(ang), -(x - hx) * math.sin(ang) - 0.06, z) for x, z in leaf]
            vs2 = [(v[0] + 0.05 * math.sin(ang) * 0 , v[1] - 0.05, v[2]) for v in vs]
            BF.poly(vs + vs2, [tuple(range(len(vs))), tuple(range(len(vs), 2 * len(vs)))[::-1]] +
                    [(i, (i + 1) % len(vs), len(vs) + (i + 1) % len(vs), len(vs) + i) for i in range(len(vs))], IRON_DK)
        else:
            vs = [(x, -0.08, z) for x, z in leaf]
            BF.poly(vs, [tuple(range(len(vs)))[::-1]], IRON)
            for k in range(4):
                xx = cx - 0.2 + k * 0.13
                BF.box(xx - 0.025, -0.1, DZ0 + 0.2, xx + 0.025, -0.08, DZ0 + 0.6, '#c45a24' if k % 2 else '#8a3a1a')
            BF.box(cx + 0.15, -0.14, DZ0 + 0.4, cx + 0.42, -0.08, DZ0 + 0.46, IRON_LT)
        BF.box(cx - 0.3, -0.06, 0.08, cx + 0.3, -0.03, 0.46, IRON_DK)            # ash pit door
        BF.box(cx - 0.26, -0.07, 0.12, cx + 0.26, -0.06, 0.42, IRON)
        BF.box(cx - 0.05, -0.1, 0.24, cx + 0.05, -0.06, 0.3, IRON_LT)
    # gauge glasses, the pressure gauge, try cocks, pipes up the face, a slice bar and shovel leaning on it
    for gx in (-0.55, 0.45):
        BF.box(gx - 0.06, -0.08, 2.6, gx + 0.06, -0.03, 3.45, '#2a2e30')
        BF.box(gx - 0.03, -0.09, 2.68, gx + 0.03, -0.08, 3.37, '#9fb4b8')
        BF.box(gx - 0.03, -0.095, 2.68, gx + 0.03, -0.09, 2.98, '#c87a3a')
        BF.cyl((gx, -0.05, 3.45), (gx, -0.05, 4.4), 0.03, 0.03, IRON_LT, n=6)
    BF.cyl((1.15, -0.02, 3.25), (1.15, -0.12, 3.25), 0.26, 0.26, '#8a7a5a', n=16)
    BF.cyl((1.15, -0.12, 3.25), (1.15, -0.13, 3.25), 0.22, 0.22, '#e6dcc0', n=16)
    BF.obox((1.15 + 0.06, -0.135, 3.25 + 0.08), (0.11, 0.005, 0.012), 0.0, '#2a2420', ry=-35)
    BF.cyl((1.15, -0.06, 3.0), (1.15, -0.06, 2.75), 0.03, 0.03, IRON_LT, n=6)
    for k in range(3):
        BF.cyl((-1.0 + k * 0.12, -0.04, 2.35), (-1.0 + k * 0.12, -0.16, 2.35), 0.025, 0.025, '#8a7a5a', n=6)
    BF.cyl((-2.1, -0.15, 0.0), (-1.95, -0.25, 2.1), 0.03, 0.03, '#5a5450', n=5)
    BF.cyl((2.05, -0.2, 0.0), (1.85, -0.12, 1.7), 0.025, 0.025, '#6a5a44', n=5)
    BF.obox((2.07, -0.22, 0.12), (0.12, 0.02, 0.15), 0.0, '#4a4a4a', rx=10)
    BF.build('sh_boiler', normals=True)
    # the second boiler at right (partly in frame), its doors shut and glowing at the seams
    B2 = MB()
    B2.cyl((5.3, 0.0, 2.2), (5.3, 0.05, 2.2), 2.25, 2.25, IRON, n=40)
    for cx in (4.7, 5.9):
        B2.box(cx - 0.3, -0.06, 0.62, cx + 0.3, 0.0, 1.38, IRON_DK)
        for k in range(3):
            B2.box(cx - 0.15 + k * 0.12, -0.075, 0.82, cx - 0.12 + k * 0.12, -0.06, 1.15, '#d0662a')
    B2.cyl((5.3, -0.02, 2.2), (5.3, -0.04, 2.2), 2.28, 2.28, IRON_DK, n=40, caps=False)
    B2.build('sh_boiler2', normals=True)
    # the ventilator trunk from the deckhead (bell mouth), and the lamp on the bulkhead
    VT = MB()
    VT.box(1.35, -2.6, 3.0, 2.05, -1.9, 4.5, IRON2)
    VT.cyl((1.7, -2.25, 3.0), (1.7, -2.25, 2.6), 0.42, 0.62, IRON_LT, n=12, caps=False)
    VT.build('sh_vent', normals=True)
    LP = MB()
    LP.box(-3.05, -1.85, 2.4, -2.95, -1.55, 2.5, IRON_DK)
    LP.cyl((-2.85, -1.7, 2.1), (-2.85, -1.7, 2.45), 0.09, 0.09, '#2a2e30', n=8)
    lamp = LP.build('sh_lamp', normals=True)
    gl = MB()
    gl.cyl((-2.85, -1.7, 2.14), (-2.85, -1.7, 2.4), 0.07, 0.07, emat('lampglass', '#e8eef0', 2.5), n=8)
    gl.build('sh_lampglass')
    # ---- the fire: the chambers behind the open doors (dull glowing walls), coal beds, poster flames, the ember sheet
    WALLM = emat('firewall', '#6a2610', 0.9)
    BEDM = [emat('bed0', '#f0a040', 1.6), emat('bed1', '#d0602a', 1.4), emat('bed2', '#3a1a10', 1.0)]
    FL = [emat('fl_cream', '#fbe8b0', 2.2), emat('fl_mustard', '#f2b84a', 1.9), emat('fl_orange', '#e07a2e', 1.7)]
    for cx, op in DOORS:
        if not op:
            continue
        hw_ = 1.15 if cx == 0 else 0.5
        FB = MB()
        FB.poly([(cx - hw_, 0.15, 0.35), (cx + hw_, 0.15, 0.35), (cx + hw_, 1.85, 0.35), (cx - hw_, 1.85, 0.35)], [(0, 1, 2, 3)], WALLM)
        FB.poly([(cx - hw_, 0.15, 1.8), (cx + hw_, 0.15, 1.8), (cx + hw_, 1.85, 1.8), (cx - hw_, 1.85, 1.8)], [(3, 2, 1, 0)], WALLM)
        FB.poly([(cx - hw_, 0.15, 0.35), (cx - hw_, 1.85, 0.35), (cx - hw_, 1.85, 1.8), (cx - hw_, 0.15, 1.8)], [(0, 1, 2, 3)], WALLM)
        FB.poly([(cx + hw_, 0.15, 0.35), (cx + hw_, 1.85, 0.35), (cx + hw_, 1.85, 1.8), (cx + hw_, 0.15, 1.8)], [(3, 2, 1, 0)], WALLM)
        FB.poly([(cx - hw_, 1.85, 0.35), (cx + hw_, 1.85, 0.35), (cx + hw_, 1.85, 1.8), (cx - hw_, 1.85, 1.8)], [(0, 1, 2, 3)], WALLM)
        ol = door_outline(cx)                                                 # the short throat from the door to the chamber
        for a, b in zip(ol, ol[1:] + ol[:1]):
            FB.poly([(a[0], 0.0, a[1]), (b[0], 0.0, b[1]), (b[0], 0.16, b[1]), (a[0], 0.16, a[1])], [(0, 1, 2, 3)], WALLM)
        FB.build(f'sh_chamber{cx}')
        bl = Lumps()
        coal_heap(bl, cx, 0.95, 0.35, hw_ * 0.95, 0.8, 0.3, 160 if cx == 0 else 60, seed=int(20 + cx * 3), chunk=0.1)
        bed = bl.build(f'sh_bed{cx}', BEDM[0])
        bed.data.materials.append(BEDM[1])
        bed.data.materials.append(BEDM[2])
        for p in bed.data.polygons:
            p.material_index = (0, 1, 1, 2)[(p.index // 20 + int(p.center.z * 37)) % 4]
    # the ember sheet: the final frame (a 16:9 plane on the end camera's axis)
    SHEET_Y = 1.78
    im = bpy.data.images.load(EPNG, check_existing=True)
    sm = bpy.data.materials.new('ember_sheet')
    sm.use_nodes = True
    nt = sm.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = im
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(tx.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 1.0
    nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs[0])
    SH_END = Vector((0.0, 0.62, 1.04))
    sw = 2 * (SHEET_Y - SH_END.y) * (18 / 35.0) * 1.6
    shh = sw * 9 / 16
    sheet = mesh_from('ember_sheet', [(-sw / 2, SHEET_Y, SH_END.z - shh / 2), (sw / 2, SHEET_Y, SH_END.z - shh / 2), (sw / 2, SHEET_Y, SH_END.z + shh / 2),
                                      (-sw / 2, SHEET_Y, SH_END.z + shh / 2)], [(0, 1, 2, 3)], '#000000')
    sheet.data.materials.clear()
    sheet.data.materials.append(sm)
    uvl = sheet.data.uv_layers.new()
    for li, uvv in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))):
        uvl.data[li].uv = uvv
    # poster flames: flat tongues in three layers, flickering on twos (three drawings per clump), flattening at the end
    FLAMES = []
    fr = random.Random(5)
    flat0, flat1 = BT['flat']
    for cx, op in DOORS:
        if not op:
            continue
        nclump = 7 if cx == 0 else 3
        for c in range(nclump):
            base = Vector((cx + fr.uniform(-0.55, 0.55) * (1 if cx == 0 else 0.6), fr.uniform(0.55, 1.5), 0.5))
            piv = empty(f'flp{cx}_{c}', base)
            vars_ = []
            for v_ in range(3):
                fm = MB()
                for layer, (m_, sc_) in enumerate(((FL[2], 1.0), (FL[1], 0.72), (FL[0], 0.45))):
                    w = fr.uniform(0.2, 0.34) * sc_
                    h = fr.uniform(0.55, 0.95) * sc_
                    tips = fr.randint(2, 3)
                    vs = [(-w, -0.01 * layer, 0)]
                    for t_ in range(tips):
                        xa = -w + (t_ + 0.5) * 2 * w / tips
                        vs.append((xa + fr.uniform(-0.05, 0.05), -0.01 * layer, h * fr.uniform(0.6, 1.0)))
                        vs.append((-w + (t_ + 1) * 2 * w / tips, -0.01 * layer, h * fr.uniform(0.15, 0.4) if t_ < tips - 1 else 0))
                    fm.poly(vs, [tuple(range(len(vs)))], m_)
                ob = fm.build(f'flame{cx}_{c}_{v_}', parent=piv)
                for m in ob.data.materials:
                    m.use_backface_culling = False
                vars_.append(ob)
            for f in KF:
                k = (f // 2 + c) % 3
                t = f / FPS
                for i, ob in enumerate(vars_):
                    ob.hide_render = i != k
                    ob.keyframe_insert('hide_render', frame=f)
                    if f + 1 < NK:
                        ob.keyframe_insert('hide_render', frame=f + 1)
                fl = 1.0 - smoother((t - flat0) / (flat1 - flat0))
                piv.scale = (1.0 + 0.6 * (1 - fl), 1.0, max(0.001, fl))
                piv.keyframe_insert('scale', frame=f)
            _const(piv)
            for ob in vars_:
                _const(ob)
            FLAMES.append(piv)
    # light: the open doors' hard orange key (area lights in the throats), a warm bounce off the floor, the cool lamp,
    # the ventilator's cool shaft (spot + a faint beam), the boiler-2 seams
    def light(name, kind, loc, energy, col, size=0.3, rot=None, spot=None):
        lt = bpy.data.lights.new(name, kind)
        lt.energy, lt.color = energy, col
        if kind == 'AREA':
            lt.size = size
        elif kind in ('POINT', 'SPOT'):
            lt.shadow_soft_size = size
        if spot:
            lt.spot_size, lt.spot_blend = math.radians(spot), 0.5
        ob = bpy.data.objects.new(name, lt)
        sc.collection.objects.link(ob)
        ob.location = loc
        if rot:
            ob.rotation_euler = rot
        return ob
    KEY = light('door_key', 'AREA', (0.0, 0.25, 1.0), 300.0, (1.0, 0.55, 0.22), size=0.55, rot=(math.radians(-90), 0, 0))
    KEY2 = light('door_key2', 'AREA', (-1.25, 0.25, 1.0), 220.0, (1.0, 0.55, 0.22), size=0.45, rot=(math.radians(-90), 0, 0))
    light('bounce', 'POINT', (-0.3, -1.4, 0.25), 18.0, (1.0, 0.6, 0.3), size=1.0)
    SPILL = light('spill', 'POINT', (0.0, -0.45, 1.0), 45.0, (1.0, 0.52, 0.2), size=0.35)
    SPILL2 = light('spill2', 'POINT', (-1.25, -0.4, 1.0), 25.0, (1.0, 0.52, 0.2), size=0.3)
    L['flicker'](SPILL, 45.0, amp=0.1, seed=6)
    light('lamp', 'POINT', (-2.85, -1.75, 2.27), 22.0, (0.75, 0.88, 1.0), size=0.1)
    light('vent', 'SPOT', (1.7, -2.25, 4.4), 260.0, (0.78, 0.9, 1.0), size=0.3, rot=(0, 0, 0), spot=30)
    light('seam2', 'POINT', (5.3, -0.4, 1.0), 10.0, (1.0, 0.5, 0.2), size=0.4)
    L['flicker'](KEY, 300.0, amp=0.1, seed=3)
    L['flicker'](KEY2, 220.0, amp=0.12, seed=4)
    bm_ = emat('beam', '#c8dce4', 1.0, alpha=0.05)
    beam = MB()
    beam.cyl((1.7, -2.25, 2.6), (1.55, -1.95, 0.0), 0.5, 1.15, bm_, n=14, caps=False)
    beam.build('sh_beam')
    dmat = emat('dustlit', '#b8c8cc', 0.9, alpha=0.6)
    specks('mote', ((1.0, 2.4), (-2.9, -1.6), (0.3, 2.6)), 80, dmat, size=0.012, drift=(0.02, 0.01, -0.03))
    dmat2 = emat('dustwarm', '#e0a060', 1.2, alpha=0.7)
    specks('wmote', ((-1.4, 0.8), (-1.6, -0.2), (0.4, 1.8)), 70, dmat2, size=0.01, drift=(0.01, -0.02, 0.05), seed=4)
    em_ = emat('spark', '#ffc860', 3.0)
    L['embers']('spark', ((-0.25, 0.25), (-0.1, 0.05), (1.0, 1.3)), 10, em_, rise=(0.6, 1.4), life=(0.6, 1.2), drift=(0.1, -0.25), size=0.02)
    # ---- the stoker (stoker98 pb: the shovel cycle from behind): pb1 dig, pb2 loaded, pb3 the throw
    STK = Vector((-0.66, -0.98))
    s0, s1, s2 = BT['swing']
    stander('stoker', 'stoker98', STK.x, STK.y, face_to(STK.x, STK.y, 0.0, 0.0))
    life('stoker', roll=False, cell='pb3', flip=False, breath=(0.008, 1.6, 0.0),
         beats=[(F_(s0), F_(s1), {'cell': 'pb1'}), (F_(s1), F_(s2), {'cell': 'pb2'}), (F_(s2), F_(s2 + 0.7), {'cell': 'pb3'}),
                (F_(s2 + 0.7), NK + 1, {'cell': 'pb1'})])
    # the thrown coal: chunks leave the scoop on the throw and fly into the middle door; a few bounce off the sill.
    # The opening: coal falling from the bunker chute at top left onto the heap (the spill carried over the cut)
    tr_ = random.Random(31)
    for k in range(26):
        ob = ico(f'throw{k}', (0, 0, 0), tr_.uniform(0.03, 0.06), COAL[k % 3], sub=0, sq=(1, 0.8, 0.7), seed=k)
        t0 = s2 + tr_.uniform(-0.02, 0.08)
        p0 = Vector((-0.28 + tr_.uniform(-0.08, 0.08), -0.62 + tr_.uniform(-0.06, 0.06), 0.98 + tr_.uniform(-0.05, 0.05)))
        p1 = Vector((tr_.uniform(-0.25, 0.25), tr_.uniform(0.35, 1.2), tr_.uniform(0.55, 0.8)))
        dur = tr_.uniform(0.28, 0.42)
        spin = Vector((tr_.uniform(-12, 12), tr_.uniform(-12, 12), tr_.uniform(-12, 12)))
        for f in range(NK):
            t = (f / FPS - t0) / dur
            if t < 0:
                ob.location, ob.scale = p0, (0.001,) * 3
            elif t > 1.0:
                ob.location, ob.scale = p1, (0.001,) * 3
            else:
                ob.location = p0.lerp(p1, t) + Vector((0, 0, 0.35 * math.sin(math.pi * t)))
                ob.scale = (1, 1, 1)
                ob.rotation_euler = tuple(spin * t * dur)
            for p in ('location', 'scale', 'rotation_euler'):
                ob.keyframe_insert(p, frame=f)
    for k in range(14):
        ob = ico(f'chute{k}', (0, 0, 0), tr_.uniform(0.04, 0.08), COAL[k % 3], sub=0, sq=(1, 0.8, 0.7), seed=100 + k)
        t0 = tr_.uniform(0.0, 0.5)
        p0 = Vector((-3.1, -2.8 + tr_.uniform(-0.3, 0.3), 1.3 + tr_.uniform(0, 0.15)))
        v0 = Vector((tr_.uniform(0.6, 1.4), tr_.uniform(-0.2, 0.2), 0.3))
        for f in range(NK):
            t = f / FPS - t0
            p = p0 + v0 * max(0, t) + Vector((0, 0, -4.9 * max(0, t) ** 2))
            ob.location = Vector((p.x, p.y, max(0.55, p.z)))
            ob.keyframe_insert('location', frame=f)
    # ---- the camera: 35 mm, low and close behind the stoker; still, then the push accelerates past his right shoulder
    # into the middle door; inside it slows onto the ember sheet as the flames flatten (GLOW frame = BT['glow'])
    p0_, p1_ = BT['push']
    PATH = [Vector((-1.5, -3.45, 1.08)), Vector((-0.42, -1.55, 0.9)), Vector((-0.06, -0.55, 0.97)), Vector((0.0, 0.1, 1.03)), SH_END]
    seg = [(a - b).length for a, b in zip(PATH[1:], PATH[:-1])]
    tot = sum(seg)

    def path_at(s):
        s *= tot
        for (a, b), l_ in zip(zip(PATH[:-1], PATH[1:]), seg):
            if s <= l_:
                return a.lerp(b, s / l_)
            s -= l_
        return PATH[-1].copy()

    def prog(t):
        if t < p0_:
            return 0.012 * smoother(t / max(p0_, 0.01))
        if t < p1_:
            u = (t - p0_) / (p1_ - p0_)
            return 0.012 + (0.9 - 0.012) * (u ** 2.1 if u < 0.85 else 0.85 ** 2.1 + (u - 0.85) * (1 - 0.85 ** 2.1) / 0.15)
        u = min(1.0, (t - p1_) / (BT['glow'] - p1_))
        return 0.9 + 0.1 * (1 - (1 - u) ** 2) + 0.004 * max(0.0, t - BT['glow'])
    # pre-smooth the path a little (Chaikin) so the turn at the stoker is a curve
    for _ in range(2):
        newp = [PATH[0]]
        for a, b in zip(PATH[:-1], PATH[1:]):
            newp += [a.lerp(b, 0.25), a.lerp(b, 0.75)]
        newp.append(PATH[-1])
        PATH = newp
    seg = [(a - b).length for a, b in zip(PATH[1:], PATH[:-1])]
    tot = sum(seg)
    CUSTOM['sh1'] = []
    for f in range(NK):
        t = f / FPS
        pos = path_at(prog(t))
        u = smoother((t - (p1_ - 0.9)) / 1.1)
        aim = Vector((0.02, 0.4, 1.0)).lerp(Vector((SH_END.x, SHEET_Y, SH_END.z)), u)
        if t < p0_:
            aim = aim + Vector((-0.05, 0, 0.02 * math.sin(t)))
        CUSTOM['sh1'].append((pos, aim, 35.0))
    FOCUS['sh1'] = [(0.0, Vector((STK.x, STK.y, 1.3))), (s2 + 0.2, Vector((STK.x, STK.y, 1.3))), (p1_ - 0.5, Vector((0.0, 1.1, 0.8))),
                    (p1_ + 0.3, Vector((0.0, SHEET_Y, 1.0)))]
    FSTOP['sh1'] = 2.0
    LOOK = ((0.3, 0.6, -0.7), 0.0, (1.0, 1.0, 1.0), 2.0, '#16191b', '#22272a', (3.5, 16.0, 0.3), '#1e2226', '#4a5a6c', 0.16)

# =====================================================================================================================
else:
    SEA, SEA2, SEA_LT, SEA_DK = '#6a9696', '#62908f', '#86aaa6', '#58847f'
    # ---- the anchorage: water, its chop, bands of tone; the far shore of Cavite and the hills; clouds and a squall
    SB = MB()
    SB.poly([(-30000, -30000, 0), (30000, -30000, 0), (30000, 30000, 0), (-30000, 30000, 0)], [(0, 1, 2, 3)], SEA)
    for k in range(50):
        y0 = -2600 + k * rr.uniform(20, 80)
        w = rr.uniform(6, 30)
        SB.poly([(-30000, y0, 0.02), (30000, y0, 0.02), (30000, y0 + w, 0.02), (-30000, y0 + w, 0.02)], [(0, 1, 2, 3)], SEA2 if k % 3 else SEA_LT)
    SB.build('mb_sea')
    CH = MB()
    CHC = Vector((0, -40)) if CAMN == 'mb1' else Vector((130, -400))
    for k in range(2400):
        a = rr.uniform(-2.6, -0.5)
        d = 6 + rr.random() ** 1.8 * 900
        x, y = CHC.x + math.cos(a) * d * 1.4, CHC.y + math.sin(a) * d
        L_ = rr.uniform(1.0, 3.2) * (1 + d / 25)
        h_ = L_ * rr.uniform(0.06, 0.13)
        CH.poly([(x, y, 0.04), (x + L_, y + h_ * 0.3, 0.04), (x + L_ * 0.45, y + h_, 0.04)], [(0, 1, 2)], rr.choice((SEA_LT, SEA_LT, '#93b4ae', SEA_DK, SEA2)))
    chop = CH.build('mb_chop')
    for f in KF:
        chop.location = (0.4 * TQ[f], 0.15 * math.sin(TQ[f] * 0.7), 0)
        chop.keyframe_insert('location', frame=f)
    _const(chop)
    LAND = MB()

    def cav_h(x, y):
        if y > -2560:
            return -3.0
        h = 3.0 + 1.2 * math.sin(x * 0.004) + max(0.0, (-y - 3000) / 600) * 6
        for cx_, cy_, ph_, r_x, r_y in ((-3500, -7000, 160, 2600, 1400), (1200, -8200, 230, 3000, 1500), (5200, -7000, 130, 2400, 1300),
                                        (-7000, -6000, 120, 2600, 1300), (8800, -8000, 190, 3000, 1500), (-1200, -9800, 300, 3500, 1600)):
            h = max(h, ph_ * max(0.0, 1 - ((x - cx_) / r_x) ** 2 - ((y - cy_) / r_y) ** 2) ** 0.9)
        return h

    def cav_c(cen, nrm, r_):
        if cen.z < 1.5:
            return r_.choice(('#c9b48a', '#bfa982'))
        if cen.z < 40:
            return r_.choice(('#7d8a52', '#87935a', '#6f7d48'))
        return r_.choice(('#6f8070', '#7a8a78', '#647566', '#84927e'))
    terrain(LAND, -14000, 14000, -12000, -2500, 70, 26, cav_h, cav_c, seed=9, jit=0.3)
    LAND.build('mb_land')
    PT_, PF_ = MB(), MB()
    for k in range(160):
        x = rr.uniform(-3000, 3500)
        y = -2585 - rr.uniform(0, 160)
        palm(PT_, PF_, x, y, rr.uniform(9, 14), 400 + k, L=4.5, n=9, z0=cav_h(x, y))
    PT_.build('mb_palm_trunks')
    PF_.build('mb_palm_fronds')
    FT = MB()                                                        # Cavite: the fort's low walls, the arsenal's sheds, a church
    FT.box(300, -2640, 0, 700, -2600, 9, '#b8a888')
    FT.box(300, -2700, 0, 340, -2600, 11, '#b0a080')
    FT.box(660, -2700, 0, 700, -2600, 11, '#b0a080')
    for k in range(12):
        x = 720 + k * 55 + rr.uniform(-10, 10)
        FT.box(x, -2680, 0, x + 40, -2640, rr.uniform(7, 12), rr.choice(('#d8ccb0', '#cdbf9e', '#e0d4bc')))
        FT.gable(x, -2680, x + 40, -2640, 9, 5, rr.choice(('#a8573f', '#8a4634')), over=1.0)
    FT.box(-200, -2720, 0, -150, -2660, 18, '#e0d4bc')
    FT.box(-185, -2700, 18, -165, -2680, 36, '#e0d4bc')
    FT.cyl((-175, -2690, 36), (-175, -2690, 44), 9, 1, '#8a4634', n=6)
    FT.build('mb_cavite', normals=True)
    smk = smoke_mat(alpha=0.35)
    cm = FXG['soft_mat']('cloud', '#f6efe0', '#b8b4ae', shadows=False)
    for k, (x, y, z, w, h) in enumerate(((-6000, -14000, 1800, 4200, 2600), (2500, -15000, 2000, 4800, 3000), (9500, -13000, 1700, 3800, 2400),
                                         (-13000, -12000, 1500, 3500, 2000), (-1000, -20000, 2200, 6000, 2400))):
        FXG['cloud'](f'cumulus{k}', (x, y, z), w, h, cm, seed=40 + k)
    FXG['bank']('cloudbank', (0, -22000, 1000), 50000, cm, seed=3, n=10, height=900)
    # the squall: a dark cloud base over the south-east and grey rain curtains under it
    sq = FXG['soft_mat']('squall', '#9aa0a4', '#6e7478', shadows=False)
    FXG['cloud']('squallcloud', (7000, -9000, 1500), 4200, 1300, sq, seed=55)
    rm = emat('rain', '#9aa2a8', 0.9, alpha=0.3)
    RN = MB()
    for k in range(9):
        x = 5200 + k * 420 + rr.uniform(-100, 100)
        y = -8600 - rr.uniform(0, 900)
        w = rr.uniform(500, 900)
        RN.poly([(x - w / 2, y, 0), (x + w / 2, y, 0), (x + w / 2 + 300, y, 1300), (x - w / 2 + 300, y, 1300)], [(0, 1, 2, 3)], rm)
    rn = RN.build('mb_rain')
    for m in rn.data.materials:
        m.use_backface_culling = False
    # ---- the ships. Ours (grey): Olympia at the origin; a second grey ship for MB2's camera; grey Baltimore and Raleigh
    # far off. German (white): Irene, Kaiserin Augusta (three funnels), Kaiser (the ironclad); Prinzess Wilhelm far.
    ships = {}
    if CAMN == 'mb1':
        ships['olympia'] = cruiser('olympia', SCHEMES['us_grey'], L=104, B=16, D=5.4, funnels=(0.41, 0.6), kind='olympia', loc=(0, 0, 0),
                                   yaw=180.0, train=100.0, hf=8.6, flag='us')
    ships['irene'] = cruiser('irene', SCHEMES['de_white'], L=104, B=14, D=5.0, funnels=(0.45, 0.57), kind='german', loc=(-120, -560, 0),
                             yaw=12.0, hf=9.2, flag='de', detail=2)
    ships['augusta'] = cruiser('augusta', SCHEMES['de_white'], L=123, B=15.6, D=5.4, funnels=(0.38, 0.5, 0.62), kind='german',
                               loc=(110, -980, 0), yaw=8.0, hf=10.0, flag='de', detail=2)
    ships['kaiser'] = cruiser('kaiser', SCHEMES['de_white'], L=89, B=19, D=6.0, funnels=(0.46, 0.55), kind='ironclad', loc=(250, -1150, 0),
                              yaw=16.0, hf=6.5, flag='de', detail=1)
    ships['wilhelm'] = cruiser('wilhelm', SCHEMES['de_white'], L=104, B=14, D=5.0, funnels=(0.45, 0.57), kind='german', loc=(-650, -2000, 0),
                               yaw=10.0, hf=9.2, flag='de', detail=1)
    ships['baltimore'] = cruiser('baltimore', SCHEMES['us_grey'], L=100, B=15, D=5.2, funnels=(0.45, 0.57), kind='olympia', loc=(-420, -1100, 0),
                                 yaw=6.0, hf=8.0, flag='us', detail=1)
    ships['raleigh'] = cruiser('raleigh', SCHEMES['us_grey'], L=91, B=13, D=5.0, funnels=(0.5,), kind='german', loc=(-1150, -1250, 0),
                               yaw=4.0, hf=8.0, flag='us', detail=1)
    bpy.context.view_layer.update()
    for k, (nm, (root, info)) in enumerate(ships.items()):
        if nm == 'olympia':
            continue
        fx_ = info['funnels'][-1]
        base = world_of(info, (fx_, 0, info['dh_top'] + info['hf'] + 0.5))
        pl = FXG['Plume'](f'smoke_{nm}', base, smk, n=8, r0=1.0, r1=6.5, rise=18.0, drift=(-40.0, 14.0, 2.0), life=10.0, seed=60 + k, sub=1)
        pl.key(KF, [30.0 + TQ[f] for f in KF])
    # white flecks: German sailors at the rails (tiny figures, no cards at this range); a few navy ones on our ships
    FK_ = MB()
    for nm, n_, col in (('augusta', 26, '#f2eee4'), ('irene', 14, '#f2eee4'), ('kaiser', 10, '#f2eee4'), ('baltimore', 8, '#2c3550')):
        root, info = ships[nm]
        r_ = random.Random(len(nm))
        for k in range(n_):
            u = r_.uniform(0.15, 0.85)
            x = info['X'](u)
            y = -info['hb'](u) * 0.85
            z = info['dz'](u)
            if r_.random() < 0.3:
                z, y = info['dh_top'], -0.3 * info['B'] * 0.9
            p = world_of(info, (x, y, z))
            FK_.box(p.x - 0.22, p.y - 0.18, p.z, p.x + 0.22, p.y + 0.18, p.z + 1.25, col)
            FK_.box(p.x - 0.13, p.y - 0.13, p.z + 1.25, p.x + 0.13, p.y + 0.13, p.z + 1.55, '#c99a74')
            FK_.box(p.x - 0.18, p.y - 0.18, p.z + 1.55, p.x + 0.18, p.y + 0.18, p.z + 1.64, col if nm != 'baltimore' else '#2c3550')
    FK_.build('mb_flecks')
    # the binocular glint on the Kaiserin Augusta's bridge (MB2): two winks after the rack
    root, info = ships['augusta']
    GL = world_of(info, (info['xb'] - 0.6, -1.9, info['dh_top'] + 3.0))
    glm = emat('glint', '#fff6dc', 6.0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.22, location=GL)
    glint = bpy.context.active_object
    glint.name = 'glint'
    glint.data.materials.append(glm)
    w0 = BT.get('watching', 2.0) + 0.6
    for f in range(NK):
        t = f / FPS
        on = (w0 < t < w0 + 0.12) or (w0 + 0.5 < t < w0 + 0.6)
        glint.scale = (1, 1, 1) if on else (0.001,) * 3
        glint.keyframe_insert('scale', frame=f)
    _const(glint)
    BIRDS = [L['flyer']('gull0', (-20, -60, 14), (40, -140, 20), 0.5, 8.0, col='#ece9e2', span=0.9, flap=0.7, rate=2.4),
             L['flyer']('gull1', (60, -90, 22), (-30, -160, 18), 1.5, 9.0, col='#e4e0d8', span=0.9, flap=0.7, rate=2.1)]
    if CAMN == 'mb1':
        oinfo = ships['olympia'][1]
        X_ = oinfo['X']
        oinfo['parts'][2].hide_render = True                      # (her own rigging would cross the lens)
        # (the rail, the gun and the turret are Olympia's own; a coil of rope and a ventilator on the foredeck)
        DK = MB()
        u = 0.72
        cx_, cy_ = X_(u), oinfo['hb'](u) * 0.6
        for k, r0 in enumerate((0.55, 0.45, 0.35)):
            DK.cyl((cx_, cy_, oinfo['dz'](u) + 0.06 * k), (cx_, cy_, oinfo['dz'](u) + 0.06 * (k + 1)), r0, r0, '#b5a07a', n=12, caps=False)
        DK.cyl((X_(0.69), 4.2, oinfo['dz'](0.69)), (X_(0.69), 4.2, oinfo['dz'](0.69) + 0.5), 0.18, 0.18, '#3a3a3a', n=8)
        DK.cyl((X_(0.69), 3.4, oinfo['dz'](0.69)), (X_(0.69), 3.4, oinfo['dz'](0.69) + 0.5), 0.18, 0.18, '#3a3a3a', n=8)
        DK.build('mb_foredeck', normals=True, parent=ships['olympia'][0])
        DK = MB()
        uc = 0.822
        A = world_of(oinfo, (X_(uc), -3.0, oinfo['dz'](uc) + 2.9))
        aim = Vector((-60.0, -900.0, -72.0))
        for k in range(42):                                          # deck planking seams round the camera
            yy = -8.0 + k * 0.38
            x0_, x1_ = X_(0.74), X_(0.97)
            DK.poly([(x0_, yy, oinfo['dz'](0.85) + 0.012), (x1_, yy, oinfo['dz'](0.85) + 0.012), (x1_, yy + 0.03, oinfo['dz'](0.85) + 0.012),
                     (x0_, yy + 0.03, oinfo['dz'](0.85) + 0.012)], [(0, 1, 2, 3)], '#8a877c')
        for (lx, ly) in ((35.0, 5.5), (40.5, 4.6), (31.5, 5.8)):
            DK.cyl((lx, ly, oinfo['dz'](0.85)), (lx, ly, oinfo['dz'](0.85) + 0.45), 0.16, 0.16, '#3a3a3a', n=8)
        DK.box(34.5, 1.0, oinfo['dz'](0.85), 36.0, 2.6, oinfo['dz'](0.85) + 0.35, '#7e8288')
        DK.build('mb_deckseams', parent=ships['olympia'][0])
        SHOTS['mb1'] = [(0.0, tuple(A), tuple(aim), 50.0), (BT['len'], tuple(A + Vector((1.0, 0, 0))), tuple(aim + Vector((5.0, 0, 0))), 50.0)]
        FOCUS['mb1'] = [(0.0, 700.0)]
        FSTOP['mb1'] = 5.6
        LOOK = ((0.5, -0.45, -0.75), 2.6, (1.0, 0.94, 0.84), 6.0, '#9fbcc4', '#e8e2d0', (300.0, 4200.0, 0.55), '#dfddd2', '#aebec4', 0.95)
    else:
        # MB2's camera on a second grey ship's deck: the rail, a stanchion, a brass deck telescope on its pedestal (soft)
        root, info = ships['augusta']
        tgt = world_of(info, (0.0, 0, 6.0))
        A = Vector((tgt.x - 120.0, tgt.y + 578.0, 7.2))
        view = (tgt - A).normalized()
        right = Vector((view.y, -view.x, 0)).normalized()
        DK = MB()
        G2 = '#8a9096'
        rp = A + view * 2.6 + Vector((0, 0, -0.27))
        for k in range(-3, 4):
            p = rp + right * k * 1.2
            DK.box(p.x - 0.03, p.y - 0.03, p.z - 1.0, p.x + 0.03, p.y + 0.03, p.z, G2)
        DK.cyl(rp - right * 4, rp + right * 4, 0.04, 0.04, G2, n=6)
        DK.cyl(rp - right * 4 + Vector((0, 0, -0.5)), rp + right * 4 + Vector((0, 0, -0.5)), 0.02, 0.02, G2, n=4)
        DK.box(*(rp - right * 6 - view * 3 + Vector((0, 0, -1.05))), *(rp + right * 6 + view * 0.3 + Vector((0, 0, -0.95))), '#8e949a')
        tp = A + view * 2.3 + right * 0.24 + Vector((0, 0, -0.3))           # a ventilator cowl, soft, lower right
        DK.cyl(tp + Vector((0, 0, -1.2)), tp, 0.08, 0.08, G2, n=12)
        cd_ = (right * 0.9 + Vector((0, 0, 0.45))).normalized()
        DK.cyl(tp, tp + cd_ * 0.22, 0.09, 0.15, G2, n=12, caps=False)
        DK.cyl(tp + cd_ * 0.21, tp + cd_ * 0.225, 0.145, 0.145, '#2a2c2e', n=12)
        TP = tp + Vector((0, 0, 0.1))
        DK.build('mb2_deck', normals=True)
        # the German launch crossing right to left in front of her, with a thread of smoke and a wake
        LN = MB()
        LN.poly([(-4.5, -0.9, 0), (3.0, -0.9, 0), (4.6, 0, 0.1), (3.0, 0.9, 0), (-4.5, 0.9, 0), (-4.5, -0.9, 1.1), (3.0, -0.9, 1.1), (4.6, 0, 1.3),
                 (3.0, 0.9, 1.1), (-4.5, 0.9, 1.1)], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9)],
                '#ece6d8')
        LN.box(-4.5, -0.92, 0.0, 4.5, 0.92, 0.25, '#8e3d2e')
        LN.box(-1.5, -0.6, 1.1, 1.0, 0.6, 2.2, '#ece6d8')
        LN.box(-1.48, -0.62, 1.6, 0.98, 0.62, 1.9, '#2c2a28')
        LN.cyl((1.4, 0, 1.1), (1.4, 0, 2.9), 0.2, 0.2, '#c9a35a', n=8)
        LN.cyl((-4.3, 0, 1.1), (-4.6, 0, 2.6), 0.03, 0.03, '#a38a5c', n=4)
        LN.box(-3.8, -0.4, 1.1, -2.4, 0.4, 1.5, '#d8cfbc')
        launch = LN.build('launch', normals=True)
        flag_obj('launch_flag', (-4.6, 0, 2.6), 0.9, 0.55, de_ensign, 180.0, parent=launch)
        lw = MB()
        for k in range(14):
            lw.poly([(-5 - k * 2.2, -1.0 - k * 0.35, 0.06), (-5 - (k + 1) * 2.2, -1.0 - (k + 1) * 0.35, 0.06), (-5 - (k + 1) * 2.2, -0.6 - (k + 1) * 0.35, 0.06),
                     (-5 - k * 2.2, -0.6 - k * 0.35, 0.06)], [(0, 1, 2, 3)], '#e2e6dc')
            lw.poly([(-5 - k * 2.2, 1.0 + k * 0.35, 0.06), (-5 - (k + 1) * 2.2, 1.0 + (k + 1) * 0.35, 0.06), (-5 - (k + 1) * 2.2, 0.6 + (k + 1) * 0.35, 0.06),
                     (-5 - k * 2.2, 0.6 + k * 0.35, 0.06)], [(3, 2, 1, 0)], '#e2e6dc')
        lw.poly([(4.6, 0, 0.06), (0, -1.3, 0.06), (0, 1.3, 0.06)], [(0, 1, 2)], '#eef0e8')
        wake = lw.build('launch_wake', parent=launch)
        ld = 78.0
        mid = A + view * ld
        mid.z = 0.0
        l0, l1 = BT['launch']
        for f in range(NK):
            t = f / FPS
            s = (t - l0) / (l1 - l0)
            p = mid + right * (14.0 - 30.0 * s)
            launch.location = (p.x, p.y, 0.05 * math.sin(t * 2.3))
            launch.rotation_euler = (math.radians(1.2 * math.sin(t * 2.0)), 0, math.atan2(-right.y, -right.x))
            launch.keyframe_insert('location', frame=f)
            launch.keyframe_insert('rotation_euler', frame=f)
        lsm = smoke_mat('lsmoke', '#e6e0d4', '#9a958c', alpha=0.5)
        LPL = FXG['Plume']('lsmoke', (0, 0, 0), lsm, n=10, r0=0.25, r1=1.6, rise=2.5, drift=(0, 0, 0.5), life=3.0, seed=12, sub=1)
        for f in KF:
            t = TQ[f]
            s = (t - l0) / (l1 - l0)
            p = mid + right * (14.0 - 30.0 * s)
            LPL.base = Vector((p.x, p.y, 3.0)) + right * 1.4
            LPL.drift = right * 9.0 + Vector((0, 0, 1.0))
            LPL.key([f], [30.0 + t])
        rack0, rack1 = BT['rack']
        SHOTS['mb2'] = [(0.0, tuple(A), tuple(tgt), 100.0), (BT['len'], tuple(A + view * 0.3), tuple(tgt), 100.0)]
        FOCUS['mb2'] = [(0.0, TP), (rack0, TP), (rack1, tgt)]
        FSTOP['mb2'] = 5.6
        LOOK = ((0.5, -0.45, -0.75), 2.6, (1.0, 0.94, 0.84), 6.0, '#9fbcc4', '#e8e2d0', (250.0, 4200.0, 0.55), '#dfddd2', '#aebec4', 0.95)

print('CH45 people:', len(PEOPLE), flush=True)

# ================================================================ light
SD, SE, SCOL, SANG, SKY0, SKY1, HAZE, HAZEC, FILLC, FILL = LOOK
sun = bpy.data.objects['sun']
sd = Vector(SD).normalized()
sun.rotation_euler = sd.to_track_quat('-Z', 'Y').to_euler()
sun.data.energy, sun.data.color, sun.data.angle = SE, SCOL, math.radians(SANG)
sun.data.shadow_cascade_max_distance = {'cs1': 260, 'cs2': 40, 'sh1': 20, 'mb1': 300, 'mb2': 900}[CAMN]
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8
ramp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
ramp.color_ramp.elements[0].color = lin(SKY0)
ramp.color_ramp.elements[1].color = lin(SKY1)
ramp.color_ramp.elements[1].position = 0.6
LK = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
RULES = {'#5f8a8c': (0.04, 0.01, None, 1.0), '#6a9696': (0.04, 0.01, None, 1.0), '#8e949a': (0.04, 0.6, None, 1.0),
         '#ece6d6': (0.03, 0.6, None, 1.0), '#ebe6da': (0.03, 0.6, None, 1.0)}
for c in ('#b23a32', '#ece6d8', '#33406a', '#2a2826', '#b0302a'):
    RULES[c] = (0.0, 1.0, None, 1.0)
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
ee.gtao_distance = 0.8 if SET != 'sh' else 0.4
ee.shadow_cascade_size = '4096'
ee.shadow_cube_size = '2048'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '32'))
if SET == 'sh':
    ee.use_bloom = True
    ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = 0.9, 0.06, 5.0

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
cam.data.clip_start, cam.data.clip_end = {'cs': (0.05, 20000), 'sh': (0.03, 60), 'mb': (0.1, 80000)}[SET]
cam.data.sensor_fit, cam.data.sensor_width = 'HORIZONTAL', 36.0
cam.data.dof.use_dof = True
cam.data.dof.focus_object = None
if CAMN in CUSTOM:
    for f, (p, l, n) in enumerate(CUSTOM[CAMN]):
        rig.location, aim.location, cam.data.lens = p, l, n
        rig.keyframe_insert('location', frame=f)
        aim.keyframe_insert('location', frame=f)
        cam.data.keyframe_insert('lens', frame=f)
else:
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
                kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
            fc.update()


def _ev(idb, path, f):
    act = idb.animation_data.action
    return [act.fcurves.find(path, index=i).evaluate(f) for i in range(3)]


if SET == 'mb':
    # a deck at anchor still breathes: a slow rise and roll on the camera (stepped smooth)
    pts_ = [Vector(_ev(rig, 'location', f)) for f in range(NK)]
    rig.animation_data_clear()
    for f in range(NK):
        t = f / FPS
        rig.location = pts_[f] + Vector((0, 0.01 * math.sin(t * 0.7), 0.025 * math.sin(t * 0.9 + 0.6)))
        rig.keyframe_insert('location', frame=f)
if CHAIN2:                                                       # (round 2: the chain needs the camera's path)
    chain2_build(CH2, HY, PORTX, PORTZ0, [Vector(_ev(rig, 'location', f)) for f in range(NK)], STAGE_BOXES, LY1)
cam.data.dof.aperture_fstop = float(os.environ.get('FSTOP', FSTOP[CAMN]))
sc.render.use_motion_blur = not os.environ.get('NOMB')
sc.eevee.motion_blur_shutter = 0.5
sc.eevee.motion_blur_position = 'CENTER'
FK = FOCUS[CAMN]
for f in range(NK):
    t = f / FPS
    p_ = Vector(_ev(rig, 'location', f))
    dist = lambda v: v if isinstance(v, (int, float)) else max(0.15, (v - p_).length)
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
if os.environ.get('CARDS'):
    CX_['install']()
CP['install']()
if EMIT is not None:
    def _dim_cards(scene, *a):
        for m in bpy.data.materials:
            if m.use_nodes and 'sprite' in m.node_tree.nodes:
                for n_ in m.node_tree.nodes:
                    if n_.type == 'EMISSION':
                        n_.inputs['Strength'].default_value = EMIT
    bpy.app.handlers.frame_change_post.append(_dim_cards)
    bpy.app.handlers.render_pre.append(_dim_cards)
W_, H_ = (int(v) for v in os.environ.get('PX', '1920x1080').split('x'))
sc.render.resolution_x, sc.render.resolution_y = W_, H_
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
if MODE == 'still':
    jobs = [(FRAME, os.path.join(OUT, f'ch45_{CAMN}_f{FRAME:03d}.png'))]
else:
    d_ = os.path.join(OUT, CAMN)
    os.makedirs(d_, exist_ok=True)
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(0, N, int(os.environ.get('STEP', '1')))
    jobs = [(f, os.path.join(d_, f'{f:04d}.png')) for f in FR]
print('CH45 built:', CAMN, MODE, 'frames', N, 'objects', len(bpy.data.objects),
      'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render), flush=True)
for f, path in jobs:
    if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t, 2), flush=True)
