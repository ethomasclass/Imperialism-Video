# Ep 3 cold open (and ch 10 return): Balangiga, Samar. The church of San Lorenzo de Martir with its attached bell tower
# and the old convent, the two-storey masonry tribunal across the square, two raised nipa huts with mess benches under
# them, the white mess tent behind the tribunal, the flagpole in the middle, palms, the beach with outrigger canoes and the
# sea beyond; the belfry with the three bells (ep3/blender/bell.py) on hardwood headstocks set in three stone arches; the
# same belfry emptied and scorched; and the 2018 covered court with the smallest bell low in a freestanding frame.
#
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep3/blender/balangiga.py -- <out_dir> [scale%] [mode]
#   (Blender 4.1, EEVEE legacy; CARDS=1 swaps the kit people for the flat cards)
#   mode (or $MODE): still (default)  one frame from $CAM -> <out_dir>/bal_<era>_<cam>[_f<frame>].png
#                    move             the camera move -> <out_dir>/<era>_<cam>/0000.png ... (resumable)
#   environment:
#     ERA   1901 (default: the square and belfry at dawn) | 1901_empty (bells gone, cut ropes, scorch, ash, grey light,
#           smoke beyond) | 2018 (the covered court, the bell in its frame, the rebuilt church, houses, power lines)
#     CAM   bell2018  (shot 1) close on the bell in its frame, low
#           crowd2018 (shot 2) low among the crowd: the bell and frame, the church and tower beyond
#           slip      (shot 3) close on the hero bell, pull back through the belfry (the plate co3 framing about 2 s in) and
#                     out of the west arch over the square, 8 s. In ERA=2018 the same move relative to the bell (the first
#                     ~1.5 s is the one to use: the wipe). FRAME picks the still's frame (0 = the close; SLIP_CO3 = 48)
#           breakfast (shot 4) eye level across the square: mess tables, a nipa house, the tribunal, flag, tower
#           belfry_empty (shot 5) the plate co4 framing (also renders in ERA=1901 for the co3 match)
#           high      an establishing view like plate co2
#     LOOK  dawn (1901 default) | grey (1901_empty default) | day (2018 default) | afternoon (ch 10)
#     FRAME, FRAMES=a,b,c, STEP=n, FORCE=1, PX=1920x1080, SAMPLES
#
# Layout (metres, +y north, z up, ground 0). The square fills about x -32..12, y -26..26. The church faces west: facade at
# x 20, nave to x 46, y -6..6; the tower stands at the facade's south corner (x 20..25.8, y -11.8..-6), the belfry floor at
# z 11; the convent runs south-east of the tower. The tribunal faces the square from the north (x -15..3, y 18..26), the
# mess tent behind it. Two nipa huts on the south-west of the square, the flagpole at (-4, 0). Beach and sea to the east
# beyond x 62, hills to the north and west, ranges far off. In 2018 the covered court stands on the square (x -26..4,
# y -12..12), the frame at (-2, 0).
#
# Sources (FACTS_bells_kawit.md B1-B5): church in a walled patio; officers in the convent by the church and tower; the
# tribunal in poor repair, barracks upstairs; two raised nipa huts with mess benches underneath; the mess tent behind the
# tribunal; flagpole mid-square; dugout outrigger canoes on the beach; dawn ~6:30. 1901 flag: the 45-star U.S. flag.
# Building details, sizes and the exact layout are an illustrative staging after the Flow plates co1-co6.
import bpy, bmesh, math, os, sys, random, time, zlib
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep3_preview', 'balangiga'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE') or (argv[2] if len(argv) > 2 else 'still')
ERA = os.environ.get('ERA', '1901')
E1901, EMPTY, E2018 = ERA == '1901', ERA == '1901_empty', ERA == '2018'
CAMN = os.environ.get('CAM', {'1901': 'slip', '1901_empty': 'belfry_empty', '2018': 'bell2018'}[ERA])
LOOK_ = os.environ.get('LOOK', {'1901': 'dawn', '1901_empty': 'grey', '2018': 'day'}[ERA])
# ch 10 (Dec 2): the return to Balangiga, Sept 1901 (ch1011_BUILDSPEC.md). Every ch 10 change sits behind CH10=1; the new
# dressing, cameras and cards are in balangiga_ch10.py (exec'd just before the camera keys). CAM10 keeps the ch 10 name.
CH10 = os.environ.get('CH10') == '1'
CAM10 = CAMN if CH10 else ''
CH10_FRAMES = {'arrive10': 127, 'beach10': 169, 'tents10': 193, 'sweep10': 146, 'breakfast10': 300, 'forest10': 59,
               'after10': 108, 'lower10': 150, 'crackR': 197}
# ch 15 opener (Dec 3): Balangiga 2018, evening, the crowd gone, the three bells still under the court roof. CH15=1 with
# ERA=2018 CAM=ch15 LOOK=evening; the dressing, people and camera are in balangiga_ch15.py (exec'd at the ch 10 point).
CH15 = os.environ.get('CH15') == '1'
if CH10 and CAMN == 'breakfast10':
    CAMN = 'breakfast'                                         # (B4: the ch 1 breakfast shot, re-rendered longer)
EP1 = os.path.join(ROOT, 'ep1', 'blender')
EP2 = os.path.join(ROOT, 'ep2', 'blender')
KIT = os.path.join(ROOT, 'tests', 'blender_church')

# ---- the kit (as ph_town.py): helpers, light, sky and compositor from the church scene, the people library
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
BL = {'__name__': 'bell'}
exec(compile(open(os.path.join(HERE, 'bell.py'), encoding='utf-8').read(), os.path.join(HERE, 'bell.py'), 'exec'), BL)

sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target', 'Human Armature', 'Human_Mesh'}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
FPS = 24
sc.render.fps = FPS
# round 2 (COLD_OPEN_SHOTS.md): the plan's durations with 1 s of handle at each end
MOVES = {'slip': 10.0, 'breakfast': 8.0, 'bell2018': 8.0, 'crowd2018': 8.0, 'belfry_empty': 12.0, 'high': 6.0, 'ch15': 7.0}
N = int(MOVES.get(CAMN, 4.0) * FPS)                            # round 2: the whole move is keyed for stills too
# round 4: the edit list and the bell's master clock (coldopen_edit.py). A shot on the clock renders local frames
# 0..N-1 = global frames G_START..; the swing is sampled from the one global sim at G_START + f.
ED = {'__name__': 'coldopen_edit'}
exec(compile(open(os.path.join(HERE, 'coldopen_edit.py'), encoding='utf-8').read(), os.path.join(HERE, 'coldopen_edit.py'), 'exec'), ED)
_mv = ED['moves']().get((ERA, CAMN))
G_START = _mv[0] if _mv else 0
ON_CLOCK = _mv is not None and not os.environ.get('NOCLOCK')
SLIP_W_ = int(os.environ.get('SLIP_W', str(ED['WIPE_G'] - 263)))   # the wipe frame in the slip's local frames
if CH10:                                                       # (ch 10: off the cold open's clock; 24 frames of handle each end)
    ON_CLOCK = False
    N = CH10_FRAMES[CAM10] + 48
    if CAM10 == 'crackR':
        N = 245                                                # (the crack: ch 12's clock, T = -1.0 .. +9.2)
if ON_CLOCK:
    N = _mv[1] if not (ERA == '2018' and CAMN == 'slip') else ED['moves']()[('1901', 'slip')][1]   # (both slips: one move)
FRAME = int(os.environ.get('FRAME', '0'))
sc.frame_start, sc.frame_end = 0, max(N - 1, FRAME)
NK = max(N, FRAME + 1)
TQ = [math.floor(f / FPS * 12) / 12 for f in range(NK)]
KF = list(range(0, NK, 2)) if NK > 1 else [0]
rr = random.Random(1901)

# ---- palette (after the plates: sandy dust, warm grey stone, red-brown tile, golden thatch, muted greens)
DUST, DUST_LT, DUST_DK, GRASS, GRASS2 = '#c7ad80', '#d6bf95', '#ad9370', '#8f9a5a', '#7d8a4e'
SAND, SAND_WET, SEA, SEA2 = '#d9c79c', '#b9a77f', '#6f9a9a', '#5d8a8d'
STONE, STONE_LT, STONE_DK, STONE_IN = '#a69c8a', '#b9b09d', '#857c6d', '#a0947f'
BRICK, PLASTER, PLASTER_DK = '#a35d43', '#cdbfa3', '#b3a589'
TILE, TILE_DK = ['#a8573f', '#b5654a', '#96503c'], '#7d4232'
TIMBER, TIMBER_DK, HARDWOOD, PLANK = '#6e5138', '#4f3a29', '#4a3324', '#7d6248'
THATCH = ['#b49a62', '#a88f58', '#c2a96f']
SAWALI, BAMBOO, STILT = '#a88d5e', '#c2a468', '#6e5438'
CANVAS, CANVAS_DK = '#e8e1cf', '#c9c1ad'
ROPE, ROPE_DK = '#a88d62', '#7d6a4c'
TRUNK = ['#8a7d6a', '#776b5a']
FROND = ['#5c7740', '#6b8646', '#53703b']
TREE = ['#4f6338', '#5d703f', '#47592f', '#66783f']
MTN, MTN2, RANGE = '#7f9277', '#8e9f83', '#a5b0a0'
ASH, CHAR, SOOT = '#77736c', '#2b2724', '#1c1a18'
CONC, CONC_DK, STEEL, GI, GI_RED = '#b9b6ae', '#9a978f', '#6c7076', '#8e9396', '#9a5a46'
WHITE_COL = '#e6e3da'


