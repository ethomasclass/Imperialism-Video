# Ep 2 3D map swings, in the look of Ep 1's map shots (ep1/blender/mapshots.py: smooth vertex-coloured relief, cream
# land, slate-teal sea floor under a translucent water block, a model on the dark desk), on the relief baked by
# map_ep2_bake.py (the Caribbean to the Philippines in one piece, a finer Luzon tile for the dive).
#   manila  #10, ch 7 "The war between the United States and Spain ... in a single morning": over Cuba (coral), the
#           camera lifts and swings west across the Pacific; the Philippines light coral on "Philippines"; the dive to
#           Manila Bay at dawn; the American squadron (teal) comes in past Corregidor; Spain's ships (ochre) off Cavite
#           go dark one by one on "in a single morning". (The MAY 1, 1898 tag and place names are laid on in 2D by
#           ep2/tools/ex_manila.py in the main repo, from the anchors this script writes.)
#   phil    #16, ch 11 "And the Philippines ... into guarded camps": the same swing, slower and quieter, the Philippines
#           coral from the start, down over central Luzon into a soft haze (the cut to the guarded town, map_ep2_town.py).
#   blender -b --python ep2/blender/map_ep2.py -- <out_dir> [scale%] <mode>
#   env FRAMES="a:b:step" or "f1,f2,..." (default all), SAMPLES (default 16), ANCHORS=1 (only write anchors.json),
#   GEO_DIR (default: the main repo's ep2/build/maps3d)
# Frames: <out_dir>/NNNN.png, frame 0 = the shot's first frame; shot.json carries the chapter time of frame 0.
import bpy, bmesh, json, math, os, sys, time
from array import array
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = 'C:/15minhistorystyle/projects/American_Imperialism'
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(MAIN, 'ep2', 'build', 'ex_manila', 'f3d')
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = argv[2] if len(argv) > 2 else 'manila'
SAMPLES = int(os.environ.get('SAMPLES', 16))
GEO = os.environ.get('GEO_DIR', os.path.join(MAIN, 'ep2', 'build', 'maps3d'))
AUDIO = os.path.join(MAIN, 'ep2', 'public', 'audio')
FPS = 30


# ---------------------------------------------------------------- narration time, easing, splines
_WS = {}


def wt(stem, phrase, end=False):
    if stem not in _WS:
        _WS[stem] = json.load(open(os.path.join(AUDIO, stem + '.words.json'), encoding='utf-8'))['words']
    ws = _WS[stem]
    nm = lambda w: ''.join(ch for ch in w.lower() if ch.isalnum() or ch in "'")
    p = [nm(x) for x in phrase.split()]
    for i in range(len(ws) - len(p) + 1):
        if [nm(w['w']) for w in ws[i:i + len(p)]] == p:
            return ws[i + len(p) - 1]['e'] if end else ws[i]['s']
    raise KeyError(phrase)


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def step12(t):
    return math.floor(t * 12 + 1e-4) / 12


def mix(a, b, u):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u


class Spline:
    """monotone cubic through (t, v) keys (Fritsch-Carlson): no overshoot, no stops at the inner keys"""

    def __init__(self, keys):
        self.t = [k[0] for k in keys]
        self.v = [k[1] for k in keys]
        n = len(keys)
        d = [(self.v[i + 1] - self.v[i]) / (self.t[i + 1] - self.t[i]) for i in range(n - 1)]
        m = [0.0] * n
        for i in range(1, n - 1):
            m[i] = 0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2
        m[0], m[-1] = 0.0, 0.0                                   # ease in and out at the ends
        for i in range(n - 1):
            if d[i] == 0:
                m[i] = m[i + 1] = 0.0
                continue
            a, b = m[i] / d[i], m[i + 1] / d[i]
            s = a * a + b * b
            if s > 9:
                k = 3 / math.sqrt(s)
                m[i], m[i + 1] = k * a * d[i], k * b * d[i]
        self.m = m

    def __call__(self, t):
        T, V, M = self.t, self.v, self.m
        if t <= T[0]:
            return V[0]
        if t >= T[-1]:
            return V[-1]
        i = max(k for k in range(len(T) - 1) if T[k] <= t)
        h = T[i + 1] - T[i]
        u = (t - T[i]) / h
        h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
        return h00 * V[i] + h10 * h * M[i] + h01 * V[i + 1] + h11 * h * M[i + 1]


