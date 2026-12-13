# Ep 4 SET 6b: the Great White Fleet leaves Hampton Roads, Dec 16, 1907 (spec: <P>/ep4/scenes/set06b_fleet_BUILDSPEC.md,
# log: ep4/blender/NOTES_set06b.md). Four shots: s6b_01 the bow, s6b_02 the yacht and the hat, s6b_03 the rise,
# s6b_04 the Strait of Magellan (SET 1's terrain in its calm mode).
#
#   blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
#           --python ep4/blender/set06b_fleet.py -- <out_dir> [scale%]            (runner: ep4/tools/set06b.sh)
# Environment: CAM=s6b_01..s6b_04  MODE=still|move  FRAMES=a,b  RANGE=a,b  STEP  SAMPLES (24)  NOMB=1  FORCE=1
#   NOVOL=1 no volumes   GREY=1 grey-set lighting still   SIL=1 black silhouettes on white   TOP=<metres> top-down audit
# Geography (Hampton Roads): +x east, +y north, sea z 0. The column steams EAST along y 0 at 5.1 m/s, 366 m apart, ship 0
# = Connecticut. The kit ships have bow +x, port +y, so yaw 0. Everything on the water is keyed (no per-frame Python)
# except the Magellan sea.
import bpy, bmesh, math, os, sys, random, json, time
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep4_preview', 'set06b'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE', 'still')
CAMN = os.environ.get('CAM', 's6b_01')
NOVOL = bool(os.environ.get('NOVOL'))
GREY = bool(os.environ.get('GREY'))
SIL = bool(os.environ.get('SIL'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
ED = {}
exec(compile(open(os.path.join(HERE, 'set06b_edit.py'), encoding='utf-8').read(), 'set06b_edit.py', 'exec'), ED)
FPS = 24
N = ED['SHOTS'][CAMN]
H0 = ED['H']
FR = list(range(N))
ROADS = CAMN != 's6b_04'
V, SP = 5.1, 366.0
BLUE = 'ep4_sailor1907_blue'

sc = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, N - 1
exec(compile(open(os.path.join(HERE, 'set11_kit.py'), encoding='utf-8').read(), 'set11_kit.py', 'exec'), globals())
random.seed(1907)
R = random.Random(1216)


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


# ================================================================== camera, sun, render base
camd = bpy.data.cameras.new('cam')
cam = link(bpy.data.objects.new('cam', camd))
sc.camera = cam
camd.sensor_width = 36.0
camd.clip_start, camd.clip_end = 0.3, 60000.0
CAMP, SWAPS, LOG, FRAME_FNS = {}, set(), [], []
sun = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')))
sun.data.angle = math.radians(0.5)
sun.data.use_contact_shadow = True
sun.data.contact_shadow_distance = 0.2
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8


def aim_sun(elev, az, energy, col):
    """compass azimuth the light COMES FROM (0 = north = +y, 90 = east = +x)"""
    d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(elev)),
                math.cos(math.radians(az)) * math.cos(math.radians(elev)), math.sin(math.radians(elev))))
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun.data.energy, sun.data.color = energy, col
    return d


def area(name, loc, rot, size, energy, col, sz2=None, parent=None):
    L = bpy.data.lights.new(name, 'AREA')
    L.energy, L.color, L.shape = energy, col, 'RECTANGLE'
    L.size, L.size_y = size, sz2 or size
    ob = link(bpy.data.objects.new(name, L))
    ob.location, ob.rotation_euler, ob.parent = loc, rot, parent
    return ob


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


def bake_cam(fn, parent_M=None):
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
        CAMP[f] = (parent_M(f) @ p) if parent_M else p
    bake_vec(cam, 'location', FR, locs, interp='LINEAR')
    bake_vec(cam, 'rotation_euler', FR, rots, interp='LINEAR')
    bake(camd, 'lens', 0, FR, lens, interp='LINEAR')


def cam_at(f):
    return CAMP[max(0, min(N - 1, int(f)))]