def smoother(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def stone_blocks(name, base, mortar, var=0.12, bw=0.62, bh=0.31, worn=0.35):
    """round 2: coursed, worn stone blocks (co3) for the belfry: a brick texture projected by the face normal (x or y
    walls, z for sills), each block its own tone, soft wear and grime patches; Base Color linked so look.finish skips it"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.95
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.0
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sp.inputs[0])
    sn = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Normal'], sn.inputs[0])
    ax = nt.nodes.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'
    nt.links.new(sn.outputs[0], ax.inputs[0])
    ay = nt.nodes.new('ShaderNodeMath'); ay.operation = 'ABSOLUTE'
    nt.links.new(sn.outputs[1], ay.inputs[0])
    gt_ = nt.nodes.new('ShaderNodeMath'); gt_.operation = 'GREATER_THAN'
    nt.links.new(ax.outputs[0], gt_.inputs[0]); nt.links.new(ay.outputs[0], gt_.inputs[1])
    u = nt.nodes.new('ShaderNodeMix'); u.data_type = 'FLOAT'          # along the wall: y on x-facing walls, else x
    nt.links.new(gt_.outputs[0], u.inputs['Factor'])
    nt.links.new(sp.outputs[0], u.inputs[2]); nt.links.new(sp.outputs[1], u.inputs[3])
    cv = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(u.outputs[0], cv.inputs[0]); nt.links.new(sp.outputs[2], cv.inputs[1])
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset, br.squash, br.squash_frequency = 0.5, 0.78, 3
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = bw
    br.inputs['Row Height'].default_value = bh
    br.inputs['Mortar Size'].default_value = 0.012
    br.inputs['Mortar Smooth'].default_value = 0.3
    br.inputs['Bias'].default_value = 0.0
    c0, c1 = Vector(lin(base)[:3]), Vector(lin(base)[:3])
    br.inputs['Color1'].default_value = tuple(c0 * (1 - var)) + (1,)
    br.inputs['Color2'].default_value = tuple(c1 * (1 + var)) + (1,)
    br.inputs['Mortar'].default_value = lin(mortar)
    nt.links.new(cv.outputs[0], br.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise')                          # wear and grime, larger than a block
    nz.inputs['Scale'].default_value = 3.2
    nz.inputs['Detail'].default_value = 5.0
    nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = 1.0 - worn, 1.0 + worn * 0.4
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    nt.links.new(br.outputs['Color'], mul.inputs[6])
    gm = nt.nodes.new('ShaderNodeCombineXYZ')
    for i in range(3):
        nt.links.new(mr.outputs['Result'], gm.inputs[i])
    nt.links.new(gm.outputs[0], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')                            # the mortar joints sunk a little
    bump.inputs['Strength'].default_value = 0.35
    bump.invert = True
    nt.links.new(br.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def _const(ob):
    for idb in (ob, getattr(ob, 'data', None)):
        ad = getattr(idb, 'animation_data', None)
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'


class MB:
    """one mesh from many coloured boxes and polygons (several materials)"""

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
        """an oriented box: centre, half extents, yaw (deg) and a tilt about its own x (deg)"""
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

    def prism(s, pts, a0, a1, col, axis='y'):
        """a polygon in the two other axes extruded along `axis` from a0 to a1 (pts (x, z) for y; (y, z) for x)"""
        n = len(pts)
        if axis == 'y':
            vs = [(p, a0, q) for p, q in pts] + [(p, a1, q) for p, q in pts]
        else:
            vs = [(a0, p, q) for p, q in pts] + [(a1, p, q) for p, q in pts]
        fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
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


def frame_wall(mb, o, u, n, width, thick, z0, z1, op, col, col_in=None, soffit=None, nseg=12):
    """a wall slab from origin o along unit u (width) and inward unit n (thickness), z0..z1, with one round-arched opening
       op = (u0, u1, z_sill, z_spring) (semicircular head). col_in: inner face colour."""
    o, u, n = Vector(o), Vector(u), Vector(n)
    P_ = lambda a, b, z: tuple(o + u * a + n * b + Vector((0, 0, z)))
    u0, u1, zs, zsp = op
    rad = (u1 - u0) / 2
    uc = (u0 + u1) / 2
    ztop = zsp + rad
    ci = col_in or col
    # piers and the sill block and the band above the arch
    for (a0, a1, b0, b1) in ((0.0, u0, z0, z1), (u1, width, z0, z1), (u0, u1, z0, zs), (u0, u1, ztop, z1)):
        if a1 - a0 < 1e-4 or b1 - b0 < 1e-4:
            continue
        vs = [P_(a, b, z) for z in (b0, b1) for b in (0.0, thick) for a in (a0, a1)]
        mb.poly(vs, [(0, 1, 5, 4), (4, 5, 7, 6), (0, 4, 6, 2), (1, 3, 7, 5), (0, 2, 3, 1)], col)
        mb.poly([vs[2], vs[3], vs[7], vs[6]], [(0, 1, 2, 3)], ci)     # inner face
    # the arch head: spandrels between the semicircle and the band, and the soffit
    pts = [(uc - rad * math.cos(math.pi * k / nseg), zsp + rad * math.sin(math.pi * k / nseg)) for k in range(nseg + 1)]
    for (a, za), (b, zb) in zip(pts, pts[1:]):
        for side, cc in ((0.0, col), (thick, ci)):
            vs = [P_(a, side, za), P_(b, side, zb), P_(b, side, ztop), P_(a, side, ztop)]
            mb.poly(vs, [(0, 1, 2, 3)] if side else [(3, 2, 1, 0)], cc)
        mb.poly([P_(a, 0.0, za), P_(b, 0.0, zb), P_(b, thick, zb), P_(a, thick, za)], [(0, 1, 2, 3)], soffit or col)
    # the jambs below the springing
    for a in (u0, u1):
        mb.poly([P_(a, 0.0, zs), P_(a, thick, zs), P_(a, thick, zsp), P_(a, 0.0, zsp)], [(0, 1, 2, 3)], soffit or col)
    mb.poly([P_(u0, 0.0, zs), P_(u1, 0.0, zs), P_(u1, thick, zs), P_(u0, thick, zs)], [(0, 1, 2, 3)], soffit or col)   # the sill top


def tile_roof(mb, x0, x1, y0, y1, ze, zr, axis='x', over=0.5, cols=TILE, ridge_col=TILE_DK, seed=0, rows=10):
    """a gabled tile roof: ridge along `axis`, eaves at ze, ridge at zr; banded rows of tile in a few reds"""
    r_ = random.Random(seed)
    if axis == 'x':
        ym = (y0 + y1) / 2
        for side in (-1, 1):
            ya, yb = (y0 - over, ym) if side < 0 else (y1 + over, ym)
            for k in range(rows):
                t0, t1 = k / rows, (k + 1) / rows
                yy0, yy1 = ya + (yb - ya) * t0, ya + (yb - ya) * t1
                zz0, zz1 = (ze - 0.12) + (zr - ze + 0.12) * t0, (ze - 0.12) + (zr - ze + 0.12) * t1
                c = r_.choice(cols)
                vs = [(x0 - over, yy0, zz0), (x1 + over, yy0, zz0), (x1 + over, yy1, zz1 + 0.04), (x0 - over, yy1, zz1 + 0.04)]
                mb.poly(vs + [(v[0], v[1], v[2] - 0.12) for v in vs], [(0, 1, 2, 3) if side > 0 else (3, 2, 1, 0), (4, 5, 1, 0)], c)
        mb.box(x0 - over, ym - 0.14, zr, x1 + over, ym + 0.14, zr + 0.16, ridge_col)
    else:
        xm = (x0 + x1) / 2
        for side in (-1, 1):
            xa, xb = (x0 - over, xm) if side < 0 else (x1 + over, xm)
            for k in range(rows):
                t0, t1 = k / rows, (k + 1) / rows
                xx0, xx1 = xa + (xb - xa) * t0, xa + (xb - xa) * t1
                zz0, zz1 = (ze - 0.12) + (zr - ze + 0.12) * t0, (ze - 0.12) + (zr - ze + 0.12) * t1
                c = r_.choice(cols)
                vs = [(xx0, y0 - over, zz0), (xx0, y1 + over, zz0), (xx1, y1 + over, zz1 + 0.04), (xx1, y0 - over, zz1 + 0.04)]
                mb.poly(vs + [(v[0], v[1], v[2] - 0.12) for v in vs], [(0, 1, 2, 3) if side < 0 else (3, 2, 1, 0), (4, 5, 1, 0)], c)
        mb.box(xm - 0.14, y0 - over, zr, xm + 0.14, y1 + over, zr + 0.16, ridge_col)


# ================================================================ ground, sea, hills
GROUND = MB()
G = 700.0
GROUND.poly([(-G, -G, -0.02), (64.0, -G, -0.02), (64.0, G, -0.02), (-G, G, -0.02)], [(0, 1, 2, 3)], GRASS)
GROUND.poly([(64.0, -G, -0.02), (74.0, -G, -0.6), (74.0, G, -0.6), (64.0, G, -0.02)], [(0, 1, 2, 3)], SAND)
GROUND.poly([(74.0, -G, -0.6), (90.0, -G, -1.6), (90.0, G, -1.6), (74.0, G, -0.6)], [(0, 1, 2, 3)], SAND_WET)
SQ = [(-34, -27), (-10, -30), (13, -28), (16, -14), (15, 14), (12, 29), (-12, 31), (-35, 27), (-38, 0)]     # the dusty square
GROUND.poly([(x, y, 0.0) for x, y in SQ], [tuple(range(len(SQ)))], DUST)
GROUND.poly([(13, -16, 0.004), (60, -18, 0.004), (60, 18, 0.004), (13, 16, 0.004)], [(0, 1, 2, 3)], DUST_DK)   # round the church to the beach
ground_ob = GROUND.build('ground')
patch = MB()
for k in range(90):
    x, y = rr.uniform(-32, 12), rr.uniform(-25, 25)
    r = rr.uniform(1.0, 3.6)
    a0 = rr.uniform(0, 6.28)
    pts = [(x + math.cos(a0 + 6.283 * i / 7) * r * rr.uniform(0.6, 1.2), y + math.sin(a0 + 6.283 * i / 7) * r * rr.uniform(0.5, 1.0), 0.006) for i in range(7)]
    patch.poly(pts, [tuple(range(7))], rr.choice(('#cdb488', '#c1a87c', '#cbb185')))   # (round 2: low contrast, packed earth)
for k in range(160):                                          # grass tufts at the square's edge
    a = rr.uniform(0, 6.28)
    x, y = rr.uniform(-46, 18), rr.uniform(-40, 40)
    if -30 < x < 10 and -24 < y < 24:
        continue
    r = rr.uniform(0.6, 2.0)
    pts = [(x + math.cos(a + 6.283 * i / 6) * r, y + math.sin(a + 6.283 * i / 6) * r * 0.6, 0.008) for i in range(6)]
    patch.poly(pts, [tuple(range(6))], GRASS2)
patch.build('ground_patches')
sea = MB()
sea.poly([(70.0, -2000, -0.35), (3000, -2000, -0.35), (3000, 2000, -0.35), (70.0, 2000, -0.35)], [(0, 1, 2, 3)], SEA)
for k in range(60):                                           # bands of darker water
    x = 80 + k * rr.uniform(14, 40)
    sea.poly([(x, -2000, -0.34), (x + rr.uniform(3, 12), -2000, -0.34), (x + rr.uniform(3, 12), 2000, -0.34), (x, 2000, -0.34)], [(0, 1, 2, 3)], SEA2)
for k in range(14):                                           # surf lines along the shore
    y0 = rr.uniform(-300, 300)
    sea.poly([(73.2 + k % 3 * 2.2, y0, -0.33), (73.8 + k % 3 * 2.2, y0, -0.33), (73.8 + k % 3 * 2.2, y0 + rr.uniform(20, 70), -0.33),
              (73.2 + k % 3 * 2.2, y0 + rr.uniform(20, 70), -0.33)], [(0, 1, 2, 3)], '#e4e0d0')
sea.build('sea')

# hand-sculpted hills: a green ridge close behind the town to the north and west, blue-grey ranges far off (plates co2/co6)
hills = [Lumps(), Lumps()]
for k, (x, y, rx, ry, h) in enumerate(((-260, 420, 260, 160, 170), (-40, 520, 220, 150, 210), (180, 600, 260, 160, 160),
                                        (-520, 160, 160, 260, 150), (-560, -200, 180, 220, 120), (-420, 560, 200, 140, 240))):
    hills[k % 2].add((x, y, -h * 0.35), 1.0, (rx, ry, h), seed=300 + k, sub=2, jit=0.22)
hills[0].build('hills_a', MTN)
hills[1].build('hills_b', MTN2)
ranges = Lumps()
for k in range(9):
    a = math.radians(70 + 26 * k)
    d = rr.uniform(1700, 2600)
    ranges.add((math.cos(a) * d - 400, math.sin(a) * d * 0.9, -60), 1.0, (rr.uniform(300, 520), rr.uniform(200, 300), rr.uniform(260, 520)), seed=400 + k, sub=2, jit=0.25)
ranges.build('ranges', RANGE)

# ================================================================ trees and palms
canopy = [Lumps() for _ in TREE]
trunks = MB()
PALMS = MB()


def tree(x, y, h, s, seed):
    r_ = random.Random(seed)
    trunks.cyl((x, y, -0.1), (x, y, h * 0.45), 0.16 * s, 0.11 * s, TIMBER_DK, n=5)
    for j in range(r_.randint(2, 4)):
        canopy[(seed + j) % len(canopy)].add((x + r_.uniform(-0.8, 0.8) * s, y + r_.uniform(-0.8, 0.8) * s, h * r_.uniform(0.55, 0.78)),
                                             1.0, (1.9 * s * r_.uniform(0.8, 1.2), 1.9 * s * r_.uniform(0.8, 1.2), 1.5 * s), seed=seed * 7 + j, sub=1, jit=0.2)


def palm(x, y, h, seed, L=3.6, n=12):
    r_ = random.Random(seed)
    a = r_.uniform(0, 6.283)
    lean = r_.uniform(0.06, 0.2)
    dv = Vector((math.cos(a), math.sin(a), 0))
    P_ = lambda s: Vector((x, y, -0.1 + h * s)) + dv * (lean * h * s ** 1.7)
    for k in range(6):
        PALMS.cyl(P_(k / 6), P_((k + 1) / 6), 0.19 - 0.05 * k / 6, 0.19 - 0.05 * (k + 1) / 6, TRUNK[k % 2], n=6, caps=False)
    top = P_(1.0)
    for k in range(n):
        ang = 6.283 * k / n + r_.uniform(-0.25, 0.25)
        up = r_.uniform(-0.4, 0.6)
        ca, sa = math.cos(ang), math.sin(ang)
        Lk = L * r_.uniform(0.8, 1.1)
        vs, fs = [], []
        seg = 6
        for i in range(seg + 1):
            s = i / seg
            px, pz = Lk * s, Lk * (up * s - 0.72 * s * s)
            w = (0.46 * math.sin(math.pi * min(1, s * 1.08)) + 0.03) * (1.0 if i % 2 else 0.72)
            for dy, dz in ((-w, -0.35 * w), (0.0, 0.06), (w, -0.35 * w)):
                vs.append((top.x + px * ca - dy * sa, top.y + px * sa + dy * ca, top.z + pz + dz))
        for i in range(seg):
            b = i * 3
            fs += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]
        PALMS.poly(vs, fs, FROND[k % 3] if r_.random() > 0.08 else '#8a7448')


# a belt of forest round the town (north, west, south) and palms through the town and along the shore
for k in range(420):
    a = rr.uniform(0, 6.283)
    d = rr.uniform(48, 150)
    x, y = 4 + math.cos(a) * d * 1.1, math.sin(a) * d
    if x > 56:
        continue
    if d < 78 and (y < -22 or x > 28):                       # round 2: the town's houses fill the south and east (co3)
        continue
    tree(x, y, rr.uniform(6, 11), rr.uniform(1.6, 2.8), 1000 + k)
PALM_AT = [(-36, -18), (-34, 14), (-26, 30), (-40, 4), (6, 32), (16, 26), (-30, -32), (-14, -34), (2, -33), (40, 24), (52, 12), (55, -10),
           (50, -24), (58, 30), (60, -2), (36, -30), (-44, -26), (-20, 36), (28, 30), (62, 20), (61, -20), (47, 34)]
for k, (x, y) in enumerate(PALM_AT):
    palm(x, y, rr.uniform(9, 13), 50 + k)
for k in range(60):                                           # palms along the beach and in the groves beyond
    x, y = rr.uniform(52, 66), rr.uniform(-160, 160)
    if abs(y) < 22 and x < 62:
        continue
    palm(x, y, rr.uniform(9, 14), 200 + k)
for k in range(80):
    a = rr.uniform(0, 6.283)
    d = rr.uniform(40, 120)
    x, y = math.cos(a) * d, math.sin(a) * d
    if x > 58:
        continue
    palm(x, y, rr.uniform(10, 15), 300 + k)
if not E2018:
    # round 2: the town round the church (co2/co3): thatched houses on low stilts, south and east toward the beach and a
    # few north; what the belfry arches look out over (roofs, palms, the sea)
    TOWN = MB()
    rt = random.Random(77)
    placed = []
    for k in range(260):
        x, y = rt.uniform(-30, 60), rt.uniform(-82, 60)
        inside = (-34 < x < 14 and -28 < y < 30) or (12 < x < 48 and -28 < y < 10) or x > 61
        if inside or any((x - px) ** 2 + (y - py) ** 2 < 49 for px, py in placed) or len(placed) >= 70:
            continue
        placed.append((x, y))
        w, d_, yaw = rt.uniform(3.4, 5.2), rt.uniform(3.6, 5.6), rt.choice((0, 90)) + rt.uniform(-12, 12)
        Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        T = lambda px, py, pz: tuple(Vector((x, y, 0)) + Rm @ Vector((px, py, pz)))
        fl = rt.uniform(0.9, 1.6)
        wall = rt.choice((SAWALI, '#9a8158', '#b39a6a'))
        TOWN.poly([T(sx * w / 2, sy * d_ / 2, z) for z in (fl, fl + 2.0) for sy in (-1, 1) for sx in (-1, 1)],
                  [(0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], wall)
        for sx in (-1, 1):
            for sy in (-1, 1):
                TOWN.cyl(T(sx * w * 0.42, sy * d_ * 0.42, 0), T(sx * w * 0.42, sy * d_ * 0.42, fl), 0.08, 0.08, STILT, n=4)
        e, rh = 0.7, rt.uniform(2.4, 3.2)
        th = rt.choice(THATCH)
        A, B_, C_r, D_ = T(-w / 2 - e, -d_ / 2 - e, fl + 1.8), T(w / 2 + e, -d_ / 2 - e, fl + 1.8), T(w / 2 + e, d_ / 2 + e, fl + 1.8), T(-w / 2 - e, d_ / 2 + e, fl + 1.8)
        R0, R1 = T(-w * 0.18, 0, fl + 1.8 + rh), T(w * 0.18, 0, fl + 1.8 + rh)
        TOWN.poly([A, B_, R1, R0], [(0, 1, 2, 3)], th)
        TOWN.poly([C_r, D_, R0, R1], [(0, 1, 2, 3)], th)
        TOWN.poly([B_, C_r, R1], [(0, 1, 2)], th)
        TOWN.poly([D_, A, R0], [(0, 1, 2)], th)
        if rt.random() < 0.5:
            palm(x + rt.uniform(-4, 4), y + rt.uniform(3, 5), rt.uniform(9, 13), 600 + k)
    TOWN.build('town_1901')
    print('BALANGIGA town houses', len(placed), flush=True)
for k, c in enumerate(TREE):
    canopy[k].build(f'canopy{k}', c)
trunks.build('trunks')
PALMS.build('palms')

# ================================================================ the church, tower, convent, patio wall
CH = MB()
NX0, NX1, NY = 20.0, 46.0, 6.0                                 # nave: x 20..46, y -6..6
NH = 8.5
church_tile = [GI_RED, '#8f5442', '#a2604a'] if E2018 else TILE
CH.box(NX0, -NY, 0.0, NX1, NY, NH, STONE)
for x in range(int(NX0) + 3, int(NX1), 4):                     # buttresses on the long walls
    for s_ in (-1, 1):
        CH.box(x - 0.45, s_ * NY, 0.0, x + 0.45, s_ * (NY + 0.9), NH * 0.8, STONE_DK)
        CH.box(x - 0.45, s_ * NY, NH * 0.8, x + 0.45, s_ * (NY + 0.45), NH * 0.9, STONE_DK)
for x in range(int(NX0) + 5, int(NX1) - 1, 4):                 # windows on the side walls (dark)
    for s_ in (-1, 1):
        CH.box(x - 0.5, s_ * (NY + 0.01), 4.6, x + 0.5, s_ * (NY + 0.02), 6.6, '#3a332c')
tile_roof(CH, NX0 + 0.6, NX1, -NY, NY, NH, NH + 4.4, 'x', over=0.6, cols=church_tile, seed=3)
# the facade: a stepped gable, pilasters, a round-arched door, a niche and a round window (the plates' brick lower band)
FX0 = NX0 - 0.9
CH.box(FX0, -NY - 0.4, 0.0, NX0 + 0.6, NY + 0.4, NH + 0.4, STONE_LT)
CH.prism([(-NY - 0.4, NH + 0.4), (NY + 0.4, NH + 0.4), (NY * 0.55, NH + 3.4), (1.6, NH + 4.4), (1.6, NH + 5.2), (-1.6, NH + 5.2), (-1.6, NH + 4.4),
          (-NY * 0.55, NH + 3.4)], FX0, NX0 + 0.6, STONE_LT, axis='x')
if not E2018:
    CH.box(FX0 - 0.03, -NY - 0.4, 0.0, FX0, NY + 0.4, 3.6, BRICK)                 # the worn brick-red lower band (plate)
for yy in (-NY - 0.1, -2.4, 2.4, NY + 0.1):
    CH.box(FX0 - 0.35, yy - 0.4, 0.0, FX0, yy + 0.4, NH + 0.2, STONE)
CH.box(FX0 - 0.45, -NY - 0.5, NH - 0.2, FX0, NY + 0.5, NH + 0.3, STONE_DK)      # cornice
CH.box(FX0 - 0.45, -NY - 0.5, 3.6, FX0, NY + 0.5, 3.9, STONE_DK)
door = [(-1.3, 0.0), (1.3, 0.0)] + [(1.3 * math.cos(math.pi * k / 10), 3.0 + 1.3 * math.sin(math.pi * k / 10)) for k in range(11)]
CH.prism(door, FX0 - 0.06, FX0 - 0.02, '#3b2f26', axis='x')
for s_ in (-1, 1):
    win = [(s_ * 4.0 - 0.45, 5.0), (s_ * 4.0 + 0.45, 5.0)] + [(s_ * 4.0 + 0.45 * math.cos(math.pi * k / 8), 6.4 + 0.45 * math.sin(math.pi * k / 8)) for k in range(9)]
    CH.prism(win, FX0 - 0.06, FX0 - 0.02, '#3a332c', axis='x')
CH.prism([(0.6 * math.cos(6.283 * k / 12), 6.4 + 0.6 * math.sin(6.283 * k / 12)) for k in range(12)], FX0 - 0.06, FX0 - 0.02, '#3a332c', axis='x')
CH.box(FX0 - 0.2, -0.09, NH + 5.2, FX0 + 0.0, 0.09, NH + 6.6, '#5b544a')         # the cross on the gable
CH.box(FX0 - 0.2, -0.45, NH + 6.0, FX0 + 0.0, 0.45, NH + 6.18, '#5b544a')
CH.box(FX0 - 2.2, -2.2, 0.0, FX0, 2.2, 0.25, STONE_LT)                            # steps
CH.box(FX0 - 1.4, -1.8, 0.25, FX0, 1.8, 0.5, STONE_LT)
# the tower: x 20..25.8, y -11.8..-6, the belfry floor at 11
TX0, TX1, TY0, TY1 = 20.0, 26.8, -12.8, -6.0
TW, WT = TX1 - TX0, 0.85                                        # outer width, wall thickness
BF = 11.0                                                      # belfry floor
BH = 4.5                                                       # belfry storey to the ceiling
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
if E2018:
    BLK_OUT = BLK_IN = BLK_SOF = '#d9cfb8'
else:                                                          # round 2: warm coursed stone (co3), not pale plaster
    BLK_OUT = stone_blocks('stone_blocks_out', '#a2937a', '#857a68', var=0.16, worn=0.22, bw=0.74, bh=0.36)
    BLK_IN = stone_blocks('stone_blocks_in', '#a88c68' if not EMPTY else '#8c857a', '#7a6b58' if not EMPTY else '#706a62', var=0.24, worn=0.5, bw=0.7, bh=0.34)
    BLK_SOF = stone_blocks('stone_blocks_soffit', '#b09878' if not EMPTY else '#948d82', '#7d705e', var=0.2, worn=0.4, bw=0.5, bh=0.32)
CH.box(TX0 - 0.25, TY0 - 0.25, 0.0, TX1 + 0.25, TY1 + 0.25, 1.0, STONE_DK)       # plinth
CH.box(TX0, TY0, 1.0, TX1, TY1, BF - 0.5, BLK_OUT)
CH.box(TX0 - 0.2, TY0 - 0.2, 5.4, TX1 + 0.2, TY1 + 0.2, 5.75, STONE_DK)           # a string course
CH.box(TX0 - 0.25, TY0 - 0.25, BF - 0.5, TX1 + 0.25, TY1 + 0.25, BF - 0.09, STONE_DK)   # the belfry's cornice-sill
tdoor = [(TY0 + 1.9, 0.0), (TY0 + 3.9, 0.0)] + [(TY0 + 2.9 + 1.0 * math.cos(math.pi * k / 8), 2.3 + 1.0 * math.sin(math.pi * k / 8)) for k in range(9)]
CH.prism(tdoor, TX0 - 0.04, TX0 + 0.1, '#3b2f26', axis='x')
for z in (6.6,):                                              # a slit window on the shaft
    CH.box(TX0 - 0.02, TCY - 0.25, z, TX0 + 0.05, TCY + 0.25, z + 1.3, '#3a332c')
    CH.box(TCX - 0.25, TY0 - 0.05, z, TCX + 0.25, TY0 + 0.02, z + 1.3, '#3a332c')
# the belfry storey: four walls, an arch in each (sill 0.9, springing 2.45, width 1.7: the bells hang in three of them)
AW, ASILL, ASPR = 1.6, 0.9, 2.45
BELFRY = MB()
au0 = (TW - AW) / 2
walls = {   # name: origin, u (along), n (inward)
    'S': ((TX0, TY0, BF), (1, 0, 0), (0, 1, 0)),
    'E': ((TX1, TY0, BF), (0, 1, 0), (-1, 0, 0)),
    'N': ((TX1, TY1, BF), (-1, 0, 0), (0, -1, 0)),
    'W': ((TX0, TY1, BF), (0, -1, 0), (1, 0, 0)),
}
for k_, (o, u, n) in walls.items():
    frame_wall(BELFRY, o, u, n, TW, WT, 0.0, BH + 0.25, (au0, au0 + AW, ASILL, ASPR), BLK_OUT, col_in=BLK_IN, soffit=BLK_SOF)
BELFRY.box(TX0 - 0.3, TY0 - 0.3, BF + BH + 0.25, TX1 + 0.3, TY1 + 0.3, BF + BH + 0.6, STONE_DK)        # top cornice
BELFRY.box(TX0 + 0.1, TY0 + 0.1, BF + BH + 0.25, TX1 - 0.1, TY1 - 0.1, BF + BH + 0.45, STONE_DK)      # the roof slab
for k in range(4):                                            # the crenellated parapet
    o, u, n = walls['SENW'[k]]
    o, u, n = Vector(o), Vector(u), Vector(n)
    for j in range(5):
        a0, a1 = j * TW / 4.5, j * TW / 4.5 + TW / 9.0
        p0 = o + u * a0 + Vector((0, 0, BH + 0.6))
        p1 = o + u * a1 + n * 0.45 + Vector((0, 0, BH + 1.45))
        BELFRY.box(p0.x, p0.y, p0.z, p1.x, p1.y, p1.z, STONE)
    p0 = o + Vector((0, 0, BH + 0.6))
    p1 = o + u * TW + n * 0.45 + Vector((0, 0, BH + 0.9))
    BELFRY.box(p0.x, p0.y, p0.z, p1.x, p1.y, p1.z, STONE)
# inside: a plank floor with rope holes, a timber ceiling with joists
IX0, IX1, IY0, IY1 = TX0 + WT, TX1 - WT, TY0 + WT, TY1 - WT
FLOOR = MB()
for j in range(9):
    x0 = IX0 + (IX1 - IX0) * j / 9
    FLOOR.box(x0 + 0.005, IY0, BF - 0.08, x0 + (IX1 - IX0) / 9 - 0.005, IY1, BF + 0.02, rr.choice((PLANK, '#735a42', '#86694c')))
FLOOR.box(IX0 - 0.01, IY0 - 0.01, BF + BH - 0.1, IX1 + 0.01, IY1 + 0.01, BF + BH, TIMBER)
for j in range(6):
    y = IY0 + 0.25 + (IY1 - IY0 - 0.5) * j / 5
    FLOOR.box(IX0, y - 0.09, BF + BH - 0.32, IX1, y + 0.09, BF + BH - 0.1, TIMBER_DK)
FLOOR.box(IX0, TCY - 0.14, BF + BH - 0.5, IX1, TCY + 0.14, BF + BH - 0.32, TIMBER_DK)    # a tie beam
# the stair hatch in the north-west corner
FLOOR.box(IX0 + 0.1, IY1 - 1.0, BF + 0.021, IX0 + 1.0, IY1 - 0.1, BF + 0.025, '#2a231d')
FLOOR.build('belfry_floor')
BELFRY.build('belfry')
# the convent: south of the tower, a long storey of stone with an upper storey of plaster, tile roof; a ruined patio wall
CV = MB()
CV.box(25.0, -24.0, 0.0, 40.0, -13.0, 3.6, STONE_DK)
CV.box(25.0, -24.0, 3.6, 40.0, -13.0, 6.6, PLASTER if not E2018 else '#d8d0be')
tile_roof(CV, 25.0, 40.0, -24.0, -13.0, 6.6, 9.4, 'x', over=0.7, cols=TILE if not E2018 else [GI, '#9a9fa2', '#83888c'], seed=7, rows=8)
for x in range(26, 40, 3):
    CV.box(x - 0.4, -24.02, 4.4, x + 0.4, -24.0, 5.8, '#3a332c')
    CV.box(23.98, -24 + (x - 26) * 0.75 + 0.4, 4.4, 24.0, -24 + (x - 26) * 0.75 + 1.2, 5.8, '#3a332c')
    CV.box(x - 0.5, -24.02, 0.6, x + 0.5, -24.0, 2.6, '#3a332c')
if not E2018:
    for k in range(18):                                      # the patio wall round the church yard, broken in places
        x0 = 12.0 + k * 1.9
        if k in (3, 4, 11):
            continue
        h = 1.4 + (rr.uniform(-0.5, 0.0) if k % 5 == 2 else 0.0)
        CV.box(x0, -27.0, 0.0, x0 + 1.9, -26.4, h, STONE_LT)
    for k in range(8):
        y0 = -27.0 + k * 1.9
        CV.box(12.0, y0, 0.0, 12.6, y0 + 1.9, 1.4 if k != 4 else 0.7, STONE_LT)
if E2018:
    # round 2: the church as rebuilt (1920s): a taller concrete facade, cream with grey trim, standing in front of the
    # old one (an illustrative design, after plate co1: not the 1901 model). A second open stage on the tower.
    NF = MB()
    CREAM, TRIM, DARK = '#e3dccb', '#aaa69c', '#34302b'
    fx0, fx1 = FX0 - 1.4, FX0 - 0.15
    NF.box(fx0, -7.2, 0.0, fx1, 7.2, 12.5, CREAM)
    NF.box(fx0 - 0.5, -2.7, 0.0, fx1, 2.7, 15.6, CREAM)                         # the central bay, forward and taller
    NF.prism([(-2.7, 15.6), (2.7, 15.6), (2.0, 16.6), (0.9, 16.6), (0.9, 17.4), (-0.9, 17.4), (-0.9, 16.6), (-2.0, 16.6)], fx0 - 0.5, fx1, CREAM, axis='x')
    NF.prism([(-7.2, 12.5), (-2.7, 12.5), (-2.7, 13.9)], fx0, fx1, CREAM, axis='x')   # raked side parapets
    NF.prism([(7.2, 12.5), (2.7, 12.5), (2.7, 13.9)], fx0, fx1, CREAM, axis='x')
    for yy, x_ in ((-7.2, fx0), (7.2, fx0), (-2.7, fx0 - 0.5), (2.7, fx0 - 0.5)):   # pilasters
        NF.box(x_ - 0.3, yy - 0.35, 0.0, x_, yy + 0.35, 15.8 if abs(yy) < 3 else 12.8, TRIM)
    NF.box(fx0 - 0.25, -7.5, 12.3, fx0, 7.5, 12.75, TRIM)                       # cornice and the mid band
    NF.box(fx0 - 0.75, -2.95, 15.4, fx0 - 0.5, 2.95, 15.85, TRIM)
    NF.box(fx0 - 0.2, -7.4, 5.8, fx0, 7.4, 6.15, TRIM)
    NF.box(fx0 - 0.7, -2.9, 5.8, fx0 - 0.5, 2.9, 6.15, TRIM)
    dr = [(-1.15, 0.0), (1.15, 0.0)] + [(1.15 * math.cos(math.pi * k / 10), 4.0 + 1.15 * math.sin(math.pi * k / 10)) for k in range(11)]
    NF.prism(dr, fx0 - 0.56, fx0 - 0.5, DARK, axis='x')
    NF.prism([(1.1 * math.cos(6.283 * k / 16), 11.0 + 1.1 * math.sin(6.283 * k / 16)) for k in range(16)], fx0 - 0.56, fx0 - 0.5, DARK, axis='x')
    NF.prism([(1.35 * math.cos(6.283 * k / 16), 11.0 + 1.35 * math.sin(6.283 * k / 16)) for k in range(16)], fx0 - 0.53, fx0 - 0.5, TRIM, axis='x')
    for s_ in (-1, 1):                                                            # tall arched windows in the side bays
        for zc in (2.0, 7.4):
            yc = s_ * 4.95
            wn = [(yc - 0.5, zc), (yc + 0.5, zc)] + [(yc + 0.5 * math.cos(math.pi * k / 8), zc + 2.6 + 0.5 * math.sin(math.pi * k / 8)) for k in range(9)]
            NF.prism(wn, fx0 - 0.06, fx0 - 0.0, DARK, axis='x')
    NF.box(fx0 - 0.62, -0.08, 17.4, fx0 - 0.45, 0.08, 19.2, TRIM)              # the cross
    NF.box(fx0 - 0.62, -0.55, 18.35, fx0 - 0.45, 0.55, 18.55, TRIM)
    NF.box(fx0 - 3.2, -3.4, 0.0, fx0, 3.4, 0.3, CONC)                          # broad concrete steps
    NF.box(fx0 - 2.2, -3.0, 0.3, fx0, 3.0, 0.6, CONC)
    z0 = BF + BH + 0.6                                                           # the tower's upper stage
    m_ = 1.0
    NF.box(TX0 + m_, TY0 + m_, z0, TX1 - m_, TY1 - m_, z0 + 3.4, CREAM)
    NF.box(TX0 + m_ - 0.15, TY0 + m_ - 0.15, z0 + 3.4, TX1 - m_ + 0.15, TY1 - m_ + 0.15, z0 + 3.7, TRIM)
    for k_, (o, u, n) in walls.items():
        o, u, n = Vector(o), Vector(u), Vector(n)
        c_ = o + u * (TW / 2) + n * (m_ - 0.03)
        for j in range(9):
            a0, a1 = math.pi * j / 8, math.pi * (j + 1) / 8
        pts = [(-0.55, 0.6), (0.55, 0.6)] + [(0.55 * math.cos(math.pi * k / 8), 1.9 + 0.55 * math.sin(math.pi * k / 8)) for k in range(9)]
        vs = [tuple(c_ + u * a + Vector((0, 0, z0 + z))) for a, z in pts]
        NF.poly(vs, [tuple(range(len(vs)))[::-1] if k_ in 'SN' else tuple(range(len(vs)))], DARK)
        NF.poly([tuple(Vector(v) - n * 0.01) for v in vs], [tuple(range(len(vs))) if k_ in 'SN' else tuple(range(len(vs)))[::-1]], DARK)
    NF.prism([(TY0 + m_ - 0.15, z0 + 3.7), (TY1 - m_ + 0.15, z0 + 3.7), (TCY, z0 + 5.4)], TX0 + m_ - 0.15, TX1 - m_ + 0.15, '#8f8a80', axis='x')
    NF.build('church_1920s')
CV.build('convent')
CH.build('church')

# ================================================================ the hero bell and the other two, on their headstocks
BELLS = {}
HEAD = {}
BEAM_Z = BF + ASPR - 0.18                                      # the headstock's axis, set into the jambs under the springing
BEAM_W, BEAM_H = 0.24, 0.28
# round 2: the hero (key 'S' kept for the code) hangs in the EAST arch, toward the sea and the dawn sun, so the slip pulls
# straight back across the room and out of the open west arch, looking east the whole way (co3 layout on the way out);
# b1889 moved to the south arch
ARCH = {'S': ('b1895', (TX1 - WT / 2, TCY), -90.0), 'E': ('b1889', (TCX, TY0 + WT / 2), 180.0),
        'N': ('b1853', (TCX, TY1 - WT / 2), 0.0)}
WOOD = MB()


def headstock(name, c, yaw, beam_len, bell_key=None, rope_to=None, lever=True, wood_col=HARDWOOD):
    """an empty on the headstock's axis (rotates about its local x); the beam, straps and lever ride on it"""
    hs = empty(name, c)
    hs.rotation_euler = (0.0, 0.0, math.radians(yaw))
    mb = MB()
    mb.box(-beam_len / 2, -BEAM_W / 2, -BEAM_H / 2, beam_len / 2, BEAM_W / 2, BEAM_H / 2, wood_col)
    for s_ in (-1, 1):                                         # iron gudgeons where it turns in the stone
        mb.cyl((s_ * beam_len / 2, 0, 0), (s_ * (beam_len / 2 + 0.06), 0, 0), 0.05, 0.05, '#2e2925', n=8)
    info = None
    if bell_key:
        info = BL['build_bell'](bell_key, (0, 0, 0), name=name + '_bell')
        info['pivot'].parent = hs
        info['pivot'].location = (0, 0, -BEAM_H / 2)
        top_r = BL['SPECS'][bell_key]['mouth'] * 0.25
        for s_ in (-1, 1):                                     # iron straps over the beam and down through the canons
            x = s_ * top_r * 0.55
            mb.box(x - 0.025, -BEAM_W / 2 - 0.012, -BEAM_H / 2 - info['crown_h'] * 0.75, x + 0.025, -BEAM_W / 2, BEAM_H / 2 + 0.012, '#34302b')
            mb.box(x - 0.025, BEAM_W / 2, -BEAM_H / 2 - info['crown_h'] * 0.75, x + 0.025, BEAM_W / 2 + 0.012, BEAM_H / 2 + 0.012, '#34302b')
            mb.box(x - 0.025, -BEAM_W / 2 - 0.012, BEAM_H / 2, x + 0.025, BEAM_W / 2 + 0.012, BEAM_H / 2 + 0.014, '#34302b')
            for yy in (-BEAM_W / 2 - 0.02, BEAM_W / 2 + 0.02):
                mb.cyl((x, yy, BEAM_H * 0.15), (x, yy * 1.0 + (0.018 if yy > 0 else -0.018), BEAM_H * 0.15), 0.018, 0.018, '#25211d', n=6)   # bolt heads
        if lever:                                              # the lever arm the rope pulls, out over the room side
            mb.obox((beam_len * 0.36, -BEAM_W / 2 - 0.22, 0.0), (0.065, 0.25, 0.07), 0.0, wood_col)   # (round 2: heavier)
            mb.cyl((beam_len * 0.36, -BEAM_W / 2 - 0.4, -0.075), (beam_len * 0.36, -BEAM_W / 2 - 0.4, 0.075), 0.03, 0.03, '#2e2925', n=6)
    ob = mb.build(name + '_beam')
    ob.parent = hs
    return hs, info


SWING = {}
if not E2018:
    for side, (key, (x, y), yaw) in ARCH.items():
        L = AW + 0.5
        if EMPTY and not (CH10 and side == 'S' and CAM10 in ('lower10', 'crackR')):   # (ch 10 B7: b1895 still hangs)
            hs, info = headstock(f'head_{side}', (x, y, BEAM_Z), yaw, L, None, lever=True, wood_col='#3b2b20')
        else:
            hs, info = headstock(f'head_{side}', (x, y, BEAM_Z), yaw, L, key)
            BELLS[side] = info
        HEAD[side] = hs
    # ropes from the levers down through the floor holes (1901 with bells); cut straps and a cut rope (empty)
    ROPES = MB()
    ROPE_SPECS = []                                           # (side, lever tip in headstock space, floor point): soft ropes built after the swing
    for side, hs in HEAD.items():
        M = Matrix.Translation(hs.location) @ Matrix.Rotation(hs.rotation_euler.z, 4, 'Z')   # (matrix_world is not evaluated yet)
        top = M @ Vector(((AW + 0.5) * 0.36, -BEAM_W / 2 - 0.38, 0.0))
        bot = Vector((top.x, top.y, BF + 0.0))
        bot = Vector((min(max(bot.x, IX0 + 0.3), IX1 - 0.3), min(max(bot.y, IY0 + 0.3), IY1 - 0.3), BF))
        FLOOR_HOLE = [(bot.x + 0.14 * math.cos(6.283 * k / 10), bot.y + 0.14 * math.sin(6.283 * k / 10), BF + 0.024) for k in range(10)]
        ROPES.poly(FLOOR_HOLE, [tuple(range(10))], '#1f1a16')
        if EMPTY:
            # round 2: thick hemp cut short, frayed at the cut (a splay of loose strands), swaying a little (soft rope below)
            ROPE_SPECS.append((side, Vector(((AW + 0.5) * 0.36, -BEAM_W / 2 - 0.38, 0.0)), None))
            for s_ in (-1, 1):                                                                 # the straps, bent and empty
                p = M @ Vector((s_ * 0.08, -BEAM_W / 2 - 0.01, -BEAM_H / 2))
                ROPES.obox(p + Vector((0, 0, -0.17)), (0.022, 0.006, 0.17), math.degrees(hs.rotation_euler.z), '#34302b', rx=s_ * 8)
        else:
            ROPE_SPECS.append((side, Vector(((AW + 0.5) * 0.36, -BEAM_W / 2 - 0.38, 0.0)), bot + Vector((0, 0, -0.05))))
    ROPES.build('ropes')

# ================================================================ the square: tribunal, huts, tables, tent, flagpole, canoes
TR = MB()
if not E2018:
    X0, X1, Y0, Y1 = -15.0, 3.0, 18.0, 26.0
    TR.box(X0, Y0, 0.0, X1, Y1, 8.2, PLASTER)
    TR.box(X0 - 0.15, Y0 - 0.15, 4.0, X1 + 0.15, Y1 + 0.15, 4.35, PLASTER_DK)
    TR.box(X0 - 0.2, Y0 - 0.2, 8.2, X1 + 0.2, Y1 + 0.2, 8.6, PLASTER_DK)
    TR.prism([(-8.6, 8.6), (-4.4, 8.6), (-4.6, 9.4), (-6.0, 10.2), (-7.4, 9.4)], Y0 - 0.2, Y0 + 0.4, PLASTER_DK)   # the pediment
    for k in range(6):                                        # the arcades (dark arches), ground and upper storeys
        cx_ = X0 + 1.5 + k * 3.0
        for z0, zs, rad in ((0.0, 2.5, 1.0), (4.6, 6.3, 0.85)):
            arc = [(cx_ - rad, z0), (cx_ + rad, z0)] + [(cx_ + rad * math.cos(math.pi * j / 8), zs + rad * math.sin(math.pi * j / 8)) for j in range(9)]
            TR.prism(arc, Y0 - 0.05, Y0 + 0.02, '#4a4038')
    for k in range(10):                                       # broken plaster showing stone (poor repair)
        x, z = rr.uniform(X0 + 0.5, X1 - 1.5), rr.uniform(0.5, 7.4)
        TR.box(x, Y0 - 0.03, z, x + rr.uniform(0.4, 1.4), Y0 - 0.01, z + rr.uniform(0.3, 0.8), STONE_DK)
    TR.box(X0 + 0.3, Y0 + 0.3, 8.2, X1 - 0.3, Y1 - 0.3, 8.3, '#8a7f70')
    # the mess tent behind the tribunal, and a second tent
    for k, (x, y) in enumerate(((-6.0, 33.0), (-16.0, 34.0))):
        L_, W_, Hh = 6.0, 4.0, 3.0
        TR.prism([(x - W_ / 2, 0.0), (x + W_ / 2, 0.0), (x + W_ / 2, 1.3), (x, Hh), (x - W_ / 2, 1.3)], y - L_ / 2, y + L_ / 2, CANVAS)
        TR.cyl((x, y - L_ / 2 - 0.1, 0), (x, y - L_ / 2 - 0.1, Hh + 0.4), 0.05, 0.05, TIMBER_DK)
    # the flagpole mid-square
    FPX, FPY, FPH = -4.0, 0.0, 12.5
    TR.cyl((FPX, FPY, 0.0), (FPX, FPY, FPH), 0.09, 0.05, '#ddd8cc', n=8)
    TR.box(FPX - 0.5, FPY - 0.5, 0.0, FPX + 0.5, FPY + 0.5, 0.3, STONE_LT)
    TR.cyl((FPX, FPY, FPH), (FPX, FPY, FPH + 0.14), 0.1, 0.1, '#c7a64a', n=8)
    # rifles stacked by the tribunal door (plate co6)
    for k in range(3):
        a = math.radians(120 * k)
        TR.cyl((-6.0 + 0.5 * math.cos(a), 15.5 + 0.5 * math.sin(a), 0.0), (-6.0, 15.5, 1.35), 0.025, 0.02, '#4a3a2c', n=5)
    # outrigger canoes on the beach
    for k in range(9):
        x, y, a = rr.uniform(64, 70), rr.uniform(-60, 60), rr.uniform(-20, 20)
        if abs(y) < 4:
            continue
        z = -0.02 - (x - 64) * 0.058 + 0.15
        TR.obox((x, y, z), (0.35, 3.4, 0.22), a, '#5a4632')
        TR.obox((x, y, z + 0.2), (0.27, 3.2, 0.03), a, '#3a2f24')
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        for s_ in (-1, 1):
            off = Vector((ca, sa, 0)) * 1.4 * s_
            TR.obox((x + off.x, y + off.y, z - 0.05), (0.08, 2.6, 0.06), a, BAMBOO)
            for j in (-1, 1):
                p = Vector((x, y, z + 0.2)) + Vector((-sa, ca, 0)) * 1.4 * j
                TR.cyl(p, p + off, 0.03, 0.03, BAMBOO, n=4)
    # a bamboo fence along the square's west edge (plate co2)
    for k in range(60):
        y = -26 + k * 0.9
        TR.cyl((-38.0, y, 0), (-38.0, y, 1.6 + rr.uniform(-0.15, 0.1)), 0.06, 0.05, BAMBOO, n=5)
    TR.box(-38.06, -26, 0.9, -37.94, 27, 0.98, BAMBOO)
TR.build('square_buildings')

# nipa huts on stilts, mess benches and tables under them and beside
HUT = MB()
TABLES = []


def nipa_hut(x, y, yaw, w=4.2, d=4.6, fl=1.9, seed=0):
    r_ = random.Random(seed)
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
        for t in (0.33, 0.66):                                # the bamboo frame on the walls
            HUT.cyl(T(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, fl + 0.12),
                    T(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, fl + 0.12 + ww), 0.045, 0.045, BAMBOO, n=4)
    # a door and window on the front (-y local)
    HUT.poly([T(-0.5, -d / 2 - 0.02, fl + 0.15), T(0.4, -d / 2 - 0.02, fl + 0.15), T(0.4, -d / 2 - 0.02, fl + 1.9), T(-0.5, -d / 2 - 0.02, fl + 1.9)], [(0, 1, 2, 3)], '#2f2720')
    HUT.poly([T(1.0, -d / 2 - 0.02, fl + 0.9), T(1.7, -d / 2 - 0.02, fl + 0.9), T(1.7, -d / 2 - 0.02, fl + 1.6), T(1.0, -d / 2 - 0.02, fl + 1.6)], [(0, 1, 2, 3)], '#2f2720')
    # a ladder
    for s_ in (-0.3, 0.3):
        HUT.cyl(T(s_ - 0.05, -d / 2 - 1.3, 0.0), T(s_ - 0.05, -d / 2 - 0.1, fl + 0.1), 0.04, 0.04, BAMBOO, n=4)
    for k in range(6):
        t = (k + 0.5) / 6
        HUT.cyl(T(-0.35, -d / 2 - 1.3 + 1.2 * t, fl * t), T(0.25, -d / 2 - 1.3 + 1.2 * t, fl * t), 0.03, 0.03, BAMBOO, n=4)
    # the thatched hip roof: layered skirts of thatch with ragged eaves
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
        col = THATCH[(layer + seed) % 3]
        HUT.poly(base + topr, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], col)
        if layer == 0:                                        # the ragged fringe
            for i in range(28):
                s = i / 28
                for (p0, p1) in ((base[0], base[1]), (base[1], base[2]), (base[2], base[3]), (base[3], base[0])):
                    p = Vector(p0).lerp(Vector(p1), s + r_.uniform(0, 0.02))
                    q = Vector(p0).lerp(Vector(p1), s + 1 / 28)
                    dz = r_.uniform(0.15, 0.4)
                    HUT.poly([tuple(p), tuple(q), tuple((p + q) / 2 + Vector((0, 0, -dz)))], [(0, 1, 2), (2, 1, 0)], THATCH[(i + seed) % 3])
    HUT.box(x - 0.05, y - 0.05, zr - 0.02, x + 0.05, y + 0.05, zr + 0.25, TIMBER_DK)
    return T