def lin(hx):
    hx = hx.lstrip('#')
    c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c]


def rgba(hx):
    return tuple(lin(hx)) + (1.0,)


# ---------------------------------------------------------------- scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
SPEC = 'Specular IOR Level' if bpy.app.version >= (4, 0, 0) else 'Specular'


def link(ob):
    sc.collection.objects.link(ob)
    return ob


def load(path, code):
    a_ = array(code)
    with open(path, 'rb') as fh:
        a_.frombytes(fh.read())
    return a_


def mat(name, hx, rough=0.9, alpha=1.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = rgba(hx)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs[SPEC].default_value = spec
    if alpha < 1:
        bs.inputs['Alpha'].default_value = alpha
        m.blend_method, m.shadow_method, m.show_transparent_back = 'BLEND', 'NONE', False
    return m


ROOT = link(bpy.data.objects.new('root', None))                 # the relief's vertical scale lives here


def terrain_mesh(stem, tm):
    M = json.load(open(stem + '_mesh.json'))
    verts, quads = load(stem + '_verts.f32', 'f'), load(stem + '_quads.i32', 'i')
    c1, c2 = load(stem + '_cols.f32', 'f'), load(stem + '_cols2.f32', 'f')
    nv, nq = len(verts) // 3, len(quads) // 4
    me = bpy.data.meshes.new(os.path.basename(stem))
    me.vertices.add(nv)
    me.vertices.foreach_set('co', verts)
    me.loops.add(len(quads))
    me.loops.foreach_set('vertex_index', quads)
    me.polygons.add(nq)
    me.polygons.foreach_set('loop_start', array('i', range(0, len(quads), 4)))
    me.polygons.foreach_set('loop_total', array('i', [4]) * nq)
    me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth', [True] * nq)
    for nm, c in (('col', c1), ('col2', c2)):
        ca = me.color_attributes.new(nm, 'FLOAT_COLOR', 'POINT')
        ca.data.foreach_set('color', c)
    me.materials.append(tm)
    ob = link(bpy.data.objects.new(os.path.basename(stem), me))
    ob.parent = ROOT
    return ob, M, verts


def terrain_material():
    """vertex colour; the Philippines' coral (col2, where its alpha says) mixed in by LIT; muted toward bone by QUIET"""
    tm = bpy.data.materials.new('terrain')
    tm.use_nodes = True
    nt = tm.node_tree
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = 0.88
    bs.inputs[SPEC].default_value = 0.3
    v1, v2 = nt.nodes.new('ShaderNodeVertexColor'), nt.nodes.new('ShaderNodeVertexColor')
    v1.layer_name, v2.layer_name = 'col', 'col2'
    lit = nt.nodes.new('ShaderNodeValue')
    lit.outputs[0].default_value = 0.0
    fac = nt.nodes.new('ShaderNodeMath')
    fac.operation = 'MULTIPLY'
    nt.links.new(v2.outputs['Alpha'], fac.inputs[0])
    nt.links.new(lit.outputs[0], fac.inputs[1])
    mx = nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(fac.outputs[0], mx.inputs['Fac'])
    nt.links.new(v1.outputs['Color'], mx.inputs['Color1'])
    nt.links.new(v2.outputs['Color'], mx.inputs['Color2'])
    bone = nt.nodes.new('ShaderNodeMixRGB')
    bone.inputs['Fac'].default_value = 0.0
    bone.inputs['Color2'].default_value = rgba('#EDE7DC')
    nt.links.new(mx.outputs['Color'], bone.inputs['Color1'])
    hsv = nt.nodes.new('ShaderNodeHueSaturation')
    nt.links.new(bone.outputs['Color'], hsv.inputs['Color'])
    nt.links.new(hsv.outputs['Color'], bs.inputs['Base Color'])
    return tm, lit.outputs[0], bone.inputs['Fac'], hsv.inputs['Saturation']


TM, LIT, BONE, SAT = terrain_material()
SHEET, MS, VS = terrain_mesh(os.path.join(GEO, 'ep2map'), TM)
TILES = [terrain_mesh(os.path.join(GEO, 'ep2map_' + k), TM) for k in (('luzon', 'cuba') if os.environ.get('NOBAY') else ('bay', 'luzon', 'cuba'))
         if os.path.exists(os.path.join(GEO, 'ep2map_' + k + '_mesh.json'))]      # finest first (z_at)
B = MS['bounds']
KX, KY, LONC, LATC, BASE = MS['kx'], MS['ky'], MS['lonc'], MS['latc'], MS['base']
WU, HU = MS['wu'], MS['hu']
CX = ((B['lon0'] + B['lon1']) / 2 - LONC) * KX                      # the sheet's centre in map units
CY = ((B['lat0'] + B['lat1']) / 2 - LATC) * KY


def xy(lon, lat):
    lon = lon % 360
    return ((lon - LONC) * KX, (lat - LATC) * KY)


def block(name, z0, z1, m, grow=0.0):
    bpy.ops.mesh.primitive_cube_add(location=(CX, CY, (z0 + z1) / 2))
    ob = bpy.context.object
    ob.name = name
    ob.scale = (WU / 2 + grow, HU / 2 + grow, (z1 - z0) / 2)
    ob.data.materials.append(m)
    ob.parent = ROOT
    return ob


BASEB = block('base', BASE - 0.05, BASE + 0.002, mat('base', '#1a2526'))
WMAT = mat('water', '#4f8f8a', rough=0.12, alpha=0.42, spec=0.6)
WATER = block('water', BASE + 0.001, -0.0003, WMAT, grow=-0.0005)
bpy.ops.mesh.primitive_plane_add(size=8000, location=(CX, CY, BASE - 0.06))
DESK = bpy.context.object
DESK_M = mat('desk', '#16140f', 0.95)
DESK.data.materials.append(DESK_M)
DESK.parent = ROOT


def z_at(lon, lat):
    """the surface height (map units, before the root's scale) on the Luzon tile, else the sheet"""
    for V, M_ in [(v_, m_) for _, m_, v_ in TILES] + [(VS, MS)]:
        b = M_['bounds']
        if b['lon0'] <= lon % 360 <= b['lon1'] and b['lat0'] <= lat <= b['lat1']:
            w, h = M_['w'], M_['h']
            i = round((lon % 360 - b['lon0']) / (b['lon1'] - b['lon0']) * (w - 1))
            j = round((b['lat1'] - lat) / (b['lat1'] - b['lat0']) * (h - 1))
            return V[3 * (j * w + i) + 2]
    return 0.0


# ---------------------------------------------------------------- light, world, render, camera
def make_lights():
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy, sun.color, sun.angle = 3.4, (1.0, 0.93, 0.82), math.radians(4.0)
    sun.use_contact_shadow = False        # its screen-space shadows drew black dashes along the steep ranges
    sun.contact_shadow_distance, sun.contact_shadow_thickness = 0.05, 0.02
    so = link(bpy.data.objects.new('sun', sun))
    fl = bpy.data.lights.new('fill', 'SUN')
    fl.energy, fl.color, fl.use_shadow = 0.45, (0.75, 0.88, 0.9), False
    fo = link(bpy.data.objects.new('fill', fl))
    fo.rotation_euler = (math.radians(40), 0, math.radians(70))
    return so, fo


def sun_from(so, azimuth, elevation):
    """light coming FROM compass azimuth (deg clockwise from north) at an elevation (deg)"""
    so.rotation_euler = (math.radians(90 - elevation), 0.0, math.radians(180 - azimuth))


class Glint:
    """a specular-only area light at the camera's mirror point over the water, so the bay catches the light"""

    def __init__(self, col=(1.0, 0.78, 0.55)):
        g = bpy.data.lights.new('glint', 'AREA')
        g.shape, g.size, g.energy, g.color = 'DISK', 1.0, 0.0, col
        g.diffuse_factor, g.specular_factor, g.volume_factor = 0.0, 1.0, 0.0
        g.use_shadow = False
        self.l = g
        self.ob = link(bpy.data.objects.new('glint', g))

    def set(self, cam, at, dist, energy, size):
        c, a = Vector(cam), Vector(at)
        r = (a - Vector((c.x, c.y, -c.z))).normalized()
        p = a + r * dist
        self.ob.location = p
        self.ob.rotation_euler = (a - p).to_track_quat('-Z', 'Y').to_euler()
        self.l.energy, self.l.size = energy, size


def world(desk_hx='#16140f', strength=0.7):
    sc.world = sc.world or bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    nt = sc.world.node_tree
    bg = nt.nodes['Background']
    bg.inputs['Color'].default_value = rgba(desk_hx)
    bg.inputs['Strength'].default_value = strength
    return bg


SO, FO = make_lights()
GL = Glint()
WBG = world()
sc.render.engine = 'BLENDER_EEVEE'
ee = sc.eevee
ee.taa_render_samples = SAMPLES
ee.use_soft_shadows = SAMPLES > 8
ee.shadow_cube_size, ee.shadow_cascade_size = '512', '4096' if SCALE >= 100 else '2048'
SO.data.shadow_cascade_max_distance = 3000
SO.data.shadow_cascade_count = 4
ee.use_gtao, ee.gtao_distance = True, 0.3
ee.use_bloom = False
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, SCALE
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'

cam_d = bpy.data.cameras.new('cam')
cam = link(bpy.data.objects.new('cam', cam_d))
cam.rotation_mode = 'XYZ'
sc.camera = cam
cam_d.sensor_width = 36.0


def pose(L, D, pitch, heading, lens):
    """look at L from distance D, pitch degrees below the horizon, heading degrees clockwise from north"""
    p, h = math.radians(pitch), math.radians(heading)
    d = (math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), -math.sin(p))
    c = (L[0] - D * d[0], L[1] - D * d[1], L[2] - D * d[2])
    cam.location = c
    cam.rotation_euler = (math.radians(90 - pitch), 0.0, -h)
    cam_d.lens = lens
    cam_d.clip_start = max(0.004, D * 0.004)
    cam_d.clip_end = max(400.0, D * 6)
    return c


