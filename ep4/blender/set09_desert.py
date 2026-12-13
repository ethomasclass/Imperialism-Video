# Ep 4 SET 9: the Chihuahua desert, 1916: Pershing's column (spec: <P>/ep4/scenes/set09_desert_BUILDSPEC.md, log:
# ep4/blender/NOTES_set09.md). Four shots: s09_01 the column on a long lens, s09_02 wheels and hooves, s09_03 the plane
# over the column, s09_04 the lone biplane.
#
#   blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
#           --python ep4/blender/set09_desert.py -- <out_dir> [scale%]            (runner: ep4/tools/set09.sh)
# Environment: CAM=s09_01..s09_04  MODE=still|move  FRAMES=a,b  RANGE=a,b  STEP  SAMPLES (24)  NOMB=1  FORCE=1
#   NOVOL=1 no volumes   GREY=1 grey-set lighting still   SIL=1 black silhouettes   TOP=<metres>   NOSHIM=1 no heat shimmer
#   TURN=truck|white|jn3: a turntable still of one machine (with SIL=1: its black silhouette)
# Geography: +x east, +y north, the road's ground about z 0. One hand-sculpted basin for all four shots (never
# elevation data): the road comes down from the north-north-west and turns south past a rocky knoll; an arroyo crosses
# it at y -350; a playa lies to the north-west; three ranges of the Sierra Madre stand to the west.
import bpy, bmesh, math, os, sys, random, json, time
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep4_preview', 'set09'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE', 'still')
CAMN = os.environ.get('CAM', 's09_01')
NOVOL = bool(os.environ.get('NOVOL'))
GREY = bool(os.environ.get('GREY'))
SIL = bool(os.environ.get('SIL'))
TURN = os.environ.get('TURN')
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
ED = {}
exec(compile(open(os.path.join(HERE, 'set09_edit.py'), encoding='utf-8').read(), 'set09_edit.py', 'exec'), ED)
FPS = 24
N = ED['SHOTS'][CAMN]
H0 = ED['H']
FR = list(range(N))

sc = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, N - 1
exec(compile(open(os.path.join(HERE, 'set11_kit.py'), encoding='utf-8').read(), 'set11_kit.py', 'exec'), globals())
random.seed(1916)
R = random.Random(315)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_io(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def emp(name, loc=(0, 0, 0), parent=None):
    e = link(bpy.data.objects.new(name, None))
    e.location, e.parent = loc, parent
    return e


camd = bpy.data.cameras.new('cam')
cam = link(bpy.data.objects.new('cam', camd))
sc.camera = cam
camd.sensor_width = 36.0
camd.clip_start, camd.clip_end = 0.2, 120000.0
CAMP, SWAPS, LOG, FRAME_FNS = {}, set(), [], []
sun = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')))
sun.data.angle = math.radians(0.5)
sun.data.use_contact_shadow = True
sun.data.contact_shadow_distance = 0.2
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8
SUND = [Vector((0, 0, 1))]


def aim_sun(elev, az, energy, col):
    """compass azimuth the light COMES FROM (0 = north = +y, 90 = east = +x)"""
    d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(elev)),
                math.cos(math.radians(az)) * math.cos(math.radians(elev)), math.sin(math.radians(elev))))
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun.data.energy, sun.data.color = energy, col
    SUND[0] = d
    return d


ee = sc.eevee
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '24'))
ee.use_gtao = True
ee.gtao_distance, ee.gtao_factor = 1.6, 1.4
ee.use_soft_shadows = True
ee.shadow_cube_size, ee.shadow_cascade_size = '1024', '4096'
ee.use_shadow_high_bitdepth = True
ee.use_bloom = True
ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = 0.9, 0.06, 5.0
ee.use_volumetric_lights = True
ee.use_volumetric_shadows = True
ee.volumetric_tile_size = '4'
ee.volumetric_samples = 64
ee.use_ssr = False
sc.render.use_motion_blur = not os.environ.get('NOMB')
ee.motion_blur_shutter = 0.5
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = SCALE
sc.render.film_transparent = False


def bake_cam(fn):
    """fn(f) -> (pos, target, lens, roll radians)"""
    locs, rots, lens = [], [], []
    prev = None
    for f in FR:
        p, t, L, roll = fn(f)
        p, t = Vector(p), Vector(t)
        q = (t - p).to_track_quat('-Z', 'Y')
        if roll:
            q = q @ Quaternion((0, 0, 1), roll)
        e = q.to_euler()
        if prev is not None:
            e.make_compatible(prev)
        prev = e
        locs.append(tuple(p))
        rots.append(tuple(e))
        lens.append(L)
        CAMP[f] = p
    bake_vec(cam, 'location', FR, locs, interp='LINEAR')
    bake_vec(cam, 'rotation_euler', FR, rots, interp='LINEAR')
    bake(camd, 'lens', 0, FR, lens, interp='LINEAR')


exec(compile(open(os.path.join(HERE, 'set01_strait.py'), encoding='utf-8').read(), 'set01_strait.py', 'exec'), globals())   # softmat, softcard, card_stream, vol_box, bird, _m, _v, vnoise
VK = {'__name__': 'vehicles_kit'}
exec(compile(open(os.path.join(HERE, 'vehicles_kit.py'), encoding='utf-8').read(), 'vehicles_kit.py', 'exec'), VK)

# ---- the landings kit's designed sky and drawn cloud cards (SETs 7 / 8 / 10), taken function by function without
# running or editing the kit file. LIGHT is the shot's colour script.
import ast
LIGHT, LTEX, LIFE, PI, _CLD = {}, os.path.join(HERE, 'assets', 'landing'), True, math.pi, [0]
_t = ast.parse(open(os.path.join(HERE, 'landing_kit.py'), encoding='utf-8').read())
exec(compile(ast.Module(body=[n_ for n_ in _t.body if isinstance(n_, ast.FunctionDef) and n_.name in
                              ('sun_dir', 'out_node', 'build_sky', 'blank_mat', 'cloud_mat', 'cloud', 'linear')], type_ignores=[]), 'landing_kit.py', 'exec'), globals())
DESERT_L = dict(sky=[(0.0, '#ffd998'), (0.02, '#f6d3a0'), (0.055, '#e0d2b2'), (0.13, '#a3c8c4'), (0.40, '#5a9fb8'), (0.9, '#337ca4')], glow='#ffdc98', glow_k=0.6, glow_p=6,
                amb=((0.40, 0.38, 0.56), 0.8), haze='#efcf9c', hk=6000.0, haze_k=0.9, cloud=('#96788a', '#e6bf98', '#fff0cc'))


def cam_at(f):
    return CAMP[max(0, min(N - 1, int(f)))]


def view_az(f=None):
    sc.frame_set(N // 2 if f is None else f)
    fw = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    return math.degrees(math.atan2(fw.x, fw.y))


def sky_bank(az, late=False, low=0.0):
    """drawn clouds round the lens's azimuth: flat-bottomed cumulus standing over the Sierra, a few higher, long
    streaks above (the late shot: only thin bars, lit warm underneath)"""
    if late:
        for im, da, el, w in (('bar0', -7, 7.3, 22), ('bar2', 6, 8.4, 26), ('bar1', -1, 9.6, 24)):       # high: the plane crosses plain sky
            cloud(im, az + da, el, w, cols=('#b08a86', '#ecc9a2', '#fff0d0'), hz=0.0, squash=0.7, dist=30000.0)
        return
    k = 0.45 if low else 1.0                                  # the long-lens shot: the same wall, drawn smaller and standing lower
    cloud('cum1', az - 29 * k, 3.6 - low, 34 * k, alpha=1.0, hz=0.3, dist=30000.0)
    cloud('cum3', az + 25 * k, 3.2 - low, 38 * k, alpha=1.0, hz=0.3, flip=True, dist=30000.0)
    cloud('cum4', az - 3 * k, 4.4 - low, 24 * k, alpha=1.0, hz=0.3, squash=1.1, dist=30000.0)
    cloud('cum2', az - 15 * k, 11.0 * k, 24 * k, hz=0.1, dist=30000.0)
    cloud('cum0', az + 17 * k, 14.0 * k, 20 * k, hz=0.1, flip=True, dist=30000.0)
    cloud('str0', az + 5 * k, 21.0 * k, 46 * k, hz=0.0, alpha=0.8, dist=30000.0)


# ================================================================== the basin: road, ground, mountains, sky
def _chaikin(P, n=3):
    P = np.array(P, dtype=float)
    for _ in range(n):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]):
            Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        Q.append(P[-1])
        P = np.array(Q)
    return P


# (the far stretch is laid out from the s09_01 lens: it enters the long-lens frame low on the left 330 m out, crosses the
# axis at 700 m and runs off to the right-hand distance, so the truck train stacks up almost head-on against the sun)
ROADP = _chaikin([(-3900, 2250), (-2423, 1513), (-1415, 987), (-783, 494), (-383, 190), (-78, -26), (0, -200), (15, -350), (8, -700), (36, -1400),
                  (70, -2600), (40, -4200)])
_seg = np.hypot(*np.diff(ROADP, axis=0).T)
ROADS_ = np.concatenate([[0.0], np.cumsum(_seg)])
S_KNOLL = float(ROADS_[np.argmin(np.hypot(ROADP[:, 0] - 0, ROADP[:, 1] + 200))])      # the road's arc length abreast of the knoll


def road_pt(s):
    """(x, y, tangent x, tangent y) at arc length s (s grows toward the SOUTH: the column's travel)"""
    s = np.clip(s, 0.0, ROADS_[-1] - 1e-3)
    x, y = np.interp(s, ROADS_, ROADP[:, 0]), np.interp(s, ROADS_, ROADP[:, 1])
    x2, y2 = np.interp(s + 2.0, ROADS_, ROADP[:, 0]), np.interp(s + 2.0, ROADS_, ROADP[:, 1])
    n = np.maximum(1e-6, np.hypot(x2 - x, y2 - y))
    return x, y, (x2 - x) / n, (y2 - y) / n


def road_dist(x, y):
    """distance from (x, y) arrays to the road's centre line"""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    d = np.full(x.shape, 1e9)
    P = ROADP[::2]
    for a, b in zip(P[:-1], P[1:]):
        ab = b - a
        t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab), 0.0, 1.0)
        d = np.minimum(d, np.hypot(x - a[0] - t * ab[0], y - a[1] - t * ab[1]))
    return d