def mess_table(x, y, yaw, L=2.6, things=True):
    Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    T = lambda px, py, pz: Vector((x, y, 0)) + Rm @ Vector((px, py, pz))
    HUT.obox(T(0, 0, 0.76), (L / 2, 0.42, 0.035), yaw, PLANK)
    for sx in (-1, 1):
        for sy in (-1, 1):
            HUT.obox(T(sx * (L / 2 - 0.15), sy * 0.32, 0.37), (0.04, 0.04, 0.37), yaw, TIMBER)
    for sy in (-1, 1):                                        # benches either side
        HUT.obox(T(0, sy * 0.78, 0.45), (L / 2, 0.16, 0.03), yaw, PLANK)
        for sx in (-1, 1):
            HUT.obox(T(sx * (L / 2 - 0.15), sy * 0.78, 0.22), (0.035, 0.12, 0.22), yaw, TIMBER)
    if things:                                                # tin plates, cups, a coffee pot (plate co6)
        for k in range(5):
            px = -L / 2 + 0.3 + k * (L - 0.6) / 4
            py = 0.22 if k % 2 else -0.22
            HUT.cyl(T(px, py, 0.795), T(px, py, 0.81), 0.11, 0.12, '#a8a8a0', n=10)
            HUT.cyl(T(px + 0.15, py * 0.6, 0.795), T(px + 0.15, py * 0.6, 0.9), 0.04, 0.04, '#8f9296', n=8)
        HUT.cyl(T(0.2, 0.0, 0.795), T(0.2, 0.0, 1.03), 0.08, 0.05, '#5d6268', n=8)
    TABLES.append((x, y, yaw, L))


if not E2018:
    HUTS = [(-23.0, -13.0, 30.0, 11), (-31.0, -1.0, 40.0, 12)]
    for (x, y, yaw, sd) in HUTS:
        nipa_hut(x, y, yaw, seed=sd)
        mess_table(x, y, yaw + 90, L=2.6)                     # under the house, between the stilts
    for (x, y, yaw) in ((-18.5, -18.0, 32.0), (-14.5, -15.5, 32.0), (-17.0, -12.0, 28.0), (-12.5, -10.0, 30.0)):
        mess_table(x, y, yaw, L=3.2)
HUT.build('huts_tables')

# ================================================================ 2018: the covered court, the frame, chairs, houses, wires
if E2018:
    CT = MB()
    CX0, CX1, CY0, CY1 = -26.0, 4.0, -12.0, 12.0
    CT.box(CX0, CY0, 0.0, CX1, CY1, 0.12, CONC)
    for x in (CX0 + 0.3, -16.0, -6.0, CX1 - 0.3):           # columns, white with a blue-grey base band (plate co1)
        for y in (CY0, CY1):
            CT.box(x - 0.3, y - 0.3, 0.12, x + 0.3, y + 0.3, 6.5, WHITE_COL)
            CT.box(x - 0.31, y - 0.31, 0.12, x + 0.31, y + 0.31, 1.0, '#5f7787')
    # the arched steel roof: trusses across y on each column line, purlins along x, corrugated sheets
    NARC = 18

    def arc_z(y):
        t = (y - CY0) / (CY1 - CY0)
        return 6.5 + 3.4 * math.sin(math.pi * t)
    for x in (CX0 + 0.3, -21.0, -16.0, -11.0, -6.0, -1.0, CX1 - 0.3):
        for k in range(NARC):
            y0, y1 = CY0 + (CY1 - CY0) * k / NARC, CY0 + (CY1 - CY0) * (k + 1) / NARC
            CT.cyl((x, y0, arc_z(y0)), (x, y1, arc_z(y1)), 0.07, 0.07, STEEL, n=4)
            CT.cyl((x, y0, arc_z(y0) - 0.6), (x, y1, arc_z(y1) - 0.6), 0.05, 0.05, STEEL, n=4)
            CT.cyl((x, y0, arc_z(y0)), (x, y1, arc_z(y1) - 0.6), 0.03, 0.03, STEEL, n=4)
    for k in range(NARC + 1):
        y = CY0 + (CY1 - CY0) * k / NARC
        CT.cyl((CX0 - 0.6, y, arc_z(y) + 0.08), (CX1 + 0.6, y, arc_z(y) + 0.08), 0.04, 0.04, STEEL, n=4)
    for k in range(NARC):
        y0, y1 = CY0 + (CY1 - CY0) * k / NARC - 0.3 * (k == 0), CY0 + (CY1 - CY0) * (k + 1) / NARC + 0.3 * (k == NARC - 1)
        for j in range(30):
            x0 = CX0 - 0.6 + (CX1 - CX0 + 1.2) * j / 30
            x1 = x0 + (CX1 - CX0 + 1.2) / 30
            z0_, z1_ = arc_z(min(max(y0, CY0), CY1)) + 0.14, arc_z(min(max(y1, CY0), CY1)) + 0.14
            CT.poly([(x0, y0, z0_), (x1, y0, z0_), (x1, y1, z1_), (x0, y1, z1_)], [(0, 1, 2, 3)], GI if j % 2 else '#9aa0a3')
    # the stage at the west end and its back wall
    CT.box(CX0 + 0.5, -7.0, 0.12, CX0 + 5.0, 7.0, 1.1, CONC_DK)
    CT.box(CX0 - 0.4, -9.0, 0.12, CX0 + 0.5, 9.0, 4.5, CONC)
    CT.build('court')
    # the bell frame: two posts, feet and braces, the crossbeam; the bell low in it
    FR = MB()
    FRX, FRY = -2.0, 0.0
    FRZ = 2.15                                                # the headstock axis
    for s_ in (-1, 1):
        x = FRX + s_ * 0.85
        FR.box(x - 0.09, FRY - 0.09, 0.12, x + 0.09, FRY + 0.09, FRZ + 0.25, HARDWOOD)
        FR.box(x - 0.11, FRY - 0.6, 0.12, x + 0.11, FRY + 0.6, 0.3, HARDWOOD)
        for t in (-1, 1):
            FR.cyl((x, FRY + t * 0.55, 0.3), (x, FRY + t * 0.07, 0.95), 0.05, 0.05, HARDWOOD, n=4)
    FR.box(FRX - 1.0, FRY - 0.11, FRZ + 0.15, FRX + 1.0, FRY + 0.11, FRZ + 0.38, HARDWOOD)
    FR.build('bell_frame')
    # round 2: yaw 0 (the lever points world -y, to the officer at OFF18); the slip still lines up (it is relative to
    # this headstock). The pull rope is a soft rope from the lever to his hands (built after the swing)
    hs, info = headstock('head_2018', (FRX, FRY, FRZ), 0.0, 1.6, 'b1895', lever=True, wood_col=HARDWOOD)
    BELLS['S'] = info
    HEAD['S'] = hs
    OFF18 = Vector((FRX + 0.72, FRY - 1.4, 0.12))
    # monobloc chairs in two blocks, red and blue (plate co1)
    CHA = MB()
    rc = random.Random(2018)

    def chair(x, y, yaw, col):
        Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        T = lambda px, py, pz: tuple(Vector((x, y, 0.12)) + Rm @ Vector((px, py, pz)))
        CHA.obox(T(0, 0, 0.44), (0.22, 0.21, 0.025), yaw, col)
        CHA.obox(T(0, 0.2, 0.68), (0.21, 0.025, 0.22), yaw, col, rx=-8)
        for sx in (-1, 1):
            for sy in (-1, 1):
                CHA.cyl(T(sx * 0.2, sy * 0.19, 0.0), T(sx * 0.18, sy * 0.17, 0.43), 0.025, 0.02, col, n=4)
    for block, x0 in ((0, -19.0), (1, -10.5)):
        for i in range(8):
            for j in range(-6, 7):
                if j == 0:
                    continue
                y = j * 0.62 + (0.4 if j > 0 else -0.4)
                x = x0 + i * 0.85 + rc.uniform(-0.05, 0.05)
                col = rc.choice(('#2f4f9a', '#3a5aa8', '#b43a33', '#a8322e')) if block else rc.choice(('#2f4f9a', '#b43a33', '#3a5aa8'))
                chair(x, y, 90.0 + rc.uniform(-6, 6), col)
    CHA.build('chairs')
    # concrete houses with GI roofs along the road north of the court and beyond the church; power poles and wires
    HS = MB()
    for k, (x, y, w, d, yaw) in enumerate(((8, 22, 6, 5, 0), (16, 30, 7, 5, 0), (-4, 24, 5, 5, 0), (-14, 26, 6, 5, 0), (-24, 24, 5, 6, 0),
                                           (10, -32, 6, 5, 0), (0, -30, 5, 5, 0), (-12, -30, 6, 5, 0), (48, 16, 6, 6, 0), (50, -18, 6, 5, 0),
                                           (-32, 18, 5, 6, 0), (-34, -16, 6, 5, 0))):
        col = rr.choice(('#cfc8b6', '#d8d2c2', '#c4bba5', '#b9c2b5', '#d9cbb0'))
        HS.box(x - w / 2, y - d / 2, 0.0, x + w / 2, y + d / 2, 3.0, col)
        HS.poly([(x - w / 2 - 0.5, y - d / 2 - 0.5, 3.0), (x + w / 2 + 0.5, y - d / 2 - 0.5, 3.0), (x + w / 2 + 0.5, y, 4.2), (x - w / 2 - 0.5, y, 4.2)], [(0, 1, 2, 3)], rr.choice((GI, GI_RED, '#7d8488')))
        HS.poly([(x - w / 2 - 0.5, y + d / 2 + 0.5, 3.0), (x + w / 2 + 0.5, y + d / 2 + 0.5, 3.0), (x + w / 2 + 0.5, y, 4.2), (x - w / 2 - 0.5, y, 4.2)], [(3, 2, 1, 0)], rr.choice((GI, GI_RED, '#7d8488')))
        for s_ in (-1, 1):
            HS.box(x - 0.6 + s_ * w * 0.25, y - d / 2 - 0.02, 1.0, x + 0.6 + s_ * w * 0.25, y - d / 2, 2.0, '#3d3a36')
            HS.box(x - 0.6 + s_ * w * 0.25, y + d / 2, 1.0, x + 0.6 + s_ * w * 0.25, y + d / 2 + 0.02, 2.0, '#3d3a36')
    POLES = [(-30, 15.5), (-14, 15.5), (2, 15.5), (16, 15.5), (32, 15.5), (12, -18), (12, 4)]
    for x, y in POLES:
        HS.cyl((x, y, 0), (x, y, 8.0), 0.13, 0.1, '#8f8a80', n=6)
        HS.box(x - 0.08, y - 0.9, 7.4, x + 0.08, y + 0.9, 7.55, '#5f5a52')
    WIRES = []
    for (a, b) in zip(POLES[:5], POLES[1:5]):
        for off in (-0.8, 0.0, 0.8):
            pts = []
            for k in range(13):
                t = k / 12
                p = Vector((a[0] + (b[0] - a[0]) * t, a[1] + off + (b[1] - a[1]) * t, 7.5 - 0.9 * 4 * t * (1 - t)))
                pts.append(p)
            for p, q in zip(pts, pts[1:]):
                HS.cyl(p, q, 0.012, 0.012, '#26231f', n=3, caps=False)
    for (a, b) in ((POLES[3], POLES[6]), (POLES[6], POLES[5])):
        pts = [Vector((a[0] + (b[0] - a[0]) * k / 12, a[1] + (b[1] - a[1]) * k / 12, 7.5 - 0.9 * 4 * (k / 12) * (1 - k / 12))) for k in range(13)]
        for p, q in zip(pts, pts[1:]):
            HS.cyl(p, q, 0.012, 0.012, '#26231f', n=3, caps=False)
    # the road in front of the church, and a tricycle (motorbike and sidecar) by the road
    HS.poly([(13, -40, 0.01), (17, -40, 0.01), (17, 40, 0.01), (13, 40, 0.01)], [(0, 1, 2, 3)], '#8d8a83')
    tx, ty = 14.5, 8.0
    HS.obox((tx, ty, 0.55), (0.18, 0.75, 0.22), 0, '#9a2f2b')                     # the bike
    HS.obox((tx, ty + 0.2, 0.85), (0.14, 0.3, 0.06), 0, '#2a2622')                 # the seat
    HS.cyl((tx, ty - 0.75, 0.3), (tx, ty - 0.75, 0.31), 0.3, 0.3, '#222222', n=10)
    HS.obox((tx + 0.9, ty, 0.75), (0.55, 0.9, 0.45), 0, '#3f6d8a')                 # the sidecar cab
    HS.obox((tx + 0.9, ty, 1.35), (0.62, 1.0, 0.05), 0, '#c9c4b6')                 # its roof
    for p in ((tx, ty + 0.7), (tx + 1.3, ty - 0.5), (tx + 1.3, ty + 0.5)):
        HS.cyl((p[0] - 0.05, p[1], 0.3), (p[0] + 0.05, p[1], 0.3), 0.3, 0.3, '#222222', n=10)
    HS.build('town_2018')