class Path:
    """the camera as splines over time: look-at x, y (map units), log distance, pitch, heading, lens"""

    def __init__(self, keys):
        self.s = [Spline([(k[0], f(k)) for k in keys]) for f in
                  (lambda k: xy(*k[1])[0], lambda k: xy(*k[1])[1], lambda k: math.log(k[2]), lambda k: k[3], lambda k: k[4],
                   lambda k: k[5])]

    def __call__(self, t):
        x, y, lD, p, h, n = (s(t) for s in self.s)
        return (x, y, 0.0), math.exp(lD), p, h, n


# ---------------------------------------------------------------- ships: small flat-shaded tokens, bow toward +y
def ship_mesh(name, hull_m, top_m, ink_m, L=0.3):
    bm = bmesh.new()
    b, hh = L * 0.17, L * 0.12
    plan = [(0, L / 2), (b * 0.55, L * 0.3), (b, L * 0.05), (b * 0.9, -L * 0.42), (b * 0.5, -L / 2), (-b * 0.5, -L / 2),
            (-b * 0.9, -L * 0.42), (-b, L * 0.05), (-b * 0.55, L * 0.3)]
    f = bm.faces.new([bm.verts.new((x, y, -hh * 0.35)) for x, y in plan])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += hh
    for fc in bm.faces:
        fc.material_index = 0
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    me.materials.append(hull_m)
    ob = link(bpy.data.objects.new(name, me))
    parts = []
    bpy.ops.mesh.primitive_cube_add(location=(0, -L * 0.04, hh * 0.65 + hh * 0.35))
    sup = bpy.context.object
    sup.scale = (b * 0.55, L * 0.2, hh * 0.35)
    sup.data.materials.append(top_m)
    parts.append(sup)
    for k, y in enumerate((L * 0.05, -L * 0.11)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=b * 0.22, depth=hh * 1.6, location=(0, y, hh * 1.5))
        fu = bpy.context.object
        fu.data.materials.append(ink_m)
        parts.append(fu)
    for y in (L * 0.22, -L * 0.3):
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=b * 0.06, depth=hh * 3.0, location=(0, y, hh * 1.9))
        ms = bpy.context.object
        ms.data.materials.append(ink_m)
        parts.append(ms)
    for p_ in parts:
        p_.parent = ob
    return ob


