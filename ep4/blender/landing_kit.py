# The landings kit, part 1 (core): what SETs 7 (Corinto), 8 (Veracruz) and 10 (Bizoton) share. exec'd by each set file
# into its globals AFTER it has defined SETN ('set07'), CAMN, ED (the edit dict), LIGHT (this shot's colour script),
# HERE, ROOT. This part: scene reset, camera bake, sky / drawn clouds / haze, batches (many small boxes as one mesh
# with a tone per piece), the sea and foam, soft smoke. Part 2 (landing_build.py): land, palms, houses, cargo, boats,
# warships. Part 3 (landing_people.py): Marines and bluejackets as cards, birds, flags, render settings, finish().
# Axes: metres, z up, +x east, +y north, sea z 0. A boat's own forward is +Y. Log: NOTES_set07.md.
import bpy, bmesh, math, os, sys, random, json, time, ast, zlib
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep4_preview', SETN))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE', 'still')
LIFE = os.environ.get('LIFE', '1') != '0'
NOVOL = bool(os.environ.get('NOVOL'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
LTEX = os.path.join(HERE, 'assets', 'landing')
FPS = 24
N = ED['SHOTS'][CAMN]
NK = N
KF = list(range(0, N, 2))
FR2 = sorted(set(list(range(0, N, 2)) + [N - 1]))
PI = math.pi

sc = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, N - 1
exec(compile(open(os.path.join(HERE, 'set11_kit.py'), encoding='utf-8').read(), 'set11_kit.py', 'exec'), globals())
VK = {'__name__': 'vehicles_kit'}
exec(compile(open(os.path.join(HERE, 'vehicles_kit.py'), encoding='utf-8').read(), 'vehicles_kit.py', 'exec'), VK)
random.seed(1912)
LOG, M, SWAPS = [], {}, set()


def hsh(s):
    """a stable hash (Python's own changes every run, and a resumed render must match)"""
    return zlib.crc32(str(s).encode()) & 0xffff


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_io(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def lerp(a, b, t):
    return a + (b - a) * t


# ================================================================== camera
camd = bpy.data.cameras.new('cam')
cam = link(bpy.data.objects.new('cam', camd))
sc.camera = cam
camd.sensor_width = 36.0
camd.clip_start, camd.clip_end = 0.25, 24000
camd.dof.use_dof = True
CAMP = {}


def look_rot(pos, tgt, roll=0.0):
    e = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    if roll:
        e.rotate_axis('Z', roll)
    return e


def bake_camera(fn):
    """fn(f) -> (pos, target, lens, focus distance, fstop[, roll])"""
    frames = list(range(N))
    locs, rots, lens, foc, prev = [], [], [], [], None
    for f in frames:
        r = fn(f)
        p, t, L, fd, fs = r[:5]
        e = look_rot(p, t, r[5] if len(r) > 5 else 0.0)
        if prev is not None:
            e.make_compatible(prev)
        prev = e.copy()
        locs.append(tuple(p))
        rots.append(tuple(e))
        lens.append(L)
        foc.append(fd)
        CAMP[f] = Vector(p)
    camd.dof.aperture_fstop = fs
    bake_vec(cam, 'location', frames, locs, interp='LINEAR')
    bake_vec(cam, 'rotation_euler', frames, rots, interp='LINEAR')
    bake(camd, 'lens', 0, frames, lens, interp='LINEAR')
    bake(camd, 'dof.focus_distance', 0, frames, foc, interp='LINEAR')


def cam_at(f):
    return CAMP[min(max(int(f), 0), N - 1)]


def drift(f, amp=0.03, seed=1.0):
    t = f / FPS
    return Vector((amp * math.sin(t * 0.9 + seed), amp * math.sin(t * 0.7 + 2 * seed), amp * 0.6 * math.sin(t * 1.1 + seed)))


# ================================================================== light, sky
def sun_dir(elev, az):
    a, e = math.radians(az), math.radians(elev)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


SUND = sun_dir(LIGHT['elev'], LIGHT['az'])
sun = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')))
sun.data.color, sun.data.energy = LIGHT['col'], LIGHT['e']
sun.data.angle = math.radians(LIGHT.get('soft', 0.6))
sun.data.use_contact_shadow = True
sun.data.contact_shadow_distance = 0.3
sun.data.shadow_cascade_max_distance = LIGHT.get('casc', 260)
sun.data.shadow_cascade_count, sun.data.shadow_cascade_exponent = 4, 0.85
sun.rotation_euler = (-SUND).to_track_quat('-Z', 'Y').to_euler()


def sun2(name, elev, az, energy, col, shadow=False):
    """a second directional light without shadow: the cool sky fill or a rim from behind"""
    L = bpy.data.lights.new(name, 'SUN')
    L.energy, L.color, L.use_shadow = energy, col, shadow
    o = link(bpy.data.objects.new(name, L))
    o.rotation_euler = (-sun_dir(elev, az)).to_track_quat('-Z', 'Y').to_euler()
    return o


for nm_, (el_, az_, en_, co_) in LIGHT.get('extra', {}).items():
    sun2(nm_, el_, az_, en_, co_)


def out_node(nt):
    return [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]


def build_sky():
    """bands by elevation (LIGHT['sky']: [(sin elevation, hex)]), a glow round the sun; surfaces get LIGHT['amb'], a flat
    colour of its own (so the shade side has a chosen hue), never the sky itself"""
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = _n(nt, 'ShaderNodeOutputWorld')
    tc = _n(nt, 'ShaderNodeTexCoord')
    nrm = _n(nt, 'ShaderNodeVectorMath', operation='NORMALIZE')
    nt.links.new(tc.outputs['Generated'], nrm.inputs[0])
    sp = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(nrm.outputs[0], sp.inputs[0])
    c = _ramp(nt, sp.outputs['Z'], [(z, srgb(h)) for z, h in LIGHT['sky']])
    dot = _n(nt, 'ShaderNodeVectorMath', operation='DOT_PRODUCT')
    nt.links.new(nrm.outputs[0], dot.inputs[0])
    g_az, g_el = LIGHT.get('glow_at', (LIGHT['az'], LIGHT['elev']))
    dot.inputs[1].default_value = tuple(sun_dir(g_el, g_az))
    mx = _n(nt, 'ShaderNodeMath', operation='MAXIMUM')
    nt.links.new(dot.outputs['Value'], mx.inputs[0])
    mx.inputs[1].default_value = 0.0
    pw = _n(nt, 'ShaderNodeMath', operation='POWER')
    nt.links.new(mx.outputs[0], pw.inputs[0])
    pw.inputs[1].default_value = LIGHT.get('glow_p', 8.0)
    mu = _n(nt, 'ShaderNodeMath', operation='MULTIPLY')
    nt.links.new(pw.outputs[0], mu.inputs[0])
    mu.inputs[1].default_value = LIGHT.get('glow_k', 0.4)
    c = _mix(nt, c, srgb(LIGHT.get('glow', '#fff4dc')), mu.outputs[0], 'ADD')
    bg = _n(nt, 'ShaderNodeBackground')
    nt.links.new(c, bg.inputs['Color'])
    bg.inputs['Strength'].default_value = LIGHT.get('sky_k', 1.0)
    amb = _n(nt, 'ShaderNodeBackground')
    amb.inputs['Color'].default_value = LIGHT['amb'][0] + (1,)
    amb.inputs['Strength'].default_value = LIGHT['amb'][1]
    lp = _n(nt, 'ShaderNodeLightPath')
    ms = _n(nt, 'ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], ms.inputs['Fac'])
    nt.links.new(amb.outputs[0], ms.inputs[1])
    nt.links.new(bg.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs['Surface'])


build_sky()


def blank_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    for n_ in list(m.node_tree.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            m.node_tree.nodes.remove(n_)
    return m


def cloud_mat(name, img, cols, alpha=1.0, hz=0.0):
    """a drawn card (cloud or smoke): three colours by the texture's tone, its alpha; hz melts the foot into the haze"""
    m = blank_mat(name)
    nt = m.node_tree
    t = _n(nt, 'ShaderNodeTexImage')
    t.image = bpy.data.images.load(os.path.join(LTEX, img + '.png'), check_existing=True)
    t.image.colorspace_settings.name = 'Non-Color'
    t.extension = 'CLIP'
    c = _ramp(nt, t.outputs['Color'], [(0.0, srgb(cols[0])), (0.5, srgb(cols[1])), (1.0, srgb(cols[2]))])
    if hz:
        uv = _n(nt, 'ShaderNodeTexCoord')
        s = _n(nt, 'ShaderNodeSeparateXYZ')
        nt.links.new(uv.outputs['UV'], s.inputs[0])
        f = _ramp(nt, s.outputs['Y'], [(0.1, (hz,) * 3), (0.55, (0.0,) * 3)])
        c = _mix(nt, c, srgb(LIGHT['haze']), f, 'MIX')
    e = _n(nt, 'ShaderNodeEmission')
    nt.links.new(c, e.inputs['Color'])
    tr = _n(nt, 'ShaderNodeBsdfTransparent')
    mx = _n(nt, 'ShaderNodeMixShader')
    am = _n(nt, 'ShaderNodeMath', operation='MULTIPLY')
    am.name = 'alpha'
    nt.links.new(t.outputs['Alpha'], am.inputs[0])
    am.inputs[1].default_value = alpha
    nt.links.new(am.outputs[0], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out_node(nt).inputs['Surface'])
    m.blend_method, m.shadow_method = 'BLEND', 'NONE'
    m.show_transparent_back = True                              # (False writes depth: one puff's empty corner cuts the next)
    return m


_CLD = [0]


def cloud(img, az, el, width_deg, cols=None, dist=9000.0, alpha=1.0, hz=0.35, flip=False, drift_deg=0.4, squash=1.0):
    """a drawn cloud card: centre azimuth, the elevation of its BASE, its angular width; drifts slowly"""
    cols = cols or LIGHT['cloud']
    _CLD[0] += 1
    nm = f'cloud{_CLD[0]}'
    m = cloud_mat(nm, img, cols, alpha, hz)
    im = bpy.data.images[img + '.png']
    dist = dist * 1.9 * 0.93 ** _CLD[0]                        # well apart: at this range the depth buffer is coarse
    w = 2 * dist * math.tan(math.radians(width_deg) / 2)
    h = w * im.size[1] / im.size[0] * squash
    c0 = cam_at(0)
    me = bpy.data.meshes.new(nm)
    nb, vs, fs = 20, [], []                                    # bent round the lens, so cards never cut through each other
    for i in range(nb + 1):
        a = math.radians(width_deg) * (i / nb - 0.5)
        vs += [(dist * math.sin(a), dist * math.cos(a) - dist, 0), (dist * math.sin(a), dist * math.cos(a) - dist, h)]
        if i:
            fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    me.from_pydata(vs, [], fs)
    ul = me.uv_layers.new()
    for j, l in enumerate(me.loops):
        u = ((l.vertex_index // 2) / nb, l.vertex_index % 2)
        ul.data[j].uv = (1 - u[0], u[1]) if flip else u
    me.materials.append(m)
    ob = link(bpy.data.objects.new(nm, me))
    a0 = math.radians(az)
    locs, rots = [], []
    for f in (0, N - 1):
        a = a0 + math.radians(drift_deg) * (f / max(1, N - 1) - 0.5) * (N / 150)
        locs.append((c0.x + math.sin(a) * dist, c0.y + math.cos(a) * dist, dist * math.tan(math.radians(el))))
        rots.append((0, 0, -a))
    bake_vec(ob, 'location', (0, N - 1), locs, interp='LINEAR')
    bake_vec(ob, 'rotation_euler', (0, N - 1), rots, interp='LINEAR')
    return ob


# ================================================================== distance haze on materials
def hazed(m, k=None, amt=1.0, col=None):
    """mixes the surface toward lit haze by 1 - exp(-d / k) (camera distance)"""
    if m.get('hazed'):
        return m
    k = k or LIGHT['hk']
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None:
        return m
    m['hazed'] = 1
    lk = b.inputs['Base Color'].links
    src = lk[0].from_socket if lk else tuple(b.inputs['Base Color'].default_value)[:3]
    cd = _n(nt, 'ShaderNodeCameraData')
    dv = _n(nt, 'ShaderNodeMath', operation='DIVIDE')
    nt.links.new(cd.outputs['View Distance'], dv.inputs[0])
    dv.inputs[1].default_value = -k
    ex = _n(nt, 'ShaderNodeMath', operation='EXPONENT')
    nt.links.new(dv.outputs[0], ex.inputs[0])
    inv = _n(nt, 'ShaderNodeMath', operation='SUBTRACT')
    inv.inputs[0].default_value = 1.0
    nt.links.new(ex.outputs[0], inv.inputs[1])
    am = _n(nt, 'ShaderNodeMath', operation='MULTIPLY')
    nt.links.new(inv.outputs[0], am.inputs[0])
    am.inputs[1].default_value = amt
    mx = _mix(nt, src, (0.0, 0.0, 0.0), am.outputs[0], 'MIX')
    nt.links.new(mx, b.inputs['Base Color'])
    em = _mix(nt, (0.0, 0.0, 0.0), tuple(srgb(col or LIGHT['haze'])), am.outputs[0], 'MIX')
    nt.links.new(em, b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = LIGHT.get('haze_k', 0.9)
    return m


def S(name, hexc, hz=True, **kw):
    """a cached surface with the distance haze"""
    m = surf(name, hexc, **kw)
    return hazed(m) if hz else m


def toned(m):
    """multiply the base colour by the mesh's per-piece 'tone' (Batch)"""
    if m.get('toned'):
        return m
    m['toned'] = 1
    nt = m.node_tree
    col = [n for n in nt.nodes if n.type == 'RGB'][0]
    tos = [l.to_socket for l in col.outputs[0].links]
    at = _n(nt, 'ShaderNodeVertexColor', layer_name='tone')
    o = _mix(nt, col.outputs[0], (1.0, 1.0, 1.0))
    nt.links.new(at.outputs['Color'], o.node.inputs[2])
    for s in tos:
        nt.links.new(o, s)
    return m


class Batch:
    """many small pieces in one mesh, several materials, a tone per piece: planks, posts, shutters, cargo"""

    def __init__(self, name, seed=1, jit=0.10):
        self.name, self.bm, self.mats, self.rp, self.jit = name, bmesh.new(), [], random.Random(seed), jit
        self.lay = self.bm.loops.layers.float_color.new('tone')

    def _m(self, m):
        m = toned(m)
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def faces(self, pts, fs, m, tone=None):
        t = tone if tone is not None else 1 + self.rp.uniform(-self.jit, self.jit)
        i = self._m(m)
        vs = [self.bm.verts.new(Vector(p)) for p in pts]
        for f in fs:
            try:
                fc = self.bm.faces.new([vs[j] for j in f])
            except ValueError:
                continue
            fc.material_index = i
            for l in fc.loops:
                l[self.lay] = (t, t, t, 1)

    def box(self, c, s, m, rot=None, tone=None):
        x, y, z = (v / 2 for v in s)
        R_ = rot if isinstance(rot, Matrix) else Matrix.Rotation(rot, 4, 'Z') if rot else Matrix.Identity(4)
        c = Vector(c)
        ps = [c + R_ @ Vector(v) for v in ((-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z))]
        self.faces(ps, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, tone)

    def rod(self, a, b, r, m, n=6, r2=None, tone=None, caps=True):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        r2 = r if r2 is None else r2
        ps = []
        for p, q in ((a, r), (b, r2)):
            for i in range(n):
                t = 2 * PI * i / n
                ps.append(p + (u * math.cos(t) + v * math.sin(t)) * q)
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        if caps:
            fs += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        self.faces(ps, fs, m, tone)

    def beam(self, a, b, w, h, m, tone=None):
        """a squared timber from a to b"""
        a, b = Vector(a), Vector(b)
        d = b - a
        q = d.to_track_quat('Y', 'Z').to_matrix().to_4x4()
        self.box((a + b) / 2, (w, d.length, h), m, rot=q, tone=tone)

    def poly(self, pts, m, tone=None):
        self.faces(pts, [tuple(range(len(pts)))], m, tone)

    def arch(self, c, w, h, m, along=(1, 0, 0), n=8, tone=None):
        """a flat arched panel (a door or window opening): c = bottom centre, width along `along`"""
        a = Vector(along).normalized()
        c = Vector(c)
        sp = h - w / 2
        pts = [c - a * (w / 2), c + a * (w / 2)] + [c + a * (w / 2 * math.cos(PI * i / n)) + Vector((0, 0, sp + w / 2 * math.sin(PI * i / n))) for i in range(n + 1)]
        self.poly(pts, m, tone)

    def done(self, parent=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = link(bpy.data.objects.new(self.name, me))
        if parent:
            ob.parent = parent
        return ob


def linear(idt):
    if idt.animation_data and idt.animation_data.action:
        for fc in idt.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'


# ================================================================== the sea
def sea(name='sea', z=0.0, size=24000.0, c=(0, 0), near=1.0):
    """stylised moving water: three tones in wind-drawn bands whose size grows with distance (streaks near and far), a
    ripple bump, a broken light path under the glow of the sky. LIGHT['sea'] = (deep, mid, light, glint);
    LIGHT['path'] = (azimuth, half-width in degrees, strength, hex)"""
    deep, mid, lit, gl = (srgb(h) for h in LIGHT['sea'])
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    geo = _n(nt, 'ShaderNodeNewGeometry')
    cd = _n(nt, 'ShaderNodeCameraData')

    def nz(sx, sy, det, sp):
        mp = _n(nt, 'ShaderNodeMapping')
        mp.inputs['Rotation'].default_value = (0, 0, math.radians(LIGHT.get('wave_rot', 20)))
        mp.inputs['Scale'].default_value = (1 / sx, 1 / sy, 1)
        nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
        no = _n(nt, 'ShaderNodeTexNoise', noise_dimensions='4D')
        no.inputs['Scale'].default_value = 1.0
        no.inputs['Detail'].default_value = det
        no.inputs['Roughness'].default_value = 0.55
        nt.links.new(mp.outputs[0], no.inputs['Vector'])
        for f in (0, N - 1):
            no.inputs['W'].default_value = f / FPS * sp if LIFE else 0
            no.inputs['W'].keyframe_insert('default_value', frame=f)
            mp.inputs['Location'].default_value[1] = f / FPS * sp * 0.5 if LIFE else 0
            mp.inputs['Location'].keyframe_insert('default_value', index=1, frame=f)
        return no.outputs['Fac']

    def dist_w(a, b_, lo=1.0, hi=0.0):
        r = _n(nt, 'ShaderNodeMapRange')
        nt.links.new(cd.outputs['View Distance'], r.inputs[0])
        for i, v_ in enumerate((a, b_, lo, hi)):
            r.inputs[i + 1].default_value = v_
        return r.outputs[0]
    n1, n2, n3 = nz(2.2 * near, 0.7 * near, 4, 0.40), nz(16, 4.0, 4, 0.16), nz(130, 22, 4, 0.05)
    v = _mix(nt, n2, n1, dist_w(6, 45), 'MIX')
    v = _mix(nt, n3, v, dist_w(90, 420), 'MIX')
    col = _ramp(nt, v, [(0.40, deep), (0.45, mid), (0.56, mid), (0.60, lit)])
    big = nz(420, 160, 2, 0.02)                                  # large slow patches: cloud shadow and depth
    col = _mix(nt, col, _ramp(nt, big, [(0.42, (0.74, 0.80, 0.82)), (0.60, (1.08, 1.06, 1.04))]))
    gm = _n(nt, 'ShaderNodeMapRange')                            # glints on the crests
    nt.links.new(v, gm.inputs[0])
    gm.inputs[1].default_value, gm.inputs[2].default_value = 0.645, 0.665
    col = _mix(nt, col, gl, gm.outputs[0], 'MIX')
    if LIGHT.get('path'):
        paz, pw, pk, phx = LIGHT['path']
        sp = _n(nt, 'ShaderNodeSeparateXYZ')
        nt.links.new(geo.outputs['Incoming'], sp.inputs[0])
        neg = []
        for o in ('X', 'Y'):
            q = _n(nt, 'ShaderNodeMath', operation='MULTIPLY')
            nt.links.new(sp.outputs[o], q.inputs[0])
            q.inputs[1].default_value = -1.0
            neg.append(q.outputs[0])
        at = _n(nt, 'ShaderNodeMath', operation='ARCTAN2')       # the azimuth looked along
        nt.links.new(neg[0], at.inputs[0])
        nt.links.new(neg[1], at.inputs[1])
        da = _n(nt, 'ShaderNodeMath', operation='SUBTRACT')
        nt.links.new(at.outputs[0], da.inputs[0])
        da.inputs[1].default_value = math.radians((paz + 180) % 360 - 180)
        ab = _n(nt, 'ShaderNodeMath', operation='ABSOLUTE')
        nt.links.new(da.outputs[0], ab.inputs[0])
        ad = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD')  # the path's edge breaks on the same wave bands
        nt.links.new(v, ad.inputs[0])
        ad.inputs[1].default_value = -math.radians(pw) * 5.0
        nt.links.new(ab.outputs[0], ad.inputs[2])
        a2 = _n(nt, 'ShaderNodeMath', operation='ADD')
        nt.links.new(ad.outputs[0], a2.inputs[0])
        a2.inputs[1].default_value = math.radians(pw) * 2.5
        pf = _n(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        nt.links.new(a2.outputs[0], pf.inputs[0])
        pf.inputs[1].default_value, pf.inputs[2].default_value = 0.0, math.radians(pw)
        pf.inputs[3].default_value, pf.inputs[4].default_value = pk, 0.0
        col = _mix(nt, col, srgb(phx), pf.outputs[0], 'MIX')
    ek = LIGHT.get('sea_e', 0.55)                                # mostly its own colour (a poster sea); a share takes the sun
    nt.links.new(_mix(nt, col, (1 - ek,) * 3), b.inputs['Base Color'])
    hz_f = dist_w(LIGHT.get('sea_h0', 500), LIGHT.get('sea_h1', 5000), 0.0, LIGHT.get('sea_hz', 0.8))
    nt.links.new(_mix(nt, col, srgb(LIGHT['haze']), hz_f, 'MIX'), b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = ek
    b.inputs['Roughness'].default_value = 0.22
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = LIGHT.get('sea_spec', 0.25)
    bp = _n(nt, 'ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.35, 0.12
    nt.links.new(v, bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    s = size / 2
    ob = mesh_ob(name, [(c[0] - s, c[1] - s, 0), (c[0] + s, c[1] - s, 0), (c[0] + s, c[1] + s, 0), (c[0] - s, c[1] + s, 0)], [(0, 1, 2, 3)], m)
    ob.location.z = z
    linear(nt)
    return ob


def swell(f, p, amp=0.10, T=4.2):
    """the slow lift of the water at a point (m)"""
    t = f / FPS
    return amp * (0.65 * math.sin(2 * PI * t / T + p[0] * 0.11 + p[1] * 0.07) + 0.35 * math.sin(2 * PI * t / (T * 0.61) + p[0] * 0.05 - p[1] * 0.13)) if LIFE else 0.0


_FOAM = {}


def foam_mat(hexc, a=0.75, scale=(0.5, 2.5), speed=1.6):
    key = (hexc, a, scale, speed)
    if key in _FOAM:
        return _FOAM[key]
    m = blank_mat(f'foam{len(_FOAM)}')
    nt = m.node_tree
    tc = _n(nt, 'ShaderNodeTexCoord')
    mp = _n(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale[0], scale[1], 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    for f in (0, N - 1):
        mp.inputs['Location'].default_value[1] = f / FPS * speed if LIFE else 0
        mp.inputs['Location'].keyframe_insert('default_value', index=1, frame=f)
    linear(nt)
    no = _n(nt, 'ShaderNodeTexNoise')
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 1.6, 3.0
    nt.links.new(mp.outputs[0], no.inputs['Vector'])
    f1 = _ramp(nt, no.outputs['Fac'], [(0.46, (0, 0, 0)), (0.56, (1, 1, 1))])
    at = _n(nt, 'ShaderNodeVertexColor', layer_name='tone')
    al = _mix(nt, _mix(nt, f1, at.outputs['Color']), (a,) * 3)
    e = _n(nt, 'ShaderNodeEmission')
    e.inputs['Color'].default_value = srgb(hexc) + (1,)
    tr = _n(nt, 'ShaderNodeBsdfTransparent')
    mx = _n(nt, 'ShaderNodeMixShader')
    nt.links.new(al, mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out_node(nt).inputs['Surface'])
    m.blend_method, m.shadow_method = 'BLEND', 'NONE'
    m.show_transparent_back = True                              # (False writes depth: one puff's empty corner cuts the next)
    _FOAM[key] = m
    return m


def strip(name, rows, m, parent=None):
    """a ribbon mesh: rows of [(point, tone), ...]; the tone fades the foam"""
    bm = bmesh.new()
    lay = bm.loops.layers.float_color.new('tone')
    vs = [[(bm.verts.new(p), t) for p, t in r] for r in rows]
    for a, b in zip(vs, vs[1:]):
        for i in range(len(a) - 1):
            q = (a[i], a[i + 1], b[i + 1], b[i])
            fc = bm.faces.new([v for v, _ in q])
            for l, (_, t) in zip(fc.loops, q):
                l[lay] = (t, t, t, 1)
    ob = bm_ob(name, bm, m)
    if parent:
        ob.parent = parent
    return ob


def wake(name, root, L=8.0, B=2.0, length=26.0, hexc=None, a=0.7):
    """a low soft V of foam behind a moving boat (forward +Y), just above the water; parented to the boat's path"""
    m = foam_mat(hexc or LIGHT.get('foam', '#dfe8df'), a, (0.45, 0.16), -0.5)
    for s in (-1, 1):
        rows = []
        for i in range(12):
            u = i / 11
            y = L * 0.42 - u * (length + L * 0.42)
            x = s * (B * 0.10 + B * 0.45 * min(1, u * 4) + 0.15 * u * length)
            w = 0.16 + 0.8 * u
            t = min(1, u * 7) * (1 - u) ** 1.2
            rows.append([((x - s * w * 0.6, y, 0.03), 0.0), ((x, y, 0.04), t), ((x + s * w * 0.4, y, 0.03), 0.0)])
        strip(f'{name}_w{s}', rows, m, root)
    rows = []
    for i in range(10):
        u = i / 9
        y = -L * 0.48 - u * length * 0.8
        rows.append([((-B * 0.35 - u, y, 0.025), 0.0), ((0, y, 0.035), 0.85 * (1 - u)), ((B * 0.35 + u, y, 0.025), 0.0)])
    strip(f'{name}_wt', rows, m, root)


def lap(name, pts, w=0.35, hexc=None, a=0.7, z=0.04):
    """a soft foam line along a shore or a row of piles"""
    m = foam_mat(hexc or LIGHT.get('foam', '#dfe8df'), a, (0.9, 0.9), 0.2)
    P_ = [Vector(p) for p in pts]
    rows = []
    for i, p in enumerate(P_):
        d = (P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]).normalized()
        nrm = Vector((-d.y, d.x, 0))
        rows.append([(Vector((q.x, q.y, z)), t) for q, t in ((p - nrm * w, 0.0), (p, 1.0), (p + nrm * w, 0.0))])
    ob = strip(name, rows, m)
    if LIFE:
        bake(ob, 'location', 2, FR2, [0.02 * math.sin(f / FPS * 1.7) for f in FR2], 'LINEAR')
    return ob


# ================================================================== soft smoke
_PUFF = {}
PUFF_N = [0]


def puffs(name, org, n=14, period=110, rise=9.0, wind=(2.0, 0.6), r0=0.5, r1=2.6, cols=('#3a3836', '#57534f', '#7b756d'),
          alpha=0.6, phase=0.0, bend=1.6, burst=None, seed=1, spin=25, rexp=1.5, fade0=0.55):
    """a stream of drawn soft puffs: rises, bends with the wind, swells, thins out. org(f) -> point.
    burst=(f0, f1): puffs are only born between those frames (the whistle, steam)"""
    if not LIFE:
        n = max(3, n // 2)
    rp = random.Random(seed)
    for i in range(n):
        key = (cols, alpha, i % 4)
        if key not in _PUFF:
            m = cloud_mat(f'puff{len(_PUFF)}', f'smk{i % 4}', cols, alpha, 0.0)
            nt = m.node_tree
            oi = _n(nt, 'ShaderNodeObjectInfo')
            am = nt.nodes['alpha']
            tgt = am.outputs[0].links[0].to_socket
            mu = _n(nt, 'ShaderNodeMath', operation='MULTIPLY')
            nt.links.new(am.outputs[0], mu.inputs[0])
            nt.links.new(oi.outputs['Alpha'], mu.inputs[1])
            nt.links.new(mu.outputs[0], tgt)
            _PUFF[key] = m
        PUFF_N[0] += 1
        me = bpy.data.meshes.new(f'{name}_{i}')
        me.from_pydata([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [], [(0, 1, 2, 3)])
        ul = me.uv_layers.new()
        for j, l in enumerate(me.loops):
            ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
        me.materials.append(_PUFF[key])
        ob = link(bpy.data.objects.new(f'puff_{name}_{i}', me))
        jx, jy, jr = rp.uniform(-1, 1), rp.uniform(-1, 1), rp.uniform(0.75, 1.25)
        a0, da = rp.uniform(-35, 35), rp.uniform(-spin, spin)
        locs, scl, rot, col, fr = [], [], [], [], []
        pt = None
        for f in range(N):
            tt = f / period + i / n + phase
            t = tt % 1.0
            if pt is not None and t < pt and fr:                 # the puff dies and is born again: no streak between
                pass
            pt = t
            born = f - t * period
            on = burst is None or (burst[0] <= born <= burst[1])
            o = Vector(org(max(0, born)))
            r = jr * (r0 + (r1 - r0) * t ** 0.75)
            p = o + Vector((wind[0] * t ** bend * (1 + 0.15 * jx) + jx * r * 0.25, wind[1] * t ** bend + jy * r * 0.25,
                            rise * (1 - (1 - t) ** rexp) * (1 + 0.08 * jy)))
            to = cam_at(f) - p
            fr.append(f)
            locs.append(tuple(p))
            scl.append((r, 1, r))
            rot.append((0, math.radians(a0 + da * t), math.atan2(to.y, to.x) + PI / 2))
            fade = min(1.0, t * 8) * (1.0 if t < fade0 else max(0.0, (1 - t) / (1 - fade0)))
            col.append((1, 1, 1, fade if on else 0.0))
        bake_vec(ob, 'location', fr, locs)
        bake_vec(ob, 'scale', fr, scl)
        bake_vec(ob, 'rotation_euler', fr, rot)
        bake_vec(ob, 'color', fr, col, n=4)


def haze_box(name, lo, hi, dens, aniso=0.45, col=(1.0, 0.95, 0.88)):
    if NOVOL:
        return None
    ob = box(name, [(a + b) / 2 for a, b in zip(lo, hi)], [b - a for a, b in zip(lo, hi)])
    m = blank_mat('hz_' + name)
    nt = m.node_tree
    pv = _n(nt, 'ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value, pv.inputs['Anisotropy'].default_value = dens, aniso
    pv.inputs['Color'].default_value = col + (1,)
    nt.links.new(pv.outputs['Volume'], out_node(nt).inputs['Volume'])
    ob.data.materials.append(m)
    return ob


def borrow(path, names, ns):
    """take single functions from another set's file without running the file (set04_r4's locomotive)"""
    tree_ = ast.parse(open(os.path.join(HERE, path), encoding='utf-8').read())
    got = [n for n in tree_.body if isinstance(n, ast.FunctionDef) and n.name in names]
    exec(compile(ast.Module(body=got, type_ignores=[]), path, 'exec'), ns)
    return ns


for part_ in ('landing_build.py', 'landing_people.py'):
    exec(compile(open(os.path.join(HERE, part_), encoding='utf-8').read(), part_, 'exec'), globals())