# ================================================================ life: pigeons, flag, smoke, clouds
PIG = MB()


def pigeon(p, yaw, s=1.0):
    Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    T = lambda px, py, pz: tuple(Vector(p) + Rm @ Vector((px * s, py * s, pz * s)))
    PIG.poly([T(-0.12, 0, 0.06), T(0.0, 0.06, 0.0), T(0.12, 0, 0.08), T(0.0, -0.06, 0.0), T(0.0, 0.0, 0.16)],
             [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)], '#7d7f86')
    PIG.poly([T(0.1, 0, 0.11), T(0.18, 0.035, 0.17), T(0.18, -0.035, 0.17), T(0.2, 0, 0.24)], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)], '#5d6168')
    PIG.poly([T(-0.12, 0.0, 0.06), T(-0.24, 0.05, 0.08), T(-0.24, -0.05, 0.08)], [(0, 1, 2), (2, 1, 0)], '#4f535a')


# (round 2: the low-poly pigeons are replaced by the pigeon cards, placed after the camera rigs)
PIG.build('pigeons')


def flag(name, img, L, H, loc, rot_z=0.0, wave=0.05, phase=0.0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=12, size=1)
    fl = bpy.context.active_object
    fl.name = name
    for v in fl.data.vertices:
        x, y = v.co.x + 0.5, v.co.y + 0.5
        v.co = Vector((x * L, (y - 1.0) * H, 0.0))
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
    b.inputs['Emission Strength'].default_value = 0.25
    fm.use_backface_culling = False
    fl.data.materials.append(fm)
    wv = fl.modifiers.new('wave', 'WAVE')
    wv.use_x, wv.use_y = True, False
    wv.height, wv.width, wv.speed, wv.narrowness = wave * L, L * 0.33, 0.05 * L, 1.0
    wv.start_position_x = -0.3 * L
    fl.location = loc
    fl.rotation_euler = (math.pi / 2, 0, rot_z)
    for f in KF:
        wv.time_offset = phase + TQ[f] * 30.0
        wv.keyframe_insert('time_offset', frame=f)
    _const(fl)
    return fl


FXG = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FXG)
if not E2018:
    US_IMG = bpy.data.images.load(os.path.join(EP1, 'assets', 'us_flag_45.png'))
    FL_L = 2.2
    flag('us_flag', US_IMG, FL_L, FL_L * US_IMG.size[1] / max(1, US_IMG.size[0]), (FPX + 0.05, FPY, FPH - 0.05), math.radians(-160), wave=0.06, phase=4.0)
CLOUD = {'evening': ('#f3b88e', '#7f7896'), 'dawn': ('#fbe7cc', '#b7b2b8'), 'grey': ('#d9d9d6', '#9c9c9c'), 'day': ('#f4f1e8', '#c4c6c4'), 'afternoon': ('#f8e6c6', '#b9b2a6'), 'hot': ('#fbf6ea', '#d2cfc6')}[LOOK_]
cm = FXG['soft_mat']('cloud', CLOUD[0], CLOUD[1], shadows=False)
FXG['bank']('cloudbank', (-600, 3400, 520), 9000, cm, seed=3, n=7, height=260)
for k in range(7):
    a = math.radians(rr.uniform(-40, 220))
    FXG['cloud'](f'cloud{k}', (math.cos(a) * 2600, math.sin(a) * 2600, rr.uniform(600, 900)), rr.uniform(450, 850), rr.uniform(110, 190), cm, seed=20 + k)
PLUMES = []
if (E1901 or LOOK_ == 'afternoon') and LOOK_ != 'hot':
    smk = FXG['soft_mat']('smoke', '#e6ddd0', '#a49e95', alpha=0.28, shadows=False)
    for k, (x, y) in enumerate(((-40, -20), (-28, 34), (30, -34), (-46, 10))):     # cooking fires at dawn: thin threads
        PLUMES.append(FXG['Plume'](f'cook{k}', (x, y, 0.4), smk, n=10, r0=0.12, r1=1.0, rise=12.0, drift=(-3.0, 1.0, 0.0), life=9.0, seed=20 + k, sub=1))
    # round 2: the mess fires beside the huts (breakfast frame left, well clear of the tower), thin wisps leaning downwind
    smk_t = FXG['soft_mat']('smoke_thin', '#ece4d8', '#b3ada4', alpha=0.13, shadows=False)
    for k, (x, y) in enumerate(((-24.5, -16.5), (-22.0, -11.5))):
        PLUMES.append(FXG['Plume'](f'mess{k}', (x, y, 0.3), smk_t, n=14, r0=0.06, r1=0.55, rise=7.0, drift=(-2.8, 2.2, 0.0), life=7.0, seed=40 + k, sub=1))
if EMPTY:
    smk = FXG['soft_mat']('smoke', '#8a8680', '#4d4a46', alpha=0.42, shadows=False)
    for k, (x, y, r1) in enumerate(((-40, -40, 9), (-20, 60, 12), (50, 40, 10), (-80, 10, 14), (70, -50, 9), (-10, -70, 8),
                                    (240, 70, 16), (300, -110, 18))):     # (round 2: two far off in the east, thin, seen through the arch)
        PLUMES.append(FXG['Plume'](f'burn{k}', (x, y, 0.5), smk, n=18, r0=1.2, r1=r1, rise=55.0, drift=(-14.0, 4.0, 0.0), life=11.0, seed=60 + k, sub=1))
if EMPTY:
    # round 3: the push ends on the east arch: through it a pale grey overcast with soft cloud shapes (an emissive
    # backdrop far off, so its value is fixed and never blows out to white) and two thin smoke threads far off
    # round 5: the far plume threads (puff discs read as round blobs at the arch) are gone: thin smoke columns are
    # painted into the sky backdrop instead (below), with readable soft grey cloud shapes
    me_ = bpy.data.meshes.new('sky_east')
    X_ = TX1 + 130.0                                              # round 4: 130 m (at 700 m the look's haze washed it white)
    me_.from_pydata([(X_, -400, -40), (X_, 400, -40), (X_, 400, 400), (X_, -400, 400)], [], [(0, 1, 2, 3)])
    sk = bpy.data.objects.new('sky_east', me_)
    sc.collection.objects.link(sk)
    sm_ = bpy.data.materials.new('sky_east')
    sm_.use_nodes = True
    nt = sm_.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = float(os.environ.get('SKYE', '0.42'))
    tc = nt.nodes.new('ShaderNodeTexCoord')

    def _m(op, x, y=None, clamp=False):
        n_ = nt.nodes.new('ShaderNodeMath')
        n_.operation, n_.use_clamp = op, clamp
        for i_, v_ in enumerate((x, y)):
            if v_ is None:
                continue
            if isinstance(v_, (int, float)):
                n_.inputs[i_].default_value = v_
            else:
                nt.links.new(v_, n_.inputs[i_])
        return n_.outputs[0]
    sxyz = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sxyz.inputs[0])
    Y_, Z_ = sxyz.outputs['Y'], sxyz.outputs['Z']
    # round 5: soft grey cloud shapes, stretched sideways (features ~25 x 10 m at 130 m: several in the arch), a pale
    # grey-blue sky between them, lighter toward the horizon
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 1.0, 2.4)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = float(os.environ.get('SKYN', '0.03'))
    nz.inputs['Detail'].default_value = 2.5
    nz.inputs['Roughness'].default_value = 0.45
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = 0.45, 0.58
    cr.color_ramp.elements[0].color = lin('#737a7e')
    cr.color_ramp.elements[1].color = lin('#d9d9d3')
    e2 = cr.color_ramp.elements.new(0.66)
    e2.color = lin('#e6e5df')
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    hz = nt.nodes.new('ShaderNodeMix')
    hz.data_type = 'RGBA'
    hz.inputs[7].default_value = lin('#c9cbc8')
    nt.links.new(_m('SUBTRACT', 1.0, _m('DIVIDE', Z_, 40.0, clamp=True), clamp=True), hz.inputs['Factor'])
    nt.links.new(cr.outputs['Color'], hz.inputs[6])
    # thin smoke columns far off over the town: a gaussian across y, widening and leaning downwind with height, a slow
    # noise wobble, fading out high up
    wob = nt.nodes.new('ShaderNodeTexNoise')
    wob.inputs['Scale'].default_value = 0.025
    wob.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], wob.inputs['Vector'])
    dens = None
    for yc, lean, w0, k0 in ((-21.0, 0.16, 1.5, 0.85), (13.0, 0.12, 1.1, 0.75), (-3.0, 0.2, 0.8, 0.5)):
        d_ = _m('SUBTRACT', _m('SUBTRACT', Y_, yc), _m('MULTIPLY', Z_, lean))
        d_ = _m('SUBTRACT', d_, _m('MULTIPLY', _m('SUBTRACT', wob.outputs['Fac'], 0.5), 9.0))
        w_ = _m('ADD', w0, _m('MULTIPLY', _m('MAXIMUM', Z_, 0.0), 0.06))
        t_ = _m('DIVIDE', d_, w_)
        g_ = _m('EXPONENT', _m('MULTIPLY', _m('MULTIPLY', t_, t_), -1.0))
        fade = _m('SUBTRACT', 1.0, _m('DIVIDE', _m('SUBTRACT', Z_, 60.0), 90.0, clamp=True), clamp=True)
        c_ = _m('MULTIPLY', _m('MULTIPLY', g_, fade), k0)
        dens = c_ if dens is None else _m('MAXIMUM', dens, c_)
    sm = nt.nodes.new('ShaderNodeMix')
    sm.data_type = 'RGBA'
    sm.inputs[7].default_value = lin('#4a4743')
    nt.links.new(dens, sm.inputs['Factor'])
    nt.links.new(hz.outputs[2], sm.inputs[6])
    nt.links.new(sm.outputs[2], em.inputs['Color'])
    nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    me_.materials.append(sm_)
    sk.visible_shadow = False
for pm in PLUMES:
    pm.key(KF, [30.0 + TQ[f] for f in KF])

