# Ep 4 SET 6: Miraflores Locks, Aug 15, 1914 (ch 5) and Dec 31, 1999 (ch 12), plus the ch 12 late-afternoon wide.
# Spec: <P>/ep4/scenes/set06_locks_BUILDSPEC.md. Log: ep4/blender/NOTES_set06.md.
#
#   blender -b --factory-startup --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
#           --python ep4/blender/set06_locks.py -- <out_dir> [scale%]          (Blender 4.1, EEVEE legacy)
# Environment:
#   CAM=s06_01..s06_07   the shot (set06_edit.py: frames incl. 24-frame handles)
#   MODE=still|move      still: FRAMES=a,b (default 24 and the last body frame) -> <out>/set06_<cam>_f<frame>.png
#                        move: every frame -> <out>/<cam>/0000.png ... (resumable; FORCE=1 redoes)
#   DIR=down|up          1914: the Ancon is LOWERED at Miraflores (south-bound, the fact: default); up = the script's
#                        "rises". s06_05 (ch 12) is always up.
#   NOVOL=1 no volume boxes    LIFE=0 no gulls / smoke / flag wave    SAMPLES (24; 48 on card-swap frames in move mode)
# Layout (metres): +y up-canal ("north"), +x east, z 0 = the lower-lock coping. West chamber x -42.5..-9 (the ships'),
# centre wall -9..9, east chamber 9..42.5, side walls 17 m. Lower gates y -150 (the Pacific reach south of them),
# middle gates y +150, upper lock coping z +8.5 beyond. Water: lower pool -11, upper pool of the lower lock -2.5,
# upper lock +6. Chamber floor -24.
import bpy, bmesh, math, os, sys, random, json, time
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep4_preview', 'set06'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE', 'still')
CAMN = os.environ.get('CAM', 's06_01')
LIFE = os.environ.get('LIFE', '1') != '0'
NOVOL = bool(os.environ.get('NOVOL'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
TEX = os.path.join(HERE, 'assets', 'set06')
ED = {}
exec(compile(open(os.path.join(HERE, 'set06_edit.py'), encoding='utf-8').read(), 'set06_edit.py', 'exec'), ED)
FPS = 24
N = ED['SHOTS'][CAMN]
NK = N
KF = list(range(0, N, 2))
ERA = ED['ERA'].get(CAMN, '1914')
Y99 = ERA == '1999'
DIRN = 'up' if CAMN == 's06_05' else os.environ.get('DIR', 'down')

sc = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, N - 1
exec(compile(open(os.path.join(HERE, 'set11_kit.py'), encoding='utf-8').read(), 'set11_kit.py', 'exec'), globals())
random.seed(1914)
R = random.Random(815)
LOG = []


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_io(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


# ================================================================== the camera (first: the haze and clouds need it)
camd = bpy.data.cameras.new('cam')
cam = link(bpy.data.objects.new('cam', camd))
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


# ================================================================== light and colour script
LIGHT = {   # sun elev, az (compass, where the light comes FROM), energy, colour; sky zenith, horizon, glow; haze
    '1914': dict(elev=38, az=115, e=4.2, col=(1.0, 0.95, 0.86), zen='#7fa7c9', hor='#efe3c8', glow='#fff4dc',
                 glow_k=0.5, haze='#d9dccf', hk=1400.0, amb=0.55, cloud='#f4ead6', cloud_sh='#c9c3b8'),
    'pm': dict(elev=14, az=250, e=3.6, col=(1.0, 0.80, 0.56), zen='#86a3bf', hor='#efcf9c', glow='#ffd9a0',
               glow_k=0.9, haze='#e2c9a4', hk=1100.0, amb=0.5, cloud='#f6dcb4', cloud_sh='#b9a8a8'),
    # (Dec 4 fact check: Panama's flag went up at NOON on Dec 31, 1999; the U.S. flag had come down on Dec 30. The 1999
    #  shots are a high, clean noon: the sun 58 degrees up in the south at latitude 9 N, hard shadows, a deep sky)
    '1999': dict(elev=58, az=182, e=5.2, col=(1.0, 0.97, 0.90), zen='#2f62a6', hor='#cfdbe0', glow='#fffaf0',
                 glow_k=0.35, haze='#cbd6da', hk=1700.0, amb=0.5, cloud='#fbf8f0', cloud_sh='#b7bfca'),
}[ERA]

sun = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')))
sun.data.color = LIGHT['col']
sun.data.angle = math.radians(0.5)
sun.data.use_contact_shadow = True
sun.data.contact_shadow_distance = 0.4
sun.data.shadow_cascade_max_distance = 420
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.8


def sun_dir(elev, az):
    return Vector((math.sin(math.radians(az)) * math.cos(math.radians(elev)),
                   math.cos(math.radians(az)) * math.cos(math.radians(elev)), math.sin(math.radians(elev))))


SUND = sun_dir(LIGHT['elev'], LIGHT['az'])
sun.rotation_euler = (-SUND).to_track_quat('-Z', 'Y').to_euler()
sun.data.energy = LIGHT['e']

world = bpy.data.worlds.new('w06')
sc.world = world
world.use_nodes = True


def build_sky():
    """a designed sky: horizon-to-zenith ramp on the view direction, a warm glow around the sun, a pale band low down"""
    nt = world.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bgn = nt.nodes.new('ShaderNodeBackground')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nrm = nt.nodes.new('ShaderNodeVectorMath')
    nrm.operation = 'NORMALIZE'
    nt.links.new(tc.outputs['Generated'], nrm.inputs[0])
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nrm.outputs[0], sp.inputs[0])
    rp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(sp.outputs['Z'], rp.inputs[0])
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.0, srgb(LIGHT['hor']) + (1,)
    el[1].position, el[1].color = 0.45, srgb(LIGHT['zen']) + (1,)
    e2 = el.new(0.06)
    hc = [min(1.0, c * 1.04) for c in srgb(LIGHT['hor'])]
    e2.color = tuple(hc) + (1,)
    dot = nt.nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    nt.links.new(nrm.outputs[0], dot.inputs[0])
    dot.inputs[1].default_value = tuple(SUND)
    pw = nt.nodes.new('ShaderNodeMath')
    pw.operation = 'POWER'
    mx0 = nt.nodes.new('ShaderNodeMath')
    mx0.operation = 'MAXIMUM'
    nt.links.new(dot.outputs['Value'], mx0.inputs[0])
    mx0.inputs[1].default_value = 0.0
    nt.links.new(mx0.outputs[0], pw.inputs[0])
    pw.inputs[1].default_value = 6.0
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    nt.links.new(pw.outputs[0], mul.inputs[0])
    mul.inputs[1].default_value = LIGHT['glow_k']
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'ADD'
    nt.links.new(mul.outputs[0], mix.inputs['Fac'])
    nt.links.new(rp.outputs[0], mix.inputs[1])
    mix.inputs[2].default_value = srgb(LIGHT['glow']) + (1,)
    nt.links.new(mix.outputs[0], bgn.inputs['Color'])
    bgn.inputs['Strength'].default_value = 1.0
    # the ambient seen by surfaces is weaker than the sky itself (Light Path: camera rays see the full sky)
    lp = nt.nodes.new('ShaderNodeLightPath')
    bg2 = nt.nodes.new('ShaderNodeBackground')
    nt.links.new(mix.outputs[0], bg2.inputs['Color'])
    bg2.inputs['Strength'].default_value = LIGHT['amb']
    ms = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], ms.inputs['Fac'])
    nt.links.new(bg2.outputs[0], ms.inputs[1])
    nt.links.new(bgn.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs['Surface'])


build_sky()


def area(name, loc, tgt, size, energy, col, sz2=None):
    L = bpy.data.lights.new(name, 'AREA')
    L.energy, L.color = energy, col
    L.shape = 'RECTANGLE'
    L.size, L.size_y = size, sz2 or size
    ob = link(bpy.data.objects.new(name, L))
    ob.location = loc
    ob.rotation_euler = look_rot(loc, tgt)
    return ob


# ================================================================== materials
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


def zramp(nt, zsock, stops, lo=-26.0, hi=2.0):
    """a colour ramp on world z (metres): positions are mapped from [lo, hi] into the ramp's 0..1"""
    mr = _n(nt, 'ShaderNodeMapRange')
    nt.links.new(zsock, mr.inputs['Value'])
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = lo, hi
    return _ramp(nt, mr.outputs['Result'], [((z - lo) / (hi - lo), c) for z, c in stops])


