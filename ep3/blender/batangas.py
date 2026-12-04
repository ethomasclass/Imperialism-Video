# Ep 3 ch 11 "The Howling Wilderness": Batangas, December 1901 (ch1011_BUILDSPEC.md 2B, 3 Z1-Z3). A town's edge: the
# road east into town, a line of white posts ACROSS it (x = 0, none on the road), stubble outside, the town inside.
#   LOOK_V2=all CAM=line|pass|dusk blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
#       --python ep3/blender/batangas.py -- <out_dir> [scale%] [still|move]
#   CAM   line (Z1, morning)  one post, then the line; truck right 2 m; the sentry and a farmer at the road
#         pass (Z2, morning)  the paper at the line: sentry pg3 mirrored holds it, the farmer waits; rack to the cart
#         dusk (Z3, dusk, ZONE=1)  the same line: empty outside, packed inside, fires; the woman with the sick child
#   FRAMES=a,b (still), FORCE=1, PX, SAMPLES, NOMB=1, FSTOP
# Coordinates: +x east = into town, +y north, z up, ground 0; the road along y = 0 (raised 0.25), the posts along x = 0.
# Every shot renders 24 frames of handle at each end (render frame f = shot-local f - 24). Log: ep3/blender/NOTES_ch1011.md.
import bpy, bmesh, math, os, sys, random, time, zlib, json
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep3_preview', 'ch1011'))
assert not OUT.upper().startswith('D:'), 'D: is off limits'
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE') or (argv[2] if len(argv) > 2 else 'still')
CAMN = os.environ.get('CAM', 'line')
CAM10 = CAMN
DUSK = CAMN == 'dusk'
ZONE = DUSK or os.environ.get('ZONE') == '1'
EP1 = os.path.join(ROOT, 'ep1', 'blender')
KIT = os.path.join(ROOT, 'tests', 'blender_church')
os.environ.setdefault('LOOK_V2_MOOD', 'night' if DUSK else 'day')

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
mesh_from, ico, cyl, empty, mat, lin = (CG[k] for k in ('mesh_from', 'ico', 'cyl', 'empty', 'mat', 'lin'))
sc = bpy.context.scene
for ob in list(bpy.data.objects):
    if ob.name not in {'sun', 'cam', 'target'}:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
FPS = 24
sc.render.fps = FPS
HD = 24
SHOT_N = {'line': 191, 'pass': 203, 'dusk': 214}[CAMN]
N = SHOT_N + 2 * HD
NK = N
sc.frame_start, sc.frame_end = 0, N - 1
TQ = [math.floor(f / FPS * 12) / 12 for f in range(NK + 4)]
KF = list(range(0, NK, 2))
T0 = time.time()
exec(compile(open(os.path.join(HERE, 'ch1011_kit.py'), encoding='utf-8').read(), os.path.join(HERE, 'ch1011_kit.py'), 'exec'), globals())


def L10(f):
    return f - HD


def smoother(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


# ============================================================================================ cameras (first: cards face them)
CAMK = []


def CARD_CAM(f):
    f = max(0, min(NK - 1, f))
    p, a = CAMK[f][0], CAMK[f][1]
    fw = (a - p).normalized()
    rt = fw.cross(Vector((0, 0, 1))).normalized()
    return p, fw, rt, rt.cross(fw)


def proj(pt, f):
    p, fw, rt, up = CARD_CAM(f)
    v = Vector(pt) - p
    z = max(1e-4, v.dot(fw))
    fpx = CAMK[f][2] / 36.0 * 1920
    return 0.5 + fpx * v.dot(rt) / z / 1920, 0.5 + fpx * v.dot(up) / z / 1080


def depth(pt, f):
    p, fw, rt, up = CARD_CAM(f)
    return (Vector(pt) - p).dot(fw)


def ease_path(p0, p1, f, n, a0=0.6, a1=0.1):
    p0, p1 = Vector(p0), Vector(p1)
    u = L10(f) / n
    e = a0 * u if u < 0 else (1.0 + a1 * (u - 1.0) if u > 1 else k_ease(u, a0, a1))
    return p0 + (p1 - p0) * e


def hdg(deg_e_of_n, pitch=0.0):
    a = math.radians(90 - deg_e_of_n)
    t = math.radians(pitch)
    return Vector((math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t)))


Z1A, Z1B = Vector((0.17, -8.8, 0.75)), Vector((2.17, -8.6, 0.75))   # (r2: closer and lower, the post at (0, -8): the people
# and the posts carry the frame, not the stubble; was (0.17, -12.8, 1.0))
if CAMN == 'line':
    D = hdg(6.0, 1.0)
    for f in range(NK):
        p = ease_path(Z1A, Z1B, f, SHOT_N, a0=0.5, a1=0.3)
        CAMK.append((p, p + D * 30.0, 35.0))
    LENS_F = 2.8
elif CAMN == 'pass':
    D = hdg(0.0, -3.0)
    c0 = Vector((float(os.environ.get('Z2_X', '0.15')), float(os.environ.get('Z2_Y', '-8.5')), 1.5))
    for f in range(NK):
        p = ease_path(c0, c0 + Vector((0, 0.4, 0)), f, SHOT_N, a0=0.6, a1=0.35)
        CAMK.append((p, p + D * 30.0, 50.0))
    LENS_F = 2.8
else:
    D = hdg(6.0, 1.0)
    z1_end = ease_path(Z1A, Z1B, HD + 191 - 1, 191, a0=0.5, a1=0.3)     # (Z1's last frame: the match)
    for f in range(NK):
        u = L10(f) / SHOT_N
        e = 0.3 * 0.523 * u if u < 0 else (1.0 + 0.25 * (u - 1) if u > 1 else k_ease(u, 0.3 * 0.523 * 1.0, 0.25))
        p = z1_end + Vector((1.0, 0.0, 0.0)) * e
        CAMK.append((p, p + D * 30.0, 35.0))
    LENS_F = 2.8

# ============================================================================================ materials
def nmat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree


def whitewash():
    m, nt = nmat('whitewash')
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.95
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (22.0, 22.0, 1.4)
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0
    nz.inputs['Detail'].default_value = 4.0
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    rp = nt.nodes.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.38, 0.66
    rp.color_ramp.elements[0].color = lin('#bfae8e')
    rp.color_ramp.elements[1].color = lin('#efebe2')
    nt.links.new(nz.outputs['Fac'], rp.inputs['Fac'])
    sz = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sz.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.22, 0.12
    nt.links.new(sz.outputs[2], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMixRGB')
    mx.inputs['Color2'].default_value = lin('#8a7558')
    nt.links.new(mr.outputs['Result'], mx.inputs['Fac'])
    nt.links.new(rp.outputs['Color'], mx.inputs['Color1'])
    nt.links.new(mx.outputs['Color'], b.inputs['Base Color'])
    return m


def sawali_mat(c0, c1, name):
    m, nt = nmat(name)
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 1.0
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sx = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sx.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath')
    ad.operation = 'ADD'
    nt.links.new(sx.outputs[0], ad.inputs[0])
    nt.links.new(sx.outputs[1], ad.inputs[1])
    cb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(ad.outputs[0], cb.inputs[0])
    nt.links.new(sx.outputs[2], cb.inputs[1])
    ck = nt.nodes.new('ShaderNodeTexChecker')
    ck.inputs['Scale'].default_value = 9.0
    ck.inputs['Color1'].default_value = lin(c0)
    ck.inputs['Color2'].default_value = lin(c1)
    nt.links.new(cb.outputs[0], ck.inputs['Vector'])
    nt.links.new(ck.outputs['Color'], b.inputs['Base Color'])
    return m


WW = whitewash()
SAW = sawali_mat('#b39a6a', '#8f774c', 'sawali_a')
SAW2 = sawali_mat('#a88d5e', '#c4ab78', 'sawali_b')
DUST, DUST_DK, RUT = '#d9c79d', '#c4b086', '#b39f78'
STUB = ['#c9a960', '#b89a55', '#d4b46a', '#a88d4c']
FIELD = '#a48f5c' if not DUSK else '#8a7b58'
GRASS = ['#8f8f52', '#7d8a4e', '#9a9458']

# ============================================================================================ ground, road, ditches, fields
GB = KB()
GB.poly([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)], FIELD)