# ================================================================ 1901_empty: scorch, ash, char on the floor and sills
if EMPTY:
    def scorch_mat():
        m = bpy.data.materials.new('scorch')
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = lin(SOOT)
        b.inputs['Roughness'].default_value = 1.0
        tc = nt.nodes.new('ShaderNodeTexCoord')
        gr = nt.nodes.new('ShaderNodeTexGradient')
        gr.gradient_type = 'QUADRATIC_SPHERE'
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Location'].default_value = (-0.5, -0.5, 0.0)
        mp.inputs['Scale'].default_value = (2.0, 2.0, 2.0)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
        mp2 = nt.nodes.new('ShaderNodeMapping')
        mp2.inputs['Location'].default_value = (-1.0, -1.0, 0.0)
        mp2.inputs['Scale'].default_value = (2.0, 2.0, 1.0)
        nt.links.new(tc.outputs['UV'], mp2.inputs['Vector'])
        nt.links.new(mp2.outputs['Vector'], gr.inputs['Vector'])
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 4.0
        nz.inputs['Detail'].default_value = 6.0
        st = nt.nodes.new('ShaderNodeMapping')
        st.inputs['Scale'].default_value = (3.0, 0.6, 1.0)
        nt.links.new(tc.outputs['UV'], st.inputs['Vector'])
        nt.links.new(st.outputs['Vector'], nz.inputs['Vector'])
        mu = nt.nodes.new('ShaderNodeMath')
        mu.operation = 'MULTIPLY'
        nt.links.new(gr.outputs['Fac'], mu.inputs[0])
        nt.links.new(nz.outputs['Fac'], mu.inputs[1])
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.08, 0.45
        nt.links.new(mu.outputs[0], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], b.inputs['Alpha'])
        m.blend_method = 'BLEND'
        m.shadow_method = 'NONE'
        m.show_transparent_back = False
        return m
    SCM = scorch_mat()

    def scorch(c, u, w, h, name, n_in):
        """a soot plane on a wall face: centre c, along u, w x h, pushed off the wall by n_in"""
        c, u = Vector(c), Vector(u)
        vs = [c - u * w / 2 + Vector((0, 0, -h * 0.35)), c + u * w / 2 + Vector((0, 0, -h * 0.35)), c + u * w / 2 + Vector((0, 0, h * 0.65)), c - u * w / 2 + Vector((0, 0, h * 0.65))]
        vs = [v + Vector(n_in) * 0.012 for v in vs]
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in vs], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new()
        for i, l in enumerate(me.loops):
            uv.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        me.materials.append(SCM)
    k_ = 0
    # round 2: soot as vertical STREAKS rising from the arch crowns to the ceiling and climbing the jambs (co4), not blotches
    def streak_mat(name, climb=False):
        """round 3: bolder, less ruled soot streaks: two widths of streak (noise stretched up the wall at two scales), the
        streak lines wobbling sideways, each streak tapering (thinner and fainter away from the source: up from an arch
        crown, down from the top of a jamb) and its own opacity (a slow noise across the wall)"""
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        b.inputs['Roughness'].default_value = 1.0
        L_ = nt.links.new

        def node(t, **kw):
            n_ = nt.nodes.new(t)
            for k, v in kw.items():
                setattr(n_, k, v)
            return n_

        def math_(op, a=None, b_=None, clamp=False):
            n_ = node('ShaderNodeMath', operation=op, use_clamp=clamp)
            for i, x in enumerate((a, b_)):
                if x is None:
                    continue
                if isinstance(x, (int, float)):
                    n_.inputs[i].default_value = x
                else:
                    L_(x, n_.inputs[i])
            return n_.outputs[0]
        tc = node('ShaderNodeTexCoord')
        sx = node('ShaderNodeSeparateXYZ')
        L_(tc.outputs['UV'], sx.inputs[0])
        u, v = sx.outputs[0], sx.outputs[1]
        # the wobble: u shifted by a slow noise of (u, v)
        mw = node('ShaderNodeMapping')
        mw.inputs['Scale'].default_value = (3.0, 1.6, 1.0)
        L_(tc.outputs['UV'], mw.inputs['Vector'])
        nw = node('ShaderNodeTexNoise')
        nw.inputs['Scale'].default_value = 1.0
        nw.inputs['Detail'].default_value = 1.0
        L_(mw.outputs['Vector'], nw.inputs['Vector'])
        uw = math_('ADD', u, math_('MULTIPLY', math_('SUBTRACT', nw.outputs['Fac'], 0.5), 0.07))
        cmb = node('ShaderNodeCombineXYZ')
        L_(uw, cmb.inputs[0])
        L_(v, cmb.inputs[1])
        # taper: 0 at the source, 1 far from it
        far = v if not climb else math_('SUBTRACT', 1.0, v)
        lo = math_('ADD', 0.34, math_('MULTIPLY', far, 0.2))
        hi = math_('ADD', lo, 0.17)

        def streaks(sxu, sxv, seed_off):
            mp = node('ShaderNodeMapping')
            mp.inputs['Scale'].default_value = (sxu, sxv, 1.0)
            mp.inputs['Location'].default_value = (seed_off, 0.0, seed_off * 0.37)
            L_(cmb.outputs[0], mp.inputs['Vector'])
            nz = node('ShaderNodeTexNoise')
            nz.inputs['Scale'].default_value = 1.0
            nz.inputs['Detail'].default_value = 3.0
            nz.inputs['Roughness'].default_value = 0.55
            L_(mp.outputs['Vector'], nz.inputs['Vector'])
            mr = node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
            L_(nz.outputs['Fac'], mr.inputs['Value'])
            L_(lo, mr.inputs['From Min'])
            L_(hi, mr.inputs['From Max'])
            return mr.outputs['Result']
        s_ = math_('MAXIMUM', streaks(30.0, 1.0, 0.0), math_('MULTIPLY', streaks(11.0, 0.7, 5.3), 0.9))
        # each streak's own opacity (a noise across the wall only)
        mo = node('ShaderNodeMapping')
        mo.inputs['Scale'].default_value = (8.0, 0.05, 1.0)
        L_(cmb.outputs[0], mo.inputs['Vector'])
        no = node('ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = 1.0
        no.inputs['Detail'].default_value = 0.0
        L_(mo.outputs['Vector'], no.inputs['Vector'])
        op = node('ShaderNodeMapRange')
        op.inputs['From Min'].default_value, op.inputs['From Max'].default_value = 0.3, 0.7
        op.inputs['To Min'].default_value, op.inputs['To Max'].default_value = 0.45, 1.0
        L_(no.outputs['Fac'], op.inputs['Value'])
        # fade toward the far end and the plane's sides
        fade = math_('POWER', math_('SUBTRACT', 1.0, far, clamp=True), 0.7)
        side = math_('POWER', math_('SINE', math_('MULTIPLY', u, math.pi)), 0.45)
        a_ = math_('MULTIPLY', math_('MULTIPLY', s_, op.outputs['Result']), math_('MULTIPLY', fade, side))
        a_ = math_('MULTIPLY', a_, 1.0, clamp=True)
        L_(a_, b.inputs['Alpha'])
        b.inputs['Base Color'].default_value = lin('#14110d')
        m.blend_method, m.shadow_method, m.show_transparent_back = 'BLEND', 'NONE', False
        return m
    SM_RISE, SM_CLIMB = streak_mat('soot_rise'), streak_mat('soot_climb', climb=True)

    def soot(name, o, u, n, a0, a1, z0, z1, m):
        P_ = lambda a, z: tuple(o + u * a + n * (WT + 0.01) + Vector((0, 0, z)))
        me = bpy.data.meshes.new(name)
        me.from_pydata([P_(a0, z0), P_(a1, z0), P_(a1, z1), P_(a0, z1)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new()
        for i, l in enumerate(me.loops):
            uv.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        me.materials.append(m)
    ZTOP = ASPR + AW / 2
    for side, (o, u, n) in walls.items():
        o, u, n = Vector(o), Vector(u), Vector(n)
        soot(f'soot_top_{side}', o, u, n, au0 - 0.55, au0 + AW + 0.55, BF * 0 + ZTOP, BH, SM_RISE)
        soot(f'soot_jl_{side}', o, u, n, au0 - 0.5, au0, ASILL + 0.15, ZTOP + 0.02, SM_CLIMB)
        soot(f'soot_jr_{side}', o, u, n, au0 + AW, au0 + AW + 0.5, ASILL + 0.15, ZTOP + 0.02, SM_CLIMB)
    scorch((TCX, TCY, BF + 0.03), (1, 0, 0), 3.4, 3.4, 'scorch_floor', (0, 0, 1))
    bpy.data.objects['scorch_floor'].rotation_euler = (0, 0, 0)
    me = bpy.data.objects['scorch_floor'].data
    for v in me.vertices:                                     # lay it flat on the floor
        v.co = Vector((v.co.x, TCY + (v.co.z - (BF + 0.03)) - 0.3, BF + 0.035))
    ash = [Lumps(), Lumps(), Lumps()]
    ra = random.Random(77)
    for k in range(700):                                     # ash and char on the floor, drifted toward the walls
        x, y = ra.uniform(IX0 + 0.05, IX1 - 0.05), ra.uniform(IY0 + 0.05, IY1 - 0.05)
        if ra.random() < 0.4 and abs(x - TCX) < 1.0 and abs(y - TCY) < 1.0:
            continue
        r = ra.uniform(0.012, 0.05)
        ash[k % 3].add((x, y, BF + 0.02), r, (1.3, 1.0, 0.45), seed=k, sub=0)
    for side, (o, u, n) in walls.items():                    # and on the sills
        o, u, n = Vector(o), Vector(u), Vector(n)
        for k in range(70):
            p = o + u * (au0 + ra.uniform(0.05, AW - 0.05)) + n * ra.uniform(0.05, WT - 0.05) + Vector((0, 0, ASILL + 0.01))
            ash[k % 3].add(tuple(p), ra.uniform(0.012, 0.04), (1.3, 1.0, 0.45), seed=5000 + k, sub=0)
    for k, (x, y) in enumerate(((IX0 + 0.25, IY0 + 0.25), (IX1 - 0.25, IY0 + 0.25), (IX1 - 0.25, IY1 - 0.25), (IX0 + 0.25, IY1 - 0.25))):
        for j in range(9):                                      # round 2: ash drifted into the corners
            ash[j % 3].add((x + ra.uniform(-0.3, 0.3) * (1 if x < TCX else -1) * 0 + ra.uniform(-0.22, 0.22), y + ra.uniform(-0.22, 0.22), BF + 0.0),
                           ra.uniform(0.12, 0.3), (1.4, 1.2, 0.28), seed=9000 + 10 * k + j, sub=1, jit=0.3)
    for k, c in enumerate((ASH, CHAR, '#5a5650')):
        ash[k].build(f'ash{k}', c)
    CHB = MB()
    for k in range(16):                                      # charred sticks and a fallen piece of ceiling plank
        x, y = ra.uniform(IX0 + 0.3, IX1 - 0.3), ra.uniform(IY0 + 0.3, IY1 - 0.3)
        CHB.obox((x, y, BF + 0.05), (ra.uniform(0.15, 0.45), 0.03, 0.025), ra.uniform(0, 180), CHAR)
    CHB.obox((IX0 + 1.2, IY0 + 1.6, BF + 0.08), (0.9, 0.11, 0.03), 30, '#3a2b20', rx=6)
    CHB.build('char')

# ================================================================ people (cards): soldiers at breakfast; the 2018 crowd
C_ = P['COSTUMES']
BLUE_SHIRT, KERSEY, LEGGING, DRAB = '#27324b', '#8ea2b9', '#b79f6f', '#8a7a5f'


def campaign_crown():
    return P['capped']([P['R0'], P['scaled'](P['R0'], 0.92, P['C0'], 0.34), P['scaled'](P['R0'], 0.6, P['C0'], 0.5)])


US_PARTS = [('legL', 'LeftLeg', lambda: P['legging']('Left'), LEGGING), ('legR', 'RightLeg', lambda: P['legging']('Right'), LEGGING),
            ('belt', 'Hips', lambda: P['band'](P['ZW'] - 0.05, 0.2), '#5b6672'),
            ('crown', 'Head', campaign_crown, DRAB), ('brim', 'Head', lambda: P['boater_brim'](1.5), DRAB)]
C_['us_infantry98'] = dict(coat=BLUE_SHIRT, skin='#d6ae8a', hair=DRAB, legs=KERSEY, shoes='#3a2f26', parts=US_PARTS)
SKIRT = lambda: P['skirt'](0.42, 1.0)
C_['ph_man'] = dict(coat='#ece6d6', skin='#9a6f4e', hair='#2a2420', legs='#d9d2c0', shoes='#9a6f4e', parts=[])
C_['ph_woman'] = dict(coat='#efe8d6', skin='#9a6f4e', hair='#2a2420', legs='#7a4f5a', shoes='#9a6f4e', parts=[('dress', 'Hips', SKIRT, '#7a4f5a')])
C_['ph_child'] = dict(coat='#e6dcc4', skin='#9a6f4e', hair='#2a2420', legs='#b9ae94', shoes='#9a6f4e', parts=[])
PH = {'ph_man': 1.70, 'ph_woman': 1.60, 'ph_child': 1.25, 'us_infantry98': 1.72}
PEOPLE = []
MISSING = []


def stander(name, costume, x, y, face, k=0.0, z=0.0, size=1.0, pose=None):
    root, arm = person(name, costume, (x, y, z), -face)
    s_ = PH.get(costume, 1.7) / 1.7 * size
    root.scale = tuple(v * s_ for v in root.scale)
    stand(arm, max(NK, 2), pose=pose, k=k)
    PEOPLE.append((name, root, arm))
    return root


def life(name, breath=None, roll=None, beats=None):
    r_ = random.Random(zlib.crc32(name.encode()))
    rule = POSE.setdefault(name, {})
    rule['breath'] = breath or (r_.uniform(0.005, 0.01), r_.uniform(3.4, 5.0), r_.uniform(0, 6.28))
    if roll is not False:
        rule['roll'] = roll or (r_.uniform(0.4, 1.0), r_.uniform(4.5, 7.5), r_.uniform(0, 6.28))
    if beats:
        rule['beats'] = beats


# round 2: the Ep 3 card sets (us_c9 at breakfast, the 2018 crowd ph18_man / ph18_woman, officer18 on the rope)
C_['us_c9'] = dict(C_['us_infantry98'])
C_['ph18_man'] = dict(coat='#cfe0ea', skin='#9a6f4e', hair='#2a2420', legs='#3a4f78', shoes='#2a2622', parts=[])
C_['ph18_woman'] = dict(coat='#f2efe6', skin='#9a6f4e', hair='#2a2420', legs='#262f52', shoes='#c9b48e', parts=[('dress', 'Hips', SKIRT, '#262f52')])
C_['officer18'] = dict(coat='#dfe6ec', skin='#9a6f4e', hair='#2a2420', legs='#1f2c44', shoes='#151515', parts=[])
PH.update({'us_c9': 1.72, 'ph18_man': 1.67, 'ph18_woman': 1.56, 'officer18': 1.72})
BK_CAM = Vector((-38.0, -28.0, 1.5))                          # the breakfast camera (shot 4; rig below)
BK_AIM = Vector((10.0, -4.5, 5.2))
CROWD = []                                                    # 2018: (name, kind, position, facing deg) for the pose pass
if not E2018 and not EMPTY and not (CH10 and LOOK_ == 'hot'):
    # soldiers SEATED at the mess benches (us_c9 pa / pb cells), most with their backs to the breakfast camera; a few
    # across the table in profile (drinking); a couple standing. One (soldier_look) lowers his cup and looks up at the
    # tower on "The bell is a signal" (pb1 cup at lips > pb2 lowered > pb3 head up)
    rp = random.Random(645)
    n_ = 0
    LOOK_AT = None
    for ti, (x, y, yaw, L) in enumerate(TABLES):
        Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        near = 1 if (Rm @ Vector((0, 1, 0))).dot(BK_CAM - Vector((x, y, 0))) > 0 else -1
        seats = [(near, t_) for t_ in ((-0.3, 0.05, 0.36) if L > 3 else (-0.22, 0.22))] + [(-near, rp.uniform(-0.3, 0.3))]
        for si, (sy, px) in enumerate(seats):
            p = Vector((x, y, 0)) + Rm @ Vector((px * L, sy * 0.8, 0))
            face = (-yaw + (180 if sy > 0 else 0)) % 360       # toward the table (compass bearings run clockwise)
            nm = f'soldier{n_}'
            stander(nm, 'us_c9', p.x, p.y, face, k=rp.uniform(0, 4))
            life(nm, roll=False)
            if sy == near:
                POSE[nm]['cell'] = rp.choice(('pa1', 'pa1', 'pa3', 'pb1', 'pa3'))
                POSE[nm]['flip'] = rp.random() < 0.5
                if ti == 2 and si == 1:                        # the look-up (frames: COLD_OPEN_SHOTS shot 4, on the line)
                    POSE[nm].update(cell='pb1', flip=False, beats=[(78, 98, {'cell': 'pb2'}), (98, 10 ** 6, {'cell': 'pb3'})])
                    if CAM10 == 'breakfast10':                 # (ch 10 B4: the cup comes down at 240, he looks up at 260)
                        POSE[nm]['beats'] = [(264, 284, {'cell': 'pb2'}), (284, 10 ** 6, {'cell': 'pb3'})]
                    LOOK_AT = nm
            else:
                POSE[nm]['cell'] = 'pa2'
                POSE[nm]['flip'] = 'face'
            n_ += 1
    for k, (x, y, face, cell) in enumerate(((-21.0, -15.5, 40, 'pc3'), (-15.2, -19.6, 200, 'pc1'), (-9.5, -13.0, 60, 'tb1'))):
        nm = f'soldier_st{k}'
        stander(nm, 'us_c9', x, y, face, k=k)
        life(nm)
        POSE[nm]['cell'] = cell
        POSE[nm]['flip'] = 'face'
    # the soft foreground soldier: shoulder and hat at frame left, his back to us, looking across the square too
    fg = BK_CAM + (Matrix.Rotation(math.radians(19.0), 3, 'Z') @ (BK_AIM - BK_CAM).normalized()) * 1.6 - Vector((0, 0, 0))
    stander('soldier_fg', 'us_c9', fg.x, fg.y, 90 - math.degrees(math.atan2(BK_AIM.y - BK_CAM.y, BK_AIM.x - BK_CAM.x)) - 10, k=0.5)
    life('soldier_fg', roll=(0.25, 6.0, 0.0))
    POSE['soldier_fg']['cell'] = 'tb2'                         # (full back: tb1 turned his face to us)
    POSE['soldier_fg']['flip'] = False
    print('BALANGIGA soldiers', n_, 'seated; look-up', LOOK_AT, flush=True)
    if CAM10 == 'breakfast10':                                  # (B4: two other seated men stop moving at 244 and 250)
        _still = [nm for nm in POSE if nm.startswith('soldier') and nm[7:].isdigit() and nm != LOOK_AT][:2]
        for nm, f_ in zip(_still, (268, 274)):
            POSE[nm]['beats'] = list(POSE[nm].get('beats', [])) + [(f_, 10 ** 6, {'breath': (0.0, 1.0, 0.0), 'roll': (0.0, 1.0, 0.0)})]
        print('BALANGIGA ch10 B4 still at 244/250:', _still, flush=True)
if E2018 and not CH15:
    # the 2018 crowd: 60-100 cards packed between and behind the chair rows and round the frame, everyone facing the bell
    # (nobody looks at the camera). Poses are assigned after the cameras (crowd_poses): phones up, applauding, hand on
    # chest, seated on the chairs nearest the bell; mirrors for variety. A clear lane down the aisle to the bell (x -8..-2.6)
    rp = random.Random(2018)
    pts = []

    def free(x, y, r=0.5):
        return all((x - a) ** 2 + (y - b) ** 2 > r * r for a, b in pts)
    # seated on the chairs of the forward block (x -10.5..-4.5), the rows nearest the bell
    for i in range(2, 8):
        for j in range(-6, 7):
            if j == 0:
                continue
            x, y = -10.5 + i * 0.85, j * 0.62 + (0.4 if j > 0 else -0.4)
            r_ = rp.random()
            if r_ < 0.3:                                       # a man seated on the chair
                pts.append((x, y))
                CROWD.append((f'seat{len(CROWD)}', 'ph18_man_seated', x - 0.05, y, 90.0 + rp.uniform(-8, 8)))
            elif r_ < 0.62:                                    # standing in the gap between this row and the next
                pts.append((x + 0.42, y))
                CROWD.append((f'row{len(CROWD)}', rp.choice(('ph18_woman', 'ph18_woman', 'ph18_man')), x + 0.42, y + rp.uniform(-0.15, 0.15), 0.0))
    # round 3: a knot of people just behind the bell (+y), watching it, phones up: bell2018's background reads as the crowd
    for k, (dx, dy) in enumerate(((-1.3, 1.7), (-0.6, 1.95), (0.15, 1.75), (0.85, 2.0), (1.5, 1.8), (-0.95, 2.75), (0.5, 2.85), (1.25, 2.9))):
        x, y = FRX + dx + rp.uniform(-0.1, 0.1), FRY + dy + rp.uniform(-0.1, 0.1)
        pts.append((x, y))
        CROWD.append((f'back{k}', 'ph18_man' if k in (2, 6) else 'ph18_woman', x, y, math.degrees(math.atan2(FRX - x, FRY - y)) + rp.uniform(-15, 15)))
    tries = 0
    while len(CROWD) < 100 and tries < 8000:
        tries += 1
        a, r = rp.uniform(0, 6.283), rp.uniform(1.5, 10.0) ** 1.0
        x, y = FRX + math.cos(a) * r * 1.15, FRY + math.sin(a) * r
        if x < -12.5 or x > 5.5 or abs(y) > 10.5:
            continue
        if -8.4 < x < -2.4 and abs(y) < 0.62:                 # the lane to the bell
            continue
        if abs(x - FRX) < 1.25 and abs(y - FRY) < 0.9:         # the frame itself
            continue
        if (OFF18 - Vector((x, y, 0.12))).length < 0.9:        # the officer's room to pull
            continue
        q_ = Vector((x, y, 0)); a_, b_ = Vector((-8.6, 0.0, 0)), Vector((OFF18.x, OFF18.y, 0))   # and a lane to see him
        t_ = max(0.0, min(1.0, (q_ - a_).dot(b_ - a_) / (b_ - a_).length_squared))
        if (q_ - a_.lerp(b_, t_)).length < 0.55 and t_ > 0.15:
            continue
        if -10.6 < x < -4.4 and 0.7 < abs(y) < 4.3 and not free(x, y, 0.42):
            continue
        if not free(x, y, 0.52):
            continue
        pts.append((x, y))
        face = math.degrees(math.atan2(FRX - x, FRY - y)) + rp.uniform(-22, 22)
        CROWD.append((f'crowd{len(CROWD)}', rp.choice(('ph18_man', 'ph18_woman', 'ph18_woman', 'ph18_woman')), x, y, face))
    # round 3: the crowd shot leaned on the man in the grey cap (every ph18_man cell has the cap; there is no bare-headed
    # cell): inside 3.6 m in front of the crowd camera the standing men become women and the seated men's chairs go empty
    CAMS_ = [Vector((-8.6, 0.42, 0)), Vector((-8.6, -0.58, 0))]
    for i, (nm, kind, x, y, face) in enumerate(CROWD):
        if x > -8.9 and min((Vector((x, y, 0)) - c_).length for c_ in CAMS_) < 3.6:
            if kind == 'ph18_man_seated':
                CROWD[i] = None
            elif kind == 'ph18_man':
                CROWD[i] = (nm, 'ph18_woman', x, y, face)
    CROWD[:] = [c_ for c_ in CROWD if c_]
    for nm, kind, x, y, face in CROWD:
        if kind.endswith('_seated') or nm.startswith('row'):
            face = math.degrees(math.atan2(FRX - x, FRY - y)) + (rp.uniform(-18, 18) if nm.startswith('row') else 0)
        stander(nm, kind.replace('_seated', ''), x, y, face, k=rp.uniform(0, 4), z=0.12, size=rp.uniform(0.9, 1.07))
        life(nm, roll=(rp.uniform(0.3, 0.8), rp.uniform(4.5, 7.5), rp.uniform(0, 6.28)))
    # the officer on the rope (officer18 pa / pb rope cells, beats from the swing below)
    face_off = math.degrees(math.atan2(FRX + 0.58 - OFF18.x, FRY - 0.5 - OFF18.y))
    stander('officer', 'officer18', OFF18.x, OFF18.y, face_off, k=0.0, z=0.0)
    life('officer', roll=False)
    print('BALANGIGA crowd 2018:', len(CROWD), 'cards + the officer', flush=True)
    MISSING += ['ph18_kid (a child on the shoulders of a man, mid-ground left of the frame ~(-4.5, 2.2))',
                'vet18 (veterans in caps, front row by the frame ~(-3.6, +-1.6))', 'ph18_lola (seated front row, block 2 row 7)',
                'priest18 (beside the frame, by the officer ~(-0.6, -1.2))']

# ================================================================ the swing (shots 1, 3; the swing test is bell.py BELLMODE=swing)
STRIKES = []
STRIKES_G = []
if BELLS and not EMPTY and os.environ.get('SWING', '1' if CAMN in ('bell2018', 'slip', 'crowd2018', 'breakfast') else '0') == '1' and NK > 1:
    info = BELLS['S']
    nb = NK
    if ON_CLOCK:                                               # round 4: one global swing from the first pull, sampled here
        tbg, tcg, sg = BL['swing'](info, G_START + NK, FPS, amp_deg=ED['AMP'], period=ED['T_SWING'], t_pull=ED['T_PULL'], ramp=1.0)
        tb, tc = tbg[G_START:], tcg[G_START:]
        STRIKES_G = sg
        STRIKES = [(g - G_START, s_, v_) for g, s_, v_ in sg if 0 <= g - G_START < NK]
    elif CAM10 == 'breakfast10':                                # (ch 10 B4: at rest until the first strike at local 232)
        _lo, _hi = 7.0, 12.0
        for _ in range(14):
            _tp = (_lo + _hi) / 2
            tb, tc, STRIKES = BL['swing'](info, nb, FPS, amp_deg=38.0, period=1.3, t_pull=_tp, ramp=1.0)
            if not STRIKES or STRIKES[0][0] > 232 + 24:
                _hi = _tp
            else:
                _lo = _tp
            if STRIKES and STRIKES[0][0] == 232 + 24:
                break
        print('BALANGIGA ch10 B4 pull at', round(_tp, 3), 's; first strike', STRIKES[0] if STRIKES else None, flush=True)
    else:
        tb, tc, STRIKES = BL['swing'](info, nb, FPS, amp_deg=float(os.environ.get('SWING_AMP', '38')), period=float(os.environ.get('SWING_T', '1.3')),
                                     t_pull=float(os.environ.get('SWING_PULL', '1.3' if CAMN == 'bell2018' else '0.3')), ramp=1.0)
    hs = HEAD['S']
    for f in range(0, nb):
        hs.rotation_euler.x = tb[f]
        hs.keyframe_insert('rotation_euler', index=0, frame=f)
        info['clapper'].rotation_euler.x = tc[f]
        info['clapper'].keyframe_insert('rotation_euler', index=0, frame=f)
    print('BALANGIGA STRIKES (frame @24fps, side, speed):', STRIKES, flush=True)
TBS = [HEAD['S'].rotation_euler.x if not STRIKES else tb[f] for f in range(NK)] if 'S' in HEAD else []


def hs_matrix(hs, ang):
    """a headstock's world matrix with its beam turned by ang (rotation about its local x)"""
    return Matrix.Translation(hs.location) @ Matrix.Rotation(hs.rotation_euler.z, 4, 'Z') @ Matrix.Rotation(ang, 4, 'X')


ROPE_R = float(os.environ.get('ROPE_R', '0.032'))               # round 3: thick enough to read at 50 % (3.2 cm radius)
_PROFILES = {}


def rope_profile(radius):
    """round 3: a three-strand hemp cross-section (three lobes with sharp grooves) used as the ropes' bevel object; the
    ropes' tilt winds it along their length, so the strands spiral and catch the light"""
    if radius in _PROFILES:
        return _PROFILES[radius]
    cu = bpy.data.curves.new(f'rope_profile_{radius:.3f}', 'CURVE')
    cu.dimensions = '2D'
    sp_ = cu.splines.new('POLY')
    NP_ = 24
    sp_.points.add(NP_ - 1)
    for k in range(NP_):
        a = 2 * math.pi * k / NP_
        r = radius * (0.74 + 0.26 * abs(math.cos(1.5 * a)) ** 0.6)
        sp_.points[k].co = (r * math.cos(a), r * math.sin(a), 0.0, 1.0)
    sp_.use_cyclic_u = True
    ob = bpy.data.objects.new(cu.name, cu)
    sc.collection.objects.link(ob)
    ob.hide_render = ob.hide_viewport = True
    _PROFILES[radius] = ob
    return ob


def _bake_fc(idb, path, idx, vals):
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(idb.name + '_act')
    fc = ad.action.fcurves.new(path, index=idx)
    kp = fc.keyframe_points
    kp.add(len(vals))
    co = []
    for f, v in enumerate(vals):
        co += [float(f), float(v)]
    kp.foreach_set('co', co)
    kp.foreach_set('interpolation', [1] * len(vals))
    fc.update()


def soft_rope(name, ends, radius, col, n=11, sag=0.12, sway=None, length=None, free_end=False, hz=1.8, zeta=0.22, lay=0.21):
    """round 3: a rope with tension (kinematic, no cloth sim). ends(f) -> (top, bottom). Its length is length(f) (a number or
    a function; default span x (1 + sag)): the sag is the parabola of that length hung between the ends (s = sqrt(3 d (L - d)
    / 8)), so it goes taut and nearly straight when the ends pull apart and drops slack when they come together. Every
    interior point (and the bottom end if free_end) follows its target through a damped spring (hz, zeta), stiffer near
    the top, softest at the middle / bottom: the midpoints lag the ends by a few frames and a release whips. Simulated
    in Python at 8 substeps a frame, deterministic, baked to keys on every frame. Twisted three-strand hemp look (a
    lobed bevel object wound by the points' tilt, one turn every `lay` m)."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_mode = 'OBJECT'
    cu.bevel_object = rope_profile(round(radius, 3))
    cu.use_fill_caps = True
    cu.resolution_u = 22
    sp_ = cu.splines.new('NURBS')
    sp_.points.add(n - 1)
    sp_.order_u, sp_.use_endpoint_u = 4, True
    sp_.tilt_interpolation = 'LINEAR'
    ob = bpy.data.objects.new(name, cu)
    sc.collection.objects.link(ob)
    cu.materials.append(mat(col, 0.75))
    nf = NK if NK > 1 else 1
    Lf = length if callable(length) else ((lambda f, L=length: L) if length is not None else None)

    def target(f):
        a, b = ends(f)
        d_ = b - a
        span = d_.length
        L = Lf(f) if Lf else span * (1 + sag)
        s = math.sqrt(max(0.0, 3 * span * (L - span) / 8)) if L > span else 0.0
        side = d_.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
        # the sag hangs toward gravity, minus what lies along the rope (a near-vertical rope bows sideways, not down)
        g = Vector((0, 0, -1))
        if span > 1e-6:
            g = g - d_.normalized() * g.dot(d_.normalized())
            g = g.normalized() if g.length > 0.05 else side
        pts = []
        for i in range(n):
            t = i / (n - 1)
            p = a.lerp(b, t) + g * s * 4 * t * (1 - t) + side * 0.12 * s * math.sin(math.pi * t)
            if sway:
                p += sway(f) * t ** 1.5
            pts.append(p)
        return pts, (L if Lf else span * (1 + sag))
    T0, L0 = target(0)
    X = [p.copy() for p in T0]
    Vv = [Vector((0, 0, 0)) for _ in range(n)]
    SUB = 8
    rec = []
    for f in range(nf):
        T, L = target(f)
        Tn, _ = target(min(f + 1, nf - 1))
        for k in range(SUB):
            w = k / SUB
            for i in range(n):
                tgt = T[i].lerp(Tn[i], w)
                if i == 0 or (i == n - 1 and not free_end):
                    X[i] = tgt.copy()
                    Vv[i] = Vector((0, 0, 0))
                    continue
                t = i / (n - 1)
                soft = math.sin(math.pi * t) if not free_end else t
                om = 2 * math.pi * hz * (1.0 + 2.2 * (1 - soft))
                acc = (tgt - X[i]) * om * om - Vv[i] * (2 * zeta * om)
                Vv[i] = Vv[i] + acc / (FPS * SUB)
                X[i] = X[i] + Vv[i] / (FPS * SUB)
        rec.append([p.copy() for p in X])
    turns = L0 / lay
    for i in range(n):
        sp_.points[i].tilt = 2 * math.pi * turns * i / (n - 1)
        sp_.points[i].co = (*rec[0][i], 1.0)
    if nf > 1:
        for i in range(n):
            for c in range(3):
                _bake_fc(cu, f'splines[0].points[{i}].co', c, [rec[f][i][c] for f in range(nf)])
    if FRAME < nf:
        for i in range(n):
            sp_.points[i].co = (*rec[FRAME][i], 1.0)
    return ob


def slack_series(tg, tighten=0.55, loosen=0.2):
    """a rope's slack (m) per frame chasing the per-frame targets: snaps taut fast (a pull is a jerk), pays out slower"""
    out, v = [], tg[0] if tg else 0.0
    for t_ in tg:
        v += (t_ - v) * (tighten if t_ < v else loosen)
        out.append(v)
    return out


# the belfry's hemp ropes: lever tip -> floor hole (the hero S rope follows its swinging lever); cut short and frayed in
# the empty belfry, swaying a little
if not E2018 and 'ROPE_SPECS' in globals():
    for side, tip, bot in ROPE_SPECS:
        hs = HEAD[side]
        if bot is not None:
            ang = (lambda f, hs=hs, side=side: (TBS[f] if (side == 'S' and TBS) else hs.rotation_euler.x))
            ends_ = lambda f, hs=hs, tip=tip, bot=bot, ang=ang: (hs_matrix(hs, ang(f)) @ tip, bot)
            if side == 'S' and TBS:                            # the ringer below: taut while the lever comes down (his pull),
                lz_ = [ends_(f)[0].z for f in range(NK)]       # paid out slack while it rises (and the slack whips on the turn)
                sl_ = slack_series([0.015 if (lz_[min(f + 1, NK - 1)] - lz_[f]) < -0.002 else 0.26 for f in range(NK)])
                Ls_ = [(ends_(f)[1] - ends_(f)[0]).length + sl_[f] for f in range(NK)]
                soft_rope(f'rope_{side}', ends_, ROPE_R, ROPE, length=lambda f, Ls_=Ls_: Ls_[f])
            else:
                soft_rope(f'rope_{side}', ends_, ROPE_R, ROPE, sag=0.04)
        else:                                                  # cut: 0.6-1.1 m of rope, a frayed end
            Lr = {'S': 0.95, 'E': 0.62, 'N': 1.15}[side]
            ph_ = {'S': 0.0, 'E': 2.1, 'N': 4.0}[side]
            top = hs_matrix(hs, hs.rotation_euler.x) @ tip
            sway = lambda f, ph_=ph_: Vector((0.035 * math.sin(2 * math.pi * TQ[f] / 3.1 + ph_), 0.025 * math.sin(2 * math.pi * TQ[f] / 4.3 + ph_ * 1.7), 0))
            soft_rope(f'rope_cut_{side}', lambda f, top=top, Lr=Lr: (top, top + Vector((0.03, 0.0, -Lr))), 0.03, ROPE_DK, n=7, sag=0.02, sway=sway,
                      free_end=True, hz=0.9, zeta=0.12)
            FR_ = MB()                                         # the frayed strands at the cut (static: they ride the sway poorly)
            rf = random.Random(zlib.crc32(side.encode()))
            e_ = top + Vector((0.03, 0.0, -Lr))
            for k in range(9):
                a = 6.283 * k / 9 + rf.uniform(-0.3, 0.3)
                d_ = Vector((math.cos(a) * rf.uniform(0.03, 0.07), math.sin(a) * rf.uniform(0.03, 0.07), -rf.uniform(0.06, 0.14)))
                FR_.cyl(e_ + Vector((0, 0, 0.03)), e_ + d_, 0.007, 0.002, '#8f7b58', n=4)
            fo = FR_.build(f'fray_{side}')
            if NK > 1 and fo:                                  # the strands ride the rope's sway
                for f in KF:
                    fo.location = sway(f)
                    fo.keyframe_insert('location', frame=f)
                _const(fo)
            # charred beam ends (round 2): black, split ends where the fire took the headstock
            CB = MB()
            M = hs_matrix(hs, hs.rotation_euler.x)
            for s_ in (-1, 1):
                for j in range(3):
                    c = M @ Vector((s_ * ((AW + 0.5) / 2 - 0.12 - 0.09 * j), 0, 0))
                    CB.obox(c, (0.06, BEAM_W / 2 + 0.006 - 0.01 * j, BEAM_H / 2 + 0.006 - 0.012 * j), math.degrees(hs.rotation_euler.z), (CHAR, '#3a2c22', '#4a3628')[j])
            CB.build(f'char_beam_{side}')
if E2018 and not CH15:
    # the officer's pull, read off the lever: reaching while it rises toward him, pulling while it comes down, letting go
    # at the bottom; the rope runs from the lever tip to his hands (soft, slack when he lets go)
    hs = HEAD['S']
    tip = Vector((1.6 * 0.36, -BEAM_W / 2 - 0.4, 0.0))
    lz = [(hs_matrix(hs, TBS[f] if TBS else 0.0) @ tip).z for f in range(NK)]
    beats, cur, f0 = [], None, 0
    for f in range(0, NK, 2):
        v = lz[min(f + 2, NK - 1)] - lz[f]
        c = 'b2' if v < -0.004 else ('b1' if v > 0.004 else 'b3')
        if G_START + f < ED['T_PULL'] * FPS:                   # round 4: before the first pull he holds the rope up, ready
            c = 'b1'
        if c != cur:
            if cur:
                beats.append((f0, f, cur))
            cur, f0 = c, f
    beats.append((f0, 10 ** 6, cur))
    OFF_BEATS = beats
    HAND_Z = {'b1': 1.72, 'b2': 1.18, 'b3': 1.32}
    fdir = (Vector((FRX + 0.58, FRY - 0.5, 0)) - Vector((OFF18.x, OFF18.y, 0))).normalized()

    def off_cell(f):
        return next((c for a, b, c in OFF_BEATS if a <= f < b), 'b3')

    # round 4: the rope's end sits in the drawn fist. OFF_FIST = where the drawn rope entered the uppermost fist in each
    # rope cell (pixels, y down; ep3/tools/officer_rope_cells.py, which also writes the cells with the drawn rope erased:
    # pa1n ...). The card is placed by the hook per frame, so the rope is built after the cards are installed: a pre-pass
    # steps the frames, reads the officer card's transform and drawing and maps the fist pixel into the world; the end
    # point is then pushed 7 cm further along the view ray (same screen point, behind the card plane) so the drawn fist
    # covers the rope's end and the rope reads as going into the hand (layering choice; no fist cut-out needed). On the
    # let-go (b3) the end hangs free between him and the lever and the slack drops.
    OFF_FIST = {'pa1': (202, 43), 'pa2': (225, 162), 'pb1': (226, 53), 'pb2': (222, 158)}
    ROPE18_R = float(os.environ.get('ROPE18_R', '0.022'))
    SLK = {'b1': 0.12, 'b2': 0.0, 'b3': 0.34}

    def build_rope18(hands):
        """hands[f] = world point for the rope's end (or None on the let-go)"""
        def rope18(f):
            top = hs_matrix(hs, TBS[f] if TBS else 0.0) @ tip
            h = hands[f]
            if h is None:                                     # let go: hangs from the lever toward him, low
                h = top.lerp(OFF18 + Vector((0, 0, 1.0)), 0.55)
                h.z = 1.05
            return top, h
        sl18 = slack_series([SLK[off_cell(f)] if hands[f] is not None else SLK['b3'] for f in range(NK)])
        L18 = [(rope18(f)[1] - rope18(f)[0]).length + sl18[f] for f in range(NK)]
        soft_rope('rope_2018', rope18, ROPE18_R, ROPE, length=lambda f: L18[f], hz=2.0, zeta=0.2)
    print('BALANGIGA officer beats', [(a, c) for a, b, c in OFF_BEATS][:12], flush=True)

# ================================================================ light: the looks
LOOKS = {
    # sun travel direction, energy, colour, angle; sky top, horizon; haze (start, depth, amount), haze colour; shadow fill, fill strength
    'dawn': ((-0.88, 0.32, -0.27), 4.2, (1.0, 0.74, 0.47), 1.5, '#8fa5b8', '#f2d3a6', (50.0, 900.0, 0.5), '#efd6b4', '#a3b1c4', 0.75),
    'grey': ((-0.5, 0.4, -0.55), 0.55, (0.9, 0.92, 0.95), 25.0, '#9da3a6', '#c8c6c0', (30.0, 500.0, 0.6), '#bdbab4', '#aeb2b4', 1.3),
    'day': ((0.3, 0.42, -0.86), 4.6, (1.0, 0.97, 0.9), 0.8, '#8fb3c9', '#e3e6dc', (60.0, 1400.0, 0.4), '#dfe2da', '#a9b3b6', 0.62),
    'afternoon': ((0.8, 0.35, -0.38), 3.6, (1.0, 0.82, 0.6), 2.5, '#90a8bd', '#efd5ae', (50.0, 900.0, 0.5), '#ecd5b6', '#a6b2c2', 0.75),
    # ch 10 B1-B3: about 2:30 pm, high in the south-west, hard and short; blue-violet shadows, a pale hazy sky
    'hot': ((0.5, 0.3, -0.8), 4.2, (1.0, 0.9, 0.74), 2.0, '#a9bccb', '#f1e9d6', (55.0, 800.0, 0.55), '#efe6d2', '#6f7896', 0.7),
    # ch 15 (Dec 3): Dec 2018, ~5:30 pm, the last of the sun low in the west-south-west (it lights the church facade, which
    # faces west), a cooling sky, lavender shadows
    # (r2: dusk, not late afternoon: the sun ~8 deg up (at 5 deg the western hills hid it) and deep orange, a cooler, darker sky top, a weaker blue fill)
    'evening': ((0.94, 0.3, -0.145), 2.7, (1.0, 0.5, 0.24), 2.6, '#485a82', '#ee9a5e', (45.0, 700.0, 0.55), '#d79c7c', '#5f6690', 0.55),
}
SD, SE, SCOL, SANG, SKY0, SKY1, HAZE, HAZEC, FILLC, FILL = LOOKS[LOOK_]
sun = bpy.data.objects['sun']
sun.rotation_euler = Vector(SD).normalized().to_track_quat('-Z', 'Y').to_euler()
sun.data.energy, sun.data.color, sun.data.angle = (0.0 if os.environ.get('NOSUN') else SE), SCOL, math.radians(SANG)
sun.data.shadow_cascade_max_distance = 120 if CAMN in ('high', 'breakfast', 'crowd2018') else 40
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8
ramp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
ramp.color_ramp.elements[0].color = lin(SKY0)
ramp.color_ramp.elements[1].color = lin(SKY1)
ramp.color_ramp.elements[1].position = 0.6
LK = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
RULES = {DUST: (0.1, 0.12, None, 1.0), DUST_LT: (0.06, 0.3, None, 1.0), DUST_DK: (0.06, 0.3, None, 1.0), GRASS: (0.1, 0.05, None, 1.0),
         STONE: (0.14, 1.4, 0.36, 0.84), STONE_LT: (0.12, 1.4, 0.36, 0.86), STONE_DK: (0.12, 1.4, 0.36, 0.84), STONE_IN: (0.2, 1.1, 0.34, 0.8),
         PLASTER: (0.14, 0.7, None, 1.0), PLANK: (0.1, 1.2, None, 1.0), HARDWOOD: (0.12, 2.0, None, 1.0), TIMBER: (0.1, 1.0, None, 1.0),
         MTN: (0.08, 0.004, None, 1.0), MTN2: (0.08, 0.004, None, 1.0), RANGE: (0.05, 0.002, None, 1.0), CONC: (0.06, 0.3, None, 1.0)}
for c in TILE:
    RULES[c] = (0.12, 0.6, 0.3, 0.86)
for c in THATCH:
    RULES[c] = (0.12, 2.4, 0.1, 0.84)
LK['finish'](sc, rules=RULES, haze=HAZE, shadow_fill=FILLC, fill_strength=FILL)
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
ee.use_ssr = True
ee.use_gtao_bent_normals = False
ee.gtao_distance = 0.8
ee.shadow_cascade_size = '4096'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '32'))
if not E2018 and not os.environ.get('NOBOUNCE'):              # the belfry: a soft fill bounce off the plank floor and walls
    ld = bpy.data.lights.new('belfry_bounce', 'AREA')
    ld.shape, ld.size, ld.size_y = 'RECTANGLE', 3.6, 3.6
    ld.energy = {'dawn': 45, 'grey': 70, 'afternoon': 45, 'day': 45, 'hot': 45}[LOOK_]
    ld.color = (1.0, 0.86, 0.7) if LOOK_ != 'grey' else (0.9, 0.92, 0.95)
    lo = bpy.data.objects.new('belfry_bounce', ld)
    sc.collection.objects.link(lo)
    lo.location = (TCX, TCY, BF + 0.15)
    lo.rotation_euler = (math.pi, 0, 0)                       # facing up
    lo.data.use_shadow = False

# round 2: light shafts with dust in the belfry (EEVEE legacy volumetrics, a LOCAL volume box filling the belfry room and
# the arch openings, so the town outside is not fogged). Cost logged in NOTES. The sun (dawn: low gold from the sea, east)
# cuts shafts through the E and S arches; in the grey empty belfry a cold spot through the S arch stands in for the shaft.
VOL = (not E2018) and (CAMN in ('slip', 'belfry_empty') or CAM10 in ('lower10', 'crackR')) and not os.environ.get('NOVOL')
if VOL:
    bpy.ops.mesh.primitive_cube_add(size=1)
    vb = bpy.context.active_object
    vb.name = 'belfry_volume'
    vb.location = (TCX, TCY, BF + BH / 2)
    vb.scale = (TW + 0.1, TW + 0.1, BH)
    vm = bpy.data.materials.new('belfry_haze')
    vm.use_nodes = True
    nt_ = vm.node_tree
    nt_.nodes.remove(nt_.nodes['Principled BSDF'])
    pv = nt_.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value = float(os.environ.get('VOLD', '0.007' if E1901 else '0.009'))   # round 3: thin room haze; the shafts carry it
    pv.inputs['Anisotropy'].default_value = 0.3
    sun.data.volume_factor = float(os.environ.get('SUNVOL', '2.0'))   # the shafts: the sun scatters harder than the sky
    pv.inputs['Color'].default_value = (1.0, 0.9, 0.78, 1) if E1901 else (0.85, 0.87, 0.9, 1)
    nz_ = nt_.nodes.new('ShaderNodeTexNoise')                  # uneven: the dust hangs in drifts
    nz_.inputs['Scale'].default_value = 1.4
    mr_ = nt_.nodes.new('ShaderNodeMapRange')
    mr_.inputs['To Min'].default_value, mr_.inputs['To Max'].default_value = 0.35, 1.4
    nt_.links.new(nz_.outputs['Fac'], mr_.inputs['Value'])
    mu_ = nt_.nodes.new('ShaderNodeMath'); mu_.operation = 'MULTIPLY'
    mu_.inputs[1].default_value = pv.inputs['Density'].default_value
    nt_.links.new(mr_.outputs['Result'], mu_.inputs[0])
    nt_.links.new(mu_.outputs[0], pv.inputs['Density'])
    nt_.links.new(pv.outputs[0], nt_.nodes['Material Output'].inputs['Volume'])
    vb.data.materials.append(vm)
    vb.visible_shadow = False
    ee_ = sc.eevee
    ee_.volumetric_start, ee_.volumetric_end = 0.1, 60.0
    ee_.volumetric_tile_size = os.environ.get('VOLTILE', '4')
    ee_.volumetric_samples = 48
    ee_.use_volumetric_shadows = True
    ee_.volumetric_shadow_samples = 12
    ee_.use_volumetric_lights = True
    # round 3: local shaft volumes, denser than the room, confined to the beam through an arch (a box along the light's
    # direction, its density fading to nothing at the sides and the ends, so no box edge shows); the arch's own shadow
    # cuts the lit shaft inside it
    def shaft_volume(name, c, d, w, h, L, dens, col, back=0.6, fade_in=0.12):
        d = Vector(d).normalized()
        xa = d.cross(Vector((0, 0, 1))).normalized()
        za = xa.cross(d)
        bpy.ops.mesh.primitive_cube_add(size=1)
        bx = bpy.context.active_object
        bx.name = name
        bx.matrix_world = Matrix.Translation(Vector(c) + d * (L / 2 - back)) @ Matrix((xa, d, za)).transposed().to_4x4() @ Matrix.Diagonal((w, L, h, 1))
        m_ = bpy.data.materials.new(name)
        m_.use_nodes = True
        nt = m_.node_tree
        nt.nodes.remove(nt.nodes['Principled BSDF'])
        pv_ = nt.nodes.new('ShaderNodeVolumePrincipled')
        pv_.inputs['Color'].default_value = col
        pv_.inputs['Anisotropy'].default_value = 0.3
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sx = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['Object'], sx.inputs[0])

        def ramp(sock, a0, a1, absval=True):
            src = sock
            if absval:
                ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
                nt.links.new(sock, ab.inputs[0]); src = ab.outputs[0]
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
            mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a0, a1
            nt.links.new(src, mr.inputs['Value'])
            return mr.outputs['Result']
        fx = ramp(sx.outputs['X'], 0.5, 0.18)
        fz = ramp(sx.outputs['Z'], 0.5, 0.18)
        fy0 = ramp(sx.outputs['Y'], -0.5, -0.5 + fade_in, absval=False)
        fy1 = ramp(sx.outputs['Y'], 0.5, 0.2, absval=False)
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 2.2
        nz.inputs['Detail'].default_value = 1.0
        mrn = nt.nodes.new('ShaderNodeMapRange')
        mrn.inputs['To Min'].default_value, mrn.inputs['To Max'].default_value = 0.45, 1.5
        nt.links.new(nz.outputs['Fac'], mrn.inputs['Value'])
        acc = mrn.outputs['Result']
        for fac in (fx, fz, fy0, fy1):
            mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
            nt.links.new(acc, mu.inputs[0]); nt.links.new(fac, mu.inputs[1]); acc = mu.outputs[0]
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        mu.inputs[1].default_value = dens
        nt.links.new(acc, mu.inputs[0])
        nt.links.new(mu.outputs[0], pv_.inputs['Density'])
        nt.links.new(pv_.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
        bx.data.materials.append(m_)
        bx.visible_shadow = False
        bx['dens_socket'] = mu.name
        return bx
    SHAFT_D = float(os.environ.get('SHAFTD', '0.12'))
    if E1901:                                                   # the low dawn sun through the east arch (past the hero bell)
        # (it starts 1.6 m inside the room, fading in over 2 m: the slip's camera sits in the beam's path at the wipe, and
        # a camera inside a dense shaft looking into the sun goes peach)
        sE = shaft_volume('shaft_E', (TX1 - WT / 2, TCY, BF + (ASILL + ASPR + AW / 2) / 2), SD, AW * 1.5, (ASPR + AW / 2 - ASILL) * 1.45, 7.0,
                          SHAFT_D, (1.0, 0.88, 0.72, 1), back=0.5, fade_in=0.08)
        if CAMN == 'slip' and NK > 1:                           # thin while the camera sits in the beam at the wipe, full once
            dn = sE.data.materials[0].node_tree.nodes[sE['dens_socket']].inputs[1]   # the pull-back has stepped out of it
            for f_, k_ in ((0, 0.1), (SLIP_W_ + 70, 0.1), (SLIP_W_ + 105, 0.55)):   # (round 4: thinner and later: the peach veil)
                dn.default_value = SHAFT_D * k_
                dn.keyframe_insert('default_value', frame=f_)
        # the south arch's shaft is the one that reads: it crosses the room on the right of the slip's lens line, seen
        # from the side (the east one comes straight at the lens: glare, not a shaft)
        shaft_volume('shaft_S', (TCX, TY0 + WT / 2, BF + (ASILL + ASPR + AW / 2) / 2), SD, AW * 1.5, (ASPR + AW / 2 - ASILL) * 1.45, 6.0,
                     SHAFT_D * 1.25, (1.0, 0.88, 0.72, 1))
    if EMPTY:                                                   # the cold shaft
        sl = bpy.data.lights.new('grey_shaft', 'SPOT')
        sl.energy, sl.color, sl.spot_size, sl.spot_blend, sl.shadow_soft_size = 2600, (0.86, 0.9, 0.97), math.radians(16), 0.35, 0.05
        so = bpy.data.objects.new('grey_shaft', sl)
        sc.collection.objects.link(so)
        so.location = (TCX + 1.2, TY0 - 7.0, BF + 7.5)
        so.rotation_euler = (Vector((TCX - 0.4, TCY + 0.6, BF)) - so.location).to_track_quat('-Z', 'Y').to_euler()
        shaft_volume('shaft_grey', (TCX, TY0 + WT / 2, BF + (ASILL + ASPR + AW / 2) / 2), Vector((TCX - 0.4, TCY + 0.6, BF)) - so.location,
                     AW * 1.5, (ASPR + AW / 2 - ASILL) * 1.45, 6.0, SHAFT_D, (0.86, 0.88, 0.92, 1))
    # dust motes: tiny warm specks drifting in the shafts (a displace texture moved slowly through them)
    DM = MB()
    rd = random.Random(31)
    for k in range(int(os.environ.get('MOTES', '320'))):
        c = Vector((rd.uniform(IX0, IX1), rd.uniform(IY0, IY1), BF + rd.uniform(0.2, BH - 0.3)))
        r_ = rd.uniform(0.0015, 0.0035)
        DM.poly([c + Vector((r_, 0, 0)), c + Vector((0, r_, 0)), c + Vector((-r_, 0, 0)), c + Vector((0, -r_, 0)), c + Vector((0, 0, r_)), c + Vector((0, 0, -r_))],
                [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], '#fff2dc' if E1901 else '#e6e8ea')
    dm = DM.build('dust_motes')
    mm = dm.data.materials[0]
    mm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1.0, 0.85, 0.62, 1) if E1901 else (0.8, 0.82, 0.85, 1)
    mm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.35
    tx_ = bpy.data.textures.new('mote_drift', 'CLOUDS')
    tx_.noise_scale = 0.6
    de = empty('mote_drift', (0, 0, 0))
    dmod = dm.modifiers.new('drift', 'DISPLACE')
    dmod.texture, dmod.texture_coords, dmod.texture_coords_object = tx_, 'OBJECT', de
    dmod.direction, dmod.strength, dmod.mid_level = 'RGB_TO_XYZ', 0.35, 0.5
    if NK > 1:
        de.location = (0, 0, 0)
        de.keyframe_insert('location', frame=0)
        de.location = (0.25 * NK / FPS, 0.12 * NK / FPS, 0.08 * NK / FPS)
        de.keyframe_insert('location', frame=NK - 1)
        dm.location = (0, 0, 0)
        dm.keyframe_insert('location', frame=0)
        dm.location = (0.01 * NK / FPS, 0, -0.025 * NK / FPS)
        dm.keyframe_insert('location', frame=NK - 1)
        for ob_ in (de, dm):
            for fc in ob_.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
