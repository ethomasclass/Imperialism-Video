# Ep 3 ch 8: the shared start and finish of ch8_trench.py and ch8_igbaras.py (not a script: those files exec it in their
# own globals, part 'start' at the top, then call finish_light(), cam_rig() and render() at the end). After kawit.py /
# ch45.py: the church kit's helpers, light, sky and compositor; the people library (for the hook's walking cards); static
# cards after ch67.py's scard(); FX smoke; look.py's finish.
import bpy, bmesh, math, os, sys, random, time, zlib, json
from mathutils import Vector, Matrix

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep3_preview', 'ch8'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE') or (argv[2] if len(argv) > 2 else 'still')
EP1 = os.path.join(ROOT, 'ep1', 'blender')
EP2 = os.path.join(ROOT, 'ep2', 'blender')
KIT = os.path.join(ROOT, 'tests', 'blender_church')
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')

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
ED = {'__name__': 'ch8_edit'}
exec(compile(open(os.path.join(HERE, 'ch8_edit.py'), encoding='utf-8').read(), os.path.join(HERE, 'ch8_edit.py'), 'exec'), ED)

sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target', 'Human Armature', 'Human_Mesh'}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
FPS = 24
sc.render.fps = FPS
N = ED['SHOTS'][CAMN]
FRAME = os.environ.get('FRAME', '24')
FRAME = N - 1 if FRAME == 'last' else int(FRAME)
sc.frame_start, sc.frame_end = 0, N - 1
NK = max(N, FRAME + 1, *[int(v) + 1 for v in os.environ.get('FRAMES', '').split(',') if v])
TQ = [math.floor(f / FPS * 12) / 12 for f in range(NK)]
KF = list(range(0, NK, 2))
F_ = lambda t: int(round(t * FPS))
FX = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FX)


def smoother(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def _const(ob):
    for idb in (ob, getattr(ob, 'data', None)):
        ad = getattr(idb, 'animation_data', None)
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'


def mixhex(a, b, t):
    a, b = a.lstrip('#'), b.lstrip('#')
    return '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}' for i in (0, 2, 4))