def hw(x):
    return 2.5 + 0.75 * smoother(1.0 - (abs(x) - 12.0) / 6.0)


xs = [-200 + i * 1.0 for i in range(401)]
for x0, x1 in zip(xs, xs[1:]):
    a, b_ = hw(x0), hw(x1)
    GB.poly([(x0, -a - 0.6, 0.0), (x1, -b_ - 0.6, 0.0), (x1, -b_, 0.25), (x0, -a, 0.25)], [(0, 1, 2, 3)], '#bba680')
    GB.poly([(x0, a, 0.25), (x1, b_, 0.25), (x1, b_ + 0.6, 0.0), (x0, a + 0.6, 0.0)], [(0, 1, 2, 3)], '#bba680')
    GB.poly([(x0, -a, 0.25), (x1, -b_, 0.25), (x1, b_, 0.25), (x0, a, 0.25)], [(0, 1, 2, 3)], DUST)
    for yr in (-0.7, 0.7):                                   # the wheel ruts
        GB.poly([(x0, yr - 0.14, 0.253), (x1, yr - 0.14, 0.253), (x1, yr + 0.14, 0.253), (x0, yr + 0.14, 0.253)], [(0, 1, 2, 3)], RUT)
    GB.poly([(x0, -0.18, 0.254), (x1, -0.18, 0.254), (x1, 0.18, 0.254), (x0, 0.18, 0.254)], [(0, 1, 2, 3)], '#b8aa6a')   # the grass crown
    for s_ in (-1, 1):                                       # the ditches with dry grass
        yy = s_ * (max(a, b_) + 0.6)
        GB.poly([(x0, yy, 0.004), (x1, yy, 0.004), (x1, yy + s_ * 0.9, 0.004), (x0, yy + s_ * 0.9, 0.004)], [(0, 1, 2, 3)] if s_ > 0 else [(3, 2, 1, 0)], '#8a8050')
rr = random.Random(1901)
for k in range(260):                                         # hoof pocks and dung on the road
    x = rr.uniform(-60, 60)
    y = rr.uniform(-hw(x) + 0.2, hw(x) - 0.2)
    r_ = rr.uniform(0.04, 0.09)
    GB.poly([(x + r_ * math.cos(a), y + r_ * math.sin(a), 0.255) for a in [i * 1.047 for i in range(6)]], [tuple(range(6))], rr.choice(('#b9a37a', '#a8956e', '#6e5a3e' if k % 9 == 0 else '#bda67c')))
# paddy dikes every 20 m (outside), rows of stubble (tuft cards near the lenses), the footpath on a dike
for yv in range(-80, 200, 20):
    if abs(yv) < 6:
        continue
    for side in (-1, 1):
        x0_, x1_ = (-400, -1.0) if side < 0 else (1.5, 400)
        if ZONE and side > 0 and yv < 60:
            continue
        GB.box(x0_, yv - 0.35, 0.0, x1_, yv + 0.35, 0.16, '#9a8558')
for xv in range(-400, 400, 20):
    if abs(xv) < 2:
        continue
    for y0_, y1_ in ((-80, -4.6), (4.6, 200)):
        if ZONE and xv > 0 and y1_ > 0:
            y0_ = 60
        GB.box(xv - 0.3, y0_, 0.0, xv + 0.3, y1_, 0.14, '#9a8558')
fp_a, fp_b = Vector((-45.0, 30.0, 0.0)), Vector((-6.0, 3.0, 0.0))
fdir = (fp_b - fp_a)
for k in range(60):
    t0, t1 = k / 60, (k + 1) / 60
    pa, pb = fp_a + fdir * t0, fp_a + fdir * t1
    nrm = Vector((-fdir.y, fdir.x, 0)).normalized() * 0.45
    GB.poly([pa - nrm + Vector((0, 0, 0.16)), pb - nrm + Vector((0, 0, 0.16)), pb + nrm + Vector((0, 0, 0.16)), pa + nrm + Vector((0, 0, 0.16))], [(0, 1, 2, 3)], '#c7b48a')