if E2018:                                                     # a rim of sun on the bell's lip (the sunlit court beyond)
    rl = bpy.data.lights.new('bell_rim', 'AREA')
    rl.shape, rl.size, rl.size_y, rl.energy, rl.color = 'RECTANGLE', 1.2, 0.4, 30, (1.0, 0.93, 0.8)
    ro = bpy.data.objects.new('bell_rim', rl)
    sc.collection.objects.link(ro)
    ro.location = (FRX - 0.2, FRY + 2.2, 1.0)
    ro.rotation_euler = (Vector((FRX, FRY, 1.55)) - ro.location).to_track_quat('-Z', 'Y').to_euler()
if E2018:                                                     # the concrete floor's bounce up into the bell and the frame
    ld = bpy.data.lights.new('court_bounce', 'AREA')
    ld.shape, ld.size, ld.size_y, ld.energy, ld.color = 'RECTANGLE', 3.0, 3.0, 22, (1.0, 0.95, 0.88)
    ld.use_shadow = False
    lo = bpy.data.objects.new('court_bounce', ld)
    sc.collection.objects.link(lo)
    lo.location = (FRX, FRY, 0.3)
    lo.rotation_euler = (math.pi, 0, 0)

# ================================================================ cameras (round 2: rigs)
# COLD_OPEN_SHOTS.md: the camera is parented to a rig empty (the dolly / crane) that a Track To aims at an aim empty; the
# aim is also the depth-of-field focus object. Only the rig, the aim and the lens are animated, with Bezier keys (auto
# handles: every move eases in and out, and the 1 s handles at each end keep it moving through the cut). A Noise
# F-curve modifier on the camera's own rotation (inside the rig) is the handheld drift, in the crowd shot only.
# Motion blur on.
import json
cam, aim = sc.camera, bpy.data.objects['target']
for ob in (cam, aim):
    ob.animation_data_clear()
cam.constraints.clear()
rig = empty('cam_rig', (0, 0, 0))
cam.parent = rig
cam.location, cam.rotation_euler = (0, 0, 0), (0, 0, 0)
tt = rig.constraints.new('TRACK_TO')
tt.target, tt.track_axis, tt.up_axis = aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
cam.data.clip_start, cam.data.clip_end = 0.03, 40000
cam.data.sensor_fit, cam.data.sensor_width = 'HORIZONTAL', 36.0
cam.data.dof.use_dof = True
cam.data.dof.focus_object = aim
sc.view_layers.update()


def bell_frame_matrix():
    """the hero bell's headstock frame at rest (for the slip move shared by both eras)"""
    hs = HEAD['S']
    return Matrix.Translation(hs.location) @ Matrix.Rotation(hs.rotation_euler.z, 4, 'Z')


HERO1901 = Vector((TX1 - WT / 2, TCY, BEAM_Z))                  # the hero headstock in the 1901 belfry (east arch)
REF1901 = Matrix.Translation(HERO1901) @ Matrix.Rotation(math.radians(-90.0), 4, 'Z')
HX, HY = HERO1901.x, HERO1901.y
WAIST = BEAM_Z - 0.52
# the slip, in the 1901 world (t s, rig, aim, lens): close and low on the hero from the room side, 85 mm (its swing toward
# the lens fills the frame with the mouth: the wipe), pull straight back across the room past the lever and its rope,
# out of the open west arch past the roosting pigeons, and crane up and away over the square, the lens easing 85 -> 28 mm
# only during the exit
# round 3: the wipe. Frame SLIP_W (the swing's peak toward the lens, 31) the camera sits on the mouth's axis WIPE_D m out
# with a WIPE_L mm lens, so the mouth (inner lip r 0.219 m) fills the frame edge to edge (corners included) in both eras;
# the push in to it eases (clamped key), then the pull back. The exit is one move: back through the west arch looking
# in, then rising and turning south-west to look down over the square, settling on the co2 framing (no dead wall).
SLIP_W = int(os.environ.get('SLIP_W', str(ED['WIPE_G'] - 263)))          # round 4: local 71 (G 334) on the master clock
WIPE_D, WIPE_L = float(os.environ.get('WIPE_D', '0.95')), float(os.environ.get('WIPE_L', '98'))
_aw = TBS[SLIP_W] if TBS else math.radians(-37.4)
MOUTH_W = Vector((HX + 0.72 * math.sin(_aw), HY, BEAM_Z - 0.72 * math.cos(_aw)))
AXIS_W = Vector((math.sin(_aw), 0.0, -math.cos(_aw)))
_W = SLIP_W / FPS
# round 4: 2018 close ~3 s (two full swings: away, toward, away, toward = the wipe); after the wipe the 1901 pull back
# runs straight back on the bell's axis (lever and rope 24 deg off the lens line, outside the 85 mm frame), out of the
# west arch looking back in, then one move rising and retreating south-west with the aim held on the belfry (the tower
# never leaves frame, no frame of bare earth), the aim easing onto the square as it lands on the plate co2 composition
# (tribunal arcade left, flag mid, huts and tables front left, church and tower right, the sea beyond)
# round 5: co2 end reframed (further back and higher, aim lower-left) so both huts with their tables sit inside the frame
# (lower left / centre-left, as in plate co2), the tribunal mid-left, flag centre, church + tower right
CO2_CAM, CO2_AIM, CO2_L = Vector((-46.0, -52.0, 28.0)), Vector((-4.0, -4.0, 2.0)), 35.0
# round 5: the push into the mouth eases in and accelerates gently (r4: 2.6 m -> 0.95 m in ~1 s). From PUSH_T to the
# wipe the camera is keyed every frame (linear between keys): log distance to the mouth and log lens follow
# g(u) = 0.4 u + 0.6 u^2 (start rate 0.4x the mean, end 1.6x), the direction turning onto the mouth's axis.
PUSH_T = float(os.environ.get('PUSH_T', '1.1'))
_PS, _AS, _LS = Vector((HX - 2.72, HY + 0.1, BF + 1.1)), Vector((HX, HY, WAIST - 0.02)), 74.0
_PW = MOUTH_W + AXIS_W * WIPE_D
PUSH_F = (round(PUSH_T * FPS), SLIP_W)


def _push(u):
    g = 0.4 * u + 0.6 * u * u
    d0v = _PS - MOUTH_W
    d0, d1 = d0v.length, WIPE_D
    dr = d0v.normalized().lerp(AXIS_W, g).normalized()
    d = math.exp(math.log(d0) + (math.log(d1) - math.log(d0)) * g)
    return MOUTH_W + dr * d, _AS.lerp(MOUTH_W, g), math.exp(math.log(_LS) + (math.log(WIPE_L) - math.log(_LS)) * g)