class Ship:
    def __init__(self, name, hull_hx, L):
        self.hull_m = mat(name + '_hull', hull_hx, 0.6)
        self.top_m = mat(name + '_top', '#F4EFE6', 0.7)
        self.ink_m = mat(name + '_ink', '#1b1b1b', 0.6)
        self.ob = ship_mesh(name, self.hull_m, self.top_m, self.ink_m, L)
        self.hull_hx = hull_hx
        self.puffs = []

    def place(self, x, y, heading_deg, z=0.0, roll=0.0, sink=0.0):
        self.ob.location = (x, y, z - sink)
        self.ob.rotation_euler = (0.0, math.radians(roll), -math.radians(heading_deg))

    def dark(self, u):
        """0 = afloat in its colour, 1 = burnt out: hull and decks go to a charred dark"""
        self.hull_m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = tuple(mix(rgba(self.hull_hx), rgba('#2a2521'), u))
        self.top_m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = tuple(mix(rgba('#F4EFE6'), rgba('#3a3430'), u))

    def hide(self, h):
        for ob in [self.ob] + list(self.ob.children):
            ob.hide_render = h


SMOKE_M = mat('smoke', '#6f6964', 1.0, alpha=0.55)


def puff(x, y):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(x, y, 0.1))
    ob = bpy.context.object
    ob.data.materials.append(SMOKE_M)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.hide_render = True
    return ob