GB.build('ground')
TUFT = KB()
rt = random.Random(5)
cpos = [CAMK[0][0], CAMK[NK // 2][0], CAMK[-1][0]]
for k in range(34000):
    x, y = rt.uniform(-60, 60), rt.uniform(-20, 70)
    if abs(y) < hw(x) + 1.6:
        continue
    if ZONE and x > 1.0 and y < 70:
        continue
    dmin = min((Vector((x, y)) - c.to_2d()).length for c in cpos)
    if dmin > 14 and rt.random() < (0.9 if dmin > 32 else 0.6):
        continue
    yy = round(y / 0.7) * 0.7 + rt.uniform(-0.06, 0.06)
    h = rt.uniform(0.1, 0.18)
    col = rt.choice(STUB) if x < 0 or not ZONE else '#7d7050'
    if DUSK:
        col = rt.choice(('#9a8a64', '#8f8058', '#a39268'))
    for j in range(3):
        a = rt.uniform(0, 6.28)
        TUFT.poly([(x, yy, 0.0), (x + 0.03 * math.cos(a), yy + 0.03 * math.sin(a), 0.0), (x + 0.05 * math.cos(a + 0.4), yy + 0.05 * math.sin(a + 0.4), h)], [(0, 1, 2), (2, 1, 0)], col)
TUFT.build('stubble')
# the soft foreground stubble along the bottom of Z1 (0.6 m from the lens) and the dried wallows
for k in range(2):
    c = Vector((-14.0 - 9 * k, 9.0 + 14 * k, 0.003))
    GB2 = KB()
    GB2.poly([c + Vector((3.2 * math.cos(a) * rr.uniform(0.7, 1.1), 2.2 * math.sin(a) * rr.uniform(0.7, 1.1), 0)) for a in [i * 0.52 for i in range(12)]], [tuple(range(12))], '#8a7a62')
    for j in range(18):
        a = rr.uniform(0, 6.28)
        GB2.poly([c + Vector((0.2 * math.cos(a + 0.05), 0.2 * math.sin(a + 0.05), 0.002)), c + Vector((2.5 * math.cos(a), 1.8 * math.sin(a), 0.002)),
                  c + Vector((2.5 * math.cos(a + 0.03), 1.8 * math.sin(a + 0.03), 0.002))], [(0, 1, 2)], '#5e5344')
    GB2.build(f'wallow{k}')

# ============================================================================================ the posts (x = 0, every 4 m, none on the road)
PB = KB()
rp = random.Random(64)
POSTS = []
for k in range(-16, 17):
    y = 4.0 * k
    if y == 0:
        continue
    h = 1.10 + rp.uniform(-0.05, 0.05)
    lx, ly = math.radians(rp.uniform(-3, 3)), math.radians(rp.uniform(-3, 3))
    Rm = Matrix.Rotation(lx, 3, 'X') @ Matrix.Rotation(ly, 3, 'Y') @ Matrix.Rotation(math.radians(rp.uniform(-6, 6)), 3, 'Z')
    b = Vector((rp.uniform(-0.04, 0.04), y, -0.05))
    T_ = lambda p: tuple(b + Rm @ Vector(p))
    w = 0.07
    vs = [T_((sx * w, sy * w, 0.0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    vs += [T_((sx * w, sy * w, h - 0.06)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    vs += [T_((0, 0, h))]
    PB.poly(vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8)], '#e1e2e3')
    for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):       # wood showing on the arrises
        PB.poly([T_((sx * w * 1.005, sy * w * 1.005, 0.25)), T_((sx * w * 1.005, sy * w * 1.005, h - 0.1)), T_((sx * w * 0.93, sy * w * 1.005, h - 0.1))],
                [(0, 1, 2), (2, 1, 0)], '#8a6a48')
    PB.poly([T_((w * 1.006, -0.01, 0.5)), T_((w * 1.006, 0.004, 0.9)), T_((w * 1.006, 0.0, 0.9)), T_((w * 1.006, -0.014, 0.5))], [(0, 1, 2, 3), (3, 2, 1, 0)], '#5a4a3a')  # check crack
    POSTS.append(Vector((b.x, y, 0.0)))
_po = PB.build('posts')
for i, m_ in enumerate(_po.data.materials):
    if m_.name == '#e1e2e3':
        _po.data.materials[i] = WW

# ============================================================================================ outside: the cane, a lone tree line
CN = KB()
rc = random.Random(9)
for k in range(1400):
    x, y = rc.uniform(-40, -18), rc.uniform(14, 40)
    h = rc.uniform(2.2, 2.8)
    CN.cyl((x, y, 0), (x + rc.uniform(-0.1, 0.1), y, h), 0.02, 0.015, '#8fa05a', n=3, caps=False)
    for j in range(2):
        a = rc.uniform(0, 6.28)
        z = h * rc.uniform(0.5, 0.95)
        CN.poly([(x, y, z), (x + 0.9 * math.cos(a), y + 0.9 * math.sin(a), z - 0.35), (x + 0.9 * math.cos(a) + 0.05, y + 0.9 * math.sin(a), z - 0.3)], [(0, 1, 2), (2, 1, 0)],
                rc.choice(('#7d9450', '#8fa35e', '#a3ab62')))
cane = CN.build('cane')
wv = cane.modifiers.new('wind', 'WAVE')
wv.use_x, wv.use_y, wv.height, wv.width, wv.narrowness = True, False, 0.05, 6.0, 1.0
fkeys(cane, 'modifiers["wind"].time_offset', 0, [f * 0.5 for f in range(NK)], interp='LINEAR', squeeze=False)

# ============================================================================================ inside: houses, palms, lean-tos, the town beyond
HB = KB()


def house(x, y, yaw, w=4.0, d=4.4, fl=1.6, seed=0, saw=None):
    r_ = random.Random(seed)
    Rm = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    T = lambda px, py, pz: tuple(Vector((x, y, 0)) + Rm @ Vector((px, py, pz)))
    for i in range(3):
        for j in range(3):
            HB.cyl(T(-w / 2 + w * i / 2, -d / 2 + d * j / 2, 0), T(-w / 2 + w * i / 2, -d / 2 + d * j / 2, fl + 2.1), 0.08, 0.07, '#6e5438', n=5)
    HB.box(*T(-w / 2 - 0.1, -d / 2 - 0.1, fl)[:2], fl, *T(w / 2 + 0.1, d / 2 + 0.1, fl + 0.12)[:2], fl + 0.12, '#c2a468') if yaw % 90 == 0 else None
    ww_ = 2.0
    for (a, b_) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        p0, p1 = (a[0] * w / 2, a[1] * d / 2), (b_[0] * w / 2, b_[1] * d / 2)
        HB.poly([T(p0[0], p0[1], fl + 0.1), T(p1[0], p1[1], fl + 0.1), T(p1[0], p1[1], fl + 0.1 + ww_), T(p0[0], p0[1], fl + 0.1 + ww_)],
                [(0, 1, 2, 3), (3, 2, 1, 0)], saw or '#a1a2a3')
    HB.poly([T(-0.45, -d / 2 - 0.02, fl + 0.15), T(0.4, -d / 2 - 0.02, fl + 0.15), T(0.4, -d / 2 - 0.02, fl + 1.85), T(-0.45, -d / 2 - 0.02, fl + 1.85)],
            [(0, 1, 2, 3), (3, 2, 1, 0)], '#2f2720')
    for s_ in (-0.3, 0.3):                                   # the ladder
        HB.cyl(T(s_, -d / 2 - 1.2, 0), T(s_, -d / 2 - 0.05, fl + 0.1), 0.035, 0.035, '#c2a468', n=4)
    for k in range(5):
        t = (k + 0.5) / 5
        HB.cyl(T(-0.3, -d / 2 - 1.2 + 1.15 * t, fl * t), T(0.3, -d / 2 - 1.2 + 1.15 * t, fl * t), 0.025, 0.025, '#c2a468', n=4)
    ze, zr = fl + 0.1 + ww_, fl + 0.1 + ww_ + 2.3
    e = 0.7
    A, B_, C_, D_ = T(-w / 2 - e, -d / 2 - e, ze), T(w / 2 + e, -d / 2 - e, ze), T(w / 2 + e, d / 2 + e, ze), T(-w / 2 - e, d / 2 + e, ze)
    R0, R1 = T(-w * 0.2, 0, zr), T(w * 0.2, 0, zr)
    th = r_.choice(('#b49a62', '#a88f58', '#c2a96f'))
    HB.poly([A, B_, R1, R0], [(0, 1, 2, 3)], th)
    HB.poly([C_, D_, R0, R1], [(0, 1, 2, 3)], th)
    HB.poly([B_, C_, R1], [(0, 1, 2)], th)
    HB.poly([D_, A, R0], [(0, 1, 2)], th)
    for i in range(24):                                      # the ragged eave
        for (p0, p1) in ((A, B_), (B_, C_), (C_, D_), (D_, A)):
            p = Vector(p0).lerp(Vector(p1), i / 24)
            q = Vector(p0).lerp(Vector(p1), (i + 1) / 24)
            HB.poly([p, q, (p + q) / 2 + Vector((0, 0, -r_.uniform(0.12, 0.3)))], [(0, 1, 2), (2, 1, 0)], th)
    # a banana clump and a split-bamboo fence
    bx, by = T(w / 2 + 1.6, d / 2 + 0.8, 0)[:2]
    for j in range(4):
        HB.cyl((bx + r_.uniform(-0.4, 0.4), by + r_.uniform(-0.4, 0.4), 0), (bx, by, 2.0), 0.09, 0.07, '#7d8a52', n=5)
        a = r_.uniform(0, 6.28)
        HB.poly([(bx, by, 2.0), (bx + 1.5 * math.cos(a), by + 1.5 * math.sin(a), 2.3), (bx + 1.4 * math.cos(a + 0.3), by + 1.4 * math.sin(a + 0.3), 1.6)],
                [(0, 1, 2), (2, 1, 0)], r_.choice(('#6b8646', '#5c7740', '#8a9a52')))
    for k in range(int(w * 3)):
        p = T(-w / 2 - 1.5 + k * 0.35, -d / 2 - 2.0, 0)
        HB.box(p[0] - 0.02, p[1] - 0.02, 0, p[0] + 0.02, p[1] + 0.02, 1.0 + r_.uniform(-0.1, 0.1), '#c2a468')


HOUSES = [(9, 14, 0), (15, 23, 10), (11, 35, -5), (23, 41, 0), (30, 18, 90)]
for k, (x, y, yaw) in enumerate(HOUSES):
    house(x, y, yaw, seed=k, saw='#a1a2a3' if k % 2 else '#a1a2a4')
for k in range(24):                                          # more houses behind (the town)
    x, y = rr.uniform(14, 90), rr.uniform(48, 125)
    if (abs(x - 48) < 8 and abs(y - 95) < 8) or (abs(x - 70) < 8 and abs(y - 120) < 8) or (abs(x - 60) < 7 and abs(y - 140) < 7):
        continue
    house(x, y, rr.choice((0, 90)) + rr.uniform(-8, 8), seed=50 + k, saw='#a1a2a3' if k % 2 else '#a1a2a4')
# bahay na bato: stone ground floor, wooden upper floor with capiz-grid windows, tile roof
for (x, y) in ((48, 95), (70, 120)):
    HB.box(x - 5, y - 4, 0, x + 5, y + 4, 3.2, '#a69c8a')
    HB.box(x - 5.4, y - 4.4, 3.2, x + 5.4, y + 4.4, 6.0, '#7a5e42')
    for k in range(6):
        HB.box(x - 4.6 + k * 1.6, y - 4.45, 3.7, x - 3.6 + k * 1.6, y - 4.41, 5.4, '#e8e2cc')
        for j in range(5):
            HB.box(x - 4.6 + k * 1.6, y - 4.47, 3.7 + j * 0.34, x - 3.6 + k * 1.6, y - 4.45, 3.72 + j * 0.34, '#5a4430')
    HB.poly([(x - 6, y - 5, 6.0), (x + 6, y - 5, 6.0), (x + 3, y, 8.6), (x - 3, y, 8.6)], [(0, 1, 2, 3)], '#a8573f')
    HB.poly([(x + 6, y + 5, 6.0), (x - 6, y + 5, 6.0), (x - 3, y, 8.6), (x + 3, y, 8.6)], [(0, 1, 2, 3)], '#96503c')
    HB.poly([(x + 6, y - 5, 6.0), (x + 6, y + 5, 6.0), (x + 3, y, 8.6)], [(0, 1, 2)], '#b5654a')
    HB.poly([(x - 6, y + 5, 6.0), (x - 6, y - 5, 6.0), (x - 3, y, 8.6)], [(0, 1, 2)], '#b5654a')
# the stone church tower at (60, 140), 20 m, square, weathered
tx, ty = 60.0, 140.0
HB.box(tx - 3.5, ty - 3.5, 0, tx + 3.5, ty + 3.5, 13.0, '#a2937a')
HB.box(tx - 3.8, ty - 3.8, 13.0, tx + 3.8, ty + 3.8, 13.5, '#857a68')
HB.box(tx - 3.0, ty - 3.0, 13.5, tx + 3.0, ty + 3.0, 18.5, '#a69c8a')
for s_ in (-1, 0, 1):
    HB.box(tx - 0.6 + s_ * 1.8, ty - 3.05, 14.5, tx + 0.6 + s_ * 1.8, ty - 2.95, 17.2, '#3a332c')
HB.box(tx - 3.3, ty - 3.3, 18.5, tx + 3.3, ty + 3.3, 19.0, '#857a68')
HB.poly([(tx - 2.8, ty - 2.8, 19.0), (tx + 2.8, ty - 2.8, 19.0), (tx, ty, 20.0)], [(0, 1, 2)], '#7d4232')
HB.poly([(tx + 2.8, ty + 2.8, 19.0), (tx - 2.8, ty + 2.8, 19.0), (tx, ty, 20.0)], [(0, 1, 2)], '#7d4232')
HB.poly([(tx + 2.8, ty - 2.8, 19.0), (tx + 2.8, ty + 2.8, 19.0), (tx, ty, 20.0)], [(0, 1, 2)], '#96503c')
HB.poly([(tx - 2.8, ty + 2.8, 19.0), (tx - 2.8, ty - 2.8, 19.0), (tx, ty, 20.0)], [(0, 1, 2)], '#96503c')
HB.box(tx - 12, ty, 0, tx - 3.5, ty + 24, 9.0, '#a69c8a')                 # the nave beyond
# palms among the houses, a tree line at y = 180
PL = KB()


def palm(x, y, h, seed):
    r_ = random.Random(seed)
    a = r_.uniform(0, 6.28)
    lean = r_.uniform(0.04, 0.16)
    dv = Vector((math.cos(a), math.sin(a), 0))
    P_ = lambda s: Vector((x, y, -0.1 + h * s)) + dv * (lean * h * s ** 1.7)
    for k in range(6):
        PL.cyl(P_(k / 6), P_((k + 1) / 6), 0.18 - 0.05 * k / 6, 0.18 - 0.05 * (k + 1) / 6, '#8a7d6a', n=6, caps=False)
    top = P_(1.0)
    for k in range(12):
        ang = 6.283 * k / 12 + r_.uniform(-0.25, 0.25)
        up = r_.uniform(-0.4, 0.5)
        ca, sa = math.cos(ang), math.sin(ang)
        Lk = 3.6 * r_.uniform(0.8, 1.1)
        vs, fs = [], []
        for i in range(7):
            s = i / 6
            px, pz = Lk * s, Lk * (up * s - 0.72 * s * s)
            wd = 0.44 * math.sin(math.pi * min(1, s * 1.08)) + 0.03
            for dy, dz in ((-wd, -0.35 * wd), (0.0, 0.06), (wd, -0.35 * wd)):
                vs.append((top.x + px * ca - dy * sa, top.y + px * sa + dy * ca, top.z + pz + dz))
        for i in range(6):
            b = i * 3
            fs += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]
        PL.poly(vs, fs, r_.choice(('#5c7740', '#6b8646', '#53703b')))


for k, (x, y) in enumerate(((5, 20), (19, 12), (13, 29), (27, 30), (7, 42), (34, 25), (20, 50), (40, 60), (26, 70), (52, 80), (-30, 60), (-55, 45))):
    palm(x, y, rr.uniform(9, 12), 100 + k)
PL.build('palms')
TL = KB()
for k in range(500):
    x, y = rr.uniform(-400, 400), rr.uniform(175, 240)
    s_ = rr.uniform(3, 6)
    TL.ico((x, y, s_ * 1.6), 1.0, rr.choice(('#4f6338', '#5d703f', '#47592f', '#66783f')), sq=(s_, s_, s_ * 1.2), seed=k, jit=0.2)
# the ridge 900 m north, a higher mass to the north-west
for k in range(14):
    x = -900 + k * 140
    TL.ico((x, 900 + rr.uniform(-60, 60), -20), 1.0, '#6f8a78' if not DUSK else '#3e4a58', sq=(rr.uniform(160, 220), 120, rr.uniform(70, 120)), seed=200 + k, jit=0.15)
for k in range(5):
    TL.ico((-1100 + k * 160, 1300, -40), 1.0, '#7d93a0' if not DUSK else '#323c4e', sq=(260, 200, rr.uniform(220, 300)), seed=300 + k, jit=0.2)
TL.build('treeline_ridge')
HB.build('town') if True else None
_hb = bpy.data.objects['town']
for i, m_ in enumerate(_hb.data.materials):
    if m_.name == '#a1a2a3':
        _hb.data.materials[i] = SAW
    elif m_.name == '#a1a2a4':
        _hb.data.materials[i] = SAW2

# ============================================================================================ morning dressing: lean-tos going up, a parked cart
DB = KB()
if not ZONE:
    for k, (x, y) in enumerate(((7.0, 9.0), (10.0, 10.5), (8.5, 12.0))):
        if k < 2:
            leanto(DB, (x, y, 0), math.radians(rr.uniform(-20, 20)), seed=k)
        else:
            for s_ in (-1, 1):
                DB.cyl((x + s_ * 1.2, y, 0), (x + s_ * 1.2, y, 1.9), 0.04, 0.035, '#c2a468', n=5)
            DB.cyl((x - 1.2, y, 1.9), (x + 1.2, y, 1.9), 0.035, 0.035, '#c2a468', n=5)
    for k in range(9):                                       # bamboo poles stacked
        DB.cyl((11.5, 7.2 + k * 0.08, 0.05 + (k % 3) * 0.07), (15.5, 7.6 + k * 0.08, 0.05 + (k % 3) * 0.07), 0.045, 0.045, '#c2a468', n=5)
    pc = cart3d('parked_cart', load=False, seed=7)
    pc['root'].location = (10.0, -9.0, 0)
    pc['root'].rotation_euler = (0, 0, math.radians(100))
    pc['body'].rotation_euler = (math.radians(-12), 0, 0)
DB.build('dressing') if DB.f else None

# ============================================================================================ far smoke beyond the ridge (Z1, Z2)
if not DUSK:
    fm = k_soft_mat('farsmoke', '#9a9690', alpha=0.35, edge=0.6, noise=0.5)
    for k, (x, y) in enumerate(((-420.0, 1050.0), (-300.0, 1120.0), (-520.0, 980.0))):
        for j in range(9):
            ob = k_plane(f'farsmoke{k}_{j}', 1.0, 1.0, fm)
            z = 60 + j * 34
            ob.location = (x + j * j * 1.4, y, z)
            ob.scale = (20 + j * 7, 1, 30 + j * 4)
            ob.rotation_euler[2] = 0.0
            ob.color = (1, 1, 1, 1.0 - j / 10)

# ============================================================================================ light
LOOKS = {'morning': dict(dirv=(-0.78, 0.42, -0.47), col=(1.0, 0.9, 0.72), energy=3.4, sky=[(0.0, '#9fb3c4'), (1.0, '#f0e3c4')],
                         fillc='#7c88a0', fill=0.62, hazec='#e9dcb8', haze=(70.0, 700.0, 0.5)),
         'dusk': dict(dirv=(0.6, -0.3, -0.3), col=(1.0, 0.6, 0.4), energy=0.0, sky=[(0.0, '#46546e'), (0.55, '#7d6f78'), (0.85, '#c98a5a'), (1.0, '#d9935a')],
                      fillc='#4a5a78', fill=0.9, hazec='#6a6070', haze=(40.0, 420.0, 0.55))}
LK_ = LOOKS['dusk' if DUSK else 'morning']
sun = bpy.data.objects['sun']
sun.rotation_euler = Vector(LK_['dirv']).normalized().to_track_quat('-Z', 'Y').to_euler()
sun.data.energy, sun.data.color, sun.data.angle = LK_['energy'], LK_['col'], math.radians(1.2)
sun.data.shadow_cascade_max_distance, sun.data.shadow_cascade_count, sun.data.shadow_cascade_exponent = 90, 4, 0.75
hz = min(0.95, max(0.08, 1.0 - proj(CAMK[NK // 2][0] + (CAMK[NK // 2][1] - CAMK[NK // 2][0]).to_2d().normalized().to_3d() * 5000.0, NK // 2)[1]))
wr = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp
while len(wr.elements) > 1:
    wr.elements.remove(wr.elements[-1])
for i, (pos, col) in enumerate(LK_['sky']):
    e_ = wr.elements[0] if i == 0 else wr.elements.new(min(0.999, pos * hz))
    e_.position = min(0.999, pos * hz) if i else 0.0
    e_.color = lin(col)
if DUSK:                                                     # the dull orange band low on the left (west)
    gm = k_soft_mat('glowband', '#e0904e', alpha=0.75, edge=0.9)
    gb = k_plane('glowband', 2600.0, 420.0, gm)
    gb.location = (-1800.0, 1400.0, 60.0)
    gb.rotation_euler[2] = math.radians(-35)
LKM = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LKM)
RULES = {DUST: (0.04, 0.3, None, 1.0), FIELD: (0.06, 0.15, None, 1.0)}
LKM['finish'](sc, rules=RULES, haze=LK_['haze'], shadow_fill=LK_['fillc'], fill_strength=LK_['fill'])
sc.view_layers[0].use_pass_z = True
ct = sc.node_tree
rlay = [n for n in ct.nodes if n.type == 'R_LAYERS'][0]
mmul = [n for n in ct.nodes if n.type == 'MATH'][0]
mixn = [n for n in ct.nodes if n.type == 'MIX_RGB'][0]
mixn.inputs[2].default_value = lin(LK_['hazec'])
gt = ct.nodes.new('CompositorNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 50000.0
ct.links.new(rlay.outputs['Depth'], gt.inputs[0])
k1 = ct.nodes.new('CompositorNodeMath'); k1.operation = 'MULTIPLY_ADD'; k1.inputs[1].default_value = -1.0; k1.inputs[2].default_value = 1.0
ct.links.new(gt.outputs[0], k1.inputs[0])
k2 = ct.nodes.new('CompositorNodeMath'); k2.operation = 'MULTIPLY'
ct.links.new(mmul.outputs[0], k2.inputs[0]); ct.links.new(k1.outputs[0], k2.inputs[1])
ct.links.new(k2.outputs[0], mixn.inputs['Fac'])
ee = sc.eevee
ee.use_soft_shadows = True
ee.use_gtao_bent_normals = False
ee.gtao_distance = 0.8
ee.shadow_cascade_size = '4096'
ee.shadow_cube_size = '512'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '24'))
ee.use_bloom = DUSK
ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = 1.0, 0.06, 5.0

# ============================================================================================ people and animals
US = 'us_c9'
SENT = Vector((0.6, -1.6, 0.25))
FARM = Vector((-0.6, -1.6, 0.25))
ROADZ = lambda x, y: 0.25 if abs(y) < hw(x) else 0.0
puffs = []


def walker(nm, name, kit, p0, p1, t0, speed, mirror, phase=0.0, size=1.0, tint=(1, 1, 1), stride=None):
    path = k_line(p0, p1, t0, speed, zf=ROADZ)
    return Fig(nm, name, k_walk(name, kit, path, mirror, phase=phase, stride=stride), path, yaw=None, size=size, tint=tint)


def cart_group(tag, x0, y, t0, speed, hood=False, pair=False, driver=True, seed=0, walkers=()):
    """a carabao (or a pair) walking east on the road at y, pulling a cart; the axle starts at x0 at frame t0"""
    path_c = k_line((x0, y, 0.25), (x0 + 400, y, 0.25), t0, speed)
    Cc = cart3d(f'{tag}_cart', load=not hood, hood=hood, seed=seed)
    cart_drive(Cc, path_c, yaw_fn=lambda f: -math.pi / 2, seed=seed)
    offs = [(0.0, 3.08)] if not pair else [(-0.62, 3.08), (0.62, 3.08)]
    for j, (ox, oy) in enumerate(offs):
        Cb = carabao_model(f'{tag}_carabao{j}', seed=seed * 3 + j)
        pth = lambda f, ox=ox, oy=oy: path_c(f) + Vector((oy, -ox, 0))
        carabao_walk(Cb, pth, heading_fn=lambda f: -math.pi / 2, puff_events=puffs)
    if driver:
        # the driver leading by the nose rope (ba_man pe: the leading walk at 90, rope fist in set.json 'hand'), at the head
        dp = lambda f: path_c(f) + Vector((3.08 + 1.35, -1.05, 0))
        dfig = Fig(f'{tag}_driver', 'ba_man', k_walk('ba_man', ['pe1', 'pe2', 'pe3', 'pe4', 'pe5', 'pe6'], dp, False, stride=1.22), dp, yaw=None)
        hand = kset('ba_man')[1]['hand']
        car0 = bpy.data.objects[f'{tag}_carabao0_headpiv']

        def rope_pts(f, dfig=dfig, car0=car0):
            c_ = dfig.show[f][0][0]
            hx, hy = hand[c_][0]
            h_ = dfig.world(f, c_, hx, hy)
            cp = CARD_CAM(f)[0]
            h_ = cp + (h_ - cp) * (1.0 + 0.04 / max(0.1, (h_ - cp).length))
            ring = ring_world(f, car0)
            mid = h_.lerp(ring, 0.5) + Vector((0, 0, -0.12))
            return [h_, mid, ring]
        RINGS.append((tag, rope_pts))
    for j, (name, kit, dx, dy, mi, ph) in enumerate(walkers):
        walker(f'{tag}_w{j}', name, kit, (x0 + dx, y + dy, 0.25), (x0 + dx + 400, y + dy, 0.25), t0, speed, mi, phase=ph)
    return path_c, Cc


RINGS = []


def ring_world(f, headpiv):
    """the nose ring's world point at frame f (evaluated from the head pivot's animation)"""
    sc.frame_set(f)
    return headpiv.matrix_world @ Vector((0, 0.86, -0.42))


if CAMN in ('line', 'pass'):
    # the pair at the road: the sentry reads the pass (pg3 mirrored: profile facing west, the paper in his hand, rifle
    # slung); the farmer waits empty-handed (s090: profile facing east). Locked cards.
    yS = math.atan2(CAMK[NK // 2][0].y - SENT.y, CAMK[NK // 2][0].x - SENT.x) + math.pi / 2
    yF = math.atan2(CAMK[NK // 2][0].y - FARM.y, CAMK[NK // 2][0].x - FARM.x) + math.pi / 2
    Fig('sentry', US, k_hold('pg3', True), lambda f: SENT, yaw=yS, sz=k_breath('sentry', 0.005))
    if CAMN == 'pass':
        Fstep = k_steps([(-999, 's090', False), (HD + 70, 's120', False), (HD + 82, 's135', False), (HD + 150, 's120', False), (HD + 162, 's090', False)], xf=3)
    else:
        Fstep = k_hold('s090', False)
    Fig('farmer', 'ba_man', Fstep, lambda f: FARM, yaw=yF, sz=k_breath('farmer', 0.005))
    for nm_, cell, p in (('Q2', 'pa2', Vector((-1.8, -1.9, 0.25))), ('Q3', 'pa1', Vector((-2.9, -2.2, 0.25)))):
        Fig(nm_, 'ba_man', k_hold(cell, False), lambda f, p=p: p, yaw=math.atan2(CAMK[NK // 2][0].y - p.y, CAMK[NK // 2][0].x - p.x) + math.pi / 2, sz=k_breath(nm_, 0.005))
    # the hero cart group on the far lane (y = +0.9) at 0.70 m/s; in Z1 it is 18-25 m west of the line, approaching
    if CAMN == 'pass':
        # the carabao's head at 12 % of the width at local 0: solve its x
        PAPER_X = 0.22                                       # the drawn paper's world x (pg3 mirrored, held out west of him)
        X0 = PAPER_X + 1.15 - 3.08 - 0.70 * 63 / FPS        # the carabao barrel centred behind the paper at local 63 (+1.15 measured on the r1 preview)
        HERO_T0 = HD
    else:
        X0 = -24.0
        HERO_T0 = HD
    pc_, Cc_ = cart_group('hero', X0, 0.9, HERO_T0, 0.70, seed=1)
    # the woman with the child on her hip and the girl, 2 m behind the tailboard
    wpath = lambda f: pc_(f) + Vector((-3.6, -0.35, 0))
    Fig('woman', 'ba_woman', k_walk('ba_woman', ['ea1', 'ea2', 'ea3', 'ea2'], wpath, False, stride=0.95), wpath, yaw=None)
    cpath = lambda f: pc_(f) + Vector((-4.3, -0.55, 0))
    Fig('girl', 'ba_child', k_walk('ba_child', kset('ba_child')[1]['walk_side'], cpath, False), cpath, yaw=None)
    # more people coming in (all east, left to right, 0.7-1.1 m/s)
    if CAMN == 'line':
        cart_group('hood', -16.0, 0.8, HD, 0.8, hood=True, seed=2, driver=False,
                   walkers=[('ba_man', kset('ba_man')[1]['walk_side'], -1.5, -1.3, False, 0.2), ('ba_man', kset('ba_man')[1]['walk_side'], -3.0, -1.0, False, 0.6)])
        cart_group('pair', -30.0, 0.9, HD, 0.75, pair=True, seed=3, driver=False)
        for g, (x0, sp, mem) in enumerate(((-9.5, 0.85, 3), (-15.0, 1.0, 2), (-12.5, 0.75, 3))):
            kits = [('ba_man', kset('ba_man')[1]['walk_side'], False, 1.22), ('ba_woman', ['ea1', 'ea2', 'ea3', 'ea2'], False, 0.95), ('ba_child', kset('ba_child')[1]['walk_side'], False, None)]
            for j in range(mem):
                nm, kit, mi, st_ = kits[j % 3]
                walker(f'grp{g}_{j}', nm, kit, (x0 - j * 1.1, -0.8 + 0.4 * j, 0.25), (x0 + 400, -0.8 + 0.4 * j, 0.25), HD, sp, mi, phase=0.3 * j + g * 0.17, stride=st_)
        # the footpath: 3 women with bundles on their heads (wa, 4-frame 3/4 walk) and a man, toward the lens at ~45 deg
        for j in range(4):
            name, kit = ('ba_woman', kset('ba_woman')[1]['walk']) if j < 3 else ('ba_man', kset('ba_man')[1]['walk'])
            s0 = 27.0 + j * 4.2
            pa = fp_a + fdir.normalized() * s0 + Vector((0, 0, 0.16))
            path = k_line(pa, fp_b + Vector((0, 0, 0.16)), HD, 0.9)
            fwd = fdir.normalized()
            mi = fwd.dot(CARD_CAM(NK // 2)[2]) < 0
            Fig(f'path{j}', name, k_walk(name, kit, path, mi, phase=0.27 * j), path, yaw=None)
        # inside: two men at the new lean-tos, a woman beside the parked cart
        for nm_, name, cell, mi, p in (('in1', 'ba_man', 's035', False, (7.5, 7.6, 0)), ('in2', 'ba_man', 's135', True, (10.8, 8.6, 0)), ('in3', 'ba_woman', 's180', False, (11.6, -8.0, 0))):
            Fig(nm_, name, k_hold(cell, mi), lambda f, p=Vector(p): p, yaw=None, sz=k_breath(nm_, 0.005))
    k_puffs('hoofdust', puffs, col='#dccaa0', alpha=0.38, r0=0.05, r1=0.22, life=8, drift=(-0.2, 0.0, 0.06))
    # dust hanging knee-high over the road where carts have passed
    dm = k_soft_mat('roaddust', '#e8dbb8', alpha=0.22, edge=0.95, noise=0.6)
    for k in range(4):
        ob = k_plane(f'roaddust{k}', 30.0, 0.9, dm)
        ob.location = (-30.0 + k * 22, 0.4 + 0.3 * k, 0.65)
        fkeys(ob, 'location', 0, [-30.0 + k * 22 + 0.15 * f / FPS for f in range(NK)], interp='LINEAR', squeeze=False)
    for tag, fn in RINGS:
        recs = [fn(f) for f in range(NK)]
        k_rope(f'{tag}_noserope', lambda f, recs=recs: recs[f], 0.012, '#8f7a58', NK)
    sc.frame_set(0)

# ============================================================================================ the zone at dusk
if DUSK:
    ZB = KB()
    rz = random.Random(1225)
    NEARCAM = lambda x, y, r: any((Vector((x, y)) - CAMK[f][0].to_2d()).length < r for f in (0, NK // 2, NK - 1))
    placed = []
    FIRES = []
    for k in range(900):
        x, y = (rz.uniform(2.2, 22), rz.uniform(-11, -4)) if k % 3 == 0 else (rz.uniform(2.2, 60), rz.uniform(-12, 60))
        if abs(y) < hw(x) + 0.3 and x > 4:
            continue
        if any((x - px) ** 2 + (y - py) ** 2 < 6.2 for px, py in placed) or NEARCAM(x, y, 9.0):
            continue
        if len(placed) >= 58:
            break
        placed.append((x, y))
        leanto(ZB, (x, y, 0.0 if abs(y) > hw(x) else 0.25), math.radians(rz.choice((0, 90, 180, 270)) + rz.uniform(-25, 25)), w=rz.uniform(2.2, 3.0), d=rz.uniform(1.8, 2.4),
               h=rz.uniform(1.7, 2.1), seed=k)
    for k in range(14):                                       # carts tipped on their shafts, hung with mats
        x, y = rz.uniform(3, 45), rz.uniform(6, 50)
        if NEARCAM(x, y, 12.0):
            continue
        cc = cart3d(f'zcart{k}', load=False, seed=20 + k, spokes=True)
        cc['root'].location = (x, y, 0)
        cc['root'].rotation_euler = (0, 0, rz.uniform(0, 6.28))
        cc['body'].rotation_euler = (math.radians(-14), 0, 0)
        ZB.box(x - 0.05, y - 0.7, 0.2, x + 0.05, y + 0.7, 1.4, rz.choice(('#a88d5e', '#9a8158')))
    for k in range(9):                                        # tethered carabao, lying or standing
        x, y = rz.uniform(4, 40), rz.uniform(4, 45)
        Cb = carabao_model(f'zcarabao{k}', seed=40 + k)
        carabao_idle(Cb, (x, y, 0), rz.uniform(0, 6.28), lying=k % 2 == 0)
    for k in range(120):                                      # bundles, jars, hen baskets, rolled mats
        x, y = rz.uniform(1.6, 50), rz.uniform(-12, 55)
        if NEARCAM(x, y, 3.5):
            continue
        if abs(y) < hw(x) and x > 6:
            continue
        z0 = 0.25 if abs(y) < hw(x) else 0.0
        kind = k % 4
        if kind == 0:
            ZB.ico((x, y, z0 + 0.2), 0.25, rz.choice(('#cdbb94', '#b8a07a', '#8a7a62')), sq=(1.2, 1.0, 0.8), seed=k, jit=0.15)
        elif kind == 1:
            ZB.lathe((x, y, z0), [(0.0, 0.0), (0.16, 0.02), (0.22, 0.18), (0.18, 0.34), (0.1, 0.4), (0.11, 0.44)], '#8a5234', n=9, cap_bot=True)
        elif kind == 2:
            ZB.cyl((x - 0.5, y, z0 + 0.1), (x + 0.5, y, z0 + 0.1), 0.1, 0.1, '#b89a62', n=8)
        else:
            ZB.cyl((x, y, z0), (x, y, z0 + 0.35), 0.25, 0.2, '#c2a468', n=8)
    for k in range(5):                                        # washing on lines
        x, y = rz.uniform(5, 30), rz.uniform(5, 40)
        ZB.cyl((x, y, 1.6), (x + 3, y + 0.5, 1.6), 0.008, 0.008, '#3a3028', n=3)
        for j in range(4):
            ZB.poly([(x + 0.4 + j * 0.6, y + 0.07 + j * 0.1, 1.6), (x + 0.85 + j * 0.6, y + 0.14 + j * 0.1, 1.6), (x + 0.85 + j * 0.6, y + 0.14 + j * 0.1, 1.05),
                     (x + 0.4 + j * 0.6, y + 0.07 + j * 0.1, 1.1)], [(0, 1, 2, 3), (3, 2, 1, 0)], rz.choice(('#d8d0bc', '#a8b4c0', '#c09a7a')))
    # 30 three-stone fires, each a point light and a thin smoke thread into the haze
    fire_at = []
    for k in range(32):
        for _ in range(30):
            x, y = rz.uniform(2.0, 42), rz.uniform(-10, 48)
            if abs(y) < hw(x) + 0.4:
                continue
            if all((x - px) ** 2 + (y - py) ** 2 > 2.0 for px, py in placed) and all((x - a) ** 2 + (y - b_) ** 2 > 6.0 for a, b_ in fire_at) and not NEARCAM(x, y, 4.0):
                break
        fire_at.append((x, y))
        k_fire(f'fire{k}', (x, y, 0.0), seed=k, light=True, power=35.0 + 15 * rz.random(), mb=ZB)
        k_smoke_thread(f'firesmoke{k}', (x, y, 0.4), 2.8, lean=(0.05, 0.08), w0=0.08, w1=0.6, col='#8a8078', alpha=0.28, n=4, seed=k, rise=0.35)
    ZB.build('zone')
    # the haze layer of cooking smoke at 1.5-3 m over the inside, warm from below
    hm = k_soft_mat('zonehaze', '#b08a70', alpha=0.4, edge=0.98, noise=0.75)
    for j, z in enumerate((1.6, 2.3, 2.9)):
        ob = k_plane(f'zonehaze{j}', 90.0, 70.0, hm)
        ob.rotation_euler[0] = math.pi / 2
        ob.location = (46.0, 26.0, z)
        fkeys(ob, 'location', 0, [46.0 + 0.04 * f / FPS * (j + 1) for f in range(NK)], interp='LINEAR', squeeze=False)
    # the people: 70-90 cards, dark against the fires
    rp_ = random.Random(77)
    PEO = 0
    DT = (0.62, 0.62, 0.7)
    for (x, y) in fire_at:
        for j in range(rp_.randint(2, 4)):
            a = rp_.uniform(0, 6.28)
            p = Vector((x + 0.85 * math.cos(a), y + 0.85 * math.sin(a), 0.0))
            face = Vector((x, y, 0)) - p
            b = k_bearing(face, p, NK // 2)
            kind = rp_.random()
            if kind < 0.35:
                cell, mi, err = k_pick('ba_man', 'pg', b)
                name = 'ba_man'
            elif kind < 0.65:
                cell, mi, err = k_pick('ba_woman', 'pa', b)
                name = 'ba_woman'
            elif kind < 0.8:
                cell, mi, err = k_pick('ba_child', 'pa', b)
                name = 'ba_child'
            else:
                cell, mi, err = k_pick('bal_man', 'pb', b)
                name = 'bal_man'
            Fig(f'zp{PEO}', name, k_hold(cell, mi), lambda f, p=p: p, yaw=None, tint=DT, sz=k_breath(f'zp{PEO}', 0.005))
            PEO += 1
    for k in range(22):                                       # standing: men at all bearings, women from behind
        x, y = rp_.uniform(1.8, 30), rp_.uniform(-9, 40)
        if abs(y) < hw(x) + 0.2:
            continue
        p = Vector((x, y, 0))
        if k % 3 == 0:
            cell, mi = rp_.choice((('s145', False), ('s180', False), ('s145', True)))
            name = 'ba_woman'
        else:
            face = Vector((rp_.uniform(-1, 1), rp_.uniform(-1, 1), 0))
            cell, mi, err = k_pick('ba_man', 'stand', k_bearing(face, p, NK // 2))
            name = 'ba_man'
        Fig(f'zs{k}', name, k_hold(cell, mi), lambda f, p=p: p, yaw=None, tint=DT, sz=k_breath(f'zs{k}', 0.005))
        PEO += 1
    for k in range(6):                                        # walking slowly on the paths, partly hidden
        name, kit = (('ba_man', kset('ba_man')[1]['walk_side']) if k < 4 else ('ba_child', kset('ba_child')[1]['walk_side']))
        y = rp_.uniform(5, 30)
        x0 = rp_.uniform(4, 20)
        d = rp_.choice((1, -1))
        walker(f'zw{k}', name, kit, (x0, y, 0), (x0 + d * 200, y, 0), HD + rp_.randint(-40, 40), 0.5, d < 0, phase=rp_.random(), tint=DT)
        PEO += 1
    # the sentry at the road, a dark shape (pe3 mirrored, facing west)
    Fig('sentry', US, k_hold('pe3', True), lambda f: SENT, yaw=None, tint=(0.55, 0.55, 0.62), sz=k_breath('sentry', 0.004))
    # the woman with the sick child: a locked card 1.9-2.3 m from the lens, left to right, 0.6 m/s, inside the posts
    p0, fw0, rt0, up0 = CARD_CAM(HD + 90)
    wy = p0.y + 1.9
    WSP = 0.9
    x_in = max(1.0, CARD_CAM(HD + 52)[0].x - 1.9 * 0.514 - 0.3)

    def wcells(f):
        if L10(f) < 44 or L10(f) > 150:
            return [('pd1', False, 0.0)]
        k = (max(0, f - f % 2) // 6) % 4
        return [(('pd1', 'pd2', 'pd3', 'pd2')[k], False, 1.0)]
    Fig('sickchild', 'ba_woman', wcells, lambda f: Vector((x_in + (L10(f) - 52) / FPS * WSP, wy, 0.0)), yaw=0.0, tint=(0.22, 0.23, 0.3))
    wx0 = x_in
    lt = bpy.data.lights.new('rimfire', 'POINT')
    lt.color, lt.energy, lt.shadow_soft_size = (1.0, 0.55, 0.25), 12.0, 0.2
    lo = bpy.data.objects.new('rimfire', lt)
    sc.collection.objects.link(lo)
    lo.location = (wx0 + 3.5, wy + 0.8, 0.9)
    print('CH11 Z3 people', PEO, 'fires', len(fire_at), 'shelters', len(placed), flush=True)

# ============================================================================================ the camera keys, focus
cam, aim = sc.camera, bpy.data.objects['target']
for ob in (cam, aim):
    ob.animation_data_clear()
cam.constraints.clear()
rig = empty('cam_rig', (0, 0, 0))
cam.parent = rig
cam.location, cam.rotation_euler = (0, 0, 0), (0, 0, 0)
tt = rig.constraints.new('TRACK_TO')
tt.target, tt.track_axis, tt.up_axis = aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
cam.data.clip_start, cam.data.clip_end = 0.05, 9000.0
cam.data.sensor_fit, cam.data.sensor_width = 'HORIZONTAL', 36.0
cam.data.dof.use_dof = True
cam.data.dof.focus_object = None
cam.data.dof.aperture_fstop = float(os.environ.get('FSTOP', LENS_F))
for i in range(3):
    fkeys(rig, 'location', i, [CAMK[f][0][i] for f in range(NK)], interp='LINEAR', squeeze=False)
    fkeys(aim, 'location', i, [CAMK[f][1][i] for f in range(NK)], interp='LINEAR', squeeze=False)
fkeys(cam.data, 'lens', 0, [CAMK[f][2] for f in range(NK)], interp='LINEAR', squeeze=False)
foc = []
for f in range(NK):
    if CAMN == 'line':
        u = smoother((L10(f) - 40) / 36.0)
        a, b = depth((0.0, -8.0, 0.6), f), depth(SENT + Vector((0, 0, 1.2)), f)
    elif CAMN == 'pass':
        u = smoother((L10(f) - 88) / 24.0)
        a, b = depth(SENT + Vector((-0.35, 0, 1.25)), f), depth(Vector((0.0, 0.9, 1.2)), f)
    else:
        u, a, b = 0.0, 12.0, 12.0
    foc.append(math.exp(math.log(max(0.2, a)) * (1 - u) + math.log(max(0.2, b)) * u))
fkeys(cam.data, 'dof.focus_distance', 0, foc, interp='LINEAR', squeeze=False)
sc.render.use_motion_blur = not os.environ.get('NOMB')
sc.eevee.motion_blur_shutter = 0.5
sc.eevee.motion_blur_position = 'CENTER'

# ============================================================================================ checks
if CAMN == 'line':
    fe = NK - 1 - HD
    print('CH11 Z1 end: posts x', [round(proj(p_ + Vector((0, 0, 1.1)), fe)[0], 3) for p_ in POSTS if -12 < p_.y < 40][:10],
          'tower x', round(proj((60, 140, 10), fe)[0], 3), 'sentry h', round(proj(SENT + Vector((0, 0, 1.72)), fe)[1] - proj(SENT, fe)[1], 3), flush=True)
if CAMN == 'pass':
    m_ = HD + 60
    print('CH11 Z2 f60: post top y', round(proj((0, -4, 1.1), m_)[1], 3), 'x', round(proj((0, -4, 1.1), m_)[0], 3),
          'sentry h', round(proj(SENT + Vector((0, 0, 1.72)), m_)[1] - proj(SENT, m_)[1], 3), 'paper (approx) x,y', tuple(round(v, 3) for v in proj(SENT + Vector((-0.35, 0, 1.3)), m_)), flush=True)
if CAMN == 'dusk':
    print('CH11 Z3 start: posts x', [round(proj(p_ + Vector((0, 0, 1.1)), HD)[0], 3) for p_ in POSTS if -12 < p_.y < 40][:10], flush=True)

# ============================================================================================ render
W_, H_ = (int(v) for v in os.environ.get('PX', '1920x1080').split('x'))
sc.render.resolution_x, sc.render.resolution_y = W_, H_
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
if MODE == 'still':
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else [HD, NK - 1 - HD]
    jobs = [(f, os.path.join(OUT, f'ch11_{CAMN}_f{f:03d}.png')) for f in FR]
else:
    d_ = os.path.join(OUT, CAMN)
    os.makedirs(d_, exist_ok=True)
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(0, N, int(os.environ.get('STEP', '1')))
    jobs = [(f, os.path.join(d_, f'{f:04d}.png')) for f in FR]
print('CH11 built:', CAMN, MODE, 'frames', N, 'objects', len(bpy.data.objects), 'cards', len(KFIGS),
      'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'build s', round(time.time() - T0, 1), flush=True)
t_all = time.time()
for f, path in jobs:
    if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t, 2), flush=True)
print('CH11 done', CAMN, len(jobs), 'frames', round(time.time() - t_all, 1), 's', flush=True)