def arroyo_y(x):
    return -350.0 + 34.0 * np.sin(x / 170.0) + 0.05 * x


KNOLL = (262.0, -182.0)
RISE4 = (62.0, -1060.0)                                  # the low rise the s09_04 lens stands on


def playa_w(x, y):
    """1 on the dry lake bed, 0 outside (a hand-drawn blob)"""
    return _ss(1.0 - np.hypot((x + 3900.0) / 1150.0, (y - 2100.0) / 1350.0) - 0.25 * (vnoise(x / 700.0, y / 700.0, 5) - 0.5), 0.0, 0.12)


def ground_h(x, y):
    """the basin floor, sculpted by hand at three scales: the tilt (playa low, bajada rising east), swells of 1-3 m,
    gravel hummocks; the knoll, the arroyo, the playa's flat"""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    h = 0.016 * np.maximum(0.0, x - 500.0) + 0.000012 * np.maximum(0.0, x - 500.0) ** 2 * 0.2          # the bajada
    h = h + 0.008 * np.maximum(0.0, -x - 3500.0)                                                         # rising to the Sierra's feet
    sw = 2.6 * (vnoise(x / 310.0, y / 420.0, 11) - 0.5) + 1.3 * (vnoise(x / 95.0, y / 120.0, 12) - 0.5)
    hm = 0.36 * (vnoise(x / 9.0, y / 9.0, 13) - 0.5) + 0.16 * (vnoise(x / 3.1, y / 3.1, 14) - 0.5)
    rd = road_dist(x, y)
    flat = _ss(rd, 2.5, 14.0)
    h = h + sw * (0.35 + 0.65 * flat) + hm * flat
    h = h + 14.0 * np.exp(-((x - KNOLL[0]) ** 2 + (y - KNOLL[1]) ** 2) / (2 * 34.0 ** 2)) * (1.0 + 0.16 * (vnoise(x / 14.0, y / 14.0, 15) - 0.5))
    h = h + 5.0 * np.exp(-((x - RISE4[0]) ** 2 + (y - RISE4[1]) ** 2) / (2 * 60.0 ** 2))
    da = np.abs(y - arroyo_y(x))
    h = h - 1.7 * (1.0 - _ss(da, 4.0, 10.0)) * (0.55 + 0.45 * flat) - 0.5 * (1.0 - _ss(da, 10.0, 40.0))
    pw = playa_w(x, y)
    return h * (1.0 - pw) - 2.0 * pw


def gz(x, y):
    return float(ground_h(np.array([x]), np.array([y]))[0])


def grid_axis(c, fine, d0, grow, n, dmax):
    s, d, out = 0.0, d0, [0.0]
    for i in range(n):
        if i >= int(fine / d0):
            d = min(d * grow, dmax)
        s += d
        out.append(s)
    a = np.array(out)
    return c + np.concatenate([-a[:0:-1], a])