def hip_anchor(name, cell):
    """x (px) of the trouser centroid (rows 55-80 % down the cell): cells whose arms move keep their feet planted"""
    d, st, cells = sset(name)
    img = bpy.data.images.load(os.path.join(d, cell + '.png'), check_existing=True)
    W, Hh = img.size
    px = np.empty(W * Hh * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    a = px.reshape(Hh, W, 4)[:, :, 3]
    col = (a[int(Hh * 0.08):int(Hh * 0.40)] > 0.5).sum(0).astype(float)
    ax = float((col * np.arange(W)).sum() / max(1.0, col.sum()))
    st.setdefault('anchor', {})[cell] = ax
    return ax


def scard(nm, sname, cell, flip, foot, mpp, cam_pt, parent=None, sil=False):
    """one drawing as a quad standing at `foot` (the parent's space), turned toward cam_pt (same space); mpp = metres
    per pixel"""
    m, W, Hh = card_mat(sname, cell, sil)
    w, h = W * mpp, Hh * mpp
    ax = sset(sname)[1].get('anchor', {}).get(cell, W / 2) * mpp
    if flip:
        ax = w - ax
    me = bpy.data.meshes.new(nm)
    me.from_pydata([(-ax, 0, 0), (w - ax, 0, 0), (w - ax, 0, h), (-ax, 0, h)], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new()
    for j, l in enumerate(me.loops):
        ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    me.materials.append(m)
    ob = link(bpy.data.objects.new('card_' + nm, me))
    ob.parent = parent
    to_c = Vector(cam_pt) - Vector(foot)
    ob.location = foot
    ob.rotation_euler = (0, 0, math.atan2(to_c.y, to_c.x) + math.pi / 2)
    ob.scale = (-1 if flip else 1, 1, 1)
    return ob


def mpp_of(sname, height, ref='s000'):
    return height / sset(sname)[2][ref]['h']


def show_between(ob, a, b):
    """render-visible on frames a <= f < b only (1-frame cuts)"""
    for f in sorted({0, max(0, a - 1), a, max(0, b - 1), b, N - 1}):
        ob.hide_render = not (a <= f < b)
        ob.keyframe_insert('hide_render', frame=f)
    for fc in ob.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'


exec(compile(open(os.path.join(HERE, 'set01_strait.py'), encoding='utf-8').read(), 'set01_strait.py', 'exec'), globals())
VK = {'__name__': 'vehicles_kit'}
exec(compile(open(os.path.join(HERE, 'vehicles_kit.py'), encoding='utf-8').read(), 'vehicles_kit.py', 'exec'), VK)

# ---- the landings kit's designed sky, drawn cloud cards and poster sea (SETs 7 / 8 / 10), taken function by function
# without running or editing the kit file. LIGHT is this shot's colour script (set in build_roads / build_magellan).
import ast
LIGHT, LTEX, LIFE, PI, _CLD = {}, os.path.join(HERE, 'assets', 'landing'), True, math.pi, [0]
_t = ast.parse(open(os.path.join(HERE, 'landing_kit.py'), encoding='utf-8').read())
exec(compile(ast.Module(body=[n_ for n_ in _t.body if isinstance(n_, ast.FunctionDef) and n_.name in
                              ('sun_dir', 'out_node', 'build_sky', 'blank_mat', 'cloud_mat', 'cloud', 'linear', 'sea')], type_ignores=[]), 'landing_kit.py', 'exec'), globals())
kit_sea = sea
ROADS_L = dict(sky=[(0.0, '#f4f1e2'), (0.05, '#d6e8ee'), (0.16, '#9ccbe8'), (0.40, '#5aa0d8'), (0.9, '#2f72b8')], glow='#fff3d0', glow_k=0.25, glow_p=6,
               amb=((0.42, 0.50, 0.72), 0.9), haze='#d3e2ea', hk=3500.0, haze_k=0.9, cloud=('#93a9c0', '#e2e0d4', '#fffaea'),
               sea=('#1d4a74', '#2f6c9a', '#5c9cc4', '#f6faf2'), sea_e=0.5, sea_spec=0.25, wave_rot=25, sea_h0=900, sea_h1=9000, sea_hz=0.75)
MAG_L = dict(sky=[(0.0, '#f2d8a8'), (0.03, '#d3d2b8'), (0.10, '#93b4c0'), (0.34, '#5c8faa'), (0.9, '#356a8c')], glow='#ffdca6', glow_k=0.30, glow_p=16,
             amb=((0.36, 0.42, 0.56), 0.95), haze='#c9d2d0', hk=5000.0, haze_k=0.9, cloud=('#5f7080', '#aab0b0', '#f8e4ba'),
             sea=('#173a44', '#27555f', '#4a808a', '#f4ecd0'), sea_e=0.5, sea_spec=0.2, wave_rot=10, sea_h0=2500, sea_h1=14000, sea_hz=0.35)


def view_az(f=None):
    sc.frame_set(N // 2 if f is None else f)
    fw = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    return math.degrees(math.atan2(fw.x, fw.y))


def sky_bank(az, kind='roads'):
    """the drawn clouds, placed round the lens's azimuth: lit cumulus banks standing on the horizon and two higher
    ones (Hampton Roads); long broken bars with a warm break under them (the Strait)"""
    if kind == 'roads':
        cloud('cum1', az - 31, 1.0, 40, alpha=1.0, hz=0.5)
        cloud('cum3', az + 27, 0.8, 44, alpha=1.0, hz=0.5, flip=True)
        cloud('cum4', az - 1, 1.6, 28, alpha=1.0, hz=0.5, squash=1.1)
        cloud('cum2', az - 17, 8.0, 25, hz=0.15)
        cloud('cum0', az + 21, 11.0, 22, hz=0.15, flip=True)
        cloud('str0', az + 3, 19.0, 46, hz=0.0, alpha=0.8)
    else:
        for im, da, el, w, kw in (('bar0', -14, 7.5, 46, dict(squash=0.8)), ('bar1', 17, 10.5, 42, dict(squash=0.8, flip=True)), ('bar2', -2, 15.0, 56, dict(squash=0.8)),
                                  ('cum4', 5, 3.2, 26, dict(hz=0.45, squash=0.9)), ('cum1', -27, 4.0, 30, dict(hz=0.45)), ('bar1', -30, 19.0, 40, dict(squash=0.7))):
            kw.setdefault('hz', 0.0)
            cloud(im, az + da, el, w, dist=24000.0, **kw)


def refl_mat():
    """the white hulls standing in the water: a pale broken reflection, torn into horizontal streaks that shimmer"""
    m = blank_mat('refl')
    nt = m.node_tree
    at = _n(nt, 'ShaderNodeAttribute', attribute_name='Col')
    geo = _n(nt, 'ShaderNodeNewGeometry')
    mp = _n(nt, 'ShaderNodeMapping')
    mp.name = 'refl_map'
    mp.inputs['Scale'].default_value = (0.03, 0.55, 1.0)
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
    no = _n(nt, 'ShaderNodeTexNoise', noise_dimensions='4D')
    no.name = 'refl_noise'
    no.inputs['Scale'].default_value = 1.0
    no.inputs['Detail'].default_value = 3.0
    nt.links.new(mp.outputs[0], no.inputs['Vector'])
    bake(nt, 'nodes["refl_noise"].inputs[1].default_value', 0, [0, N - 1], [0.0, 0.5 * (N - 1) / FPS], 'LINEAR')
    torn = _ramp(nt, no.outputs['Fac'], [(0.40, (0.0,) * 3), (0.52, (1.0,) * 3)])
    e = _n(nt, 'ShaderNodeEmission')
    e.inputs['Color'].default_value = srgb('#eef3ee') + (1,)
    tr = _n(nt, 'ShaderNodeBsdfTransparent')
    mx = _n(nt, 'ShaderNodeMixShader')
    nt.links.new(_m(nt, 'MULTIPLY', torn, at.outputs['Alpha']), mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out_node(nt).inputs['Surface'])
    m.blend_method, m.shadow_method = 'BLEND', 'NONE'
    m.show_transparent_back = True
    return m


REFM = []


def reflect(root, side, depth=24.0, a=0.6):
    """a reflection ribbon lying on the water along the hull's `side` (+1 port / north, -1 starboard), riding with it"""
    if not REFM:
        REFM.append(refl_mat())
    xs = np.linspace(-68.0, 70.0, 28)
    vs, fs, al = [], [], []
    for i, x in enumerate(xs):
        y0 = float(HW(x)) + 0.2
        for j, (d, aa) in enumerate(((0.0, a), (depth * 0.45, a * 0.6), (depth, 0.0))):
            vs.append((x, side * (y0 + d), 0.0))
            al.append(aa * min(1.0, (i + 0.5) / 3.0, (len(xs) - i - 0.5) / 3.0))
        if i:
            for j in (0, 1):
                fs.append((3 * i - 3 + j, 3 * i + j, 3 * i + j + 1, 3 * i - 3 + j + 1))
    ob = mesh_ob('refl_' + root.name, vs, fs, REFM[0])
    ca = ob.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    aa = np.array(al)
    ca.data.foreach_set('color', np.stack([np.ones_like(aa)] * 3 + [aa], 1).astype(np.float32).ravel())
    ob.parent, ob.location.z, ob['keepmat'] = root, 0.05, 1
    return ob


SIGM = {}


def bunting(root, n_hoists=2, big=1.0):
    """signal hoists (plain colour blocks, no devices) from the fore yard down to the bridge wings, and the kit's
    ensign and jack made larger"""
    if not SIGM:
        for k_, h_ in (('r', '#c8372f'), ('y', '#e8c33a'), ('b', '#27508f'), ('w', '#f2efe6')):
            SIGM[k_] = surf('sig_' + k_, h_, blot=0.0, facet=0.0)
    mt = Vector(VK['info'](root)['mast_tops'][0])
    seq = 'rywbyrbwyrbw'
    for h in range(n_hoists):
        sd = 1 if h % 2 == 0 else -1
        a_, b_ = Vector((mt.x, sd * 3.4, mt.z - 6.5)), Vector((mt.x + 4.5, sd * 7.5, DECK + 7.5))
        ln = cyl(f'{root.name}_hal{h}', (0, 0, 0), 0.02, (b_ - a_).length, SIGM['w'], n=4)
        ln.parent, ln.location, ln.rotation_euler = root, tuple((a_ + b_) / 2), (b_ - a_).to_track_quat('Z', 'Y').to_euler()
        nfl = 7
        for i in range(nfl):
            p_ = a_ + (b_ - a_) * ((i + 0.6) / (nfl + 0.6))
            w_, h_ = 1.7 * big, 1.25 * big
            fl = flagq(f'{root.name}_sig{h}_{i}', root, tuple(p_), w_, h_, SIGM[seq[(i + 3 * h) % len(seq)]], wave=0.12)
            if i % 3 == 1:                                       # a swallow-tail / pennant among the squares
                fl.scale = (1.5, 1.0, 0.7)
    for o in root.children_recursive:
        if '_flag_' in o.name:
            o.scale = tuple(v * 1.5 for v in o.scale)
DECK = 6.5
_HWX = np.arange(-70.0, 71.0, 10.0)
_HWV = np.array([4.3, 8.9, 10.4, 11.1, 11.1, 11.1, 11.1, 11.1, 11.1, 11.1, 10.8, 9.6, 7.5, 4.9, 0.9])


def HW(x):
    """half beam of the Connecticut hull at deck level (read off the kit mesh)"""
    return np.interp(x, _HWX, _HWV)


# ================================================================== Hampton Roads: sky, sea, haze, shore
SKY_HORIZON = '#e9e2cf'


def fleet_sky(amb=(0.42, 0.46, 0.70), amb_s=0.9, strength=1.0):
    """a clear winter sky: pale cobalt banding down to cream, long flat cream stratus bars low on the horizon and one
    high mare's-tail. Lighting comes from a flat ambient colour (camera rays see the designed sky)."""
    w = bpy.data.worlds.new('w06b')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = _n(nt, 'ShaderNodeOutputWorld')
    mixw = _n(nt, 'ShaderNodeMixShader')
    lp = _n(nt, 'ShaderNodeLightPath')
    ambn = _n(nt, 'ShaderNodeBackground')
    ambn.inputs['Color'].default_value = tuple(amb) + (1,)
    ambn.inputs['Strength'].default_value = amb_s
    skyn = _n(nt, 'ShaderNodeBackground')
    skyn.inputs['Strength'].default_value = strength * 1.3
    nt.links.new(lp.outputs['Is Camera Ray'], mixw.inputs['Fac'])
    nt.links.new(ambn.outputs[0], mixw.inputs[1])
    nt.links.new(skyn.outputs[0], mixw.inputs[2])
    nt.links.new(mixw.outputs[0], out.inputs['Surface'])
    tc = _n(nt, 'ShaderNodeTexCoord')
    d = _v(nt, 'NORMALIZE', tc.outputs['Generated']).outputs[0]
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(d, sep.inputs[0])
    z = sep.outputs['Z']
    col = _ramp(nt, z, [(0.0, srgb(SKY_HORIZON)), (0.05, srgb('#dfe3da')), (0.14, srgb('#c4dcee')), (0.34, srgb('#93c2ee')), (0.8, srgb('#5a96e0'))])
    az = _m(nt, 'ARCTAN2', sep.outputs['X'], sep.outputs['Y'])          # 0 north, the seam due south
    uv = _n(nt, 'ShaderNodeCombineXYZ')
    nt.links.new(_m(nt, 'MULTIPLY', az, 1.25), uv.inputs['X'])
    nt.links.new(_m(nt, 'MULTIPLY', z, 34.0), uv.inputs['Y'])
    no = _n(nt, 'ShaderNodeTexNoise')
    no.inputs['Scale'].default_value = 1.0
    no.inputs['Detail'].default_value = 2.5
    no.inputs['Roughness'].default_value = 0.45
    nt.links.new(uv.outputs[0], no.inputs['Vector'])
    bars = _ramp(nt, no.outputs['Fac'], [(0.55, (0.0,) * 3), (0.60, (1.0,) * 3)])
    band = _ramp(nt, z, [(0.018, (0.0,) * 3), (0.04, (1.0,) * 3), (0.10, (1.0,) * 3), (0.16, (0.0,) * 3)])
    bars = _mix(nt, bars, band, 1.0, 'MULTIPLY')
    under = _ramp(nt, no.outputs['Fac'], [(0.60, srgb('#e3dccb')), (0.70, srgb('#fbf5e6'))])
    col = _mix(nt, col, under, bars, 'MIX')
    uv2 = _n(nt, 'ShaderNodeCombineXYZ')                                 # the mare's-tail: thin streaks, high
    nt.links.new(_m(nt, 'MULTIPLY_ADD', az, 0.9, _m(nt, 'MULTIPLY', z, 2.2)), uv2.inputs['X'])
    nt.links.new(_m(nt, 'MULTIPLY', z, 9.0), uv2.inputs['Y'])
    n2 = _n(nt, 'ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value = 2.2
    n2.inputs['Detail'].default_value = 4.0
    nt.links.new(uv2.outputs[0], n2.inputs['Vector'])
    tail = _ramp(nt, n2.outputs['Fac'], [(0.56, (0.0,) * 3), (0.72, (0.5,) * 3)])
    tail = _mix(nt, tail, _ramp(nt, z, [(0.22, (0.0,) * 3), (0.34, (1.0,) * 3), (0.55, (1.0,) * 3), (0.75, (0.0,) * 3)]), 1.0, 'MULTIPLY')
    col = _mix(nt, col, srgb('#f3f1ea'), tail, 'MIX')
    below = _ramp(nt, z, [(-0.02, (0.0,) * 3), (0.0, (1.0,) * 3)])
    col = _mix(nt, srgb('#7d98a8'), col, below, 'MIX')
    nt.links.new(col, skyn.inputs['Color'])
    return w


def roads_sea(wind=(3.0, 1.4), glitter=1.0):
    """the roadstead: one flat sheet; the chop is in the shader (two moving noise scales as colour and bump: the bump
    breaks the sun's reflection into a glitter path), darker toward the lens, melting into the horizon colour"""
    m = bpy.data.materials.new('roads_sea')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    out = [n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL'][0]
    geo = _n(nt, 'ShaderNodeNewGeometry')
    cd = _n(nt, 'ShaderNodeCameraData')
    dist = cd.outputs['View Distance']

    def wn(name, sx, sy, k, detail=3.0):
        mp = _n(nt, 'ShaderNodeMapping')
        mp.name = name
        nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
        mp.inputs['Scale'].default_value = (sx, sy, 0.0)
        for i in (0, 1):
            bake(nt, f'nodes["{name}"].inputs[1].default_value', i, [0, N - 1], [0.0, -wind[i] * k * (N - 1) / FPS * (sx, sy)[i]], 'LINEAR')
        no = _n(nt, 'ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = 1.0
        no.inputs['Detail'].default_value = detail
        nt.links.new(mp.outputs[0], no.inputs['Vector'])
        return no.outputs['Fac']
    n1, n2, n3 = wn('sea_a', 0.006, 0.016, 1.0), wn('sea_b', 0.07, 0.16, 1.4), wn('sea_c', 0.42, 0.8, 1.9, 2.0)
    pat = _m(nt, 'MULTIPLY_ADD', n1, 0.55, _m(nt, 'MULTIPLY', n2, 0.45))
    col = _ramp(nt, pat, [(0.30, srgb('#27465d')), (0.50, srgb('#3a6480')), (0.72, srgb('#5d8aa2'))])
    nearf = _ramp(nt, _m(nt, 'MULTIPLY', dist, 1.0 / 700.0), [(0.0, (0.62,) * 3), (1.0, (1.0,) * 3)])
    col = _mix(nt, col, nearf, 1.0, 'MULTIPLY')
    nt.links.new(col, b.inputs['Base Color'])
    hgt = _m(nt, 'MULTIPLY_ADD', n2, 0.55, _m(nt, 'MULTIPLY', n3, 0.45))
    bump = _n(nt, 'ShaderNodeBump')
    bump.inputs['Distance'].default_value = 0.6
    nt.links.new(hgt, bump.inputs['Height'])
    st = _ramp(nt, _m(nt, 'MULTIPLY', dist, 1.0 / 2600.0), [(0.0, (0.55 * glitter,) * 3), (1.0, (0.10 * glitter,) * 3)])
    nt.links.new(st, bump.inputs['Strength'])
    nt.links.new(bump.outputs[0], b.inputs['Normal'])
    nt.links.new(_ramp(nt, _m(nt, 'MULTIPLY', dist, 1.0 / 3000.0), [(0.0, (0.20,) * 3), (1.0, (0.42,) * 3)]), b.inputs['Roughness'])
    for k_ in ('Specular IOR Level', 'Specular'):
        if k_ in b.inputs:
            b.inputs[k_].default_value = 0.5
    em = _n(nt, 'ShaderNodeEmission')
    em.inputs['Color'].default_value = srgb(SKY_HORIZON) + (1,)
    em.inputs['Strength'].default_value = 0.92
    mx = _n(nt, 'ShaderNodeMixShader')
    nt.links.new(_ramp(nt, _m(nt, 'MULTIPLY', dist, 1.0 / 14000.0), [(0.12, (0.0,) * 3), (1.0, (1.0,) * 3)]), mx.inputs['Fac'])
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    S = 45000.0
    ob = mesh_ob('roads_sea', [(-S, -S, 0), (S, -S, 0), (S, S, 0), (-S, S, 0)], [(0, 1, 2, 3)], m)
    ob['keepmat'] = 1
    return ob


def ribbon(vs, fs, al, pts, zc=None):
    """a 3-row strip along pts = [(x, y, half width, alpha)]: alpha at the centre row, 0 at both edges"""
    b0 = len(vs)
    for i, (x, y, hw, a) in enumerate(pts):
        j = min(i + 1, len(pts) - 1)
        k = max(i - 1, 0)
        t = Vector((pts[j][0] - pts[k][0], pts[j][1] - pts[k][1])).normalized()
        nx, ny = -t.y, t.x
        vs += [(x + nx * hw, y + ny * hw, 0.0), (x, y, zc[i] if zc else 0.0), (x - nx * hw, y - ny * hw, 0.0)]
        al += [0.0, a, 0.0]
        if i:
            for r in (0, 1):
                fs.append((b0 + 3 * (i - 1) + r, b0 + 3 * (i - 1) + r + 1, b0 + 3 * i + r + 1, b0 + 3 * i + r))


def wake_mat():
    m = bpy.data.materials.new('wake')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb('#eef2ee') + (1,)
    b.inputs['Roughness'].default_value = 0.9
    em = [k for k in ('Emission Color', 'Emission') if k in b.inputs][0]
    b.inputs[em].default_value = srgb('#dfe6e4') + (1,)
    if 'Emission Strength' in b.inputs:
        b.inputs['Emission Strength'].default_value = 0.35
    at = _n(nt, 'ShaderNodeAttribute', attribute_name='Col')
    geo = _n(nt, 'ShaderNodeNewGeometry')
    mp = _n(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.035, 0.11, 0.0)
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])        # fixed in the water: it streams aft past the hull
    no = _n(nt, 'ShaderNodeTexNoise')
    no.inputs['Scale'].default_value = 1.0
    no.inputs['Detail'].default_value = 4.0
    nt.links.new(mp.outputs[0], no.inputs['Vector'])
    torn = _ramp(nt, no.outputs['Fac'], [(0.34, (0.12,) * 3), (0.56, (1.0,) * 3)])
    nt.links.new(_m(nt, 'MULTIPLY', torn, at.outputs['Alpha']), b.inputs['Alpha'])
    m.blend_method = 'BLEND'
    m.shadow_method = 'NONE'
    m.show_transparent_back = False
    return m


def wake_mesh(name, L=139.1, small=False):
    """bow-wave crest (0.9 m), a foam skirt, the V arms and the churned strip astern (all lying on the water)"""
    vs, fs, al = [], [], []
    h = L / 2
    k = L / 139.1
    lk = max(0.14, k)                                                        # a small craft's wake is short as well as narrow
    ribbon(vs, fs, al, [(-h + 6 - s_, 0.0, (9.0 + 0.03 * s_) * k, 0.9 * (1 - s_ / (760.0 * lk)) ** 1.5) for s_ in np.linspace(0, 760 * lk, 26)])
    for s in (1, -1):
        ribbon(vs, fs, al, [(h - 3 - s_, s * (1.5 * k + 0.30 * s_), (1.6 + 0.022 * s_) * max(0.4, k), 0.8 * (1 - s_ / (520.0 * lk)) ** 1.2) for s_ in np.linspace(0, 520 * lk, 22)])
        if not small:
            xs = np.linspace(h - 2, -h + 4, 24)
            ribbon(vs, fs, al, [(x, s * (float(HW(x / k)) * k + 0.9), 1.5, 0.75) for x in xs])
            xs = np.linspace(h + 0.6, h - 26, 9)
            ribbon(vs, fs, al, [(x, s * (float(HW(x / k)) * k + 1.1), 1.7, 0.95) for x in xs], zc=[0.95 * (1 - i / 8.0) ** 0.7 for i in range(9)])
    ob = mesh_ob(name, vs, fs, WAKEM[0])
    ca = ob.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    a = np.array(al)
    ca.data.foreach_set('color', np.stack([np.ones_like(a)] * 3 + [a], 1).astype(np.float32).ravel())
    ob.location.z = 0.07
    ob['keepmat'] = 1
    return ob


WAKEM = []


def haze(lo, hi, dens, col=(0.80, 0.86, 0.95), aniso=0.35, vend=9000.0):
    if NOVOL:
        return
    ee.volumetric_start, ee.volumetric_end = 2.0, vend
    vol_box('haze', lo, hi, dens, col=col, aniso=aniso)


def skyline(name, pts, h0, h1, m, seed=1, step=14.0, depth=30.0):
    """a jagged ribbon wall along a polyline: a bare winter tree line (or roofs) seen far off"""
    rr = random.Random(seed)
    vs, fs = [], []
    for (a, b_) in zip(pts[:-1], pts[1:]):
        a, b_ = Vector(a), Vector(b_)
        n = max(2, int((b_ - a).length / step))
        b0 = len(vs)
        for i in range(n + 1):
            p = a.lerp(b_, i / n)
            hh = rr.uniform(h0, h1) * (0.6 + 0.4 * abs(math.sin(i * 0.37 + seed)))
            vs += [(p.x, p.y, 0.5), (p.x + rr.uniform(-3, 3), p.y + rr.uniform(0, depth), hh)]
            if i:
                fs.append((b0 + 2 * i - 2, b0 + 2 * i, b0 + 2 * i + 1, b0 + 2 * i - 1))
    return mesh_ob(name, vs, fs, m)


def shore(shx=0.0):
    """hand-placed low land: the north shore with Old Point Comfort (Fort Monroe's walls and water battery, the
    Chamberlin Hotel, the wharf and its crowd, the lighthouse, bare trees), Willoughby Spit to the south, the far
    shore to the west. No snow: tan marsh grass and grey-brown bare woods."""
    M = dict(land=surf('sh_land', '#b39d74', blot=0.2, facet=0.0), sand=surf('sh_sand', '#d8c9a2', blot=0.1, facet=0.0),
             tree=surf('sh_tree', '#6b5f55', blot=0.25, facet=0.1), tree2=surf('sh_tree2', '#837668', blot=0.2, facet=0.1),
             stone=surf('sh_stone', '#9a968b', blot=0.2, joints={'axis': 'z', 'every': 1.2}), hotel=surf('sh_hotel', '#e2d6bd', blot=0.1, streak=0.1),
             roof=surf('sh_roof', '#6d6a72', blot=0.15), dark=surf('sh_dark', '#3b3a3d', blot=0.1), white=surf('sh_white', '#ece8dc', blot=0.05),
             wood=surf('sh_wood', '#6e5a44', blot=0.2))
    cx = shx
    coast = [(-15000, 2500), (-9000, 2250), (-5200, 2050), (-3400, 1950), (-2600, 1880), (-1700, 1830), (-900, 1860), (-300, 2000), (200, 2300),
             (500, 2900), (700, 4200), (900, 9000)]
    vs = [(x + cx, y, 0.0) for x, y in coast] + [(x + cx, y + 60, 1.6) for x, y in coast] + [(x + cx, 9500.0, 3.0) for x, y in coast]
    n = len(coast)
    fs = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(2) for i in range(n - 1)]
    mesh_ob('sh_north', vs, fs, M['land'])
    mesh_ob('sh_beach', [(x + cx, y - 25, 0.15) for x, y in coast] + [(x + cx, y + 30, 1.0) for x, y in coast],
            [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], M['sand'])
    skyline('sh_trees_a', [(x + cx, y + 260) for x, y in coast[:8]], 9, 17, M['tree'], seed=3)
    skyline('sh_trees_b', [(x + cx, y + 700) for x, y in coast[:9]], 14, 24, M['tree2'], seed=5, step=22)
    skyline('sh_trees_c', [(cx - 2500, 2100), (cx - 2100, 2080)], 8, 14, M['tree'], seed=7)
    # Fort Monroe: low stone walls behind the beach, the water battery in front, a flagstaff
    for k, (x0, x1, y, hh) in enumerate(((-1650, -700, 2010, 7.0), (-1500, -900, 1930, 4.5), (-700, -380, 2060, 7.0))):
        box(f'sh_fort{k}', (cx + (x0 + x1) / 2, y, hh / 2), (x1 - x0, 14, hh), M['stone'])
        for i in range(int((x1 - x0) / 40)):
            box(f'sh_emb{k}_{i}', (cx + x0 + 20 + i * 40, y - 7.2, hh * 0.62), (9, 0.6, 1.6), M['dark'])
    cyl('sh_staff', (cx - 1100, 2015, 7), 0.25, 26, M['white'], n=6)
    box('sh_fortflag', (cx - 1094.5, 2015, 30.5), (10, 0.2, 5.5), surf('sh_flag', '#b84a44', blot=0.0, facet=0.0))
    # the Chamberlin Hotel: a big pale block with a mansard and four towers, window bands
    hx, hy = cx - 2050, 1975
    box('sh_hotel', (hx, hy, 14), (150, 44, 28), M['hotel'])
    box('sh_mansard', (hx, hy, 31.5), (144, 38, 7), M['roof'])
    box('sh_wing', (hx - 60, hy + 40, 11), (36, 60, 22), M['hotel'])
    for k, tx in enumerate((-75, -25, 25, 75)):
        box(f'sh_tower{k}', (hx + tx, hy - 22, 19), (13, 9, 38), M['hotel'])
        cyl(f'sh_cap{k}', (hx + tx, hy - 22, 38), 9.0, 11, M['roof'], n=4, r2=0.3).rotation_euler.z = math.pi / 4
    for r_ in range(5):
        box(f'sh_win{r_}', (hx, hy - 22.2, 4.5 + r_ * 5.0), (146, 0.5, 1.9), M['dark'])
    box('sh_verandah', (hx, hy - 27, 3.2), (150, 9, 0.6), M['white'])
    for i in range(22):
        box(f'sh_vpost{i}', (hx - 73.5 + i * 7, hy - 31, 1.6), (0.7, 0.7, 3.2), M['white'])
    # the lighthouse and the wharf with its crowd
    cyl('sh_light', (cx - 1790, 1905, 1), 3.2, 15, M['white'], n=8, r2=2.3)
    cyl('sh_lantern', (cx - 1790, 1905, 16), 1.9, 3.2, M['dark'], n=8)
    box('sh_wharf', (cx - 2350, 1800, 1.6), (26, 190, 0.8), M['wood'])
    box('sh_shed', (cx - 2350, 1870, 5.0), (22, 46, 6.0), M['roof'])
    for i in range(12):
        box(f'sh_pile{i}', (cx - 2362 + 24 * (i % 2), 1712 + (i // 2) * 30, 0.4), (1.0, 1.0, 2.6), M['dark'])
    cm = [surf(f'sh_crowd{k}', hx_, blot=0.0, facet=0.0) for k, hx_ in enumerate(('#2c2c33', '#3b2f2a', '#5a2d2d', '#2d3a55', '#d9d2c2', '#6e5d3d', '#8b2f3a'))]
    for i in range(150):
        on_wharf = i < 70
        x = cx + (-2350 + R.uniform(-11, 11) if on_wharf else R.uniform(-2300, -900))
        y = R.uniform(1712, 1840) if on_wharf else float(np.interp(x - cx, [c[0] for c in coast], [c[1] for c in coast])) + R.uniform(-8, 22)
        box(f'sh_p{i}', (x, y, (2.0 if on_wharf else 0.9) + 0.85), (0.5, 0.5, R.uniform(1.5, 1.8)), cm[i % 5 if i % 9 else 5 + i % 2])
    # Willoughby Spit (south) and the far western shore: tan lines in haze
    mesh_ob('sh_spit', [(-16000, -4500, 0), (9000, -4350, 0), (9000, -9000, 2.5), (-16000, -9000, 2.5)], [(0, 1, 2, 3)], M['land'])
    skyline('sh_spit_t', [(-14000, -4700), (-6000, -4640), (1500, -4560), (6000, -4520)], 5, 12, M['tree2'], seed=11, step=60)
    mesh_ob('sh_west', [(-15500, -4500, 0), (-15500, 2500, 0), (-20000, 2500, 3), (-20000, -4500, 3)], [(0, 1, 2, 3)], M['land'])
    skyline('sh_west_t', [(-15600, -4400), (-15650, -1500), (-15600, 2400)], 10, 22, M['tree'], seed=13, step=70, depth=-60)


# ================================================================== ships, smoke, salutes
SHIPS = {}                                  # k -> (root, scale)
X0 = [0.0]                                  # ship 0's root x at frame 0


def ship_x(k, f):
    return X0[0] + V * f / FPS - k * SP


def fleet(ks, flagship_detail=True):
    """build ships ks (0 = Connecticut ... 15). 0-2 full detail, 3-11 without small fittings, 12-15 the two-funnel
    variant at 0.82 (Alabama / Illinois / Kearsarge / Kentucky). One model of each kind, the rest are instances."""
    WAKEM.append(wake_mat())
    base, wk = {}, {}
    for k in ks:
        kind = 'a' if k < 3 else 'b' if k < 12 else 'c'
        nm = f'bb{k:02d}'
        if kind not in base:
            r = VK['connecticut'](nm, smoke=0, wear=0.25, detail=1 if kind == 'a' else 0, funnels=2 if kind == 'c' else 3,
                                  train=(0.0, 0.0), wind=(-0.82, 0.57))
            base[kind] = r
            wk[kind] = wake_mesh('wake_' + kind)
            w = wk[kind]
        else:
            r = VK['instance'](base[kind], nm)
            r.animation_data_clear()
            w = link(bpy.data.objects.new(f'wake{k}', wk[kind].data))
            w.location.z = 0.07
            w['keepmat'] = 1
        s = 0.82 if kind == 'c' else 1.0 + 0.015 * math.sin(k * 2.3)
        r.scale = (s, s, s)
        w.parent = r
        bake_vec(r, 'location', [0, N - 1], [(ship_x(k, 0), 0, 0), (ship_x(k, N - 1), 0, 0)], interp='LINEAR')
        SHIPS[k] = (r, s)
    return base


def smoke_streams(ks, near=()):
    """coal smoke as soft cards: three streams on the near ships, one wide stream on the rest; it lies off to the
    north-east and thins (the light westerly: the smoke is left astern and drifts north)"""
    sm = softmat('s_coal', '#5d554f', 0.55, emit=0.10, edge=(0.20, 0.62))
    sm2 = softmat('s_coal_far', '#8d8279', 0.5, emit=0.30, edge=(0.16, 0.64))            # the far trails catch the low sun
    drift = Vector((2.4, 1.7, 0.0))
    for k in ks:
        r, s = SHIPS[k]
        tops = VK['info'](r)['funnel_tops']
        if k in near:
            for j, tp in enumerate(tops):
                tp = Vector(tp) * s + Vector((0, 0, 0.8))
                card_stream(f'smoke{k}_{j}', sm, 11, FR, lambda f, tp=tp, k=k: Vector((ship_x(k, f), 0, 0)) + tp, drift, 11.0, 1.6 * s, 13.0, a0=0.62,
                            stretch=1.5, rise=3.4, seed=7 + 3 * k + j, jitter=0.5, fadein=30.0)
        else:
            tp = Vector(tops[len(tops) // 2]) * s + Vector((0, 0, 1.0))
            card_stream(f'smoke{k}', sm2, 9, FR, lambda f, tp=tp, k=k: Vector((ship_x(k, f), 0, 0)) + tp, drift, 16.0, 4.5 * s, 26.0, a0=0.55 + 0.1 * math.sin(k),
                        stretch=1.9, rise=5.0, seed=31 + k, jitter=0.5, fadein=30.0)
    for o in bpy.data.objects:
        if o.name.startswith('smoke'):
            o['soft'] = 1


def salute(tag, f0, org, out, seed=1, scale=1.0, drift=(2.4, 1.7, 0.0)):
    """one saluting gun: a 2-frame flash, then a brilliant white cloud that rolls out, hangs where it was fired and
    thins over ~4.5 s while the ship steams on. org: world point at f0; out: the gun's direction (world)"""
    if f0 >= N:
        return
    rr = random.Random(seed)
    fm = softmat('s_flash', '#fff2cf', 0.95, emit=9.0, edge=(0.12, 0.5))
    cm = softmat('s_gun', '#f4f3ee', 0.78, emit=0.55, edge=(0.20, 0.62))
    org, out = Vector(org), Vector(out).normalized()
    fl = softcard(f'{tag}_flash', fm)
    fl['soft'] = 1
    fl.location = org + out * 2.5 * scale
    bake_vec(fl, 'scale', FR, [((4.0, 3.0, 3.0) if f == f0 else (6.0, 4.5, 4.5) if f == f0 + 1 else (0.001,) * 3) for f in FR])
    life = 4.6 * FPS
    for j in range(16):
        ob = softcard(f'{tag}_c{j}', cm)
        ob['soft'] = 1
        jv = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.2, 0.8)))
        fb = f0 + j * 0.6
        sp = rr.uniform(0.55, 1.0)
        locs, scl, cols = [], [], []
        for f in FR:
            a = (f - fb) / life
            t = max(0.0, f - fb) / FPS
            p = org + out * scale * (3.0 + 24.0 * sp * (1 - math.exp(-t * 1.5))) + jv * scale * (1.0 + 1.6 * t) + Vector(drift) * t + Vector((0, 0, 1.3 * t ** 0.7))
            rad = scale * (2.6 + 11.0 * max(0.0, a) ** 0.55)
            locs.append(tuple(p))
            scl.append((rad * 1.25, rad, rad))
            cols.append((1, 1, 1, 0.0 if a < 0 or a > 1 else min(1.0, a * 30) * (1 - a) ** 1.5))
        bake_vec(ob, 'location', FR, locs, interp='LINEAR')
        bake_vec(ob, 'scale', FR, scl, interp='LINEAR')
        bake_vec(ob, 'color', FR, cols, n=4, interp='LINEAR')


def ship_salute(k, f0, side, seed=1, x=14.0):
    r, s = SHIPS[k]
    salute(f'sal{k}_{f0}', f0, (ship_x(k, f0) + x * s, side * 10.2 * s, (DECK + 4.6) * s), (0.25, side, 0.12), seed=seed, scale=s)


def man_rail(k, xs, side, fmid, tag, zdeck=DECK, inset=0.55, name=BLUE):
    """sailors at attention along a ship's rail (riding cards: parented to the ship). Each takes the cell his true
    bearing to the lens wants; heights 1.64-1.78 m"""
    r, s = SHIPS[k]
    rx = ship_x(k, fmid)
    cw = CAMP[fmid]
    cl = Vector(((cw.x - rx) / s, cw.y / s, cw.z / s))
    rr = random.Random(100 + k)
    n = 0
    for i, x in enumerate(xs):
        y = side * (float(HW(x)) - inset)
        cell, flip, a = pick(name, 180.0 if side < 0 else 0.0, (rx + x * s, y * s, 0), cw)
        scard(f'{tag}{k}_{i}', name, cell, flip, (x, y, zdeck), mpp_of(name, rr.uniform(1.64, 1.78)), cl, parent=r)
        n += 1
    return n


def hull_loft(name, L, B, F, m, sheer=1.0, clipper=0.0, counter=0.0, draft=2.5, n=20, tumble=0.0):
    """a small hull: bow +x, waterline z 0, sheer line F (+ sheer at the ends), clipper = stem overhang (m),
    counter = stern overhang. Returns (object, half-beam fn, deck-z fn)"""
    def hb(x):
        u = abs(x) / (L / 2)
        e = 2.2 if x > 0 else 3.4
        return B / 2 * max(0.0, 1 - u ** e) ** 0.62

    def zs(x):
        u = x / (L / 2)
        return F + sheer * (u * u if u > 0 else 0.45 * u * u)
    vs, fs = [], []
    xs = np.linspace(-L / 2, L / 2, n)
    for x in xs:
        u = x / (L / 2)
        ov = clipper * max(0.0, u) ** 3 - counter * max(0.0, -u) ** 3          # the top of the hull runs out past the waterline
        w = hb(x)
        for s in (1, -1):
            vs += [(x - 0.5 * abs(ov) * (1 if u > 0 else -1) * 0, 0.0, -draft), (x, s * w * 0.72, -draft * 0.35), (x + ov * 0.35, s * w, 0.6),
                   (x + ov, s * w * (1 - tumble), zs(x))]
    for i in range(n - 1):
        for s in (0, 1):
            for r_ in range(3):
                a, b_ = i * 8 + s * 4 + r_, (i + 1) * 8 + s * 4 + r_
                fs.append((a, b_, b_ + 1, a + 1) if s == 0 else (a, a + 1, b_ + 1, b_))
    for i in (0, n - 1):                                                       # close the ends
        fs.append((i * 8 + 3, i * 8 + 2, i * 8 + 6, i * 8 + 7))
        fs.append((i * 8 + 2, i * 8 + 1, i * 8 + 5, i * 8 + 6))
    ob = mesh_ob(name, vs, fs, m)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()
    dk = mesh_ob(name + '_deck', [(x + (clipper * max(0.0, x / (L / 2)) ** 3 - counter * max(0.0, -x / (L / 2)) ** 3), s * hb(x) * (1 - tumble) * 0.985, zs(x) - 0.02)
                                  for x in xs for s in (1, -1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)])
    dk.parent = ob
    return ob, hb, zs


def flagq(name, parent, p, w, h, m, wave=0.25, yaw=0.0):
    """a flag as a waving grid, its hoist at p, flying toward local -x (turned by yaw)"""
    nx = 8
    vs = [(-w * i / nx, 0, -h * j / 3) for i in range(nx + 1) for j in range(4)]
    fs = [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1) for i in range(nx) for j in range(3)]
    ob = mesh_ob(name, vs, fs, m)
    ob.parent, ob.location, ob.rotation_euler = parent, p, (0, 0, yaw)
    md = ob.modifiers.new('wave', 'WAVE')
    md.use_x, md.use_y, md.height, md.width, md.narrowness, md.speed = True, False, wave, w * 0.6, 2.5 / w, 0.35
    md.start_position_x = 0.0
    md.falloff_radius = 0.0
    return ob


def mayflower(loc, close=False):
    """the presidential yacht Mayflower (1896): 83 m, clipper bow and bowsprit, counter stern, white hull with a gold
    cove line, one tall raked buff funnel, two raked pole masts, a long teak deckhouse, boats on davits, awning frames.
    close=True adds the quarterdeck fittings for s6b_02 (planking, rail, skylight, chair, coiled lines, locker)."""
    M = dict(hull=surf('mf_hull', '#f1eee4', blot=0.06, streak=0.08, facet=0.0, spec=0.2), gold=surf('mf_gold', '#c9a23f', blot=0.05, spec=0.5, rough=0.35),
             deck=surf('mf_deck', '#b79a6d', blot=0.12, plank={'w': 0.13, 'l': 6.0, 'axis': 'x'}, facet=0.0),
             teak=surf('mf_teak', '#7a4a26', blot=0.15, grain='x', spec=0.35, rough=0.4), buff=surf('mf_buff', '#d9b271', blot=0.08, streak=0.1),
             dark=surf('mf_dark', '#26262a', blot=0.05), brass=surf('mf_brass', '#c8a044', blot=0.04, spec=0.7, rough=0.25),
             white=surf('mf_white', '#eeeae0', blot=0.05), canvas=surf('mf_canvas', '#d8d0bc', blot=0.1),
             pflag=surf('mf_pflag', '#243a6e', blot=0.0, facet=0.0), red=surf('mf_red', '#b33a36', blot=0.0, facet=0.0))
    root = emp('mayflower', loc)
    hull, hb, zs = hull_loft('mf_hull', 83.0, 11.0, 4.3, M['hull'], sheer=1.5, clipper=7.5, counter=6.0, draft=4.0, n=26, tumble=0.04)
    hull.parent = root
    hull.children[0].data.materials.append(M['deck'])
    hull.children[0].location.z = -0.95                                       # the deck lies 0.95 m below the rail cap
    DZ = lambda x: zs(x) - 0.97
    xs = np.linspace(-40.5, 40.0, 40)
    for s in (1, -1):                                                         # the gold cove line and the teak rail cap
        for nm_, dz, hh, mm, off in (('cove', -0.75, 0.16, 'gold', 0.03), ('cap', 0.03, 0.07, 'teak', -0.02)):
            vs, fs = [], []
            for i, x in enumerate(xs):
                ov = 7.5 * max(0.0, x / 41.5) ** 3 - 6.0 * max(0.0, -x / 41.5) ** 3
                y = s * (hb(x) * 0.96 + off)
                vs += [(x + ov, y, zs(x) + dz), (x + ov, y, zs(x) + dz + hh), (x + ov, y - s * 0.16, zs(x) + dz + hh)]
                if i:
                    fs += [(3 * i - 3, 3 * i, 3 * i + 1, 3 * i - 2), (3 * i - 2, 3 * i + 1, 3 * i + 2, 3 * i - 1)]
            mesh_ob(f'mf_{nm_}{s}', vs, fs, M[mm]).parent = root
    bs = cyl('mf_bowsprit', (0, 0, 0), 0.22, 14.0, M['white'], n=6, r2=0.1)
    bs.parent, bs.location, bs.rotation_euler = root, (53.0, 0, 6.9), (0, math.radians(80), 0)
    box('mf_house', (2.0, 0, DZ(2) + 1.3), (34.0, 5.6, 2.6), M['teak']).parent = root
    box('mf_houseroof', (2.0, 0, DZ(2) + 2.68), (35.0, 6.4, 0.16), M['canvas']).parent = root
    box('mf_house2', (-23.0, 0, DZ(-23) + 1.1), (7.0, 4.2, 2.2), M['teak']).parent = root
    gl, br, dkt = surf('mf_glass', '#1d2a33', blot=0.05, spec=0.6, rough=0.2), surf('mf_brass2', '#c9a24a', blot=0.05, spec=0.6, rough=0.3), surf('mf_teakdk', '#4f2e17', blot=0.1, grain='x')
    for hn, (cx_, L_, W_, zb, hh) in enumerate(((2.0, 34.0, 5.6, DZ(2), 2.6), (-23.0, 7.0, 4.2, DZ(-23), 2.2))):      # the deckhouses: framed panels, brass-rimmed windows, doors
        for sd in (-1, 1):
            y_ = sd * (W_ / 2 + 0.02)
            box(f'mf_h{hn}_sill{sd}', (cx_, y_, zb + 0.5), (L_ + 0.1, 0.06, 0.07), dkt).parent = root
            box(f'mf_h{hn}_corn{sd}', (cx_, y_, zb + hh - 0.14), (L_ + 0.1, 0.08, 0.12), dkt).parent = root
            nw = int(L_ // 2.3)
            for i in range(nw + 1):
                x_ = cx_ - L_ / 2 + i * L_ / nw
                box(f'mf_h{hn}_st{sd}_{i}', (x_, y_, zb + hh / 2), (0.1, 0.06, hh), dkt).parent = root
                if i < nw:
                    xm_ = x_ + L_ / nw / 2
                    if i % 5 == 2:
                        box(f'mf_h{hn}_door{sd}_{i}', (xm_, y_, zb + 0.95), (0.8, 0.05, 1.9), dkt).parent = root
                        cyl(f'mf_h{hn}_knob{sd}_{i}', (xm_ + 0.28, y_ + sd * 0.03, zb + 0.95), 0.04, 0.05, br, n=6).parent = root
                    else:
                        box(f'mf_h{hn}_wf{sd}_{i}', (xm_, y_, zb + 1.45), (1.0, 0.05, 0.8), br).parent = root
                        box(f'mf_h{hn}_wg{sd}_{i}', (xm_, y_ + sd * 0.02, zb + 1.45), (0.84, 0.05, 0.64), gl).parent = root
        for sd in (-1, 1):                                                   # the ends
            x_ = cx_ + sd * (L_ / 2 + 0.02)
            box(f'mf_h{hn}_ecorn{sd}', (x_, 0, zb + hh - 0.14), (0.08, W_ + 0.1, 0.12), dkt).parent = root
            box(f'mf_h{hn}_esill{sd}', (x_, 0, zb + 0.5), (0.06, W_ + 0.1, 0.07), dkt).parent = root
            box(f'mf_h{hn}_edoor{sd}', (x_, 0, zb + 0.95), (0.05, 0.8, 1.9), dkt).parent = root
            for wy in (-W_ / 2 + 0.85, W_ / 2 - 0.85):
                box(f'mf_h{hn}_ewf{sd}_{wy:.1f}', (x_, wy, zb + 1.45), (0.05, 0.9, 0.8), br).parent = root
                box(f'mf_h{hn}_ewg{sd}_{wy:.1f}', (x_ + sd * 0.02, wy, zb + 1.45), (0.05, 0.74, 0.64), gl).parent = root
            for wy in (-W_ / 2, W_ / 2):
                box(f'mf_h{hn}_epost{sd}_{wy:.1f}', (x_, wy, zb + hh / 2), (0.1, 0.1, hh), dkt).parent = root
    box('mf_bridge', (15.0, 0, DZ(15) + 3.9), (5.0, 8.6, 0.14), M['teak']).parent = root
    box('mf_wheelh', (15.5, 0, DZ(15) + 5.0), (3.2, 3.0, 2.1), M['teak']).parent = root
    for i in range(14):
        for s in (1, -1):
            cyl(f'mf_port{i}{s}', (0, 0, 0), 0.19, 0.06, M['brass'], n=8).parent = root
            o = bpy.data.objects[f'mf_port{i}{s}']
            o.location, o.rotation_euler = (-13.0 + i * 2.3, s * 2.82, DZ(2) + 1.6), (math.pi / 2, 0, 0)
    fn = cyl('mf_funnel', (0, 0, 0), 1.35, 12.5, M['buff'], n=14)
    fn.parent, fn.location, fn.rotation_euler = root, (-2.6, 0, DZ(0) + 8.4), (0, math.radians(-7), 0)
    ft = cyl('mf_funneltop', (0, 0, 0), 1.4, 1.2, M['dark'], n=14)
    ft.parent, ft.location, ft.rotation_euler = root, (-3.36, 0, DZ(0) + 14.55), (0, math.radians(-7), 0)
    tops = []
    for k, (mx, mh) in enumerate(((22.0, 29.0), (-20.0, 27.5))):
        ms = cyl(f'mf_mast{k}', (0, 0, 0), 0.24, mh, M['buff'], n=6, r2=0.1)
        ms.parent, ms.location, ms.rotation_euler = root, (mx - 1.6, 0, DZ(mx) + mh / 2), (0, math.radians(-6.5), 0)
        tops.append(Vector((mx - 1.6 - math.sin(math.radians(6.5)) * mh / 2, 0, DZ(mx) + mh)))
        g = cyl(f'mf_gaff{k}', (0, 0, 0), 0.08, 7.0, M['buff'], n=5)
        g.parent, g.location, g.rotation_euler = root, (mx - 5.6, 0, DZ(mx) + mh * 0.62), (0, math.radians(-62), 0)
    for i, bx in enumerate((-9.0, 0.5, 10.0)):                                # six boats on davits
        for s in (1, -1):
            bo, _, _ = hull_loft(f'mf_boat{i}{s}', 6.6, 1.9, 0.75, M['white'], sheer=0.2, draft=0.5, n=8)
            bo.parent, bo.location = root, (bx, s * 4.6, DZ(bx) + 3.1)
            for dx in (-2.4, 2.4):
                dv = cyl(f'mf_davit{i}{s}{dx}', (0, 0, 0), 0.07, 3.6, M['dark'], n=5)
                dv.parent, dv.location, dv.rotation_euler = root, (bx + dx, s * 4.25, DZ(bx) + 2.2), (s * math.radians(-12), 0, 0)
    for k, gx in enumerate((33.0, 30.5)):                                     # saluting guns forward
        box(f'mf_gun{k}', (gx, 0, DZ(gx) + 0.6), (1.6, 0.5, 0.5), M['dark']).parent = root
    # awning frames over the quarterdeck: stanchions and a ridge
    for i, ax in enumerate(np.linspace(-37.0, -27.0, 5)):
        for s in (1, -1):
            cyl(f'mf_aw{i}{s}', (ax, s * (hb(ax) * 0.9), DZ(ax)), 0.035, 2.5, M['brass'], n=5).parent = root
        box(f'mf_awbar{i}', (ax, 0, DZ(ax) + 2.5), (0.05, hb(ax) * 1.8, 0.05), M['brass']).parent = root
    box('mf_ridge', (-32.0, 0, DZ(-32) + 2.62), (10.4, 0.06, 0.06), M['brass']).parent = root
    flagq('mf_pflag', root, tuple(tops[1] + Vector((0, 0, -0.2))), 3.4, 2.2, M['pflag'], yaw=math.radians(-35))
    box('mf_eagle', (0, 0, 0), (1.0, 0.03, 0.9), M['white']).parent = bpy.data.objects['mf_pflag']
    bpy.data.objects['mf_eagle'].location = (-1.7, 0, -1.1)
    st = cyl('mf_staff', (-44.5, 0, DZ(-40)), 0.05, 4.2, M['white'], n=5)
    st.parent = root
    en = flagq('mf_ensign', root, (-44.5, 0, DZ(-40) + 4.1), 3.6, 2.0, M['red'], yaw=math.radians(-35))
    box('mf_canton', (0, 0, 0), (1.4, 0.04, 1.05), M['pflag']).parent = en
    bpy.data.objects['mf_canton'].location = (-0.72, 0, -0.54)
    for j in range(3):
        box(f'mf_stripe{j}', (0, 0, 0), (3.5, 0.035, 0.16), M['white']).parent = en
        bpy.data.objects[f'mf_stripe{j}'].location = (-1.78, 0, -0.38 - j * 0.6)
    if close:
        for s in (1, -1):                                                     # the rail: brass stanchions and two rails
            for x in np.arange(-41.0, -17.0, 1.25):
                cyl(f'mf_stan{s}{x:.1f}', (x, s * hb(x) * 0.93, DZ(x) + 0.9), 0.022, 0.42, M['brass'], n=5).parent = root
        sk = box('mf_sky', (-34.6, 0.3, DZ(-34) + 0.42), (2.4, 1.5, 0.84), M['teak'])
        sk.parent = root
        box('mf_skyglass', (-34.6, 0.3, DZ(-34) + 0.86), (2.1, 1.2, 0.05), emat('mf_glass', '#9fb8c4', 0.5)).parent = root
        for i in range(4):
            box(f'mf_skybar{i}', (-35.4 + i * 0.55, 0.3, DZ(-34) + 0.9), (0.03, 1.25, 0.03), M['brass']).parent = root
        box('mf_locker', (-25.4, 2.6, DZ(-25) + 0.5), (1.5, 0.8, 1.0), M['teak']).parent = root
        for k, (cx_, cy_) in enumerate(((-30.2, 1.6), (-27.6, -1.4), (-36.5, -2.0))):
            for j in range(3):
                cyl(f'mf_coil{k}{j}', (cx_, cy_, DZ(cx_) + 0.05 * j), 0.42 - 0.07 * j, 0.06, M['canvas'], n=14).parent = root
        ch = box('mf_chair', (-32.6, -1.0, DZ(-32) + 0.42), (0.6, 1.3, 0.06), M['canvas'])
        ch.parent, ch.rotation_euler = root, (math.radians(-22), 0, math.radians(20))
        for dx in (-0.3, 0.3):
            box(f'mf_chairleg{dx}', (-32.6 + dx, -1.0, DZ(-32) + 0.25), (0.04, 1.4, 0.04), M['teak']).parent = root
    return root, hb, DZ


def craft(kind, name, loc, yaw=0.0, speed=3.0, heading=(1, 0), smoke_a=0.5):
    """escort craft: 'tug', 'yacht', 'skipjack', 'schooner', 'excursion' (a side-wheel steamer). Each moves and has a
    wake; none carries lettering"""
    Mh = {'tug': '#2a2a2e', 'yacht': '#efece2', 'skipjack': '#e6e2d6', 'schooner': '#34383f', 'excursion': '#ece8dc'}
    dims = {'tug': (24, 6.2, 2.2), 'yacht': (38, 6.0, 2.4), 'skipjack': (13, 4.4, 0.9), 'schooner': (27, 6.4, 1.8), 'excursion': (58, 11.0, 2.6)}[kind]
    root = emp(name, loc)
    root.rotation_euler.z = yaw
    hm = surf('cr_' + kind, Mh[kind], blot=0.08, facet=0.0)
    h, hb, zs = hull_loft(name + '_h', dims[0], dims[1], dims[2], hm, sheer=0.5, clipper=1.2 if kind in ('yacht', 'schooner') else 0.2, counter=1.0, draft=1.2, n=10)
    h.parent = root
    h.children[0].data.materials.append(surf('cr_deck', '#a58c66', blot=0.1, facet=0.0))
    wh, bf, dk, sl = surf('cr_white', '#ebe7db', blot=0.05), surf('cr_buff', '#d2ab6a', blot=0.05), surf('cr_dark', '#232326', blot=0.05), surf('cr_sail', '#e8e0cb', blot=0.08, facet=0.0)
    L = dims[0]
    stack = None
    if kind == 'tug':
        box(name + '_dh', (1.0, 0, 3.4), (9.0, 3.6, 2.6), surf('cr_tugh', '#7a3b2e', blot=0.1)).parent = root
        box(name + '_wh', (4.2, 0, 5.5), (3.0, 2.8, 1.8), wh).parent = root
        cyl(name + '_st', (-1.5, 0, 4.6), 0.55, 7.5, dk, n=10).parent = root
        cyl(name + '_ms', (7.5, 0, 2.5), 0.1, 8.0, bf, n=5).parent = root
        stack = (-1.5, 0, 12.3)
    elif kind == 'yacht':
        box(name + '_dh', (0.0, 0, 3.3), (16.0, 3.4, 1.8), surf('cr_teak', '#80502c', blot=0.1)).parent = root
        fn = cyl(name + '_st', (-1.0, 0, 4.0), 0.6, 5.5, bf, n=10)
        fn.parent, fn.rotation_euler = root, (0, math.radians(-6), 0)
        cols = ['#c8423c', '#e9d94a', '#2f55a4', '#ecebe4', '#2f8a55']
        pts = [Vector((L / 2 + 3, 0, 3.0)), Vector((9.0, 0, 15.5)), Vector((-10.0, 0, 14.5)), Vector((-L / 2 - 1, 0, 3.2))]
        for mx in (9.0, -10.0):
            ms = cyl(f'{name}_ms{mx}', (mx, 0, 2.4), 0.11, 13.5, bf, n=5)
            ms.parent = root
        i = 0
        for a, b_ in zip(pts[:-1], pts[1:]):                                 # dressed with a flag line (plain colours)
            n = int((b_ - a).length / 1.5)
            for j in range(1, n):
                p = a.lerp(b_, j / n)
                fq = box(f'{name}_fl{i}', tuple(p - Vector((0, 0, 0.5))), (0.9, 0.04, 0.7), surf('cr_fl' + cols[i % 5], cols[i % 5], blot=0.0, facet=0.0))
                fq.parent = root
                i += 1
        stack = (-1.5, 0, 9.6)
    elif kind in ('skipjack', 'schooner'):
        for k, (mx, mh, boom) in enumerate(((1.5, 15.0, 11.0),) if kind == 'skipjack' else ((6.0, 19.0, 9.0), (-4.5, 21.0, 11.5))):
            ms = cyl(f'{name}_ms{k}', (mx, 0, dims[2]), 0.12, mh, bf, n=5)
            ms.parent, ms.rotation_euler = root, (0, math.radians(-9 if kind == 'skipjack' else -3), 0)
            top = (mx - (1.2 if kind == 'skipjack' else 0.5), 0.3, dims[2] + (mh if kind == 'skipjack' else mh * 0.78))
            mesh_ob(f'{name}_sail{k}', [(mx - 0.2, 0.25, dims[2] + 1.6), (mx - boom, 1.6, dims[2] + 2.0), top] + ([(mx - boom * 0.7, 1.3, dims[2] + mh * 0.92)] if kind == 'schooner' else []),
                    [(0, 1, 3, 2)] if kind == 'schooner' else [(0, 1, 2)], sl).parent = root
        mesh_ob(name + '_jib', [(L / 2 + 1.5, 0.2, dims[2] + 0.8), (2.2 if kind == 'skipjack' else 6.6, 0.5, dims[2] + 1.6), (1.2 if kind == 'skipjack' else 6.0, 0.3, dims[2] + 12.5)],
                [(0, 1, 2)], sl).parent = root
    else:
        box(name + '_d1', (-1.0, 0, 4.3), (46.0, 9.4, 3.2), wh).parent = root
        box(name + '_d2', (-2.0, 0, 7.2), (36.0, 8.0, 2.4), wh).parent = root
        box(name + '_roof', (-2.0, 0, 8.5), (38.0, 8.8, 0.2), surf('cr_roof', '#8a8478', blot=0.1)).parent = root
        for r_, zz in enumerate((3.6, 6.9)):
            box(f'{name}_win{r_}', (-1.5, 0, zz + 0.6), (42.0 - 8 * r_, 9.5 - 1.4 * r_, 0.9), dk).parent = root
        for s in (1, -1):
            pb = cyl(f'{name}_pb{s}', (0, 0, 0), 4.2, 2.2, wh, n=14)
            pb.parent, pb.location, pb.rotation_euler = root, (2.0, s * 6.0, 2.6), (math.pi / 2, 0, 0)
        cyl(name + '_st', (3.0, 0, 8.6), 0.8, 7.0, dk, n=10).parent = root
        cm = [surf(f'cr_pp{k}', hx_, blot=0.0, facet=0.0) for k, hx_ in enumerate(('#2c2c33', '#5a2d2d', '#d9d2c2', '#2d3a55', '#8b2f3a'))]
        for i in range(70):                                                   # the crowd on her decks: dots of colour
            x, s = R.uniform(-20, 20), R.choice((1, -1))
            top = i % 3 == 0
            box(f'{name}_p{i}', (x - 2.0, s * (3.6 if top else 4.4) * R.uniform(0.75, 1.0), (8.6 if top else 5.9) + 0.8), (0.5, 0.5, 1.6), cm[i % 5]).parent = root
        stack = (3.0, 0, 16.0)
    w = wake_mesh(name + '_wk', L=dims[0] * 1.0, small=True)
    w.parent = root
    w.scale = (0.5, 0.5, 1.0) if kind in ('skipjack', 'schooner') else (0.8, 0.8, 1.0)
    hd = Vector((heading[0], heading[1], 0)).normalized()
    root.rotation_euler.z = math.atan2(hd.y, hd.x)
    p0 = Vector(loc)
    bake_vec(root, 'location', [0, N - 1], [tuple(p0), tuple(p0 + hd * speed * (N - 1) / FPS)], interp='LINEAR')
    if stack and smoke_a > 0:
        sm = softmat('s_coal_far', '#6f6964', 0.42, emit=0.14, edge=(0.16, 0.64))
        Mz = Matrix.Rotation(root.rotation_euler.z, 4, 'Z')
        card_stream('smoke_' + name, sm, 6, FR, lambda f: p0 + hd * speed * f / FPS + Mz @ Vector(stack), (2.4, 1.7, 0.0), 9.0, 1.0, 8.0, a0=smoke_a, stretch=1.6,
                    rise=2.5, seed=hash(name) % 97, jitter=0.4, fadein=30.0)
    return root


def gulls(n, path_fn, seed=3):
    for k in range(n):
        bird(f'gull{k}', FR + [N], lambda f, k=k: path_fn(k, f), span=1.3, flap=0.55 + 0.05 * k, col='#e9e9e4')


def build_roads():
    az = {'s6b_01': 185.0, 's6b_02': 158.0, 's6b_03': 185.0}[CAMN]
    aim_sun(29.0, az, {'s6b_01': 4.6, 's6b_02': 4.4, 's6b_03': 4.6}[CAMN], (1.0, 0.95, 0.86))
    LIGHT.update(ROADS_L, az=az, elev=29.0)
    if CAMN == 's6b_02':
        LIGHT.update(path=(az, 7.0, 0.85, '#fff6dc'), glow_k=0.32, glow_p=12, wave_rot=70, cloud=('#8497b0', '#c6cdd2', '#fff4dc'),
                     sky=[(0.0, '#eef0e4'), (0.05, '#c6dcea'), (0.16, '#8cc0e4'), (0.40, '#4f98d6'), (0.9, '#2f72b8')])
    build_sky()
    so = kit_sea('sea', size=90000.0)
    so['keepmat'] = 1
    shore({'s6b_01': 0.0, 's6b_02': 0.0, 's6b_03': -3600.0}[CAMN])
    globals()['shot_' + CAMN]()
    sky_bank(view_az())


# ------------------------------------------------------------------ s6b_01: the bow
def shot_s6b_01():
    """a launch's height off the STARBOARD bow (the south, sunlit side; the spec says port, but the sun is in the
    south and she steams east). She comes on from frame left; the lens cranes 1.4 -> 3.6 m and pans right with her."""
    XB0 = -27.0                                                              # the stem passes the lens (x 0) at local 127
    X0[0] = XB0 - 70.75

    def camf(f):
        u = ease_io(f / (N - 1))
        bow = XB0 + V * f / FPS
        return Vector((0.0, -37.0, 1.1 + 0.9 * u)), Vector((bow - 26.0 + 15.0 * u, 0.0, 10.5 + 1.0 * u)), 24.0, 0.0
    bake_cam(camf)
    camd.dof.use_dof = False
    sun.data.shadow_cascade_max_distance = 420.0
    fleet([0, 1, 2, 3])
    smoke_streams([0, 1, 2, 3], near=(0, 1))
    n = man_rail(0, np.arange(69.0, -62.0, -1.2), -1, N // 2, 'rail')
    n += man_rail(0, np.arange(26.0, -30.0, -1.3), -1, N // 2, 'railb', zdeck=DECK + 2.6, inset=2.3)
    LOG.append(f'manned rail: {n} sailors on Connecticut (starboard), cells by bearing')
    ship_salute(0, 34, -1, seed=3, x=30.0)
    ship_salute(0, 96, -1, seed=7, x=14.0)
    ship_salute(1, 64, -1, seed=5)
    ship_salute(0, 102, -1, seed=9, x=54.0)                                   # the last second: the bank rolls across the hull side
    ship_salute(0, 118, -1, seed=11, x=40.0)
    for k in (0, 1, 2, 3):
        reflect(SHIPS[k][0], -1)
        bunting(SHIPS[k][0], big=1.25 if k == 0 else 1.0)
    craft('excursion', 'exc', (150.0, 95.0, 0.0), speed=3.6, heading=(1, 0.05))          # spectators beyond the bow
    craft('skipjack', 'sk1', (62.0, 46.0, 0.0), speed=1.6, heading=(1, -0.1))
    craft('yacht', 'yt1', (210.0, 160.0, 0.0), speed=4.0, heading=(1, 0.0))
    # the foreground: the stern sheets of a pulling boat at the lower left, a sailor's back, a furled flag on a staff
    bm_ = surf('pb_wood', '#8a6a44', blot=0.15, plank={'w': 0.14, 'l': 3.0, 'axis': 'x'}, facet=0.0, spec=0.2)
    wm_ = surf('pb_white', '#e9e5d8', blot=0.08)
    piv = emp('pboat', (-8.6, -34.6, 0.0))
    piv.rotation_euler.z = math.radians(150)
    hb_, hbf, zf = hull_loft('pb_hull', 8.4, 2.3, 0.62, wm_, sheer=0.25, draft=0.5, n=10)
    hb_.parent = piv
    hb_.children[0].data.materials.append(bm_)
    hb_.children[0].location.z = -0.25
    for tx in (-2.9, -1.7, -0.4):
        box(f'pb_thwart{tx}', (tx, 0, 0.42), (0.26, 2.0, 0.05), bm_).parent = piv
    tl = cyl('pb_tiller', (0, 0, 0), 0.03, 1.5, bm_, n=5)
    tl.parent, tl.location, tl.rotation_euler = piv, (-3.5, 0.1, 0.78), (0, math.radians(84), 0)
    cyl('pb_staff', (-4.05, 0, 0.5), 0.022, 2.3, bm_, n=5).parent = piv
    cyl('pb_furl', (-4.05, 0, 1.7), 0.07, 1.0, surf('pb_furl', '#a33a36', blot=0.05), n=6, r2=0.04).parent = piv
    bake(piv, 'location', 2, FR, [0.15 * math.sin(2 * math.pi * f / FPS / 4.0) for f in FR], 'LINEAR')
    bake(piv, 'rotation_euler', 0, FR, [math.radians(2.2) * math.sin(2 * math.pi * f / FPS / 4.0 + 1.1) for f in FR], 'LINEAR')
    Mi = Matrix.Translation(piv.location) @ Matrix.Rotation(piv.rotation_euler.z, 4, 'Z')
    cl = Mi.inverted() @ CAMP[N // 2]
    scard('pb_sailor', BLUE, 's180', False, (-2.6, 0.45, -0.72), mpp_of(BLUE, 1.72), cl, parent=piv)      # seated: the gunwale hides him to the hips
    gulls(3, lambda k, f: (-60.0 + 22.0 * k + 0.25 * f, 40.0 + 30.0 * k - 0.1 * f, 26.0 + 5 * k + 2.0 * math.sin(f / 19.0 + k)))


# ------------------------------------------------------------------ s6b_02: the yacht, the hat
def shot_s6b_02():
    """on the Mayflower's quarterdeck, 7.7 m behind the President at the south rail, looking south-east down the
    column against the light. The ships slide right to left (east); two are in frame. Roosevelt is a back view only."""
    X0[0] = 505.0
    MFY = 215.0                                                               # the yacht lies 215 m north of the column
    mf, hb, DZ = mayflower((0.0, MFY, 0.0), close=True)
    for o in list(bpy.data.objects):                                          # the after deckhouse stood in the lens's left third: struck for this shot
        if o.name.startswith(('mf_house2', 'mf_h1_')):
            bpy.data.objects.remove(o, do_unlink=True)
    zd = DZ(-28.0)
    tr = Vector((-28.0, -3.45, zd))                                           # his feet (yacht space)
    az = math.radians(141.0)
    c0 = tr + Vector((-math.sin(az), -math.cos(az), 0)) * 5.4 + Vector((0.45, 0.7, 1.66))
    wof = Vector((0.0, MFY, 0.0))

    def camf(f):
        u = ease_io(f / (N - 1))
        fw = Vector((math.sin(az), math.cos(az), 0))
        p = c0 + fw * 0.6 * u + Vector((0, 0, 0.25 * u))
        tg = p + Vector((math.sin(az + math.radians(0.0)), math.cos(az), -0.045)) * 50.0
        return p + wof, tg + wof, 40.0, math.radians(0.4) * math.sin(2 * math.pi * f / FPS / 6.0)
    bake_cam(camf)
    camd.dof.use_dof = True
    camd.dof.focus_distance = 9.0
    camd.dof.aperture_fstop = 16.0
    sun.data.shadow_cascade_max_distance = 120.0
    cl = CAMP[N // 2] - wof
    # Roosevelt: three cells on the trouser anchor, 1-frame cuts on the twos; the hat goes up as Kansas fires
    for c in ('pa1', 'pa2', 'pa3'):
        hip_anchor('ep4_tr_back', c)
    mp = 1.93 / sset('ep4_tr_back')[2]['pa1']['h']
    UP, DN = 50, 138                                                          # up as the flagship's salute rolls (her gun at 44), held high, down before the cut
    for cell, a, b_ in (('pa1', 0, UP), ('pa2', UP, UP + 4), ('pa3', UP + 4, DN), ('pa2', DN, DN + 4), ('pa1', DN + 4, N)):
        ob = scard(f'tr_{cell}_{a}', 'ep4_tr_back', cell, False, tuple(tr), mp, cl, parent=mf)
        show_between(ob, a, b_)
    SWAPS.update((UP, UP + 4, DN, DN + 4))
    LOG.append('Roosevelt: back cells only (pa1-3, drawn at 180); card faces the lens, so his bearing is 180 in every frame')
    # two naval aides a step behind and to his right (back views), four of her sailors manning the rail further forward
    for k, (p, cell) in enumerate((((-26.1, -2.95, zd), 's180'),)):           # one aide, forward of him and wholly in frame (the pair at the right edge was cut by it)
        scard(f'aide{k}', 'ep4_navyofficer1907', cell, False, p, mpp_of('ep4_navyofficer1907', 1.76, 's157'), cl, parent=mf)
    for k, x in enumerate((-22.6, -21.3, -20.1, -18.8)):
        cell, flip, a = pick(BLUE, 180.0, (x, MFY - hb(x), 0), CAMP[N // 2])
        scard(f'mfs{k}', BLUE, cell, flip, (x, -(hb(x) * 0.93 - 0.4), DZ(x)), mpp_of(BLUE, 1.66 + 0.03 * k), cl, parent=mf)
        LOG.append(f'yacht sailor {k}: cell {cell} bearing {a:.0f}')
    fleet([0, 1, 2])
    smoke_streams([0, 1, 2], near=(1, 2))
    n = man_rail(1, np.arange(68.0, -62.0, -1.2), 1, N // 2, 'rail')
    n += man_rail(0, np.arange(66.0, -60.0, -2.4), 1, N // 2, 'rail')
    LOG.append(f'manned rails: {n} sailors (Kansas and Connecticut, port side)')
    ship_salute(1, 44, 1, seed=3)
    ship_salute(0, 92, 1, seed=5)
    ship_salute(1, 44 + 104, 1, seed=9)
    fw, lf = Vector((math.sin(az), math.cos(az), 0)), Vector((-math.cos(az), math.sin(az), 0))
    st = cyl('fg_stan', (0, 0, 0), 0.03, 2.4, surf('fg_brass', '#7a6230', spec=0.6, rough=0.3, blot=0.05), n=6)
    st.parent, st.location = mf, tuple(c0 + fw * 1.7 - lf * 0.62 + Vector((0, 0, -0.5)))
    craft('excursion', 'exc', (300.0, -330.0, 0.0), speed=3.6, heading=(1, 0.05))
    craft('tug', 'tug1', (430.0, -210.0, 0.0), speed=4.2, heading=(1, 0.0))
    craft('skipjack', 'skip1', (150.0, 150.0, 0.0), speed=1.6, heading=(1, -0.2))
    gulls(2, lambda k, f: (40.0 + 30 * k + 0.3 * f, 250.0 - 40 * k - 0.05 * f, 16.0 + 4 * k + 1.5 * math.sin(f / 17.0 + 2 * k)))
    for k in (0, 1, 2):
        reflect(SHIPS[k][0], 1, depth=30.0, a=0.7)
        bunting(SHIPS[k][0])
    fill = bpy.data.lights.new('fill02', 'SUN')                               # the sky's light on the hulls' near (shadow) side: white, not grey
    fill.energy, fill.color, fill.use_shadow = 0.9, (0.80, 0.88, 1.0), False
    fo = link(bpy.data.objects.new('fill02', fill))
    fo.rotation_euler = (-sun_dir(24.0, 338.0)).to_track_quat('-Z', 'Y').to_euler()


# ------------------------------------------------------------------ s6b_03: the rise
def shot_s6b_03():
    """ahead of the column on its south side, looking west down the line as it comes on: the lens rises 6 -> 150 m and
    draws the sixteen ships up the frame to the horizon haze. Connecticut is nearest (lower right); the vanishing
    point sits at frame x 0.46; the horizon holds 0.36 down from the top (sky kept clear for a title)."""
    X0[0] = -230.0
    yaw = math.radians(287.0)

    def camf(f):
        t = f / (N - 1)
        u = 0.5 * ease_io(t) + 0.5 * t                                        # never stopping
        p = Vector((0.0 + 44.0 * u, -120.0, 8.0 + 74.0 * u))
        pitch = math.radians(-1.5 - 6.5 * u)
        fw = Vector((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
        return p, p + fw * 100.0, 40.0, 0.0
    bake_cam(camf)
    camd.dof.use_dof = False
    sun.data.shadow_cascade_max_distance = 1800.0
    ks = list(range(16))
    fleet(ks)
    smoke_streams(ks, near=(0, 1))
    n = man_rail(0, np.arange(69.0, -62.0, -1.2), -1, N // 2, 'rail')
    for k in (1, 2, 3):
        n += man_rail(k, np.arange(66.0, -60.0, -2.4), -1, N // 2, 'rail')
    LOG.append(f'manned rails: {n} sailors on ships 1-4')
    xm = ship_x(5, N // 2)
    mf, _, _ = mayflower((xm + 60.0, 330.0, 0.0))
    for j, (k, f0) in enumerate(((5, 52), (6, 112), (4, 150), (7, 176), (9, 30), (11, 88), (2, 196))):
        ship_salute(k, f0, 1, seed=11 + j)
    for j, (kind, x, y, spd) in enumerate((('tug', -760, -300, 4.6), ('yacht', -1250, -420, 4.4), ('excursion', -1900, -560, 3.8), ('skipjack', -560, -470, 1.8),
                                           ('yacht', -2700, -380, 4.2), ('schooner', -1500, -880, 2.4), ('tug', -3300, -300, 4.5), ('skipjack', -2300, -760, 1.6),
                                           ('yacht', -3900, -520, 4.0))):
        craft(kind, f'esc{j}', (x, y, 0.0), speed=spd, heading=(1, 0.04 * math.sin(j)))
    gulls(6, lambda k, f: (-70.0 - 14.0 * k + 0.02 * f * k, -150.0 + 3.0 * k + 0.22 * f, 2.0 + 0.62 * f * (0.82 + 0.03 * k) + 1.2 * math.sin(f / 9.0 + k)))
    for k in ks:
        reflect(SHIPS[k][0], -1)
        if k < 8:
            bunting(SHIPS[k][0])
    for j, (kind, x, y, spd) in enumerate((('skipjack', -150, -92, 1.5), ('tug', -60, -200, 4.4), ('yacht', -330, -150, 4.2), ('skipjack', -700, -120, 1.6),
                                           ('excursion', -420, 170, 3.6), ('skipjack', -260, 110, 1.4), ('tug', -980, 140, 4.3))):
        craft(kind, f'near{j}', (x, y, 0.0), speed=spd, heading=(1, 0.03 * math.cos(j)))


# ================================================================== s6b_04: the Strait of Magellan, February 1908
def build_magellan():
    """SET 1's strait in its calm, summer mode. The column runs west down the channel; the lens is on a headland of
    the south wall, about 90 m up, descending and pushing a little, so the cliffs grow over the ships."""
    aim_sun(21.0, 150.0, 4.6, (1.0, 0.93, 0.84))        # (cheated round from 55: the hulls' lens side was in shade and read grey)
    sun.data.shadow_cascade_max_distance = 5000.0
    LIGHT.update(MAG_L, az=150.0, elev=21.0)
    ST = strait('summer')
    for o in ST.values():
        o['keepmat'] = 0
    cx0 = float(os.environ.get('MAGX', '1500'))
    hw0, cy0 = float(chan_hw(cx0)), float(chan_cy(cx0))
    d = 60.0
    for d in np.arange(30.0, 600.0, 5.0):                                     # the headland: the first ground about 90 m up
        if float(wall_h(np.array([cx0]), np.array([d]), False)[0][0]) >= float(os.environ.get('MAGH', '86')):
            break
    gz = float(wall_h(np.array([cx0]), np.array([d]), False)[0][0])
    cpos = Vector((cx0, cy0 - hw0 + float(os.environ.get('MAGOFF', '480')), 30.0))    # over the water off the south shore, behind a rock islet (on the wall the lens sat inside the forest and behind the next spur)
    LOG.append(f'headland d {d:.0f} m ground {gz:.0f} m cam {tuple(round(v) for v in cpos)} channel half width {hw0:.0f}')
    WAKEM.append(wake_mat())
    base = VK['connecticut']('bb00', smoke=0, wear=0.3, detail=0, wind=(-0.9, 0.3))
    wk0 = wake_mesh('wake_a')
    xs0 = cx0 - 420.0
    SPM = 250.0                                                               # closed up for the narrows (400 yd in the roads)
    sm2 = softmat('s_coal_far', '#5f5a57', 0.5, emit=0.12, edge=(0.16, 0.64))
    for k in range(9):
        r = base if k == 0 else VK['instance'](base, f'bb{k:02d}')
        if k:
            r.animation_data_clear()
        w = wk0 if k == 0 else link(bpy.data.objects.new(f'wake{k}', wk0.data))
        w.parent, w['keepmat'] = r, 1
        w.location.z = 0.09
        reflect(r, -1, depth=30.0, a=0.75)

        def pos(f, k=k):
            x = xs0 - k * SPM - V * f / FPS
            return Vector((x, float(chan_cy(x)), 0.0))
        p0, p1 = pos(0), pos(N - 1)
        r.rotation_euler.z = math.atan2(p1.y - p0.y, p1.x - p0.x)
        bake_vec(r, 'location', [0, N - 1], [tuple(p0), tuple(p1)], interp='LINEAR')
        tp = Vector(VK['info'](r)['funnel_tops'][1])
        Mz = Matrix.Rotation(r.rotation_euler.z, 4, 'Z')
        card_stream(f'smoke{k}', sm2, 9, FR, lambda f, pos=pos, Mz=Mz, tp=tp: pos(f) + Mz @ tp, (-1.2, 0.8, 0.0), 22.0, 4.0, 24.0, a0=0.6, stretch=1.2, rise=16.0,
                    seed=5 + k, jitter=0.4, fadein=30.0)
    xc = xs0 - 9 * SPM - 120.0                                                 # the Chilean cruiser Chacabuco ahead: small, grey, two funnels
    ch = VK['nashville']('chacabuco', scheme='grey', smoke=0, flags=False)
    ch.scale = (1.5, 1.5, 1.5)
    pa, pb = Vector((xc, float(chan_cy(xc)), 0)), Vector((xc - V * (N - 1) / FPS, float(chan_cy(xc - 30)), 0))
    ch.rotation_euler.z = math.atan2(pb.y - pa.y, pb.x - pa.x)
    bake_vec(ch, 'location', [0, N - 1], [tuple(pa), tuple(pb)], interp='LINEAR')
    for o in bpy.data.objects:
        if o.name.startswith('smoke'):
            o['soft'] = 1
    far = Vector((xs0 - 1.3 * SPM, float(chan_cy(xs0 - 1.3 * SPM)), 0.0))
    LIGHT.update(glow_at=(math.degrees(math.atan2(far.x - cpos.x, far.y - cpos.y)) - 6.0, 5.0), path=(math.degrees(math.atan2(far.x - cpos.x, far.y - cpos.y)) - 6.0, 4.0, 0.6, '#ffe9bc'))
    build_sky()
    so = kit_sea('sea', z=0.04, size=60000.0, c=(cx0, cy0))                   # calm water: the kit's banded sea (the strait's storm mesh is not used here)
    so['keepmat'] = 1

    def camf(f):
        u = ease_io(f / (N - 1))
        fw = (far - cpos).normalized()
        fw.z = 0
        p = cpos + fw.normalized() * 15.0 * u + Vector((0, 0, -12.0 * u))
        tg = far + Vector((float(os.environ.get('MAGTX', '0')), float(os.environ.get('MAGTY', '0')), float(os.environ.get('MAGTZ', '60')) + 50.0 * u))
        return p, tg, 60.0, 0.0
    bake_cam(camf)
    camd.dof.use_dof = False
    # foreground: lichen rock and a wind-bent southern beech at the lower left (dark, soft)
    rk = surf('mg_rock', '#4a4a48', blot=0.3, facet=0.15)
    lc = surf('mg_lichen', '#8f9a62', blot=0.3, facet=0.1)
    bk, lf = surf('mg_bark', '#3a3028', blot=0.2), surf('mg_leaf', '#2f4a30', blot=0.3, facet=0.2)
    c0 = CAMP[0]
    fw = (far - c0).normalized()
    left = Vector((-fw.y, fw.x, 0)).normalized()
    b0 = c0 + fw * 120.0 + left * 21.0
    b0.z = -1.0
    rr = random.Random(8)
    for i in range(7):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * rr.uniform(0.8, 1.6), v.co.y * rr.uniform(0.8, 1.5), v.co.z * rr.uniform(0.5, 1.0)))
        o = bm_ob(f'mg_rock{i}', bm, rk if i % 3 else lc)
        o.location = b0 + left * rr.uniform(-9.0, 14.0) + fw * rr.uniform(-8.0, 16.0) + Vector((0, 0, rr.uniform(-1.0, 1.5)))
        o.scale = (rr.uniform(3.5, 7.5),) * 3
    tb = b0 + left * 2.0 + Vector((0, 0, 4.5))
    wind = Vector((0.9, 0.35, 0.0)).normalized()                              # the westerlies: flagged toward the east
    prev = tb
    for i in range(6):
        nxt = prev + Vector((0, 0, 1.5)) + wind * (0.45 * i)
        sg = cyl(f'mg_trunk{i}', (0, 0, 0), 0.32 - 0.04 * i, (nxt - prev).length, bk, n=6)
        sg.location = (prev + nxt) / 2
        sg.rotation_euler = (nxt - prev).to_track_quat('Z', 'Y').to_euler()
        prev = nxt
    for i in range(9):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        o = bm_ob(f'mg_leaf{i}', bm, lf)
        o.location = prev + wind * rr.uniform(0.4, 6.8) + Vector((rr.uniform(-1.0, 1.0), rr.uniform(-1.2, 1.2), rr.uniform(-1.8, 0.6)))
        o.scale = (rr.uniform(1.8, 3.4), rr.uniform(1.2, 2.0), rr.uniform(0.45, 0.8))
        o.rotation_euler.z = math.atan2(wind.y, wind.x)
    sky_bank(view_az(), 'mag')
    bird('albatross', FR + [N], lambda f: tuple(c0 + fw * (260.0 + 0.5 * f) + left * (120.0 - 1.3 * f) + Vector((0, 0, -38.0 + 3.0 * math.sin(f / 30.0)))), span=3.2, col='#ecece6')
    if not NOVOL:
        ee.volumetric_start, ee.volumetric_end = 2.0, 9000.0
        mx_ = xs0 - 8.6 * SPM
        vol_box('mist', (mx_ - 1500, float(chan_cy(mx_)) - 1100, 0), (mx_ + 500, float(chan_cy(mx_)) + 1100, 14), 0.0004, col=(0.86, 0.90, 0.94), aniso=0.3,
                noise=(3.0, 0.36, 0.7))


# ================================================================== run
if ROADS:
    build_roads()
else:
    build_magellan()
if os.environ.get('TOP'):
    # orientation audit: top-down orthographic; red arrow = ship 0's travel, blue = the wind the smoke rides, yellow = the lens
    fa = int(os.environ.get('TOPF', N // 2))
    cp = CAMP[fa].copy()
    cam.parent = None
    cam.animation_data_clear()
    camd.animation_data_clear()
    camd.type = 'ORTHO'
    camd.ortho_scale = float(os.environ.get('TOP'))
    camd.dof.use_dof = False
    r0 = bpy.data.objects.get('bb00') or bpy.data.objects.get('bb01')
    sc.frame_set(fa)
    o = r0.matrix_world.translation.copy()
    hd = Vector((math.cos(r0.rotation_euler.z), math.sin(r0.rotation_euler.z), 0))
    ctr = (o + cp) / 2
    cam.location = (ctr.x, ctr.y, 4000.0)
    cam.rotation_euler = (0, 0, 0)
    S = camd.ortho_scale / 40.0
    for nm_, a_, b_, hexc in (('travel', o + hd * 80, o + hd * (80 + 6 * S), '#ff2020'), ('wind', o + Vector((0, 60, 0)), o + Vector((2.4, 1.7, 0)).normalized() * 6 * S + Vector((0, 60, 0)), '#2060ff'),
                              ('lens', cp, cp.lerp(o, 0.3), '#ffd020')):
        a_, b_ = Vector((a_.x, a_.y, 60)), Vector((b_.x, b_.y, 60))
        ar = cyl('aud_' + nm_, (0, 0, 0), S * 0.6, (b_ - a_).length, emat('aud_' + nm_, hexc, 2.0), n=3, r2=S * 0.05)
        ar.location = (a_ + b_) / 2
        ar.rotation_euler = (b_ - a_).to_track_quat('Z', 'Y').to_euler()
VK['face_camera'](cam)


def grey_all():
    g = bpy.data.materials.new('grey_set')
    g.use_nodes = True
    b = g.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.35, 0.35, 0.35, 1)
    b.inputs['Roughness'].default_value = 0.8
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or ob.name.startswith('card_') or ob.get('vk_card') or ob.get('soft') or ob.get('keepmat'):
            continue
        for sl in ob.material_slots:
            if sl.material and sl.material.blend_method == 'OPAQUE' and not any(n.type in ('EMISSION', 'PRINCIPLED_VOLUME', 'VOLUME_PRINCIPLED') for n in sl.material.node_tree.nodes):
                sl.material = g


if GREY:
    grey_all()
if SIL:                                           # the black-silhouette test: every solid black against a white world
    bl = emat('sil_black', '#000000', 0.0)
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        if ob.get('soft') or ob.name.startswith(('haze', 'smokeband', 'mist', 'roads_sea', 'st_sea', 'wake', 'sh_', 'sea', 'cloud', 'refl_')):
            ob.hide_render = True
            continue
        for sl in ob.material_slots:
            sl.material = bl
    sc.world.node_tree.nodes.clear()
    wo = sc.world.node_tree.nodes.new('ShaderNodeOutputWorld')
    wb = sc.world.node_tree.nodes.new('ShaderNodeBackground')
    wb.inputs['Color'].default_value = (1, 1, 1, 1)
    sc.world.node_tree.links.new(wb.outputs[0], wo.inputs['Surface'])
print('SET06B', CAMN, 'frames', N, 'objects', len(bpy.data.objects), flush=True)
for l in LOG:
    print('SET06B LOG', l, flush=True)

lv = bpy.app.driver_namespace.get('look_v2')
if lv and os.environ.get('LOOK_V2') and not SIL:
    sw = ['cardlight', 'levels', 'rim', 'contact', 'grade', 'key'] + (['fgdark'] if CAMN == 's6b_02' else [])
    try:
        lv['enable'](sw, mood='day')
    except Exception as e:
        print('SET06B look_v2 enable failed', e, flush=True)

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
if MODE == 'still':
    fr = os.environ.get('FRAMES')
    fl = [int(x) for x in fr.split(',')] if fr else [H0, N - H0 - 1]
    for f in fl:
        render_frame(f, os.path.join(OUT, f'set06b_{CAMN}_f{f:03d}.png'))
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
print('SET06B done', CAMN, MODE, round(time.time() - t0), 's', flush=True)