SLIP_K = [
    (0.0, (HX - 2.8, HY + 0.12, BF + 1.15), (HX, HY, WAIST), 72.0),          # the whole bell swinging, then the push into
    (PUSH_T, tuple(_PS), tuple(_AS), _LS),                                    # the mouth on the last swing toward the lens
]
for _f in range(PUSH_F[0] + 1, PUSH_F[1]):
    _p, _a, _l = _push((_f - PUSH_F[0]) / (PUSH_F[1] - PUSH_F[0]))
    SLIP_K.append((_f / FPS, tuple(_p), tuple(_a), _l))
# round 5: the exit. The camera leaves the west arch on the bell's axis with the arch centred (the bell and the dawn
# through both arches), then retreats and rises fast so the tower shrinks to ~half the frame within ~0.65 s (r4: ~0.5 s
# of plain wall as the aim slid onto the tower's centre from a camera 4 m out), then the rising retreat to co2.
SLIP_K += [
    (_W, tuple(_PW), tuple(MOUTH_W), WIPE_L),
    (_W + 1.0, (HX - 2.2, HY - 0.05, BF + 1.2), (HX, HY, WAIST), 85.0),
    (_W + 2.0, (HX - 3.6, HY - 0.25, BF + 1.5), (HX, HY, WAIST + 0.1), 74.0),
    (_W + 2.8, (TX0 + 0.3, HY - 0.1, BF + 1.85), (HX, HY, WAIST + 0.2), 56.0),
    (_W + 3.25, (TX0 - 1.8, HY - 0.25, BF + 2.2), (HX, HY, BF + 1.45), 50.0),   # just outside: the arch centred
    (_W + 3.58, (TX0 - 11.0, HY - 2.5, BF + 5.0), (TX0 + 1.0, HY, BF + 1.6), 32.0),   # 11 m out in 0.33 s: tower ~half the frame
    (_W + 5.2, (-6.0, -28.0, 21.0), (TCX - 2.0, TCY, BF), 32.0),
    (_W + 7.42, tuple(CO2_CAM), tuple(CO2_AIM), CO2_L),
]
CR_C0 = Vector((-8.6, 0.42, 1.35))                              # the crowd camera (35 mm, among the crowd)
CR_B = Vector((FRX, FRY, 1.72)) if E2018 else Vector((0, 0, 0))
# round 5: the cut in is on the bell, sharp, larger (50 mm) and right of centre, her raised phone soft at frame left;
# the focus pulls to the phone (her screen shows the bell) at ~1.1-1.8 s, back to the bell by ~4 s while the lens eases
# 50 -> 35 mm and the crowd opens up (r4 opened on the phone: the bell small and soft behind it at the cut)
_cf = (CR_B - CR_C0).normalized()
_cr = _cf.cross(Vector((0, 0, 1))).normalized()
_cu = _cr.cross(_cf)
CR_A0 = CR_B - _cr * 0.35                                       # the aim at the cut in (the bell right of centre)
_cf0 = (CR_A0 - CR_C0).normalized()
CR_PH = CR_C0 + _cf0 * 1.4 - _cr * 0.05 + _cu * 0.02             # her raised phone, soft at frame left
EB0 = Vector((TX0 + 0.35, TCY + 0.12, BF + 1.5))
SHOTS = {
    'breakfast': [(0.0, tuple(BK_CAM), tuple(BK_AIM), 50.0), (6.2, tuple(BK_CAM + (BK_AIM - BK_CAM).normalized() * 0.42), tuple(BK_AIM), 50.0)],
    'belfry_empty': [(0.0, tuple(EB0), (TX1, TCY - 0.05, BF + 1.85), 24.0), (4.0, tuple(EB0), (TX1, TCY - 0.05, BF + 1.85), 24.0),
                     (12.0, (IX1 - 2.1, TCY - 0.03, BF + 0.78), (TX1, TCY - 0.05, BF + 2.35), 24.0)],   # ends low inside: the arch opens on sky only,
    'high': [(0.0, (-58.0, -62.0, 40.0), (2.0, -2.0, 2.0), 30.0), (6.0, (-55.0, -58.0, 38.0), (2.0, -2.0, 2.0), 31.0)],
}
if E2018:
    # round 3: opens on the headstock, the lever and the rope (upper right); the rope jerks at 1.3 s (SWING_PULL) and the
    # camera tilts down and pushes in onto the bell's waist, low (0.8 m), the crowd's heads soft along the bottom
    # round 4 (edit list: bell2018 5.75 s, crowd2018 5.2 s, no handles): opens on the headstock, lever and rope, the
    # pull at 1.25 s, tilts down and pushes onto the waist by 3.0 s
    # round 5: opens 0.65 m further back on 80 mm so his fist sits smaller (r4: a soft, magnified card), the push longer
    SHOTS['bell2018'] = [(0.0, (FRX + 0.24, FRY - 3.85, 0.84), (FRX + 0.3, FRY, 1.96), 80.0), (1.4, (FRX + 0.22, FRY - 3.7, 0.84), (FRX + 0.26, FRY, 1.92), 80.0),
                         (3.0, (FRX + 0.14, FRY - 2.9, 0.84), (FRX + 0.02, FRY, 1.6), 85.0), (5.75, (FRX + 0.1, FRY - 2.6, 0.86), (FRX, FRY, 1.52), 85.0)]
    # (round 5: a slight pan left onto her phone while the focus is on it, then back right onto the bell)
    SHOTS['crowd2018'] = [(0.0, tuple(CR_C0), tuple(CR_A0), 50.0), (1.2, tuple(CR_C0 + Vector((0, -0.03, 0))), tuple(CR_A0 - _cr * 0.15), 50.0),
                          (2.6, tuple(CR_C0 + Vector((0, -0.1, 0))), tuple(CR_A0 - _cr * 0.3), 48.0),
                          (5.2, tuple(CR_C0 + Vector((0, -0.8, 0))), tuple(CR_B + Vector((0, -0.22, 0.05))), 35.0)]
if CAMN == 'slip':
    M_ = bell_frame_matrix() @ REF1901.inverted() if E2018 else Matrix.Identity(4)
    SHOTS['slip'] = [(t, tuple(M_ @ Vector(p)), tuple(M_ @ Vector(l)), n) for t, p, l, n in SLIP_K]
FSTOP = {'bell2018': 5.0, 'crowd2018': 2.0, 'slip': 2.2, 'breakfast': 2.8, 'belfry_empty': 11.0, 'high': 8.0}
cam.data.dof.aperture_fstop = float(os.environ.get('FSTOP', FSTOP.get(CAMN, 5.6)))
if CH10:                                                       # ch 10: the dressing, the people and the camera keys
    exec(compile(open(os.path.join(HERE, 'balangiga_ch10.py'), encoding='utf-8').read(), os.path.join(HERE, 'balangiga_ch10.py'), 'exec'), globals())
if CH15:                                                       # ch 15 opener: the evening after (balangiga_ch15.py)
    exec(compile(open(os.path.join(HERE, 'balangiga_ch15.py'), encoding='utf-8').read(), os.path.join(HERE, 'balangiga_ch15.py'), 'exec'), globals())
for t, p, l, n in SHOTS[CAMN]:
    f = round(t * FPS)
    rig.location, aim.location, cam.data.lens = p, l, n
    rig.keyframe_insert('location', frame=f)
    aim.keyframe_insert('location', frame=f)
    cam.data.keyframe_insert('lens', frame=f)
for idb in (rig, aim, cam.data):
    for fc in idb.animation_data.action.fcurves:
        for i, kp in enumerate(fc.keyframe_points):
            kp.interpolation = 'BEZIER'
            clamp = i in (0, len(fc.keyframe_points) - 1) or (CAMN == 'slip' and round(kp.co[0]) == SLIP_W)
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED' if clamp else 'AUTO'
            if CAMN == 'slip' and PUSH_F[0] < round(kp.co[0]) < PUSH_F[1]:
                kp.interpolation = 'LINEAR'                     # (round 5: the per-frame push keys)
        fc.update()
if CAMN == 'crowd2018':                                         # the handheld drift: the crowd shot only
    cam.rotation_euler = (0, 0, 0)
    cam.keyframe_insert('rotation_euler', frame=0)
    for i, fc in enumerate(cam.animation_data.action.fcurves):
        nm_ = fc.modifiers.new('NOISE')
        nm_.scale, nm_.strength, nm_.phase, nm_.depth = 34.0 + 9 * i, math.radians(0.55 if i < 2 else 0.35), 11.0 + 23.0 * i, 1
sc.render.use_motion_blur = not os.environ.get('NOMB')
sc.eevee.motion_blur_shutter = 0.5
sc.eevee.motion_blur_position = 'CENTER'


def _ev(idb, path, f):
    act = idb.animation_data.action
    return [act.fcurves.find(path, index=i).evaluate(f) for i in range(3)]


def cam_frame(f):
    """the camera at frame f (from the rig's own curves): position, forward, right, up, lens"""
    p, l = Vector(_ev(rig, 'location', f)), Vector(_ev(aim, 'location', f))
    fw = (l - p).normalized()
    rt = fw.cross(Vector((0, 0, 1)))
    rt = rt.normalized() if rt.length > 1e-6 else Vector((1, 0, 0))
    return p, fw, rt, rt.cross(fw), cam.data.animation_data.action.fcurves.find('lens').evaluate(f)


def cam_rot(f):
    p, fw, rt, up, _ = cam_frame(f)
    return Matrix((rt, up, -fw)).transposed()


