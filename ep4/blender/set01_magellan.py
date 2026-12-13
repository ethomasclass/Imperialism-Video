# Ep 4 SET 1: USS Oregon in the Strait of Magellan, April 16, 1898 (spec: <P>/ep4/scenes/set01_magellan_BUILDSPEC.md,
# log: ep4/blender/NOTES_set01.md). Four shots: s01_01 the bow goes under, s01_02 the stokehold, s01_03 the lookout,
# s01_04 the rise to the chart.
#
#   blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
#           --python ep4/blender/set01_magellan.py -- <out_dir> [scale%]          (runner: ep4/tools/set01.sh)
# Environment:
#   CAM=s01_01..s01_04   MODE=still|move   FRAMES=a,b (stills; default 24 and the last body frame)
#   NOVOL=1 no volumes   GREY=1 the grey-set lighting still (every surface plain grey, cards and soft cards kept)
#   SAMPLES (24), NOMB=1, STEP (move: every n-th frame), FORCE=1, RISE (s01_04 final height, default 5200)
# The ship is vehicles_kit.oregon(scheme='white') (bow +x, origin amidships at the waterline); she steams EAST along
# y 0. Sea, green water and wake are deformed by Python before every rendered frame (FRAME_FNS).
import bpy, bmesh, math, os, sys, random, json, time
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep4_preview', 'set01'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE', 'still')
CAMN = os.environ.get('CAM', 's01_01')
NOVOL = bool(os.environ.get('NOVOL'))
GREY = bool(os.environ.get('GREY'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
ED = {}
exec(compile(open(os.path.join(HERE, 'set01_edit.py'), encoding='utf-8').read(), 'set01_edit.py', 'exec'), ED)
FPS = 24
N = ED['SHOTS'][CAMN]
T0 = ED['T0'][CAMN]
EXT = CAMN != 's01_02'
FR = list(range(N))

sc = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, N - 1
exec(compile(open(os.path.join(HERE, 'set11_kit.py'), encoding='utf-8').read(), 'set11_kit.py', 'exec'), globals())
random.seed(1898)
R = random.Random(416)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_io(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


# ================================================================== camera, sun, render base
camd = bpy.data.cameras.new('cam')
cam = link(bpy.data.objects.new('cam', camd))
sc.camera = cam
camd.sensor_width = 36.0
camd.clip_start, camd.clip_end = (0.05, 60.0) if not EXT else (0.3, 30000.0)
CAMP = {}
SWAPS = set()
LOG = []

sun = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')))
sun.data.angle = math.radians(0.6)
sun.data.use_contact_shadow = True
sun.data.contact_shadow_distance = 0.2
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8


def aim_sun(elev, az, energy, col):
    """compass azimuth the light COMES FROM (0 = north = +y, 90 = east = +x), elevation above the horizon"""
    d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(elev)),
                math.cos(math.radians(az)) * math.cos(math.radians(elev)), math.sin(math.radians(elev))))
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun.data.energy, sun.data.color = energy, col
    return d


def area(name, loc, rot, size, energy, col, sz2=None):
    L = bpy.data.lights.new(name, 'AREA')
    L.energy, L.color = energy, col
    L.shape = 'RECTANGLE'
    L.size, L.size_y = size, sz2 or size
    ob = link(bpy.data.objects.new(name, L))
    ob.location, ob.rotation_euler = loc, rot
    return ob


ee = sc.eevee
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '24'))
ee.use_gtao = True
ee.gtao_distance, ee.gtao_factor = 1.6, 1.4
ee.use_soft_shadows = True
ee.shadow_cube_size = '1024'
ee.shadow_cascade_size = '4096'
ee.use_shadow_high_bitdepth = True
ee.use_bloom = True
ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = 0.9, 0.06, 5.0
ee.use_volumetric_lights = True
ee.use_volumetric_shadows = True
ee.volumetric_tile_size = '4'
ee.volumetric_samples = 64
ee.use_ssr = not EXT
sc.render.use_motion_blur = not os.environ.get('NOMB')
ee.motion_blur_shutter = 0.5
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = SCALE
sc.render.film_transparent = False


