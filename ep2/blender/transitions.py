# Ep 2 transitions that need sets of their own (the Park Row ends are in transitions_parkrow.py):
#   wire   3.7, the wire ride, first two parts: Havana at night, a telegraph key tapping under a lamp, a pulse leaves the
#          key and the camera dives after it into the wire; then INSIDE the wire: a warm copper tunnel (twisted strands,
#          binder windings, the gutta-percha / jute / iron-armour layers), Morse pulses racing ahead, light streaks, and
#          four glimpses through gaps in the insulation: telegraph poles in the Cuban night, the seabed of the Florida
#          Straits, the Florida coast before dawn, a city at dawn; then the bright end of the wire (white).
#   mine   6.2, the "mine under the ship" picture: a cutaway of Havana harbor at night, the Maine riding at her buoy, a
#          mine on the bottom under her bow and a wire along the mud to a hut on the shore; a spark runs down the wire.
#          The last frame is frozen and turned into the newspaper engraving (transitions_cut.py).
#
#   blender -b --python render/utf8.py --python ep2/blender/transitions.py -- <out_dir> [scale%] [shot]
#   frames to <out_dir>/<shot>/NNNN.png; FRAMES=a,b,c  STEP=n  FORCE=1  as in the other sets
#
# Staged, not documented: the cable is drawn as a story device (the real Havana-Key West cable of 1867 ran to Key West
# and on by land lines; a message went by relays, not one wire). The cutaway is the Journal's CLAIM drawn as a picture
# (a mine fired from shore), not what happened; the narration says nobody had seen it.
import bpy, bmesh, math, os, sys, random, time
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.normpath(os.path.join(HERE, '..', '..', 'ep1', 'blender'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else 'D:/15minhistory_renders/projects/American_Imperialism/ep2/motion_frames/transitions')
SCALE = int(argv[1]) if len(argv) > 1 else 50
SHOT = argv[2] if len(argv) > 2 else 'wire'
FPS = 24

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS


# ================================================================ helpers (the church kit's signatures, so maine_ship.py runs)
def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


MATS = {}


def mat(hexcol, rough=1.0, metal=0.0, glow=0.0):
    key = (hexcol, rough, metal, glow)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(hexcol if key == (hexcol, 1.0, 0.0, 0.0) else f'{hexcol}_{rough}_{metal}_{glow}')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(hexcol)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = 0.15 if not metal else 0.5
    if glow:
        b.inputs['Emission Color'].default_value = lin(hexcol)
        b.inputs['Emission Strength'].default_value = glow
    MATS[key] = m
    return m


def emit(hexcol, strength=1.0, name=None, shadow=False):
    key = ('E', hexcol, strength)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(name or f'E{hexcol}_{strength}')
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = lin(hexcol)
    e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(e.outputs[0], o.inputs['Surface'])
    if not shadow:
        m.shadow_method = 'NONE'
    MATS[key] = m
    return m


def fade_emit(hexcol, strength, name):
    """emission whose alpha is the object's colour alpha (keyed per object): light shafts, flares"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = lin(hexcol)
    e.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(oi.outputs['Alpha'], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(mx.outputs[0], o.inputs['Surface'])
    m.blend_method = 'BLEND'
    m.shadow_method = 'NONE'
    m.use_backface_culling = False
    return m


def _mk(name, bm, m, parent=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    if isinstance(m, str):
        m = mat(m)
    if m is not None:
        ob.data.materials.append(m)
    if parent:
        ob.parent = parent
    return ob


def box(name, x0, y0, z0, x1, y1, z1, col, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    return _mk(name, bm, col, parent)


def mesh_from(name, verts, faces, col, parent=None):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    return _mk(name, bm, col, parent)


def ico(name, loc, r, col, sub=1, sq=(1, 1, 1), parent=None, seed=0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    rr = random.Random(seed)
    for v in bm.verts:
        v.co = Vector((v.co.x * sq[0] * (1 + rr.uniform(-0.12, 0.12)), v.co.y * sq[1] * (1 + rr.uniform(-0.12, 0.12)),
                       v.co.z * sq[2] * (1 + rr.uniform(-0.12, 0.12)))) + Vector(loc)
    return _mk(name, bm, col, parent)


def cyl(name, p0, p1, r0, r1, col, n=6, parent=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bm = bmesh.new()
    rot = d.to_track_quat('Z', 'Y').to_matrix()
    ring0 = [bm.verts.new(p0 + rot @ Vector((r0 * math.cos(2 * math.pi * k / n), r0 * math.sin(2 * math.pi * k / n), 0))) for k in range(n)]
    ring1 = [bm.verts.new(p1 + rot @ Vector((r1 * math.cos(2 * math.pi * k / n), r1 * math.sin(2 * math.pi * k / n), 0))) for k in range(n)]
    for k in range(n):
        bm.faces.new((ring0[k], ring0[(k + 1) % n], ring1[(k + 1) % n], ring1[k]))
    bm.faces.new(ring0[::-1]); bm.faces.new(ring1)
    return _mk(name, bm, col, parent)


def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    sc.collection.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
    return e


class MB:
    """many parts, one mesh, one material per colour (keeps the object count down)"""

    def __init__(s):
        s.v, s.f, s.m, s.mats = [], [], [], []

    def _mi(s, m):
        if isinstance(m, str):
            m = mat(m)
        if m not in s.mats:
            s.mats.append(m)
        return s.mats.index(m)

    def quad(s, pts, m):
        i = len(s.v)
        s.v += [tuple(p) for p in pts]
        s.f.append(tuple(range(i, i + len(pts))))
        s.m.append(s._mi(m))

    def box(s, x0, y0, z0, x1, y1, z1, m, xf=None):
        P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        if xf:
            P = [tuple(xf @ Vector(p)) for p in P]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            s.quad([P[k] for k in f], m)

    def cyl(s, p0, p1, r0, r1, m, n=8, caps=True):
        p0, p1 = Vector(p0), Vector(p1)
        rot = (p1 - p0).to_track_quat('Z', 'Y').to_matrix()
        a = [p0 + rot @ Vector((r0 * math.cos(2 * math.pi * k / n), r0 * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        b = [p1 + rot @ Vector((r1 * math.cos(2 * math.pi * k / n), r1 * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        for k in range(n):
            s.quad([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], m)
        if caps:
            s.quad(a[::-1], m)
            s.quad(b, m)

    def build(s, name, parent=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        for m in s.mats:
            me.materials.append(m)
        for p, mi in zip(me.polygons, s.m):
            p.material_index = mi
            p.use_smooth = False
        me.validate()
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        if parent:
            ob.parent = parent
        return ob


def bake(idb, path, frames, vals, interp='LINEAR'):
    """write keys straight into an action"""
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(idb.name + '_act')
    vals = [tuple(v) if hasattr(v, '__len__') else (v,) for v in vals]
    ii = {'CONSTANT': 'CONSTANT', 'LINEAR': 'LINEAR', 'BEZIER': 'BEZIER'}[interp]
    for i in range(len(vals[0])):
        fc = ad.action.fcurves.find(path, index=i) or ad.action.fcurves.new(path, index=i)
        kp = fc.keyframe_points
        n0 = len(kp)
        kp.add(len(frames))
        for j, (f, v) in enumerate(zip(frames, vals)):
            p = kp[n0 + j]
            p.co = (f, float(v[i]))
            p.interpolation = ii
        fc.update()


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def smoother(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def look_quat(eye, at, up=Vector((0, 0, 1)), roll=0.0):
    d = (Vector(at) - Vector(eye)).normalized()
    q = d.to_track_quat('-Z', 'Y')
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    return q


SPR = os.path.normpath(os.path.join(HERE, '..', '..', 'tests', 'lookdev', 'assets', 'sprites'))


def card_plane(name, img, w, h, loc, emis=0.15, flat=False):
    """a Flow sprite cell as a plane (standing in XZ facing -y, or lying flat in XY): lit by the scene with a little
    emission, alpha hashed, casting a hashed (soft-edged) shadow"""
    m = bpy.data.materials.new('card_' + name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    t.interpolation = 'Cubic'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = emis
    b.inputs['Roughness'].default_value = 0.85
    b.inputs['Specular IOR Level'].default_value = 0.05
    m.blend_method = 'HASHED'
    m.shadow_method = 'HASHED'
    m.use_backface_culling = False
    if flat:
        V = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    else:
        V = [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='uv')
    for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = co
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.location = loc
    return ob


LK = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)


def facet(m, amp=0.07, scale=0.9):
    LK['texture'](m, amp, scale)


# ---------------------------------------------------------------- camera, world, render settings
cam_d = bpy.data.cameras.new('cam')
cam = bpy.data.objects.new('cam', cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = 'QUATERNION'
cam_d.sensor_width = 36
world = bpy.data.worlds.new('w')
sc.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = lin('#050505')
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = SCALE
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
ee = sc.eevee
ee.taa_render_samples = 24
ee.use_gtao, ee.gtao_distance, ee.gtao_factor = True, 0.6, 1.3
ee.use_soft_shadows = True
ee.shadow_cube_size = '1024'
ee.use_bloom, ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = True, 0.9, 0.08, 5.0
sc.use_nodes = True
ct = sc.node_tree
for n in list(ct.nodes):
    ct.nodes.remove(n)
rl = ct.nodes.new('CompositorNodeRLayers')
cb = ct.nodes.new('CompositorNodeColorBalance')                # the series' gentle split tone (look.py)
cb.correction_method = 'LIFT_GAMMA_GAIN'
cb.lift, cb.gain = (0.993, 1.0, 1.008), (1.03, 1.0, 0.96)
comp = ct.nodes.new('CompositorNodeComposite')
ct.links.new(rl.outputs['Image'], cb.inputs['Image'])
ct.links.new(cb.outputs['Image'], comp.inputs['Image'])

CAMK = {}                                                      # frame -> (eye, quat, lens, focus_dist, fstop)
FRAME_PRE = {}                                                 # frame -> callable run before that frame renders
R = random.Random(1896)

# ================================================================================================ THE WIRE RIDE
if SHOT == 'wire':
    NH = 42                                                    # Havana part: frames 0..41 (the flash on 41/42)
    NT = 72                                                    # the tunnel: frames 42..113
    N = NH + NT
    TF = list(range(N))
    K2 = list(range(0, N + 2, 2))                              # dressing on twos

    # ------------------------------------------------------------ Havana, a telegraph office at night (its own corner of
    # the world at x -200). Desk top z 0.78; the key at the origin of this corner, the lever toward -y (the operator).
    HX = Vector((-200.0, 0.0, 0.0))
    DESK, WOOD_DK, BRASS, PLASTER, SHUTTER = '#6b4630', '#4a3022', '#c99a4a', '#b9a58a', '#3f5a52'
    hb = MB()
    o = HX
    hb.box(o.x - 0.9, o.y - 0.45, 0.74, o.x + 0.9, o.y + 0.55, 0.78, mat(DESK, 0.6))
    hb.box(o.x - 0.9, o.y - 0.45, 0.0, o.x - 0.84, o.y + 0.55, 0.74, mat(WOOD_DK))
    hb.box(o.x + 0.84, o.y - 0.45, 0.0, o.x + 0.9, o.y + 0.55, 0.74, mat(WOOD_DK))
    # the wall behind the desk with a tall shuttered window open on the town
    WY = o.y + 0.62
    for (x0, x1, z0, z1) in ((-2.5, -0.95, 0, 3.4), (0.55, 2.5, 0, 3.4), (-0.95, 0.55, 0, 0.95), (-0.95, 0.55, 2.45, 3.4)):
        hb.box(o.x + x0, WY, z0, o.x + x1, WY + 0.25, z1, mat(PLASTER))
    hb.box(o.x - 1.0, WY - 0.03, 0.9, o.x + 0.6, WY + 0.25, 0.95, mat('#d8ccb4'))                 # the sill
    for s_, xs in ((-1, -0.95), (1, 0.55)):                                                        # open shutters, slatted
        for k in range(9):
            z = 1.0 + k * 0.155
            hb.box(o.x + xs + s_ * 0.02, WY - 0.65 + 0.0, z, o.x + xs + s_ * 0.05, WY - 0.0, z + 0.11, mat(SHUTTER))
    hb.box(o.x - 2.5, o.y - 3.0, -0.02, o.x + 2.5, WY, 0.0, mat('#5a3c2c'))                        # floor
    # a framed map on the wall, a clock, a pigeonhole rack (dark shapes behind the lamp)
    hb.box(o.x + 0.75, WY - 0.03, 1.25, o.x + 1.6, WY, 1.85, mat('#3a2a20'))
    hb.box(o.x + 0.8, WY - 0.04, 1.3, o.x + 1.55, WY - 0.03, 1.8, mat('#cdbb92'))
    hb.box(o.x - 2.2, WY - 0.3, 0.78, o.x - 1.2, WY, 1.6, mat(WOOD_DK))
    for i in range(4):
        for j in range(3):
            hb.box(o.x - 2.15 + i * 0.24, WY - 0.31, 0.83 + j * 0.25, o.x - 1.95 + i * 0.24, WY - 0.3, 1.03 + j * 0.25, mat('#2a1d16'))
    # message forms on the desk (bars, no lettering), an inkwell and pen, a stack of slips on a spike
    for i, (dx, dy, rz) in enumerate(((0.36, -0.16, 0.12), (0.5, 0.06, -0.05), (0.28, -0.3, 0.2))):
        xf = Matrix.Translation(o + Vector((dx, dy, 0.781 + i * 0.001))) @ Matrix.Rotation(rz, 4, 'Z')
        hb.box(-0.105, -0.15, 0, 0.105, 0.15, 0.001, mat('#efe6cf'), xf=xf)
        for r_ in range(9):
            w_ = 0.16 if r_ % 4 else 0.1
            hb.box(-0.09, 0.11 - r_ * 0.026, 0.0011, -0.09 + w_, 0.12 - r_ * 0.026, 0.0016, mat('#6c6458'), xf=xf)
    hb.cyl(o + Vector((0.22, 0.3, 0.78)), o + Vector((0.22, 0.3, 0.83)), 0.032, 0.026, mat('#1d2a30', 0.3), n=8)
    hb.cyl(o + Vector((0.22, 0.3, 0.83)), o + Vector((0.3, 0.22, 0.98)), 0.004, 0.003, mat('#2a2622'), n=5)
    hb.cyl(o + Vector((-0.6, 0.25, 0.78)), o + Vector((-0.6, 0.25, 0.93)), 0.003, 0.002, mat('#888888', 0.4, 0.8), n=4)
    for k in range(7):
        hb.box(o.x - 0.66, o.y + 0.19, 0.79 + k * 0.006, o.x - 0.54, o.y + 0.31, 0.792 + k * 0.006, mat('#e8dcc0'))
    hb.build('havana_room')
    # the key and the operator's hand: the Flow cards c_hand_key pa1 (up) / pa2 (pressed) / pa3 (lifting), standing
    # on the desk (side view); the drawn plank's top sits at the desk top, so the plank itself is hidden in the desk
    KW = 0.42
    KS = KW / 425.0
    KZ0 = 0.78 - 33 * KS
    key_cards = {}
    for c in ('pa1', 'pa2', 'pa3'):
        img = bpy.data.images.load(os.path.join(SPR, 'c_hand_key', c + '.png'), check_existing=True)
        key_cards[c] = card_plane('hand_key_' + c, img, KW, KW * img.size[1] / img.size[0], o + Vector((0, 0.0, KZ0)))
    KEY_POST = o + Vector((-KW / 2 + 36 * KS, 0.004, 0.78 + 32 * KS))
    KEY_CONTACT = o + Vector((-KW / 2 + 228 * KS, -0.004, 0.78 + 32 * KS))
    # the lamp: brass font, glass chimney (glowing), green shade
    lx = o + Vector((0.45, 0.32, 0.78))
    lm = MB()
    lm.cyl(lx, lx + Vector((0, 0, 0.02)), 0.07, 0.07, mat(BRASS, 0.35, 0.35), n=10)
    lm.cyl(lx + Vector((0, 0, 0.02)), lx + Vector((0, 0, 0.3)), 0.012, 0.012, mat(BRASS, 0.35, 0.35), n=8)
    lm.cyl(lx + Vector((0, 0, 0.3)), lx + Vector((0, 0, 0.36)), 0.055, 0.045, mat(BRASS, 0.35, 0.35), n=10)
    lm.cyl(lx + Vector((0, 0, 0.36)), lx + Vector((0, 0, 0.47)), 0.03, 0.022, emit('#ffd38a', 6.0), n=10)
    lm.cyl(lx + Vector((0, 0, 0.42)), lx + Vector((0, 0, 0.5)), 0.17, 0.06, mat('#2f6b4a', 0.5), n=12, caps=False)
    lm.build('lamp')
    L = bpy.data.lights.new('lamp', 'POINT')
    L.energy, L.color, L.shadow_soft_size = 26, (1.0, 0.78, 0.48), 0.07
    lamp_l = bpy.data.objects.new('lamp_l', L)
    sc.collection.objects.link(lamp_l)
    lamp_l.location = lx + Vector((0, 0, 0.41))
    bake(L, 'energy', K2, [26 * (1 + 0.05 * math.sin(f * 0.9) + 0.03 * math.sin(f * 2.3)) for f in K2], 'LINEAR')
    L = bpy.data.lights.new('moon', 'AREA')
    L.energy, L.color, L.size = 18, (0.55, 0.65, 0.95), 1.2
    ml = bpy.data.objects.new('moon_l', L)
    sc.collection.objects.link(ml)
    ml.location = o + Vector((-0.2, 1.4, 1.8))
    ml.rotation_euler = (math.radians(-60), 0, math.radians(180))
    # Havana through the window: rooftops, a church tower and dome, lit windows, the sky, the Morro light far off
    nb = MB()
    sky_m = emit('#1a2648', 1.0)
    nb.quad([o + Vector((-14, 12, -2)), o + Vector((14, 12, -2)), o + Vector((14, 12, 12)), o + Vector((-14, 12, 12))], sky_m)
    nb.quad([o + Vector((-14, 11.9, -2)), o + Vector((14, 11.9, -2)), o + Vector((14, 11.9, 2.2)), o + Vector((-14, 11.9, 2.2))], emit('#2c3a5e', 1.0))
    rr = random.Random(5)
    ROOF = emit('#0f1220', 1.0)
    WIN = emit('#ffbf6a', 3.0)
    for k in range(16):
        x0 = -6 + k * 0.85 + rr.uniform(-0.2, 0.2)
        w_, h_ = rr.uniform(0.6, 1.1), rr.uniform(0.4, 1.6)
        y_ = rr.uniform(4.0, 8.0)
        nb.box(o.x + x0, o.y + y_, -1, o.x + x0 + w_, o.y + y_ + 0.6, 0.3 + h_, ROOF)
        for j in range(rr.randint(0, 3)):
            wx, wz = x0 + rr.uniform(0.08, w_ - 0.15), rr.uniform(-0.2, 0.1 + h_ - 0.2)
            nb.box(o.x + wx, o.y + y_ - 0.01, wz, o.x + wx + 0.07, o.y + y_, wz + 0.11, WIN)
    nb.box(o.x - 1.2, o.y + 6.0, -1, o.x - 0.6, o.y + 6.6, 3.0, ROOF)                             # the church tower
    nb.box(o.x - 1.3, o.y + 6.0, 3.0, o.x - 0.5, o.y + 6.6, 3.15, ROOF)
    nb.cyl(o + Vector((-0.9, 6.3, 3.15)), o + Vector((-0.9, 6.3, 3.7)), 0.25, 0.02, ROOF, n=4)
    nb.box(o.x - 0.95, o.y + 5.99, 2.2, o.x - 0.85, o.y + 6.0, 2.45, WIN)
    for k in range(40):                                                                          # stars
        x_, z_ = rr.uniform(-8, 8), rr.uniform(2.5, 8)
        nb.box(o.x + x_, o.y + 11.8, z_, o.x + x_ + 0.03, o.y + 11.81, z_ + 0.03, emit('#dfe6ff', 2.0))
    nb.build('havana_night')
    morro = cyl('morro_lamp', o + Vector((3.2, 11.5, 1.6)), o + Vector((3.2, 11.5, 1.75)), 0.06, 0.06, emit('#fff2c8', 25.0), n=6)

    # the wire: from the key's rear binding post along the desk to the wall, up and out by the window
    WIRE_PTS = [KEY_POST] + [o + Vector(p) for p in ((-0.19, 0.03, 0.7845), (-0.26, 0.1, 0.7845), (-0.36, 0.22, 0.7845), (-0.46, 0.36, 0.7845),
                                                     (-0.54, 0.5, 0.7845), (-0.58, 0.6, 0.8), (-0.58, 0.6, 0.93), (-0.62, 0.6, 1.2), (-0.7, 0.62, 1.6))]
    WR = 0.004
    wb = MB()
    for a, b in zip(WIRE_PTS[:-1], WIRE_PTS[1:]):
        wb.cyl(a, b, WR, WR, mat('#5b2f1c', 0.6), n=8)                                         # cloth-covered wire
    wb.build('wire_desk')
    seglen = [(b - a).length for a, b in zip(WIRE_PTS[:-1], WIRE_PTS[1:])]
    WLEN = sum(seglen)

    def wire_at(u):
        """point and tangent at distance u along the desk wire"""
        for a, b, l in zip(WIRE_PTS[:-1], WIRE_PTS[1:], seglen):
            if u <= l:
                return a + (b - a) * (u / l), (b - a).normalized()
            u -= l
        return WIRE_PTS[-1], (WIRE_PTS[-1] - WIRE_PTS[-2]).normalized()

    # the keying, real Morse at 2 frames a unit: C (dash dot dash dot), a letter space, then a long dash that sends the
    # pulse at f 27. Cards: pa2 while down, pa3 for the two frames after each release, pa1 otherwise; between taps the
    # hand breathes (a slow rise and fall of the card's top, the plank stays put)
    TAPS = [(1, 7), (9, 11), (13, 19), (21, 23), (27, 35)]
    def keydown(f):
        return any(a <= f < b for a, b in TAPS)
    def cell(f):
        if keydown(f):
            return 'pa2'
        if any(b <= f < b + 2 for a, b in TAPS):
            return 'pa3'
        return 'pa1'
    for c, ob in key_cards.items():
        bake(ob, 'scale', TF, [((1, 1, 1 + 0.006 * math.sin(f * 0.35)) if cell(f) == c else (1e-4, 1e-4, 1e-4)) for f in TF], 'CONSTANT')
    # the spark at the contact on each tap, and the pulse that runs off down the wire
    spark = ico('spark', (0, 0, 0), 0.005, emit('#fff4d0', 14.0), sub=1)
    SL = bpy.data.lights.new('spark_l', 'POINT')
    SL.energy, SL.color, SL.shadow_soft_size = 0.0, (1.0, 0.85, 0.55), 0.005
    spark_l = bpy.data.objects.new('spark_l', SL)
    sc.collection.objects.link(spark_l)
    T_LAUNCH, T_FLASH = 27, NH - 1
    def pulse_u(f):
        if f < T_LAUNCH:
            return 0.0
        x = (f - T_LAUNCH) / (T_FLASH - T_LAUNCH)
        return 0.62 * (0.35 * x + 0.65 * x * x)                 # eased acceleration away from the key
    spos, sscale, lpos, len_ = [], [], [], []
    for f in TF:
        if f < T_LAUNCH:
            on = any(a <= f < a + 2 for a, b in TAPS)
            p = KEY_CONTACT
            spos.append(p)
            sscale.append((1.4, 1.4, 1.4) if on else (0.001,) * 3)
            lpos.append(p + Vector((0, 0, 0.01)))
            len_.append(0.25 if on else 0.0)
        else:
            p, t = wire_at(pulse_u(f))
            spos.append(p)
            sscale.append((1.3, 1.3, 1.3))
            lpos.append(p + Vector((0, 0, 0.012)))
            len_.append(0.5)
    bake(spark, 'location', TF, spos, 'LINEAR')
    bake(spark, 'scale', TF, sscale, 'CONSTANT')
    bake(spark_l, 'location', TF, lpos, 'LINEAR')
    bake(SL, 'energy', TF, len_, 'CONSTANT')
    # a glowing trail behind the pulse on the wire (a thin bright sleeve that grows from the key to the pulse)
    trail = MB()
    for a, b in zip(WIRE_PTS[:-1], WIRE_PTS[1:]):
        trail.cyl(a, b, WR * 1.12, WR * 1.12, emit('#ff9a3a', 1.1), n=8)
    trail_ob = trail.build('wire_trail')
    # (shown only on the run: scaled to zero before the launch; the far part is never in shot)
    bake(trail_ob, 'scale', TF, [(1, 1, 1) if f >= T_LAUNCH + 2 else (0.0001,) * 3 for f in TF], 'CONSTANT')
    trail_ob.location = (0, 0, 0)

    # Havana camera: a 3/4 view of the key under the lamp, a slow drift; on the launch it swings round behind the
    # pulse and dives down onto the wire
    for f in range(NH):
        e0 = HX + Vector((0.06, -0.62, 0.93))
        a0 = HX + Vector((-0.02, 0.0, 0.84))
        drift = f / NH
        eye_hold = e0 + Vector((-0.02 * drift, 0.03 * drift, -0.01 * drift))
        if f <= T_LAUNCH:
            eye, at, lens = eye_hold, a0, 40
        else:
            x = (f - T_LAUNCH) / (T_FLASH - T_LAUNCH)
            k = smoother(x / 0.75)
            u = pulse_u(f)
            p, t = wire_at(u)
            behind, _ = wire_at(max(0.0, u - 0.09 * (1 - x) - 0.02))
            dive = behind + Vector((0, 0, 0.05 * (1 - x) ** 1.6 + 0.004)) + Vector((0.02 * (1 - x), -0.0, 0))
            eye = eye_hold.lerp(dive, k)
            at = a0.lerp(p + t * 0.05, smooth(x / 0.5))
            lens = 40 - 14 * k
        fd = (Vector(at) - Vector(eye)).length
        CAMK[f] = (eye, look_quat(eye, at), lens, fd, 2.8 if f < T_LAUNCH else 4.0)

    # ------------------------------------------------------------ INSIDE THE WIRE
    # the camera's run: in at 6 m/s, eased up to 22 m/s, holding pace through the glimpses, a last surge into the light
    TS = [i / FPS for i in range(NT)]
    GLIMPSE_T = (0.8, 1.42, 2.0, 2.52)
    def vel(tau):                                               # surges between the windows, eased slower past each one
        v = 6.0 + 17.0 * smoother(tau / 0.9) + 9.0 * smoother((tau - 2.65) / 0.45)
        return v * (1.0 - 0.12 * sum(math.exp(-((tau - g_) / 0.18) ** 2) for g_ in GLIMPSE_T))   # (a breath of varied pace, no windows)
    SC = [0.0]
    for i in range(1, NT):
        SC.append(SC[-1] + 0.5 * (vel(TS[i - 1]) + vel(TS[i])) / FPS)
    S_END = SC[-1] + 2.2                                        # the bright end of the wire, just ahead of the last frame
    print('WIRE run length', round(SC[-1], 1), 'm, end at', round(S_END, 1))
    # the four glimpses, by when the camera passes them: (centre time, length m, angle range deg, name)
    GAPS = []
    for tau, ln, a0, a1, nm in ((0.8, 6.5, -60, 55, 'poles'), (1.42, 7.0, 150, 300, 'sea'), (2.0, 6.5, 120, 235, 'coast'), (2.52, 6.5, -70, 60, 'city')):
        sc_ = SC[int(tau * FPS)]
        GAPS.append((sc_ - ln * 0.5, sc_ + ln * 0.5, math.radians(a0), math.radians(a1), nm))
    print('WIRE gaps', [(g[4], round(g[0], 1), round(g[1], 1)) for g in GAPS])
    SEA_C = (GAPS[1][0] + GAPS[1][1]) / 2

    def path_pt(s):
        dip = -3.0 * 0.5 * (1 - math.cos(math.pi * clamp((s - SEA_C + 16.0) / 11.0))) + 3.0 * 0.5 * (1 - math.cos(math.pi * clamp((s - SEA_C - 5.0) / 11.0)))
        return Vector((s, 2.4 * math.sin(s / 9.0) + 0.7 * math.sin(s / 5.5 + 1.0), dip + 0.8 * math.sin(s / 6.3 + 0.4)))

    DS = 0.25
    S0, S1 = -4.0, 78.0
    SS = [S0 + i * DS for i in range(int((S1 - S0) / DS) + 1)]
    PP = [path_pt(s) for s in SS]
    TT = []
    for i in range(len(SS)):
        a, b = PP[max(0, i - 1)], PP[min(len(SS) - 1, i + 1)]
        TT.append((b - a).normalized())
    UP, RT = [], []                                             # parallel-transport frame (up, right) along the path
    u = Vector((0, 0, 1))
    for t in TT:
        u = (u - t * u.dot(t)).normalized()
        UP.append(u.copy())
        RT.append(t.cross(u).normalized())

    def frame_at(s):
        x = (s - S0) / DS
        i = int(clamp(math.floor(x), 0, len(SS) - 2))
        w = clamp(x - i)
        p = PP[i].lerp(PP[i + 1], w)
        t = TT[i].lerp(TT[i + 1], w).normalized()
        up = UP[i].lerp(UP[i + 1], w).normalized()
        return p, t, up, t.cross(up).normalized()

    def at_ring(s, th, r):
        p, t, up, rt = frame_at(s)
        return p + rt * (r * math.cos(th)) + up * (r * math.sin(th))

    ZONES = GAPS
    GAPS = []                                                   # Ellis: inside the wire the whole way, no windows
    SEA0, SEA1 = SEA_C - 13.0, SEA_C + 12.0                     # the sea cable: from the dip down to the climb out

    def sea_k(s):
        return clamp((s - SEA0) / 3.0) * (1 - clamp((s - SEA1) / 3.0))

    def in_gap(s, th, pad=0.0):
        for a, b, t0, t1, nm in GAPS:
            if a - pad <= s <= b + pad:
                thn = (th - t0) % (2 * math.pi)
                if thn <= (t1 - t0) % (2 * math.pi) + 1e-6:
                    return nm
        return None

    COPPER = mat('#c47a44', 0.32, 0.85, 0.0)
    COPPER_LT = mat('#e09a5a', 0.28, 0.85, 0.0)
    COPPER_EM = emit('#7a3412', 0.6, name='copper_glow')
    GUTTA, JUTE, ARMOUR = mat('#4c2a1a', 0.7), mat('#a8874f', 0.95), mat('#6a6e72', 0.5, 0.6)
    SEA_IN = mat('#1d3533', 0.55)
    for m in (GUTTA, JUTE, SEA_IN):
        facet(m, 0.12, 1.4)
    SE = int((min(S_END + 1.0, S1) - S0) / DS)
    # the shell: gutta-percha inside (what shows between the strands), jute and iron armour in the rims of the gaps
    NA = 32
    sb = MB()
    R_IN, R_J, R_A, R_OUT = 1.14, 1.3, 1.42, 1.56
    for i in range(SE):
        s0, s1 = SS[i], SS[i + 1]
        for j in range(NA):
            t0, t1 = 2 * math.pi * j / NA, 2 * math.pi * (j + 1) / NA
            g = in_gap((s0 + s1) / 2, (t0 + t1) / 2)
            if g:
                continue
            sb.quad([at_ring(s0, t0, R_IN), at_ring(s0, t1, R_IN), at_ring(s1, t1, R_IN), at_ring(s1, t0, R_IN)], SEA_IN if sea_k((s0 + s1) / 2) > ((i * 7 + j * 3) % 10) / 10.0 else GUTTA)
            sb.quad([at_ring(s0, t1, R_OUT), at_ring(s0, t0, R_OUT), at_ring(s1, t0, R_OUT), at_ring(s1, t1, R_OUT)], ARMOUR)
            # rims where a cell meets a gap: the cut faces show the layers as stripes
            for (sa, ta, sb_, tb, nb_s, nb_t) in (((s0, t0, s0, t1, (s0 - DS / 2), (t0 + t1) / 2)), ((s1, t1, s1, t0, (s1 + DS / 2), (t0 + t1) / 2)),
                                                 ((s1, t0, s0, t0, (s0 + s1) / 2, t0 - math.pi / NA)), ((s0, t1, s1, t1, (s0 + s1) / 2, t1 + math.pi / NA))):
                if in_gap(nb_s, nb_t):
                    for r0_, r1_, mm in ((R_IN, R_J, GUTTA), (R_J, R_A, JUTE), (R_A, R_OUT, ARMOUR)):
                        sb.quad([at_ring(sa, ta, r0_), at_ring(sb_, tb, r0_), at_ring(sb_, tb, r1_), at_ring(sa, ta, r1_)], mm)
    sb.build('wire_shell')
    # the core: 12 twisted copper strands (one turn in 40 m), every third a lighter tone, with a hot edge line
    NSTR, TWIST, HALF = 12, 2 * math.pi / 40.0, math.radians(6.5)
    st = MB()
    for k in range(NSTR):
        mm = COPPER_LT if k % 3 == 0 else COPPER
        for i in range(0, SE, 2):
            s0, s1 = SS[i], SS[min(i + 2, SE)]
            a0, a1 = 2 * math.pi * k / NSTR + TWIST * s0, 2 * math.pi * k / NSTR + TWIST * s1
            if k % 3 and in_gap((s0 + s1) / 2, (a0 + a1) / 2, pad=0.4):
                continue
            for (ra, rb) in ((0.98, 0.98),):
                st.quad([at_ring(s0, a0 - HALF, 0.98), at_ring(s0, a0 + HALF, 0.98), at_ring(s1, a1 + HALF, 0.98), at_ring(s1, a1 - HALF, 0.98)], mm)
                st.quad([at_ring(s0, a0 + HALF, 0.98), at_ring(s0, a0 + HALF * 1.1, 1.1), at_ring(s1, a1 + HALF * 1.1, 1.1), at_ring(s1, a1 + HALF, 0.98)], mm)
                st.quad([at_ring(s0, a0 - HALF * 1.1, 1.1), at_ring(s0, a0 - HALF, 0.98), at_ring(s1, a1 - HALF, 0.98), at_ring(s1, a1 - HALF * 1.1, 1.1)], mm)
            if k % 2 == 0:
                st.quad([at_ring(s0, a0 - 0.012, 0.975), at_ring(s0, a0 + 0.012, 0.975), at_ring(s1, a1 + 0.012, 0.975), at_ring(s1, a1 - 0.012, 0.975)], COPPER_EM)
    st.build('wire_strands')
    # binder windings: a brass tape band every 2.6 m, and a stylised coil (a tight helix) every 13 m
    wd = MB()
    TAPE = mat('#d9a35a', 0.35, 0.8)
    TAPE_SEA = mat('#8d969c', 0.3, 0.8)                           # in the sea cable the binders are iron armour wire
    s_ = 1.0
    while s_ < S_END:
        for j in range(NA):
            t0, t1 = 2 * math.pi * j / NA, 2 * math.pi * (j + 1) / NA
            if in_gap(s_, (t0 + t1) / 2, pad=0.3):
                continue
            wd.quad([at_ring(s_, t0, 0.95), at_ring(s_, t1, 0.95), at_ring(s_ + 0.09 + 0.08 * sea_k(s_), t1, 0.95), at_ring(s_ + 0.09 + 0.08 * sea_k(s_), t0, 0.95)], TAPE_SEA if sea_k(s_) > 0.5 else TAPE)
        s_ += 2.6
    wd.build('wire_windings')
    # light streaks fixed along the wall (they smear past), and an end: a white-gold disc that fills the tube
    lk = MB()
    rr = random.Random(11)
    for k in range(60):
        sa = rr.uniform(0, S_END - 4)
        ln = rr.uniform(1.5, 5.0)
        th = rr.uniform(0, 2 * math.pi)
        if in_gap(sa, th, 1.0) or in_gap(sa + ln, th, 1.0):
            continue
        pts = [at_ring(sa + q * ln / 6, th + TWIST * q * ln / 6, 0.9) for q in range(7)]
        for a, b in zip(pts[:-1], pts[1:]):
            lk.cyl(a, b, 0.006, 0.006, emit('#ffcf7a', 6.0), n=3, caps=False)
    lk.build('wire_streaks')
    pe, te_, ue, re_ = frame_at(S_END)
    endm = MB()
    ring_pts = [pe + re_ * (1.2 * math.cos(2 * math.pi * k / 24)) + ue * (1.2 * math.sin(2 * math.pi * k / 24)) for k in range(24)]
    endm.quad(ring_pts, emit('#fff6e0', 30.0))
    endm.build('wire_end')

    # Morse pulses racing ahead: C U B A (dash dot dash dot / dot dot dash / dash dot dot dot / dot dash), and three
    # travelling lights among them; plus moving filaments along the wall
    MORSE = '-.-. ..- -... .-'
    elems, off = [], 0.0
    for ch in MORSE:
        if ch == ' ':
            off += 0.6
            continue
        ln = 0.75 if ch == '-' else 0.22
        elems.append((off + ln / 2, ln))
        off += ln + 0.36
    TRAIN = off
    PM = emit('#fff0c4', 9.0, name='pulse')
    halo_m = fade_emit('#ffb04a', 3.0, 'pulse_halo')
    pulses = []
    for i, (o_, ln) in enumerate(elems):
        ob = cyl(f'pulse{i}', (0, 0, -ln / 2), (0, 0, ln / 2), 0.075, 0.075, PM, n=8)
        hal = cyl(f'pulse{i}_halo', (0, 0, -ln / 2 - 0.08), (0, 0, ln / 2 + 0.08), 0.16, 0.16, halo_m, n=8)
        hal.parent = ob
        hal.color = (1, 1, 1, 0.16)
        ob.rotation_mode = 'QUATERNION'
        pulses.append((ob, o_))
    plights = []
    for k in range(3):
        L = bpy.data.lights.new(f'pl{k}', 'POINT')
        L.energy, L.color, L.shadow_soft_size = 45, (1.0, 0.8, 0.5), 0.1
        L.use_shadow = False
        lo = bpy.data.objects.new(f'pl{k}', L)
        sc.collection.objects.link(lo)
        plights.append((lo, TRAIN * k / 2))
    TF_T = list(range(NH, N))
    def head(tau):
        return 3.2 + 10.5 * smooth(tau / 3.2) + (-TRAIN * 0.15)
    for ob, o_ in pulses:
        locs, rots, scl = [], [], []
        for f in TF_T:
            tau = (f - NH) / FPS
            s = SC[f - NH] + head(tau) + TRAIN * 0.6 - o_
            p, t, up, rt = frame_at(s)
            lat = 0.18 * math.sin(o_ * 2.1)
            locs.append(p + up * (-0.28) + rt * lat)
            rots.append(t.to_track_quat('Z', 'Y'))
            scl.append((smooth((s - SC[f - NH] - 1.5) / 2.0),) * 3)
        bake(ob, 'location', [NH - 1] + TF_T, [HX + Vector((0, 0, -50))] + locs, 'LINEAR')
        bake(ob, 'scale', TF_T, [tuple(max(1e-4, v) for v in x) for x in scl], 'LINEAR')
        bake(ob, 'rotation_quaternion', TF_T, rots, 'LINEAR')
    for lo, o_ in plights:
        locs = []
        for f in TF_T:
            tau = (f - NH) / FPS
            s = SC[f - NH] + head(tau) + TRAIN * 0.6 - o_
            p, t, up, rt = frame_at(s)
            locs.append(p + up * (-0.15))
        bake(lo, 'location', [NH - 1] + TF_T, [HX + Vector((0, 0, -50))] + locs, 'LINEAR')
    fil = []
    for k in range(10):
        ob = cyl(f'filament{k}', (0, 0, -1.2), (0, 0, 1.2), 0.01, 0.01, emit('#ffd890', 14.0), n=3)
        ob.rotation_mode = 'QUATERNION'
        th, sp, ph = rr.uniform(0, 2 * math.pi), rr.uniform(1.25, 1.6), rr.uniform(-6, 12)
        locs, rots = [], []
        for f in TF_T:
            i = f - NH
            s = SC[i] * sp + ph - 3.0
            p, t, up, rt = frame_at(s)
            locs.append(p + rt * (0.88 * math.cos(th + TWIST * s)) + up * (0.88 * math.sin(th + TWIST * s)))
            rots.append(t.to_track_quat('Z', 'Y'))
        bake(ob, 'location', [NH - 1] + TF_T, [HX + Vector((0, 0, -50))] + locs, 'LINEAR')
        bake(ob, 'rotation_quaternion', TF_T, rots, 'LINEAR')
    # a soft warm fill that rides with the camera so the copper never goes black
    L = bpy.data.lights.new('ride', 'POINT')
    L.energy, L.color, L.shadow_soft_size = 16, (1.0, 0.7, 0.45), 0.3
    L.use_shadow = False
    ride = bpy.data.objects.new('ride', L)
    sc.collection.objects.link(ride)

    # ---- the tunnel camera: on the path, looking a little ahead along it, a gentle roll on the bends; 18 mm
    for i in range(NT):
        f = NH + i
        s = SC[i]
        eye, t, up, rt = frame_at(s)
        at, t2, up2, rt2 = frame_at(s + 3.0)
        for a_, b_, t0_, t1_, nm_ in GAPS:                          # a glance toward each window as it goes by
            c_ = (a_ + b_) / 2
            w_ = math.exp(-((s + 1.5 - c_) / 3.2) ** 2)
            th_ = (t0_ + ((t1_ - t0_) % (2 * math.pi)) / 2)
            at = at + (rt2 * math.cos(th_) + up2 * math.sin(th_)) * (0.95 * w_)
        q = (at - eye).normalized().to_track_quat('-Z', 'Y')
        # keep the frame's up near the path's up (so the bends read as banking, not a spin)
        fwd = (at - eye).normalized()
        upv = (up - fwd * up.dot(fwd)).normalized()
        rgt = fwd.cross(upv)
        q = Matrix((rgt, upv, -fwd)).transposed().to_quaternion()
        CAMK[f] = (eye, q, 17.0, 6.0, 8.0)
    bake(ride, 'location', TF_T, [frame_at(SC[f - NH] + 1.2)[0] for f in TF_T], 'LINEAR')

    # motion blur only in the tunnel (and never across the jump from the desk into the wire)
    def pre(f):
        ee.use_motion_blur = f > NH + 1
        cam_d.clip_start = 0.002 if f < NH else 0.05
        cam_d.dof.use_dof = f < NH
    for f in TF:
        FRAME_PRE[f] = pre
    ee.motion_blur_shutter = 0.6
    ee.motion_blur_steps = 2
    ee.motion_blur_depth_scale = 100
    SHOT_FRAMES = TF

# ================================================================================================ THE MINE PICTURE
elif SHOT == 'mine':
    N = 44                                                      # 1.83 s; the spark reaches the mine on the last frames
    TF = list(range(N))
    K2 = list(range(0, N + 2, 2))
    MS = {'__name__': 'maine_ship', 'box': box, 'cyl': cyl, 'ico': ico, 'mesh_from': mesh_from, 'empty': empty, 'mat': mat, 'lin': lin}
    exec(compile(open(os.path.join(EP1, 'maine_ship.py'), encoding='utf-8').read(), os.path.join(EP1, 'maine_ship.py'), 'exec'), MS)
    M = MS['build_maine']('maine', night=True)
    M['root'].rotation_euler = (0, 0, math.pi)                  # bow to -x (toward the shore on the left)
    # the cutaway: the section plane is y = -12 (the ship's starboard side faces the lens across the water)
    WD = 13.0                                                   # harbour depth at the buoy
    W_TOP = '#173a4c'
    sec = MB()
    # the water body: a deep teal wash behind, lighter toward the surface, seen through the cut face
    wm = bpy.data.materials.new('water_back')
    wm.use_nodes = True
    nt = wm.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -WD - 3, 0.0
    rp = nt.nodes.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].color = lin('#0f3240')
    rp.color_ramp.elements[1].color = lin('#3f8f98')
    em = nt.nodes.new('ShaderNodeEmission'); o_ = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tc.outputs['Object'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], rp.inputs['Fac']); nt.links.new(rp.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs[0], o_.inputs['Surface'])
    wm.shadow_method = 'NONE'
    back = mesh_from('water_back', [(-160, 60, -WD - 6), (160, 60, -WD - 6), (160, 60, -0.05), (-160, 60, -0.05)], [(0, 1, 2, 3)], wm)
    # the harbour floor in section: mud with a darker layer below, the shore bank rising on the left to the Morro side
    MUD, MUD_DK, ROCK = '#4a4436', '#2c2820', '#38342e'
    def floor_z(x):
        return -WD + 0.4 * math.sin(x * 0.11) + (0.0 if x > -50 else min(WD + 2.2, (-50 - x) * 0.62))
    xs = [-150 + 4 * i for i in range(76)]
    for x0, x1 in zip(xs[:-1], xs[1:]):
        za, zb = floor_z(x0), floor_z(x1)
        sec.quad([(x0, -12, za - 16), (x1, -12, zb - 16), (x1, -12, zb), (x0, -12, za)], mat(MUD_DK))
        sec.quad([(x0, -12, za), (x1, -12, zb), (x1, 60, zb), (x0, 60, za)], mat(MUD))
        sec.quad([(x0, -12, za - 0.01), (x1, -12, zb - 0.01), (x1, -12, zb - 1.0), (x0, -12, za - 1.0)], mat('#5d5442'))
    # the shore: a rocky bank above water, the hut the wire runs to, the Morro and its light behind
    sec.box(-150, -12, -0.1, -52 - 0.0 * WD, 60, 2.2, mat(ROCK))
    sec.box(-66, -2, 2.2, -58, 5, 5.0, mat('#6b5a44'))                     # the firing hut
    sec.box(-67, -2.5, 5.0, -57, 5.5, 5.4, mat('#3b2c22'))
    sec.box(-62.5, -2.05, 2.8, -61.0, -2.0, 4.0, emit('#ffb860', 3.0))      # its lit door
    sec.build('section')
    hill = MB()
    for k in range(10):
        x0 = -260 + k * 22
        hill.quad([(x0, 220, -0.5), (x0 + 24, 220, -0.5), (x0 + 24, 220, 18 + 10 * math.sin(k * 1.7) - k * 1.2), (x0, 220, 16 + 10 * math.sin(k * 1.7 + 0.7) - k * 1.2)], emit('#0e1320', 1.0))
    hill.box(-210, 200, 0, -150, 230, 26, emit('#121828', 1.0))              # the Morro castle mass
    hill.cyl((-170, 205, 26), (-170, 205, 44), 3.0, 2.4, emit('#151b2c', 1.0), n=8)
    hill.build('morro_side')
    ico('morro_light', (-170, 205, 45.5), 2.0, emit('#fff2c8', 30.0), sub=1)
    # night sky above the waterline, harbour lights along the far shore
    skym = emit('#1a2446', 1.0)
    mesh_from('sky', [(-600, 400, -1), (600, 400, -1), (600, 400, 300), (-600, 400, 300)], [(0, 1, 2, 3)], skym)
    lb = MB()
    rr = random.Random(9)
    for k in range(60):
        x_ = rr.uniform(-150, 420)
        lb.box(x_, 300, 0.5 + rr.uniform(0, 6), x_ + 1.2, 301, 1.5 + rr.uniform(0, 6), emit('#ffbf6a', 5.0))
    for k in range(60):
        x_, z_ = rr.uniform(-400, 500), rr.uniform(60, 280)
        lb.box(x_, 399, z_, x_ + 0.9, 399.5, z_ + 0.9, emit('#dfe6ff', 3.0))
    lb.build('far_lights')
    # the water surface: a dark band at the cut with a light edge, and the surface plane behind (reflective sheen)
    surf = bpy.data.materials.new('surface')
    surf.use_nodes = True
    b_ = surf.node_tree.nodes['Principled BSDF']
    b_.inputs['Base Color'].default_value = lin('#0f2430')
    b_.inputs['Roughness'].default_value = 0.18
    b_.inputs['Specular IOR Level'].default_value = 0.6
    sb2 = MB()
    for i in range(80):
        x0, x1 = -52 + i * 6, -52 + (i + 1) * 6
        za, zb = 0.12 * math.sin(x0 * 0.7), 0.12 * math.sin(x1 * 0.7)
        sb2.quad([(x0, -12, za), (x1, -12, zb), (x1, 400, zb), (x0, 400, za)], surf)
        sb2.quad([(x0, -12.02, za - 0.22), (x1, -12.02, zb - 0.22), (x1, -12.02, zb + 0.02), (x0, -12.02, za + 0.02)], emit('#7fb3bd', 1.4))
    surface = sb2.build('surface')
    surface.visible_shadow = False
    # a teal veil over everything under the waterline at the cut (the water seen through the glass of the section)
    veil = fade_emit('#1b4f5c', 0.25, 'veil')
    vo = mesh_from('veil', [(-150, -12.5, -WD - 8), (330, -12.5, -WD - 8), (330, -12.5, -0.24), (-150, -12.5, -0.24)], [(0, 1, 2, 3)], veil)
    vo.color = (1, 1, 1, 0.22)
    # the mine: a horned sphere on the bottom under the forward hull, moored by a short chain, the wire off to the shore
    MX, MY = -24.0, -5.0
    mz = floor_z(MX) + 2.4
    mine_m = mat('#55504a', 0.4, 0.5)
    ico('mine', (MX, MY, mz), 2.0, mine_m, sub=2)
    for k in range(8):
        a_ = 2 * math.pi * k / 8
        d_ = Vector((math.cos(a_), 0.3 * math.sin(a_ * 2), math.sin(a_)))
        cyl(f'mine_horn{k}', Vector((MX, MY, mz)) + d_.normalized() * 1.85, Vector((MX, MY, mz)) + d_.normalized() * 2.6, 0.2, 0.13, '#3a3632', n=6)
    cyl('mine_chain', (MX, MY, mz - 1.9), (MX, MY, floor_z(MX)), 0.12, 0.12, '#4a4640', n=5)
    wpts = [Vector((MX - 2.0, MY, mz - 0.6)), Vector((MX - 4, MY * 0.6, floor_z(MX - 4) + 0.25))]
    x_ = MX - 6
    while x_ > -50:
        wpts.append(Vector((x_, MY * 0.4, floor_z(x_) + 0.25)))
        x_ -= 5
    for x_ in (-52, -54, -56):
        wpts.append(Vector((x_, -0.0, min(2.25, floor_z(x_) + 0.15))))
    wpts.append(Vector((-58.5, 0.0, 2.25)))
    wpts.append(Vector((-58.5, -2.0, 3.0)))
    wb = MB()
    for a, b in zip(wpts[:-1], wpts[1:]):
        wb.cyl(a, b, 0.28, 0.28, mat('#6a5a48', 0.6), n=6)
    wb.build('mine_wire')
    wl = [(b - a).length for a, b in zip(wpts[:-1], wpts[1:])]
    WLN = sum(wl)
    def wire_pt(u):
        for a, b, l in zip(wpts[:-1], wpts[1:], wl):
            if u <= l:
                return a + (b - a) * (u / l)
            u -= l
        return wpts[-1]
    # the spark runs from the hut down the wire to the mine; the mine glows as it arrives (the freeze frame)
    spk = ico('spark', (0, 0, 0), 0.45, emit('#fff2c0', 80.0), sub=1)
    SLm = bpy.data.lights.new('spark', 'POINT')
    SLm.energy, SLm.color, SLm.shadow_soft_size = 900, (1.0, 0.8, 0.5), 0.3
    slo = bpy.data.objects.new('spark_l', SLm)
    sc.collection.objects.link(slo)
    T_ARR = N - 3
    locs = []
    for f in TF:
        x = clamp((f - 4) / (T_ARR - 4))
        u = WLN * (1 - (0.25 * x + 0.75 * x * x))
        locs.append(wire_pt(u) + Vector((0, -0.45, 0)))
    bake(spk, 'location', TF, locs, 'LINEAR')
    bake(slo, 'location', TF, [p + Vector((0, -1.5, 2.5)) for p in locs], 'LINEAR')
    glow_m = fade_emit('#ffe2a0', 30.0, 'mine_glow')
    g_ob = ico('mine_burst', (0, 0, 0), 2.6, glow_m, sub=2)
    g_ob.location = (MX, MY, mz)
    bake(g_ob, 'color', TF, [(1, 1, 1, clamp((f - T_ARR + 1) / 2.0) * 0.9) for f in TF], 'LINEAR')
    bake(g_ob, 'scale', TF, [(1 + 0.8 * clamp((f - T_ARR + 1) / 2.0),) * 3 for f in TF], 'LINEAR')
    ray_m = fade_emit('#fff0c8', 25.0, 'mine_rays')
    for k in range(14):                                         # the burst's rays (the engraver's convention), on the last frames
        a_ = math.radians(-25 + 230 * k / 13) + 0.12 * math.sin(k * 3.1)
        ln = 5 + 2.5 * ((k * 7) % 3)
        d_ = Vector((math.cos(a_), 0, math.sin(a_)))
        sd = Vector((-d_.z, 0, d_.x))
        c_ = Vector((MX, MY - 1.0, mz))
        ob = mesh_from(f'ray{k}', [c_ + sd * 0.5, c_ + d_ * ln, c_ - sd * 0.5], [(0, 1, 2)], ray_m)
        bake(ob, 'color', TF, [(1, 1, 1, clamp((f - T_ARR) / 2.0) * 0.85) for f in TF], 'LINEAR')
    trail_m = fade_emit('#ffb050', 12.0, 'wire_trail')
    for i, (a, b) in enumerate(zip(wpts[:-1], wpts[1:])):     # the wire glows behind the spark as it passes
        ob = cyl(f'wtrail{i}', a, b, 0.36, 0.36, trail_m, n=6)
        u0 = sum(wl[:i])
        bake(ob, 'color', TF, [(1, 1, 1, 0.55 if WLN * (1 - (0.25 * clamp((f - 4) / (T_ARR - 4)) + 0.75 * clamp((f - 4) / (T_ARR - 4)) ** 2)) <= u0 + wl[i] else 0.0) for f in TF], 'CONSTANT')
    # light: a cold night key from high left, lamps on the ship, a dim fill
    so = bpy.data.objects.new('moon', bpy.data.lights.new('moon', 'SUN'))
    sc.collection.objects.link(so)
    so.data.energy, so.data.color = 1.6, (0.62, 0.72, 1.0)
    so.rotation_euler = (math.radians(55), math.radians(-25), math.radians(-20))
    bpy.context.view_layer.update()
    for i, (p, kind) in enumerate(M['lamps'][:14]):
        wp = M['root'].matrix_world @ Vector(p)
        ico(f'mlamp{i}', wp, 0.25, emit('#ffd28a', 12.0), sub=1)
    world.node_tree.nodes['Background'].inputs['Color'].default_value = lin('#3a4a6a')
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.25
    for m in bpy.data.materials:
        if m.use_nodes and not any(n.type in ('EMISSION', 'TEX_IMAGE') for n in m.node_tree.nodes) and m.name not in ('surface',):
            facet(m, 0.06, 0.3)
    # bubbles rising from the mine's moorings, fish, the hull's lamps on the water: life before the freeze
    for k in range(18):
        x_ = MX + rr.uniform(-3, 3)
        ob = ico(f'mb{k}', (0, 0, 0), rr.uniform(0.08, 0.18), emit('#9fd3d3', 1.2))
        ph = rr.uniform(0, 6)
        bake(ob, 'location', K2, [(x_ + 0.2 * math.sin(f * 0.4 + k), -2.0, mz + ((f / FPS * 2.0 + ph) % (abs(mz) - 0.5))) for f in K2], 'CONSTANT')
    for k in range(6):
        ob = mesh_from(f'mfish{k}', [(0.9, 0, 0), (0, 0, 0.32), (-0.6, 0, 0), (0, 0, -0.28), (-1.0, 0, 0.3), (-1.0, 0, -0.3)], [(0, 1, 2, 3), (2, 4, 5)], emit('#2a5560', 1.0))
        x0, z0, sp = rr.uniform(-60, 20), rr.uniform(-WD + 2, -3), rr.uniform(0.8, 1.6) * rr.choice((-1, 1))
        if sp < 0:
            ob.rotation_euler = (0, 0, math.pi)
        bake(ob, 'location', K2, [(x0 + sp * f / FPS, -4.0, z0 + 0.2 * math.sin(f * 0.2 + k)) for f in K2], 'CONSTANT')
    # the camera: across the section, level, framing the hut and wire on the left, the mine, the hull; a slow push
    for f in TF:
        x = smooth(f / (N - 1))
        eye = Vector((-25.0, -90.0, -1.4)).lerp(Vector((-26.5, -82.0, -1.6)), x)
        at = Vector((-25.0, 0.0, -1.4)).lerp(Vector((-26.5, 0.0, -1.6)), x)
        CAMK[f] = (eye, look_quat(eye, at), 40.0, (at - eye).length, 11.0)
    cam_d.clip_start, cam_d.clip_end = 0.5, 2000
    cam_d.dof.use_dof = False
    ee.use_ssr = True
    SHOT_FRAMES = TF

# ================================================================ render
os.makedirs(os.path.join(OUT, SHOT), exist_ok=True)
fr = os.environ.get('FRAMES', 'all')
todo = SHOT_FRAMES if fr == 'all' else [int(v) for v in fr.split(',') if v]
todo = todo[::int(os.environ.get('STEP', '1'))]
fks = sorted(CAMK)
bake(cam, 'location', fks, [CAMK[f][0] for f in fks], 'LINEAR')
bake(cam, 'rotation_quaternion', fks, [CAMK[f][1] for f in fks], 'LINEAR')
bake(cam_d, 'lens', fks, [CAMK[f][2] for f in fks], 'LINEAR')
bake(cam_d, 'dof.focus_distance', fks, [CAMK[f][3] for f in fks], 'LINEAR')
bake(cam_d, 'dof.aperture_fstop', fks, [CAMK[f][4] for f in fks], 'LINEAR')
if SHOT == 'mine':
    cam_d.dof.use_dof = False
else:
    cam_d.dof.use_dof = True
sc.frame_start, sc.frame_end = SHOT_FRAMES[0], SHOT_FRAMES[-1]
for f in todo:
    path = os.path.join(OUT, SHOT, f'{f:04d}.png')
    if os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    if f in FRAME_PRE:
        FRAME_PRE[f](f)
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', SHOT, f, round(time.time() - t, 2), 's', flush=True)