# ---------------------------------------------------------------- the shots
SHOT = {}
CUBA = (-79.3, 21.9)
MANILA_BAY = (120.76, 14.58)
LUZON_C = (121.15, 16.0)


def bay_curve(pts, u):
    """a point along a polyline of (lon, lat) by fraction u, with its heading (deg clockwise from north)"""
    P = [xy(*p) for p in pts]
    seg = [math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(len(P) - 1)]
    tot = sum(seg)
    d = clamp(u) * tot
    for i, s in enumerate(seg):
        if d <= s or i == len(seg) - 1:
            k = d / s if s else 0
            x = P[i][0] + (P[i + 1][0] - P[i][0]) * k
            y = P[i][1] + (P[i + 1][1] - P[i][1]) * k
            return x, y, math.degrees(math.atan2(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1])), tot
        d -= s


def build_manila():
    ST = 'ch07_a_splendid_little_war'
    T0 = wt(ST, 'The war between') - 0.3
    T_FIRST, T_PHIL, T_MAY = wt(ST, 'its first battle'), wt(ST, 'Philippines'), wt(ST, 'on May')
    T_FLEET, T_BAY = wt(ST, 'an American fleet'), wt(ST, 'Manila Bay')
    T_DESTROY, T_SINGLE = wt(ST, 'destroyed'), wt(ST, 'in a single morning')
    END = wt(ST, 'In June') + 0.65
    N = int(round((END - T0) * FPS))
    path = Path([   # time, look-at (lon, lat), distance, pitch, heading, lens
        (T0, CUBA, 135.0, 60.0, -6.0, 40.0),
        (T_FIRST - 0.4, (-79.8, 21.8), 118.0, 61.0, -8.0, 40.0),
        (T_FIRST + 1.6, (-92.0, 21.0), 520.0, 58.0, -50.0, 40.0),
        (T_PHIL - 1.2, (175.0, 18.0), 640.0, 58.0, -86.0, 40.0),
        (T_PHIL + 1.2, (128.0, 15.5), 340.0, 55.0, -84.0, 40.0),
        (T_MAY + 0.3, (122.0, 14.9), 110.0, 52.0, -74.0, 40.0),
        (T_BAY + 0.5, (120.76, 14.57), 14.0, 54.0, -44.0, 40.0),
        (END, (120.765, 14.565), 11.5, 52.0, -40.0, 40.0),
    ])
    # the relief: Ep 1's exaggeration over the ocean, eased down for Luzon close to (mountains in proportion)
    zk = Spline([(T0, 1.0), (T_MAY - 0.5, 1.0), (T_BAY + 0.5, 0.42), (END, 0.42)])
    # Spain's squadron at anchor off Cavite, in a line along the south shore of the bay (positions staged)
    SP = [(120.72 + 0.034 * i, 14.478 + 0.006 * i + 0.004 * math.sin(i * 1.7)) for i in range(7)]
    spain = []
    for i, (lo, la) in enumerate(SP):
        s = Ship(f'es{i}', '#C9A24B', 0.29 if i else 0.33)
        x, y = xy(lo, la)
        s.base = (x, y, 70.0 + 6 * math.sin(i))
        spain.append(s)
    # the American squadron: in past Corregidor, up the bay, then the long pass along Spain's line
    US_PATH = [(120.50, 14.37), (120.60, 14.46), (120.70, 14.56), (120.80, 14.585), (120.90, 14.565), (120.95, 14.535)]
    us = [Ship(f'us{i}', '#2FE0C4', 0.33 if i == 0 else 0.29) for i in range(6)]
    T_IN0, T_IN1 = T_FLEET - 0.6, END
    gap = 0.42                                          # map units between ships

    def state(f):
        t = T0 + f / FPS
        L, D, p, h, n = path(t)
        c = pose(L, D, p, h, n)
        SO.data.shadow_cascade_max_distance = max(40.0, min(3000.0, D * 8))     # crisp shadows close up
        ROOT.scale = (1, 1, zk(t))
        # the light: day over the ocean, dawn as the camera comes down to Manila Bay
        u = ease((t - (T_MAY - 0.5)) / (T_BAY + 1.0 - T_MAY + 0.5))
        LIT.default_value = ease((step12(t) - T_PHIL) / 0.5) * mix(1.0, 0.55, u)      # softer coral up close
        sun_from(SO, mix(105.0, 115.0, u), mix(48.0, 24.0, u))
        SO.data.energy = mix(3.4, 4.6, u)
        SO.data.color = mix((1.0, 0.93, 0.82), (1.0, 0.62, 0.42), u)
        FO.data.energy = mix(0.45, 0.8, u)
        FO.data.color = mix((0.75, 0.88, 0.9), (0.62, 0.66, 0.9), u)
        WBG.inputs['Color'].default_value = tuple(mix(rgba('#16140f'), rgba('#2a1f22'), u))
        DESK_M.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = tuple(mix(rgba('#16140f'), rgba('#1e1719'), u))
        bx, by = xy(*MANILA_BAY)
        GL.set(c, (bx - 0.8, by + 0.4, 0.0), 40.0, 0.0, 3.0)
        # the ships: shown once the camera is low enough to see them
        show = t > T_MAY + 0.6
        prog = clamp((t - T_IN0) / (T_IN1 - T_IN0))
        _, _, _, tot = bay_curve(US_PATH, 0)
        for k, s in enumerate(us):
            s.hide(not show)
            d = ease_out(prog) * 0.78 - k * gap / tot
            x, y, hd, _ = bay_curve(US_PATH, max(0.0, d))
            s.place(x, y, hd, 0.012)
            if d < 0:
                s.hide(True)
        for i, s in enumerate(spain):
            s.hide(not show)
            x, y, hd = s.base
            td = T_SINGLE + 0.05 + i * 0.17
            u_ = clamp((step12(t) - td) / 0.25)
            s.dark(u_)
            sk = ease(clamp((t - td) / 2.5))
            s.place(x, y, hd, 0.012, roll=6 * sk * (1 if i % 2 else -1), sink=0.03 * sk)
        return t, c

    SHOT.update(N=N, state=state, t0=T0, stem=ST,
                anchors={'luzon': (LUZON_C, True), 'bay': ((120.78, 14.66), False), 'cuba': ((-78.6, 21.5), True)},
                note='#10 manila, ch 7 time')