def concrete(name, hexc='#d6cbb2', wet=True, k_haze=None):
    """the lock walls: base x facets x blotches, pour lines every 1.52 m (z), monolith joints every 11 m (y), weeping
    streaks, a wet / algae band from the low to the high water line (darker, glossier), a scuffed band at the water"""
    m = surf(name, hexc, rough=0.88, facet=0.05, blot=0.11, streak=0.22, joints={'axis': 'z', 'every': 1.524})
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    src = b.inputs['Base Color'].links[0].from_socket
    geo = _n(nt, 'ShaderNodeNewGeometry')
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs[0])
    wr = _n(nt, 'ShaderNodeMath', operation='WRAP')
    nt.links.new(sep.outputs['Y'], wr.inputs[0])
    wr.inputs[1].default_value, wr.inputs[2].default_value = 0.0, 11.0
    f = _ramp(nt, wr.outputs[0], [(0.0, (0.66,) * 3), (0.004, (1.0,) * 3)])
    out = _mix(nt, src, f)
    if wet:
        no = _n(nt, 'ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = 0.6
        nt.links.new(geo.outputs['Position'], no.inputs['Vector'])
        ad = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD')
        nt.links.new(no.outputs['Fac'], ad.inputs[0])
        ad.inputs[1].default_value = 1.2
        nt.links.new(sep.outputs['Z'], ad.inputs[2])
        wetc = zramp(nt, ad.outputs[0], [(-26.0, srgb('#5e6650')), (-11.5, srgb('#6f7158')), (-10.6, srgb('#8f8a72')),
                                         (-3.4, srgb('#9c9682')), (-1.6, (1, 1, 1))])
        out = _mix(nt, out, wetc)
        # scuffs: darker horizontal smears where hulls and fenders rub, between -9 and -3
        sm = _n(nt, 'ShaderNodeTexNoise')
        mp = _n(nt, 'ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (0.08, 0.08, 3.0)
        nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
        nt.links.new(mp.outputs[0], sm.inputs['Vector'])
        sm.inputs['Scale'].default_value = 1.5
        f2 = _ramp(nt, sm.outputs['Fac'], [(0.58, (1.0,) * 3), (0.7, (0.78,) * 3)])
        band = zramp(nt, sep.outputs['Z'], [(-9.5, (0.0,) * 3), (-8.5, (1.0,) * 3), (-3.0, (1.0,) * 3), (-2.0, (0.0,) * 3)])
        mixf = _n(nt, 'ShaderNodeMixRGB', blend_type='MIX')
        nt.links.new(band, mixf.inputs['Fac'])
        mixf.inputs[1].default_value = (1, 1, 1, 1)
        nt.links.new(f2, mixf.inputs[2])
        out = _mix(nt, out, mixf.outputs[0])
        rr = zramp(nt, sep.outputs['Z'], [(-11.0, (0.35,) * 3), (-2.6, (0.5,) * 3), (-1.8, (0.88,) * 3)])
        nt.links.new(rr, b.inputs['Roughness'])
    nt.links.new(out, b.inputs['Base Color'])
    return hazed(m, k_haze, 0.9)


def steel(name, hexc='#3c3f42', rivet_k=1.0):
    """riveted steel (gate leaves): base x blotches x rust streaks, rivet rows and plate seams from rivets.png in
    object space (box projection, 1 m tile), bumped"""
    m = surf(name, hexc, rough=0.55, facet=0.04, blot=0.12, streak=0.25, spec=0.3)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    src = b.inputs['Base Color'].links[0].from_socket
    tc = _n(nt, 'ShaderNodeTexCoord')
    mp = _n(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.5, 0.5, 0.5)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    t = _n(nt, 'ShaderNodeTexImage')
    t.image = bpy.data.images.load(os.path.join(TEX, 'rivets.png'), check_existing=True)
    t.image.colorspace_settings.name = 'Non-Color'
    t.projection = 'BOX'
    t.projection_blend = 0.2
    nt.links.new(mp.outputs[0], t.inputs['Vector'])
    f = _ramp(nt, t.outputs['Color'], [(0.25, (0.7,) * 3), (0.5, (1.0,) * 3), (0.75, (1.25,) * 3)])
    out = _mix(nt, src, f)
    nt.links.new(out, b.inputs['Base Color'])
    bp = _n(nt, 'ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.5 * rivet_k
    bp.inputs['Distance'].default_value = 0.02
    nt.links.new(t.outputs['Color'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return hazed(m, None, 0.8)


def water_mat(name):
    """distant, moving water with air: dark teal, low roughness (sky and sun in it), a fine travelling ripple bump
    (4D noise, W keyed), slow lighter foam lanes drifting; never splashy"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    base = {'1914': '#2c5c60', 'pm': '#35575a', '1999': '#285866'}[ERA]
    b.inputs['Roughness'].default_value = 0.06
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.6
    geo = _n(nt, 'ShaderNodeNewGeometry')
    mp = _n(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 0.45, 1.0)
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
    no = _n(nt, 'ShaderNodeTexNoise', noise_dimensions='4D')
    no.inputs['Scale'].default_value = 1.1
    no.inputs['Detail'].default_value = 6.0
    no.inputs['Roughness'].default_value = 0.6
    nt.links.new(mp.outputs[0], no.inputs['Vector'])
    no.name = 'ripple'
    bp = _n(nt, 'ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.22
    bp.inputs['Distance'].default_value = 0.05
    nt.links.new(no.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    fo = _n(nt, 'ShaderNodeTexNoise', noise_dimensions='4D')
    fo.name = 'foam'
    mp2 = _n(nt, 'ShaderNodeMapping')
    mp2.inputs['Scale'].default_value = (0.05, 0.012, 1.0)
    nt.links.new(geo.outputs['Position'], mp2.inputs['Vector'])
    nt.links.new(mp2.outputs[0], fo.inputs['Vector'])
    fo.inputs['Scale'].default_value = 3.0
    fo.inputs['Detail'].default_value = 4.0
    col = _ramp(nt, fo.outputs['Fac'], [(0.0, srgb(base)), (0.62, srgb(base)), (0.75, tuple(min(1, c * 1.5 + 0.03) for c in srgb(base)))])
    nt.links.new(col, b.inputs['Base Color'])
    WATER_NODES.append((no, fo))
    return m


WATER_NODES = []


def animate_water():
    if not LIFE:
        return
    for no, fo in WATER_NODES:
        for f in (0, N - 1):
            no.inputs['W'].default_value = f / FPS * 0.35
            no.inputs['W'].keyframe_insert('default_value', frame=f)
            fo.inputs['W'].default_value = f / FPS * 0.05
            fo.inputs['W'].keyframe_insert('default_value', frame=f)
    for a in bpy.data.materials:
        if a.node_tree and a.node_tree.animation_data and a.node_tree.animation_data.action:
            for fc in a.node_tree.animation_data.action.fcurves:
                for k in fc.keyframe_points:
                    k.interpolation = 'LINEAR'


M = {}
M['conc'] = concrete('lk_conc')
M['conc_top'] = hazed(surf('lk_coping', '#cfc4ab', rough=0.9, facet=0.05, blot=0.12, dust_top=0.05,
                           joints={'axis': 'y', 'every': 3.0}), None, 0.9)
M['conc_dry'] = concrete('lk_conc_dry', '#d3c8ae', wet=False)
M['steel'] = steel('lk_steel')
M['steel_d'] = steel('lk_steel_d', '#2c2e30', 0.7)
M['rail'] = surf('lk_rail', '#5a5550', rough=0.35, spec=0.6, blot=0.05)
M['rack'] = surf('lk_rack', '#3f3a35', rough=0.4, spec=0.5, joints={'axis': 'y', 'every': 0.15})
M['iron'] = surf('lk_iron', '#2b2a28', rough=0.5, spec=0.35, blot=0.1)
M['black'] = surf('lk_black', '#1e1c1a', rough=0.5, blot=0.06)
M['white'] = surf('lk_white', '#ece5d4', rough=0.6, blot=0.06, streak=0.08)
M['stucco'] = hazed(surf('lk_stucco', '#e6dbc1', blot=0.08, facet=0.04, streak=0.1, grime=0.15, grime_h=1.2), None, 0.9)
M['tile'] = hazed(surf('lk_tile', '#b2552f', rough=0.7, blot=0.1, joints={'axis': 'z', 'every': 0.35}), None, 0.9)
M['window'] = surf('lk_window', '#2a2b2e', rough=0.2, spec=0.5, blot=0.0, facet=0.0)
M['deck'] = surf('sh_deck', '#9c8159', rough=0.7, blot=0.08, grain='x', plank={'w': 0.15, 'l': 6.0, 'axis': 'x'})
M['red'] = surf('sh_red', '#913a2f', rough=0.6, blot=0.08)
M['tan'] = surf('sh_tan', '#c4a36b', rough=0.5, blot=0.06)
M['mule'] = surf('mu_body', '#7f8172', rough=0.55, blot=0.08, streak=0.1, spec=0.25)
M['mule_roof'] = surf('mu_roof', '#4f524b', rough=0.6, blot=0.08)
M['mule99'] = surf('mu99_body', '#b8bcbd', rough=0.35, blot=0.05, spec=0.5)
M['mule99_b'] = surf('mu99_band', '#2f4f7f', rough=0.4)
M['brass'] = surf('lk_brass', '#b08a3a', rough=0.3, spec=0.6)
M['grass'] = hazed(surf('ld_grass', '#6f8a45', blot=0.18, facet=0.1), None, 1.0)
M['rope'] = surf('lk_rope', '#2a2622', rough=0.8, blot=0.0, facet=0.0)
M['rope_w'] = surf('lk_ropew', '#cfc6b2', rough=0.8, blot=0.0, facet=0.0)
M['water'] = water_mat('lk_water')
M['lamp_on'] = emat('lk_lamp_on', '#ffd9a0', 0.6)


def stick(name, a, b, r, m, n=6):
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=n, radius1=r, radius2=r, depth=d.length)
    ob = bm_ob(name, bm, m)
    ob.location = (a + b) / 2
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return ob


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


def parent_keep(ch, par):
    ch.parent = par
    ch.matrix_parent_inverse = par.matrix_world.inverted()


# ================================================================== the locks
XW = (-60.0, -42.5)          # west side wall
XC = (-9.0, 9.0)             # centre wall
XE = (42.5, 60.0)            # east side wall
Y0, YG, YM, Y1 = -262.0, -150.0, 150.0, 452.0     # walls start, lower gates, middle gates, walls end
ZF, ZTOP, ZUP = -24.0, 0.0, 8.5
CH_W = (-42.5, -9.0)
CH_E = (9.0, 42.5)
CXW = sum(CH_W) / 2          # -25.75 the west chamber centre line
NICHE = 4.1                  # gate recess depth, from YG to YG + 21
TRACK_W, TRACK_C = -45.5, -5.5   # the west chamber's towing tracks (west wall, centre wall)


def wall_block(name, x0, x1, y0, y1, z0, z1, m=None):
    ob = box(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m or M['conc'])
    return ob


def build_walls():
    # lower lock + approach (coping z 0): side walls and centre wall, with the gate niches at the lower gates
    for nm, (x0, x1), niche_side in (('wW', XW, +1), ('wC', XC, 0), ('wE', XE, -1)):
        segs = [(Y0, YG), (YG + 21.0, YM)]
        for i, (a, b) in enumerate(segs):
            wall_block(f'{nm}_{i}', x0, x1, a, b, ZF, ZTOP)
        # the niche stretch: the wall pulled back from the chamber face(s)
        if niche_side == +1:
            wall_block(f'{nm}_n', x0, x1 - NICHE, YG, YG + 21, ZF, ZTOP)
            wall_block(f'{nm}_nt', x1 - NICHE, x1, YG, YG + 21, ZTOP - 0.9, ZTOP)        # the coping bridges over
        elif niche_side == -1:
            wall_block(f'{nm}_n', x0 + NICHE, x1, YG, YG + 21, ZF, ZTOP)
            wall_block(f'{nm}_nt', x0, x0 + NICHE, YG, YG + 21, ZTOP - 0.9, ZTOP)
        else:
            wall_block(f'{nm}_n', x0 + NICHE, x1 - NICHE, YG, YG + 21, ZF, ZTOP)
            wall_block(f'{nm}_ntw', x0, x0 + NICHE, YG, YG + 21, ZTOP - 0.9, ZTOP)
            wall_block(f'{nm}_nte', x1 - NICHE, x1, YG, YG + 21, ZTOP - 0.9, ZTOP)
        # the upper lock (coping z 8.5) from the middle gates north
        wall_block(f'{nm}_up', x0, x1, YM, Y1, ZF, ZUP)
        # coping slabs (a separate top surface, a shade lighter, slab joints)
        box(f'{nm}_cop', ((x0 + x1) / 2, (Y0 + YM) / 2, ZTOP + 0.06), (x1 - x0 + 0.3, YM - Y0, 0.12), M['conc_top'])
        box(f'{nm}_copu', ((x0 + x1) / 2, (YM + Y1) / 2, ZUP + 0.06), (x1 - x0 + 0.3, Y1 - YM, 0.12), M['conc_top'])
    # the step between the levels: the incline blocks the mules climb (on each wall, y 150 -> 176)
    for nm, xc in (('iW', TRACK_W), ('iC', TRACK_C), ('iC2', -TRACK_C), ('iE', -TRACK_W)):
        bm = bmesh.new()
        L = 26.0
        vs = [(-1.6, 0, 0), (1.6, 0, 0), (1.6, L, ZUP), (-1.6, L, ZUP), (-1.6, L, 0), (1.6, L, 0)]
        v = [bm.verts.new(p) for p in vs]
        for fc in ((0, 1, 2, 3), (0, 3, 4), (1, 5, 2), (3, 2, 5, 4), (0, 4, 5, 1)):
            bm.faces.new([v[i] for i in fc])
        ob = bm_ob(nm, bm, M['conc_top'])
        ob.location = (xc, YM - L + 0.01 - 0.0, ZTOP + 0.0)
        ob.location.y = YM - L
    # chamber floors (dark, wet)
    box('floorW', (CXW, 0, ZF - 0.5), (33.5, 2 * YM - 2 * Y0, 1.0), surf('lk_floor', '#3d4237'))
    box('floorE', (-CXW, 0, ZF - 0.5), (33.5, 2 * YM - 2 * Y0, 1.0), surf('lk_floor2', '#3d4237'))


def build_coping_dressing():
    """bollards, edge railing posts and pipe rail, recessed ladders, lamp posts, the towing and return tracks"""
    faces = [(-42.5, +1, Y0 + 2, YM - 2), (-9.0, -1, Y0 + 2, YM - 2), (9.0, +1, Y0 + 2, YM - 2), (42.5, -1, Y0 + 2, YM - 2)]
    bm_b, bm_r, bm_l = bmesh.new(), bmesh.new(), bmesh.new()
    for xf, s, ya, yb in faces:
        xe = xf - s * 0.6           # the edge line, on the coping
        y = ya
        while y < yb:
            if not (YG - 1 < y < YG + 22):
                bm_box(bm_r, (xe - s * 0.0, y, ZTOP + 0.55), (0.07, 0.07, 1.0))
            y += 2.4
        for y0, y1 in ((ya, YG - 1), (YG + 22, yb)):
            bm_box(bm_r, (xe, (y0 + y1) / 2, ZTOP + 1.02), (0.06, y1 - y0, 0.06))
            bm_box(bm_r, (xe, (y0 + y1) / 2, ZTOP + 0.6), (0.04, y1 - y0, 0.04))
        y = ya + 7
        while y < yb:
            if not (YG - 4 < y < YG + 24):
                bmesh.ops.create_cone(bm_b, cap_ends=True, segments=10, radius1=0.32, radius2=0.26, depth=0.7,
                                      matrix=Matrix.Translation((xf - s * 1.4, y, ZTOP + 0.35)))
                bmesh.ops.create_cone(bm_b, cap_ends=True, segments=10, radius1=0.4, radius2=0.4, depth=0.1,
                                      matrix=Matrix.Translation((xf - s * 1.4, y, ZTOP + 0.74)))
            y += 18.0
        # recessed ladders down the chamber face: a dark slot with rungs
        y = ya + 22
        while y < yb:
            if not (YG - 4 < y < YG + 24):
                bm_box(bm_l, (xf - s * 0.01, y, (ZF + ZTOP) / 2), (0.05, 0.9, ZTOP - ZF))
                for z in range(int(ZF) + 1, int(ZTOP)):
                    bm_box(bm_r, (xf + s * 0.12, y, z + 0.3), (0.06, 0.62, 0.05))
                bm_box(bm_r, (xf + s * 0.12, y - 0.33, (ZF + ZTOP) / 2), (0.06, 0.05, ZTOP - ZF))
                bm_box(bm_r, (xf + s * 0.12, y + 0.33, (ZF + ZTOP) / 2), (0.06, 0.05, ZTOP - ZF))
            y += 44.0
    bm_ob('bollards', bm_b, M['iron'])
    bm_ob('railings', bm_r, M['iron'])
    bm_ob('ladder_slots', bm_l, surf('lk_slot', '#2f3029', blot=0.0))
    # towing tracks (two rails + the centre rack) and return tracks, on the coping, from the approach to the incline
    for xc in (TRACK_W, TRACK_C, -TRACK_C, -TRACK_W):
        for dx, m, w, h in ((-0.76, M['rail'], 0.08, 0.16), (0.76, M['rail'], 0.08, 0.16), (0.0, M['rack'], 0.16, 0.2)):
            box(f'tr_{xc}_{dx}', (xc + dx, (Y0 + YM - 26) / 2, ZTOP + 0.12 + h / 2), (w, YM - 26 - Y0, h), m)
            st = stick(f'tri_{xc}_{dx}', (xc + dx, YM - 26, ZTOP + 0.12 + h), (xc + dx, YM, ZUP + 0.12 + h), w * 0.7, m, n=4)
        box(f'trslot_{xc}', (xc - 1.3, (Y0 + YM) / 2, ZTOP + 0.125), (0.12, YM - Y0, 0.01), M['black'])
    for xc in (-52.0, 52.0, 0.0):
        for dx in (-0.76, 0.76):
            box(f'ret_{xc}_{dx}', (xc + dx, (Y0 + YM) / 2, ZTOP + 0.2), (0.08, YM - Y0, 0.16), M['rail'])
    # lamp posts (1914: concrete posts with a lantern; lit in the 1999 sunset)
    y = Y0 + 20
    while y < YM:
        for x in (-57.0, 2.6, 57.0):
            if YG - 3 < y < YG + 23 and x != 2.6:
                continue
            if x == 2.6 and 80 < y < 150:
                continue
            lamp_post(f'lamp_{x}_{int(y)}', (x, y, ZTOP))
        y += 36.0


def lamp_post(nm, p):
    x, y, z = p
    box(nm + '_b', (x, y, z + 0.4), (0.7, 0.7, 0.8), M['conc_dry'])
    cyl(nm + '_s', (x, y, z + 0.8), 0.17, 4.6, M['conc_dry'], n=8, r2=0.13)
    box(nm + '_c', (x, y, z + 5.45), (0.5, 0.5, 0.12), M['iron'])
    g = cyl(nm + '_g', (x, y, z + 5.5), 0.26, 0.7, M['lamp_on'], n=8)
    cyl(nm + '_t', (x, y, z + 6.2), 0.34, 0.25, M['iron'], n=8, r2=0.05)
    LAMPS.append(g)


LAMPS = []


# ---------------------------------------------------------------- the mitre gates
GATES = {}


def gate_leaf(nm, hinge, length, zb, zt, side):
    """a hollow riveted steel leaf: skin box, horizontal girders on the downstream face, quoin and mitre posts, diagonal
    braces (the plate's X), a walkway with railings on top. Pivot at the hinge; along local +x; thickness on local +y
    (side +1) or -y (side -1)."""
    T = 2.1
    piv = link(bpy.data.objects.new(nm, None))
    piv.location = hinge
    yc = side * T / 2
    hgt = zt - zb
    parts = []
    parts.append(box(nm + '_skin', (length / 2, yc, zb + hgt / 2), (length, T, hgt), M['steel']))
    ydn = -side * 0.12            # girder flanges stand proud of the downstream face (y on the side away from T)
    bm = bmesh.new()
    z = zb + 1.2
    while z < zt - 0.5:
        bm_box(bm, (length / 2, ydn, z), (length - 0.6, 0.26, 0.42))
        z += 2.25
    for x in (0.35, length - 0.35):
        bm_box(bm, (x, ydn, zb + hgt / 2), (0.7, 0.3, hgt))
    # diagonal braces on the downstream face
    d = Vector((length - 1.2, 0, hgt - 1.6))
    for (x0, z0, x1, z1) in ((0.6, zb + 0.8, length - 0.6, zt - 0.8), (0.6, zt - 0.8, length - 0.6, zb + 0.8)):
        a, b = Vector((x0, ydn - 0.05, z0)), Vector((x1, ydn - 0.05, z1))
        dd = b - a
        rot = dd.to_track_quat('X', 'Y').to_matrix().to_4x4()
        bm_box(bm, tuple((a + b) / 2), (dd.length, 0.22, 0.5), rot)
    parts.append(bm_ob(nm + '_frame', bm, M['steel_d']))
    # the walkway deck and railings on top
    parts.append(box(nm + '_walk', (length / 2, yc, zt + 0.08), (length, 1.6, 0.12), M['steel_d']))
    bm = bmesh.new()
    for yy in (yc - 0.75, yc + 0.75):
        x = 0.3
        while x < length:
            bm_box(bm, (x, yy, zt + 0.65), (0.06, 0.06, 1.05))
            x += 1.6
        bm_box(bm, (length / 2, yy, zt + 1.15), (length, 0.06, 0.06))
        bm_box(bm, (length / 2, yy, zt + 0.65), (length, 0.04, 0.04))
    parts.append(bm_ob(nm + '_rail', bm, M['iron']))
    for p in parts:
        p.parent = piv
    return piv


def bull_wheel(nm, c, r=3.2):
    """the bull wheel: a big horizontal gear in a pit in the coping, its pinion, the strut arm to the leaf"""
    pit = box(nm + '_pit', (c[0], c[1], ZTOP - 0.25), (2 * r + 1.4, 2 * r + 1.4, 0.4), surf('lk_pit', '#25241f', blot=0.05))
    piv = link(bpy.data.objects.new(nm, None))
    piv.location = (c[0], c[1], ZTOP + 0.1)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r, depth=0.35)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.6, radius2=0.6, depth=0.7)
    for k in range(6):
        a = k * math.pi / 3
        bm_box(bm, (math.cos(a) * r / 2, math.sin(a) * r / 2, 0.1), (r, 0.3, 0.3), Matrix.Rotation(a, 4, 'Z'))
    for k in range(64):
        a = k * 2 * math.pi / 64
        bm_box(bm, (math.cos(a) * (r + 0.12), math.sin(a) * (r + 0.12), 0.0), (0.24, 0.14, 0.3), Matrix.Rotation(a, 4, 'Z'))
    w = bm_ob(nm + '_wheel', bm, M['iron'])
    w.parent = piv
    cyl(nm + '_pinion', (c[0] + r + 0.55, c[1], ZTOP - 0.1), 0.45, 0.5, M['iron'], n=14)
    box(nm + '_motor', (c[0] + r + 1.6, c[1] + 0.3, ZTOP + 0.45), (1.2, 1.6, 0.9), surf('lk_motor', '#4d5a4a', rough=0.5))
    return piv


def build_gates(open_frac_fn, which='lower'):
    """lower gates at YG (west chamber) and both middle gates (closed). open_frac_fn(f) 0..1 for the lower west pair"""
    a_c = math.radians(18.43)
    legs = {}
    if which == 'lower':
        wl = gate_leaf('gate_ww', (CH_W[0] - 1.5, YG, 0), (CH_W[0] - 1.5 + 0.0 - CXW) * -1.0 / math.cos(a_c) - 0.2, ZF + 0.3, ZTOP + 0.6, +1)
        el = gate_leaf('gate_we', (CH_W[1] + 2.0, YG, 0), (CH_W[1] + 2.0 - CXW) / math.cos(a_c) - 0.2, ZF + 0.3, ZTOP + 0.6, -1)
        # (east chamber lower gates: closed, simple)
        e1 = gate_leaf('gate_ew', (CH_E[0] - 2.0, YG, 0), (-CXW - CH_E[0] + 2.0) / math.cos(a_c) - 0.2, ZF + 0.3, ZTOP + 0.6, +1)
        e2 = gate_leaf('gate_ee', (CH_E[1] + 1.5, YG, 0), (CH_E[1] + 1.5 + CXW) / math.cos(a_c) - 0.2, ZF + 0.3, ZTOP + 0.6, -1)
        e1.rotation_euler.z = a_c
        e2.rotation_euler.z = math.pi - a_c
        frames = list(range(N))
        ya = [a_c + (math.pi / 2 - a_c) * open_frac_fn(f) for f in frames]
        yb = [math.pi - a_c - (math.pi / 2 - a_c) * open_frac_fn(f) for f in frames]
        bake(wl, 'rotation_euler', 2, frames, ya, 'LINEAR')
        bake(el, 'rotation_euler', 2, frames, yb, 'LINEAR')
        legs = {'ww': (wl, ya), 'we': (el, yb)}
        # bull wheels: in the coping beside each hinge, downstream of the niche; struts to a point 7 m along the leaf
        for key, (leaf, yaws), wc, sg in (('ww', legs['ww'], (CH_W[0] - 10.0, YG + 10.5), 1), ('we', legs['we'], (CH_W[1] + 9.0, YG + 10.5), -1)):
            bw = bull_wheel('bull_' + key, wc)
            vals = [sg * 2.2 * (y - yaws[0]) for y in yaws]
            bake(bw, 'rotation_euler', 2, frames, vals, 'LINEAR')
            st = rope_ob('strut_' + key, 0.22, M['steel_d'])
            hin = Vector(leaf.location)

            def pin(f, bw=bw, wc=wc, vals=vals):
                a = vals[f] + 0.6
                return Vector((wc[0] + 2.6 * math.cos(a), wc[1] + 2.6 * math.sin(a), ZTOP + 0.45))

            def att(f, hin=hin, yaws=yaws):
                y = yaws[f]
                return hin + Vector((7.0 * math.cos(y), 7.0 * math.sin(y), ZTOP + 0.45))
            rope_bake(st, pin, att)
        GATES.update(legs)
    # the middle gates (taller, closed) at YM, both chambers
    for nm, hx, L0, sd, yaw in (('mg_ww', CH_W[0] - 1.5, 18.6, 1, a_c), ('mg_we', CH_W[1] + 2.0, 19.0, -1, math.pi - a_c),
                                ('mg_ew', CH_E[0] - 2.0, 19.0, 1, a_c), ('mg_ee', CH_E[1] + 1.5, 18.6, -1, math.pi - a_c)):
        g = gate_leaf(nm, (hx, YM, 0), L0, ZF + 0.3, ZUP + 0.6, sd)
        g.rotation_euler.z = yaw


# ---------------------------------------------------------------- the control house (centre wall, y 112-146)
def control_house():
    cx, y0, y1 = 0.0, 112.0, 146.0
    W = 13.0
    box('ch_base', (cx, (y0 + y1) / 2, ZTOP + 0.6), (W + 1.0, y1 - y0 + 1.0, 1.2), M['conc_dry'])
    box('ch_body', (cx, (y0 + y1) / 2, ZTOP + 5.4), (W, y1 - y0, 8.4), M['stucco'])
    box('ch_cornice', (cx, (y0 + y1) / 2, ZTOP + 9.75), (W + 0.9, y1 - y0 + 0.9, 0.5), M['stucco'])
    box('ch_belt', (cx, (y0 + y1) / 2, ZTOP + 5.0), (W + 0.3, y1 - y0 + 0.3, 0.3), M['stucco'])
    # hip roof (terracotta), deep eaves
    bm = bmesh.new()
    ew, el, h = W / 2 + 1.4, (y1 - y0) / 2 + 1.4, 3.6
    yc = (y0 + y1) / 2
    v = [bm.verts.new(p) for p in ((cx - ew, yc - el, 0), (cx + ew, yc - el, 0), (cx + ew, yc + el, 0), (cx - ew, yc + el, 0),
                                   (cx, yc - el + ew, h), (cx, yc + el - ew, h))]
    for fc in ((0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)):
        bm.faces.new([v[i] for i in fc])
    rf = bm_ob('ch_roof', bm, M['tile'])
    rf.location.z = ZTOP + 10.0
    # arched windows, two storeys, on all four sides (dark recess + cream frame)
    for side in (-1, 1):
        x = cx + side * (W / 2 + 0.02)
        for k in range(7):
            y = y0 + 2.5 + k * (y1 - y0 - 5) / 6
            for z0, hh in ((ZTOP + 1.8, 2.5), (ZTOP + 6.0, 2.4)):
                box(f'chw_{side}_{k}_{z0}', (x, y, z0 + hh / 2), (0.1, 1.5, hh), M['window'])
                cyl(f'cha_{side}_{k}_{z0}', (x, y, z0 + hh - 0.02), 0.75, 0.1, M['window'], n=12).rotation_euler = (0, math.pi / 2, 0)
                box(f'chs_{side}_{k}_{z0}', (x + side * 0.08, y, z0 - 0.1), (0.25, 1.9, 0.14), M['stucco'])
    for e in (-1, 1):
        y = (y0 if e < 0 else y1) + e * 0.02
        for k in range(3):
            x = cx - 4 + 4 * k
            for z0, hh in ((ZTOP + 1.8, 2.5), (ZTOP + 6.0, 2.4)):
                box(f'chwe_{e}_{k}_{z0}', (x, y, z0 + hh / 2), (1.5, 0.1, hh), M['window'])
                cyl(f'chae_{e}_{k}_{z0}', (x, y, z0 + hh - 0.02), 0.75, 0.1, M['window'], n=12).rotation_euler = (math.pi / 2, 0, 0)
    box('ch_door', (cx, y0 - 0.05, ZTOP + 2.6), (2.2, 0.1, 3.0), M['window'])
    # lamp posts at the entrance
    for x in (-4.5, 4.5):
        lamp_post(f'chlamp_{x}', (x, y0 - 4.0, ZTOP))


# ================================================================== the ground, hills and far ridges (hand-sculpted)
HILLS = [   # (x, y, height, radius): hand-placed; the plate's green shoulders, Cerro Ancón south-east, the cut hills north
    (-260, -120, 38, 140), (-330, 60, 55, 170), (-240, 260, 34, 120), (-420, -320, 70, 200), (-520, 180, 95, 240),
    (260, -40, 30, 130), (330, 220, 48, 160), (420, -260, 60, 190), (900, -1300, 200, 380), (-200, 700, 60, 200),
    (240, 760, 80, 230), (-700, -900, 120, 330), (600, 500, 110, 280), (-900, 450, 150, 360),
]


def ground_h(x, y):
    h = 0.0
    for hx, hy, hh, hr in HILLS:
        d2 = ((x - hx) ** 2 + (y - hy) ** 2) / (hr * hr)
        if d2 < 9:
            h += hh * math.exp(-d2) * (1 + 0.08 * math.sin(x * 0.05 + y * 0.03))
    # the lower approach channel to the Pacific (south of the walls): banks slope down to -13
    if y < Y0 + 2:
        half = 62 + (Y0 - y) * 0.35
        d = abs(x) - half
        if d < 0:
            h = -13.0
        elif d < 30:
            h = min(h, -13.0 + 13.0 * d / 30)
    # the lake north of the upper lock (water at +6): keep the floor under it
    if y > Y1 - 2 and -500 < x < 700:
        h = min(h, 2.0) if y > Y1 + 40 else h
        if y > Y1 + 40:
            h = 1.0
    return h


def build_ground():
    S, n = 3000.0, 150
    bm = bmesh.new()
    st = S / n
    vs = {}
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -S / 2 + i * st, -S / 2 + j * st
            vs[(i, j)] = bm.verts.new((x, y, ground_h(x, y)))
    for i in range(n):
        for j in range(n):
            cx, cy = -S / 2 + (i + 0.5) * st, -S / 2 + (j + 0.5) * st
            if -61 < cx < 61 and Y0 - 1 < cy < Y1 + 1:
                continue
            bm.faces.new((vs[(i, j)], vs[(i + 1, j)], vs[(i + 1, j + 1)], vs[(i, j + 1)]))
    ob = bm_ob('ground', bm, M['grass'])
    # the lock apron: a flat ring of ground at z 0 around the walls (fills the grid's missing cells)
    for nm, c, s in (('apronW', (-75, (Y0 + Y1) / 2, -0.5), (30, Y1 - Y0 + 20, 1.0)),
                     ('apronE', (75, (Y0 + Y1) / 2, -0.5), (30, Y1 - Y0 + 20, 1.0))):
        box(nm, c, s, M['grass'])
    # water: the chambers (animated z per shot), the approach, the upper lock, the lake
    return ob


def far_ridge(name, dist_xy, ang, width, hmax, hexc, seed):
    """a hand-sculpted far ridge strip (faceted peaks and saddles), facing the locks"""
    r = random.Random(seed)
    xs = [-width / 2 + width * i / 40 for i in range(41)]
    ph = [r.uniform(0, 6.28) for _ in range(3)]

    def hgt(x):
        v = 0.55 + 0.25 * math.sin(x / (width / 7) + ph[0]) + 0.15 * math.sin(x / (width / 17) + ph[1]) + 0.07 * math.sin(x / (width / 41) + ph[2])
        return max(0.1, v) * hmax
    bm = bmesh.new()
    front = [bm.verts.new((x, 0, -20)) for x in xs]
    crest = [bm.verts.new((x + r.uniform(-8, 8), 160, hgt(x) + r.uniform(-6, 6))) for x in xs]
    back = [bm.verts.new((x, 420, hgt(x) * 0.5)) for x in xs]
    for i in range(len(xs) - 1):
        bm.faces.new((front[i], front[i + 1], crest[i + 1], crest[i]))
        bm.faces.new((crest[i], crest[i + 1], back[i + 1], back[i]))
    m = hazed(surf(name + '_m', hexc, blot=0.1, facet=0.16), None, 1.0)
    ob = bm_ob(name, bm, m)
    ob.location = (dist_xy[0], dist_xy[1], 0)
    ob.rotation_euler = (0, 0, ang)
    return ob


def build_ridges():
    # three layers round the horizon; the colour already leans to the distance (the haze does the rest)
    for i, (d, ang, w, h, col) in enumerate((
            (1500, 0, 2600, 170, '#4f6e45'), (1450, math.pi, 2600, 150, '#4b6a44'), (1500, math.pi / 2, 2600, 95, '#557048'),
            (1500, -math.pi / 2, 2600, 160, '#506e46'), (2600, 0.3, 4200, 300, '#62785f'), (2600, math.pi + 0.2, 4200, 260, '#5f7660'),
            (2700, math.pi / 2 + 0.2, 4200, 170, '#677d66'), (2700, -math.pi / 2 - 0.3, 4200, 280, '#647a64'))):
        a = ang
        far_ridge(f'ridge{i}', (-math.sin(a) * d, math.cos(a) * d), a, w, h, col, 60 + i)


def palm(name, xy, h, lean, z0=0.0):
    x, y = xy
    seg = 6
    bm = bmesh.new()
    for i in range(seg):
        za, zb = h * i / seg, h * (i + 1) / seg
        dx0, dx1 = lean * za * za / h, lean * zb * zb / h
        rr = 0.32 - 0.12 * i / seg
        bm_box(bm, (x + (dx0 + dx1) / 2, y, z0 + (za + zb) / 2), (rr, rr, zb - za + 0.05))
    bm_ob(name + '_trunk', bm, surf('ld_trunk', '#867d6c', blot=0.1, joints={'axis': 'z', 'every': 0.4}))
    tx = x + lean * h
    bm = bmesh.new()
    for k in range(10):
        a = k * 2 * math.pi / 10 + 0.3
        rot = Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(28), 4, 'Y')
        bm_box(bm, (tx + 1.9 * math.cos(a), y + 1.9 * math.sin(a), z0 + h - 0.5), (3.9, 0.55, 0.05), rot)
    fr = bm_ob(name + '_fronds', bm, hazed(surf('ld_frond', '#3f6638', blot=0.12, facet=0.06), None, 1.0))
    FRONDS.append(fr)


FRONDS = []


def jungle_clump(name, c, r, rp):
    bm = bmesh.new()
    for k in range(rp.randint(4, 7)):
        p = Vector((c[0] + rp.uniform(-r, r), c[1] + rp.uniform(-r, r), c[2] + rp.uniform(0.3, 0.9) * r))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rp.uniform(0.5, 0.9) * r,
                                   matrix=Matrix.Translation(p) @ Matrix.Diagonal((1, 1, 0.75, 1)))
    bm_ob(name, bm, hazed(surf('ld_jungle', rp.choice(['#3d5f35', '#4a6a3a', '#35532f']), blot=0.15, facet=0.18), None, 1.0))


def build_banks():
    rp = random.Random(77)
    k = 0
    for _ in range(70):
        side = rp.choice((-1, 1))
        x = side * rp.uniform(72, 260)
        y = rp.uniform(-420, 520)
        z = ground_h(x, y)
        if z < 0.5 and y < Y0:
            continue
        if rp.random() < 0.45:
            palm(f'palm{k}', (x, y), rp.uniform(9, 15), rp.uniform(-0.12, 0.12), z)
        else:
            jungle_clump(f'jung{k}', (x, y, z), rp.uniform(3, 7), rp)
        k += 1
    # a few nearer palms by the locks, framing the wides
    for i, (x, y, h, l) in enumerate(((-70, -200, 13, 0.1), (-74, -170, 11, -0.08), (70, -230, 14, -0.1), (68, -120, 10, 0.06),
                                      (-72, 60, 12, 0.08), (72, 100, 13, -0.06))):
        palm(f'palmN{i}', (x, y), h, l, 0.0)


def clouds():
    """plate-style clouds: flat faceted banks (lit tops, shaded bellies), far off, facing the camera's start"""
    rp = random.Random(9 if ERA == '1914' else 12)
    c0 = cam_at(0)
    lit = emat('cl_lit', LIGHT['cloud'], 1.05)
    shd = emat('cl_shd', LIGHT['cloud_sh'], 1.0)
    for i in range(16):
        a = rp.uniform(0, 2 * math.pi)
        d = rp.uniform(2600, 4200)
        p = Vector((c0.x + math.sin(a) * d, c0.y + math.cos(a) * d, rp.uniform(260, 900)))
        w = rp.uniform(300, 900)
        to_c = (c0 - p)
        yaw = math.atan2(to_c.y, to_c.x) + math.pi / 2
        for k in range(rp.randint(3, 6)):
            rr = w * rp.uniform(0.18, 0.34)
            ox = rp.uniform(-w / 2, w / 2)
            oz = rp.uniform(0, w * 0.18)
            for m, dz, sc_ in ((shd, -rr * 0.18, 1.0), (lit, 0.0, 0.92)):
                bm = bmesh.new()
                n = 9
                vs = []
                for j in range(n):
                    t = math.pi * j / (n - 1)
                    vs.append(bm.verts.new((ox + rr * sc_ * math.cos(t) * 1.4, -60 if m is lit else 0, oz + dz + rr * sc_ * math.sin(t) * 0.8)))
                bm.faces.new(vs)
                ob = bm_ob(f'cloud{i}_{k}_{"l" if m is lit else "s"}', bm, m)
                ob.location = p
                ob.rotation_euler = (0, 0, yaw)


# ================================================================== water surfaces
def water_plane(name, x0, x1, y0, y1, z):
    ob = mesh_ob(name, [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(0, 1, 2, 3)], M['water'])
    ob.location.z = z
    return ob


# ================================================================== the ships
def loft_hull(name, L, B, draft, sheer_fn, half_fn, mat, keel_rise=None, nsec=48, nz=10):
    """a lofted hull along local x (stern -L/2, bow +L/2), waterline z 0: sections of half-breadth half_fn(u, t)
    (u 0 stern .. 1 bow, t 0 deck .. 1 keel), deck edge at sheer_fn(u). Closed with a deck cap and a transom. UVs: u along
    the hull, v = (z + 8) / 14 (the hull texture)"""
    bm = bmesh.new()
    rows = []
    for i in range(nsec + 1):
        u = i / nsec
        x = -L / 2 + u * L
        zt = sheer_fn(u)
        zk = -draft + (keel_rise(u) if keel_rise else 0.0)
        ring = []
        for j in range(nz + 1):
            t = j / nz
            z = zt + (zk - zt) * t
            hb = half_fn(u, t) * B / 2
            ring.append((x, hb, z))
        rows.append(ring)
    V = []
    for ring in rows:
        port = [bm.verts.new((x, -y, z)) for x, y, z in ring]
        stb = [bm.verts.new((x, y, z)) for x, y, z in ring]
        V.append((port, stb))
    for i in range(nsec):
        for side in (0, 1):
            a, b = V[i][side], V[i + 1][side]
            for j in range(nz):
                f = bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]) if side else (a[j], a[j + 1], b[j + 1], b[j]))
        # keel seam
        bm.faces.new((V[i][0][nz], V[i + 1][0][nz], V[i + 1][1][nz], V[i][1][nz]))
    # deck cap (separate object) and transom
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    hull = bm_ob(name, bm, mat)
    me = hull.data
    ul = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            ul.data[li].uv = ((v.x + L / 2) / L, (v.z + 8) / 14)
    bm = bmesh.new()
    port = [bm.verts.new((r[0][0], -r[0][1], r[0][2] - 0.05)) for r in rows]
    stb = [bm.verts.new((r[0][0], r[0][1], r[0][2] - 0.05)) for r in rows]
    for i in range(nsec):
        bm.faces.new((port[i], port[i + 1], stb[i + 1], stb[i]))
    tr = [bm.verts.new((rows[0][j][0], -rows[0][j][1], rows[0][j][2])) for j in range(nz + 1)] + \
         [bm.verts.new((rows[0][j][0], rows[0][j][1], rows[0][j][2])) for j in range(nz, -1, -1)]
    try:
        bm.faces.new(tr)
    except Exception:
        pass
    deck = bm_ob(name + '_deck', bm, M['deck'] if 'ancon' in name else surf('bx_deck', '#5c5f5a'))
    return hull, deck


def ancon(root_name='ancon'):
    """the SS Ancon (1902): 149 m, 17.4 m beam, black hull + red boot-top (texture), white midships house with a boat
    deck and four boats, one tall raked black funnel, two masts with V booms and stays, dress flags (opening day)"""
    root = link(bpy.data.objects.new(root_name, None))
    L, B = 149.0, 17.4
    sheer = lambda u: 5.4 + 2.2 * (u - 0.45) ** 2 * 4 * (1.25 if u > 0.45 else 0.8)

    def half(u, t):
        if u > 0.72:
            k = 1 - ((u - 0.72) / 0.28) ** 1.7
        elif u < 0.16:
            k = 0.58 + 0.42 * math.sin(u / 0.16 * math.pi / 2)
        else:
            k = 1.0
        bilge = (1 - t ** 5) ** 0.5
        return max(0.01, k * bilge * (1 - 0.35 * t * (1 - k)))
    hull_m = img_mat('an_hull', os.path.join(TEX, 'ancon_hull.png'), rough=0.45)
    hull, deck = loft_hull('ancon_hull', L, B, 7.6, sheer, half, hull_m,
                           keel_rise=lambda u: 6.5 * max(0, (u - 0.93) / 0.07) ** 2 + 1.2 * max(0, (0.04 - u) / 0.04))
    parts = [hull, deck]
    # forecastle and poop bulwarks (black), the midships house (white), boat deck, bridge
    hm = img_mat('an_house', os.path.join(TEX, 'ancon_house.png'), rough=0.6)
    h1 = box('an_house1', (4, 0, 7.3), (40, 13.4, 2.8), hm)
    uv_planar(h1, ('x', 'z'), 1 / 40.0)
    h2 = box('an_house2', (6, 0, 9.9), (30, 11.0, 2.4), hm)
    uv_planar(h2, ('x', 'z'), 1 / 30.0)
    parts += [h1, h2]
    parts.append(box('an_boatdk', (6, 0, 11.15), (34, 13.0, 0.18), M['white']))
    parts.append(box('an_bridge', (19, 0, 12.4), (6, 12.0, 2.4), M['white']))
    parts.append(box('an_bridgewin', (22.05, 0, 12.8), (0.1, 9.0, 0.8), M['window']))
    parts.append(box('an_bridgeroof', (19, 0, 13.7), (7, 15.0, 0.2), M['white']))
    parts.append(box('an_wheelhouse', (19.5, 0, 14.6), (3, 4, 1.6), M['white']))
    parts.append(box('an_fchouse', (52, 0, 8.6), (6, 7, 2.2), M['white']))
    parts.append(box('an_aftouse', (-50, 0, 7.6), (9, 9, 2.2), M['white']))
    for x in (-30, -18, 34, 44):                       # hatch coamings
        parts.append(box(f'an_hatch{x}', (x, 0, 6.3 + (0.6 if x > 30 else 0.2)), (6, 5, 0.8), surf('an_hatchm', '#6b5a44', blot=0.08)))
    # funnel: tall, raked aft, black with a thin band
    fz0, fh = 11.2, 15.0
    fn = cyl('an_funnel', (0, 0, fz0), 1.8, fh, M['black'], n=20)
    fn.scale = (1.3, 1.0, 1.0)
    fn.rotation_euler = (0, math.radians(-7), 0)
    fb = cyl('an_fband', (0, 0, fz0 + fh - 3.2), 1.83, 0.6, surf('an_band', '#3b3550'), n=20)
    fb.scale = (1.3, 1.0, 1.0)
    fb.rotation_euler = (0, math.radians(-7), 0)
    fb.location.x = -math.sin(math.radians(7)) * (fh - 3.2)
    parts += [fn, fb]
    for x, y in ((-5, 4.2), (-5, -4.2), (6, 4.5), (6, -4.5)):          # ventilator cowls
        parts.append(cyl(f'an_vent{x}{y}', (x, y, 11.3), 0.45, 3.0 if x > 0 else 3.8, M['white'], n=10))
        c = cyl(f'an_cowl{x}{y}', (x, y, 11.3 + (3.0 if x > 0 else 3.8) - 0.3), 0.75, 0.9, M['red'], n=10)
        c.rotation_euler = (0, math.radians(70), 0)
    # lifeboats with davits on the boat deck
    for x in (-4, 2, 10, 16):
        for sgn in (-1, 1):
            bt = cyl(f'an_boat{x}{sgn}', (x, sgn * 5.8, 11.6), 0.9, 6.0, M['white'], n=10)
            bt.rotation_euler = (0, math.radians(90), 0)
            bt.scale = (0.7, 1.0, 1.0)
            bt.location = (x - 3.0, sgn * 5.8, 12.0)
            parts.append(bt)
            for dx in (-2.6, 2.6):
                parts.append(stick(f'an_dav{x}{sgn}{dx}', (x + dx, sgn * 6.3, 11.2), (x + dx, sgn * 5.8, 13.4), 0.08, M['white']))
    # masts, V booms, stays, shrouds, wireless aerial
    mast_top = {}
    for nm, x in (('fore', 40.0), ('main', -40.0)):
        base_z = sheer((x + L / 2) / L) - 0.2
        top = 38.0
        parts.append(stick(f'an_{nm}mast', (x, 0, base_z), (x, 0, top), 0.35, M['black'], n=8))
        parts.append(box(f'an_{nm}cross', (x, 0, 25.0), (0.3, 4.0, 0.3), M['black']))
        for sgn in (-1, 1):
            parts.append(stick(f'an_{nm}boom{sgn}', (x, 0, base_z + 2.0), (x + (10 if x > 0 else -10), sgn * 4.5, 21.0), 0.22, M['black'], n=6))
            for xx in (x - 3, x + 3):
                parts.append(stick(f'an_{nm}shroud{sgn}{xx}', (x, 0, 24.0), (xx, sgn * 8.0, base_z + 0.6), 0.03, M['rope']))
        mast_top[nm] = Vector((x, 0, top))
    parts.append(stick('an_forestay', mast_top['fore'], (73.5, 0, sheer(1.0) + 0.5), 0.035, M['rope']))
    parts.append(stick('an_backstay', mast_top['main'], (-73.0, 0, sheer(0.0) + 0.5), 0.035, M['rope']))
    parts.append(stick('an_aerial', mast_top['fore'] - Vector((0, 0, 0.5)), mast_top['main'] - Vector((0, 0, 0.5)), 0.025, M['rope']))
    # dress flags (opening day): small pennants strung bow -> foremast -> mainmast -> stern
    rp = random.Random(1914)
    pal = ['#b3262f', '#f2ede2', '#2a3466', '#e0b030', '#2f6a3a', '#c8262e']
    pm = [surf(f'an_pen{i}', c, rough=0.8, blot=0.0, facet=0.0) for i, c in enumerate(pal)]
    for a, b in (((73.5, 0, sheer(1.0) + 0.6), mast_top['fore']), (mast_top['fore'], mast_top['main']),
                 (mast_top['main'], (-73.0, 0, sheer(0.0) + 0.6))):
        a, b = Vector(a), Vector(b)
        n = int((b - a).length / 2.2)
        for k in range(1, n):
            p = a.lerp(b, k / n) - Vector((0, 0, 1.6 * math.sin(math.pi * k / n)))
            fl = mesh_ob(f'an_flag{len(parts)}', [(0, 0, 0), (0.0, 0, -0.9), (0.9, 0, -0.45)], [(0, 1, 2)], rp.choice(pm))
            fl.location = p
            fl.rotation_euler = (0, 0, rp.uniform(-0.3, 0.3))
            parts.append(fl)
    # the stern ensign (48 stars) on a staff
    parts.append(stick('an_ensignstaff', (-73.6, 0, sheer(0.0)), (-75.0, 0, sheer(0.0) + 5.0), 0.06, M['black']))
    en = flag_cloth('an_ensign', 'flag_us48.png', 2.8, 1.5, (-75.0, 0, sheer(0.0) + 4.9), yaw=math.pi, amp=0.18)
    parts.append(en)
    # chocks where the tow lines come aboard
    chocks = {'bow_p': Vector((66.0, -4.2, sheer(0.94) + 0.3)), 'bow_s': Vector((66.0, 4.2, sheer(0.94) + 0.3)),
              'st_p': Vector((-68.0, -5.6, sheer(0.04) + 0.3)), 'st_s': Vector((-68.0, 5.6, sheer(0.04) + 0.3))}
    for p in parts:
        if p.parent is None:
            p.parent = root
    return root, chocks, Vector((0, 0, fz0 + fh + 0.2))


def box_ship(root_name='boxship'):
    """a 1999 Panamax container ship: 294 x 32.3 m, navy hull over red (texture), container stacks in muted colours
    (per-tier colour from the stack's id and tier), a white aft house, a tan funnel with a black top, a bow mast"""
    root = link(bpy.data.objects.new(root_name, None))
    L, B = 294.0, 32.2
    sheer = lambda u: 10.0 + 3.0 * max(0, (u - 0.85) / 0.15) ** 2

    def half(u, t):
        if u > 0.86:
            k = 1 - ((u - 0.86) / 0.14) ** 1.5
        elif u < 0.05:
            k = 0.8 + 0.2 * u / 0.05
        else:
            k = 1.0
        return max(0.01, k * (1 - t ** 8) ** 0.5)
    hm = img_mat('bx_hull', os.path.join(TEX, 'box_hull.png'), rough=0.45)
    hull, deck = loft_hull('boxship_hull', L, B, 12.0, sheer, half, hm, nsec=60,
                           keel_rise=lambda u: 9.0 * max(0, (u - 0.95) / 0.05) ** 2)
    me = hull.data
    ul = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            ul[li].uv = ((v.x + L / 2) / L, (v.z + 12) / 22.5)
    parts = [hull, deck]
    # container stacks: per stack one box; the material picks a colour per tier (white noise of the object + tier)
    cm = bpy.data.materials.new('bx_cont')
    cm.use_nodes = True
    nt = cm.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.6
    oi = _n(nt, 'ShaderNodeObjectInfo')
    geo = _n(nt, 'ShaderNodeNewGeometry')
    sep = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs[0])
    sub = _n(nt, 'ShaderNodeMath', operation='SUBTRACT')
    nt.links.new(sep.outputs['Z'], sub.inputs[0])
    nt.links.new(_n(nt, 'ShaderNodeObjectInfo').outputs['Location'], _n(nt, 'ShaderNodeSeparateXYZ').inputs[0])
    sub.inputs[1].default_value = 0.0
    dv = _n(nt, 'ShaderNodeMath', operation='DIVIDE')
    nt.links.new(sub.outputs[0], dv.inputs[0])
    dv.inputs[1].default_value = 2.59
    fl = _n(nt, 'ShaderNodeMath', operation='FLOOR')
    nt.links.new(dv.outputs[0], fl.inputs[0])
    wn = _n(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='4D')
    nt.links.new(oi.outputs['Random'], wn.inputs['W'])
    cb = _n(nt, 'ShaderNodeCombineXYZ')
    nt.links.new(fl.outputs[0], cb.inputs['X'])
    nt.links.new(cb.outputs[0], wn.inputs['Vector'])
    rp_ = _n(nt, 'ShaderNodeValToRGB')
    rp_.color_ramp.interpolation = 'CONSTANT'
    pal = ['#8e3b2c', '#c46a3e', '#4b5a72', '#e6dfcb', '#3f4b30', '#6a4a32', '#5e6a7a', '#7a8350', '#a3402e', '#d9d2bd']
    el = rp_.color_ramp.elements
    el[0].position, el[0].color = 0.0, srgb(pal[0]) + (1,)
    el[1].position, el[1].color = 0.999, srgb(pal[-1]) + (1,)
    for i, c in enumerate(pal[1:-1]):
        e = el.new((i + 1) / len(pal))
        e.color = srgb(c) + (1,)
    nt.links.new(wn.outputs['Value'], rp_.inputs[0])
    # corrugation (vertical ribs) and the tier seams
    wv = _n(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='X')
    wv.inputs['Scale'].default_value = 3.0
    mpw = _n(nt, 'ShaderNodeMapping')
    mpw.inputs['Scale'].default_value = (1.0, 1.0, 0.0)
    nt.links.new(geo.outputs['Position'], mpw.inputs['Vector'])
    nt.links.new(mpw.outputs[0], wv.inputs['Vector'])
    rib = _ramp(nt, wv.outputs['Fac'], [(0.0, (0.82,) * 3), (0.5, (1.0,) * 3), (1.0, (0.9,) * 3)])
    wr = _n(nt, 'ShaderNodeMath', operation='WRAP')
    nt.links.new(sep.outputs['Z'], wr.inputs[0])
    wr.inputs[1].default_value, wr.inputs[2].default_value = 0.0, 2.59
    seam = _ramp(nt, wr.outputs[0], [(0.0, (0.45,) * 3), (0.09, (1.0,) * 3)])
    c1 = _mix(nt, rp_.outputs[0], rib)
    c2 = _mix(nt, c1, seam)
    nt.links.new(c2, b.inputs['Base Color'])
    rp = random.Random(1999)
    x = -L / 2 + 45
    bay = 0
    while x < L / 2 - 30:
        top_t = rp.choice((3, 4, 4, 5, 5, 6))
        for row in range(13):
            tiers = max(1, top_t - rp.choice((0, 0, 0, 1, 2)) if row in (0, 12) else top_t - rp.choice((0, 0, 0, 0, 1)))
            if rp.random() < 0.04:
                continue
            h = tiers * 2.59
            yb = -B / 2 + 1.0 + row * 2.44 + 1.22
            ob = box(f'bx_c{bay}_{row}', (x, yb, 10.2 + h / 2), (12.0, 2.36, h), cm)
            ob.data = ob.data  # (each stack its own object: Object Info random differs)
            parts.append(ob)
        x += 12.4 + (1.6 if bay % 2 else 0.2)
        bay += 1
    # the aft house, bridge wings, funnel, bow mast
    parts.append(box('bx_house', (-L / 2 + 26, 0, 10 + 9.0), (14, 26, 18.0), M['white']))
    parts.append(box('bx_house2', (-L / 2 + 27, 0, 10 + 20.5), (10, 20, 5.0), M['white']))
    parts.append(box('bx_wings', (-L / 2 + 31, 0, 10 + 22.6), (3, 32.0, 0.6), M['white']))
    parts.append(box('bx_bridgewin', (-L / 2 + 32.05, 0, 10 + 21.4), (0.1, 18, 1.4), M['window']))
    for k in range(5):
        parts.append(box(f'bx_win{k}', (-L / 2 + 33.05, 0, 10 + 3.0 + k * 3.2), (0.1, 20, 0.8), M['window']))
    parts.append(box('bx_funnel', (-L / 2 + 14, 0, 10 + 14), (7, 6, 12), M['tan']))
    parts.append(box('bx_funtop', (-L / 2 + 14, 0, 10 + 20.6), (7.1, 6.1, 1.4), M['black']))
    parts.append(stick('bx_mast', (L / 2 - 14, 0, 12.5), (L / 2 - 14, 0, 22.0), 0.3, M['white']))
    parts.append(stick('bx_radar', (-L / 2 + 27, 0, 33.0), (-L / 2 + 27, 0, 40.0), 0.25, M['white']))
    chocks = {'bow_p': Vector((L / 2 - 22, -14.5, 11.0)), 'bow_s': Vector((L / 2 - 22, 14.5, 11.0)),
              'mid_p': Vector((0, -15.8, 10.3)), 'mid_s': Vector((0, 15.8, 10.3)),
              'st_p': Vector((-L / 2 + 10, -15.0, 10.3)), 'st_s': Vector((-L / 2 + 10, 15.0, 10.3))}
    for p in parts:
        if p.parent is None:
            p.parent = root
    return root, chocks, Vector((-L / 2 + 14, 0, 31.5))


def ship_world(root_loc, local):
    """local (bow +x) -> world (bow -y): (lx, ly) -> (ly, -lx)"""
    return Vector((root_loc[0] + local.y, root_loc[1] - local.x, root_loc[2] + local.z))


# ---------------------------------------------------------------- the mules
def mule1914(nm):
    """GE electric towing locomotive (1914): low body on two trucks, a raised centre cab with windows, sloped end hoods,
    the windlass drum and cable on top, headlamps. Local +x forward, length 9.8 m"""
    root = link(bpy.data.objects.new(nm, None))
    p = []
    p.append(box(nm + '_frame', (0, 0, 0.75), (9.8, 2.5, 0.5), M['iron']))
    for x in (-3.0, 3.0):
        p.append(box(nm + f'_truck{x}', (x, 0, 0.35), (2.6, 2.1, 0.55), M['black']))
        for dx in (-0.8, 0.8):
            for y in (-0.82, 0.82):
                w = cyl(nm + f'_wh{x}{dx}{y}', (x + dx, y, 0.0), 0.42, 0.14, M['iron'], n=12)
                w.rotation_euler = (math.pi / 2, 0, 0)
                w.location = (x + dx, y, 0.45)
                p.append(w)
    p.append(box(nm + '_hoodF', (3.3, 0, 1.55), (3.2, 2.3, 1.1), M['mule']))
    p.append(box(nm + '_hoodA', (-3.3, 0, 1.55), (3.2, 2.3, 1.1), M['mule']))
    p.append(box(nm + '_cab', (0, 0, 2.05), (3.4, 2.5, 2.1), M['mule']))
    p.append(box(nm + '_cabroof', (0, 0, 3.18), (3.8, 2.8, 0.16), M['mule_roof']))
    for y in (-1.26, 1.26):
        for x in (-1.0, 0.0, 1.0):
            p.append(box(nm + f'_win{y}{x}', (x, y, 2.45), (0.75, 0.05, 0.8), M['window']))
    for x in (-1.71, 1.71):
        p.append(box(nm + f'_winF{x}', (x, 0, 2.45), (0.05, 1.8, 0.8), M['window']))
    dr = cyl(nm + '_drum', (2.6, 0, 2.15), 0.55, 1.4, M['iron'], n=14)
    dr.rotation_euler = (math.pi / 2, 0, 0)
    dr.location = (2.6, 0, 2.6)
    p.append(dr)
    p.append(box(nm + '_drumfr', (2.6, 0, 2.3), (1.4, 1.8, 0.3), M['black']))
    for x in (4.95, -4.95):
        p.append(cyl(nm + f'_lamp{x}', (x, 0, 1.9), 0.18, 0.3, M['brass'], n=8))
    for o in p:
        o.parent = root
    return root, Vector((2.6, 0, 3.1))


def mule1999(nm):
    """Mitsubishi towing locomotive (1999 silhouette): a long box, cabs at both ends, silver with a blue band"""
    root = link(bpy.data.objects.new(nm, None))
    p = []
    p.append(box(nm + '_frame', (0, 0, 0.8), (15.0, 3.0, 0.6), M['iron']))
    for x in (-5.0, 5.0):
        p.append(box(nm + f'_truck{x}', (x, 0, 0.4), (3.4, 2.4, 0.6), M['black']))
    p.append(box(nm + '_body', (0, 0, 2.0), (10.0, 3.0, 1.9), M['mule99']))
    p.append(box(nm + '_band', (0, 0, 1.4), (15.1, 3.05, 0.35), M['mule99_b']))
    for x, s in ((6.0, 1), (-6.0, -1)):
        p.append(box(nm + f'_cab{x}', (x, 0, 2.5), (3.0, 3.0, 2.9), M['mule99']))
        p.append(box(nm + f'_cabwin{x}', (x + s * 1.51, 0, 3.2), (0.05, 2.6, 1.1), M['window']))
        for y in (-1.51, 1.51):
            p.append(box(nm + f'_cabside{x}{y}', (x, y, 3.2), (2.2, 0.05, 1.1), M['window']))
        p.append(box(nm + f'_cabroof{x}', (x, 0, 4.02), (3.2, 3.2, 0.15), M['mule99']))
    dr = cyl(nm + '_drum', (0, 0, 3.0), 0.6, 1.6, M['iron'], n=14)
    dr.rotation_euler = (math.pi / 2, 0, 0)
    dr.location = (0, 0, 3.3)
    p.append(dr)
    for o in p:
        o.parent = root
    return root, Vector((0, 0, 3.9))


# ---- r1 fix (Dec 7): the 1914 GE mule rebuilt for silhouette (replaces the first mule1914 above).
# Reference: the 1914 General Electric towing locomotives in the opening-day photos: a cab at EACH end (windows all
# round, an arched overhanging roof), a lower machinery deck between them with sloped hoods and the big windlass drum
# on top, buffer beams, headlamps, trucks with spoked wheels and the rack pinion housing under the middle.
M['mule'] = surf('mu_body2', '#46535c', rough=0.5, blot=0.10, streak=0.12, spec=0.3)
M['mule_roof'] = surf('mu_roof2', '#23262a', rough=0.6, blot=0.08)
M['mule_trim'] = surf('mu_trim', '#e4dcc6', rough=0.6, blot=0.04)
M['mule_red'] = surf('mu_red', '#9a3527', rough=0.55, blot=0.06)


def hull_ob(name, pts, m):
    bm = bmesh.new()
    for p_ in pts:
        bm.verts.new(p_)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    return bm_ob(name, bm, m)


def mule1914(nm):
    root = link(bpy.data.objects.new(nm, None))
    p = []
    p.append(box(nm + '_frame', (0, 0, 0.78), (9.6, 2.4, 0.36), M['black']))
    p.append(box(nm + '_rboard', (0, 0, 0.98), (9.2, 3.0, 0.07), M['iron']))
    for x in (-3.1, 3.1):
        p.append(box(nm + f'_truck{x}', (x, 0, 0.42), (2.5, 1.9, 0.4), M['black']))
        for dx in (-0.8, 0.8):
            for y in (-0.86, 0.86):
                w = cyl(nm + f'_wh{x}{dx}{y}', (0, 0, 0), 0.44, 0.13, M['iron'], n=14)
                w.rotation_euler = (math.pi / 2, 0, 0)
                w.location = (x + dx, y, 0.46)
                p.append(w)
                hb = cyl(nm + f'_hub{x}{dx}{y}', (0, 0, 0), 0.16, 0.2, M['mule_red'], n=8)
                hb.rotation_euler = (math.pi / 2, 0, 0)
                hb.location = (x + dx, y, 0.46)
                p.append(hb)
    p.append(box(nm + '_rackbox', (0, 0, 0.42), (1.6, 1.2, 0.5), M['iron']))
    for s in (1, -1):
        cx = s * 3.55
        # end cab: body, window band, arched roof with an overhang, a sloped nose and a red buffer beam
        p.append(box(nm + f'_cab{s}', (cx, 0, 1.55), (2.3, 2.5, 1.1), M['mule']))
        p.append(box(nm + f'_cabwinband{s}', (cx, 0, 2.5), (2.3, 2.5, 0.8), M['window']))
        for px in (-1.12, 0.0, 1.12):
            for py in (-1.24, 1.24):
                p.append(box(nm + f'_post{s}{px}{py}', (cx + px, py, 2.5), (0.12, 0.1, 0.82), M['mule']))
        for py in (-0.42, 0.42):
            p.append(box(nm + f'_fpost{s}{py}', (cx + s * 1.13, py, 2.5), (0.08, 0.1, 0.82), M['mule']))
        p.append(box(nm + f'_cabtop{s}', (cx, 0, 2.97), (2.36, 2.56, 0.16), M['mule']))
        rf = cyl(nm + f'_roof{s}', (0, 0, 0), 1.5, 2.9, M['mule_roof'], n=20)
        rf.rotation_euler = (0, math.pi / 2, 0)
        rf.scale = (0.3, 1.0, 1.0)
        rf.location = (cx + s * 0.1, 0, 3.0)
        p.append(rf)
        p.append(box(nm + f'_sill{s}', (cx, 0, 2.08), (2.4, 2.6, 0.07), M['mule_trim']))
        p.append(hull_ob(nm + f'_nose{s}', [(cx + s * 1.15, y, z) for y in (-1.1, 1.1) for z in (1.0, 1.75)] +
                         [(cx + s * 1.55, y, z) for y in (-0.9, 0.9) for z in (1.0, 1.35)], M['mule']))
        p.append(box(nm + f'_buffer{s}', (s * 4.82, 0, 0.82), (0.16, 2.5, 0.42), M['mule_red']))
        lp = cyl(nm + f'_lamp{s}', (0, 0, 0), 0.15, 0.24, M['brass'], n=14)
        lp.rotation_euler = (0, math.pi / 2, 0)
        lp.location = (cx + s * 1.3, 0, 1.95)
        p.append(lp)
        ln = cyl(nm + f'_lens{s}', (0, 0, 0), 0.11, 0.26, M['lamp_on'], n=14)
        ln.rotation_euler = (0, math.pi / 2, 0)
        ln.location = (cx + s * 1.32, 0, 1.95)
        p.append(ln)
        # the sloped hood from the cab down to the machinery deck
        p.append(hull_ob(nm + f'_hood{s}', [(cx - s * 1.15, y, z) for y in (-1.15, 1.15) for z in (1.0, 2.05)] +
                         [(s * 1.25, y, z) for y in (-1.05, 1.05) for z in (1.0, 1.6)], M['mule']))
        # steps and a grab rail
        p.append(box(nm + f'_step{s}', (cx, 1.42, 0.62), (0.7, 0.3, 0.05), M['iron']))
        p.append(box(nm + f'_step{s}b', (cx, -1.42, 0.62), (0.7, 0.3, 0.05), M['iron']))
    # the machinery deck and the windlass
    p.append(box(nm + '_deck', (0, 0, 1.3), (2.6, 2.1, 0.6), M['mule']))
    for y in (-0.72, 0.72):
        p.append(box(nm + f'_drumfr{y}', (0, y, 2.0), (1.5, 0.14, 0.9), M['black']))
    dr = cyl(nm + '_drum', (0, 0, 0), 0.6, 1.3, M['iron'], n=18)
    dr.rotation_euler = (math.pi / 2, 0, 0)
    dr.location = (0, 0, 2.25)
    p.append(dr)
    for y in (-0.6, 0.6):
        fl = cyl(nm + f'_drumfl{y}', (0, 0, 0), 0.85, 0.08, M['mule_red'], n=18)
        fl.rotation_euler = (math.pi / 2, 0, 0)
        fl.location = (0, y, 2.25)
        p.append(fl)
    cable = cyl(nm + '_cablewrap', (0, 0, 0), 0.68, 0.9, M['rope_w'], n=18)
    cable.rotation_euler = (math.pi / 2, 0, 0)
    cable.location = (0, 0, 2.25)
    p.append(cable)
    for y in (-1.45, 1.45):
        p.append(box(nm + f'_hrail{y}', (0, y, 1.85), (2.4, 0.04, 0.04), M['mule_trim']))
        for x in (-1.2, 0.0, 1.2):
            p.append(box(nm + f'_hpost{y}{x}', (x, y, 1.43), (0.04, 0.04, 0.86), M['mule_trim']))
    p.append(box(nm + '_plate', (0, 1.06, 1.35), (0.9, 0.03, 0.3), M['brass']))
    p.append(box(nm + '_plate2', (0, -1.06, 1.35), (0.9, 0.03, 0.3), M['brass']))
    for o in p:
        o.parent = root
    return root, Vector((0, 0, 2.95))


# ---- r1 fix (Dec 7): the 1999 Mitsubishi mule with a stronger silhouette (replaces mule1999 above): tall cabs at both
# ends with raked windscreens, a low machinery deck between them carrying two capstan drums, yellow handrails and
# buffer beams, a blue band, roof beacons and headlights.
M['mule_yel'] = surf('mu_yel', '#e0b21c', rough=0.5, blot=0.04)
M['beacon'] = emat('mu_beacon', '#ff8a1e', 2.0)


def mule1999(nm):
    root = link(bpy.data.objects.new(nm, None))
    p = []
    p.append(box(nm + '_frame', (0, 0, 0.8), (15.0, 2.9, 0.5), M['black']))
    for x in (-5.0, 5.0):
        p.append(box(nm + f'_truck{x}', (x, 0, 0.4), (3.4, 2.3, 0.55), M['black']))
        for dx in (-1.0, 1.0):
            for y in (-1.0, 1.0):
                w = cyl(nm + f'_wh{x}{dx}{y}', (0, 0, 0), 0.45, 0.14, M['iron'], n=14)
                w.rotation_euler = (math.pi / 2, 0, 0)
                w.location = (x + dx, y, 0.47)
                p.append(w)
    p.append(box(nm + '_deck', (0, 0, 1.7), (8.6, 2.8, 1.3), M['mule99']))
    p.append(box(nm + '_band', (0, 0, 1.25), (15.05, 3.02, 0.3), M['mule99_b']))
    for x in (-2.2, 2.2):
        dr = cyl(nm + f'_drum{x}', (0, 0, 0), 0.62, 1.5, M['iron'], n=16)
        dr.rotation_euler = (math.pi / 2, 0, 0)
        dr.location = (x, 0, 2.95)
        p.append(dr)
        for y in (-0.8, 0.8):
            fl = cyl(nm + f'_drfl{x}{y}', (0, 0, 0), 0.85, 0.08, M['mule_yel'], n=16)
            fl.rotation_euler = (math.pi / 2, 0, 0)
            fl.location = (x, y, 2.95)
            p.append(fl)
        p.append(box(nm + f'_drbase{x}', (x, 0, 2.45), (1.6, 2.0, 0.25), M['black']))
    p.append(box(nm + '_hatch', (0, 0, 2.5), (1.4, 2.0, 0.35), M['mule99']))
    for y in (-1.42, 1.42):
        p.append(box(nm + f'_hrail{y}', (0, y, 3.25), (8.4, 0.05, 0.05), M['mule_yel']))
        for x in (-4.0, -2.0, 0.0, 2.0, 4.0):
            p.append(box(nm + f'_hpost{y}{x}', (x, y, 2.8), (0.05, 0.05, 0.9), M['mule_yel']))
    for s in (1, -1):
        cx = s * 5.9
        p.append(box(nm + f'_cab{s}', (cx - s * 0.3, 0, 2.55), (2.6, 3.0, 3.0), M['mule99']))
        p.append(hull_ob(nm + f'_nose{s}', [(cx + s * 1.0, y, z) for y in (-1.5, 1.5) for z in (1.05, 4.05)] +
                         [(cx + s * 1.6, y, 1.05) for y in (-1.5, 1.5)] + [(cx + s * 1.6, y, 2.5) for y in (-1.5, 1.5)] +
                         [(cx + s * 1.15, y, 4.05) for y in (-1.5, 1.5)], M['mule99']))
        p.append(hull_ob(nm + f'_wind{s}', [(cx + s * 1.62, y, 2.62) for y in (-1.3, 1.3)] + [(cx + s * 1.2, y, 3.85) for y in (-1.3, 1.3)] +
                         [(cx + s * 1.5, y, 2.62) for y in (-1.3, 1.3)] + [(cx + s * 1.1, y, 3.85) for y in (-1.3, 1.3)], M['window']))
        for y in (-1.51, 1.51):
            p.append(box(nm + f'_cabside{s}{y}', (cx - s * 0.3, y, 3.2), (2.0, 0.05, 1.0), M['window']))
        p.append(box(nm + f'_cabroof{s}', (cx - s * 0.2, 0, 4.12), (3.1, 3.2, 0.14), M['mule_roof']))
        p.append(cyl(nm + f'_beacon{s}', (cx - s * 0.4, 0.9, 4.19), 0.12, 0.22, M['beacon'], n=8))
        p.append(box(nm + f'_buffer{s}', (s * 7.55, 0, 0.9), (0.14, 3.0, 0.5), M['mule_yel']))
        for y in (-1.0, 1.0):
            p.append(box(nm + f'_hl{s}{y}', (cx + s * 1.62, y, 1.9), (0.06, 0.4, 0.25), M['lamp_on']))
    for o in p:
        o.parent = root
    return root, Vector((2.2, 0, 3.6))


def place_mule(root, xs, ys, yaw=-math.pi / 2, frames=None):
    frames = frames or list(range(N))
    bake_vec(root, 'location', frames, [(xs, ys(f), ZTOP + 0.12) for f in frames], interp='LINEAR')
    root.rotation_euler = (0, 0, yaw)


def mule_world(xs, y, local):
    # yaw -90: local +x -> -y
    return Vector((xs + local.y, y - local.x, ZTOP + 0.12 + local.z))


# ================================================================== flags (cloth with a travelling wave)
def flag_cloth(name, img, w, h, hoist_top, yaw=0.0, amp=0.25, speed=0.11):
    """a flag: hoist edge at hoist_top (top corner), flying along local +x; displaced by a travelling wave whose
    strength grows away from the hoist (a vertex group)"""
    bm = bmesh.new()
    nx, nz = 20, 10
    vs = {}
    for i in range(nx + 1):
        for j in range(nz + 1):
            vs[(i, j)] = bm.verts.new((w * i / nx, 0, -h * j / nz))
    for i in range(nx):
        for j in range(nz):
            bm.faces.new((vs[(i, j)], vs[(i, j + 1)], vs[(i + 1, j + 1)], vs[(i + 1, j)]))
    ob = bm_ob(name, bm, img_mat(name + '_m', os.path.join(TEX, img), rough=0.8))
    me = ob.data
    ul = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            ul.data[li].uv = (v.x / w, 1 + v.z / h)
    vg = ob.vertex_groups.new(name='fly')
    for v in me.vertices:
        vg.add([v.index], min(1.0, 0.15 + v.co.x / w), 'REPLACE')
    ob.location = hoist_top
    ob.rotation_euler = (0, 0, yaw)
    if LIFE:
        tex = bpy.data.textures.new(name + '_wave', 'WOOD')
        tex.wood_type, tex.noise_basis_2 = 'BANDS', 'SIN'
        em = link(bpy.data.objects.new(name + '_wv', None))
        em.scale = (w * 0.9, w * 0.9, w * 0.9)
        md = ob.modifiers.new('wave', 'DISPLACE')
        md.texture, md.texture_coords, md.texture_coords_object = tex, 'OBJECT', em
        md.direction, md.strength, md.mid_level = 'Y', amp * w, 0.5
        md.vertex_group = 'fly'
        em.parent = ob
        for f in (0, N - 1):
            em.location.x = -f * speed * w
            em.keyframe_insert('location', index=0, frame=f)
        for fc in em.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
    return ob


# ================================================================== life: gulls, smoke
def gulls(center, n=5, rad=40.0, z=30.0, seed=3):
    if not LIFE:
        return
    rp = random.Random(seed)
    m = surf('gull', '#f2efe8', rough=0.8, facet=0.0, blot=0.0)
    frames = list(range(N))
    for i in range(n):
        ob = mesh_ob(f'gull{i}', [(-0.75, 0.1, 0.12), (0, 0, 0), (0.75, 0.1, 0.12), (0, -0.25, 0.0), (0, 0.3, 0.02)],
                     [(0, 1, 3), (1, 2, 3), (0, 4, 1), (1, 4, 2)], m)
        r_ = rad * rp.uniform(0.5, 1.2)
        ph = rp.uniform(0, 6.28)
        sp = rp.uniform(0.08, 0.15) * rp.choice((-1, 1))
        zz = z + rp.uniform(-8, 10)
        c = Vector(center)
        locs, rots, scl = [], [], []
        for f in frames:
            a = ph + sp * f / FPS * 2
            p = c + Vector((math.cos(a) * r_, math.sin(a) * r_ * 0.6, zz + 1.5 * math.sin(f / FPS * 0.7 + ph)))
            locs.append(tuple(p))
            rots.append((0, math.radians(15 * (1 if sp > 0 else -1)), a + (math.pi / 2 if sp > 0 else -math.pi / 2) + math.pi / 2))
            flap = (f // 3) % 4 if rp.random() < 1.0 else 0
            scl.append((1.0, 1.0, (1.0, 0.2, -0.6, 0.2)[flap] if (f // 48 + i) % 3 == 0 else 1.0))
        bake_vec(ob, 'location', frames, locs, interp='LINEAR')
        bake_vec(ob, 'rotation_euler', frames, rots, interp='LINEAR')
        bake_vec(ob, 'scale', frames, scl)


def smoke(name, at_fn, wind=Vector((0.0, 1.0, 0.25)), dens=0.6, size=4.0, col=(0.32, 0.31, 0.3)):
    """soft volumetric funnel smoke: three stretched volume blobs (noise x quadratic-sphere falloff, 4D noise animated)
    trailing downwind from the funnel top; never faceted balls"""
    if NOVOL or not LIFE:
        return
    frames = list(range(0, N, 2))
    for k, (off, s, d) in enumerate(((0.6, 1.0, 1.0), (2.0, 1.8, 0.6), (3.8, 2.8, 0.35))):
        bpy.ops.mesh.primitive_cube_add(size=2.0)
        ob = bpy.context.active_object
        ob.name = f'{name}{k}'
        ob.scale = (size * s * 0.8, size * s * 1.7, size * s * 0.9)
        m = bpy.data.materials.new(f'{name}{k}_m')
        m.use_nodes = True
        nt = m.node_tree
        for n_ in list(nt.nodes):
            if n_.type != 'OUTPUT_MATERIAL':
                nt.nodes.remove(n_)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        gr = nt.nodes.new('ShaderNodeTexGradient')
        gr.gradient_type = 'QUADRATIC_SPHERE'
        nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])
        no = nt.nodes.new('ShaderNodeTexNoise')
        no.noise_dimensions = '4D'
        no.inputs['Scale'].default_value = 1.6
        no.inputs['Detail'].default_value = 4.0
        nt.links.new(tc.outputs['Object'], no.inputs['Vector'])
        for f in (0, N - 1):
            no.inputs['W'].default_value = f / FPS * 0.3 + k
            no.inputs['W'].keyframe_insert('default_value', frame=f)
        cr = nt.nodes.new('ShaderNodeValToRGB')
        nt.links.new(no.outputs['Fac'], cr.inputs[0])
        cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.42, (0, 0, 0, 1)
        cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.7, (1, 1, 1, 1)
        mu = nt.nodes.new('ShaderNodeMath')
        mu.operation = 'MULTIPLY'
        nt.links.new(gr.outputs['Fac'], mu.inputs[0])
        nt.links.new(cr.outputs[0], mu.inputs[1])
        mu2 = nt.nodes.new('ShaderNodeMath')
        mu2.operation = 'MULTIPLY'
        nt.links.new(mu.outputs[0], mu2.inputs[0])
        mu2.inputs[1].default_value = dens * d
        pv = nt.nodes.new('ShaderNodeVolumePrincipled')
        pv.inputs['Color'].default_value = col + (1,)
        nt.links.new(mu2.outputs[0], pv.inputs['Density'])
        nt.links.new(pv.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
        ob.data.materials.append(m)
        w = wind.normalized()
        locs = [tuple(Vector(at_fn(f)) + w * size * (off * 1.6)) for f in frames]
        bake_vec(ob, 'location', frames, locs, interp='LINEAR')
        ob.rotation_euler = (0, 0, math.atan2(-w.x, w.y))


def haze_box(name, lo, hi, dens, aniso=0.45, col=(1.0, 0.95, 0.88)):
    if NOVOL:
        return None
    lo = (lo[0] - 500.0, lo[1] - 500.0, lo[2])
    hi = (hi[0] + 500.0, hi[1] + 500.0, max(hi[2], 90.0))
    dens *= 0.4
    c = [(a + b) / 2 for a, b in zip(lo, hi)]
    s = [b - a for a, b in zip(lo, hi)]
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=c)
    hz = bpy.context.active_object
    hz.name = name
    hz.scale = s
    vm = bpy.data.materials.new(name)
    vm.use_nodes = True
    vt = vm.node_tree
    for n_ in list(vt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            vt.nodes.remove(n_)
    pv = vt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value = dens
    pv.inputs['Anisotropy'].default_value = aniso
    pv.inputs['Color'].default_value = col + (1.0,)
    vt.links.new(pv.outputs['Volume'], vt.nodes['Material Output'].inputs['Volume'])
    hz.data.materials.append(vm)
    hz.visible_shadow = False
    return hz


# ================================================================== people (cards)
WORKERS = ['ep4_canal_worker'] + [f'ep4_canal_worker_v{i}' for i in range(1, 8)]
GOLD = ['ep4_goldroll_k', 'ep4_goldroll_f']
OFF99, SAIL, PAN = 'ep4_official1999', 'ep4_sailor1999', 'ep4_panama1999'


def stander(nm, name, foot, face, frames, h=None, seed=0, tint=None):
    """a standing figure facing `face` (compass deg), nearest drawn bearing each frame (on twos)"""
    rp = random.Random(seed)
    card = Card(nm, h or rp.uniform(1.66, 1.78), tint=tint or tuple(rp.uniform(0.94, 1.04) for _ in range(3)), seed=seed or hash(nm),
                breath=(0.005, rp.uniform(2.8, 4.0)))
    foot = Vector(foot)
    for f in frames:
        g = twos(f)
        c, fl, _ = pick(name, face, foot, cam_at(g))
        card.set(f, name, c, fl, foot)
    return card


def crowd_line(tag, p0, p1, n, face, frames, sets, seed):
    rp = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    out = []
    last = None
    for i in range(n):
        u = (i + rp.uniform(-0.3, 0.3)) / max(1, n - 1)
        foot = p0.lerp(p1, max(0, min(1, u))) + Vector((rp.uniform(-0.6, 0.6), rp.uniform(-0.6, 0.6), 0))
        opts = [s for s in sets if s != last] or sets
        nm_ = rp.choice(opts)
        last = nm_
        out.append(stander(f'{tag}{i}', nm_, foot, face + rp.uniform(-35, 35), frames, seed=seed * 100 + i))
    return out


def realise_all():
    for c in CARDS:
        c.realise(cam_at)


SWAPS = set()


def keyed_swaps(card):
    prev = None
    for f in sorted(card.fr):
        k = tuple(s[0] for s in card.fr[f])
        if prev is not None and k != prev:
            SWAPS.add(f)
            SWAPS.add(f + 1)
        prev = k


# ================================================================== render settings
ee = sc.eevee
sc.render.engine = 'BLENDER_EEVEE'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '24'))
ee.use_gtao = True
ee.gtao_distance, ee.gtao_factor = 2.5, 1.3
ee.use_soft_shadows = True
ee.shadow_cube_size = '1024'
ee.shadow_cascade_size = '4096'
ee.use_shadow_high_bitdepth = True
ee.use_bloom = True
ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = 0.9, 0.06, 5.0
ee.use_ssr = True
ee.use_ssr_refraction = False
ee.ssr_quality, ee.ssr_max_roughness = 0.5, 0.3
ee.use_volumetric_lights = True
ee.use_volumetric_shadows = True
ee.volumetric_tile_size = '8'
ee.volumetric_samples = 48
ee.volumetric_start, ee.volumetric_end = 1.0, 400.0
sc.render.use_motion_blur = not os.environ.get('NOMB')
ee.motion_blur_shutter = 0.5
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = SCALE
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'          # (BUILD_BRIEF v2 base settings)
sc.view_settings.look = 'None'


# r2 (Dec 12): the overrides of this round (light, concrete, land, locomotives, the shots): set06_r2.py. R1=1 skips them
if not os.environ.get('R1'):
    exec(compile(open(os.path.join(HERE, 'set06_r2.py'), encoding='utf-8').read(), 'set06_r2.py', 'exec'), globals())


# ================================================================== the build (common)
build_walls()
build_coping_dressing()
control_house()
build_ground()
build_ridges()
build_banks()
WATER = {}


def water_level_fn():
    """the west chamber level per frame for this shot"""
    lo, hi = -11.0, -2.5
    if CAMN == 's06_01':
        a, b = (-8.0, -11.0) if DIRN == 'down' else (-11.0, -8.0)
        return lambda f: a + (b - a) * smooth((f - 0) / (N - 1))
    if CAMN == 's06_05':
        return lambda f: -10.5 + 2.6 * smooth(f / (N - 1))
    return lambda f: lo


WL = globals().get('water_level_r2', water_level_fn)()
ww = water_plane('waterW', CH_W[0] - NICHE, CH_W[1] + NICHE, YG + 0.3, YM - 0.5, 0.0)
bake(ww, 'location', 2, list(range(N)), [WL(f) for f in range(N)], 'LINEAR')
water_plane('waterE', CH_E[0] - NICHE, CH_E[1] + NICHE, YG + 0.3, YM - 0.5, -6.0)
water_plane('waterApp', -600, 600, -1600, YG - 0.2 if True else YG, -11.0)
water_plane('waterUp', -42.5, 42.5, YM + 0.5, Y1, 6.0)
water_plane('waterLake', -500, 700, Y1, 1600, 6.0)
WATER['W'] = ww

# ================================================================== per-shot staging
SHIP = None


def ship_motion(yc_fn):
    """the ship root follows yc_fn(f) along the west chamber centre line, its waterline on the water"""
    frames = list(range(N))
    return [(CXW, yc_fn(f), WL(f)) for f in frames]


def setup_1914(yc_fn, gate_fn, mule_lead=15.0):
    """the Ancon in the west chamber (bow south) + four GE mules with tow lines; gates per gate_fn"""
    global SHIP
    root, chocks, ftop = ancon('ancon')
    root.rotation_euler = (0, 0, -math.pi / 2)
    locs = ship_motion(yc_fn)
    bake_vec(root, 'location', list(range(N)), locs, interp='LINEAR')
    SHIP = (root, locs)
    build_gates(gate_fn)
    L2 = 74.5
    mules = []
    for nm, xs, fore, ck in (('muleWf', TRACK_W, True, 'bow_s'), ('muleCf', TRACK_C, True, 'bow_p'),
                             ('muleWa', TRACK_W, False, 'st_s'), ('muleCa', TRACK_C, False, 'st_p')):
        rt, drum = mule1914(nm)
        if fore:
            ys = (lambda f, xs=xs: yc_fn(f) - L2 - mule_lead)
        else:
            ys = (lambda f, xs=xs: yc_fn(f) + L2 + 12.0)
        place_mule(rt, xs, ys)
        rp_ = rope_ob('tow_' + nm, 0.045)
        # (bow to starboard / port: the ship's local -y is world +x? local (lx, ly) -> world (ly, -lx): port (-y) is
        # world -x = the west side. So the west-wall mules take the PORT chocks)
        ck = ck.replace('_s', '_p') if xs == TRACK_W else ck.replace('_p', '_s')
        rope_bake(rp_, (lambda f, xs=xs, ys=ys: mule_world(xs, ys(f), drum)),
                  (lambda f, ck=ck: ship_world(locs[f], chocks[ck])))
        mules.append((rt, xs, ys))
    smoke('smk', lambda f: ship_world(locs[f], ftop), wind=Vector((0.25, 1.0, 0.35)), dens=0.5, size=3.2)
    return root, chocks, mules


def gate_open_fn(f0, f1):
    return lambda f: ease_io((f - f0) / max(1, f1 - f0))


def shot_s06_01():
    # wide, low from the west wall coping by the lower gates, looking up the chamber; the water falls (DIR=down)
    yc = lambda f: -45.5
    setup_1914(yc, lambda f: 0.0, mule_lead=8.0)

    def camf(f):
        u = ease_io(f / (N - 1))
        p0 = Vector((-43.75, -141.5, 1.6))      # r1 fix: on the coping edge, off the towing track, clear of the pit
        tgt = Vector((-20.0, -60.0, 7.0))
        d = (tgt - p0).normalized()
        p = p0 + d * 3.0 * u + Vector((0, 0, -0.35 * u)) + drift(f, 0.015)
        return p, tgt + Vector((0, 0, -1.0 * u)), 24, 60.0, 8.0
    bake_camera(camf)
    frames = list(range(N))
    # line handlers on the west coping near the lens, onlookers on the centre wall
    stander('hand0', 'ep4_canal_worker_v3', (-44.2, -132.0, ZTOP + 0.12), 90, frames, seed=11)
    stander('hand1', 'ep4_canal_worker', (-45.0, -122.0, ZTOP + 0.12), 70, frames, seed=12)
    stander('hand2', 'ep4_goldroll_f', (-44.0, -112.0, ZTOP + 0.12), 100, frames, seed=13, h=1.76)
    crowd_line('cw', (-6.5, -128.0, ZTOP + 0.12), (-6.0, -60.0, ZTOP + 0.12), 9, 270, frames, WORKERS + GOLD, 21)
    gulls((-25.0, -70.0, 0), n=4, rad=30, z=28, seed=5)
    haze_box('hz01', (-44, -150, -11), (-8, 40, 30), 0.0035)


def shot_s06_02():
    # the mule: low on the centre-wall track; the forward mule rolls toward the lens, the tow line down to the bow
    yc = lambda f: -5.0 - 1.2 * smooth(f / (N - 1))       # r1: up-chamber, clear of the bull wheel and strut
    root, chocks, mules = setup_1914(yc, lambda f: 0.0, mule_lead=12.0)
    rt, xs, ys = mules[1]

    def camf(f):
        u = ease_io(f / (N - 1))
        my = ys(f)
        p = Vector((TRACK_C + 4.2, my - 12.5 - 0.6 * u, ZTOP + 1.05)) + drift(f, 0.01)
        tgt = Vector((TRACK_C - 5.0, my + 6.0, ZTOP + 3.4))
        return p, tgt, 28, 13.0, 5.6
    bake_camera(camf)
    frames = list(range(N))
    # the operator at the cab door (walking along the running board with the mule: he rides it)
    op = Card('operator', 1.72, seed=31, breath=(0.004, 3.3))
    for f in frames:
        g = twos(f)
        foot = mule_world(xs, ys(f), Vector((0.2, 1.55, 0.95)))
        c, fl, _ = pick('ep4_canal_worker_v1', 300, foot, cam_at(g))
        op.set(f, 'ep4_canal_worker_v1', c, fl, foot)
    crowd_line('cw', (-7.7, -78.0, ZTOP + 0.12), (-7.6, -30.0, ZTOP + 0.12), 6, 270, frames, WORKERS, 22)
    haze_box('hz02', (-44, -160, -11), (0, 60, 25), 0.003)


def shot_s06_03():
    # the gates swing: from the approach wall top by the centre-wall hinge, looking up into the chamber; the leaves part
    # and swing back into their recesses, revealing the Ancon's bow; the bull wheel turns in the foreground pit
    yc = lambda f: -45.5
    setup_1914(yc, gate_open_fn(30, N - 30), mule_lead=2.0)

    def camf(f):
        # r1: from the centre wall upstream of the gates, looking south-west over the turning bull wheel at the east
        # leaf swinging back into its recess and the west leaf beyond; the Pacific reach opens behind (the spec's row)
        u = ease_io(f / (N - 1))
        p = Vector((6.2, -130.6, 4.6)) + Vector((-0.5 * u, -0.6 * u, -0.3 * u)) + drift(f, 0.01)
        tgt = Vector((-19.0, -148.0, -4.0)) + Vector((-2.0 * u, 0, 0))
        return p, tgt, 21, 12.0, 8.0
    bake_camera(camf)
    frames = list(range(N))
    # gate tenders riding the leaves' walkways (they move with the leaf)
    for i, (key, dist) in enumerate((('ww', 6.0), ('we', 5.0), ('we', 12.0))):
        leaf, yaws = GATES[key]
        hin = Vector(leaf.location)
        side = 1 if key == 'ww' else -1
        nm_ = ['ep4_canal_worker_v2', 'ep4_canal_worker', 'ep4_canal_worker_v5'][i]
        card = Card(f'tender{i}', 1.72, seed=40 + i, breath=(0.004, 3.0 + i * 0.4))
        for f in frames:
            g = twos(f)
            y = yaws[f]
            foot = hin + Vector((dist * math.cos(y) - side * 1.05 * math.sin(y), dist * math.sin(y) + side * 1.05 * math.cos(y), ZTOP + 0.74))
            c, fl, _ = pick(nm_, math.degrees(math.pi / 2 - y) + 180, foot, cam_at(g))
            card.set(f, nm_, c, fl, foot)
    stander('gt_c', 'ep4_goldroll_f', (-2.6, -147.5, ZTOP + 0.12), 300, frames, seed=45, h=1.76)
    stander('gt_d', 'ep4_canal_worker_v4', (4.4, -137.6, ZTOP + 0.12), 230, frames, seed=46)
    stander('gt_e', 'ep4_canal_worker_v6', (-3.6, -133.0, ZTOP + 0.12), 200, frames, seed=47)
    gulls((-24.0, -120.0, 0), n=3, rad=25, z=22, seed=8)
    haze_box('hz03', (-44, -170, -11), (0, -40, 30), 0.0035)


def shot_s06_04():
    # the hold: low over the approach water, looking up the chamber; the Ancon towed out through the open gates toward
    # the lens; control house and the upper steps beyond; people on the walls; gulls; the funnel smoke
    yc = lambda f: -78.0 - 9.0 * (f / (N - 1))
    setup_1914(yc, lambda f: 1.0, mule_lead=14.0)

    def camf(f):
        u = ease_io(f / (N - 1))
        p0 = Vector((-9.9, -252.0, 1.5))        # r1: the centre approach wall's edge (the old camera sat inside the bank)
        tgt = Vector((-23.0, -120.0, 5.0))
        d = (tgt - p0).normalized()
        p = p0 + d * 2.0 * u + drift(f, 0.02)
        return p, tgt, 35, 130.0, 8.0
    bake_camera(camf)
    frames = list(range(N))
    crowd_line('cA', (-6.6, -243.0, ZTOP + 0.12), (-7.2, -196.0, ZTOP + 0.12), 10, 270, frames, WORKERS + GOLD, 31)
    crowd_line('cB', (-49.0, -205.0, ZTOP + 0.12), (-47.5, -158.0, ZTOP + 0.12), 9, 90, frames, WORKERS + GOLD, 32)
    crowd_line('cC', (-2.0, -150.0, ZTOP + 0.12), (2.0, -120.0, ZTOP + 0.12), 7, 250, frames, GOLD + WORKERS[:3], 33)
    # guests at the Ancon's boat-deck rail (small; they ride the ship)
    root, locs = SHIP
    for i in range(7):
        lx = 2.0 + i * 2.3
        nm_ = GOLD[i % 2] if i % 3 else 'ep4_canal_worker_v1'
        card = Card(f'guest{i}', 1.72, seed=60 + i, breath=(0.004, 3.0 + i * 0.3))
        for f in frames:
            g = twos(f)
            foot = ship_world(locs[f], Vector((lx, -5.6 + (i % 2) * 0.4, 11.25)))
            c, fl, _ = pick(nm_, 200 + (i % 3) * 20, foot, cam_at(g))
            card.set(f, nm_, c, fl, foot)
    gulls((-20.0, -200.0, 0), n=6, rad=45, z=20, seed=11)
    haze_box('hz04', (-60, -300, -11), (60, -20, 40), 0.0028)


def shot_s06_05():
    # ch 12: late afternoon wide from the west bank, a steamer rising in the chamber (DIR up), long shadows
    yc = lambda f: -40.0
    setup_1914(yc, lambda f: 0.0)

    def camf(f):
        u = ease_io(f / (N - 1))
        p = Vector((-62.0 + 3.0 * u, -232.0 + 1.0 * u, 15.0 - 0.5 * u))    # r1: over the west wall (the bank hid the chamber)
        tgt = Vector((-22.0, -60.0, -2.0))
        return p, tgt, 35, 170.0, 11.0
    bake_camera(camf)
    frames = list(range(N))
    crowd_line('cw', (-6.5, -120.0, ZTOP + 0.12), (-6.5, -20.0, ZTOP + 0.12), 6, 270, frames, WORKERS, 51)
    gulls((-40.0, -100.0, 0), n=4, rad=60, z=40, seed=13)
    haze_box('hz05', (-90, -260, -11), (60, 160, 60), 0.0016, col=(1.0, 0.86, 0.68))


def setup_1999(yc_fn):
    global SHIP
    root, chocks, ftop = box_ship('boxship')
    root.rotation_euler = (0, 0, -math.pi / 2)
    locs = ship_motion(yc_fn)
    bake_vec(root, 'location', list(range(N)), locs, interp='LINEAR')
    SHIP = (root, locs)
    build_gates(lambda f: 1.0)
    L2 = 147.0
    for nm, xs, dy, ck in (('m1', TRACK_W, -L2 - 14, 'bow_p'), ('m2', TRACK_C, -L2 - 14, 'bow_s'), ('m3', TRACK_W, 0.0, 'mid_p'),
                           ('m4', TRACK_C, 6.0, 'mid_s'), ('m5', TRACK_W, L2 + 14, 'st_p'), ('m6', TRACK_C, L2 + 14, 'st_s')):
        rt, drum = mule1999(nm)
        ys = (lambda f, dy=dy: yc_fn(f) + dy)
        place_mule(rt, xs, ys)
        rp_ = rope_ob('tow_' + nm, 0.05)
        rope_bake(rp_, (lambda f, xs=xs, ys=ys: mule_world(xs, ys(f), drum)), (lambda f, ck=ck: ship_world(locs[f], chocks[ck])))
    # the funnel's faint exhaust shimmer (thin, warm)
    smoke('smk', lambda f: ship_world(locs[f], ftop), wind=Vector((0.3, 1.0, 0.4)), dens=0.15, size=3.0, col=(0.5, 0.45, 0.42))
    return root


def flagstaffs():
    """the two staffs in front of the control house (centre wall, y ~100): U.S. (y 97) and Panama (y 103)"""
    out = {}
    for key, y in (('us', 97.0), ('pa', 103.5)):
        x = -1.0
        cyl(f'staff_{key}_base', (x, y, ZTOP), 0.45, 0.5, M['conc_dry'], n=12)
        cyl(f'staff_{key}', (x, y, ZTOP + 0.5), 0.09, 11.5, surf('staffm', '#e9e4d8', rough=0.4, spec=0.4), n=10, r2=0.05)
        cyl(f'staff_{key}_truck', (x, y, ZTOP + 12.0), 0.16, 0.2, M['brass'], n=10)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(x, y, ZTOP + 12.35), segments=12, ring_count=6)
        bpy.context.active_object.data.materials.append(M['brass'])
        cyl(f'staff_{key}_cleat', (x + 0.11, y, ZTOP + 1.2), 0.04, 0.3, M['brass'], n=6)
        out[key] = Vector((x, y, ZTOP))
    return out


def shot_s06_06():
    # sunset 1999: from the east bank looking west across both chambers, the container ship passing out through the
    # open lower gates, six modern mules, silhouettes against the low sun; slow lateral track
    yc = lambda f: 4.0 - 7.0 * (f / (N - 1))
    setup_1999(yc)
    flagstaffs()

    def camf(f):
        u = ease_io(f / (N - 1))
        # r1: from the centre approach wall below the gates: the bow comes out between the open leaves toward the
        # lens, a Mitsubishi mule close on the near track, the box stack towering in the noon light
        p = Vector((3.6 - 1.5 * u, -184.0, 5.2)) + drift(f, 0.01)
        tgt = Vector((-22.0, -125.0, 7.0))
        return p, tgt, 28, 40.0, 8.0
    bake_camera(camf)
    frames = list(range(N))
    for i, (x, y) in enumerate(((2.2, -171.0), (3.3, -169.2), (-50, -175), (-1.5, -150))):
        stander(f'p99_{i}', OFF99, (x, y, ZTOP + 0.12), 270, frames, seed=70 + i)
    gulls((-10.0, -60.0, 0), n=5, rad=70, z=45, seed=17)
    haze_box('hz06', (-70, -200, -11), (70, 100, 60), 0.0045, aniso=0.7, col=(1.0, 0.8, 0.6))


def shot_s06_07():
    # (Dec 4 fact check) noon, Dec 31, 1999: only Panama's flag goes up (the U.S. flag came down on Dec 30; its staff
    # stands bare beside). Low, looking up south-west at the staff with the high sun behind the flag (a strong rim through
    # the cloth); the Panamanian official hauls hand over hand; two U.S. officials stand by; the container stack slides
    # past behind
    yc = lambda f: 30.0 - 6.0 * (f / (N - 1))
    setup_1999(yc)
    st = flagstaffs()

    def camf(f):
        u = ease_io(f / (N - 1))
        p = Vector((3.4, 110.3, ZTOP + 0.85)) + Vector((-0.6 * u, -0.5 * u, 0.1 * u)) + drift(f, 0.008)
        tgt = Vector((-1.0, 103.5, 2.5 + 7.0 * u))
        return p, tgt, 28, 10.0, 5.6
    bake_camera(camf)
    frames = list(range(N))
    zt = ZTOP + 11.9
    fpa = flag_cloth('flag_pa', 'flag_pa.png', 3.0, 2.0, (0, 0, 0), yaw=math.pi, amp=0.2, speed=0.12)
    fpa.data.materials[0] = img_mat('flag_pa_tr', os.path.join(TEX, 'flag_pa.png'), rough=0.8, translucent=0.45)
    # (yaw pi: the fly runs west, to the camera's right; the sun is high in the south, behind the cloth)
    zp = [ZTOP + 3.4 + (zt - ZTOP - 3.4) * ease_io((f - 20) / (N - 40)) for f in frames]
    bake_vec(fpa, 'location', frames, [(st['pa'].x - 0.12, st['pa'].y, z) for z in zp], interp='LINEAR')
    # the puller: hand-over-hand cells pa2 / pa3 alternating (on twos, 8 frames each), on the camera's left of the
    # staff, facing it (image right: no flip)
    pan = Card('panama', 1.75, seed=82, breath=(0.0, 3.0))
    foot_p = st['pa'] + Vector((0.55, -0.42, 0.0))
    for f in frames:
        g = twos(f)
        pan.set(f, PAN, ('pa2', 'pa3')[(g // 8) % 2], False, foot_p)
    stander('off99', OFF99, st['pa'] + Vector((3.4, -2.6, 0.0)), 300, frames, seed=83, h=1.78)
    stander('off99b', OFF99, st['pa'] + Vector((4.6, -3.6, 0.0)), 310, frames, seed=84, h=1.74, tint=(0.96, 0.98, 1.04))
    # halyard (rope cells: no rope is drawn on the sheet, so the 3D rope ends at the recorded fist points)
    fist = sset(PAN)[1]['fist']
    truck = st['pa'] + Vector((0.0, 0.0, 12.2))

    def up_f(f):
        q = fist[pan.fr[f][0][0][1]][0]
        return pan.cell_px_world(f, q[0], q[1])

    def lo_f(f):
        q = fist[pan.fr[f][0][0][1]][-1]
        return pan.cell_px_world(f, q[0], q[1])
    r1 = rope_ob('hal_pa_a', 0.012, M['rope_w'])
    rope_bake(r1, up_f, lambda f: truck)
    r2 = rope_ob('hal_pa_b', 0.012, M['rope_w'])
    rope_bake(r2, lambda f: truck + Vector((-0.04, 0, 0)), lambda f: Vector((st['pa'].x - 0.13, st['pa'].y, zp[f])))
    r3 = rope_ob('hal_pa_c', 0.012, M['rope_w'])
    rope_bake(r3, lambda f: Vector((st['pa'].x - 0.13, st['pa'].y, zp[f] - 2.0)), lo_f)
    LOG.append(f'fist pa f24 {tuple(round(v, 2) for v in up_f(24))}')
    gulls((-20.0, 95.0, 0), n=3, rad=35, z=28, seed=19)
    # a back rim on the flag and the cards from the sun side (high, south), and a cool fill from the north sky
    area('rim07', (-2.0, 90.0, 16.0), (-1.5, 103.5, 9.0), 6.0, 6000.0, (1.0, 0.95, 0.85))
    area('fill07', (9.0, 118.0, 6.0), (-1.0, 103.5, 3.0), 8.0, 1200.0, (0.72, 0.8, 1.0))


globals().get('shot2_' + CAMN, globals()['shot_' + CAMN])()
# r1: no lamp post within 10 m of the lens (one stood across s06_03 and s06_06)
for o_ in list(bpy.data.objects):
    if o_.name.startswith(('lamp_', 'chlamp_')):
        if min((Vector(o_.location).to_2d() - cam_at(f_).to_2d()).length for f_ in (0, N - 1)) < 15.0:
            if o_ in LAMPS:
                LAMPS.remove(o_)
            bpy.data.objects.remove(o_)
animate_water()
clouds()
# a soft fill opposite the sun (sky bounce) and a back rim for the wides
area('fill', tuple(cam_at(0) + Vector((0, 0, 30))), tuple(cam_at(0) + Vector((0, 50, 0))), 120.0,
     {'1914': 9000.0, 'pm': 7000.0, '1999': 5000.0}[ERA], (0.75, 0.82, 1.0))
# the sun's disc (late afternoon / sunset): an emissive disc far out along the sun direction
if ERA == 'pm':
    c0 = cam_at(0)
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=32, radius=58.0)
    sd = bm_ob('sundisc', bm, emat('sundisc_m', '#ffd890' if ERA == '1999' else '#fff0c8', 30.0))
    sd.location = c0 + SUND * 6000.0
    sd.rotation_euler = SUND.to_track_quat('Z', 'Y').to_euler()
    camd.clip_end = 9000
# palm fronds sway
if LIFE:
    for i, fr in enumerate(FRONDS):
        base = fr.rotation_euler.z
        bake(fr, 'rotation_euler', 2, list(range(0, N, 2)), [base + math.radians(1.5) * math.sin(f / FPS * 1.1 + i) for f in range(0, N, 2)], 'LINEAR')
realise_all()
if MODE == 'move':
    for c in CARDS:
        keyed_swaps(c)
print('SET06', CAMN, ERA, DIRN, 'frames', N, 'cards', len(CARDS), 'objects', len(bpy.data.objects), flush=True)
for l in LOG:
    print('SET06 LOG', l, flush=True)

lv = bpy.app.driver_namespace.get('look_v2')
if lv and os.environ.get('LOOK_V2'):
    try:
        lv['enable'](['cardlight', 'levels', 'rim', 'contact', 'grade', 'key'], mood='day')
    except Exception as e:
        print('look_v2 enable failed', e, flush=True)

TAG, PF_FRAMES = 'SET06', [ED['H'], N - ED['H'] - 1]
exec(compile(open(os.path.join(HERE, 'preflight_cam.py'), encoding='utf-8').read(), 'preflight_cam.py', 'exec'), globals())
os.makedirs(OUT, exist_ok=True)
base_samples = ee.taa_render_samples


def render_frame(f, path):
    sc.frame_set(f)
    ee.taa_render_samples = 48 if (MODE == 'move' and f in SWAPS) else base_samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


if MODE == 'still':
    fr = os.environ.get('FRAMES')
    fl = [int(x) for x in fr.split(',')] if fr else [ED['H'], N - ED['H'] - 1]
    for f in fl:
        render_frame(f, os.path.join(OUT, f'set06_{CAMN}_f{f:03d}.png'))
else:
    d = os.path.join(OUT, CAMN)
    os.makedirs(d, exist_ok=True)
    t0 = time.time()
    for f in range(0, N, int(os.environ.get('STEP', '1'))):
        p = os.path.join(d, f'{f:04d}.png')
        if os.path.exists(p) and not os.environ.get('FORCE'):
            continue
        render_frame(f, p)
    print('SET06 move done', CAMN, round(time.time() - t0), 's', flush=True)