def ground(centre=(40.0, -150.0), fine=380.0, d0=3.0):
    xs = grid_axis(centre[0], fine, d0, 1.06, 250, 700.0)
    ys = grid_axis(centre[1], fine, d0, 1.06, 250, 700.0)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    x, y = X.ravel(), Y.ravel()
    z = ground_h(x, y)
    nx, ny = X.shape
    idx = np.arange(nx * ny).reshape(nx, ny)
    fs = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('ground')
    me.from_pydata(np.stack([x, y, z], 1).tolist(), [], fs.tolist())
    me.polygons.foreach_set('use_smooth', np.ones(len(fs), dtype=bool))
    me.update()
    # colour by broad horizontal patches (never by facet): tan to pinkish buff, grey gravel on the swells, the pale
    # playa, damp sand in the arroyo, paler powder along the road
    c1, c2, gr = np.array(srgb('#c4a47c')), np.array(srgb('#d2ad92')), np.array(srgb('#a59a8a'))
    pl, wet, dust = np.array(srgb('#e9dfc8')), np.array(srgb('#94795a')), np.array(srgb('#dcc6a0'))
    k = _ss(vnoise(x / 560.0, y / 380.0, 21), 0.3, 0.7)[:, None]
    col = c1 * (1 - k) + c2 * k
    g = (_ss(vnoise(x / 95.0, y / 120.0, 12), 0.56, 0.74) * 0.75)[:, None]
    col = col * (1 - g) + gr * g
    col = col * (0.93 + 0.14 * vnoise(x / 23.0, y / 31.0, 22))[:, None]
    da = np.abs(y - arroyo_y(x))
    w = ((1.0 - _ss(da, 3.0, 9.0)) * 0.8)[:, None]
    col = col * (1 - w) + wet * w
    rdd = road_dist(x, y)
    rw = ((1.0 - _ss(rdd, 2.0, 9.0)) * 0.6)[:, None]
    col = col * (1 - rw) + dust * rw
    pw = playa_w(x, y)[:, None]
    col = col * (1 - pw) + pl * pw
    kn = np.exp(-((x - KNOLL[0]) ** 2 + (y - KNOLL[1]) ** 2) / (2 * 30.0 ** 2))[:, None] * 0.55
    col = col * (1 - kn) + np.array(srgb('#6d5d55')) * kn
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.concatenate([col, pw], 1).astype(np.float32).ravel())
    m = bpy.data.materials.new('ground')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    at = _n(nt, 'ShaderNodeAttribute', attribute_name='Col')
    geo = _n(nt, 'ShaderNodeNewGeometry')
    no = _n(nt, 'ShaderNodeTexNoise')
    no.inputs['Scale'].default_value = 0.9
    no.inputs['Detail'].default_value = 5.0
    nt.links.new(geo.outputs['Position'], no.inputs['Vector'])
    blot = _ramp(nt, no.outputs['Fac'], [(0.3, (0.82,) * 3), (0.7, (1.1,) * 3)])
    col_ = _mix(nt, at.outputs['Color'], blot, 1.0, 'MULTIPLY')
    vo = _n(nt, 'ShaderNodeTexVoronoi')                               # the playa's polygon cracks
    vo.feature = 'DISTANCE_TO_EDGE'
    vo.inputs['Scale'].default_value = 0.22
    nt.links.new(geo.outputs['Position'], vo.inputs['Vector'])
    crack = _ramp(nt, vo.outputs['Distance'], [(0.0, (0.72,) * 3), (0.06, (1.0,) * 3)])
    crack = _mix(nt, (1.0, 1.0, 1.0), crack, at.outputs['Alpha'], 'MIX')
    nt.links.new(_mix(nt, col_, crack, 1.0, 'MULTIPLY'), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.95
    bp = _n(nt, 'ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.35
    bp.inputs['Distance'].default_value = 0.12
    n3 = _n(nt, 'ShaderNodeTexNoise')
    n3.inputs['Scale'].default_value = 5.0
    n3.inputs['Detail'].default_value = 3.0
    nt.links.new(geo.outputs['Position'], n3.inputs['Vector'])
    nt.links.new(n3.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs[0], b.inputs['Normal'])
    me.materials.append(m)
    return link(bpy.data.objects.new('ground', me))


def road_marks(s0, s1):
    """the two ruts (pale powder, 1.4 m apart), braided spurs round soft spots and a hoof-churned verge, lying on the
    ground between arc lengths s0 and s1"""
    rm = surf('rut', '#e3cfa8', blot=0.12, facet=0.0)
    vm = surf('verge', '#b99c78', blot=0.2, facet=0.0)
    ss = np.arange(s0, s1, 2.5)
    x, y, tx, ty = road_pt(ss)
    nx, ny = -ty, tx
    for nm, off, hw, m, dz in (('rutL', -0.7, 0.24, rm, 0.05), ('rutR', 0.7, 0.24, rm, 0.05), ('verge', 4.2, 1.5, vm, 0.03), ('spur', -3.4, 0.2, rm, 0.04)):
        wob = 0.5 * np.sin(ss / 37.0 + off) if nm in ('verge', 'spur') else 0.0
        vs, fs = [], []
        for i in range(len(ss)):
            for sgn in (-1, 1):
                px, py = x[i] + nx[i] * (off + wob[i] if nm in ('verge', 'spur') else off) + sgn * nx[i] * hw, y[i] + ny[i] * (off + (wob[i] if nm in ('verge', 'spur') else 0)) + sgn * ny[i] * hw
                vs.append((px, py, 0.0))
            if i and not (nm == 'spur' and (i // 40) % 3):
                fs.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        V_ = np.array(vs)
        V_[:, 2] = ground_h(V_[:, 0], V_[:, 1]) + dz
        mesh_ob('road_' + nm, V_.tolist(), fs, m)
    # the plank-and-brush crossing where the road drops into the arroyo
    sx = float(ROADS_[np.argmin(np.abs(ROADP[:, 1] - arroyo_y(ROADP[:, 0])))])
    cx, cy, tx_, ty_ = (float(v) for v in road_pt(sx))
    pm = surf('plank', '#8a7257', blot=0.2, plank={'w': 0.25, 'l': 3.2, 'axis': 'x'}, facet=0.0)
    for i in range(14):
        b_ = box(f'cross{i}', (cx + tx_ * (i - 6.5) * 0.32, cy + ty_ * (i - 6.5) * 0.32, gz(cx, cy) + 0.07), (0.28, 3.3, 0.06), pm, rot=math.atan2(ty_, tx_))
    return sx


def mountains(shadows=True):
    """three hand-cut ranges, each a step bluer and paler: a crest line with spurs running out on long diagonal fold
    lines, canyon fans at the feet, strata bands on the nearest. Cloud shadows lie on the far two."""
    crests = [  # (x of the crest by y), peak height, half width, palette (low, high, shadow), fold wavelength
        ([(-9300, -26000), (-9000, -15000), (-8600, -6000), (-9500, 2000), (-10200, 9000), (-9600, 17000), (-10600, 30000)], 470.0, 2100.0, ('#8f7f86', '#a08a86', '#6f6577'), 520.0),
        ([(-14800, -30000), (-14000, -14000), (-14900, -3000), (-13800, 8000), (-14600, 19000), (-15600, 34000)], 860.0, 3000.0, ('#9a94a8', '#a9a0ae', '#857f9c'), 760.0),
        ([(-21500, -36000), (-20500, -16000), (-21300, 0), (-20200, 15000), (-21800, 40000)], 1300.0, 3600.0, ('#aeb0c6', '#b9b9cb', '#9da0bd'), 1000.0)]
    clouds = [(-13800.0, 5200.0, 2100.0), (-19800.0, 12500.0, 2600.0), (-14500.0, -6500.0, 1800.0)] if shadows else []
    for k, (cp, Hh, W, pal, lam) in enumerate(crests):
        cp = np.array(cp, dtype=float)
        ys = np.arange(cp[0, 1], cp[-1, 1], lam / 7.0)
        cx = np.interp(ys, cp[:, 1], cp[:, 0])
        aa = np.linspace(-1.0, 1.0, 41)
        Yg, Ag = np.meshgrid(ys, aa, indexing='ij')
        Xg = np.interp(Yg, ys, cx) + Ag * W
        base = ground_h(Xg.ravel(), Yg.ravel()).reshape(Xg.shape)
        peak = Hh * (0.30 + 1.25 * vnoise(Yg / (lam * 1.5), 0 * Yg, 40 + k) ** 1.4) * (0.86 + 0.28 * (vnoise(Yg / (lam * 0.33), 0 * Yg, 60 + k) - 0.5))   # a skyline of separate summits and saddles
        prof = np.clip(1.0 - np.abs(Ag), 0.0, 1.0) ** 1.6
        fold = np.abs(np.sin(np.pi * (Yg + Ag * W * 1.15) / lam))                # spurs and canyons on a long diagonal
        fold2 = np.abs(np.sin(np.pi * (Yg - Ag * W * 0.7) / (lam * 0.37) + 1.3))
        ridge = 0.62 + 0.38 * fold ** 0.7 * (0.75 + 0.25 * fold2)
        h = peak * prof * (ridge * (1 - prof ** 3) + prof ** 3) + 60.0 * (1 - np.abs(Ag)) * (1 - prof)   # fans at the feet
        Z = base + h
        nx, ny = Xg.shape
        idx = np.arange(nx * ny).reshape(nx, ny)
        fs = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
        ob = mesh_ob(f'range{k}', np.stack([Xg.ravel(), Yg.ravel(), Z.ravel()], 1).tolist(), [tuple(int(i) for i in f) for f in fs])
        lo, hi, shd = (np.array(srgb(c)) for c in pal)
        zz = (h / (Hh * 1.2)).ravel()
        bed = (np.floor((Z.ravel() + 0.05 * Yg.ravel()) / (70.0 + 30 * k)) % 2) * (0.07 if k == 0 else 0.03)     # strata
        col = lo[None] * (1 - zz[:, None]) + hi[None] * zz[:, None]
        col = col * (1.0 - bed[:, None])
        cany = (_ss(fold.ravel(), 0.0, 0.3))[:, None]                             # shadowed canyons
        col = col * (0.82 + 0.18 * cany)
        for (sx, sy, sr) in clouds:
            w = (np.exp(-(((Xg.ravel() - sx) / sr) ** 2 + ((Yg.ravel() - sy) / (sr * 1.5)) ** 2)) > 0.45).astype(float)[:, None] * (0.75 if k else 0.0)
            col = col * (1 - w) + shd[None] * w
        ca = ob.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        ca.data.foreach_set('color', np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32).ravel())
        m = bpy.data.materials.new(f'range{k}')
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        at = _n(m.node_tree, 'ShaderNodeAttribute', attribute_name='Col')
        m.node_tree.links.new(at.outputs['Color'], b.inputs['Base Color'])
        em = [k_ for k_ in ('Emission Color', 'Emission') if k_ in b.inputs][0]
        m.node_tree.links.new(at.outputs['Color'], b.inputs[em])
        if 'Emission Strength' in b.inputs:
            b.inputs['Emission Strength'].default_value = 0.18 + 0.14 * k         # aerial perspective: the far ranges carry their own light
        b.inputs['Roughness'].default_value = 1.0
        ob.data.materials.append(m)


# ------------------------------------------------------------------ plants (Chihuahuan: no saguaro)
PLM = {}


def plant_meshes():
    """creosote (airy, dark olive), mesquite (low, spreading, grey-green), soaptree yucca (shaggy trunk, spike rosette,
    some with a dry stalk), ocotillo (a fan of whips), prickly pear, bunch grass: three variants each"""
    M = dict(creo=surf('pl_creo', '#56603a', blot=0.25, facet=0.2), mesq=surf('pl_mesq', '#7c8468', blot=0.25, facet=0.2),
             yuc=surf('pl_yuc', '#7f8a5c', blot=0.2, facet=0.15), trunk=surf('pl_trunk', '#6a5843', blot=0.25, facet=0.1),
             stalk=surf('pl_stalk', '#b79c6a', blot=0.1), oco=surf('pl_oco', '#6a6a48', blot=0.2), pear=surf('pl_pear', '#7a9a62', blot=0.2, facet=0.15),
             grass=surf('pl_grass', '#d2bd84', blot=0.2, facet=0.1))
    out = {}

    def blade(bm, base, tip, w, mi):
        side = Vector((-(tip - base).y, (tip - base).x, 0))
        side = side.normalized() * w if side.length > 1e-6 else Vector((w, 0, 0))
        vs = [bm.verts.new(base - side), bm.verts.new(base + side), bm.verts.new(tip)]
        bm.faces.new(vs).material_index = mi
        up = Vector((0, 0, 1)).cross(side).normalized() * w
        vs = [bm.verts.new(base - up), bm.verts.new(base + up), bm.verts.new(tip)]
        bm.faces.new(vs).material_index = mi

    def done(name, bm, mats):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        out.setdefault(name.split('_')[0], []).append(me)
    for v in range(3):
        rr = random.Random(70 + v)
        bm = bmesh.new()                                                       # creosote: 14-20 thin stems fanning up, leafy tips
        for i in range(rr.randint(14, 20)):
            a, t = rr.uniform(0, 6.28), rr.uniform(0.25, 0.75)
            tip = Vector((math.cos(a) * t, math.sin(a) * t, rr.uniform(0.9, 1.5)))
            blade(bm, Vector((math.cos(a) * 0.08, math.sin(a) * 0.08, 0)), tip, 0.09, 0)
            blade(bm, tip * 0.8, tip + Vector((rr.uniform(-0.2, 0.2), rr.uniform(-0.2, 0.2), 0.12)), 0.17, 0)
        done(f'creo_{v}', bm, [M['creo']])
        bm = bmesh.new()                                                       # mesquite: a low spreading dome of flat leaf masses
        for i in range(9):
            r = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
            c = Vector((rr.uniform(-1.3, 1.3), rr.uniform(-1.3, 1.3), rr.uniform(0.5, 1.0)))
            s = Vector((rr.uniform(0.6, 1.1), rr.uniform(0.6, 1.1), rr.uniform(0.25, 0.42)))
            for vv in r['verts']:
                vv.co = c + Vector((vv.co.x * s.x, vv.co.y * s.y, vv.co.z * s.z))
        for i in range(5):
            a = rr.uniform(0, 6.28)
            blade(bm, Vector((0, 0, 0)), Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, 0.7)), 0.06, 0)
        done(f'mesq_{v}', bm, [M['mesq']])
        bm = bmesh.new()                                                       # soaptree yucca
        th = rr.uniform(0.9, 1.9)
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=0.09, radius2=0.13, depth=th)
        for vv in r['verts']:
            vv.co.z += th / 2
        for f in bm.faces:
            f.material_index = 1
        top = Vector((0, 0, th))
        for i in range(34):
            a, el = rr.uniform(0, 6.28), rr.uniform(-0.5, 1.4)
            blade(bm, top, top + Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))) * rr.uniform(0.55, 0.8), 0.035, 0)
        for i in range(14):                                                    # the shag of dead leaves down the trunk
            a = rr.uniform(0, 6.28)
            z0 = rr.uniform(0.3, th)
            blade(bm, Vector((0, 0, z0)), Vector((math.cos(a) * 0.4, math.sin(a) * 0.4, z0 - 0.45)), 0.04, 1)
        if v != 1:
            blade(bm, top, top + Vector((0.05, 0.0, rr.uniform(1.6, 2.4))), 0.03, 2)
            for i in range(8):
                z1 = th + rr.uniform(1.2, 2.3)
                a = rr.uniform(0, 6.28)
                blade(bm, Vector((0.04, 0, z1)), Vector((0.04 + math.cos(a) * 0.22, math.sin(a) * 0.22, z1 + 0.16)), 0.05, 2)
        done(f'yuc_{v}', bm, [M['yuc'], M['trunk'], M['stalk']])
        bm = bmesh.new()                                                       # ocotillo
        for i in range(rr.randint(7, 10)):
            a, t = rr.uniform(0, 6.28), rr.uniform(0.5, 1.0)
            blade(bm, Vector((0, 0, 0)), Vector((math.cos(a) * t, math.sin(a) * t, rr.uniform(2.2, 3.4))), 0.03, 0)
        done(f'oco_{v}', bm, [M['oco']])
        bm = bmesh.new()                                                       # prickly pear: pads
        for i in range(rr.randint(5, 8)):
            c = Vector((rr.uniform(-0.5, 0.5), rr.uniform(-0.5, 0.5), rr.uniform(0.15, 0.7)))
            r = bmesh.ops.create_circle(bm, cap_ends=True, segments=7, radius=rr.uniform(0.16, 0.26))
            rot = Euler((math.pi / 2 + rr.uniform(-0.3, 0.3), 0, rr.uniform(0, 3.14))).to_matrix()
            for vv in r['verts']:
                vv.co = c + rot @ Vector((vv.co.x, vv.co.y * 1.3, 0))
        done(f'pear_{v}', bm, [M['pear']])
        bm = bmesh.new()                                                       # bunch grass
        for i in range(16):
            a, t = rr.uniform(0, 6.28), rr.uniform(0.1, 0.32)
            blade(bm, Vector((0, 0, 0)), Vector((math.cos(a) * t, math.sin(a) * t, rr.uniform(0.3, 0.6))), 0.02, 0)
        done(f'grass_{v}', bm, [M['grass']])
    PLM.update(out)
    return out


_PN = [0]


def plant(kind, x, y, s=1.0, rot=None, v=None):
    me = PLM[kind][R.randrange(3) if v is None else v]
    ob = link(bpy.data.objects.new(f'pl_{kind}{_PN[0]}', me))
    _PN[0] += 1
    ob.location = (x, y, gz(x, y) - 0.03)
    ob.rotation_euler.z = R.uniform(0, 6.28) if rot is None else rot
    ob.scale = (s, s, s)
    return ob