def build_phil():
    ST = 'ch11_back_to_the_question'
    T0 = wt(ST, 'And the Philippines') - 0.3
    T_PH = wt(ST, 'Philippines')
    T_WITHIN = wt(ST, 'Within three years')
    END = T_WITHIN + 0.45
    N = int(round((END - T0) * FPS))
    path = Path([
        (T0, (-82.0, 21.5), 420.0, 58.0, -40.0, 40.0),
        (T0 + 2.2, (190.0, 18.0), 560.0, 60.0, -86.0, 40.0),
        (T_WITHIN - 2.4, (124.0, 15.5), 210.0, 50.0, -88.0, 40.0),
        (END, (120.95, 15.3), 30.0, 44.0, -84.0, 40.0),
    ])
    zk = Spline([(T0, 1.0), (T_WITHIN - 2.4, 1.0), (END, 0.62)])
    BONE.default_value = 0.30
    SAT.default_value = 0.72
    sun_from(SO, 140.0, 38.0)
    SO.data.energy, SO.data.color = 3.0, (1.0, 0.84, 0.66)
    FO.data.energy = 0.4

    def state(f):
        t = T0 + f / FPS
        L, D, p, h, n = path(t)
        c = pose(L, D, p, h, n)
        SO.data.shadow_cascade_max_distance = max(40.0, min(3000.0, D * 8))     # crisp shadows close up
        ROOT.scale = (1, 1, zk(t))
        LIT.default_value = 0.35 + 0.65 * ease((step12(t) - T_PH) / 0.5)
        return t, c

    SHOT.update(N=N, state=state, t0=T0, stem=ST, anchors={'luzon': (LUZON_C, True)}, note='#16 philippines, ch 11 time')