CAMP_MID = cam_frame(N // 2)[0]

# round 4: focus follows the swinging bell (the waist, along the lens axis) in bell2018 and the slip, so the bell stays
# sharp through the swing and the pull back; the slip hands focus to the aim (the tower, the square) once outside
if CAMN in ('bell2018', 'slip') and TBS and NK > 1:
    cam.data.dof.focus_object = None
    _hs = HEAD['S']
    for f in range(NK):
        p_, fw_, _, _, _ = cam_frame(f)
        wb = hs_matrix(_hs, TBS[f]) @ Vector((0.0, 0.0, -0.5))
        d_bell = max(0.3, (wb - p_).dot(fw_))
        d_aim = max(0.3, (Vector(_ev(aim, 'location', f)) - p_).length)
        k_ = 0.0
        if CAMN == 'slip':
            k_ = smoother(min(1.0, max(0.0, (f / FPS - (_W + 2.9)) / 1.2)))
        cam.data.dof.focus_distance = d_bell * (1 - k_) + d_aim * k_
        cam.data.dof.keyframe_insert('focus_distance', frame=f)
    if CAMN == 'slip':
        cam.data.dof.aperture_fstop = float(os.environ.get('FSTOP', '3.2'))

# round 5: the crowd shot's racks: bell (cut in) -> her phone (1.1-1.8 s) -> bell (3.3-4.0 s)
if CAMN == 'crowd2018' and NK > 1:
    cam.data.dof.focus_object = None
    for f in range(NK):
        p_, fw_, _, _, _ = cam_frame(f)
        d_b, d_p = max(0.3, (CR_B - p_).dot(fw_)), max(0.3, (CR_PH - p_).dot(fw_))
        t_ = f / FPS
        k_ = smoother(min(1.0, max(0.0, (t_ - 1.1) / 0.7))) * (1.0 - smoother(min(1.0, max(0.0, (t_ - 3.3) / 0.7))))
        cam.data.dof.focus_distance = math.exp(math.log(d_b) * (1 - k_) + math.log(d_p) * k_)
        cam.data.dof.keyframe_insert('focus_distance', frame=f)

# ---- the 2018 crowd's poses (now the camera is known): phones up, applauding, hand on chest, seated; mirrors
if E2018 and not CH15:
    rq = random.Random(918)
    for nm, kind, x, y, face in CROWD:
        fv = Vector((math.sin(math.radians(face)), math.cos(math.radians(face)), 0))
        to_c = (CAMP_MID - Vector((x, y, 0))).to_2d().normalized().to_3d()
        a = math.degrees(math.acos(max(-1.0, min(1.0, fv.dot(to_c)))))
        r = POSE[nm]
        if kind.endswith('_seated'):
            r['cell'] = rq.choice(('pb1', 'pb1', 'pb2'))
            r['flip'] = 'face' if r['cell'] == 'pb2' else rq.random() < 0.5
        elif kind == 'ph18_man':
            if a > 115:
                r['cell'], r['flip'] = rq.choice(('pa1', 'tb2', 'pb3', 'pa2', 'tb1')), 'face'
            elif a > 65:
                r['cell'], r['flip'] = rq.choice(('pa2', 'pb3')), 'face'
            else:
                r['cell'], r['flip'] = rq.choice(('pa3', 'ta2')), 'face'
        else:
            if a > 115:
                r['cell'], r['flip'] = rq.choice(('pa3', 'pb3', 'pa3', 'tb2', 'pb3', 'pa2', 'pb2', 'pc3')), 'face'
            elif a > 65:
                r['cell'], r['flip'] = rq.choice(('pa2', 'pb2', 'pc3')), 'face'
            else:
                r['cell'], r['flip'] = rq.choice(('pc1', 'pb1', 'pa1', 'pc1')), rq.random() < 0.5
        if r['flip'] == 'face' and kind == 'ph18_man' and r['cell'] in ('pa1', 'tb2'):
            r['flip'] = rq.random() < 0.5                       # (straight back drawings: a free mirror)
        if r['flip'] == 'face' and kind == 'ph18_woman' and r['cell'] in ('pa3', 'pb3', 'tb2'):
            r['flip'] = rq.random() < 0.5
    # round 3: nobody near the crowd camera faces it (front cells near the lens -> back / side cells)
    if CAMN == 'crowd2018':
        for nm, kind, x, y, face in CROWD:
            r = POSE[nm]
            if (Vector((x, y, 0)) - Vector((CR_C0.x, CR_C0.y, 0))).length < 4.5:
                if kind == 'ph18_woman' and r['cell'] in ('pa1', 'pb1', 'pc1'):
                    r['cell'], r['flip'] = rq.choice(('pa3', 'pb3', 'tb2', 'pc3', 'pb2')), rq.random() < 0.5
                elif kind == 'ph18_man' and r['cell'] in ('pa3', 'ta2'):
                    r['cell'], r['flip'] = rq.choice(('pa1', 'tb2', 'pb3')), rq.random() < 0.5
    # the officer: profile rope cells when the camera sees him side-on, the 3/4 back ones from behind
    fo = (Vector((FRX + 0.58, FRY - 0.5, 0)) - Vector((OFF18.x, OFF18.y, 0))).normalized()
    ao = math.degrees(math.acos(max(-1.0, min(1.0, fo.dot((CAMP_MID - OFF18).to_2d().normalized().to_3d())))))
    pre = 'pa' if ao > 112 else 'pb'
    POSE['officer'].update(cell=pre + '3n', flip='face', beats=[(a_, b_, {'cell': pre + c[1] + 'n'}) for a_, b_, c in OFF_BEATS])   # (round 4: 'n' = drawn rope erased)
    # (bell2018's foreground is the pigeons crossing the lens after the first strike and the officer's rope; a woman's
    # raised phone at the left edge was tried and read as a beige blob at 85 mm)


def card_plane(name, img, w, h, origin='bottom'):
    """a flat card (the kit's card shading: lit + a little emission, hashed alpha) w x h m in its local XY plane, facing +Z"""
    me = bpy.data.meshes.new(name)
    y0 = 0.0 if origin == 'bottom' else -h / 2
    me.from_pydata([(-w / 2, y0, 0), (w / 2, y0, 0), (w / 2, y0 + h, 0), (-w / 2, y0 + h, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='uv')
    for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = co
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    t.interpolation = 'Cubic'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    b.inputs['Specular IOR Level'].default_value = 0.0
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 0.45
    nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    m.blend_method, m.shadow_method = 'HASHED', 'HASHED'
    m.use_backface_culling = False
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
# ---- crowd2018's foreground phone: a woman filming (ph18_woman pa3, back view), 0.7 m from the lens, the bell on her
# screen (the screen pixels of the drawing re-filled with a still of the bell), soft once the focus racks to the bell
if E2018 and CAMN == 'crowd2018':
    cell = os.path.join(ROOT, 'tests', 'ep3_preview', 'balangiga', 'fg_phone_pa3.png')   # made by ep3/blender/fg_phone.py
    if not os.path.exists(cell):
        cell = os.path.join(SPR, 'c_ph18_woman', 'pa3.png')
    img = bpy.data.images.load(cell)
    hc = 1.56 * 0.93 * img.size[1] / 633
    wc = hc * img.size[0] / img.size[1]
    u_, v_ = float(os.environ.get('PHONE_U', '1.02')), 1.0 - 62 / 631   # her phone's right half (beside her head)
    fp = card_plane('fg_phone', img, wc, hc)
    p0, fw0, rt0, up0, _ = cam_frame(0)
    zf = -Vector((fw0.x, fw0.y, 0)).normalized()
    xax = Vector((0, 0, 1)).cross(zf)
    fp.rotation_euler = Matrix((xax, Vector((0, 0, 1)), zf)).transposed().to_euler()
    fp.location = CR_PH - xax * (u_ - 0.5) * wc - Vector((0, 0, 1)) * v_ * hc
    print('BALANGIGA fg phone at', tuple(round(c, 2) for c in fp.location), 'card', round(wc, 2), 'x', round(hc, 2), flush=True)

# ---- the empty belfry's soft foreground: a cut rope hanging from the tie beam near the lens
if EMPTY and CAMN == 'belfry_empty':
    top_fg = Vector((TX0 + 1.6, TCY + 0.78, BF + BH - 0.1))
    soft_rope('rope_cut_fg', lambda f: (top_fg, top_fg + Vector((0.02, 0.0, -2.55))), 0.032, ROPE_DK, n=9, sag=0.02,
              sway=lambda f: Vector((0.05 * math.sin(2 * math.pi * f / FPS / 3.7), 0.03 * math.sin(2 * math.pi * f / FPS / 5.1 + 1.0), 0)),
              free_end=True, hz=0.8, zeta=0.12)

# ---- pigeons (round 2: the pigeon card set, c_pigeon). Perched birds are cards turned to the camera about z; flying
# birds are screen-parallel cards whose drawing is picked from the bird's motion seen by the camera: the side flap
# (fs, mirrored to the way it crosses the frame, tilted with its climb) or, going toward / away from the lens overhead,
# the from-below flap (fb, rolled so the head leads). Flaps and take-offs are flipbooks on twos; paths are simple
# eased curves keyed every frame.
PG_D = os.path.join(SPR, 'c_pigeon')
PG_SET = json.load(open(os.path.join(PG_D, 'set.json'), encoding='utf-8'))
PG_CELLS = {c['name']: c for c in json.load(open(os.path.join(PG_D, 'cells.json'), encoding='utf-8'))}
PG_IMG = {}
BIRDS = []


def bird(name, perch, take_off=None, path=None, cell0='ps1', flip=None, dur=2.4):
    """a pigeon perched at `perch` (feet), drawn cell0; if take_off (frame) it launches (to1-3) and flies path(u)->pos
    over dur seconds"""
    rb = random.Random(zlib.crc32(name.encode()))
    track = []
    ph = rb.randint(0, 5)
    for f in range(NK):
        if take_off is None or f < take_off:
            track.append(('perch', Vector(perch), cell0))
            continue
        k = (f - take_off)
        if k < 6:                                               # the take-off, on twos
            pos = Vector(perch) + (path(0.012 * k) - Vector(perch)) * 0.25 + Vector((0, 0, 0.03 * k))
            track.append(('to', pos, 'to%d' % (1 + k // 2)))
            continue
        u = min(1.0, (k - 6) / (dur * FPS))
        track.append(('fly', path(u), None, (k // 2 + ph) % 6))
    BIRDS.append((name, track, flip if flip is not None else rb.random() < 0.5))


def build_birds():
    m_px = PG_SET['m_per_px']
    for name, track, flip0 in BIRDS:
        root = empty('pg_' + name, (0, 0, 0))
        cells = {}

        def plane(cell):
            if cell not in cells:
                if cell not in PG_IMG:
                    PG_IMG[cell] = bpy.data.images.load(os.path.join(PG_D, cell + '.png'), check_existing=True)
                g = cell[:2]
                w, h = PG_CELLS[cell]['w'] * m_px[g], PG_CELLS[cell]['h'] * m_px[g]
                ob = card_plane(f'pg_{name}_{cell}', PG_IMG[cell], w, h, origin='bottom' if g in ('ps', 'to') else 'centre')
                ob.parent = root
                ob.hide_render = True
                ob.keyframe_insert('hide_render', frame=0)
                cells[cell] = ob
            return cells[cell]
        shown = []
        for f, tr in enumerate(track):
            p_c, fw, rt, up, _ = cam_frame(f)
            mode, pos = tr[0], tr[1]
            sx, roll = 1.0, 0.0
            if mode in ('perch', 'to'):
                cell = tr[2]
                z_ = (p_c - pos)
                z_.z = 0
                z_ = z_.normalized() if z_.length > 1e-6 else -fw
                R3 = Matrix((Vector((0, 0, 1)).cross(z_), Vector((0, 0, 1)), z_)).transposed()
                sx = -1.0 if flip0 else 1.0
            else:
                prv = track[max(0, f - 1)][1] if f else pos
                nxt = track[min(NK - 1, f + 1)][1]
                v = nxt - prv
                vx, vy, vz = v.dot(rt), v.dot(up), v.dot(fw)
                vs = math.hypot(vx, vy)
                d_ = (pos - p_c).dot(fw)
                if abs(vz) > 1.6 * vs and (pos - p_c).dot(up) > -0.2 * max(d_, 0.1):
                    cell = 'fb%d' % (1 + tr[3])
                    roll = math.atan2(vy, vx) - math.pi / 2 if vs > 1e-4 else 0.0
                else:
                    cell = 'fs%d' % (1 + tr[3])
                    sx = -1.0 if vx < 0 else 1.0
                    roll = max(-0.45, min(0.45, math.atan2(vy, abs(vx) + 1e-6))) * sx
                R3 = cam_rot(f) @ Matrix.Rotation(roll, 3, 'Z')
            root.location = pos
            root.rotation_euler = R3.to_euler()
            root.scale = (sx, 1, 1)
            for path_ in ('location', 'rotation_euler', 'scale'):
                root.keyframe_insert(path_, frame=f)
            ob = plane(cell)
            if not shown or shown[-1] != cell:
                if shown:
                    prev = cells[shown[-1]]
                    prev.hide_render = True
                    prev.keyframe_insert('hide_render', frame=f)
                ob.hide_render = False
                ob.keyframe_insert('hide_render', frame=f)
                shown.append(cell)
        _const(root)
        for ob in cells.values():
            _const(ob)


def arc(p0, p1, lift, side=Vector((0, 0, 0)), ease=0.6):
    """an eased curve p0 -> p1 bowed by `lift` (z) and `side`"""
    p0, p1 = Vector(p0), Vector(p1)

    def f(u):
        s_ = u * (1 - ease) + ease * u * u * (3 - 2 * u)
        return p0.lerp(p1, s_) + Vector((0, 0, lift)) * 4 * s_ * (1 - s_) + side * math.sin(math.pi * s_)
    return f


S0 = STRIKES[0][0] if STRIKES else round(1.4 * FPS)
# ---- round 3: 3D pigeons (pigeon3d.py: low-poly rock pigeon, armature, procedural perch / take-off / flight / wheel).
# The round 2 card birds below stay in the file for reference (PIGCARDS=1 brings them back); the shots use these.
PGN = {'__name__': 'pigeon3d'}
exec(compile(open(os.path.join(HERE, 'pigeon3d.py'), encoding='utf-8').read(), os.path.join(HERE, 'pigeon3d.py'), 'exec'), PGN)
PIGS = []


def through(p0, m, p2):
    """a quadratic Bezier from p0 to p2 passing through m at u = 0.5"""
    p0, m, p2 = Vector(p0), Vector(m), Vector(p2)
    p1 = 2 * m - 0.5 * (p0 + p2)
    return lambda u: p0 * (1 - u) ** 2 + p1 * 2 * u * (1 - u) + p2 * u * u


def yaw_to(d):
    """the perched yaw (deg) that faces horizontal direction d"""
    return math.degrees(math.atan2(-d.x, d.y))


if os.environ.get('PIGCARDS'):
    pass
elif CH15:                                                     # ch 15: a few roosting on the trusses, two going home (balangiga_ch15.py)
    PIGS.extend(ch15_pigeons(PGN['Pigeon'], through))
elif E2018 and CAMN in ('bell2018', 'crowd2018'):
    # round 4: hero moments. bell2018 (85 mm, so 60-120 px of wingspan means 12-25 m out): on the first strike ten birds
    # drop off the truss chords into the band of sky between the bell and the far roof edge and fly out under the eave,
    # mostly away from the lens (slow across the frame: 1-3 s in frame each); two come toward the lens and peel off
    # sideways at ~3 m (big, soft, quick). crowd2018: four cross above the church plaza in front of the facade
    # (16-20 m, ~35-40 px). The burst is over by the crowd shot (same clock), so no truss birds there.
    rb = random.Random(1218)

    def arcz(y):
        return 6.5 + 3.4 * math.sin(math.pi * (y + 12.0) / 24.0)
    if CAMN == 'bell2018':
        p_c0, fw0, rt0, up0, l0 = cam_frame(S0 + 12)
        for k in range(12):
            x0 = rb.choice((-1.0, -1.0, -6.0, 3.7)) + rb.uniform(-0.05, 0.05)
            y0 = rb.uniform(3.0, 9.5)
            perch = Vector((x0, y0, arcz(y0) - 0.6 + 0.05))
            to_ = S0 + rb.randint(0, 9)
            yaw = rb.choice((-90.0, 90.0)) + rb.uniform(-30, 30)
            if k < 2:                                          # toward the lens, peel off at ~3 m
                lat = (-1, 1)[k]
                m = p_c0 + fw0 * 6.5 + rt0 * 0.35 * lat + up0 * 0.25
                end = p_c0 + fw0 * 2.8 + rt0 * 2.6 * lat + up0 * 0.9
                PIGS.append(PGN['Pigeon'](f'truss{k}', perch=perch, yaw=yaw, takeoff=to_ + 6 + 8 * k, path=through(perch, m, end), dur=1.5))
                continue
            D = rb.uniform(11.0, 17.0)                          # into the sky band beside / above the bell, then out under the eave
            sx, sy = rb.choice((-1, 1)) * rb.uniform(0.35, 0.85), rb.uniform(0.1, 0.75)
            m = p_c0 + fw0 * D + rt0 * (sx * D * 18 / l0) + up0 * (sy * D * 10.1 / l0)
            hor = Vector((fw0.x, fw0.y, 0)).normalized()
            end = m + hor * rb.uniform(7.0, 10.0) + rt0 * (-sx) * rb.uniform(1.5, 3.5) + Vector((0, 0, rb.uniform(0.6, 1.6)))
            PIGS.append(PGN['Pigeon'](f'truss{k}', perch=perch, yaw=yaw, takeoff=to_, path=through(perch, m, end), dur=rb.uniform(2.6, 3.4)))
    else:
        for k in range(4):
            x_, z_ = rb.uniform(5.5, 7.5), rb.uniform(3.6, 4.6)          # (round 4 test: z 5-7 sat on the top edge as specks)
            a_ = Vector((x_, 17.0 + rb.uniform(-1, 1) + 2.2 * k, z_))
            b_ = Vector((x_ + rb.uniform(-2, 2), -17.0 + 2.2 * k, z_ + rb.uniform(-0.6, 0.8)))
            PIGS.append(PGN['Pigeon'](f'sky{k}', fly_t0=rb.randint(0, 10) + 6 * k, path=through(a_, a_.lerp(b_, 0.5) + Vector((0, 0, 0.7)), b_),
                                      dur=(a_ - b_).length / rb.uniform(4.6, 5.4)))
elif E1901 and CAMN in ('slip', 'high', 'breakfast'):
    rb = random.Random(1901)
    Pigeon = PGN['Pigeon']
    if CAMN == 'slip':
        # round 4: A) three on the east arch's sill by the bell (beside its swing) lift as the pull back starts and fly out
        # east through the arch into the dawn, along the lens axis (they stay in the arch's view, receding, ~2 s);
        # B) four on the west cornice lift as the camera clears the west arch and fly out ahead of it toward the square,
        # held in the lower frame (camera-relative tracks, 6-10 m out) while the camera rises, then peel off down over
        # the square. Three dawn birds cross the sky outside the east arch during the close.
        t_back = SLIP_W + 12
        for k, dy in enumerate((-0.78, 0.74, 0.86)):
            p = Vector((TX1 - 0.12, HY + dy, BF + ASILL))
            m = p + Vector((rb.uniform(5.0, 7.0), dy * 1.5, rb.uniform(0.6, 1.4)))
            end = p + Vector((rb.uniform(16.0, 22.0), dy * 5 + rb.uniform(-2, 2), rb.uniform(2.0, 4.0)))
            PIGS.append(Pigeon(f'eastsill{k}', perch=p, yaw=yaw_to(Vector((1, 0, 0))) + rb.uniform(-60, 60), takeoff=t_back + rb.randint(0, 12),
                               path=through(p, m, end), dur=rb.uniform(2.0, 2.6)))
        t_out = round((_W + 3.3) * FPS)

        def rel_track(perch, launch, sx0, sy0, D0, sx1, sy1, D1, t_peel, seed):
            rr_ = random.Random(seed)
            ph_ = rr_.uniform(0, 6.28)

            def tr(tt):
                f = launch + Pigeon.TK + tt * FPS
                c, fw_, rt_, up_, ln = cam_frame(min(f, NK - 1))
                u = min(1.0, tt / 2.4)
                sx = sx0 + (sx1 - sx0) * u + 0.06 * math.sin(tt * 2.1 + ph_)
                sy = sy0 + (sy1 - sy0) * u + 0.04 * math.sin(tt * 2.9 + ph_ * 1.3)
                D = D0 + (D1 - D0) * u
                if tt > t_peel:                                 # peel off down and away over the square
                    q = (tt - t_peel)
                    sy -= 0.35 * q * q
                    D += 9.0 * q
                rel = c + fw_ * D + rt_ * (sx * D * 18 / ln) + up_ * (sy * D * 10.1 / ln)
                return perch.lerp(rel, smoother(min(1.0, tt / 0.8)))
            return tr
        for k, dy in enumerate((-2.2, -1.5, 1.6, 2.3)):
            p = Vector((TX0 - 0.12, TCY + dy, BF - 0.09))
            la = t_out + 3 * k + rb.randint(0, 3)
            sx0 = (-0.15, -0.35, 0.1, -0.55)[k]
            PIGS.append(Pigeon(f'westout{k}', perch=p, yaw=yaw_to(Vector((-1, 0, 0))) + rb.uniform(-50, 50), takeoff=la,
                               track=rel_track(p, la, sx0, -0.75, 6.0, sx0 - 0.25, -0.45 + 0.1 * k, 8.5 + 0.6 * k, 3.0 + 0.25 * k, 40 + k)))
        for k in range(3):
            y0 = TCY - 26 + rb.uniform(-3, 3)
            a_ = Vector((TX1 + rb.uniform(18, 30), y0, BF + rb.uniform(2.5, 6.0)))
            b_ = a_ + Vector((rb.uniform(-4, 4), 52.0, rb.uniform(-1, 2)))
            PIGS.append(Pigeon(f'dawn{k}', fly_t0=round(rb.uniform(0.2, 1.6) * FPS), path=through(a_, a_.lerp(b_, 0.5) + Vector((0, 0, 1.2)), b_), dur=6.0))
    if CAMN == 'breakfast':
        # round 4: two on the tower parapet (specks: 50 mm at 60 m); two cross the square 18-22 m out early; a flock of
        # nine lifts off the tower parapet on a ring ~2.2 s before the cut and comes over the square toward the lens
        BF_C, BF_F = cam_frame(0)[0], cam_frame(0)[1]
        BF_R = BF_F.cross(Vector((0, 0, 1))).normalized()
        for k, (x, y) in enumerate(((TX0 + 0.25, TY0 + 1.4), (TX0 + 0.25, TY1 - 1.1))):
            PIGS.append(Pigeon(f'parapet{k}', perch=Vector((x, y, BF + BH + 0.9)), yaw=yaw_to(Vector((-1, 0.2 * k, 0)))))
        for k in range(2):
            P_ = BF_C + BF_F * (14.0 + 4.0 * k) + Vector((0, 0, 1.4 + 0.6 * k))
            a_, b_ = P_ + BF_R * 9.0, P_ - BF_R * 9.0
            PIGS.append(Pigeon(f'cross{k}', fly_t0=14 + 10 * k, path=through(a_, a_.lerp(b_, 0.5) + Vector((0, 0, 0.6)), b_), dur=3.0 + 0.3 * k))
        cut_l = ED['CUT_BLACK_G'] - G_START
        rings = [f_ for f_, _, _ in STRIKES if f_ <= cut_l - 62]
        t_fl = rings[-1] if rings else cut_l - 58
        if CAM10 == 'breakfast10':                              # (ch 10 B4: the hut birds lift at local 236)
            t_fl = 234 + 24
        for k in range(9):
            p = Vector((TX0 + 0.25 + rb.uniform(0, 0.3), TY0 + 0.6 + k * (TW - 1.2) / 8, BF + BH + 0.9))
            m = p.lerp(BF_C, 0.45) + Vector((rb.uniform(-3, 3), rb.uniform(-3, 3), rb.uniform(-1.0, 1.5)))
            # round 5: they come in nearer (9-13 m at the cut, 50-75 px) and a little quicker, so the ring reads on them
            end = BF_C + BF_F * rb.uniform(9.0, 13.0) + BF_R * rb.uniform(-2.5, 1.5) + Vector((0, 0, rb.uniform(0.9, 1.8)))
            PIGS.append(Pigeon(f'flock{k}', perch=p, yaw=yaw_to(Vector((-1, 0, 0))) + rb.uniform(-40, 40), takeoff=t_fl + rb.randint(0, 5),
                               path=through(p, m, end), dur=rb.uniform(2.1, 2.5)))
        # round 5: three on the near nipa hut's upper thatch skirt (frame left, ~19 m: ~45 px of span), perched from the
        # start (head turns, shuffles), they lift on the same ring and fly off right across the square toward the church
        Th = Matrix.Rotation(math.radians(30.0), 3, 'Z')
        for k, ly in enumerate((-2.55, -1.85, -1.05)):
            p = Vector((-23.0, -13.0, 0.0)) + Th @ Vector((-2.8, ly, 4.74 + 0.02))
            m = p + BF_R * rb.uniform(5.0, 7.0) + BF_F * rb.uniform(2.0, 4.0) + Vector((0, 0, rb.uniform(1.0, 2.0)))
            end = p + BF_R * rb.uniform(22.0, 28.0) + BF_F * rb.uniform(14.0, 20.0) + Vector((0, 0, rb.uniform(4.0, 7.0)))
            PIGS.append(Pigeon(f'hut{k}', perch=p, yaw=yaw_to(-BF_F) + rb.uniform(-70, 70), takeoff=t_fl + 2 + 3 * k + rb.randint(0, 2),
                               path=through(p, m, end), dur=rb.uniform(2.6, 3.0)))
    # a few distant birds wheeling over the square (the high end of the slip, the high view, breakfast)
    WH = [((-4.0, -6.0, 21.0), 8.0, 8.5), ((-12.0, 4.0, 18.0), 6.5, 7.2), ((2.0, -14.0, 23.0), 10.0, 9.4), ((-8.0, -2.0, 19.5), 5.5, 6.6)]
    if CAMN == 'breakfast':
        WH = [((12.0, -9.0, 19.0), 6.0, 7.8), ((8.0, -4.0, 22.0), 7.5, 9.0), ((16.0, -14.0, 20.0), 5.0, 6.9)]
    for k, (c, r, per) in enumerate(WH):
        for j in range(2 if CAMN != 'breakfast' else 1):
            PIGS.append(PGN['Pigeon'](f'wheel{k}_{j}', wheel=dict(c=c, r=r + 0.8 * j, period=per, phase=rb.uniform(0, 6.28) + 0.5 * j,
                                                              dir=rb.choice((-1, 1)), bob=0.8, sq=0.8)))
if PIGS:
    PKIT = PGN['Kit'](sc, mat)
    for b in PIGS:
        PKIT.bake(b, NK, FPS)
    rep = PGN['near_lens_report'](PIGS, cam_frame, NK)
    print('BALANGIGA pigeons3d', len(PIGS), 'faces', PKIT.nfaces, 'first strike', S0, '; closest in frame (name, frame, m):', rep[:5], flush=True)
    # round 4: readable-bird count: frames (of the edit's frames for this render) where a bird is inside the frame and
    # its wingspan projects to >= 24 px at the render size (occlusion not tested)
    _wpx = int(os.environ.get('PX', '1920x1080').split('x')[0]) * SCALE / 100
    _rng = range(NK)
    if ON_CLOCK:
        _ins = [(a - st, b - st) for nm_, er_, cm_, st, a, b in ED['EDIT'] if (er_, cm_) == (ERA, CAMN)]
        _rng = [f for f in range(NK) if any(a <= f <= b for a, b in _ins)]
    _rd, _mx = [], 0.0
    for f in _rng:
        c_, fw_, rt_, up_, ln_ = cam_frame(f)
        n_ = 0
        for b in PIGS:
            ob = b.objects[0]
            act = ob.animation_data.action if ob.animation_data else None
            fcs = [act.fcurves.find('location', index=i) if act else None for i in range(3)]
            p_ = Vector([fcs[i].evaluate(f) if fcs[i] else ob.location[i] for i in range(3)])
            d_ = p_ - c_
            z_ = d_.dot(fw_)
            if z_ < 0.3:
                continue
            hx_ = 18.0 / ln_
            if abs(d_.dot(rt_) / z_) < hx_ and abs(d_.dot(up_) / z_) < hx_ * 9 / 16:
                span = 0.65 * b.size * (ln_ / 36.0 * _wpx) / z_
                if span >= 24:
                    n_ += 1
                    _mx = max(_mx, span)
        _rd.append(n_)
    BIRD_READ = (sum(1 for n_ in _rd if n_ >= 1), sum(1 for n_ in _rd if n_ >= 2), len(_rd), round(_mx))
    print('BALANGIGA readable birds (frames with >=1, >=2, of frames, max span px):', BIRD_READ, flush=True)
    if rep and rep[0][2] < 1.5:
        print('BALANGIGA WARNING: a pigeon inside 1.5 m of the lens', rep[0], flush=True)
if os.environ.get('PIGCARDS'):                                  # round 2 card birds (kept for reference)
    if E2018 and CAMN in ('bell2018', 'crowd2018', 'slip'):
        # pigeons on the roof trusses' lower chords above and beyond the bell; they burst on the first strike, out over the
        # camera (three cross close to the lens, soft)
        def arcz(y):
            return 6.5 + 3.4 * math.sin(math.pi * (y + 12.0) / 24.0)
        rb = random.Random(1218)
        p_c0, fw0, rt0, up0, _ = cam_frame(S0)
        for k, (x, y) in enumerate(((-1.0, 3.4), (-1.0, 4.9), (-1.0, 6.6), (-1.0, 8.2), (-6.0, 4.1), (-6.0, 5.9), (-6.0, 7.6),
                                    (-1.0, 9.6), (-6.0, 2.6), (3.7, 5.0), (-11.0, 6.0), (-11.0, 3.0), (-1.0, 1.6), (-6.0, 9.0))):
            perch = Vector((x + rb.uniform(-0.04, 0.04), y, arcz(y) - 0.6 + 0.05))
            near = k in (0, 4, 12) and CAMN == 'bell2018'
            if near:                                               # through the frame, just past the lens
                tgt = p_c0 + rt0 * rb.uniform(-0.9, 0.9) + up0 * rb.uniform(0.35, 0.8) - fw0 * rb.uniform(1.0, 3.0)
            else:
                tgt = p_c0 + rt0 * rb.uniform(-6, 6) + up0 * rb.uniform(2.5, 5.0) - fw0 * rb.uniform(4.0, 10.0)
            bird(f'truss{k}', perch, take_off=S0 + rb.randint(0, 7), path=arc(perch, tgt, -1.2 if near else rb.uniform(-0.8, 0.6),
                 side=rt0 * rb.uniform(-1.2, 1.2)), cell0=rb.choice(('ps1', 'ps1', 'ps2', 'ps3')), dur=rb.uniform(1.6, 2.6))
    elif E1901 and CAMN in ('slip', 'high'):
        # roosting in the belfry (on the side beams, the joists, the sills) and outside on the west cornice; they lift as the
        # camera passes on its way out (the slip), flying off away from the tower
        rb = random.Random(1901)
        spots = []
        for side in ('E', 'N'):
            M = hs_matrix(HEAD[side], HEAD[side].rotation_euler.x)
            for dx in (-0.62, 0.55):
                spots.append((M @ Vector((dx, 0.0, BEAM_H / 2)), 'in', M.to_3x3() @ Vector((0, 1, 0))))
        for (x, y) in ((IX0 + 1.4, IY0 + 0.25), (IX0 + 3.2, IY1 - 0.3)):
            spots.append((Vector((x, y, BF + BH - 0.32)), 'in', Vector((0, 1 if y > TCY else -1, 0))))
        for y in (TCY - 0.55, TCY + 0.6):                          # the west arch sill
            spots.append((Vector((TX0 + 0.25, y, BF + ASILL)), 'out', Vector((-1, 0, 0))))
        for y in (TY0 + 0.8, TY0 + 1.9, TY1 - 1.2, TY1 - 0.5):      # the west cornice-sill, outside
            spots.append((Vector((TX0 - 0.12, y, BF - 0.09)), 'out', Vector((-1, 0, 0))))
        for k, (p, where, out) in enumerate(spots):
            to_ = round((rb.uniform(2.9, 3.8) if where == 'in' else rb.uniform(4.1, 5.0)) * FPS) if CAMN == 'slip' else None
            dest = p + out.normalized() * rb.uniform(9, 16) + Vector((rb.uniform(-4, 4), rb.uniform(-4, 4), rb.uniform(3, 7)))
            if where == 'in':
                dest = p + Vector((0, 0, 0.4)) + out.normalized() * rb.uniform(8, 14) + Vector((0, 0, rb.uniform(1, 3)))
            bird(f'roost{k}', p, take_off=to_, path=arc(p, dest, rb.uniform(0.5, 1.5)), cell0=rb.choice(('ps1', 'ps1', 'ps2', 'ps3')), dur=rb.uniform(2.0, 3.0))
    build_birds()
    print('BALANGIGA pigeons', len(BIRDS), 'first strike', S0, flush=True)

# ================================================================ render
CX_ = {'__name__': 'card_extras'}
exec(compile(open(os.path.join(EP2, 'card_extras.py'), encoding='utf-8').read(), os.path.join(EP2, 'card_extras.py'), 'exec'), CX_)
if os.environ.get('CARDS'):
    CX_['install']()
CP['install']()
W_, H_ = (int(v) for v in os.environ.get('PX', '1920x1080').split('x'))
if E2018 and 'build_rope18' in globals():
    # round 4: the officer's rope into his drawn fist (see build_rope18). Swap the cards in now, give the officer's set the
    # rope-erased cells, step the frames to read where the hook puts his card and which drawing it shows.
    HANDS = [None] * NK
    _G = CP['_hook']()
    _oc = None
    if _G:
        _G['_before_render']()
        _oc = next((c for c in _G['_state']['cards'] if c['root'].name == 'officer'), None)
    if _oc and _oc['ss']:
        for k_ in ('pa1', 'pa2', 'pa3', 'pb1', 'pb2', 'pb3'):
            _oc['ss']['cells'][k_ + 'n'] = dict(_oc['ss']['cells'][k_], name=k_ + 'n')
        # round 5: bell2018 shows his fist near the lens: the 3x crisp cells (ep3/tools/officer_hires_cells.py; same
        # aspect, so the card size is unchanged; the other cells copied as they are)
        _hi = os.path.join(_oc['ss']['dir'], 'hi3')
        if CAMN == 'bell2018' and os.path.isdir(_hi) and not os.environ.get('NOHI'):
            import shutil
            for fn_ in os.listdir(_oc['ss']['dir']):
                if fn_.endswith('.png') and not os.path.exists(os.path.join(_hi, fn_)):
                    shutil.copy2(os.path.join(_oc['ss']['dir'], fn_), os.path.join(_hi, fn_))
            _oc['ss'] = dict(_oc['ss'], dir=_hi)
            print('BALANGIGA officer: hi-res rope cells', _hi, flush=True)
        t_ = time.time()
        for f in range(NK):
            sc.frame_set(f)
            bpy.context.view_layer.update()
            card = _oc['card']
            node = card.data.materials[0].node_tree.nodes['sprite']
            cell = os.path.splitext(os.path.basename(node.image.filepath))[0] if node.image else ''
            base = cell[:-1] if cell.endswith('n') else cell
            if base in OFF_FIST and not card.hide_render:
                px_, py_ = OFF_FIST[base]
                iw, ih = node.image.size
                k_hi = iw / _oc['ss']['cells'][base]['w']           # (round 5: 3 for the hi-res cells)
                u_, v_ = px_ * k_hi / iw, 1.0 - py_ * k_hi / ih
                vs = card.data.vertices
                loc = Vector((vs[0].co.x + u_ * (vs[1].co.x - vs[0].co.x), 0.0, v_ * vs[3].co.z))
                fist = card.matrix_world @ loc
                c_ = cam_frame(f)[0]
                HANDS[f] = c_ + (fist - c_) * (1.0 + 0.07 / max(0.1, (fist - c_).length))
        print('BALANGIGA officer fist pre-pass', round(time.time() - t_, 1), 's; frames in a fist', sum(1 for h in HANDS if h is not None), 'of', NK, flush=True)
    else:
        print('BALANGIGA WARNING: no officer card (CARDS off?): rope ends at the old hand points', flush=True)
        for f in range(NK):
            c = off_cell(f)
            HANDS[f] = None if c == 'b3' else OFF18 + fdir * (0.34 if c == 'b1' else 0.22) + Vector((0, 0, HAND_Z[c]))
    build_rope18(HANDS)
    sc.frame_set(0)
sc.render.resolution_x, sc.render.resolution_y = W_, H_
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
if MISSING:
    print('BALANGIGA MISSING SPRITES:', MISSING, flush=True)
if MODE == 'still':
    tag = f'_f{FRAME}' if FRAME else ''
    jobs = [(FRAME, os.path.join(OUT, f'bal_{ERA}_{CAM10 or CAMN}{tag}.png'))]
    if CH10 and os.environ.get('FRAMES'):
        jobs = [(int(v), os.path.join(OUT, f'ch10_{CAM10}_f{int(v):03d}.png')) for v in os.environ['FRAMES'].split(',')]
else:
    d_ = os.path.join(OUT, CAM10 if CH10 else f'{ERA}_{CAMN}')
    os.makedirs(d_, exist_ok=True)
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(0, N, int(os.environ.get('STEP', '1')))
    if ON_CLOCK and not os.environ.get('FRAMES'):                 # round 4: only the frames the edit uses
        _ins = [(a - st, b - st) for nm_, er_, cm_, st, a, b in ED['EDIT'] if (er_, cm_) == (ERA, CAMN)]
        FR = [f for f in FR if any(a <= f <= b for a, b in _ins)]
    jobs = [(f, os.path.join(d_, f'{f:04d}.png')) for f in FR]
    if STRIKES:
        with open(os.path.join(d_, 'strikes.txt'), 'w') as fh:
            fh.write('(frame @24fps, side, clapper speed rel. bell rad/s)\n' + repr(STRIKES) + '\n')
            if ON_CLOCK:
                fh.write(f'global (master clock, G_START {G_START})\n' + repr(STRIKES_G) + '\n')
exec(open(os.environ['WB']).read()) if os.environ.get('WB') else None
print('BALANGIGA built:', ERA, CAMN, LOOK_, MODE, 'objects', len(bpy.data.objects),
      'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render), flush=True)
for f, path in jobs:
    if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t, 2), flush=True)
