# Shared base for SET 2 (set02_havana.py) and SET 3 (set03_colon.py), part one: scene reset, camera, haze, ropes, copied
# from set06_locks.py. exec'd by a scene that has defined HERE, SETN, TAG, ED (timings), LIGHT, CAMN. Then set23_kit.py.
import bpy, bmesh, math, os, sys, random, json, time
from mathutils import Vector, Matrix, Euler

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep4_preview', SETN))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE', 'still')
NOVOL = bool(os.environ.get('NOVOL'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
TEX = os.path.join(HERE, 'assets', SETN)
FPS, H = 24, ED['H']
N = NK = ED['SHOTS'][CAMN]
KF = list(range(0, N, 2))
sc = bpy.context.scene
for ob in list(bpy.data.objects):
    if ob.name not in globals().get('KEEP_OBS', ()):
        bpy.data.objects.remove(ob, do_unlink=True)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, N - 1
exec(compile(open(os.path.join(HERE, 'set11_kit.py'), encoding='utf-8').read(), 'set11_kit.py', 'exec'), globals())
R = random.Random(ED.get('SEED', 7))
LOG, M = [], {}


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_io(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


camd = bpy.data.cameras.new('cam23')
cam = link(bpy.data.objects.new('cam23', camd))
sc.camera = cam
camd.sensor_width = 36.0
camd.clip_start = 0.1
camd.clip_end = 9000
camd.dof.use_dof = True
CAMP = {}


def look_rot(pos, tgt, roll=0.0):
    e = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    if roll:
        e.rotate_axis('Z', roll)
    return e


def bake_camera(fn):
    """fn(f) -> (pos, target, lens, focus distance, fstop)"""
    frames = list(range(N))
    locs, rots, lens, foc = [], [], [], []
    prev = None
    for f in frames:
        p, t, L, fd, fs = fn(f)
        e = look_rot(p, t)
        if prev is not None:
            e.make_compatible(prev)
        prev = e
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
    return CAMP[min(max(f, 0), N - 1)]


def drift(f, amp=0.03, seed=1.0):
    t = f / FPS
    return Vector((amp * math.sin(t * 0.9 + seed), amp * math.sin(t * 0.7 + 2 * seed), amp * 0.6 * math.sin(t * 1.1 + seed)))


def sun_dir(elev, az):
    return Vector((math.sin(math.radians(az)) * math.cos(math.radians(elev)),
                   math.cos(math.radians(az)) * math.cos(math.radians(elev)), math.sin(math.radians(elev))))


def area(name, loc, tgt, size, energy, col, sz2=None):
    L = bpy.data.lights.new(name, 'AREA')
    L.energy, L.color = energy, col
    L.shape = 'RECTANGLE'
    L.size, L.size_y = size, sz2 or size
    ob = link(bpy.data.objects.new(name, L))
    ob.location = loc
    ob.rotation_euler = look_rot(loc, tgt)
    return ob


def hazed(m, k=None, amt=1.0):
    """distance haze on a material: mixes the surface toward the haze colour by 1 - exp(-d / k) (camera distance)"""
    k = k or LIGHT['hk']
    if m.get('hazed'):
        return m
    m['hazed'] = 1
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    lk = b.inputs['Base Color'].links
    if not lk:
        return m
    src = lk[0].from_socket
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
    mx = _n(nt, 'ShaderNodeMixRGB', blend_type='MIX')
    nt.links.new(am.outputs[0], mx.inputs['Fac'])
    nt.links.new(src, mx.inputs[1])
    mx.inputs[2].default_value = srgb(LIGHT['haze']) + (1,)
    nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    # the haze also glows a little (lit air), so far hills lift toward the sky
    em = _n(nt, 'ShaderNodeMixRGB', blend_type='MIX')
    nt.links.new(am.outputs[0], em.inputs['Fac'])
    em.inputs[1].default_value = (0, 0, 0, 1)
    em.inputs[2].default_value = tuple(c * 0.55 for c in srgb(LIGHT['haze'])) + (1,)
    nt.links.new(em.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1.0
    return m


def rope_ob(name, r=0.04, m=None):
    """a unit rope along +z from its origin: baked per frame between two moving points (rope_bake)"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=6, radius1=r, radius2=r, depth=1.0)
    bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=bm.verts)
    return bm_ob(name, bm, m or M['rope'])


def rope_bake(ob, fa, fb, frames=None, sag=0.0):
    frames = frames or list(range(N))
    locs, rots, scl = [], [], []
    prev = None
    for f in frames:
        a, b = Vector(fa(f)), Vector(fb(f))
        d = b - a
        e = d.to_track_quat('Z', 'Y').to_euler()
        if prev is not None:
            e.make_compatible(prev)
        prev = e
        locs.append(tuple(a))
        rots.append(tuple(e))
        scl.append((1, 1, d.length))
    bake_vec(ob, 'location', frames, locs, interp='LINEAR')
    bake_vec(ob, 'rotation_euler', frames, rots, interp='LINEAR')
    bake_vec(ob, 'scale', frames, scl, interp='LINEAR')