{'manila': build_manila, 'phil': build_phil}[MODE]()

# ---------------------------------------------------------------- anchors (for the 2D labels) and render
from bpy_extras.object_utils import world_to_camera_view
os.makedirs(OUT, exist_ok=True)
N = SHOT['N']
json.dump(dict(mode=MODE, n=N, fps=FPS, t0=SHOT['t0'], stem=SHOT['stem'], note=SHOT['note']), open(os.path.join(OUT, 'shot.json'), 'w'))
if os.environ.get('ANCHORS') or not os.path.exists(os.path.join(OUT, 'anchors.json')):
    rows = []
    for f in range(N):
        SHOT['state'](f)
        bpy.context.view_layer.update()
        row = {}
        for k, ((lo, la), on_land) in SHOT['anchors'].items():
            x, y = xy(lo, la)
            z = (z_at(lo, la) if on_land else 0.0) * ROOT.scale[2]
            v = world_to_camera_view(sc, cam, Vector((x, y, max(z, 0.0))))
            row[k] = [round(v.x * 1920, 1), round((1 - v.y) * 1080, 1), round(v.z, 2)]
        rows.append(row)
    json.dump(rows, open(os.path.join(OUT, 'anchors.json'), 'w'))
    print('ANCHORS', len(rows), flush=True)
    if os.environ.get('ANCHORS'):
        sys.exit(0)
spec = os.environ.get('FRAMES', '')
if ':' in spec:
    a_, b_, s_ = (spec.split(':') + ['1'])[:3]
    FR = list(range(int(a_), min(int(b_), N), int(s_)))
elif spec:
    FR = [int(v) for v in spec.split(',')]
else:
    FR = list(range(N))
for f in FR:
    path_ = os.path.join(OUT, f'{f:04d}.png')
    if os.path.exists(path_) and os.path.getsize(path_) > 0 and not os.environ.get('FORCE'):
        continue
    SHOT['state'](f)
    sc.render.filepath = path_
    t_ = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t_, 2), flush=True)