def bake_cam(fn, parent_M=None):
    """fn(f) -> (pos, target, lens, roll radians); parent_M(f): the parent's world matrix (positions are then local)"""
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
    """x (px) of the trouser centroid: the shovelling cells keep their feet planted while the torso swings, so they are
    anchored on the legs (rows 55-80 % of the cell height), not on the head-and-torso centroid"""
    d, st, cells = sset(name)
    img = bpy.data.images.load(os.path.join(d, cell + '.png'), check_existing=True)
    W, H = img.size
    px = np.empty(W * H * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    a = px.reshape(H, W, 4)[:, :, 3]                       # row 0 = the bottom of the image
    band = a[int(H * 0.20):int(H * 0.45)]
    col = (band > 0.5).sum(0).astype(float)
    ax = float((col * np.arange(W)).sum() / max(1.0, col.sum()))
    st.setdefault('anchor', {})[cell] = ax
    return ax


def static_card(nm, sname, cell, flip, foot, height, cam_pt, parent=None, sil=False):
    """one drawing as a quad standing at `foot` (in the parent's space), turned toward cam_pt (same space)"""
    m, W, H = card_mat(sname, cell, sil)
    s = card_scale(sname, cell, height)
    w, h = W * s, H * s
    ax = sset(sname)[1].get('anchor', {}).get(cell, W / 2) * s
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


FRAME_FNS = []
COAST_R4 = CAMN == 's01_04'              # r4: the hand-respaced shore, only where it is seen from above
RIBS2 = CAMN in ('s01_01', 's01_03')     # r4: the second rib scale on the near walls
exec(compile(open(os.path.join(HERE, 'set01_strait.py'), encoding='utf-8').read(), 'set01_strait.py', 'exec'), globals())
VK = {'__name__': 'vehicles_kit'}
exec(compile(open(os.path.join(HERE, 'vehicles_kit.py'), encoding='utf-8').read(), 'vehicles_kit.py', 'exec'), VK)

# ================================================================== the ship's track and motion (one clock, T seconds)
PITCH, ROLL, HEAVE = math.radians(3.8), math.radians(6.0), 0.5 * 2.25      # (4.5 buried the fore turret as well)


def ship_x(T):
    return -30.0 + 5.5 * T


# the primary crest is at the bow (phase 0) at s01_01 local frame 103: bow up at ~35, buried at ~103, clear by ~150
_Tp = 103.0 / FPS
SEA_PH[0] = 0.0
SEA_PH[0] = -primary_phase(ship_x(_Tp) + 50.0, 0.0, _Tp) % (2 * math.pi)


def ship_pose(T):
    x = ship_x(T)
    pitch = -PITCH * math.cos(primary_phase(x + 50.0, 0.0, T))          # + = bow up; the bow is down on the crest
    heave = HEAVE * math.cos(primary_phase(x, 0.0, T))
    roll = ROLL * math.sin(2 * math.pi * T / 11.0 + 1.0)
    return x, heave, pitch, roll


def ship_M(f):
    x, hv, pt, rl = ship_pose(T0 + f / FPS)
    return Matrix.Translation((x, 0.0, hv)) @ Euler((rl, -pt, 0.0), 'XYZ').to_matrix().to_4x4()


def hull_hw(xl):
    """approximate half beam of the hull at ship-space x (for the foam skirt, the green water and the sea clamp)"""
    xl = np.asarray(xl, dtype=float)
    return 10.4 * np.clip(1.0 - (np.abs(xl) / 54.0) ** 2.6, 0.0, 1.0) ** 0.75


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
            if sl.material and sl.material.blend_method == 'OPAQUE' and 'Emission' not in [n.type for n in sl.material.node_tree.nodes if n.type == 'EMISSION']:
                sl.material = g


# ================================================================== exterior: strait, sky, sea, ship, weather
def build_exterior():
    global SHIP, VI, SEA, DECK
    az = {'s01_01': 255.0, 's01_03': 115.0, 's01_04': 100.0}[CAMN]
    el = {'s01_01': 12.0, 's01_03': 14.0, 's01_04': 18.0}[CAMN]
    aim_sun(el, az, {'s01_01': 4.6, 's01_03': 4.5, 's01_04': 4.6}[CAMN], (0.90, 0.92, 0.84))
    sun.data.shadow_cascade_max_distance = {'s01_01': 420.0, 's01_03': 160.0, 's01_04': 4000.0}[CAMN]
    gaps = [(az, 7.0, 1.0), ((az + 180.0) % 360.0 - 15.0, 5.0, 0.55), (290.0, 6.0, 0.45)]
    storm_sky(gaps=gaps, amb=(0.30, 0.36, 0.46), amb_s=0.78, frames=FR)
    ST = strait('storm')
    for o in ST.values():
        o['keepmat'] = 0
    SHIP = VK['oregon']('oregon', scheme='white', smoke=0, wear=0.8, train=(10.0, -6.0), wind=(-1.0, 0.04), dodger=CAMN != 's01_03')
    VI = VK['info'](SHIP)
    DECK = VI['deck_z']
    locs, rots = [], []
    for f in FR:
        x, hv, pt, rl = ship_pose(T0 + f / FPS)
        locs.append((x, 0.0, hv))
        rots.append((rl, -pt, 0.0))
    bake_vec(SHIP, 'location', FR, locs, interp='LINEAR')
    bake_vec(SHIP, 'rotation_euler', FR, rots, interp='LINEAR')
    cen = {'s01_01': (90.0, -35.0), 's01_03': (ship_x(T0 + 3.0) + 40.0, 0.0), 's01_04': (ship_x(T0 + 3.0), 0.0)}[CAMN]
    WARP_C[:] = [ship_x(T0 + N / 2 / FPS), 0.0]
    if CAMN == 's01_04':                                     # seen from far above: one even field of 12 m facets
        SEA = Sea(centre=cen, state='storm_hi', t0=T0, frames=FR, fine=(300.0, 300.0), d0=5.0, grow=(1.04, 1.04), n=(282, 136), hi=True, dmax=14.0)
    elif CAMN == 's01_01':                                   # r3: 2 m facets between the lens and the ship (4 m read as slabs at 92 mm)
        SEA = Sea(centre=(110.0, -45.0), state='storm', t0=T0, frames=FR, fine=(110.0, 56.0), d0=2.0, grow=(1.04, 1.045), n=(150, 105))
    else:
        SEA = Sea(centre=(ship_x(T0 + 3.0) + 110.0, 0.0), state='storm', t0=T0, frames=FR, fine=(150.0, 90.0), d0=2.5, grow=(1.04, 1.045), n=(160, 110))
    SEA.ob['keepmat'] = 1
    if CAMN == 's01_01':
        # r4 (review: "a huge flat white foam slab fills the bottom of frame late in the shot; green water at the plunge
        # hardly reads"): the water between the lens and the bow (110-190 m out) carries no breaking foam, only spume
        # lines, and its swell is lower, so the stem and the forecastle are in view when she goes in
        dc = np.hypot(SEA.X - 222.0, SEA.Y + 86.0)
        SEA.fmask = (0.04 + 0.96 * _ss(dc, 150.0, 200.0)).astype(np.float32)
        SEA.damp = SEA.damp * (0.5 + 0.5 * _ss(dc, 110.0, 175.0))
        SEA.update(0.0)

    def clamp(X, Y, z, t):
        """keep the sea out of the hull abaft the forecastle (facets must not poke through the deck)"""
        if CAMN == 's01_04':                                 # from altitude the swell flattens: no barcode of crest ranks
            cz = CAMP.get(max(0, min(N - 1, int(round(t * FPS)))), Vector((0, 0, 0))).z
            k = max(0.0, min(1.0, (cz - 600.0) / 2600.0))
            z = z * (1.0 - 0.75 * k * k * (3 - 2 * k))
        M = ship_M(t * FPS)
        o = M.translation
        near = np.where((np.abs(X - o.x) < 60.0) & (np.abs(Y - o.y) < 14.0))[0]
        if len(near) == 0:
            return z
        A = np.array(M.inverted())
        xl = A[0, 0] * X[near] + A[0, 1] * Y[near] + A[0, 2] * z[near] + A[0, 3]
        yl = A[1, 0] * X[near] + A[1, 1] * Y[near] + A[1, 2] * z[near] + A[1, 3]
        zl = A[2, 0] * X[near] + A[2, 1] * Y[near] + A[2, 2] * z[near] + A[2, 3]
        # (r3: the forecastle too: the opaque sea never covers the deck, the translucent green sheet is the water there)
        ins = (np.abs(yl) < hull_hw(xl) - np.where(xl < 22.0, 2.0, 0.9)) & (xl < 53.6) & (zl > DECK - 0.8)
        z = z.copy()
        z[near[ins]] -= (zl[ins] - (DECK - 0.8))
        return z
    SEA.clamp = clamp
    FRAME_FNS.append(lambda f: SEA.update(f / FPS))
    green_water()
    cascades()
    wake()
    weather()


def bow_buried(f):
    """0..1: how deep the stem is in the sea at frame f (any f, also before the shot)"""
    w = ship_M(f) @ Vector((52.0, 0.0, DECK))
    return max(0.0, min(1.0, (float(sea_h(w.x, w.y, T0 + f / FPS)) - w.z + 1.2) / 2.2))


def cascades():
    """r3: the green water pouring off both sides of the forecastle as she lifts: a white-green fall from the deck edge
    to the sea, as heavy as the sheet standing at the edge three frames earlier"""
    xs = np.linspace(14.0, 53.0, 40)
    hw = hull_hw(xs)
    m = bpy.data.materials.new('cascade')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb('#d6e8df') + (1,)
    b.inputs['Roughness'].default_value = 0.5
    em = [k for k in ('Emission Color', 'Emission') if k in b.inputs][0]
    b.inputs[em].default_value = srgb('#b9dccd') + (1,)
    if 'Emission Strength' in b.inputs:
        b.inputs['Emission Strength'].default_value = 0.5
    at = _n(nt, 'ShaderNodeAttribute', attribute_name='Col')
    geo = _n(nt, 'ShaderNodeNewGeometry')
    mp = _n(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.55, 0.55, 0.07)
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
    no = _n(nt, 'ShaderNodeTexNoise')
    no.inputs['Scale'].default_value = 1.0
    no.inputs['Detail'].default_value = 3.0
    nt.links.new(mp.outputs[0], no.inputs['Vector'])
    torn = _ramp(nt, no.outputs['Fac'], [(0.30, (0.25,) * 3), (0.52, (1.0,) * 3)])
    nt.links.new(_m(nt, 'MULTIPLY', torn, at.outputs['Alpha']), b.inputs['Alpha'])
    m.blend_method = 'BLEND'
    m.shadow_method = 'NONE'
    m.show_transparent_back = False
    n = len(xs)
    for sgn in (1, -1):
        ii = np.clip(np.round((xs - 12.0) / (42.5 / 51)).astype(int), 0, 51)
        jj = np.clip(np.round((sgn * (hw - 1.0) + 11.0) / (22.0 / 24)).astype(int), 0, 24)
        idx = ii * 25 + jj
        fs = [(r * n + j, r * n + j + 1, (r + 1) * n + j + 1, (r + 1) * n + j) for r in range(3) for j in range(n - 1)]
        ob = mesh_ob(f'cascade{sgn}', [(0.0, 0.0, 0.0)] * (4 * n), fs, m)
        ob['keepmat'] = 1
        me = ob.data
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), dtype=bool))
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')

        def upd(f, sgn=sgn, idx=idx, me=me):
            th = np.clip(GREEN_TH[max(0, min(N - 1, int(f) - 3))][idx], 0.0, None)
            A = np.array(ship_M(f))
            rows, al = [], []
            a0 = _ss(th, 0.06, 0.45)
            for (dy, z, dx, k) in ((-0.1, None, 0.0, 1.0), (0.45, DECK - 0.5, -0.3, 1.0), (0.9, DECK - 1.7, -0.9, 0.9), (1.4, DECK - 3.2, -1.8, 0.45)):
                lx, ly = xs + dx, sgn * (hw + dy)
                lz = (DECK + 0.04 + th) if z is None else np.full_like(xs, z)
                P = np.stack([A[i, 0] * lx + A[i, 1] * ly + A[i, 2] * lz + A[i, 3] for i in range(3)], 1)
                if z is not None:
                    P[:, 2] = np.maximum(P[:, 2], sea_h(P[:, 0], P[:, 1], T0 + f / FPS) + 0.15)
                rows.append(P)
                al.append(a0 * k)
            me.vertices.foreach_set('co', np.concatenate(rows).astype(np.float32).ravel())
            al = np.concatenate(al)
            me.color_attributes['Col'].data.foreach_set('color', np.stack([np.ones_like(al)] * 3 + [al], 1).astype(np.float32).ravel())
            me.update()
        FRAME_FNS.append(upd)