def scatter(n, centre, radius, wedge=None, seed=1, mix=(('creo', 0.52), ('grass', 0.2), ('mesq', 0.12), ('yuc', 0.07), ('pear', 0.05), ('oco', 0.04)), keep=6.0):
    """hand-seeded clusters, not a uniform scatter: n plants round cluster centres inside a disc (or a wedge of
    bearings from `centre`: (az0, az1, r0, r1)); none on the road; density falls away from the arroyo"""
    rr = random.Random(seed)
    kinds, wts = [k for k, _ in mix], [w for _, w in mix]
    made, tries = 0, 0
    cl = None
    while made < n and tries < n * 30:
        tries += 1
        if cl is None or rr.random() < 0.22:
            if wedge:
                a, r_ = math.radians(rr.uniform(wedge[0], wedge[1])), math.sqrt(rr.uniform((wedge[2] / wedge[3]) ** 2, 1.0)) * wedge[3]
                cl = (centre[0] + math.sin(a) * r_, centre[1] + math.cos(a) * r_)
            else:
                a, r_ = rr.uniform(0, 6.28), math.sqrt(rr.random()) * radius
                cl = (centre[0] + math.cos(a) * r_, centre[1] + math.sin(a) * r_)
        sp = 2.5 + 0.02 * math.hypot(cl[0] - centre[0], cl[1] - centre[1])
        x, y = cl[0] + rr.gauss(0, sp * 2.2), cl[1] + rr.gauss(0, sp * 2.2)
        if float(road_dist(np.array([x]), np.array([y]))[0]) < keep or float(playa_w(np.array([x]), np.array([y]))[0]) > 0.3:
            continue
        da = abs(y - float(arroyo_y(x)))
        if rr.random() > 0.35 + 0.65 * math.exp(-da / 380.0):
            continue
        k = rr.choices(kinds, wts)[0]
        plant(k, x, y, rr.uniform(0.75, 1.3) * (1.25 if k == 'creo' else 1.0))
        made += 1
    return made


def stones(c0, fw, lf, n=46, d0=4.0, d1=26.0, spread=0.32, seed=3):
    """foreground stones on the ground in front of the lens: small faceted rocks, a few bigger"""
    rr = random.Random(seed)
    m = surf('stone', '#8f7d6a', blot=0.3, facet=0.25)
    m2 = surf('stone_d', '#6a5c52', blot=0.3, facet=0.25)
    for i in range(n):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * rr.uniform(0.8, 1.3), v.co.y * rr.uniform(0.8, 1.3), v.co.z * rr.uniform(0.45, 0.8)))
        o = bm_ob(f'stone{i}', bm, m if i % 3 else m2)
        d = rr.uniform(d0, d1)
        q = c0 + fw * d + lf * rr.uniform(-1.0, 1.0) * d * spread
        sc_ = rr.uniform(0.08, 0.22) * (2.2 if i % 9 == 0 else 1.0)
        o.location = (q.x, q.y, gz(q.x, q.y) + sc_ * 0.2)
        o.scale = (sc_,) * 3
        o.rotation_euler.z = rr.uniform(0, 6.28)