def emat(name, col, s=1.0, alpha=None):
    """a flat emissive material (flames, lit glass); alpha < 1 blends it"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = lin(col)
    em.inputs['Strength'].default_value = s
    out = nt.nodes['Material Output']
    if alpha is None:
        nt.links.new(em.outputs[0], out.inputs[0])
    else:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs['Fac'].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
        m.blend_method = 'BLEND'
        m.shadow_method = 'NONE'
    return m


class Soup:
    """many small pieces in one mesh, one colour"""

    def __init__(s):
        s.v, s.f = [], []

    def face(s, pts):
        a = len(s.v)
        s.v += [tuple(p) for p in pts]
        s.f.append(tuple(range(a, a + len(pts))))

    def tube(s, p0, p1, r, n=4, r1=None):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        if d.length < 1e-6:
            return
        rot = d.to_track_quat('Z', 'Y').to_matrix()
        a = len(s.v)
        for p, rad in ((p0, r), (p1, r if r1 is None else r1)):
            for k in range(n):
                s.v.append(tuple(p + rot @ Vector((rad * math.cos(2 * math.pi * k / n), rad * math.sin(2 * math.pi * k / n), 0))))
        s.f += [(a + k, a + (k + 1) % n, a + n + (k + 1) % n, a + n + k) for k in range(n)]

    def build(s, name, col):
        return mesh_from(name, s.v, s.f, col) if s.f else None


class Lumps:
    def __init__(s):
        s.bm = bmesh.new()
        s.n = 0

    def add(s, loc, r, sq=(1, 1, 1), seed=0, yaw=0.0, sub=1, jit=0.15):
        r_ = random.Random(seed)
        ca, sa = math.cos(yaw), math.sin(yaw)
        for v in bmesh.ops.create_icosphere(s.bm, subdivisions=sub, radius=r)['verts']:
            x, y, z = (v.co[i] * sq[i] * (1 + r_.uniform(-jit, jit)) for i in range(3))
            v.co = Vector((loc[0] + x * ca - y * sa, loc[1] + x * sa + y * ca, loc[2] + z))
        s.n += 1

    def build(s, name, col):
        return CG['obj_from_bm'](name, s.bm, col) if s.n else s.bm.free()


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
        vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        s.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)

    def obox(s, cx, cy, cz, yaw, hx, hy, hz, col, pitch=0.0):
        """a box centred (cx, cy, cz), half sizes hx (along yaw), hy, hz, turned by yaw, tipped by pitch about its y"""
        R = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'Y')
        vs = [tuple(Vector((cx, cy, cz)) + R @ Vector((a, b, c))) for c in (-hz, hz) for b in (-hy, hy) for a in (-hx, hx)]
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

    def prism_y(s, pts, y0, y1, col):
        n = len(pts)
        vs = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
        fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        s.poly(vs, fs, col)

    def build(s, name, loc=(0, 0, 0)):
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        me.validate()
        for c in s.cols:
            me.materials.append(mat(c))
        for p, mi in zip(me.polygons, s.m):
            p.material_index = mi
            p.use_smooth = False
        ob = bpy.data.objects.new(name, me)
        ob.location = loc
        sc.collection.objects.link(ob)
        return ob


def wind(ob, weight, amp, scale, speed, mid=0.42, axis='X', seed=0, gust=None):
    """sway a mesh: a Displace along the wind by a drifting noise field, weighted per vertex (0 at the root);
    gust (t, width, gain): the field speeds up for a moment (a gust passing through)"""
    if ob is None:
        return
    vg = ob.vertex_groups.new(name=f'sway{seed}')
    mw = ob.matrix_world
    for v in ob.data.vertices:
        w = weight(mw @ v.co)
        if w > 0.001:
            vg.add([v.index], min(1.0, w), 'REPLACE')
    tex = bpy.data.textures.new(ob.name + f'_wind{seed}', 'CLOUDS')
    tex.noise_scale, tex.noise_depth = scale, 1
    fld = empty(ob.name + f'_windfield{seed}', (seed * 37.0, seed * 11.0, 0.0))
    x = seed * 37.0
    for i, f in enumerate(KF):
        t = TQ[f]
        sp = speed
        if gust:
            sp *= 1 + gust[2] * math.exp(-((t - gust[0]) / gust[1]) ** 2)
        if i:
            x -= sp * (TQ[f] - TQ[KF[i - 1]])
        fld.location.x = x
        fld.keyframe_insert('location', index=0, frame=f)
    _const(fld)
    md = ob.modifiers.new(f'wind{seed}', 'DISPLACE')
    md.texture, md.texture_coords, md.texture_coords_object = tex, 'OBJECT', fld
    md.direction, md.vertex_group, md.strength, md.mid_level = axis, f'sway{seed}', amp, mid


# ---- static cards (after ch67.py): one card at its foot, turned to the lens; the hook's flat look (look v2 adds its nodes
# to any material with a 'sprite' image node)
_SETS, _CMAT = {}, {}
CARDS_ALL = []


def sset(name):
    if name not in _SETS:
        d = os.path.join(SPR, 'c_' + name)
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
        _SETS[name] = (d, st, cells)
    return _SETS[name]


def card_mat(name, cell):
    key = (name, cell)
    if key not in _CMAT:
        d, st, cells = sset(name)
        img = bpy.data.images.load(os.path.join(d, cell + '.png'), check_existing=True)
        m = bpy.data.materials.new(f'card_{name}_{cell}')
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        t = nt.nodes.new('ShaderNodeTexImage')
        t.name = 'sprite'
        t.image = img
        t.interpolation = 'Cubic'
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.9
        for k in ('Specular IOR Level', 'Specular'):
            if k in b.inputs:
                b.inputs[k].default_value = 0.0
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(t.outputs['Color'], em.inputs['Color'])
        em.inputs['Strength'].default_value = 0.45
        add = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(b.outputs['BSDF'], add.inputs[0])
        nt.links.new(em.outputs['Emission'], add.inputs[1])
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mix = nt.nodes.new('ShaderNodeMixShader')
        oi = nt.nodes.new('ShaderNodeObjectInfo')
        am = nt.nodes.new('ShaderNodeMath')
        am.operation = 'MULTIPLY'
        nt.links.new(t.outputs['Alpha'], am.inputs[0])
        nt.links.new(oi.outputs['Alpha'], am.inputs[1])
        nt.links.new(am.outputs[0], mix.inputs['Fac'])
        nt.links.new(tr.outputs['BSDF'], mix.inputs[1])
        nt.links.new(add.outputs['Shader'], mix.inputs[2])
        nt.links.new(mix.outputs['Shader'], nt.nodes['Material Output'].inputs['Surface'])
        m.blend_method = 'HASHED'
        m.shadow_method = 'HASHED'
        m.use_backface_culling = False
        _CMAT[key] = (m, img.size[0] / img.size[1])
    return _CMAT[key]


def card_h(name, cell, height):
    d, st, cells = sset(name)
    return height * 0.93 * cells[cell]['h'] / st.get('stand_h', cells[st['stand']]['h'])


def scard(nm, name, cell, flip, foot, campt, height=1.7, size=1.0, breath=None, shadow=True, xoff=0.0):
    """one static card standing at foot (its bottom edge), turned to face campt; xoff shifts it along its own width (m)"""
    m, asp = card_mat(name, cell)
    h = card_h(name, cell, height) * size
    w = h * asp
    me = bpy.data.meshes.new(nm)
    me.from_pydata([(-w / 2 + xoff, 0, 0), (w / 2 + xoff, 0, 0), (w / 2 + xoff, 0, h), (-w / 2 + xoff, 0, h)], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        ul.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    me.materials.append(m)
    ob = bpy.data.objects.new(nm, me)
    sc.collection.objects.link(ob)
    ob.location = Vector(foot)
    to_c = Vector(campt) - Vector(foot)
    ob.rotation_euler = (0, 0, math.atan2(to_c.y, to_c.x) + math.pi / 2)
    ob.scale = (-1 if flip else 1, 1, 1)
    if not shadow:
        ob.visible_shadow = False
    if breath:
        amp, per, ph = breath
        for f in KF:
            ob.scale = (-1 if flip else 1, 1, 1 + amp * math.sin(2 * math.pi * TQ[f] / per + ph))
            ob.keyframe_insert('scale', frame=f)
        _const(ob)
    CARDS_ALL.append(ob)
    return ob


# ---- light, sky, haze (look.py's finish, the sky kept out of the haze)
def finish_light(SD, SE, SCOL, SANG, SKY0, SKY1, HAZE, HAZEC, FILLC, FILL, rules=None, cascade=200.0, samples=24):
    sun = bpy.data.objects['sun']
    sun.rotation_euler = Vector(SD).normalized().to_track_quat('-Z', 'Y').to_euler()
    sun.data.energy, sun.data.color, sun.data.angle = SE, SCOL, math.radians(SANG)
    sun.data.shadow_cascade_max_distance = cascade
    sun.data.shadow_cascade_count = 4
    sun.data.shadow_cascade_exponent = 0.8
    ramp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
    ramp.color_ramp.elements[0].color = lin(SKY0)
    ramp.color_ramp.elements[1].color = lin(SKY1)
    ramp.color_ramp.elements[1].position = 0.6
    LK = {'__name__': 'look'}
    exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
    LK['finish'](sc, rules=rules or {}, haze=HAZE, shadow_fill=FILLC, fill_strength=FILL)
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
    ee.use_gtao = True
    ee.gtao_distance = 0.6
    ee.shadow_cascade_size = '4096'
    ee.shadow_cube_size = '1024'
    ee.taa_render_samples = int(os.environ.get('SAMPLES', str(samples)))
    return sun


# ---- the camera: a rig (location) and an aim empty, keyed every frame from a function of the frame; focus per frame
def cam_rig(path, lens, fstop, focus, clip=(0.05, 20000.0)):
    """path(f) -> (position, aim point); lens(f) -> mm; focus(f, position) -> focus distance (m)"""
    cam, aim = sc.camera, bpy.data.objects['target']
    for ob in (cam, aim):
        ob.animation_data_clear()
    cam.constraints.clear()
    rig = empty('cam_rig', (0, 0, 0))
    cam.parent = rig
    cam.location, cam.rotation_euler = (0, 0, 0), (0, 0, 0)
    tt = rig.constraints.new('TRACK_TO')
    tt.target, tt.track_axis, tt.up_axis = aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
    cam.data.clip_start, cam.data.clip_end = clip
    cam.data.sensor_fit, cam.data.sensor_width = 'HORIZONTAL', 36.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = None
    cam.data.dof.aperture_fstop = fstop
    frames = range(NK) if MODE == 'move' else sorted({0, FRAME} | {int(v) for v in os.environ.get('FRAMES', '').split(',') if v})
    for f in frames:
        p, a = path(f)
        rig.location, aim.location, cam.data.lens = p, a, lens(f)
        cam.data.dof.focus_distance = focus(f, Vector(p))
        rig.keyframe_insert('location', frame=f)
        aim.keyframe_insert('location', frame=f)
        cam.data.keyframe_insert('lens', frame=f)
        cam.data.dof.keyframe_insert('focus_distance', frame=f)
    for idb in (rig, aim, cam.data):
        for fc in idb.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
    sc.render.use_motion_blur = not os.environ.get('NOMB')
    sc.eevee.motion_blur_shutter = 0.5
    sc.eevee.motion_blur_position = 'CENTER'
    return cam, rig, aim


# ---- render: stills (<OUT>/ch8_<cam>_f<frame>.png) or the move (<OUT>/<cam>/0000.png ..., resumable)
def render(tag):
    CX_ = {'__name__': 'card_extras'}
    exec(compile(open(os.path.join(EP2, 'card_extras.py'), encoding='utf-8').read(), os.path.join(EP2, 'card_extras.py'), 'exec'), CX_)
    if os.environ.get('CARDS'):
        CX_['install']()
    CP['install']()
    W_, H_ = (int(v) for v in os.environ.get('PX', '1920x1080').split('x'))
    sc.render.resolution_x, sc.render.resolution_y = W_, H_
    sc.render.resolution_percentage = SCALE
    os.makedirs(OUT, exist_ok=True)
    if MODE == 'still':
        fr = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else [FRAME]
        jobs = [(f, os.path.join(OUT, f'ch8_{CAMN}{tag}_f{f:03d}.png')) for f in fr]
    else:
        d_ = os.path.join(OUT, CAMN)
        os.makedirs(d_, exist_ok=True)
        FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(0, N, int(os.environ.get('STEP', '1')))
        jobs = [(f, os.path.join(d_, f'{f:04d}.png')) for f in FR]
    print('CH8 built:', CAMN, MODE, 'frames', N, 'objects', len(bpy.data.objects),
          'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render), flush=True)
    for f, path in jobs:
        if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
            continue
        sc.frame_set(f)
        sc.render.filepath = path
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print('FRAME', f, round(time.time() - t, 2), flush=True)