def green_water():
    """the lingering sheet on the forecastle: where the sea stands above the deck it follows the sea; as the bow lifts it
    thins with a memory (it drains over ~2 s), white at its thin edge, glass green where it is deep. No droplets."""
    GX, GY = np.meshgrid(np.linspace(12.0, 54.5, 52), np.linspace(-11.0, 11.0, 25), indexing='ij')
    gx, gy = GX.ravel(), GY.ravel()
    inside = np.abs(gy) < hull_hw(gx) - 0.1
    V = np.stack([gx, gy, np.full_like(gx, DECK + 0.04)], 1)
    ob, tris = _tri_mesh('green_water', V, GX.shape, flipseed=21)
    ob.parent = SHIP
    ob['keepmat'] = 1
    me = ob.data
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), dtype=bool))
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    TH = np.zeros((N + 1, len(gx)), dtype=np.float32)
    prev = np.zeros(len(gx))
    for f in range(-36, N):                                   # run in from 1.5 s before the shot (the memory)
        A = np.array(ship_M(f))
        wx = A[0, 0] * gx + A[0, 1] * gy + A[0, 2] * DECK + A[0, 3]
        wy = A[1, 0] * gx + A[1, 1] * gy + A[1, 2] * DECK + A[1, 3]
        wz = A[2, 0] * gx + A[2, 1] * gy + A[2, 2] * DECK + A[2, 3]
        th = sea_h(wx, wy, T0 + f / FPS) - wz + 1.3 * bow_buried(f) * _ss(gx, 26.0, 52.0)      # r3: she shovels it up (r4: 0.7 -> 1.3 m)
        prev = np.maximum(th, prev * 0.93 - 0.012)
        if f >= 0:
            TH[f] = np.where(inside, prev, -1.0)
    m = bpy.data.materials.new('green_water')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    at = _n(nt, 'ShaderNodeAttribute', attribute_name='Col')
    nt.links.new(at.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.12
    em = [k for k in ('Emission Color', 'Emission') if k in b.inputs][0]
    nt.links.new(at.outputs['Color'], b.inputs[em])
    if 'Emission Strength' in b.inputs:
        b.inputs['Emission Strength'].default_value = 0.85     # r4: 0.4; the sheet is the one saturated colour in the frame
    nt.links.new(at.outputs['Alpha'], b.inputs['Alpha'])
    m.blend_method = 'BLEND'
    m.shadow_method = 'NONE'
    m.show_transparent_back = False
    me.materials.append(m)
    white, green = np.array(srgb('#dfe9e2')), np.array(srgb('#4fd0a2'))
    deep = np.array(srgb('#1f9a74'))                          # r4: brighter (was #45b592 / #1c7a60)
    P = V.astype(np.float32)

    def upd(f):
        th = TH[max(0, min(N - 1, int(f)))]
        P[:, 2] = DECK + 0.04 + np.clip(th, 0.0, None)
        me.vertices.foreach_set('co', P.ravel())
        # thin water over the white deck is pale glass green (the deck shows through); deep water is dark green; the
        # running edge is white
        e = _ss(th, 0.04, 0.16)[:, None]
        k = _ss(th, 0.2, 1.3)[:, None]
        rgb = white[None] * (1 - e) + (green[None] * (1 - k) + deep[None] * k) * e
        al = _ss(th, 0.01, 0.06) * (0.85 - 0.25 * e[:, 0] + 0.38 * k[:, 0])
        rgba = np.concatenate([rgb, al[:, None]], 1)
        ca.data.foreach_set('color', rgba.astype(np.float32).ravel())
        me.update()
    FRAME_FNS.append(upd)
    globals()['GREEN_TH'] = TH


WCELL = 5.0 if CAMN == 's01_04' else 2.5


def wake():
    """foam: a skirt along both sides of the hull and a torn ribbon astern, riding the sea (updated per frame)"""
    xs = np.linspace(-52.0, 53.0, 36)
    cols = []                                                # (xl, yl, alpha) per vertex, as rows of a grid
    rows = []
    for s in (1, -1):
        hw = hull_hw(xs)
        rows.append([(x, s * (h_ - 0.6), 0.0) for x, h_ in zip(xs, hw)])
        rows.append([(x, s * (h_ + 1.2), 0.85 - 0.3 * (x < -20)) for x, h_ in zip(xs, hw)])
        rows.append([(x, s * (h_ + 3.2 + 0.03 * (53 - x)), 0.55) for x, h_ in zip(xs, hw)])
        rows.append([(x, s * (h_ + 6.5 + 0.07 * (53 - x)), 0.0) for x, h_ in zip(xs, hw)])
    ss = np.linspace(0.0, 300.0, 36)
    for yk, ak in ((-1.0, 0.0), (-0.45, 0.95), (0.45, 0.95), (1.0, 0.0)):
        rows.append([(-50.0 - s_, yk * (12.0 + 0.09 * s_), ak * (1.0 - s_ / 300.0) ** 1.2) for s_ in ss])
    vs, fs, al = [], [], []
    for g in range(3):
        base = len(vs)
        blk = rows[g * 4:g * 4 + 4]
        for r_ in blk:
            for (x, y, a) in r_:
                vs.append((x, y, 0.0))
                al.append(a)
        n = len(blk[0])
        for i in range(3):
            for j in range(n - 1):
                fs.append((base + i * n + j, base + i * n + j + 1, base + (i + 1) * n + j + 1, base + (i + 1) * n + j))
    ob = mesh_ob('wake', vs, fs)
    ob['keepmat'] = 1
    me = ob.data
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    al = np.array(al)
    ca.data.foreach_set('color', np.stack([np.ones_like(al)] * 3 + [al], 1).astype(np.float32).ravel())
    m = bpy.data.materials.new('wake')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb('#dfe5dc') + (1,)
    b.inputs['Roughness'].default_value = 0.9
    em = [k for k in ('Emission Color', 'Emission') if k in b.inputs][0]
    b.inputs[em].default_value = srgb('#cfd6cc') + (1,)
    if 'Emission Strength' in b.inputs:
        b.inputs['Emission Strength'].default_value = 0.3
    at = _n(nt, 'ShaderNodeAttribute', attribute_name='Col')
    geo = _n(nt, 'ShaderNodeNewGeometry')
    mp = _n(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.09, 0.3, 0.0)
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
    no = _n(nt, 'ShaderNodeTexNoise')
    no.inputs['Scale'].default_value = 1.0
    no.inputs['Detail'].default_value = 4.0
    nt.links.new(mp.outputs[0], no.inputs['Vector'])
    torn = _ramp(nt, no.outputs['Fac'], [(0.30, (0.0,) * 3), (0.50, (1.0,) * 3)])
    nt.links.new(_m(nt, 'MULTIPLY', torn, at.outputs['Alpha']), b.inputs['Alpha'])
    m.blend_method = 'BLEND'
    m.shadow_method = 'NONE'
    m.show_transparent_back = False
    me.materials.append(m)
    L = np.array(vs, dtype=np.float32)

    def upd(f):
        T = T0 + f / FPS
        X = ship_x(T) + L[:, 0]
        z = sea_h(X, L[:, 1], T, cell=WCELL) + (1.1 if CAMN == 's01_04' else 0.38)
        P = np.stack([X, L[:, 1], z], 1).astype(np.float32)
        me.vertices.foreach_set('co', P.ravel())
        me.update()
    FRAME_FNS.append(upd)


def weather():
    """smoke, spray and spindrift as soft camera-facing cards; sleet and spray haze as local volumes"""
    sm = softmat('s_smoke', '#2a2c30', 0.92, emit=0.03, edge=(0.22, 0.6))
    wind = Vector((-15.0, 1.2, 0.0))
    for k, top in enumerate(VI['funnel_tops']):
        tp = Vector(top) + Vector((0, 0, 0.6))
        card_stream(f'smoke{k}', sm, 34, FR, lambda f, tp=tp: ship_M(f) @ tp, wind + Vector((5.5, 0, 0.5)), 9.0, 1.5, 10.0, a0=0.7 if CAMN != 's01_04' else 0.5, stretch=1.35,
                    rise=2.6, seed=7 + k, jitter=0.9, fadein=60.0)
    sp = softmat('s_spray', '#e3e9e4', 0.55, emit=0.3, edge=(0.2, 0.62))
    bow = Vector((51.0, 0.0, DECK + 1.5))

    def buried(f):
        return bow_buried(max(0, min(N - 1, int(f))))

    def lanes(tag, sd, ys, xa, xb, n=7, a0=0.8, r=(2.0, 8.0)):
        """spindrift torn from the crests: each lane rides a primary crest west and re-forms on the next one"""
        for k, y0 in enumerate(ys):
            xs = np.linspace(xa, xb, 400)
            xc0 = float(xs[np.argmax(sea_h(xs, y0, T0))])

            def org(f, xc0=xc0, y0=y0):
                t = f / FPS
                x = xc0 - 13.9 * t
                while x < xa:
                    x += 110.0
                return (x, y0, float(sea_h(x, y0, T0 + t)) + 0.6)
            card_stream(f'{tag}{k}', sd, n, FR, org, (-17.0, 2.0, 0.3), 2.6, r[0], r[1], a0=a0, stretch=2.4, rise=0.8, seed=11 + k, jitter=1.5)
    if CAMN != 's01_04':
        for s in (1, -1):
            card_stream(f'bowspray{s}', sp, 12, FR, lambda f: ship_M(f) @ bow, (-13.0, s * 5.5, 2.4), 2.0, 2.0, 7.0, a0=0.5, stretch=1.4,
                        rise=1.5, seed=3 + s, jitter=2.2, on=buried)
        # sheets of spray off the forward turret and over the bridge while the deck drains
        card_stream('deckspray', sp, 10, FR, lambda f: ship_M(f) @ Vector((34.0, 0.0, DECK + 2.5)), (-11.0, 0.8, 1.2), 2.8, 2.5, 7.0, a0=0.18,
                    stretch=1.6, rise=1.0, seed=9, jitter=2.0, on=lambda f: buried(f - 14))
    sd = softmat('s_spin', '#dfe6e2', 0.34, emit=0.3, edge=(0.2, 0.64))
    if CAMN == 's01_01':
        # the burst where the stem goes in: a heavy white bloom thrown up and blown aft over the turret
        card_stream('bowburst', sp, 14, FR, lambda f: ship_M(f) @ Vector((52.5, 0.0, DECK + 0.5)), (-8.0, 0.4, 5.0), 1.7, 2.0, 7.0, a0=0.2,
                    stretch=1.3, rise=2.5, seed=21, jitter=3.0, on=lambda f: buried(f - 9))     # r4: thinner and 9 frames late, the green shows first
        lanes('spin', sd, (-52.0, -30.0, -66.0, -8.0, 24.0, 52.0), 60.0, 190.0)
    if CAMN == 's01_03':
        sx3 = ship_x(T0)
        lanes('spin', sd, (-44.0, -16.0, 14.0, 40.0, 72.0), sx3 + 75.0, sx3 + 330.0, n=6, a0=0.7, r=(2.5, 9.0))
        # sleet and spray whipping aft past the lens (the wind made visible)
        ss_ = softmat('s_sleet', '#e6ecea', 0.5, emit=0.35, edge=(0.12, 0.6))
        bz_ = VI['bridge'][2]
        for k, (y_, h_, sp_) in enumerate(((-6.6, 2.3, 21.0), (-2.4, 3.1, 24.0), (-9.0, 1.3, 19.0), (-5.0, 0.9, 26.0))):
            card_stream(f'sleet{k}', ss_, 7, FR, lambda f, y_=y_, h_=h_: ship_M(f) @ Vector((36.0, y_, bz_ + h_)), (-sp_, 0.6, -0.4), 1.0, 0.25, 0.7,
                        a0=0.55, stretch=5.0, rise=0.0, seed=40 + k, jitter=1.0, fadein=14.0)
    for o in bpy.data.objects:
        if o.name.startswith(('smoke', 'bowspray', 'deckspray', 'spin', 'wisp', 'bowburst', 'sleet')):
            o['soft'] = 1
    if NOVOL or CAMN == 's01_04':
        return
    ee.volumetric_start, ee.volumetric_end = 2.0, 3800.0
    sx = ship_x(T0)
    vol_box('haze', (sx - 3500, -1800, 0), (sx + 3500, 1900, 900), 0.00004, col=(0.62, 0.70, 0.80), aniso=0.5)
    # sleet curtains hanging from the cloud base, sliding west across the north wall (and one across the south)
    vol_box('sleet_n', (sx - 900, 620, 0), (sx + 1500, 1500, 950), 0.0009, col=(0.72, 0.78, 0.84), aniso=0.35, noise=(2.6, 0.38, 0.62), grad='top',
            drift=(-16.0, 0.0), frames=FR)
    vol_box('sleet_s', (sx - 2400, -1700, 0), (sx - 600, -700, 800), 0.0008, col=(0.70, 0.76, 0.82), aniso=0.35, noise=(2.2, 0.4, 0.62), grad='top',
            drift=(-14.0, 0.0), frames=FR)
    # r3 spume: a thin torn layer of blown spray lying on the sea and streaming west
    vol_box('spume', (sx - 500, -420, 0), (sx + 900, 420, 9), 0.0007, col=(0.80, 0.86, 0.86), aniso=0.4, noise=(7.0, 0.42, 0.66), grad='bottom',
            drift=(-17.0, 1.0), frames=FR)



# ------------------------------------------------------------------ s01_01: the bow goes under
def shot_s01_01():
    def camf(f):
        u = ease_io(f / (N - 1))
        T = T0 + f / FPS
        base = Vector((222.0, -86.0, 12.5))                  # r4: 2.5 m higher, over the near swell
        tgt = Vector((ship_x(T) + 22.0, 0.0, 15.0))
        view = (tgt - base).normalized()
        left = Vector((-view.y, view.x, 0.0)).normalized()
        p = base + left * (8.0 * u) + Vector((0, 0, 1.5 * u))
        roll = math.radians(1.0) * math.sin(2 * math.pi * f / FPS / 7.0 + 0.6)
        return p, tgt, 92.0, roll
    bake_cam(camf)
    camd.dof.use_dof = False
    # two men braced on the bridge wing (tiny at this distance: scale only)
    Mi = ship_M(N // 2).inverted()
    cl = Mi @ CAMP[N // 2]
    bz = VI['bridge'][2]
    for k, (x, y) in enumerate(((16.6, -4.6), (16.0, -2.9))):
        cell, flip, _ = pick('ep4_lookout', 90.0, (x, y, bz), cl)
        static_card(f'bridge{k}', 'ep4_lookout', cell, flip, (x, y, bz), 1.74, cl, parent=SHIP)
    # a giant petrel banking through the foreground on ones

    def path(f):
        u = f / (N - 1)
        return (150.0 + 62.0 * u, -118.0 + 70.0 * u, 12.5 + 3.5 * math.sin(u * 5.0) - 2.0 * u)
    bird('petrel', FR + [N], path, span=2.1, bank=lambda f: 0.5 * math.sin(f / (N - 1) * 5.0 + 1.0))


# ------------------------------------------------------------------ s01_03: the lookout in the lower fighting top
def shot_s01_03():
    """the lookout on the starboard wing of the flying bridge (the fighting top's own tub hid the bow: at 20 m up the
    far rim cuts off everything below 14 degrees, and the bow is at 24). Camera rides the ship: the horizon pitches."""
    bx, by, bz = VI['bridge']
    foot = Vector((16.3, -4.3, bz + 0.02))
    cam.parent = SHIP

    def camf(f):
        u = ease_io(f / (N - 1))
        p = Vector((13.25 + 0.3 * u, -3.95, bz + 1.92 - 0.04 * u))
        return p, Vector((50.0, 1.2, 5.6)), 35.0, 0.0
    bake_cam(camf, ship_M)
    camd.dof.use_dof = True
    camd.dof.focus_distance = 14.0
    camd.dof.aperture_fstop = 8.0
    cl = Vector(camf(N // 2)[0])
    cell, flip, a = pick('ep4_lookout', 90.0, foot, cl)
    LOG.append(f'lookout cell {cell} flip {flip} bearing {a:.0f} (back views only: >= 135)')
    # r3 (Ellis, Dec 7): he raises the binoculars. Braced (s180) to RAISE, then the back view with the glasses at his
    # eyes (pc3, Flow L_P3) to the cut: a 1-frame swap on the head-and-torso anchor, no breathing. Both cards carry a
    # wind flutter on the coat hem and the trouser legs, on ones.
    RAISE = 62
    a1 = static_card('lookout', 'ep4_lookout', cell, flip, foot, 1.74, cl, parent=SHIP)
    c2, flip2, a2_ = pick('ep4_lookout', 90.0, foot, cl, group='pc')
    LOG.append(f'lookout binocular cell {c2} flip {flip2} bearing {a2_:.0f}')
    a2 = static_card('lookout_b', 'ep4_lookout', c2, flip2, foot, 1.74, cl, parent=SHIP)
    for ob_, vis in ((a1, lambda f: f < RAISE), (a2, lambda f: f >= RAISE)):
        for f in (0, RAISE - 1, RAISE, N - 1):
            ob_.hide_render = not vis(f)
            ob_.keyframe_insert('hide_render', frame=f)
        for fc in ob_.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'
    SWAPS.add(RAISE)
    for ob_, hem, ph in ((a1, 0.50, 0.0), (a2, 0.47, 1.1)):
        bm = bmesh.new()
        bm.from_mesh(ob_.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=15, use_grid_fill=True)
        bm.to_mesh(ob_.data)
        bm.free()
        me = ob_.data
        P0 = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get('co', P0)
        P0 = P0.reshape(-1, 3).copy()
        u = (P0[:, 0] - P0[:, 0].min()) / (P0[:, 0].max() - P0[:, 0].min())
        v = P0[:, 2] / P0[:, 2].max()
        e = np.abs(2 * u - 1)
        wgt = np.exp(-((v - hem) / 0.075) ** 2) * (0.3 + 0.7 * e) + 0.38 * np.exp(-((v - 0.15) / 0.11) ** 2) * e

        def upd(f, me=me, P0=P0, wgt=wgt, u=u, v=v, ph=ph):
            t = f / FPS
            gust = 0.65 + 0.35 * math.sin(2 * math.pi * t / 2.3 + 0.8)
            P = P0.copy()
            P[:, 0] += 0.024 * gust * wgt * (np.sin(2 * math.pi * 2.9 * t - 9.0 * v + ph) + 0.5 * np.sin(2 * math.pi * 4.7 * t + 13.0 * u))
            P[:, 2] += 0.008 * gust * wgt * np.sin(2 * math.pi * 3.7 * t + 11.0 * u + ph)
            me.vertices.foreach_set('co', P.ravel())
            me.update()
        FRAME_FNS.append(upd)
    # the soft foreground: two signal halyards at the left edge, thrumming
    rm = surf('rope', '#8a7a5a', blot=0.0, facet=0.0)
    for k, (a_, b_) in enumerate((((14.75, -3.22, bz + 8.0), (14.9, -3.3, bz + 0.05)), ((15.5, -2.75, bz + 8.0), (15.75, -2.9, bz + 0.05)))):
        a_, b_ = Vector(a_), Vector(b_)
        ob = cyl(f'halyard{k}', (0, 0, 0), 0.007 + 0.002 * k, (b_ - a_).length, rm, n=5)
        ob.parent = SHIP
        ob.location = (a_ + b_) / 2 - Vector((0, 0, (b_ - a_).length / 2)) + Vector((0, 0, (b_ - a_).length / 2))
        ob.rotation_euler = (b_ - a_).to_track_quat('Z', 'Y').to_euler()
        e0 = ob.rotation_euler.copy()
        bake_vec(ob, 'rotation_euler', FR, [(e0.x + 0.004 * math.sin(f * 2.3 + k), e0.y + 0.004 * math.sin(f * 1.9 + 2 * k), e0.z) for f in FR], interp='LINEAR')
    sun.data.shadow_cascade_max_distance = 160.0


# ------------------------------------------------------------------ s01_04: the rise to the chart
def shot_s01_04():
    rise = float(os.environ.get('RISE', '6000'))

    def camf(f):
        t = f / (N - 1)
        u = 0.55 * (1.0 - (1.0 - t) ** 2) + 0.45 * t          # fast out, slow in (still creeping at the cut)
        T = T0 + f / FPS
        sx = ship_x(T)
        hd = math.radians(90.0 * (1.0 - smooth(min(1.0, t * 1.25))))      # heading east -> north (north up at the end)
        pt = math.radians(-9.0 + (-80.0 + 9.0) * u ** 0.85)
        fw = Vector((math.sin(hd) * math.cos(pt), math.cos(hd) * math.cos(pt), math.sin(pt)))
        d1 = rise / math.sin(math.radians(80.0))
        dist = 255.0 * (d1 / 255.0) ** u                     # exponential: the ship shrinks at an even rate
        tgt = Vector((sx + 30.0 * (1 - u) + 120.0 * u, 60.0 * u, 6.0 * (1 - u)))
        return tgt - fw * dist, tgt, 35.0, 0.0
    bake_cam(camf)
    camd.dof.use_dof = False
    wm = softmat('s_wisp', '#aeb9c2', 0.30, emit=0.25, edge=(0.15, 0.66))
    rr = random.Random(4)
    for k in range(14):
        ob = softcard(f'wisp_{k}', wm)
        ob['soft'] = 1
        f_ = rr.randint(10, int(N * 0.7))
        c = CAMP[f_].lerp(Vector((ship_x(T0 + f_ / FPS), 0, 0)), rr.uniform(0.25, 0.6)) + Vector((rr.uniform(-1, 1) * 0.35 * CAMP[f_].z + 120 * rr.uniform(-1, 1), rr.uniform(-1, 1) * 0.3 * CAMP[f_].z + 160 * rr.uniform(-1, 1), 0))
        r = rr.uniform(0.18, 0.4) * max(60.0, c.z)
        ob.scale = (r * 2.0, r, r)
        ob.color = (1, 1, 1, rr.uniform(0.5, 1.0))
        bake_vec(ob, 'location', [0, N - 1], [(c.x + 60, c.y, c.z), (c.x - 60 - 14.0 * N / FPS, c.y + 8, c.z)], interp='LINEAR')
    for k, (dx, dy) in enumerate(((60.0, -70.0), (20.0, -110.0))):
        bird(f'albatross{k}', FR + [N], lambda f, dx=dx, dy=dy: (ship_x(T0 + f / FPS) + dx + 0.4 * f, dy + 0.15 * f, 30.0 + 4 * math.sin(f / 30.0 + dx)),
             span=3.1, col='#e6e8e4')
    # the doorway to the EXPL map: the shore outlines in the last frame's camera space
    from bpy_extras.object_utils import world_to_camera_view
    sc.frame_set(N - 1)
    bpy.context.view_layer.update()
    xs = np.linspace(ship_x(T0) - 3500, ship_x(T0) + 4000, 151)      # r4: every 50 m (the shore has finer features now)
    outl = {}
    for nm, north in (('north', True), ('south', False)):
        X, Y = shore_xy(xs, north)
        outl[nm] = [[round(v, 4) for v in world_to_camera_view(sc, cam, Vector((float(x), float(y), 0.0)))[:2]] for x, y in zip(X, Y)]
    shipv = world_to_camera_view(sc, cam, Vector((ship_x(T0 + (N - 1) / FPS), 0, 0)))
    globals()['OUTLINE'] = dict(frame=N - 1, cam=[round(v, 1) for v in CAMP[N - 1]], lens=35.0, rise=rise, north=outl['north'], south=outl['south'],
                                ship=[round(shipv[0], 4), round(shipv[1], 4)], round='r4 (Dec 12): headlands re-spaced by hand, 151 points per shore', note='x right, y up, 0..1 of the frame (16:9)')
    LOG.append('outline cam %s ship %s' % (OUTLINE['cam'], OUTLINE['ship']))
    sc.frame_set(0)


# ================================================================== s01_02: the stokehold
def coal_heap(name, c, s, seed=1, m=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    rr = random.Random(seed)
    for v in bm.verts:
        k = 0.78 + 0.5 * rr.random()
        v.co = Vector((v.co.x * s[0] * k, v.co.y * s[1] * k, max(-0.02, v.co.z) * s[2] * (0.6 + 0.8 * rr.random())))
    ob = bm_ob(name, bm, m)
    ob.location = c
    return ob


def arch_plate(name, x, y, z, w, hr, d, m, uv=False, z0=None):
    """a plate in the y-z plane facing -x: a rectangle w x hr with a half-round top, d thick, its bottom edge at z0
    (default: centred so the rectangle's middle is at z)"""
    zb = z - hr / 2 if z0 is None else z0
    pts = [(-w / 2, zb), (w / 2, zb)] + [(w / 2 * math.cos(a), zb + hr + w / 2 * math.sin(a)) for a in [math.pi * k / 12 for k in range(13)]]
    n = len(pts)
    vs = [(x - d / 2, y + py, pz) for py, pz in pts] + [(x + d / 2, y + py, pz) for py, pz in pts]
    fs = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    ob = mesh_ob(name, vs, fs, m)
    if uv:
        uv_planar(ob, ('y', 'z'), 1.3, (0.5 - y * 1.3, 0.2))
    return ob


def flames(name, x, y, z, w, h, M, seed=0):
    """flat cut-paper flames in the fire mouth (as Ep 3's SH1): three layers of teeth, flickering on twos"""
    rr = random.Random(seed)
    for k, (key, hh, n) in enumerate((('fl_o', 1.0, 5), ('fl_y', 0.72, 4), ('fl_w', 0.4, 3))):
        vs, fs = [], []
        for i in range(n):
            y0 = -w / 2 + w * i / n
            y1 = y0 + w / n * 1.15
            ym = (y0 + y1) / 2 + rr.uniform(-0.04, 0.04)
            b0 = len(vs)
            vs += [(0, y0, 0), (0, y1, 0), (0, ym, h * hh * rr.uniform(0.6, 1.0))]
            fs.append((b0, b0 + 1, b0 + 2))
        ob = mesh_ob(f'{name}_{k}', vs, fs, M[key])
        ob.location = (x - 0.004 * k, y, z - 0.26)
        ph = rr.uniform(0, 6)
        bake(ob, 'scale', 2, FR, [0.82 + 0.26 * abs(math.sin((f - f % 2) * 0.55 + ph + k)) for f in FR], 'CONSTANT')


def build_stokehold():
    global ROOMROLL
    M = {}
    M['plate'] = surf('sh_plate', '#2a2622', rough=0.5, blot=0.2, spec=0.35, joints={'axis': 'y', 'every': 1.2}, facet=0.06)
    M['iron'] = surf('sh_iron', '#2e2b29', rough=0.55, blot=0.2, streak=0.25, grime=0.3, spec=0.3)
    M['boiler'] = surf('sh_boiler', '#3a3431', rough=0.5, blot=0.22, streak=0.3, spec=0.35)
    M['door'] = surf('sh_door', '#1f1c1a', rough=0.4, blot=0.15, spec=0.5)
    M['frame'] = surf('sh_frame', '#4a3a30', rough=0.5, blot=0.2, spec=0.3)
    M['brass'] = surf('sh_brass', '#a07a34', rough=0.3, blot=0.08, spec=0.6)
    M['coal'] = surf('sh_coal', '#0e0e10', rough=0.35, blot=0.3, spec=0.6, facet=0.25)
    M['ash'] = surf('sh_ash', '#5a5048', blot=0.2)
    M['ember'] = img_mat('sh_ember', os.path.join(ROOT, 'ep3', 'blender', 'assets', 'ch45_ember_field.png'), emit=3.0)
    M['glow'] = emat('sh_glow', '#ff7a1e', 5.0)
    M['fl_o'] = emat('sh_fl_o', '#f0661a', 4.0)
    M['fl_y'] = emat('sh_fl_y', '#ffb02e', 6.0)
    M['fl_w'] = emat('sh_fl_w', '#ffe9a0', 8.0)
    M['lamp'] = emat('sh_lamp', '#ffd9a0', 6.0)
    box('sh_floor', (-0.1, 7.0, -0.05), (5.0, 18.5, 0.1), M['plate'])
    box('sh_ceil', (-0.1, 7.0, 4.25), (5.0, 18.5, 0.1), M['iron'])
    box('sh_wall_b', (2.45, 7.0, 2.1), (0.3, 18.5, 4.3), M['iron'])           # behind the boiler fronts
    box('sh_wall_far', (-0.1, 16.1, 2.1), (5.0, 0.2, 4.3), M['iron'])
    box('sh_wall_near', (-0.1, -2.1, 2.1), (5.0, 0.2, 4.3), M['iron'])
    # the bunker bulkhead with three bunker doors spilling coal
    for k, (y0, y1) in enumerate(((-2.0, 1.2), (2.4, 6.4), (7.6, 11.4), (12.6, 16.0))):
        box(f'sh_bunk{k}', (-2.5, (y0 + y1) / 2, 2.1), (0.2, y1 - y0, 4.3), M['iron'])
    for k, yc in enumerate((1.8, 7.0, 12.0)):
        box(f'sh_bunk_top{k}', (-2.5, yc, 3.1), (0.2, 1.3, 2.3), M['iron'])
        box(f'sh_bunk_dark{k}', (-2.9, yc, 1.0), (0.3, 1.4, 2.0), M['coal'])
        coal_heap(f'sh_heap{k}', (-1.95, yc, 0.0), (0.95, 1.25, 0.85), seed=k + 2, m=M['coal'])
    for k in range(9):                                                            # deck beams and a steam pipe overhead
        box(f'sh_beam{k}', (-0.1, -1.6 + k * 2.1, 4.05), (5.0, 0.16, 0.3), M['iron'])
    p = cyl('sh_pipe', (0, 0, 0), 0.11, 18.0, M['boiler'], n=8)
    p.rotation_euler = (math.pi / 2, 0, 0)
    p.location = (1.2, 7.0, 3.72)
    DOORS = []
    for b, yc in enumerate((2.6, 7.4, 12.2)):
        d = cyl(f'sh_boiler{b}', (0, 0, 0), 2.05, 0.5, M['boiler'], n=28)
        d.rotation_euler = (0, math.pi / 2, 0)
        d.location = (2.2, yc, 2.2)
        r = cyl(f'sh_ring{b}', (0, 0, 0), 2.13, 0.16, M['iron'], n=28)
        r.rotation_euler = (0, math.pi / 2, 0)
        r.location = (2.02, yc, 2.2)
        for i in range(26):                                                       # the rivet ring
            a = 2 * math.pi * i / 26
            box(f'sh_riv{b}_{i}', (1.93, yc + 1.92 * math.cos(a), 2.2 + 1.92 * math.sin(a)), (0.05, 0.07, 0.07), M['iron'])
        for i, dy in enumerate((-1.0, 0.0, 1.0)):
            y = yc + dy
            arch_plate(f'sh_fr{b}{i}', 1.90, y, 0.72, 0.86, 0.42, 0.14, M['frame'])          # the cast frame
            arch_plate(f'sh_mouth{b}{i}', 1.905, y, 0.74, 0.62, 0.30, 0.02, M['ember'], uv=True)   # the fire bed behind
            flames(f'sh_flame{b}{i}', 1.89, y, 0.74, 0.56, 0.5, M, seed=b * 3 + i)
            for k_ in range(9):                                                       # rivets round the frame
                a_ = math.pi * k_ / 8
                box(f'sh_frv{b}{i}{k_}', (1.82, y + 0.39 * math.cos(a_), 1.16 + 0.39 * math.sin(a_)), (0.03, 0.04, 0.04), M['iron'])
            box(f'sh_ashpit{b}{i}', (1.94, y, 0.36), (0.08, 0.6, 0.26), M['door'])
            box(f'sh_ashglow{b}{i}', (1.895, y, 0.36), (0.01, 0.36, 0.05), M['glow'])
            leaf = arch_plate(f'sh_leaf{b}{i}', 0.0, 0.34, 0.0, 0.68, 0.34, 0.05, M['door'], z0=-0.26)
            piv = link(bpy.data.objects.new(f'sh_piv{b}{i}', None))
            piv.location = (1.80, y - 0.34, 1.0)
            leaf.parent = piv
            box(f'sh_slot{b}{i}', (0, 0, 0), (0.012, 0.3, 0.035), M['glow']).parent = leaf
            bpy.data.objects[f'sh_slot{b}{i}'].location = (-0.03, 0.34, -0.12)
            L = area(f'sh_fire{b}{i}', (1.8, y, 1.0), (0, math.pi / 2, 0), 0.5, 20, (1.0, 0.56, 0.2))
            DOORS.append((piv, L, y))
        for zr in (1.72, 2.95):
            for i in range(22):
                box(f'sh_seam{b}_{int(zr * 10)}_{i}', (1.93, yc - 1.75 + i * 3.5 / 21, zr), (0.04, 0.06, 0.06), M['iron'])
        # the smokebox doors above, a gauge and a brass plate
        for i, dy in enumerate((-1.0, 0.0, 1.0)):
            s = cyl(f'sh_sb{b}{i}', (0, 0, 0), 0.36, 0.08, M['door'], n=12)
            s.rotation_euler = (0, math.pi / 2, 0)
            s.location = (1.9, yc + dy, 2.75)
        g = cyl(f'sh_gauge{b}', (0, 0, 0), 0.16, 0.06, M['brass'], n=14)
        g.rotation_euler = (0, math.pi / 2, 0)
        g.location = (1.9, yc, 3.55)
    world = bpy.data.worlds.new('w02')
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.02, 0.03, 0.06, 1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
    sun.data.energy = 0.0
    # the ship's roll and pitch at this moment: the room stays level, the camera rolls 40 % the other way, loose and
    # hanging things move by the full roll
    ROOMROLL = [ship_pose(T0 + f / FPS)[3] for f in FR]
    # ---- r3: the room filled in (Ep 3's SH1 is the bar): pipe runs with flanges, stop valves, gauges and gauge
    # glasses, columns, a grating and ladder and a lit door at the far end, swinging caged lamps, coal dust in the air
    M['lag'] = surf('sh_lag', '#6f675a', rough=0.8, blot=0.25, streak=0.2)
    M['dial'] = emat('sh_dial', '#e9dfc4', 0.5)
    M['glass'] = emat('sh_glass', '#bfe6cf', 0.6)
    M['far'] = emat('sh_far', '#c8601c', 0.8)

    def pipe_y(nm, x, z, r, m, y0=-2.0, y1=16.0, fl=2.4):
        p_ = cyl(nm, (0, 0, 0), r, y1 - y0, m, n=10)
        p_.rotation_euler = (math.pi / 2, 0, 0)
        p_.location = (x, (y0 + y1) / 2, z)
        k_, y = 0, y0 + 0.7
        while y < y1:
            f_ = cyl(f'{nm}_fl{k_}', (0, 0, 0), r * 1.45, 0.07, M['iron'], n=10)
            f_.rotation_euler = (math.pi / 2, 0, 0)
            f_.location = (x, y, z)
            y += fl
            k_ += 1
    pipe_y('sh_main', 0.35, 3.62, 0.21, M['lag'], fl=1.9)
    pipe_y('sh_feed', -1.3, 3.8, 0.07, M['boiler'], fl=3.1)
    pipe_y('sh_aux', 1.75, 3.9, 0.09, M['boiler'], fl=2.7)
    for k, yv in enumerate((0.25, 5.0, 9.8, 14.6)):
        cyl(f'sh_down{k}', (2.05, yv, 0.3), 0.08, 3.5, M['boiler'], n=10)
        box(f'sh_valve{k}', (2.0, yv, 1.45), (0.2, 0.22, 0.26), M['iron'])
        w_ = cyl(f'sh_wheel{k}', (0, 0, 0), 0.17, 0.03, M['brass'], n=14)
        w_.rotation_euler = (0, math.pi / 2, 0)
        w_.location = (1.84, yv, 1.45)
        for zz in (0.7, 2.6, 3.3):
            box(f'sh_clamp{k}{zz}', (2.05, yv, zz), (0.2, 0.2, 0.05), M['iron'])
    for b, yc in enumerate((2.6, 7.4, 12.2)):
        d_ = cyl(f'sh_dial{b}', (0, 0, 0), 0.125, 0.02, M['dial'], n=14)
        d_.rotation_euler = (0, math.pi / 2, 0)
        d_.location = (1.862, yc, 3.55)
        box(f'sh_needle{b}', (1.848, yc + 0.03, 3.58), (0.006, 0.014, 0.1), M['door'])
        for sgn in (-1, 1):
            y = yc + sgn * 0.62
            box(f'sh_gg{b}{sgn}', (1.88, y, 3.3), (0.03, 0.035, 0.42), M['glass'])
            for zz in (3.06, 3.54):
                box(f'sh_ggf{b}{sgn}{zz}', (1.88, y, zz), (0.07, 0.08, 0.06), M['brass'])
            g2 = cyl(f'sh_g2{b}{sgn}', (0, 0, 0), 0.085, 0.05, M['brass'], n=12)
            g2.rotation_euler = (0, math.pi / 2, 0)
            g2.location = (1.9, yc + sgn * 1.25, 3.4)
            d2 = cyl(f'sh_d2{b}{sgn}', (0, 0, 0), 0.065, 0.012, M['dial'], n=12)
            d2.rotation_euler = (0, math.pi / 2, 0)
            d2.location = (1.868, yc + sgn * 1.25, 3.4)
    for k, yv in enumerate((4.3, 9.3)):
        box(f'sh_col{k}', (-1.55, yv, 2.1), (0.16, 0.2, 4.2), M['iron'])
        for zz in (0.06, 3.85):
            box(f'sh_colf{k}{zz}', (-1.55, yv, zz), (0.34, 0.38, 0.1), M['iron'])
        for i in range(10):
            box(f'sh_colr{k}{i}', (-1.46, yv, 0.3 + i * 0.4), (0.03, 0.05, 0.05), M['iron'])
    box('sh_grat', (0.2, 15.25, 3.0), (3.6, 1.5, 0.05), M['iron'])
    for k in range(8):
        box(f'sh_grail{k}', (-1.5 + k * 0.5, 14.5, 3.45), (0.03, 0.03, 0.9), M['iron'])
    box('sh_grailtop', (0.2, 14.5, 3.9), (3.6, 0.04, 0.04), M['iron'])
    for xx in (-1.3, -0.85):
        box(f'sh_lad{xx}', (xx, 14.46, 1.5), (0.04, 0.04, 3.0), M['iron'])
    for i in range(10):
        box(f'sh_rung{i}', (-1.075, 14.46, 0.25 + i * 0.29), (0.45, 0.025, 0.025), M['iron'])
    box('sh_fardoor', (1.15, 15.97, 1.0), (0.72, 0.04, 1.8), M['far'])       # the next stokehold's fires through the door
    for xx in (0.74, 1.56):
        box(f'sh_fardf{xx}', (xx, 15.94, 1.0), (0.1, 0.1, 2.0), M['iron'])
    box('sh_fardt', (1.15, 15.94, 1.95), (0.92, 0.1, 0.1), M['iron'])
    fl_ = area('sh_farL', (1.15, 15.7, 1.1), (math.radians(90), 0, 0), 0.7, 55, (1.0, 0.5, 0.2), sz2=1.6)
    for k, yv in enumerate((4.6, 10.4)):                                       # caged lamps swinging with the roll
        hp = link(bpy.data.objects.new(f'sh_hlamp_piv{k}', None))
        hp.location = (-0.45, yv, 4.0)
        rod = cyl(f'sh_hrod{k}', (0, 0, 0), 0.012, 0.7, M['door'], n=5)
        rod.parent = hp
        rod.location = (0, 0, -0.35)
        lb = box(f'sh_hbulb{k}', (0, 0, 0), (0.1, 0.1, 0.15), M['lamp'])
        lb.parent = hp
        lb.location = (0, 0, -0.78)
        for i, zz in enumerate((-0.69, -0.87)):
            cg = cyl(f'sh_hcage{k}{i}', (0, 0, 0), 0.09, 0.015, M['brass'], n=10)
            cg.parent = hp
            cg.location = (0, 0, zz)
        hl = bpy.data.lights.new(f'sh_hlampL{k}', 'POINT')
        hl.energy, hl.color, hl.shadow_soft_size = 9, (1.0, 0.8, 0.55), 0.06
        ho = link(bpy.data.objects.new(f'sh_hlampL{k}', hl))
        ho.parent = hp
        ho.location = (0, 0, -0.95)
        bake(hp, 'rotation_euler', 1, FR, [-ROOMROLL[f] * 1.15 for f in FR], 'LINEAR')
    for k, (xx, yy) in enumerate(((-1.9, 3.3), (-1.75, 8.6), (1.55, 5.0))):   # ash buckets
        cyl(f'sh_bucket{k}', (xx, yy, 0.0), 0.15, 0.34, M['iron'], n=10, r2=0.12)
    # ---- the stokers: three drawings, three cycles, never in sync
    for nm_, cells in (('ep4_stoker_s', ('pa1', 'pa2', 'pa3', 'pb1', 'pb2', 'pb3')), ('stoker98', ('pb1', 'pb2', 'pb3'))):
        for c in cells:
            hip_anchor(nm_, c)
    men = [  # name, set, group, height, foot, door index, period, f0
        ('A', 'ep4_stoker_s', 'pa', 1.446, Vector((0.72, 3.05, 0.0)), 2, 46, 9.3),
        ('B', 'ep4_stoker_s', 'pb', 1.446 * 770 / 857, Vector((0.80, 7.05, 0.0)), 4, 55, 21.0),
        ('C', 'stoker98', 'pb', 1.70, Vector((0.92, 10.85, 0.0)), 6, 62, 46.1)]
    openf = {i: [0.0] * N for i in range(len(DOORS))}
    lumpm = M['coal']
    for (tag, sname, grp, hgt, foot, di, per, f0) in men:
        cd = Card('stoker' + tag, height=hgt, breath=(0.0, 3.2), seed=ord(tag))
        last = None
        dy = DOORS[di][2]
        throws = []
        for f in FR:
            fq = f - f % 2
            u = ((fq - f0) / per) % 1.0
            cell = grp + ('1' if (u < 0.42 or u >= 0.92) else '2' if u < 0.62 else '3')
            # stoker C staggers one small step downhill and back as the roll peaks (he has boots; the others stay planted)
            off = Vector((0, 0, 0))
            if tag == 'C':
                off = Vector((0.0, -0.22 * smooth((ROOMROLL[fq] / ROLL - 0.55) / 0.35), 0.0))
            cd.set(f, sname, cell, False, foot + off)
            if last is not None and cell != last:
                SWAPS.add(f)
                if cell.endswith('3'):
                    throws.append(f)
            last = cell
            uo = ((f - f0) / per) % 1.0
            o = smooth((uo - 0.44) / 0.1) if uo < 0.9 else 1.0 - smooth((uo - 0.93) / 0.06)
            openf[di][f] = o
        for k, ft in enumerate(throws):                                          # the thrown coal: 5 lumps on an arc
            for j in range(5):
                lp = box(f'sh_lump{tag}{k}{j}', (0, 0, -5), (0.07, 0.06, 0.05), lumpm)
                a = foot + Vector((0.78, 0.05 * j - 0.1, 0.98 + 0.03 * j))
                b_ = Vector((1.98, dy + 0.06 * (j - 2), 1.0 + 0.04 * (j - 2)))
                locs = []
                for f in FR:
                    t = (f - ft - j * 0.4) / 5.0
                    locs.append(tuple(a.lerp(b_, t) + Vector((0, 0, 0.22 * 4 * t * (1 - t)))) if 0.0 <= t <= 1.0 else (0, 0, -5))
                bake_vec(lp, 'location', FR, locs, interp='LINEAR')
        # a coal ridge on the camera side of each man (the new stokers are drawn barefoot)
        # (r3: the ridge lies square across the lens's line to his feet and stands high enough to cover them)
        cdir = (Vector((-1.75, -0.35, 0.0)) - foot).normalized()
        side = Vector((-cdir.y, cdir.x, 0.0))
        for j, (off_, hz) in enumerate(((0.0, 0.5 if tag != 'C' else 0.28), (0.5, 0.42 if tag != 'C' else 0.2), (-0.5, 0.42 if tag != 'C' else 0.2))):
            rg = coal_heap(f'sh_ridge{tag}{j}', tuple(foot + cdir * 0.52 + side * off_), (0.3, 0.5, hz), seed=ord(tag) + j, m=M['coal'])
            rg.rotation_euler = (0, 0, math.atan2(cdir.y, cdir.x))
        coal_heap(f'sh_pile{tag}', (foot.x + 0.75, foot.y - 0.1, 0.0), (0.42, 0.45, 0.22), seed=ord(tag) + 5, m=M['coal'])
    for i, (piv, L, y) in enumerate(DOORS):
        o = openf[i]
        bake(piv, 'rotation_euler', 2, FR, [math.radians(4.0 + 104.0 * v) for v in o], 'LINEAR')
        fl = [(18.0 + 380.0 * v) * (1.0 + 0.3 * smooth((v - 0.2) / 0.3) * (0.6 + 0.4 * math.sin(f * 1.7 + i))) for f, v in enumerate(o)]
        bake(L.data, 'energy', 0, FR, fl, 'LINEAR')
    # the water tender at the far end with a lamp
    tend = Card('tender', height=1.70, breath=(0.0, 3.2), seed=5)
    for f in FR:
        tend.set(f, 'stoker98', 's155', True, Vector((0.25, 14.3, 0.0)))
    box('sh_tlamp', (0.62, 14.25, 1.25), (0.09, 0.09, 0.14), M['lamp'])
    pl = bpy.data.lights.new('sh_tlampL', 'POINT')
    pl.energy, pl.color, pl.shadow_soft_size = 14, (1.0, 0.78, 0.5), 0.05
    link(bpy.data.objects.new('sh_tlampL', pl)).location = (0.55, 14.1, 1.3)
    # a cool shaft from the ventilator trunk at the far end, and the faintest cold fill from the bunker side
    vs = bpy.data.lights.new('sh_vent', 'SPOT')
    vs.energy, vs.color, vs.spot_size, vs.spot_blend, vs.shadow_soft_size = 900, (0.55, 0.7, 1.0), math.radians(34), 0.5, 0.15
    vo = link(bpy.data.objects.new('sh_vent', vs))
    vo.location = (-0.6, 13.2, 4.15)
    vo.rotation_euler = (math.radians(-8), 0, 0)
    box('sh_trunk', (-0.6, 13.2, 4.1), (0.9, 0.9, 0.25), M['iron'])
    area('sh_fill', (-1.6, 1.0, 3.4), (0, math.radians(-40), 0), 2.0, 9, (0.5, 0.62, 1.0))
    for k, yb in enumerate((3.0, 7.4, 11.8)):                                    # the fire's bounce off the plates and the bulkhead onto the fronts
        area(f'sh_bounce{k}', (-0.6, yb, 0.5), (0, math.radians(-70), 0), 2.6, 20, (1.0, 0.5, 0.2))
    # loose coal sliding across the plates with the roll (on ones), and the hanging slice bar at the left edge
    for k in range(8):
        x0, y0 = R.uniform(-0.9, 0.2), R.uniform(0.6, 9.0)
        lp = coal_heap(f'sh_loose{k}', (x0, y0, 0.0), (0.09, 0.08, 0.07), seed=30 + k, m=M['coal'])
        bake_vec(lp, 'location', FR, [(x0 - 0.9 * ROOMROLL[f] / ROLL * (0.5 + 0.5 * (k % 3) / 2.0), y0 + 0.05 * math.sin(f / 9.0 + k), 0.0) for f in FR], interp='LINEAR')
    bar = cyl('sh_slice', (0, 0, -2.3), 0.016, 1.7, M['door'], n=6)
    hk = link(bpy.data.objects.new('sh_slice_piv', None))
    hk.location = (-1.62, 0.9, 3.55)
    bar.parent = hk
    bar.location = (0, 0, -0.85)
    bake(hk, 'rotation_euler', 1, FR, [-ROOMROLL[f] * 1.0 for f in FR], 'LINEAR')
    box('sh_doorframe', (-2.25, 0.35, 2.1), (0.3, 0.3, 4.3), M['iron'])           # the bunker door frame at the left edge
    lmp = bpy.data.lights.new('sh_bulk', 'POINT')
    lmp.energy, lmp.color, lmp.shadow_soft_size = 10, (1.0, 0.8, 0.55), 0.06
    link(bpy.data.objects.new('sh_bulk', lmp)).location = (-2.2, 5.0, 3.2)
    box('sh_bulkb', (-2.36, 5.0, 3.2), (0.08, 0.12, 0.18), M['lamp'])
    if not NOVOL:
        ee.volumetric_start, ee.volumetric_end = 0.1, 22.0
        vol_box('sh_haze', (-2.5, -2.0, 0.0), (2.3, 16.0, 4.2), 0.013, col=(1.0, 0.86, 0.7), aniso=0.45)
        vol_box('sh_dustlow', (-2.4, -2.0, 0.0), (2.2, 16.0, 1.5), 0.02, col=(1.0, 0.8, 0.6), aniso=0.45, noise=(3.0, 0.34, 0.7), grad='bottom',
                drift=(0.0, 0.12), frames=FR)

    def camf(f):
        u = ease_io(f / (N - 1))
        p = Vector((-1.75, -0.6 + 0.5 * u, 1.25))
        return p, Vector((1.6, 6.6, 1.25)), 33.0, -0.4 * ROOMROLL[f]
    bake_cam(camf)
    camd.dof.use_dof = True
    camd.dof.focus_distance = 5.0
    camd.dof.aperture_fstop = 2.8
    # coal dust hanging in the door light: slow soft wisps (never points: they would sparkle)
    wd = softmat('sh_dust', '#b8763a', 0.17, emit=0.5, edge=(0.1, 0.66))
    for k in range(12):
        ob = softcard(f'sh_dustw{k}', wd)
        ob['soft'] = 1
        x0, y0, z0 = R.uniform(0.0, 1.5), R.uniform(1.0, 12.5), R.uniform(0.5, 2.3)
        r_ = R.uniform(0.5, 1.1)
        ob.scale = (r_ * 1.5, r_, r_)
        ob.color = (1, 1, 1, R.uniform(0.5, 1.0))
        vy, vz = R.uniform(-0.12, 0.12), R.uniform(0.02, 0.08)
        bake_vec(ob, 'location', [0, N - 1], [(x0, y0, z0), (x0 - 0.3, y0 + vy * N / FPS, z0 + vz * N / FPS)], interp='LINEAR')
    for c in CARDS:
        c.realise(cam_at)
    for m in bpy.data.materials:                                                   # cards dimmed as Ep 3's SH1: lit by the doors
        if m.name.startswith('card_') and m.use_nodes:
            for n_ in m.node_tree.nodes:
                if n_.type == 'EMISSION':
                    n_.inputs['Strength'].default_value = 0.07


# ================================================================== run
if EXT:
    build_exterior()
    globals()['shot_' + CAMN]()
else:
    build_stokehold()
if os.environ.get('TOP') and EXT:
    # the orientation audit: a top-down orthographic view with a red arrow along the ship's travel, a blue one along the
    # wind (smoke, spray and flag must lie that way) and a yellow cone at the shot's camera
    fa = int(os.environ.get('TOPF', N // 2))
    cp = CAMP[fa].copy()
    cam.parent = None
    cam.animation_data_clear()
    camd.animation_data_clear()
    camd.type = 'ORTHO'
    camd.ortho_scale = float(os.environ.get('TOP'))
    camd.dof.use_dof = False
    sxm = ship_x(T0 + fa / FPS)
    cam.location = (sxm + 40.0, 0.0, 2500.0)
    cam.rotation_euler = (0, 0, 0)
    for nm_, a_, b_, hexc in (('travel', (sxm + 60, 0, 40), (sxm + 110, 0, 40), '#ff2020'), ('wind', (sxm + 110, 30, 40), (sxm + 60, 33, 40), '#2060ff'),
                              ('lens', tuple(cp), tuple(cp.lerp(Vector((sxm, 0, 10)), 0.25)), '#ffd020')):
        a_, b_ = Vector(a_), Vector(b_)
        ar = cyl('aud_' + nm_, (0, 0, 0), 5.0, (b_ - a_).length, emat('aud_' + nm_, hexc, 2.0), n=3, r2=0.3)
        ar.location = (a_ + b_) / 2 + Vector((0, 0, 60))
        ar.rotation_euler = (b_ - a_).to_track_quat('Z', 'Y').to_euler()
VK['face_camera'](cam)
if GREY:
    grey_all()
print('SET01', CAMN, 'frames', N, 'objects', len(bpy.data.objects), 'T0', T0, flush=True)
for l in LOG:
    print('SET01 LOG', l, flush=True)

lv = bpy.app.driver_namespace.get('look_v2')
if lv and os.environ.get('LOOK_V2'):
    sw = ['cardlight', 'levels', 'rim', 'contact', 'grade', 'key']
    try:
        lv['enable'](sw, mood='day' if EXT else 'interior')
    except Exception as e:
        print('SET01 look_v2 enable failed', e, flush=True)

if CAMN == 's01_04' and not GREY:
    # r3: the grade eases toward the EXPL map's palette over the last 40 frames (teal water, slate land, cream
    # lights), 28 % at the cut, so the strait is already half a chart when the map takes over
    sc.use_nodes = True
    ct = sc.node_tree
    comp = [n_ for n_ in ct.nodes if n_.type == 'COMPOSITE'][0]
    src = comp.inputs[0].links[0].from_socket if comp.inputs[0].links else ct.nodes.new('CompositorNodeRLayers').outputs[0]
    bw = ct.nodes.new('CompositorNodeRGBToBW')
    ct.links.new(src, bw.inputs[0])
    cr = ct.nodes.new('CompositorNodeValToRGB')
    el = cr.color_ramp.elements
    el[0].position, el[0].color = 0.0, srgb('#12303a') + (1,)
    el[1].position, el[1].color = 1.0, srgb('#f1e8d2') + (1,)
    for p_, h_ in ((0.25, '#2d6670'), (0.5, '#6f9a94'), (0.75, '#c9d2bd')):
        e_ = el.new(p_)
        e_.color = srgb(h_) + (1,)
    ct.links.new(bw.outputs[0], cr.inputs[0])
    mx = ct.nodes.new('CompositorNodeMixRGB')
    mx.name = 'map_ease'
    ct.links.new(src, mx.inputs[1])
    ct.links.new(cr.outputs[0], mx.inputs[2])
    ct.links.new(mx.outputs[0], comp.inputs[0])
    bake(ct, 'nodes["map_ease"].inputs[0].default_value', 0, FR, [0.28 * smooth((f - (N - 41)) / 40.0) for f in FR], 'LINEAR')

os.makedirs(OUT, exist_ok=True)
base_samples = ee.taa_render_samples


def render_frame(f, path):
    for fn in FRAME_FNS:
        fn(f)
    sc.frame_set(f)
    ee.taa_render_samples = 48 if (MODE == 'move' and f in SWAPS) else base_samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


if MODE == 'still':
    fr = os.environ.get('FRAMES')
    fl = [int(x) for x in fr.split(',')] if fr else [ED['H'], N - ED['H'] - 1]
    for f in fl:
        render_frame(f, os.path.join(OUT, f'set01_{CAMN}_f{f:03d}.png'))
else:
    d = os.path.join(OUT, CAMN)
    os.makedirs(d, exist_ok=True)
    step = int(os.environ.get('STEP', '1'))
    f_a, f_b = [int(x) for x in os.environ.get('RANGE', f'0,{N}').split(',')]
    t0 = time.time()
    for f in range(f_a, f_b, step):
        p = os.path.join(d, f'{f:04d}.png')
        if os.path.exists(p) and not os.environ.get('FORCE'):
            continue
        render_frame(f, p)
    print('SET01 move done', CAMN, round(time.time() - t0), 's', flush=True)
if CAMN == 's01_04' and 'OUTLINE' in globals():
    json.dump(OUTLINE, open(os.path.join(OUT, 'set01_s01_04_outline.json'), 'w'))