def far_scrub(n=26000, half=5200.0, seed=9, clear=220.0):
    """the far field: every shrub as a small dark tuft in one mesh (dots from the air and on the long lens)"""
    rs = np.random.RandomState(seed)
    x, y = rs.uniform(-half, half, n) + 0.0, rs.uniform(-half, half, n) - 300.0
    keep = (road_dist(x, y) > 7.0) & (playa_w(x, y) < 0.3) & (rs.uniform(0, 1, n) < 0.3 + 0.7 * np.exp(-np.abs(y - arroyo_y(x)) / 500.0) * (0.5 + vnoise(x / 400.0, y / 400.0, 33)))
    c_ = CAMP[N // 2]
    keep = keep & (np.hypot(x - c_.x, y - c_.y) > clear)             # (near the lens a tuft is a bare pyramid: real plants stand there)
    x, y = x[keep], y[keep]
    z = ground_h(x, y)
    s = rs.uniform(0.7, 1.5, len(x))
    V_ = np.zeros((len(x), 4, 3))
    for j, (dx, dy, dz) in enumerate(((-0.9, -0.5, 0), (0.9, -0.5, 0), (0, 0.95, 0), (0, 0, 1.25))):
        V_[:, j, 0], V_[:, j, 1], V_[:, j, 2] = x + dx * s, y + dy * s, z + dz * s
    idx = np.arange(len(x))[:, None] * 4
    fs = np.concatenate([idx + np.array(t)[None] for t in ((0, 1, 3), (1, 2, 3), (2, 0, 3))], 0)
    me = bpy.data.meshes.new('far_scrub')
    me.from_pydata(V_.reshape(-1, 3).tolist(), [], fs.tolist())
    me.materials.append(surf('pl_far', '#5f6544', blot=0.2, facet=0.15))
    return link(bpy.data.objects.new('far_scrub', me))


# ================================================================== machines, riders, dust
def no_lettering(root):
    for o in list(root.children_recursive):
        if '_num' in o.name:
            bpy.data.objects.remove(o, do_unlink=True)


TRUCKB = {}


def truck(name, make='jeffery', canvas=True, driver=True):
    """a kit truck (lettering removed); one model per (make, canvas, driver), the rest instances"""
    key = (make, canvas, driver)
    if key not in TRUCKB:
        r = VK['army_truck'](name, make=make, canvas=canvas, load=0.8, driver=driver, number='0', wear=0.8, seed=len(TRUCKB))
        no_lettering(r)
        TRUCKB[key] = r
        return r
    r = VK['instance'](TRUCKB[key], name)
    r.animation_data_clear()
    return r


def drive(root, s_fn, bounce=1.0, seed=0, lat=0.0):
    """key a wheeled root along the road: s_fn(f) = arc length; it follows the ground, pitches with the slope, bounces
    on its own noise (pitch +-1.2 deg, heave 3-5 cm), and the wheels turn at road speed"""
    rr = random.Random(seed)
    p1, p2, per1, per2 = rr.uniform(0, 6.28), rr.uniform(0, 6.28), rr.uniform(0.6, 1.1), rr.uniform(0.35, 0.6)
    locs, rots = [], []
    for f in FR:
        s = s_fn(f)
        x, y, tx, ty = (float(v) for v in road_pt(s))
        x, y = x - ty * lat, y + tx * lat
        za, zb = gz(x + tx * 1.6, y + ty * 1.6), gz(x - tx * 1.6, y - ty * 1.6)
        t = f / FPS
        hv = bounce * (0.04 * math.sin(2 * math.pi * t / per1 + p1) + 0.015 * math.sin(2 * math.pi * t / per2 + p2))
        pt = -math.atan2(za - zb, 3.2) + bounce * math.radians(1.2) * math.sin(2 * math.pi * t / per1 + p1 + 1.3)
        rl = bounce * math.radians(0.8) * math.sin(2 * math.pi * t / per2 + p2)
        locs.append((x, y, (za + zb) / 2 + hv))
        rots.append((rl, pt, math.atan2(ty, tx)))
    bake_vec(root, 'location', FR, locs, interp='LINEAR')
    bake_vec(root, 'rotation_euler', FR, rots, interp='LINEAR')
    s0 = s_fn(0)
    VK['roll_keys'](root, FR, lambda f: s_fn(f) - s0)
    return locs


def tourer(name):
    """an open four-seat tourer (Dodge type), top folded, spare tyres on the side, two dark shapes in the back.
    Origin: the ground, mid-wheelbase, forward +x. Wheels are simple discs (it is never near the lens)."""
    od = surf('tr_od', '#4a4a36', blot=0.15, grime=0.3, dust_top=0.4)
    dk = surf('tr_dk', '#1f1e1c', blot=0.1)
    cv = surf('tr_cv', '#8f8468', blot=0.15)
    root = emp(name)
    for nm, c, s in (('body', (-0.2, 0, 0.78), (2.7, 1.45, 0.5)), ('hood', (1.45, 0, 0.86), (1.1, 0.95, 0.46)), ('rad', (2.02, 0, 0.84), (0.08, 0.8, 0.56)),
                     ('scr', (0.75, 0, 1.32), (0.05, 1.3, 0.42)), ('seatf', (0.1, 0, 1.08), (0.25, 1.3, 0.5)), ('seatr', (-1.15, 0, 1.08), (0.25, 1.3, 0.5)),
                     ('top', (-1.75, 0, 1.2), (0.5, 1.45, 0.3)), ('fenf', (1.6, 0, 0.62), (1.0, 1.75, 0.06)), ('fenr', (-1.2, 0, 0.62), (1.0, 1.75, 0.06))):
        box(f'{name}_{nm}', c, s, cv if nm == 'top' else dk if nm in ('rad', 'scr') else od).parent = root
    for i, (x, y) in enumerate(((1.6, 0.8), (1.6, -0.8), (-1.2, 0.8), (-1.2, -0.8), (0.5, 0.95))):
        w = cyl(f'{name}_w{i}', (0, 0, 0), 0.4, 0.12, dk, n=14)
        w.parent, w.location, w.rotation_euler = root, (x, y, 0.4 if i < 4 else 0.85), (math.pi / 2, 0, 0)
    for i, (x, y) in enumerate(((0.3, -0.33), (-0.95, 0.3), (-0.95, -0.3))):
        box(f'{name}_p{i}', (x, y, 1.42), (0.3, 0.42, 0.62), dk).parent = root
        cyl(f'{name}_h{i}', (x, y, 1.72), 0.2, 0.1, dk, n=8).parent = root           # campaign hats as dark discs
    root['vk'] = json.dumps(dict(axles=[]))
    return root


DUSTM = {}


def dust_mats():
    DUSTM['root'] = softmat('d_root', '#f2c882', 0.72, emit=0.85, edge=(0.14, 0.62))
    DUSTM['trail'] = softmat('d_trail', '#f6d190', 0.5, emit=0.95, edge=(0.10, 0.64))
    DUSTM['hoof'] = softmat('d_hoof', '#f2cc8c', 0.42, emit=0.85, edge=(0.12, 0.62))


WIND = Vector((1.5, 1.1, 0.0))                              # light, from the south-west: the dust drifts north-east and thins


def dust_trail(name, pos_fn, seed=1, big=1.0, a=1.0, hoof=False):
    """the root of a trail: soft cards born at the wheels (or hooves), growing and rising as they drift north-east"""
    if hoof:
        card_stream(name, DUSTM['hoof'], 6, FR, pos_fn, WIND + Vector((0, 0, 0.1)), 5.0, 0.5, 4.5, a0=0.75 * a, stretch=1.5, rise=1.2, seed=seed, jitter=0.35, fadein=18.0)
    else:
        card_stream(name + 'r', DUSTM['root'], 7, FR, pos_fn, WIND * 0.5, 2.2, 0.8 * big, 3.6 * big, a0=0.95 * a, stretch=1.3, rise=1.4, seed=seed, jitter=0.5, fadein=10.0)
        card_stream(name + 't', DUSTM['trail'], 11, FR, pos_fn, WIND, 13.0, 2.6 * big, 17.0 * big, a0=0.8 * a, stretch=1.7, rise=6.5, seed=seed + 40, jitter=0.6, fadein=14.0)
    for o in bpy.data.objects:
        if o.name.startswith(name):
            o['soft'] = 1


def dust_slab(name, s0, s1, dens, hgt=11.0, wid=34.0, off=14.0, stale=False, step=160.0):
    """the joined haze of the column: volume slabs laid along the road (shifted down-wind), torn by noise, forward
    scattering so they glow against the sun. stale=True: the smears thin over the shot (the noise threshold rises)"""
    if NOVOL:
        return
    k = 0
    s = s0
    while s < s1:
        x0, y0, _, _ = (float(v) for v in road_pt(s))
        x1, y1, _, _ = (float(v) for v in road_pt(min(s1, s + step)))
        L = math.hypot(x1 - x0, y1 - y0)
        cx, cy = (x0 + x1) / 2 + WIND.x / WIND.length * off, (y0 + y1) / 2 + WIND.y / WIND.length * off
        zb = gz(cx, cy)
        hz = vol_box(f'{name}{k}', (-L / 2 - 8, -wid / 2, 0), (L / 2 + 8, wid / 2, hgt), dens * (0.8 + 0.4 * math.sin(k * 1.7) ** 2), col=(1.0, 0.80, 0.52), aniso=0.78,
                     noise=(2.6, 0.36, 0.70), grad='bottom', drift=(WIND.x * 0.5, WIND.y * 0.5) if stale else None, frames=FR)
        if not stale:
            hz.location = (cx, cy, zb + hgt / 2)
        else:
            fc = hz.animation_data.action.fcurves
            for c in fc:
                for kp in c.keyframe_points:
                    kp.co.y += (cx, cy, zb + hgt / 2 - hgt / 2)[c.array_index]
                c.update()
            rp = [n_ for n_ in hz.data.materials[0].node_tree.nodes if n_.type == 'VALTORGB'][0]
            rp.name = 'tear'
            bake(hz.data.materials[0].node_tree, 'nodes["tear"].color_ramp.elements[0].position', 0, [0, N - 1], [0.36, 0.36 + 0.3 * (0.70 - 0.36)], 'LINEAR')
        hz.rotation_euler.z = math.atan2(y1 - y0, x1 - x0)
        s += step
        k += 1


class Rider:
    """a mounted trooper as swapping profile cards on an empty that walks a ground path. The quads face the lens every
    frame (ones); the cell changes every `per` frames; the cycle is the drawn cells in order. flip is chosen so the
    horse faces its travel as the lens sees it."""

    def __init__(self, nm, sname, cells, path, per=4, phase=0, height=2.45, pace=1.0):
        d, st, cs = sset(sname)
        mpp = height / max(cs[c]['h'] for c in cells)
        self.e = emp('rider_' + nm)
        pm = path(N // 2)
        v = Vector(path(N // 2 + 1)) - Vector(pm)
        tc = (CAMP[N // 2] - Vector((pm[0], pm[1], 0))).to_2d().normalized()
        right = Vector((-tc.y, tc.x))                       # the lens's right, on the ground (tc points from the rider to the lens)
        flip = v.to_2d().dot(right) < 0                     # the cells are drawn facing right
        locs, rots = [], []
        for f in FR:
            x, y = path(f)[:2]
            cp = CAMP[f]
            locs.append((x, y, gz(x, y) + 0.02))
            rots.append((0, 0, math.atan2(cp.y - y, cp.x - x) + math.pi / 2))
        bake_vec(self.e, 'location', FR, locs, interp='LINEAR')
        bake_vec(self.e, 'rotation_euler', FR, rots, interp='LINEAR')
        for i, c in enumerate(cells):
            m, W, Hh = card_mat(sname, c, False)
            w, h = W * mpp, Hh * mpp
            ax = st.get('anchor', {}).get(c, W / 2) * mpp
            if flip:
                ax = w - ax
            me = bpy.data.meshes.new(f'{nm}_{c}')
            me.from_pydata([(-ax, 0, 0), (w - ax, 0, 0), (w - ax, 0, h), (-ax, 0, h)], [], [(0, 1, 2, 3)])
            ul = me.uv_layers.new()
            for j, l in enumerate(me.loops):
                ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
            me.materials.append(m)
            ob = link(bpy.data.objects.new(f'card_{nm}_{c}', me))
            ob.parent = self.e
            ob.scale = (-1 if flip else 1, 1, 1)
            bake(ob, 'hide_render', 0, FR, [0.0 if (int((f * pace + phase) // per) % len(cells)) == i else 1.0 for f in FR], 'CONSTANT')
        self.flip = flip


def troop(n, path0, heading, speed=1.7, tag='tp', rank=3.2, file=2.2, guidon=True, tenth=(3, 10)):
    """a troop in column of twos: n riders, each on his own phase and pace, spacing jittered, three horse colours plus
    a grey for the guidon bearer, the 10th Cavalry trooper drawing in the ranks named by `tenth`"""
    hd = Vector((heading[0], heading[1])).normalized()
    side = Vector((-hd.y, hd.x))
    sets = ['ep4_cavalry1916', 'ep4_cavalry1916_b', 'ep4_cavalry1916_c']
    out = []
    for i in range(n):
        rk, fl = i // 2, i % 2
        jit = Vector((R.uniform(-0.4, 0.4), R.uniform(-0.4, 0.4)))
        p0 = Vector(path0) - hd * (rk * rank) + side * ((fl - 0.5) * file) + jit
        pace = R.uniform(0.94, 1.06)

        def path(f, p0=p0, pace=pace):
            p = p0 + hd * speed * pace * f / FPS
            return (p.x, p.y)
        if i in tenth:
            sn, cells, per = 'ep4_cavalry10', ['ea1', 'ea3'], 6
        elif i == 0 and guidon:
            sn, cells, per = 'ep4_cavalry1916_g', ['ea1', 'ea2', 'ea3'], 4
        else:
            sn, cells, per = sets[(i * 7 + rk) % 3], ['ea1', 'ea2', 'ea3'], 4
        r = Rider(f'{tag}{i}', sn, cells, path, per=per, phase=R.randrange(12), pace=pace)
        out.append((r, path))
        if i == 0 and guidon:                                # a red-over-white swallow-tail on a lance, no number
            ln = cyl(f'{tag}_lance', (0, 0, 0), 0.02, 2.6, surf('lance', '#7a6243', blot=0.1), n=5)
            ln.parent, ln.location = r.e, (0.25 * (-1 if r.flip else 1), 0.02, 2.4)
            for j, (hexc, z0) in enumerate((('#b5352f', 3.55), ('#ece6d6', 3.25))):
                g = mesh_ob(f'{tag}_guidon{j}', [(0, 0, 0), (0, 0, 0.3), (0.95, 0, 0.3 if j == 0 else 0.15), (0.6, 0, 0.0 if j == 0 else 0.15)] if True else [], [(0, 1, 2, 3)],
                            surf(f'guidon{j}', hexc, blot=0.0, facet=0.0))
                g.parent, g.location = r.e, (0.25 * (-1 if r.flip else 1), 0.0, z0)
                g.scale.x = 1 if r.flip else -1
    return out


def jenny(name='jn3', glow=0.42):
    """the kit JN-3: rudder plain (no star), no lettering, the crew as small dark helmet shapes, linen that takes light"""
    r = VK['jn3'](name, flying=True, number='0', star=False, crew=2, prop='both', wear=0.3, over={'crew_skin': '#2e241d', 'crew_khaki': '#3d3526'})
    no_lettering(r)
    vi = VK['info'](r)
    VK['spin'](vi['prop'], 1200.0)
    for o in r.children_recursive:
        for sl in o.material_slots:
            if sl.material and 'linen' in sl.material.name:
                b = sl.material.node_tree.nodes.get('Principled BSDF')
                if b and glow and not sl.material.get('glow'):
                    em = [k_ for k_ in ('Emission Color', 'Emission') if k_ in b.inputs][0]
                    src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
                    if src:
                        sl.material.node_tree.links.new(src, b.inputs[em])
                    else:
                        b.inputs[em].default_value = b.inputs['Base Color'].default_value
                    if 'Emission Strength' in b.inputs:
                        b.inputs['Emission Strength'].default_value = glow          # clear-doped linen glows with the sun behind it
                    sl.material['glow'] = 1
    return r, bpy.data.objects[vi['airframe']]


def fly(root, af, path, bank=None, rock=1.0, seed=2):
    """key the plane along path(f) -> (x, y, z): yaw from its track, slow rolls of +-3 deg, yaw hunting, thermal heave"""
    rr = random.Random(seed)
    ph = [rr.uniform(0, 6.28) for _ in range(4)]
    locs, rots, afr = [], [], []
    for f in FR:
        p, q = Vector(path(f)), Vector(path(f + 1))
        t = f / FPS
        yaw = math.atan2(q.y - p.y, q.x - p.x) + rock * math.radians(1.2) * math.sin(2 * math.pi * t / 2.9 + ph[0])
        locs.append((p.x, p.y, p.z + rock * 0.5 * math.sin(2 * math.pi * t / 3.7 + ph[1])))
        rots.append((0, 0, yaw))
        afr.append((rock * math.radians(3.0) * math.sin(2 * math.pi * t / 4.3 + ph[2]) + (bank(f) if bank else 0.0),
                    -math.atan2(q.z - p.z, max(1e-3, math.hypot(q.x - p.x, q.y - p.y))) + rock * math.radians(1.0) * math.sin(2 * math.pi * t / 2.3 + ph[3]), 0))
    bake_vec(root, 'location', FR, locs, interp='LINEAR')
    bake_vec(root, 'rotation_euler', FR, rots, interp='LINEAR')
    bake_vec(af, 'rotation_euler', FR, afr, interp='LINEAR')


def column(s_head, n=12, speed=4.0, gap=(40.0, 60.0), hero=None, tourer_at=None, dust=1.0):
    """the truck train: n trucks down the road from arc length s_head (the leader) back toward the north, two makes
    mixed, some with the tilt rolled up; each bounces on its own noise and drags its own dust"""
    s = s_head
    out = []
    for i in range(n):
        make = 'jeffery' if (i * 5 + 1) % 7 < 4 else 'white'
        canvas = i % 4 != 2
        r = truck(f'trk{i:02d}', make, canvas, driver=(i != hero))
        spd = speed * (1.0 + 0.04 * math.sin(i * 1.9))
        sf = (lambda f, s=s, spd=spd: s + spd * f / FPS)
        drive(r, sf, seed=i)
        dust_trail(f'dust{i:02d}', lambda f, sf=sf: Vector((float(road_pt(sf(f) - 2.6)[0]), float(road_pt(sf(f) - 2.6)[1]), gz(float(road_pt(sf(f) - 2.6)[0]), float(road_pt(sf(f) - 2.6)[1])) + 0.4)),
                   seed=3 + i, a=dust)
        out.append((r, sf, make))
        s -= R.uniform(*gap)
    if tourer_at is not None:
        t = tourer('tourer')
        sf = (lambda f: tourer_at + 7.0 * f / FPS)
        drive(t, sf, seed=77, lat=-5.2)
        dust_trail('dustcar', lambda f: Vector((float(road_pt(sf(f) - 2.0)[0]) + 5.2 * float(road_pt(sf(f))[3]), float(road_pt(sf(f) - 2.0)[1]) - 5.2 * float(road_pt(sf(f))[2]), gz(*[float(v) for v in road_pt(sf(f))[:2]]) + 0.4)),
                   seed=91, big=0.75, a=dust)
    return out


def base_world(az, el, energy, col, shadows=True, clouds=True, centre=(40.0, -150.0)):
    aim_sun(el, az, energy, col)
    LIGHT.update(DESERT_L, az=az, elev=el)
    build_sky()
    dust_mats()
    plant_meshes()
    ground(centre=centre)
    mountains(shadows=clouds)


def shimmer(strength=2.0):
    """heat shimmer on the far band only: a compositor displacement in a low horizontal band round the horizon, driven
    by a slow noise; capped at 2 px at 50 % so the mountains never wobble. Added after look_v2's own nodes."""
    if os.environ.get('NOSHIM') or SIL:
        return
    from bpy_extras.object_utils import world_to_camera_view
    sc.use_nodes = True
    ct = sc.node_tree
    comp = [n_ for n_ in ct.nodes if n_.type == 'COMPOSITE']
    if not comp:
        return
    comp = comp[0]
    src = comp.inputs[0].links[0].from_socket if comp.inputs[0].links else ct.nodes.new('CompositorNodeRLayers').outputs[0]
    tex = bpy.data.textures.new('shim', 'CLOUDS')
    tex.noise_scale = 0.05
    tn = ct.nodes.new('CompositorNodeTexture')
    tn.texture = tex
    tn.name = 'shim_tex'
    bake(ct, 'nodes["shim_tex"].inputs[0].default_value', 1, [0, N - 1], [0.0, 0.9 * (N - 1) / FPS], 'LINEAR')
    tn.inputs[1].default_value = (1.0, 9.0, 1.0)
    bm_ = ct.nodes.new('CompositorNodeBoxMask')
    bm_.name = 'shim_band'
    bm_.width, bm_.height = 2.0, 0.045
    ys = []
    for f in FR:
        sc.frame_set(f)
        cp = CAMP[f]
        fw = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
        far = Vector((cp.x + fw.x * 6000.0, cp.y + fw.y * 6000.0, 0.0))
        ys.append(world_to_camera_view(sc, cam, far)[1] + 0.012)
    sc.frame_set(0)
    bake(ct, 'nodes["shim_band"].y', 0, FR, ys, 'LINEAR')
    bl = ct.nodes.new('CompositorNodeBlur')
    bl.size_x, bl.size_y = 0, int(14 * SCALE / 50)
    ct.links.new(bm_.outputs[0], bl.inputs[0])
    sub = ct.nodes.new('CompositorNodeMath')
    sub.operation = 'SUBTRACT'
    ct.links.new(tn.outputs['Value'], sub.inputs[0])
    sub.inputs[1].default_value = 0.5
    mul = ct.nodes.new('CompositorNodeMath')
    mul.operation = 'MULTIPLY'
    ct.links.new(sub.outputs[0], mul.inputs[0])
    ct.links.new(bl.outputs[0], mul.inputs[1])
    cmb = ct.nodes.new('CompositorNodeCombineXYZ')
    ct.links.new(mul.outputs[0], cmb.inputs[0])
    ct.links.new(mul.outputs[0], cmb.inputs[1])
    dp = ct.nodes.new('CompositorNodeDisplace')
    px = strength * 2.0 * SCALE / 50.0
    dp.inputs[2].default_value, dp.inputs[3].default_value = px * 2.0, px
    ct.links.new(src, dp.inputs[0])
    ct.links.new(cmb.outputs[0], dp.inputs[1])
    ct.links.new(dp.outputs[0], comp.inputs[0])


# ------------------------------------------------------------------ s09_01: the column, long lens
def shot_s09_01():
    """135 mm from the knoll, looking north-west up the road into the light: the truck train comes obliquely toward the
    lens, its plumes stacked in layers against the ranges; a troop crosses the foreground right to left in strict
    profile; the tourer overtakes; the plane's shadow runs across the trucks."""
    base_world(float(os.environ.get('SUNAZ', '312')), 14.0, 5.6, (1.0, 0.80, 0.56))      # low, three-quarter behind the column (the lens looks about 340)
    sC = S_KNOLL - 60.0
    x, y, tx, ty = (float(v) for v in road_pt(sC))
    east = Vector((ty, -tx, 0))
    c0 = Vector((x, y, 0)) + east * 6.0                       # 14 m off the road on its west side ('east' is the road's right hand going south), looking up it at the column coming on
    c0.z = gz(c0.x, c0.y) + 1.3
    xa, ya = (float(v) for v in road_pt(sC - 85.0)[:2])                     # (TOP audit: the road bends away north-west; aim at its near stretch,
    az0 = math.atan2(xa - c0.x, ya - c0.y) + math.radians(float(os.environ.get('AZOFF', '-4.0')))   # the far trucks then run off to the left distance)

    def camf(f):
        u = ease_io(f / (N - 1))
        az = az0 - math.radians(2.0) * u
        p = c0 + Vector((0, 0, -0.2 * u))
        return p, p + Vector((math.sin(az), math.cos(az), 0.019 + 0.003 * u)) * 300.0, 85.0, 0.0      # (85 mm: at 135 the ranges left no sky and the trucks were specks)
    bake_cam(camf)
    camd.dof.use_dof = False
    sun.data.shadow_cascade_max_distance = 1400.0
    sx = road_marks(S_KNOLL - 1900.0, S_KNOLL + 500.0)
    col = column(sC - 118.0, n=12, speed=4.0, gap=(30.0, 44.0), tourer_at=sC - 330.0, dust=0.7)
    dust_slab('slab', sC - 1400.0, sC - 230.0, 0.004, hgt=10.0, wid=30.0)
    # the troop: 14 riders in twos crossing right to left 62 m out on the lens's right, square to it
    vd = Vector((math.sin(az0), math.cos(az0)))
    lf = Vector((-vd.y, vd.x))
    mid = c0.to_2d() + vd * 40.0                             # 40 m out, crossing the road in front of the column: a quarter of the frame high
    tp = troop(8, mid + lf * 1.0, lf, tag='tp')              # eight in twos: they clear the road and the trucks behind show as they pass
    for j in range(0, 8, 2):
        dust_trail(f'hoof{j}', lambda f, pth=tp[j][1]: Vector((pth(f)[0], pth(f)[1], gz(*pth(f)) + 0.25)) - Vector((lf.x, lf.y, 0)) * 1.0, seed=20 + j, hoof=True)
    scatter(900, tuple(c0.to_2d()), 0, wedge=(math.degrees(az0) - 16, math.degrees(az0) + 16, 30.0, 1100.0), seed=4)
    far_scrub()
    # foreground (dark, soft): a soaptree yucca with a dry stalk at the frame's left edge, bunch grass along the bottom
    fw = Vector((vd.x, vd.y, 0))
    p = c0 + fw * 15.0 + Vector((lf.x, lf.y, 0)) * 2.95
    plant('yuc', p.x, p.y, 1.0, v=0)
    for i in range(10):
        q = c0 + fw * R.uniform(9.0, 14.0) + Vector((lf.x, lf.y, 0)) * R.uniform(-2.6, 2.6)
        plant('grass', q.x, q.y, R.uniform(1.0, 1.6))
    stones(c0, fw, Vector((lf.x, lf.y, 0)))
    for dq, lq, kind in ((19.0, 3.4, 'creo'), (8.5, 1.3, 'grass'), (12.0, -2.4, 'grass')):          # (nothing tall on the right: the trucks come up there)
        q = c0 + fw * dq + Vector((lf.x, lf.y, 0)) * lq
        plant(kind, q.x, q.y, 1.0)
    # the plane is out of frame, up-sun: only its shadow runs right to left across the trucks (local 70-120)
    pl, af = jenny()
    d = SUND[0]
    a_, b_ = Vector([float(v) for v in road_pt(S_KNOLL - 520.0)[:2]]), Vector([float(v) for v in road_pt(S_KNOLL - 180.0)[:2]])
    alt = 110.0

    def ppath(f):
        t = (f - 70.0) / 50.0
        g = a_ + (b_ - a_) * t + Vector((-(b_ - a_).y, (b_ - a_).x)).normalized() * 6.0
        return (g.x + d.x / d.z * alt, g.y + d.y / d.z * alt, alt + gz(g.x, g.y))
    fly(pl, af, ppath)
    hawk()
    if not NOVOL:
        ee.volumetric_start, ee.volumetric_end = 2.0, 5000.0
        vol_box('basin', (-9000, -4000, -5), (2500, 9000, 30), 0.00022, col=(0.92, 0.82, 0.66), aniso=0.6)
    LOG.append(f'cam {tuple(round(v, 1) for v in c0)} az {math.degrees(az0):.0f}; troop mid {tuple(round(v) for v in mid)}; arroyo crossing s {sx:.0f}; knoll s {S_KNOLL:.0f}')


def hawk():
    c = CAMP[N // 2]
    bird('hawk', FR + [N], lambda f: (c.x - 420.0 + 120.0 * math.cos(f / 110.0), c.y + 520.0 + 120.0 * math.sin(f / 110.0), c.z + 95.0), span=1.3, col='#2b2622',
         bank=lambda f: 0.35)


# ------------------------------------------------------------------ s09_02: wheels and hooves, low
def shot_s09_02():
    """0.45 m off the ground beside the road just north of the arroyo crossing, looking up the road at the column
    coming on. A Jeffery Quad passes on the lens's left (never within 1.5 m); a White follows through its dust; three
    troopers leave the road for the south-west on the far verge, crossing right to left in profile."""
    base_world(float(os.environ.get('SUNAZ', '318')), 15.0, 5.6, (1.0, 0.80, 0.56), clouds=False)
    sx = road_marks(S_KNOLL - 900.0, S_KNOLL + 400.0)
    s_cam = sx - 26.0
    x, y, tx, ty = (float(v) for v in road_pt(s_cam))
    east = Vector((ty, -tx))                                 # the road's left-hand side going south = east
    c0 = Vector((x, y, 0)) + Vector((east.x, east.y, 0)) * 3.6
    c0.z = gz(c0.x, c0.y) + 0.45
    look = Vector((-tx, -ty, 0)).normalized()                # up the road (north)

    def camf(f):
        u = ease_io(f / (N - 1))
        p = c0 - look * 1.2 * u
        p.z = gz(p.x, p.y) + 0.45
        tg = p + (look * 0.985 - Vector((east.x, east.y, 0)) * 0.17) * 30.0 + Vector((0, 0, 1.6 + 1.6 * u))
        return p, tg, 32.0, 0.0
    bake_cam(camf)
    camd.dof.use_dof = True
    camd.dof.focus_distance = 9.0
    camd.dof.aperture_fstop = 5.6
    sun.data.shadow_cascade_max_distance = 260.0
    # the Quad's nose is abreast of the lens at local 56; the White runs 50 m behind
    sp = 4.2
    col = column(s_cam + 1.5 - sp * 56 / FPS, n=6, speed=sp, gap=(48.0, 56.0), hero=0, dust=0.8)
    quad = col[0][0]
    qs = col[0][1]
    for wj, back in enumerate((0.6, 3.4)):                    # dust boiling off both axles of the near truck
        dust_trail(f'qdust{wj}', lambda f, back=back: Vector((float(road_pt(qs(f) - back)[0]), float(road_pt(qs(f) - back)[1]), gz(float(road_pt(qs(f) - back)[0]), float(road_pt(qs(f) - back)[1])) + 0.35)), seed=60 + wj, big=1.3, a=1.25)
    seat = VK['info'](quad)['seat']
    for k, (cell, dy, hh) in enumerate((('pa2', 0.0, 1.36), ('pa2', 0.72 if seat[1] < 0 else -0.72, 1.33))):   # driver and mate: riding profile cards
        m, W, Hh = card_mat('ep4_driver1916', cell, False)
        mpp = hh / Hh
        me = bpy.data.meshes.new(f'drv{k}')
        ax = sset('ep4_driver1916')[1]['anchor'][cell] * mpp
        me.from_pydata([(-ax, 0, 0), (W * mpp - ax, 0, 0), (W * mpp - ax, 0, Hh * mpp), (-ax, 0, Hh * mpp)], [], [(0, 1, 2, 3)])
        ul = me.uv_layers.new()
        for j, l in enumerate(me.loops):
            ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
        me.materials.append(m)
        ob = link(bpy.data.objects.new(f'card_drv{k}', me))
        ob.parent, ob.location = quad, (seat[0] - 0.12, seat[1] + dy, seat[2] - 0.62)
    bk = cyl('bucket', (0, 0, 0), 0.15, 0.3, surf('bucket', '#5a5650', blot=0.2, spec=0.3), n=10, r2=0.12)       # the bucket swinging under the tail
    piv = emp('bucket_piv', (-2.9, 0.3, 0.95), quad)
    bk.parent, bk.location = piv, (0, 0, -0.4)
    bake(piv, 'rotation_euler', 1, FR, [0.35 * math.sin(f * 0.42) for f in FR], 'LINEAR')
    dust_slab('slab', s_cam - 420.0, s_cam + 5.0, 0.012, hgt=7.0, wid=22.0, off=8.0)
    # three troopers on the far verge, heading south-west: right to left, 11-16 m off, lit dust behind them
    hd = Vector((-0.80, -0.60))
    st = Vector((x, y)) + Vector((-tx, -ty)) * 15.5 - Vector((east.x, east.y)) * 1.5
    tp = troop(3, st, hd, tag='tp', rank=3.6, file=0.0, guidon=False, tenth=(1,))
    for j in range(3):
        dust_trail(f'hoof{j}', lambda f, pth=tp[j][1]: Vector((pth(f)[0], pth(f)[1], gz(*pth(f)) + 0.2)) - Vector((hd.x, hd.y, 0)) * 1.0, seed=20 + j, hoof=True)
    scatter(380, (x, y), 150.0, seed=8, keep=5.0)
    far_scrub(n=9000, half=2500.0)
    # foreground (soft): a creosote twig and a prickly-pear pad at the right edge
    q = c0 + look * 3.4 + Vector((east.x, east.y, 0)) * 1.75
    plant('grass', q.x, q.y, 1.4, v=1)                        # (a prickly pear here read as a flat green blob at the frame edge)
    # (the creosote that stood 4.4 m out here blurred into flat green triangles at the left edge: removed)
    if not NOVOL:
        ee.volumetric_start, ee.volumetric_end = 0.5, 1500.0
        vol_box('basin', (-3000, -3000, -5), (2500, 3000, 30), 0.0007, col=(0.92, 0.82, 0.66), aniso=0.6)
    area('bounce', (c0.x - east.x * 3, c0.y - east.y * 3, 0.2), (0, 0, 0), 6.0, 500, (1.0, 0.86, 0.66)).rotation_euler = (math.pi, 0, 0)   # the pale ground's fill under the truck
    LOG.append(f'cam {tuple(round(v, 2) for v in c0)}; Quad abreast at local 56, nearest pass {3.6 - 0.95:.1f} m from the lens')


def area(name, loc, rot, size, energy, col):
    L = bpy.data.lights.new(name, 'AREA')
    L.energy, L.color, L.size = energy, col, size
    ob = link(bpy.data.objects.new(name, L))
    ob.location, ob.rotation_euler = loc, rot
    return ob


# ------------------------------------------------------------------ s09_03: the plane over the column
def shot_s09_03():
    """in the air behind and above the plane's left quarter, 180 m up, flying south with it at 30 m/s; the column is a
    long thread of dust on the road below. On the beat the nose drops and it banks 8 deg right toward the Sierra."""
    base_world(float(os.environ.get('SUNAZ', '228')), 14.0, 5.6, (1.0, 0.80, 0.56))      # the lens looks south here: the same low sun, cheated round behind the column
    s0 = S_KNOLL - 150.0
    xr, yr, txr, tyr = (float(v) for v in road_pt(S_KNOLL + 300.0))
    hd0 = math.atan2(txr, tyr)                               # its track: down the road, 40 m west of it, the column ahead and below
    xs_, ys_, t0x, t0y = (float(v) for v in road_pt(s0))
    p0 = Vector((xs_ + t0y * 6.0, ys_ - t0x * 6.0, 52.0))                  # 6 m west of the road, 52 m up
    BEAT = int(H0 + 2.1 * FPS)                               # "eleven months." ends 2.1 s into the body

    def ppath(f):
        t = f / FPS
        k = smooth((f - BEAT) / 40.0)
        hd = hd0 + math.radians(9.0) * k * (f - BEAT) / 60.0 if f > BEAT else hd0
        th = -2.0 * math.sin(math.pi * max(0.0, min(1.0, (f - 50) / 34.0)))          # the thermal: sinks 2 m and recovers
        fwd = Vector((math.sin(hd0), math.cos(hd0), 0)) * 30.0 * t + Vector((-math.cos(hd0), math.sin(hd0), 0)) * (-9.0 * k * k)
        return tuple(p0 + fwd + Vector((0, 0, th - 3.0 * k)))
    pl, af = jenny(glow=0.0)                                  # doped linen in its own shade: tan against the ground, not white
    fly(pl, af, ppath, bank=lambda f: math.radians(8.0) * smooth((f - BEAT) / 30.0), rock=0.8)
    fw0 = Vector((math.sin(hd0), math.cos(hd0), 0))
    lf0 = Vector((-fw0.y, fw0.x, 0))

    def camf(f):
        u = ease_io(f / (N - 1))
        pp = Vector(p0) + fw0 * 30.0 * f / FPS
        p = pp - fw0 * (38.0 + 5.0 * u) + lf0 * 7.0 + Vector((0, 0, 8.0 - 2.0 * u))      # (TOP audit: the lens looked 15 deg off the road; now down it)
        tg = pp + fw0 * 60.0 + lf0 * 12.0 + Vector((0, 0, -7.0 - 2.0 * u))
        return p, tg, 40.0, math.radians(1.2) * math.sin(f / 31.0)
    bake_cam(camf)
    camd.dof.use_dof = False
    sun.data.shadow_cascade_max_distance = 2500.0
    road_marks(S_KNOLL - 1500.0, S_KNOLL + 2400.0)
    col = column(S_KNOLL + 430.0, n=12, speed=4.0, gap=(26.0, 38.0), dust=1.2)
    dust_slab('slab', S_KNOLL + 20.0, S_KNOLL + 430.0, 0.016, hgt=9.0, wid=30.0)
    hd = Vector((0.1, -1.0))
    xh, yh = (float(v) for v in road_pt(S_KNOLL + 500.0)[:2])
    tp = troop(16, (xh - 12.0, yh), hd, tag='tp')
    for j in range(0, 16, 2):
        dust_trail(f'hoof{j}', lambda f, pth=tp[j][1]: Vector((pth(f)[0], pth(f)[1], gz(*pth(f)) + 0.25)), seed=20 + j, hoof=True)
    far_scrub(n=60000, half=7000.0, clear=0.0)
    scatter(1400, (20.0, -620.0), 520.0, seed=12)
    if not NOVOL:
        ee.volumetric_start, ee.volumetric_end = 2.0, 9000.0
        vol_box('basin', (-9000, -9000, -5), (4000, 4000, 40), 0.0005, col=(0.92, 0.82, 0.66), aniso=0.6)
    LOG.append(f'plane start {tuple(round(v) for v in p0)} track down the road; beat (bank) at local {BEAT}')


# ------------------------------------------------------------------ s09_04: the lone biplane
def shot_s09_04():
    """85 mm from a low rise, 1.6 m up, looking north-west across the empty basin: the ruts run away with nobody on
    them, stale dust lies in long thin smears and settles, long yucca shadows; one small biplane crosses left to right."""
    base_world(float(os.environ.get('SUNAZ', '304')), 10.0, 5.2, (1.0, 0.74, 0.50), clouds=False, centre=(62.0, -900.0))
    c0 = Vector((RISE4[0], RISE4[1], gz(*RISE4) + 1.6))
    az0 = math.radians(float(os.environ.get('AZ', '338')))
    vd = Vector((math.sin(az0), math.cos(az0), 0))
    lf = Vector((-vd.y, vd.x, 0))

    def camf(f):
        u = ease_io(f / (N - 1))
        p = c0 + vd * 1.5 * u
        return p, p + (vd + Vector((0, 0, 0.012 + 0.0175 * u))) * 300.0, 85.0, 0.0
    bake_cam(camf)
    camd.dof.use_dof = False
    sun.data.shadow_cascade_max_distance = 900.0
    road_marks(S_KNOLL - 1500.0, S_KNOLL + 1500.0)
    dust_slab('stale', S_KNOLL - 900.0, S_KNOLL + 700.0, 0.013, hgt=7.0, wid=70.0, off=60.0, stale=True, step=230.0)
    scatter(700, tuple(c0.to_2d()), 0, wedge=(math.degrees(az0) - 15, math.degrees(az0) + 15, 14.0, 800.0), seed=14,
            mix=(('creo', 0.45), ('yuc', 0.2), ('grass', 0.2), ('creo', 0.08), ('oco', 0.05), ('pear', 0.02)))   # no mesquite: backlit, its low dome read as a dark blob on the flat
    far_scrub()
    # foreground: a yucca stalk at the right edge, bunch grass along the bottom, moving in the wind
    q = c0 + vd * 19.0 - lf * 2.55
    yq = plant('yuc', q.x, q.y, 1.1, v=2)
    for i in range(16):
        q = c0 + vd * R.uniform(4.2, 6.5) + lf * R.uniform(-2.0, 2.0)
        g = plant('grass', q.x, q.y, R.uniform(1.0, 1.7))
        ph = R.uniform(0, 6.28)
        bake(g, 'rotation_euler', 0, FR, [0.10 * math.sin(f * 0.21 + ph) + 0.05 * math.sin(f * 0.47 + ph) for f in FR], 'LINEAR')
    pl, af = jenny(glow=0.0)
    D = 300.0

    def ppath(f):
        t = f / (N - 1)
        a = az0 + math.radians(-9.5 + 14.5 * t)              # left to right: frame x about 0.10 -> 0.71
        return (c0.x + math.sin(a) * D, c0.y + math.cos(a) * D, c0.z + D * math.tan(math.radians(5.2 - 2.9 * t)) + 0.8 * math.sin(f / 23.0))        # sinking: it ends against the mountains
    fly(pl, af, ppath, rock=1.3)
    hawk()
    if not NOVOL:
        ee.volumetric_start, ee.volumetric_end = 2.0, 5000.0
        vol_box('basin', (-9000, -5000, -5), (2500, 9000, 30), 0.0004, col=(0.95, 0.82, 0.62), aniso=0.6)
    LOG.append(f'cam {tuple(round(v, 1) for v in c0)} az {math.degrees(az0):.0f}; plane {D:.0f} m off, alone; nobody on the ground')


def turntable(kind):
    """one machine against a grey sky (SIL=1: its black silhouette), for the spec's silhouette check"""
    aim_sun(40.0, 200.0, 4.0, (1.0, 0.96, 0.9))
    LIGHT.update(DESERT_L, az=200.0, elev=40.0)
    build_sky()
    if kind == 'jn3':
        r, af = jenny()
        r.location = (0, 0, 3.0)
        dist, tg = 22.0, Vector((0, 0, 3.0))
    else:
        r = VK['army_truck']('tt', make='white' if kind == 'white' else 'jeffery', number='0', driver=True, wear=0.8)
        no_lettering(r)
        dist, tg = 10.5, Vector((0, 0, 1.3))
        mesh_ob('tt_floor', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], surf('tt_floor', '#b9a07a', blot=0.1))
    a = math.radians(float(os.environ.get('TURNAZ', '90')))
    bake_cam(lambda f: (tg + Vector((math.sin(a) * dist, -math.cos(a) * dist, 0.9 if kind != 'jn3' else 2.0)), tg, 60.0, 0.0))


# ================================================================== run
if TURN:
    turntable(TURN)
else:
    globals()['shot_' + CAMN]()
    if CAMN != 's09_03' or True:
        sky_bank(view_az(), late=(CAMN == 's09_04'), low=(1.6 if CAMN == 's09_01' else 0.0))
if os.environ.get('TOP') and not TURN:
    fa = int(os.environ.get('TOPF', N // 2))
    cp = CAMP[fa].copy()
    sc.frame_set(fa)
    fwv = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    cam.animation_data_clear()
    camd.animation_data_clear()
    camd.type = 'ORTHO'
    camd.ortho_scale = float(os.environ.get('TOP'))
    camd.dof.use_dof = False
    S = camd.ortho_scale / 40.0
    ctr = cp + Vector((fwv.x, fwv.y, 0)).normalized() * camd.ortho_scale * 0.3
    cam.location = (ctr.x, ctr.y, 6000.0)
    cam.rotation_euler = (0, 0, 0)
    xk, yk, txk, tyk = (float(v) for v in road_pt(S_KNOLL))
    for nm_, a_, b_, hexc in (('travel', Vector((xk, yk, 0)), Vector((xk + txk * 6 * S, yk + tyk * 6 * S, 0)), '#ff2020'),
                              ('wind', cp + Vector((0, 3 * S, 0)), cp + Vector((0, 3 * S, 0)) + WIND.normalized() * 6 * S, '#2060ff'),
                              ('lens', cp, cp + Vector((fwv.x, fwv.y, 0)).normalized() * 8 * S, '#ffd020'), ('sun', cp, cp + Vector((SUND[0].x, SUND[0].y, 0)).normalized() * 5 * S, '#ff9020')):
        a_, b_ = Vector((a_.x, a_.y, 300)), Vector((b_.x, b_.y, 300))
        ar = cyl('aud_' + nm_, (0, 0, 0), S * 0.5, (b_ - a_).length, emat('aud_' + nm_, hexc, 2.0), n=3, r2=S * 0.05)
        ar.location = (a_ + b_) / 2
        ar.rotation_euler = (b_ - a_).to_track_quat('Z', 'Y').to_euler()
VK['face_camera'](cam)

if GREY:
    g = bpy.data.materials.new('grey_set')
    g.use_nodes = True
    g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.35, 0.35, 0.35, 1)
    g.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or ob.name.startswith('card_') or ob.get('vk_card') or ob.get('soft') or ob.get('keepmat'):
            continue
        for sl in ob.material_slots:
            if sl.material and sl.material.blend_method == 'OPAQUE' and not any(n.type in ('EMISSION', 'VOLUME_PRINCIPLED', 'PRINCIPLED_VOLUME') for n in sl.material.node_tree.nodes):
                sl.material = g
if SIL:
    bl = emat('sil_black', '#000000', 0.0)
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        if ob.get('soft') or ob.name.startswith(('basin', 'slab', 'stale', 'ground', 'range', 'cloud', 'road_', 'far_scrub', 'tt_floor')) or 'propdisc' in ob.name:
            ob.hide_render = True
            continue
        for sl in ob.material_slots:
            sl.material = bl
    sc.world.node_tree.nodes.clear()
    wo = sc.world.node_tree.nodes.new('ShaderNodeOutputWorld')
    wb = sc.world.node_tree.nodes.new('ShaderNodeBackground')
    wb.inputs['Color'].default_value = (1, 1, 1, 1)
    sc.world.node_tree.links.new(wb.outputs[0], wo.inputs['Surface'])
print('SET09', CAMN, 'frames', N, 'objects', len(bpy.data.objects), flush=True)
for l in LOG:
    print('SET09 LOG', l, flush=True)

lv = bpy.app.driver_namespace.get('look_v2')
if lv and os.environ.get('LOOK_V2') and not SIL and not TURN:
    sw = ['cardlight', 'levels', 'rim', 'contact', 'grade', 'key'] + (['fgdark'] if CAMN in ('s09_01', 's09_02') else [])
    try:
        lv['enable'](sw, mood='day')
    except Exception as e:
        print('SET09 look_v2 enable failed', e, flush=True)
if CAMN in ('s09_01', 's09_04') and not TURN and not GREY:
    try:
        shimmer()
    except Exception as e:
        print('SET09 shimmer failed', e, flush=True)

os.makedirs(OUT, exist_ok=True)
base_samples = ee.taa_render_samples


def render_frame(f, path):
    for fn in FRAME_FNS:
        fn(f)
    sc.frame_set(f)
    ee.taa_render_samples = 48 if (MODE == 'move' and f in SWAPS) else base_samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


t0 = time.time()
if TURN:
    render_frame(0, os.path.join(OUT, f'set09_turn_{TURN}{"_sil" if SIL else ""}_{os.environ.get("TURNAZ", "90")}.png'))
elif MODE == 'still':
    fr = os.environ.get('FRAMES')
    fl = [int(x) for x in fr.split(',')] if fr else [H0, N - H0 - 1]
    for f in fl:
        render_frame(f, os.path.join(OUT, f'set09_{CAMN}_f{f:03d}.png'))
else:
    d = os.path.join(OUT, CAMN)
    os.makedirs(d, exist_ok=True)
    step = int(os.environ.get('STEP', '1'))
    f_a, f_b = [int(x) for x in os.environ.get('RANGE', f'0,{N}').split(',')]
    for f in range(f_a, f_b, step):
        p = os.path.join(d, f'{f:04d}.png')
        if os.path.exists(p) and not os.environ.get('FORCE'):
            continue
        render_frame(f, p)
print('SET09 done', CAMN, MODE, round(time.time() - t0), 's', flush=True)
