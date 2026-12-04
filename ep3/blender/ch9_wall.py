# Ep 3 ch 9 "The Siege" (scenes/ch9_BUILDSPEC.md, ch9_SHOTS.md): the Tartar Wall at Peking, 1900. One set in three
# lights: the Marines' barricade on the wall at dusk (W1, W2), the relief column under Bastion A in gold (W3), and the
# landing through the paper door in the last gold (W4).
#
#   LOOK_V2=all CARDS=1 CAM=w1 blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
#       --python ep3/blender/ch9_wall.py -- <out_dir> [scale%] [mode]
#   mode (or $MODE): still (default)  one frame of $CAM -> <out_dir>/ch9_<cam>_f<frame>.png ($FRAME, or FRAME=last)
#                    move             the whole clip -> <out_dir>/<cam>/0000.png ... (resumable; FORCE=1 redoes)
#   CAM   w1  CH9-1 the wall at dusk: 24 mm crab north 2 m behind the barricade, the Qianmen on the glow
#         w2  CH9-2 over the inner parapet into the legations: rise over the kneeling Marine, rack to the roofs
#         w3  CH9-3 the relief column on the road under Bastion A: 50 mm pan right 14 deg, gold
#         w4  CH9-4 the paper-door landing: 35 mm dolly down the axis, level, lens shift; the relief walks in
#   environment: FRAME, FRAMES=a,b,c, STEP=n, FORCE=1, PX=1920x1080, SAMPLES, NOMB=1, FSTOP, DOOR=1 (draw the door
#                rectangle and bands on W4 stills), LOCKED=1 (W4/W1: camera locked off at frame 0, the foot-slide test)
#
# Coordinates (spec 2.1): origin = the paving centre at the barricade's rear (east) face, z 0 = the paving. +x = WEST
# (toward the Qianmen), +y = SOUTH (the crenellated outer side). Streets both sides at z -13.
# Timing: ep3/blender/ch9_edit.py (word times). Log: ep3/blender/NOTES_ch9.md.
import bpy, bmesh, math, os, sys, random, time, zlib, json
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep3_preview', 'ch9'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE') or (argv[2] if len(argv) > 2 else 'still')
CAMN = os.environ.get('CAM', 'w4')
EP1 = os.path.join(ROOT, 'ep1', 'blender')
EP2 = os.path.join(ROOT, 'ep2', 'blender')
KIT = os.path.join(ROOT, 'tests', 'blender_church')
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
os.environ.setdefault('LOOK_V2_MOOD', 'day')

# ---- the kit (as ch45.py / ch67.py): helpers, light, sky and compositor from the church scene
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
ED = {'__name__': 'ch9_edit'}
exec(compile(open(os.path.join(HERE, 'ch9_edit.py'), encoding='utf-8').read(), os.path.join(HERE, 'ch9_edit.py'), 'exec'), ED)
BT = ED['BEATS'][CAMN]

sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target'}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
CG['MOVERS'].clear()
FPS = 24
sc.render.fps = FPS
N = ED['SHOTS'][CAMN]
FRAME = os.environ.get('FRAME', '0')
FRAME = N - 1 if FRAME == 'last' else int(FRAME)
sc.frame_start, sc.frame_end = 0, N - 1
NK = max(N, FRAME + 1)
TQ = [math.floor(f / FPS * 12) / 12 for f in range(NK)]
KF = list(range(0, NK, 2))
LOOKN = {'w1': 'dusk', 'w2': 'dusk', 'w3': 'gold', 'w4': 'last'}[CAMN]
T0 = time.time()


def smoother(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def _const(ob):
    for idb in (ob, getattr(ob, 'data', None)):
        ad = getattr(idb, 'animation_data', None)
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'


def fkeys(idb, path, index, vals, frames=None, interp='CONSTANT', squeeze=True):
    """fast keys: one value per frame (frames default 0..len-1); CONSTANT keys only where the value changes"""
    frames = list(range(len(vals))) if frames is None else frames
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(idb.name + '_act')
    fc = ad.action.fcurves.find(path, index=index) or ad.action.fcurves.new(path, index=index)
    pts, last = [], None
    for f, v in zip(frames, vals):
        v = float(v)
        if not squeeze or interp != 'CONSTANT' or last is None or abs(v - last) > 1e-7:
            pts.append((f, v))
            last = v
    fc.keyframe_points.add(len(pts))
    fc.keyframe_points.foreach_set('co', [c for p in pts for c in p])
    for kp in fc.keyframe_points:
        kp.interpolation = interp
    fc.update()


def emat(name, col, s=1.0, alpha=None):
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


def grad_mat(name, col, s, alpha, power=1.6, radial=True):
    """an emissive soft glow (radial) or a sheet bright at v = 1 fading to v = 0 (radial=False)"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['UV'], sep.inputs[0])
    if radial:
        gx = nt.nodes.new('ShaderNodeMath'); gx.operation = 'SUBTRACT'; gx.inputs[1].default_value = 0.5
        gy = nt.nodes.new('ShaderNodeMath'); gy.operation = 'SUBTRACT'; gy.inputs[1].default_value = 0.5
        nt.links.new(sep.outputs[0], gx.inputs[0]); nt.links.new(sep.outputs[1], gy.inputs[0])
        cmb = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(gx.outputs[0], cmb.inputs[0]); nt.links.new(gy.outputs[0], cmb.inputs[1])
        ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
        nt.links.new(cmb.outputs[0], ln.inputs[0])
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'MULTIPLY_ADD'; inv.inputs[1].default_value = -2.0; inv.inputs[2].default_value = 1.0
        nt.links.new(ln.outputs['Value'], inv.inputs[0])
        src = inv
    else:
        sx = nt.nodes.new('ShaderNodeMath'); sx.operation = 'PINGPONG'; sx.inputs[1].default_value = 0.5
        nt.links.new(sep.outputs[0], sx.inputs[0])
        sx2 = nt.nodes.new('ShaderNodeMath'); sx2.operation = 'MULTIPLY'; sx2.inputs[1].default_value = 2.0
        nt.links.new(sx.outputs[0], sx2.inputs[0])
        sx3 = nt.nodes.new('ShaderNodeMath'); sx3.operation = 'POWER'; sx3.inputs[1].default_value = 0.35
        nt.links.new(sx2.outputs[0], sx3.inputs[0])
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        nt.links.new(sx3.outputs[0], mu.inputs[0]); nt.links.new(sep.outputs[1], mu.inputs[1])
        src = mu
    cl = nt.nodes.new('ShaderNodeMath'); cl.operation = 'MAXIMUM'; cl.inputs[1].default_value = 0.0
    nt.links.new(src.outputs[0], cl.inputs[0])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power
    nt.links.new(cl.outputs[0], pw.inputs[0])
    al = nt.nodes.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; al.inputs[1].default_value = alpha
    nt.links.new(pw.outputs[0], al.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = lin(col)
    em.inputs['Strength'].default_value = s
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(al.outputs[0], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    m.blend_method = 'BLEND'
    m.shadow_method = 'NONE'
    m.use_backface_culling = False
    return m


def quad(name, c, right, up, w, h, m):
    c, right, up = Vector(c), Vector(right).normalized(), Vector(up).normalized()
    vs = [c - right * w / 2 - up * h / 2, c + right * w / 2 - up * h / 2, c + right * w / 2 + up * h / 2, c - right * w / 2 + up * h / 2]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        ul.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


def _nn(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for a, v in kw.items():
        setattr(n, a, v)
    return n


def _math(nt, op, a, b=None, c=None):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if hasattr(v, 'is_output'):
            nt.links.new(v, n.inputs[i])
        else:
            n.inputs[i].default_value = v
    return n.outputs[0]


def _mr(nt, v, a, b, c, d, smooth=True):
    n = nt.nodes.new('ShaderNodeMapRange')
    n.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'
    nt.links.new(v, n.inputs['Value'])
    n.inputs['From Min'].default_value, n.inputs['From Max'].default_value = a, b
    n.inputs['To Min'].default_value, n.inputs['To Max'].default_value = c, d
    return n.outputs['Result']


def _mixc(nt, fac, a, b, blend='MIX'):
    n = nt.nodes.new('ShaderNodeMix')
    n.data_type = 'RGBA'
    n.blend_type = blend
    for sock, v in ((n.inputs['Factor'], fac), (n.inputs[6], a), (n.inputs[7], b)):
        if hasattr(v, 'is_output'):
            nt.links.new(v, sock)
        else:
            sock.default_value = v
    return n.outputs[2]


def brick_mat(name, base, mortar, bw=0.48, bh=0.12, var=0.07, worn=0.25, mode='wall', damp=False, streaks=False,
              lane=False, dust=None, lost=None, bump=0.3, rough=0.95):
    """coursed grey brick (series look, flat-lit): a Brick texture projected by the face normal (wall: x or y along the
    face, z up; floor: y across the walkway, x along it), per-brick tone, soft wear; extras: a damp base band, rain
    streaks, a paler wheel lane, dust drifted at the parapet feet, patches of lost facing showing rubble core. The Base
    Color is linked, so look.finish leaves it alone."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.0
    geo = _nn(nt, 'ShaderNodeNewGeometry')
    sp = _nn(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sp.inputs[0])
    cv = _nn(nt, 'ShaderNodeCombineXYZ')
    if mode == 'wall':
        sn = _nn(nt, 'ShaderNodeSeparateXYZ')
        nt.links.new(geo.outputs['Normal'], sn.inputs[0])
        ax = _math(nt, 'ABSOLUTE', sn.outputs[0])
        ay = _math(nt, 'ABSOLUTE', sn.outputs[1])
        gt_ = _math(nt, 'GREATER_THAN', ax, ay)
        u = _nn(nt, 'ShaderNodeMix'); u.data_type = 'FLOAT'
        nt.links.new(gt_, u.inputs['Factor'])
        nt.links.new(sp.outputs[0], u.inputs[2]); nt.links.new(sp.outputs[1], u.inputs[3])
        nt.links.new(u.outputs[0], cv.inputs[0]); nt.links.new(sp.outputs[2], cv.inputs[1])
    else:
        nt.links.new(sp.outputs[1], cv.inputs[0]); nt.links.new(sp.outputs[0], cv.inputs[1])
    br = _nn(nt, 'ShaderNodeTexBrick')
    br.offset, br.squash, br.squash_frequency = 0.5, 1.0, 2
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = bw
    br.inputs['Row Height'].default_value = bh
    br.inputs['Mortar Size'].default_value = 0.012 if mode == 'wall' else 0.016
    br.inputs['Mortar Smooth'].default_value = 0.2
    br.inputs['Bias'].default_value = 0.0
    c0 = Vector(lin(base)[:3])
    br.inputs['Color1'].default_value = tuple(c0 * (1 - var)) + (1,)
    br.inputs['Color2'].default_value = tuple(c0 * (1 + var)) + (1,)
    br.inputs['Mortar'].default_value = lin(mortar)
    nt.links.new(cv.outputs[0], br.inputs['Vector'])
    nz = _nn(nt, 'ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.45
    nz.inputs['Detail'].default_value = 4.0
    nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
    gm = _mr(nt, nz.outputs['Fac'], 0.3, 0.7, 1.0 - worn, 1.0 + worn * 0.4)
    col = _mixc(nt, 1.0, br.outputs['Color'], (1, 1, 1, 1), 'MULTIPLY')
    gmv = _nn(nt, 'ShaderNodeCombineXYZ')
    for i in range(3):
        nt.links.new(gm, gmv.inputs[i])
    col = _mixc(nt, 1.0, col, gmv.outputs[0], 'MULTIPLY')
    if damp:                                                            # a darker damp band on the bottom 2 m
        df = _mr(nt, sp.outputs[2], -10.6, -12.6, 0.0, 0.55)
        col = _mixc(nt, df, col, lin('#4a4e44'), 'MULTIPLY')
    if streaks:                                                         # rain streaks under the crenels
        sv = _nn(nt, 'ShaderNodeCombineXYZ')
        sx = _math(nt, 'MULTIPLY', sp.outputs[0], 2.6)
        sy = _math(nt, 'MULTIPLY', sp.outputs[1], 2.6)
        sz = _math(nt, 'MULTIPLY', sp.outputs[2], 0.12)
        nt.links.new(_math(nt, 'ADD', sx, sy), sv.inputs[0]); nt.links.new(sz, sv.inputs[1])
        sn2 = _nn(nt, 'ShaderNodeTexNoise')
        sn2.inputs['Scale'].default_value = 1.0
        sn2.inputs['Detail'].default_value = 2.0
        nt.links.new(sv.outputs[0], sn2.inputs['Vector'])
        topw = _mr(nt, sp.outputs[2], -9.0, -1.0, 0.0, 1.0)
        sf = _math(nt, 'MULTIPLY', _mr(nt, sn2.outputs['Fac'], 0.52, 0.68, 0.0, 0.45), topw)
        col = _mixc(nt, sf, col, lin('#55575a'), 'MULTIPLY')
    if lost:                                                            # patches of lost facing (rubble core)
        vo = _nn(nt, 'ShaderNodeTexVoronoi')
        vo.inputs['Scale'].default_value = 0.09
        nt.links.new(geo.outputs['Position'], vo.inputs['Vector'])
        lf = _mr(nt, vo.outputs['Distance'], 0.12, 0.08, 0.0, 1.0)
        rub = _nn(nt, 'ShaderNodeTexNoise')
        rub.inputs['Scale'].default_value = 6.0
        nt.links.new(geo.outputs['Position'], rub.inputs['Vector'])
        rc = _mixc(nt, rub.outputs['Fac'], lin(lost[0]), lin(lost[1]))
        col = _mixc(nt, lf, col, rc)
    if lane:                                                            # the paler wheel-worn centre lane
        ay_ = _math(nt, 'ABSOLUTE', sp.outputs[1])
        lf = _mr(nt, ay_, 0.6, 2.4, 0.13, 0.0)
        col = _mixc(nt, lf, col, lin('#d8d2c2'))
    if dust:                                                            # dust drifted against both parapet feet
        ay_ = _math(nt, 'ABSOLUTE', sp.outputs[1])
        nz3 = _nn(nt, 'ShaderNodeTexNoise')
        nz3.inputs['Scale'].default_value = 1.3
        nt.links.new(geo.outputs['Position'], nz3.inputs['Vector'])
        df = _math(nt, 'MULTIPLY', _mr(nt, ay_, 4.9, 5.95, 0.0, 0.85), _mr(nt, nz3.outputs['Fac'], 0.35, 0.65, 0.4, 1.0))
        col = _mixc(nt, df, col, lin(dust))
    nt.links.new(col, b.inputs['Base Color'])
    if bump:
        bp = _nn(nt, 'ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.invert = True
        nt.links.new(br.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def pattern_mat(name, a, b_, kind, scale=6.0):
    """a faded two-tone cloth for the coloured bags: stripe, diamond or a simple flower block, in world space"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 1.0
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.0
    geo = _nn(nt, 'ShaderNodeNewGeometry')
    if kind == 'stripe':
        t = _nn(nt, 'ShaderNodeTexWave')
        t.wave_type, t.bands_direction, t.wave_profile = 'BANDS', 'Z', 'SIN'
        t.inputs['Scale'].default_value = scale
        t.inputs['Distortion'].default_value = 0.0
        nt.links.new(geo.outputs['Position'], t.inputs['Vector'])
        f = _mr(nt, t.outputs['Fac'], 0.45, 0.55, 0.0, 1.0)
    elif kind == 'diamond':
        t = _nn(nt, 'ShaderNodeTexChecker')
        t.inputs['Scale'].default_value = scale
        mp = _nn(nt, 'ShaderNodeMapping')
        mp.inputs['Rotation'].default_value = (0.785, 0.0, 0.785)
        nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
        nt.links.new(mp.outputs[0], t.inputs['Vector'])
        f = t.outputs['Fac']
    else:
        t = _nn(nt, 'ShaderNodeTexVoronoi')
        t.inputs['Scale'].default_value = scale
        nt.links.new(geo.outputs['Position'], t.inputs['Vector'])
        f = _mr(nt, t.outputs['Distance'], 0.22, 0.32, 1.0, 0.0)
    c = _mixc(nt, f, lin(a), lin(b_))
    nt.links.new(c, b.inputs['Base Color'])
    return m


ALL = []
NAMED = {}


class MB:
    """one mesh from many coloured boxes and polygons (several materials) - as ch45.py"""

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
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        z0, z1 = min(z0, z1), max(z0, z1)
        vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        s.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)

    def obox(s, c, half, yaw, col, rx=0.0, ry=0.0):
        R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(ry), 3, 'Y') @ Matrix.Rotation(math.radians(rx), 3, 'X')
        vs = [Vector(c) + R_ @ Vector((x * half[0], y * half[1], z * half[2])) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
        s.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)

    def frustum(s, c, w0, d0, z0, w1, d1, z1, col, top=True, bottom=False):
        """a box tapering from w0 x d0 at z0 to w1 x d1 at z1 (battered walls, plinths)"""
        cx, cy = c
        lo = [(cx - w0 / 2, cy - d0 / 2, z0), (cx + w0 / 2, cy - d0 / 2, z0), (cx + w0 / 2, cy + d0 / 2, z0), (cx - w0 / 2, cy + d0 / 2, z0)]
        hi = [(cx - w1 / 2, cy - d1 / 2, z1), (cx + w1 / 2, cy - d1 / 2, z1), (cx + w1 / 2, cy + d1 / 2, z1), (cx - w1 / 2, cy + d1 / 2, z1)]
        fs = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        if top:
            fs.append((4, 5, 6, 7))
        if bottom:
            fs.append((3, 2, 1, 0))
        s.poly(lo + hi, fs, col)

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

    def gable(s, x0, y0, x1, y1, z0, h, col, over=0.3, gcol=None, along='x', sag=0.0):
        """a gabled roof: ridge along x (or y); sag > 0 curves each slope (the Chinese concave roof)"""
        if along == 'x':
            X0, X1, Y0, Y1 = x0 - over, x1 + over, y0 - over, y1 + over
            yc = (Y0 + Y1) / 2
            for sgn, ye in ((-1, Y0), (1, Y1)):
                pts = []
                for k in range(3):
                    u = k / 2
                    yy = yc + (ye - yc) * u
                    zz = z0 + h * (1 - u) - sag * math.sin(math.pi * u)
                    pts.append((yy, zz))
                for k in range(2):
                    (ya, za), (yb, zb) = pts[k], pts[k + 1]
                    fs = [(0, 1, 2, 3)] if sgn > 0 else [(3, 2, 1, 0)]
                    s.poly([(X0, ya, za), (X1, ya, za), (X1, yb, zb), (X0, yb, zb)], fs, col)
            if gcol:
                for xx in (x0, x1):
                    s.poly([(xx, y0, z0), (xx, y1, z0), (xx, (y0 + y1) / 2, z0 + h - over * 0.5)], [(0, 1, 2)], gcol)
        else:
            X0, X1, Y0, Y1 = x0 - over, x1 + over, y0 - over, y1 + over
            xc = (X0 + X1) / 2
            for sgn, xe in ((-1, X0), (1, X1)):
                pts = []
                for k in range(3):
                    u = k / 2
                    xx = xc + (xe - xc) * u
                    zz = z0 + h * (1 - u) - sag * math.sin(math.pi * u)
                    pts.append((xx, zz))
                for k in range(2):
                    (xa, za), (xb, zb) = pts[k], pts[k + 1]
                    fs = [(3, 2, 1, 0)] if sgn > 0 else [(0, 1, 2, 3)]
                    s.poly([(xa, Y0, za), (xa, Y1, za), (xb, Y1, zb), (xb, Y0, zb)], fs, col)
            if gcol:
                for yy in (y0, y1):
                    s.poly([(x0, yy, z0), (x1, yy, z0), ((x0 + x1) / 2, yy, z0 + h - over * 0.5)], [(0, 1, 2)], gcol)

    def build(s, name, normals=True, parent=None):
        if not s.f:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        me.validate()
        for c in s.cols:
            me.materials.append(NAMED[c] if isinstance(c, str) and c in NAMED else (mat(c) if isinstance(c, str) else c))
        me.polygons.foreach_set('material_index', s.m)
        me.polygons.foreach_set('use_smooth', [False] * len(s.m))
        if normals:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        if parent:
            ob.parent = parent
        ALL.append(ob)
        return ob


class Lumps:
    def __init__(s):
        s.bm = bmesh.new()
        s.n = 0

    def add(s, loc, r, sq=(1, 1, 1), seed=0, sub=1, jit=0.15, yaw=0.0, flat=None):
        r_ = random.Random(seed)
        cy_, sy_ = math.cos(yaw), math.sin(yaw)
        for v in bmesh.ops.create_icosphere(s.bm, subdivisions=sub, radius=r)['verts']:
            x, y, z = v.co.x * sq[0] * (1 + r_.uniform(-jit, jit)), v.co.y * sq[1] * (1 + r_.uniform(-jit, jit)), v.co.z * sq[2] * (1 + r_.uniform(-jit, jit))
            if flat is not None and z < -flat:
                z = -flat - (z + flat) * 0.15
            v.co = Vector((loc[0] + x * cy_ - y * sy_, loc[1] + x * sy_ + y * cy_, loc[2] + z))
        s.n += 1

    def build(s, name, col):
        if not s.n:
            s.bm.free()
            return None
        me = bpy.data.meshes.new(name)
        s.bm.to_mesh(me)
        s.bm.free()
        for p in me.polygons:
            p.use_smooth = False
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        ob.data.materials.append(mat(col) if isinstance(col, str) else col)
        ALL.append(ob)
        return ob


# ---- life and fx kits
L = {'__name__': 'life'}
exec(compile(open(os.path.join(EP2, 'life.py'), encoding='utf-8').read(), os.path.join(EP2, 'life.py'), 'exec'), L)
L['setup'](sc, FPS, NK, empty=empty, ico=ico, cyl=cyl, mesh_from=mesh_from)
FXG = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FXG)


def smoke_mat(name='smoke', light='#d9d2c6', shadow='#8f8a84', alpha=0.4):
    return FXG['soft_mat'](name, light, shadow, alpha=alpha, shadows=False)


def specks(name, box_, n, m, size=0.012, drift=(0.05, 0.02, -0.02), seed=9):
    r_ = random.Random(seed)
    obs = []
    for k in range(n):
        s_ = size * r_.uniform(0.5, 1.6)
        ob = mesh_from(f'{name}{k}', [(0, 0, 0), (s_, 0, s_ * 0.4), (s_ * 0.3, 0, s_)], [(0, 1, 2)], '#2a2826')
        ob.data.materials.clear()
        ob.data.materials.append(m)
        b = Vector((r_.uniform(*box_[0]), r_.uniform(*box_[1]), r_.uniform(*box_[2])))
        ph = r_.uniform(0, 6.28)
        for f in KF:
            t = TQ[f]
            ob.location = b + Vector(drift) * t + Vector((0.05 * math.sin(t * 0.9 + ph), 0.04 * math.cos(t * 0.7 + ph), 0.04 * math.sin(t * 0.5 + ph)))
            ob.rotation_euler = (t * 0.8 + ph, ph, t * 0.6)
            ob.keyframe_insert('location', frame=f)
            ob.keyframe_insert('rotation_euler', frame=f)
        _const(ob)
        obs.append(ob)
    return obs


# =====================================================================================================================
# the cameras first (the cards face them, the detail is placed near them). Each shot: per-frame position, aim, lens,
# focus distance; f-stop and lens shift. Every frame keyed (smooth by construction).
CAM = {}
FSTOP = {'w1': 2.8, 'w2': 2.8, 'w3': 4.0, 'w4': 11.0}[CAMN]
SHIFT_Y = 0.0
LOCKED = bool(os.environ.get('LOCKED'))


def _dirv(yaw_deg_from_axis, axis, tilt):
    """a unit view direction: `axis` (2D), turned yaw degrees (+ = toward +x of the axis' left?) and tilted"""
    a = math.radians(yaw_deg_from_axis)
    d = Vector((axis[0] * math.cos(a) - axis[1] * math.sin(a), axis[0] * math.sin(a) + axis[1] * math.cos(a)))
    t = math.radians(tilt)
    return Vector((d.x * math.cos(t), d.y * math.cos(t), math.sin(t)))


if CAMN == 'w1':
    # CH9-1 (round 2): 35 mm from x -11, z 1.9 (the barricade group ~25 % of frame height; round 1's 24 mm at 16 m made
    # them 8 %), crab north y +4.0 -> +2.0 in one eased curve wider than the clip (never zero speed inside the cut); aim
    # fixed on the barricade centre; lens shift lifts the frame so the near paving is a strip, not a block
    for f in range(NK):
        u = (f + 60) / (N + 120)
        s0, s1 = smoother(60 / (N + 120)), smoother((N - 1 + 60) / (N + 120))
        y = 4.0 - 2.0 * (smoother(u) - s0) / (s1 - s0)
        CAM[f] = (Vector((-11.0, y, 1.9)), Vector((0.0, 0.0, 0.9)), 35.0, None)
    FOCUS_PT = Vector((0.0, 0.0, 0.9))
    SHIFT_Y = 0.07
elif CAMN == 'w2':
    # CH9-2 (round 2): 35 mm, looking north. From z 1.75 behind the kneeling Marine (lower-left, ~55 % of the frame),
    # rising over him to (-7, -3.9, 2.9) and landing on a composed frame: the legation porch and the bare flagpole in the
    # lower third, the roof field leading to the Imperial City wall, a strip of dusk sky on top. One smooth ease over
    # f0-f112, then a creep.
    p0, p1 = Vector((-7.0, -1.4, 1.75)), Vector((-7.0, -3.9, 2.9))
    for f in range(NK):
        u = smoother(f / 112.0) * 0.95 + 0.05 * min(1.0, f / 112.0)
        if f > 112:
            u = 1.0 + 0.0005 * (f - 112)
        p = p0 + (p1 - p0) * u
        tilt = -9.0 + (-11.0 + 9.0) * min(u, 1.0) - 0.3 * max(0.0, u - 1.0) * 10
        yaw = 3.0 * min(u, 1.0)
        d = _dirv(0.0, (math.sin(math.radians(yaw)), -math.cos(math.radians(yaw))), tilt)
        CAM[f] = (p, p + d * 40.0, 35.0, None)
elif CAMN == 'w3':
    # CH9-3: 50 mm at (-52, +4, 2.6), tilt -12; pan right 14 deg (6 deg east of south -> 8 deg west of south) with a
    # 0.8 m push south, one eased move f10-f170 (the ends keep a creep)
    for f in range(NK):
        u = smoother((f - 10) / 160.0) * 0.94 + 0.06 * min(1.0, max(0.0, (f - 10) / 160.0))
        u = u + 0.0004 * (min(f, 10) - 10) + 0.0004 * max(0, f - 170)
        p = Vector((-52.0, 4.4 + 0.8 * u, 3.6))
        yaw = -6.0 + 14.0 * u                                          # degrees west of south (+ = toward +x)
        d = Vector((math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0.0))
        t = math.radians(-14.0)
        d = Vector((d.x * math.cos(t), d.y * math.cos(t), math.sin(t)))
        CAM[f] = (p, p + d * 46.0, 50.0, None)
else:
    # CH9-4: 35 mm, level, looking exactly +x at y -1.09, z 1.44, horizon at frame y 0.44 by lens shift. x(f0) -40.4,
    # 0.10 m/f to f48, then a smooth slow-down to 0.005 m/f at f192 (zero acceleration at both joins), then the creep.
    SHIFT_Y = -0.03375
    xs = [-40.4]
    for f in range(1, NK):
        if f <= 48:
            v = 0.1
        elif f <= 192:
            v = 0.005 + 0.095 * (1.0 - ease((f - 48) / 144.0))
        else:
            v = 0.005
        xs.append(xs[-1] + v)
    for f in range(NK):
        x = xs[0] if LOCKED else xs[f]
        CAM[f] = (Vector((x, -1.09, 1.44)), Vector((x + 100.0, -1.09, 1.44)), 35.0, 25.0)
if LOCKED and CAMN != 'w4':
    for f in range(NK):
        CAM[f] = CAM[0]
CAMPOS = [CAM[f][0] for f in range(NK)]


def cam_basis(f):
    p, a = CAM[min(f, NK - 1)][0], CAM[min(f, NK - 1)][1]
    fwd = (a - p).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(fwd)
    return p, fwd, right, up


def project(pt, f):
    """frame coordinates (x from the left, y from the TOP, 0..1) of a world point at frame f (16:9, sensor 36 mm)"""
    p, fwd, right, up = cam_basis(f)
    v = Vector(pt) - p
    z = v.dot(fwd)
    lens = CAM[f][2]
    x = 0.5 + (v.dot(right) / z) * lens / 36.0
    yb = 0.5 + (v.dot(up) / z) * lens / 36.0 * (16 / 9) - SHIFT_Y * 16 / 9
    return x, 1.0 - yb


CAMPTS = [CAMPOS[0], CAMPOS[NK // 2], CAMPOS[-1]]


def in_band(x, y, z=0.0):
    """W4 only: True if a point sits in the door-edge bands (x 0.28-0.34 / 0.66-0.72) at T0 (spec 3, CH9-4 rule 5)"""
    if CAMN != 'w4' or x < CAM[24][0].x + 0.5:
        return False
    u = project((x, y, z), 24)[0]
    return 0.275 < u < 0.345 or 0.655 < u < 0.725


def near_cam(x, y, r):
    return any((Vector((x, y)) - c.to_2d()).length < r for c in CAMPTS)


print('CH9 cameras', CAMN, [tuple(round(v, 2) for v in CAMPOS[f]) for f in (0, NK - 1)], flush=True)

# =====================================================================================================================
# the set: palette and materials
rr = random.Random(1900)
BRICK = '#8d8f92'           # the wall's large grey brick
BRICK_D = '#7a7c80'
MORTAR = '#a9a69c'
CAPC = '#a8a7a0'            # parapet caps, paler
CAP_OCHRE = '#a89a74'       # lichen-ochre staining
PAVE = '#9c978e'
EARTH = '#8a7356'           # rammed earth where the paving is broken
DUSTC = '#a99880'
SACK = ('#b49c74', '#a68e68', '#c2a982')
GRASS = ('#6f7d45', '#7c8a4c', '#5f6e3c', '#8a8e52')
ROOF = '#5e6467'            # grey tile
ROOF_D = '#4f5558'
RIDGE = '#4a4f52'
WALL_H = '#8f8f8c'          # courtyard house walls (grey brick)
RED = '#8e3a2e'
GREEN = '#4f7a5c'
GROUND = '#8f7e64'
DIRT = '#9a8566'
LEAF = ('#5f6f3e', '#6c7b45', '#55653a', '#7a8550')
TRUNKC = '#5e5246'

M_WALL = brick_mat('wall_brick', BRICK, MORTAR, bw=0.48, bh=0.12, var=0.07, worn=0.22, damp=True, streaks=True,
                   lost=('#8a8170', '#6f675a'))
M_PARA = brick_mat('parapet_brick', BRICK, MORTAR, bw=0.48, bh=0.12, var=0.08, worn=0.25, streaks=True)
M_PAVE = brick_mat('paving', PAVE, '#6c675f', bw=0.48, bh=0.24, var=0.14, worn=0.4, mode='floor', lane=True,
                   dust=DUSTC, bump=0.25)
M_RAMP = brick_mat('ramp_brick', '#8a8985', '#77736b', bw=0.24, bh=0.07, var=0.08, worn=0.2, mode='floor', bump=0.2)
M_BRICK_FAR = brick_mat('wall_far', BRICK_D, MORTAR, bw=0.48, bh=0.12, var=0.05, worn=0.18, damp=True, bump=0.0)
M_HOUSE = brick_mat('house_brick', WALL_H, '#a19e96', bw=0.3, bh=0.08, var=0.06, worn=0.2, bump=0.15)
M_LEGBRICK = brick_mat('legation_brick', '#9b6a52', '#b3a08c', bw=0.24, bh=0.07, var=0.07, worn=0.15, bump=0.15)

NAMED.update({'wall': M_WALL, 'para': M_PARA, 'pave': M_PAVE, 'ramp': M_RAMP, 'far': M_BRICK_FAR, 'house': M_HOUSE,
              'legb': M_LEGBRICK})

# =====================================================================================================================
# the wall body (true scale): top z 0, street z -13, faces battered 1:8. Modelled x -130..+345 (the Qianmen terrace),
# then a plain strip on to +700. Bastion A x -75..-55 to y +18.6, bastion B x +90..+110 to y +18.
X0W, X1W = -130.0, 345.0
YS, YN = 6.6, -6.45                     # outer faces at the top (parapet outer faces)
BAT = 13.0 / 8.0
BAST = [(-75.0, -55.0, 18.6), (90.0, 110.0, 18.0)]
W = MB()
# south face, with gaps where the bastions stand out from it
xs_ = [X0W] + [v for b in BAST for v in (b[0], b[1])] + [700.0]
for i in range(0, len(xs_), 2):
    a, b = xs_[i], xs_[i + 1]
    W.poly([(a, YS, 0.0), (b, YS, 0.0), (b, YS + BAT, -13.0), (a, YS + BAT, -13.0)], [(3, 2, 1, 0)], 'wall')
W.poly([(X0W, YN, 0.0), (700.0, YN, 0.0), (700.0, YN - BAT, -13.0), (X0W, YN - BAT, -13.0)], [(0, 1, 2, 3)], 'wall')
W.poly([(X0W, YN - BAT, -13.0), (X0W, YS + BAT, -13.0), (X0W, YS, 0.0), (X0W, YN, 0.0)], [(0, 1, 2, 3)], 'wall')
for (bx0, bx1, by) in BAST:
    W.poly([(bx0, YS, 0.0), (bx0, by, 0.0), (bx0 - BAT, by + BAT, -13.0), (bx0 - BAT, YS + BAT, -13.0)], [(0, 1, 2, 3)], 'wall')
    W.poly([(bx1, YS, 0.0), (bx1, by, 0.0), (bx1 + BAT, by + BAT, -13.0), (bx1 + BAT, YS + BAT, -13.0)], [(3, 2, 1, 0)], 'wall')
    W.poly([(bx0, by, 0.0), (bx1, by, 0.0), (bx1 + BAT, by + BAT, -13.0), (bx0 - BAT, by + BAT, -13.0)], [(3, 2, 1, 0)], 'wall')
ob = W.build('wall_body', normals=False)
ob.data.materials[0] = M_WALL
# a few saplings and grass rooted in the face, and the paving (one slab under the walkway, with the bastion tops)
PV = MB()
PV.box(X0W, YN, -0.6, 345.0, YS, -0.02, 'pave')
for (bx0, bx1, by) in BAST:
    PV.box(bx0, YS - 0.1, -0.6, bx1, by, -0.02, 'pave')
PV.box(345.0, YN, -0.6, 700.0, YS, -0.02, 'pave')
ob = PV.build('paving_slab', normals=False)
ob.data.materials[0] = M_PAVE

# ---- the parapets
P_ = MB()
CAPS = MB()
LOOPS = MB()
RUB = Lumps()


def crenel_line(p0, p1, side, seed, broken_every=12, skip=None):
    """a crenellated parapet 0.6 m thick from p0 to p1 (2D); `side` = the unit normal toward the walkway. Base 1.0 m,
    merlons 1.5 m long to 1.8 m, pitch 2.0, a 0.15 m loophole low in each merlon, sloped pale caps"""
    r_ = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0)
    L_ = d.length
    d.normalize()
    n = Vector(side)
    out = -n
    th = 0.6

    def q(s, t, z):                     # along s, t outward from the walkway face
        c = p0 + d * s + out * t
        return (c.x, c.y, z)
    # the solid base
    P_.poly([q(0, 0, 0), q(L_, 0, 0), q(L_, 0, 1.0), q(0, 0, 1.0)], [(0, 1, 2, 3)], 'para')
    P_.poly([q(0, th, 0), q(L_, th, 0), q(L_, th, 1.0), q(0, th, 1.0)], [(3, 2, 1, 0)], 'para')
    k = 0
    s = 0.25
    while s + 1.5 <= L_:
        if skip and skip[0] <= (p0 + d * (s + 0.75)).x <= skip[1] and abs(d.x) > 0.5:
            s += 2.0
            k += 1
            continue
        broken = r_.random() < 1.0 / broken_every
        top = 1.0 + (r_.uniform(0.05, 0.3) if broken else 0.8)
        a, b = s, s + 1.5
        # merlon faces (front, back, two ends)
        P_.poly([q(a, 0, 1.0), q(b, 0, 1.0), q(b, 0, top), q(a, 0, top)], [(0, 1, 2, 3)], 'para')
        P_.poly([q(a, th, 1.0), q(b, th, 1.0), q(b, th, top), q(a, th, top)], [(3, 2, 1, 0)], 'para')
        P_.poly([q(a, 0, 1.0), q(a, th, 1.0), q(a, th, top), q(a, 0, top)], [(3, 2, 1, 0)], 'para')
        P_.poly([q(b, 0, 1.0), q(b, th, 1.0), q(b, th, top), q(b, 0, top)], [(0, 1, 2, 3)], 'para')
        cc = CAP_OCHRE if r_.random() < 0.22 else CAPC
        if broken:
            CAPS.poly([q(a, 0, top), q(b, 0, top), q(b, th, top), q(a, th, top)], [(0, 1, 2, 3)], '#7f7d78')
            for j in range(5):
                c = p0 + d * r_.uniform(a - 0.3, b + 0.6) + n * r_.uniform(0.1, 0.8)
                RUB.add((c.x, c.y, 0.06), r_.uniform(0.08, 0.16), (1.6, 0.9, 0.6), seed=seed * 100 + k * 7 + j, sub=0, jit=0.3, yaw=r_.uniform(0, 3))
        else:
            # the sloped cap: overhangs 4 cm, higher on the outside, chipped
            e = 0.04
            z0c, z1c = top, top + 0.1
            CAPS.poly([q(a - e, -e, z0c), q(b + e, -e, z0c), q(b + e, th + e, z1c), q(a - e, th + e, z1c)], [(0, 1, 2, 3)], cc)
            CAPS.poly([q(a - e, -e, z0c - 0.06), q(b + e, -e, z0c - 0.06), q(b + e, -e, z0c), q(a - e, -e, z0c)], [(0, 1, 2, 3)], cc)
            CAPS.poly([q(a - e, th + e, z1c - 0.06), q(b + e, th + e, z1c - 0.06), q(b + e, th + e, z1c), q(a - e, th + e, z1c)], [(3, 2, 1, 0)], cc)
            # the loophole: a dark square through the merlon, low
            m_ = (a + b) / 2
            LOOPS.poly([q(m_ - 0.075, -0.005, 1.18), q(m_ + 0.075, -0.005, 1.18), q(m_ + 0.075, -0.005, 1.33), q(m_ - 0.075, -0.005, 1.33)], [(0, 1, 2, 3)], '#26262a')
            LOOPS.poly([q(m_ - 0.075, th + 0.005, 1.18), q(m_ + 0.075, th + 0.005, 1.18), q(m_ + 0.075, th + 0.005, 1.33), q(m_ - 0.075, th + 0.005, 1.33)], [(3, 2, 1, 0)], '#26262a')
        # the crenel's sill cap (the base top in the gap after this merlon)
        if b + 0.5 <= L_:
            CAPS.poly([q(b, -0.02, 1.0), q(b + 0.5, -0.02, 1.0), q(b + 0.5, th + 0.02, 1.06), q(b, th + 0.02, 1.06)], [(0, 1, 2, 3)], CAPC)
        s += 2.0
        k += 1


# the main outer parapet (y +6.0..+6.6), open where the bastions stand out; bastions get their own three sides
segs = [(X0W, BAST[0][0]), (BAST[0][1], BAST[1][0]), (BAST[1][1], 345.0)]
for i, (a, b) in enumerate(segs):
    crenel_line((a, 6.0), (b, 6.0), (0, -1), seed=10 + i)
for j, (bx0, bx1, by) in enumerate(BAST):
    crenel_line((bx0, 6.0), (bx0, by - 0.6), (1, 0), seed=30 + j)       # east flank (x = bx0)
    crenel_line((bx1, by - 0.6), (bx1, 6.0), (-1, 0), seed=40 + j)      # west flank
    crenel_line((bx0, by - 0.6), (bx1, by - 0.6), (0, -1), seed=50 + j)  # south face
# beyond the Qianmen terrace: a plain crenel strip in haze
crenel_line((415.0, 6.0), (700.0, 6.0), (0, -1), seed=60, broken_every=20)
crenel_line((415.0, -6.0), (700.0, -6.0), (0, 1), seed=61, broken_every=20)

# the inner (north) parapet: plain, 0.9 m, 0.45 thick, rounded cap; open at the ramp head x -18..-12; a 3 m stretch near
# x +30 fallen to 0.4 m
IP = MB()


def inner_parapet(a, b, h=0.9):
    y0, y1 = -6.45, -6.0
    IP.box(a, y0, 0.0, b, y1, h - 0.12, 'para')
    cz = h - 0.12
    pts = [(-0.225, 0.0), (-0.2, 0.07), (-0.11, 0.115), (0.0, 0.125), (0.11, 0.115), (0.2, 0.07), (0.225, 0.0)]
    for i in range(len(pts) - 1):
        (ya, za), (yb, zb) = pts[i], pts[i + 1]
        IP.poly([(a, -6.225 + ya, cz + za), (b, -6.225 + ya, cz + za), (b, -6.225 + yb, cz + zb), (a, -6.225 + yb, cz + zb)], [(3, 2, 1, 0)], CAPC)
    IP.poly([(a, -6.45, cz), (a, -6.0, cz), (a, -6.225, cz + 0.125)], [(0, 1, 2)], CAPC)
    IP.poly([(b, -6.45, cz), (b, -6.0, cz), (b, -6.225, cz + 0.125)], [(2, 1, 0)], CAPC)


cuts = [X0W, -18.0, -12.0, 28.5, 31.5, 345.0]
inner_parapet(X0W, -18.0)
inner_parapet(-12.0, 28.5)
inner_parapet(28.5, 31.5, h=0.4)
inner_parapet(31.5, 345.0)
for j in range(14):
    RUB.add((rr.uniform(28.0, 32.0), rr.uniform(-5.9, -4.8), 0.05), rr.uniform(0.1, 0.2), (1.5, 1.0, 0.6), seed=700 + j, sub=0, jit=0.3, yaw=rr.uniform(0, 3))
for o_, nm in ((P_, 'parapet_outer'), (IP, 'parapet_inner')):
    ob = o_.build(nm, normals=False)
    for i, c in enumerate(o_.cols):
        if c == 'para':
            ob.data.materials[i] = M_PARA
CAPS.build('parapet_caps', normals=False)
LOOPS.build('loopholes', normals=False)
RUB.build('rubble', '#8b8a86')

# ---- the paving's life: grass tufts in the joints (denser at the edges), weeds, saplings, sunken and broken patches,
# loose bricks. Real geometry only near this shot's camera.
GR = MB()
WEED = MB()
PATCH = MB()
LB = MB()
grz = random.Random(31)


def tuft(mb, x, y, z, h, seed, n=None, lean=(0.0, 0.0)):
    r_ = random.Random(seed)
    n = n or r_.randint(4, 7)
    col = r_.choice(GRASS)
    for k in range(n):
        a = r_.uniform(0, 6.283)
        w = r_.uniform(0.012, 0.025)
        hh = h * r_.uniform(0.55, 1.0)
        tip = (x + math.cos(a) * hh * 0.35 + lean[0] * hh, y + math.sin(a) * hh * 0.35 + lean[1] * hh, z + hh)
        b0 = (x - math.sin(a) * w, y + math.cos(a) * w, z)
        b1 = (x + math.sin(a) * w, y - math.cos(a) * w, z)
        mb.poly([b0, b1, tip], [(0, 1, 2)], col if k % 3 else r_.choice(GRASS))


def sapling(mb, x, y, z, h, seed):
    r_ = random.Random(seed)
    mb.cyl((x, y, z), (x + r_.uniform(-0.05, 0.05), y + r_.uniform(-0.05, 0.05), z + h), 0.018, 0.008, '#6a5a44', n=4)
    for k in range(9):
        t = r_.uniform(0.35, 1.0)
        c = Vector((x, y, z + h * t))
        a = r_.uniform(0, 6.283)
        L_ = r_.uniform(0.12, 0.22) * (1.2 - t * 0.5)
        tip = c + Vector((math.cos(a) * L_, math.sin(a) * L_, r_.uniform(0.0, 0.08)))
        sd = Vector((-math.sin(a), math.cos(a), 0)) * L_ * 0.35
        mb.poly([c, c + (tip - c) * 0.5 + sd, tip, c + (tip - c) * 0.5 - sd], [(0, 1, 2, 3)], r_.choice(LEAF))


def weed(mb, x, y, z, h, seed):
    r_ = random.Random(seed)
    for k in range(r_.randint(5, 8)):
        a = r_.uniform(0, 6.283)
        hh = h * r_.uniform(0.6, 1.0)
        base = Vector((x, y, z))
        mid = base + Vector((math.cos(a) * 0.08, math.sin(a) * 0.08, hh * 0.55))
        tip = base + Vector((math.cos(a) * 0.2, math.sin(a) * 0.2, hh))
        sd = Vector((-math.sin(a), math.cos(a), 0)) * 0.05
        mb.poly([base - sd * 0.3, base + sd * 0.3, mid + sd, tip, mid - sd], [(0, 1, 2, 3, 4)], r_.choice(GRASS))
    if r_.random() < 0.6:
        for k in range(3):
            c = (x + r_.uniform(-0.1, 0.1), y + r_.uniform(-0.1, 0.1), z + h * r_.uniform(0.85, 1.05))
            mb.box(c[0] - 0.02, c[1] - 0.02, c[2], c[0] + 0.02, c[1] + 0.02, c[2] + 0.04, '#c9b46a')


def loose_brick(mb, x, y, z, seed, broken=False):
    r_ = random.Random(seed)
    L_ = 0.2 if broken else 0.36
    mb.obox((x, y, z + 0.045), (L_ / 2, 0.09, 0.045), r_.uniform(0, 180), r_.choice(('#7f7d78', '#77766f', '#86847d')),
            rx=r_.uniform(-6, 6), ry=r_.uniform(-6, 6))
    if broken:
        mb.obox((x + 0.13, y, z + 0.061), (0.012, 0.115, 0.055), r_.uniform(0, 180), '#b6b3aa')


# grass and weeds on the walkway (x -80..+60, plus near each camera), denser at the parapet feet
for k in range(5200):
    x = grz.uniform(-85.0, 70.0)
    y = grz.uniform(-5.95, 5.95)
    edge = abs(y) > 4.9
    if not edge and grz.random() > 0.38:
        continue
    if not near_cam(x, y, 48.0):
        continue
    if 0.0 <= x <= 2.7 or in_band(x, y):   # (under the barricade; the door bands)
        continue
    tuft(GR, x, y, 0.0, grz.uniform(0.12, 0.3) if edge else grz.uniform(0.07, 0.18), seed=k)
# on the bastion tops
for (bx0, bx1, by) in BAST:
    for k in range(260):
        x, y = grz.uniform(bx0 + 0.7, bx1 - 0.7), grz.uniform(6.2, by - 0.7)
        if near_cam(x, y, 60.0):
            tuft(GR, x, y, 0.0, grz.uniform(0.1, 0.28), seed=9000 + k)
# the near-lens soft foreground tufts (W1: 4.5-6 m ahead, low; W4: on the dolly path, passing low from f60)
FG_TUFTS = {'w1': [(-11.6, 3.1, 0.42), (-11.0, 4.6, 0.36), (-12.2, 2.0, 0.3)], 'w2': [], 'w3': [],
            'w4': [(-29.6, -2.2, 0.32), (-27.1, 0.2, 0.28), (-30.4, -0.4, 0.22)]}[CAMN]
for i, (x, y, h) in enumerate(FG_TUFTS):
    tuft(GR, x, y, 0.0, h, seed=800 + i, n=11)
WEEDS = [(-9.0, -5.7), (-22.5, 5.6), (-31.0, -5.6), (7.0, 5.5), (14.5, -5.65), (-44.0, 5.55)]
for i, (x, y) in enumerate(WEEDS):
    weed(WEED, x, y, 0.0, grz.uniform(0.45, 0.6), seed=40 + i)
SAPS = [(-19.5, 5.7, 0.9), (-36.0, -5.75, 0.7), (11.0, 5.7, 0.8), (-53.0, 5.7, 1.0)]
for i, (x, y, h) in enumerate(SAPS):
    sapling(WEED, x, y, 0.0, h, seed=60 + i)
# two saplings and grass rooted in the faces (south face near bastion A, north face by the legations)
for i, (x, y, z, h) in enumerate(((-58.0, 6.6 + BAT * 0.35, -4.5, 1.3), (-30.0, -6.45 - BAT * 0.5, -6.5, 1.1))):
    sapling(WEED, x, y, z, h, seed=90 + i)
for k in range(60):
    x = grz.uniform(-95, 20)
    zf = grz.uniform(-12.5, -0.5)
    sgn = grz.choice((1, -1))
    y = (6.6 + BAT * (-zf / 13.0)) if sgn > 0 else (-6.45 - BAT * (-zf / 13.0))
    if any(b[0] - 1 < x < b[1] + 1 for b in BAST) and sgn > 0:
        continue
    tuft(GR, x, y + sgn * 0.02, zf, grz.uniform(0.15, 0.35), seed=5000 + k)
# sunken patches, broken areas (rammed earth), loose bricks
for i, (x, y, w, d) in enumerate(((-10.5, 2.0, 1.6, 1.1), (-23.0, -2.8, 2.2, 1.4), (-40.0, 1.5, 1.8, 1.2), (-4.0, -0.5, 1.3, 0.9))):
    r_ = random.Random(80 + i)                      # an irregular, slightly darker hollow, not a slab
    pts = [(x + math.cos(a) * w / 2 * r_.uniform(0.7, 1.0), y + math.sin(a) * d / 2 * r_.uniform(0.7, 1.0), 0.003) for a in [j * 0.628 for j in range(10)]]
    PATCH.poly(pts, [tuple(range(10))], '#8b877e')
for i, (x, y) in enumerate(((-8.5, -1.2), (-33.0, -3.9), (-5.5, 3.4))):
    r_ = random.Random(70 + i)
    pts = [(x + math.cos(a) * r_.uniform(0.7, 1.2), y + math.sin(a) * r_.uniform(0.5, 0.9), 0.004) for a in [j * 0.785 for j in range(8)]]
    PATCH.poly(pts, [tuple(range(8))], EARTH)
    for j in range(7):
        a = r_.uniform(0, 6.283)
        loose_brick(LB, x + math.cos(a) * 1.25, y + math.sin(a) * 0.95, 0.0, seed=300 + i * 10 + j, broken=j % 2 == 0)
    for j in range(5):
        tuft(GR, x + r_.uniform(-0.6, 0.6), y + r_.uniform(-0.4, 0.4), 0.004, 0.2, seed=400 + i * 10 + j)
for k in range(7):
    x, y = grz.uniform(-40, -1.0), grz.uniform(-5.8, 5.8)
    if near_cam(x, y, 40.0) and not in_band(x, y):
        loose_brick(LB, x, y, 0.0, seed=500 + k, broken=grz.random() < 0.5)
# the CH9-1 foreground broken brick, low in frame
if CAMN == 'w1':
    for j in range(4):
        loose_brick(LB, -11.4 + j * 0.2, 3.7 - j * 0.15, 0.0 if j < 3 else 0.12, seed=900 + j, broken=j % 2 == 1)
# (round 2) the near paving in CH9-1/CH9-4: worn flagstone tones, cracks, grass along the joints, drifted dust
if CAMN in ('w1', 'w4'):
    c_ = CAMPOS[0] if CAMN == 'w1' else CAMPOS[-1]
    xr = (c_.x + 3.0, -0.3) if CAMN == 'w1' else (c_.x - 8.0, -2.0)
    pr_ = random.Random(55)
    for k in range(60):                 # worn stones, a shade lighter or darker, irregular
        x, y = pr_.uniform(*xr), pr_.uniform(-5.7, 5.7)
        if in_band(x, y):
            continue
        w, d = pr_.uniform(0.5, 1.4), pr_.uniform(0.3, 0.9)
        pts = [(x + math.cos(a) * w * pr_.uniform(0.75, 1.0), y + math.sin(a) * d * pr_.uniform(0.75, 1.0), 0.0025) for a in [j * 0.785 for j in range(8)]]
        PATCH.poly(pts, [tuple(range(8))], pr_.choice(('#948f85', '#a6a094', '#8a857b', '#a09a8c')))
    for k in range(34):                 # cracks: thin dark zigzags
        x, y = pr_.uniform(*xr), pr_.uniform(-5.5, 5.5)
        if in_band(x, y):
            continue
        a = pr_.uniform(0, 6.283)
        p0 = Vector((x, y, 0.004))
        for j in range(pr_.randint(3, 6)):
            a += pr_.uniform(-0.7, 0.7)
            p1 = p0 + Vector((math.cos(a), math.sin(a), 0)) * pr_.uniform(0.15, 0.4)
            n_ = Vector((-math.sin(a), math.cos(a), 0)) * pr_.uniform(0.006, 0.014)
            PATCH.poly([p0 - n_, p1 - n_, p1 + n_, p0 + n_], [(0, 1, 2, 3)], '#4f4b45')
            p0 = p1
    for k in range(260):                # grass along the joints (the 0.24 m courses)
        x = round(pr_.uniform(*xr) / 0.24) * 0.24
        y = pr_.uniform(-5.9, 5.9)
        if not in_band(x, y) and not (-3.3 < x < -2.7 and CAMN == 'w1'):
            tuft(GR, x, y, 0.0, pr_.uniform(0.06, 0.16), seed=12000 + k, n=pr_.randint(3, 5))
    for k in range(14):                 # drifted dust against the parapet feet and the bags
        x = pr_.uniform(*xr)
        y = pr_.choice((pr_.uniform(5.2, 5.95), pr_.uniform(-5.95, -5.2)))
        pts = [(x + math.cos(a) * pr_.uniform(0.6, 1.4), y + math.sin(a) * pr_.uniform(0.3, 0.6), 0.005) for a in [j * 0.785 for j in range(8)]]
        PATCH.poly(pts, [tuple(range(8))], '#b3a68c')
if CAMN == 'w1':
    # the foreground props at the frame's lower edge: a dropped canteen (felt cover, strap) and a campaign hat
    PR = MB()
    PR.cyl((-4.35, -1.95, 0.075), (-4.35, -1.88, 0.075), 0.105, 0.105, '#5d6a72', n=12)
    PR.obox((-4.35, -2.1, 0.012), (0.02, 0.4, 0.008), 25, '#6a4e34')
    PR.cyl((-4.35, -1.915, 0.18), (-4.35, -1.915, 0.21), 0.02, 0.02, '#8c8a82', n=6)
    PR.cyl((-4.1, 3.35, 0.0), (-4.1, 3.35, 0.02), 0.24, 0.23, '#8a6e4a', n=14)
    PR.cyl((-4.1, 3.35, 0.02), (-4.1, 3.35, 0.13), 0.11, 0.085, '#7e6442', n=10)
    PR.cyl((-4.1, 3.35, 0.02), (-4.1, 3.35, 0.045), 0.115, 0.115, '#3a3028', n=10)
    PR.build('fg_props', normals=True)
OB_GRASS = GR.build('grass', normals=False)
OB_WEED = WEED.build('weeds_saplings', normals=False)
PATCH.build('patches', normals=False)
LB.build('loose_bricks', normals=False)
for ob in (OB_GRASS, OB_WEED):
    if ob:
        for m in ob.data.materials:
            m.use_backface_culling = False

# ---- the ramp (north face): a sloped brick horse ramp, no steps, y -6.5..-10.5, rising westward from the street at
# x -74 to the top at x -18, a flat landing to x -12; raised ribs every 0.6 m (worn low down the middle); its own outer
# parapet 1.0 m
RX0, RX1, RXL = -74.0, -18.0, -12.0


def ramp_z(x):
    if x <= RX0:
        return -13.0
    if x >= RX1:
        return 0.0
    return -13.0 + 13.0 * (x - RX0) / (RX1 - RX0)


RP = MB()
RY0, RY1 = -6.45, -10.5
RP.poly([(RX0, RY0, -13.0), (RX1, RY0, 0.0), (RX1, RY1, 0.0), (RX0, RY1, -13.0)], [(0, 1, 2, 3)], 'ramp')
RP.poly([(RX1, RY0, 0.0), (RXL, RY0, 0.0), (RXL, RY1, 0.0), (RX1, RY1, 0.0)], [(0, 1, 2, 3)], 'ramp')
RP.poly([(RX0, RY1 - 0.45, -13.0), (RXL, RY1 - 0.45, -13.0), (RXL, RY1 - 0.45, 0.0), (RX1, RY1 - 0.45, 0.0)], [(0, 1, 2, 3)], 'wall')
RP.poly([(RXL, RY0, -13.0), (RXL, RY1 - 0.45, -13.0), (RXL, RY1 - 0.45, 1.0), (RXL, RY0, 0.0)], [(0, 1, 2, 3)], 'wall')
# the ramp's outer parapet (1.0 m) along y -10.5..-10.95, following the slope, with a pale cap
for (xa, xb) in ((RX0, RX1), (RX1, RXL)):
    za, zb = ramp_z(xa), ramp_z(xb)
    for yy in (RY1, RY1 - 0.45):
        RP.poly([(xa, yy, za), (xb, yy, zb), (xb, yy, zb + 1.0), (xa, yy, za + 1.0)], [(0, 1, 2, 3)], 'para')
    RP.poly([(xa, RY1 + 0.03, za + 1.0), (xb, RY1 + 0.03, zb + 1.0), (xb, RY1 - 0.48, zb + 1.0), (xa, RY1 - 0.48, za + 1.0)], [(0, 1, 2, 3)], CAPC)
x = RX0 + 0.3
while x < RX1:
    z = ramp_z(x)
    for (ya, yb, hh) in ((RY0 - 0.05, -7.9, 0.03), (-7.9, -9.1, 0.012), (-9.1, RY1 + 0.05, 0.03)):
        RP.poly([(x - 0.04, ya, z + 0.002), (x - 0.04, yb, z + 0.002), (x, yb, z + hh), (x, ya, z + hh)], [(0, 1, 2, 3)], '#9a9791')
        RP.poly([(x, ya, z + hh), (x, yb, z + hh), (x + 0.04, yb, z + 0.002), (x + 0.04, ya, z + 0.002)], [(0, 1, 2, 3)], '#7d7a74')
    x += 0.6
ob = RP.build('ramp', normals=False)
GR2 = MB()
for k in range(30):                     # weeds and grass along the ramp's parapet foot
    x = grz.uniform(RX0 + 2, RXL)
    tuft(GR2, x, RY1 + 0.15, ramp_z(x), grz.uniform(0.12, 0.3), seed=6000 + k)
OB_GRASS2 = GR2.build('grass_ramp', normals=False)

# ---- sandbags (the barricade, the traverse): four bag shapes, sacking in three tans; the coloured ones are curtains and
# silk, faded, clustered on the rear faces
M_CLOTH = {
    'pink': pattern_mat('bag_pink', '#b98a86', '#a7756f', 'flower', 7.0),
    'mustard': pattern_mat('bag_mustard', '#b89a50', '#a5884a', 'diamond', 5.0),
    'teal': pattern_mat('bag_teal', '#6f8f88', '#62807a', 'diamond', 4.0),
    'tick': pattern_mat('bag_tick', '#d3cbb4', '#5f7190', 'stripe', 14.0),
    'red': pattern_mat('bag_red', '#8e3b34', '#b59358', 'flower', 5.5),
}
BAGS = {}
LB = MB()
SACKS = [k for k in SACK]


def bag(c, yaw, kind, colkey, seed, slump=0.0, roll=0.0):
    """one sandbag 0.70 x 0.35 x 0.19 (plump, sagged, split-corner, flat) at centre c"""
    r_ = random.Random(seed)
    sq = {0: (0.4, 0.19, 0.11), 1: (0.41, 0.205, 0.095), 2: (0.39, 0.185, 0.105), 3: (0.42, 0.21, 0.08)}[kind]
    lm = BAGS.setdefault(colkey, Lumps())
    lm.add((c[0], c[1], c[2] - slump), 1.0, sq, seed=seed, sub=1, jit=0.12, yaw=math.radians(yaw), flat=0.06)
    if kind == 2:                       # the split corner: a little spill of earth
        lm2 = BAGS.setdefault('#7d6a50', Lumps())
        lm2.add((c[0] + 0.25 * math.cos(math.radians(yaw)), c[1] + 0.25 * math.sin(math.radians(yaw)), c[2] - 0.08), 0.07,
                (1.4, 1.0, 0.5), seed=seed + 1, sub=0)


BAG_COUNT = [0, 0]


def bag_wall(x0, x1, y0, y1, courses, seed, clusters=(), singles=0, loopholes=0, slumped=0, deep=2, along='y'):
    """bags in running bond: long axis along `along`, `deep` rows across, `courses` high. clusters: [(u, z, ru, rz, n)]
    centres of coloured clusters on the rear row (u along the wall, z height)"""
    r_ = random.Random(seed)
    (a0, a1), (b0, b1) = ((y0, y1), (x0, x1)) if along == 'y' else ((x0, x1), (y0, y1))
    Lw = a1 - a0
    nb = max(1, int(round(Lw / 0.7)))
    step = Lw / nb
    cols = list(M_CLOTH)
    top_specials = r_.sample(range(nb), min(nb, loopholes + slumped)) if courses else []
    holes, slumps = top_specials[:loopholes], top_specials[loopholes:]
    for c in range(courses):
        z = 0.095 + c * 0.178
        for row in range(deep):
            b = b0 + (b1 - b0) * (row + 0.5) / deep
            for i in range(nb + (1 if c % 2 else 0)):
                u = a0 + step * (i + 0.5) - (0.5 * step if c % 2 else 0.0) + r_.uniform(-0.04, 0.04)
                u = min(a1 - 0.3, max(a0 + 0.3, u))
                top = c == courses - 1
                if top and i in holes:
                    # a loophole gap framed by bricks
                    for s_ in (-1, 1):
                        p = (b, u + s_ * 0.24) if along == 'y' else (u + s_ * 0.24, b)
                        LB.obox((p[0], p[1], z + 0.02), (0.12, 0.06, 0.1), 90 if along == 'y' else 0, '#868789')
                    continue
                colkey = r_.choice(SACKS)
                if row == 0:
                    for (cu, cz, ru, rz, chance) in clusters:
                        if ((u - cu) / ru) ** 2 + ((z - cz) / rz) ** 2 < 1.0 and r_.random() < chance:
                            colkey = cols[int(abs(u * 7.3 + c * 3.1)) % len(cols)]
                if top and singles and r_.random() < 0.18:
                    colkey = r_.choice(cols)
                    singles -= 1
                sl = (r_.uniform(0.04, 0.08) if (top and i in slumps) else 0.0)
                p = (b + r_.uniform(-0.03, 0.03), u) if along == 'y' else (u, b + r_.uniform(-0.03, 0.03))
                yaw = (90.0 if along == 'y' else 0.0) + r_.uniform(-8, 8)
                bag((p[0], p[1], z), yaw, r_.choice((0, 0, 1, 1, 2, 3)), colkey, seed * 10000 + c * 100 + row * 40 + i, slump=sl)
                BAG_COUNT[0] += 1
                BAG_COUNT[1] += colkey in M_CLOTH


# the Marines' barricade: south wing x 0..1.0, y -0.6..+5.2 (+ a brick revetment stack to the parapet), north wing
# x 1.6..2.6, y -5.2..+0.6 (+ its stack); 1.3 m, 7 courses, two deep; coloured clusters on the rear (east) faces
bag_wall(0.0, 1.0, -0.6, 5.2, 7, seed=1, clusters=[(3.5, 0.6, 1.5, 0.75, 0.85)], singles=2, loopholes=1, slumped=2)
bag_wall(1.6, 2.6, -5.2, 0.6, 7, seed=2, clusters=[(-2.0, 0.6, 1.5, 0.75, 0.85)], singles=1, loopholes=1, slumped=1)
bag_wall(-12.0, -11.0, -6.0, -3.8, 9, seed=3, clusters=[(-4.6, 0.9, 0.5, 0.4, 0.9)])


def brick_stack(x0, x1, y0, y1, h, seed):
    r_ = random.Random(seed)
    z = 0.0
    while z < h:
        y = y0
        while y < y1 - 0.1:
            x = x0
            while x < x1 - 0.1:
                LB.obox((x + 0.12, y + 0.24, z + 0.06), (0.115, 0.235, 0.058), r_.uniform(-4, 4),
                        r_.choice(('#8a8b8d', '#7e8083', '#959591', '#9e9c96')), rx=r_.uniform(-2, 2))
                x += 0.25
            y += 0.49
        z += 0.12
        x1 -= r_.uniform(0.0, 0.06)


brick_stack(0.0, 1.0, 5.2, 6.0, 0.9, 11)
brick_stack(1.6, 2.6, -6.0, -5.2, 0.9, 12)
for k in range(12):                     # loose bricks at the barricade's foot (east side)
    loose_brick(LB, rr.uniform(-1.4, -0.2), rr.uniform(-5.6, 5.6), 0.0, seed=1200 + k, broken=k % 3 == 0)
for key, lm in BAGS.items():
    lm.build(f'bags_{key.strip("#")}', M_CLOTH[key] if key in M_CLOTH else key)
print('CH9 bags', BAG_COUNT[0], 'coloured', BAG_COUNT[1], f'({100 * BAG_COUNT[1] / max(1, BAG_COUNT[0]):.0f}%)', flush=True)
LB.build('loose_bricks2', normals=False)

# ---- dressing behind the barricade (x -4..0): a canvas fly on four poles, ammunition boxes, a bucket, blanket rolls, a
# tin kettle, an unlit lantern on a box
DR = MB()
for (px, py) in ((-3.75, -5.5), (-1.25, -5.5), (-3.75, -3.0), (-1.25, -3.0)):
    DR.cyl((px, py, 0.0), (px, py, 1.9 if py < -4 else 1.75), 0.03, 0.025, '#6e5a42', n=5)
for i, (x, y, yaw) in enumerate(((-2.2, -4.6, 8), (-2.9, -4.1, -14), (-1.7, -3.6, 25))):
    DR.obox((x, y, 0.16), (0.36, 0.18, 0.16), yaw, '#7a6146')
    DR.obox((x, y, 0.33), (0.37, 0.19, 0.015), yaw, '#6a533b')
DR.cyl((-0.6, -4.9, 0.0), (-0.6, -4.9, 0.28), 0.13, 0.15, '#6f706c', n=8)          # the bucket
DR.cyl((-0.6, -4.9, 0.27), (-0.6, -4.9, 0.275), 0.14, 0.14, '#5a6a78', n=8)
for i, (x, y) in enumerate(((-3.3, -5.2), (-2.4, -5.35))):                          # blanket rolls
    DR.cyl((x - 0.4, y, 0.11), (x + 0.4, y, 0.11), 0.11, 0.11, ('#6b5a4a', '#5a6170')[i], n=8)
DR.cyl((-1.7, -3.6, 0.34), (-1.7, -3.6, 0.47), 0.08, 0.06, '#8a8a86', n=8)         # the kettle on a box
DR.cyl((-1.62, -3.6, 0.42), (-1.52, -3.6, 0.46), 0.015, 0.012, '#8a8a86', n=4)
DR.obox((-2.9, -4.1, 0.41), (0.07, 0.07, 0.09), 0, '#3e3b36')                      # the lantern (unlit)
DR.obox((-2.9, -4.1, 0.41), (0.055, 0.075, 0.07), 0, '#b9ae8e')
DR.build('dressing', normals=True)
# the fly: canvas 2.5 x 2.5, its south edge loose and flapping (a wave on that edge)
FLY = MB()
nx_, ny_ = 8, 8
fv = []
for j in range(ny_ + 1):
    for i in range(nx_ + 1):
        x = -3.75 + 2.5 * i / nx_
        y = -5.5 + 2.5 * j / ny_
        z = (1.9 - 0.15 * j / ny_) - 0.12 * math.sin(math.pi * i / nx_) * math.sin(math.pi * j / ny_)
        fv.append((x, y, z))
for j in range(ny_):
    for i in range(nx_):
        a = j * (nx_ + 1) + i
        FLY.poly([fv[a], fv[a + 1], fv[a + nx_ + 2], fv[a + nx_ + 1]], [(0, 1, 2, 3)], '#c4b48f' if (i + j) % 5 else '#b8a883')
OB_FLY = FLY.build('fly', normals=False)
OB_FLY.data.materials[0].use_backface_culling = False
vg = OB_FLY.vertex_groups.new(name='loose')
for k, v in enumerate(OB_FLY.data.vertices):
    vg.add([k], max(0.0, (v.co.y + 4.3) / 1.3) ** 1.5, 'REPLACE')
wv = OB_FLY.modifiers.new('flap', 'WAVE')
wv.use_x, wv.use_y, wv.use_normal = False, False, True
wv.height, wv.width, wv.speed, wv.narrowness = 0.06, 0.9, 0.12, 1.2
wv.vertex_group = 'loose'
fkeys(OB_FLY, 'modifiers["flap"].time_offset', 0, [TQ[f] * 24 for f in KF], frames=KF)

print('CH9 wall built', round(time.time() - T0, 1), 's', flush=True)

# =====================================================================================================================
# the far end: the Chinese barricade (x +180, empty, three plain banners), the Qianmen on its terrace, the archery tower
FAR = MB()
for i in range(26):                     # a low brick and bag wall 1.5 m across the walkway
    y = -5.9 + i * 0.47
    for c in range(5):
        FAR.obox((180.0 + rr.uniform(-0.05, 0.05), y + (0.23 if c % 2 else 0), 0.15 + c * 0.29), (0.5, 0.23, 0.14), rr.uniform(-5, 5),
                 rr.choice(('#8a8b8d', '#a68e68', '#b49c74', '#7e8083')))
POLES = []
for i, (y, col) in enumerate(((-3.2, '#8a3a30'), (0.8, '#c2a24a'), (4.2, '#d6d0c0'))):
    FAR.cyl((180.6, y, 0.0), (180.6, y, 4.2), 0.04, 0.03, '#5a4a3a', n=4)
    POLES.append(((180.6, y, 4.15), col))
FAR.build('far_barricade', normals=True)


def banner(name, top, L_, H_, col, yaw=-90.0, amp=0.12, speed=0.09, tri=True, two=None):
    """a cloth banner on a pole: hoist at `top` (x,y,z), flying along yaw (deg, 0 = +x), a triangle (tri) or a
    swallow-tail; `two` = a second colour for the lower half. A Wave ripples it toward the fly, on twos."""
    nx, ny = 10, 6
    mb = MB()
    R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    vs = {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            if tri:
                z = -H_ * (0.5 + (v - 0.5) * (1 - u))
            else:
                z = -H_ * v
                if u > 0.75 and abs(v - 0.5) < 0.5 * (u - 0.75) / 0.25:
                    z = -H_ * (0.5 + (v - 0.5) * 0.25)          # (a notch at the fly: the swallow-tail)
            vs[i, j] = Vector(top) + R_ @ Vector((u * L_, 0.0, z))
    for j in range(ny):
        for i in range(nx):
            c = col if (two is None or j < ny // 2) else two
            mb.poly([vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]], [(0, 1, 2, 3)], c)
    ob = mb.build(name, normals=False)
    for m in ob.data.materials:
        m.use_backface_culling = False
    vg = ob.vertex_groups.new(name='fly')
    for k, v in enumerate(ob.data.vertices):
        vg.add([k], ((Vector(v.co) - Vector(top)).to_2d().length / L_) ** 0.8, 'REPLACE')
    wv = ob.modifiers.new('ripple', 'WAVE')
    wv.use_x, wv.use_y, wv.use_normal = True, False, True
    wv.height, wv.width, wv.speed, wv.narrowness = amp * L_, L_ * 0.5, speed, 1.0
    wv.vertex_group = 'fly'
    fkeys(ob, 'modifiers["ripple"].time_offset', 0, [TQ[f] * 24 + zlib.crc32(name.encode()) % 50 for f in KF], frames=KF)
    return ob


for i, (top, col) in enumerate(POLES):            # wind from the south-west: they fly toward the north-east (-x, -y)
    banner(f'banner{i}', top, 1.4, 0.9, col, yaw=-140.0 + i * 6)


def roof_skirt(mb, cx, cy, W0, D0, z0, W1, D1, z1, lift, col, edge=None):
    """a flared eave ring from the outer rectangle (W0 x D0 at z0, corners swept up by `lift`) to the inner one"""
    def ring(Wd, Dd, z, lf):
        pts = []
        corners = [(-Wd / 2, -Dd / 2), (Wd / 2, -Dd / 2), (Wd / 2, Dd / 2), (-Wd / 2, Dd / 2)]
        for k in range(4):
            a, b = Vector(corners[k]), Vector(corners[(k + 1) % 4])
            for t in (0.0, 0.12, 0.5, 0.88):
                p = a + (b - a) * t
                w = max(0.0, (abs(t - 0.5) * 2 - 0.55) / 0.45) ** 2
                pts.append(Vector((cx + p.x, cy + p.y, z + lf * w)))
        return pts
    o, i_ = ring(W0, D0, z0, lift), ring(W1, D1, z1, lift * 0.15)
    n = len(o)
    for k in range(n):
        mb.poly([o[k], o[(k + 1) % n], i_[(k + 1) % n], i_[k]], [(0, 1, 2, 3)], col)
        if edge:
            mb.poly([o[k] - Vector((0, 0, 0.45)), o[(k + 1) % n] - Vector((0, 0, 0.45)), o[(k + 1) % n], o[k]], [(0, 1, 2, 3)], edge)


def gallery(mb, cx, cy, W_, D_, z0, z1, col, step=3.4, rail=None):
    for (ax, ay, bx, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        a = Vector((cx + ax * W_ / 2, cy + ay * D_ / 2))
        b = Vector((cx + bx * W_ / 2, cy + by * D_ / 2))
        n = max(1, int((b - a).length / step))
        for k in range(n):
            p = a + (b - a) * (k / n)
            mb.cyl((p.x, p.y, z0), (p.x, p.y, z1), 0.32, 0.3, col, n=6, caps=False)
        if rail:
            mb.poly([(a.x, a.y, z0 + 1.0), (b.x, b.y, z0 + 1.0), (b.x, b.y, z0 + 1.15), (a.x, a.y, z0 + 1.15)], [(0, 1, 2, 3)], rail)
            mb.poly([(a.x, a.y, z0 + 0.1), (b.x, b.y, z0 + 0.1), (b.x, b.y, z0 + 1.0), (a.x, a.y, z0 + 1.0)], [(0, 1, 2, 3)], rail + 'x')


QX, QY = 380.0, 0.0
QS = float(os.environ.get('QSCALE', '1.0'))
QM = MB()
# the terrace: x 345..415, y -26..26, top z +0.5, battered brick
QM.frustum((QX, QY), 70.0 + 2 * BAT, 52.0 + 2 * BAT, -13.0, 70.0, 52.0, 0.5, 'far')
for k in range(-17, 18):                # crenels along the terrace's two long edges (plain dark notches)
    for sgn in (-1, 1):
        x = QX + k * 2.0
        QM.box(x - 0.75, sgn * 26 - 0.3, 0.5, x + 0.75, sgn * 26 + 0.3, 2.2, 'far')
G_ = MB()                               # the gatehouse (scaled about its base by QS)
zb = 0.5
G_.box(QX - 21.5, QY - 11.5, zb, QX + 21.5, QY + 11.5, zb + 1.2, '#8d8b86')
G_.box(QX - 18.5, QY - 8.5, zb + 1.2, QX + 18.5, QY + 8.5, zb + 9.4, RED)
for sx in (-1, 1):                      # the gable-end lattice panels (doors and windows)
    for k in range(-3, 4):
        y = QY + k * 2.3
        G_.box(QX + sx * 18.55 - 0.05, y - 0.85, zb + 2.2, QX + sx * 18.55 + 0.05, y + 0.85, zb + 7.6, '#5a2a24')
for sy in (-1, 1):
    for k in range(-7, 8):
        x = QX + k * 2.4
        G_.box(x - 0.9, QY + sy * 8.55 - 0.05, zb + 2.2, x + 0.9, QY + sy * 8.55 + 0.05, zb + 7.6, '#5a2a24')
gallery(G_, QX, QY, 39.0, 19.0, zb + 1.2, zb + 9.0, '#9a4234', rail='#7a3a30')
roof_skirt(G_, QX, QY, 47.0, 27.0, zb + 8.4, 38.0, 18.0, zb + 10.9, 1.6, ROOF, edge=GREEN)
G_.box(QX - 18.0, QY - 8.0, zb + 10.8, QX + 18.0, QY + 8.0, zb + 13.3, RED)
G_.box(QX - 18.05, QY - 8.05, zb + 12.4, QX + 18.05, QY + 8.05, zb + 13.0, GREEN)
roof_skirt(G_, QX, QY, 45.0, 25.0, zb + 12.9, 35.0, 15.0, zb + 15.1, 1.4, ROOF, edge=GREEN)
G_.box(QX - 16.5, QY - 6.5, zb + 15.0, QX + 16.5, QY + 6.5, zb + 20.6, RED)
for sx in (-1, 1):
    for k in range(-2, 3):
        G_.box(QX + sx * 16.55 - 0.05, QY + k * 2.3 - 0.8, zb + 15.8, QX + sx * 16.55 + 0.05, QY + k * 2.3 + 0.8, zb + 19.6, '#5a2a24')
gallery(G_, QX, QY, 35.0, 15.0, zb + 15.0, zb + 20.2, '#9a4234', rail='#7a3a30')
roof_skirt(G_, QX, QY, 42.0, 22.0, zb + 19.9, 31.0, 11.0, zb + 22.6, 1.5, ROOF, edge=GREEN)
# the hip-and-gable top: a gable along x over the skirt; its triangles face the cameras (+-x)
G_.gable(QX - 15.5, QY - 5.5, QX + 15.5, QY + 5.5, zb + 22.6, 4.8, ROOF, over=0.6, gcol='#7a3a30', along='x', sag=0.5)
G_.box(QX - 16.5, QY - 0.35, zb + 27.1, QX + 16.5, QY + 0.35, zb + 27.8, RIDGE)
for sx in (-1, 1):
    G_.obox((QX + sx * 16.3, QY, zb + 28.3), (0.5, 0.3, 0.7), 0, RIDGE, ry=sx * 18)
    for sy in (-1, 1):                  # the gable's own swept corners
        G_.obox((QX + sx * 16.0, QY + sy * 6.0, zb + 22.9), (0.5, 0.3, 0.12), 0, ROOF, rx=sy * 25)
OBQ = G_.build('qianmen', normals=True)
OBQ.scale = (QS, QS, QS)
OBQ.location = (QX * (1 - QS), QY * (1 - QS), zb * (1 - QS))
QM.build('qianmen_terrace', normals=False)
# the barbican and the archery tower (x 350..390, y 95..115, top z 25), deeper in haze; intact
BB = MB()
for (xa, xb) in ((345.0, 351.0), (409.0, 415.0)):
    BB.frustum(((xa + xb) / 2, 70.5), xb - xa + 2 * BAT, 89.0, -13.0, xb - xa, 89.0, 0.0, 'far')
BB.frustum((380.0, 112.0), 70.0, 6.0 + 2 * BAT, -13.0, 70.0, 6.0, 0.0, 'far')
BB.frustum((370.0, 105.0), 41.0, 21.0, 0.0, 40.0, 20.0, 24.0, 'far')
for face in ('n', 'e'):
    for r_i in range(4):
        z = 4.0 + r_i * 4.8
        cnt = 12 if face == 'n' else 5
        for k in range(cnt):
            if face == 'n':
                x = 352.5 + (k + 0.5) * 35.0 / cnt
                BB.box(x - 0.45, 94.85, z, x + 0.45, 95.0, z + 0.9, '#2e2c2c')
            else:
                y = 96.5 + (k + 0.5) * 17.0 / cnt
                BB.box(349.85, y - 0.45, z, 350.0, y + 0.45, z + 0.9, '#2e2c2c')
roof_skirt(BB, 370.0, 105.0, 46.0, 26.0, 23.6, 34.0, 14.0, 26.2, 1.2, ROOF, edge=GREEN)
BB.gable(355.0, 100.0, 385.0, 110.0, 26.2, 4.2, ROOF, over=0.5, gcol='#7a3a30', along='x', sag=0.4)
BB.box(354.0, 104.7, 30.2, 386.0, 105.3, 30.8, RIDGE)
BB.build('archery_tower', normals=False)

# =====================================================================================================================
# below the wall: the ground, the north wall-street and the American legation, the south berm, road and moat, and the
# two fields of courtyard roofs out into the haze
GD = MB()
GD.poly([(-2500, -3000, -13.02), (3000, -3000, -13.02), (3000, 56.0, -13.02), (-2500, 56.0, -13.02)], [(0, 1, 2, 3)], GROUND)
GD.poly([(-2500, 80.0, -13.02), (3000, 80.0, -13.02), (3000, 4000, -13.02), (-2500, 4000, -13.02)], [(0, 1, 2, 3)], GROUND)
for xa_, xb_ in ((-2500, -420), (470, 3000)):           # (the moat runs on beyond the modelled banks)
    GD.poly([(xa_, 56.0, -13.02), (xb_, 56.0, -13.02), (xb_, 80.0, -13.02), (xa_, 80.0, -13.02)], [(0, 1, 2, 3)], GROUND)
GD.poly([(-130, -11.0, -12.99), (420, -11.0, -12.99), (420, -19.0, -12.99), (-130, -19.0, -12.99)], [(0, 1, 2, 3)], DIRT)
for k in range(3):                       # ruts in the wall-street
    y = -13.2 - k * 2.3
    GD.poly([(-130, y, -12.985), (420, y, -12.985), (420, y - 0.35, -12.985), (-130, y - 0.35, -12.985)], [(0, 1, 2, 3)], '#8a7658')
GD.build('ground', normals=False)


def tree(lm_leaf, mbt, x, y, z0, h, seed, sub=1, n=None):
    """a scholar tree: a leaning trunk, two or three limbs, a crown of faceted lumps"""
    r_ = random.Random(seed)
    lean = Vector((r_.uniform(-0.15, 0.15), r_.uniform(-0.15, 0.15), 1.0))
    top = Vector((x, y, z0)) + lean * h * 0.55
    if mbt is not None:
        mbt.cyl((x, y, z0), tuple(top), 0.25 * h / 8, 0.16 * h / 8, TRUNKC, n=5)
        for k in range(2):
            a = r_.uniform(0, 6.283)
            mbt.cyl(tuple(top), tuple(top + Vector((math.cos(a) * h * 0.18, math.sin(a) * h * 0.18, h * 0.2))), 0.1 * h / 8, 0.05 * h / 8, TRUNKC, n=4)
    for k in range(n or r_.randint(4, 6)):
        a = r_.uniform(0, 6.283)
        d = r_.uniform(0.0, 0.32) * h
        c = top + Vector((math.cos(a) * d, math.sin(a) * d, h * r_.uniform(0.12, 0.42)))
        lm_leaf[k % len(lm_leaf)].add(tuple(c), h * r_.uniform(0.2, 0.3), (1.0, r_.uniform(0.8, 1.1), r_.uniform(0.6, 0.8)), seed=seed * 31 + k, sub=sub, jit=0.22)


TREE_L = [Lumps() for _ in LEAF]
TREE_LF = [Lumps() for _ in LEAF]       # far trees: fewer facets
TRK = MB()
ROOFS = MB()                            # tiled roofs (grey), ridges, the walls of the houses
HOUSE = MB()
YARD = MB()


def hall(x0, y0, x1, y1, hw, rh, along, detail, seed, front=None):
    """a courtyard house: grey brick walls, red posts and lattice on the courtyard side, a concave tiled roof (tile rows
    and a ridge line with swept ends when detail), an eave shadow band"""
    r_ = random.Random(seed)
    z0 = -13.0
    HOUSE.box(x0, y0, z0, x1, y1, z0 + hw, 'house' if detail else WALL_H)
    if detail and front:
        # the courtyard face: dark red lattice panels between red posts
        if along == 'x':
            yf = y0 - 0.02 if front < 0 else y1 + 0.02
            n = max(2, int((x1 - x0) / 2.6))
            for k in range(n + 1):
                x = x0 + (x1 - x0) * k / n
                HOUSE.box(x - 0.13, yf - 0.13, z0, x + 0.13, yf + 0.13, z0 + hw, RED)
                if k < n:
                    xa, xb = x + 0.3, x0 + (x1 - x0) * (k + 1) / n - 0.3
                    HOUSE.box(xa, yf - 0.03, z0 + 0.5, xb, yf + 0.03, z0 + hw - 0.5, '#6a3029' if k % 2 else '#5a2a24')
        else:
            xf = x0 - 0.02 if front < 0 else x1 + 0.02
            n = max(2, int((y1 - y0) / 2.6))
            for k in range(n + 1):
                y = y0 + (y1 - y0) * k / n
                HOUSE.box(xf - 0.13, y - 0.13, z0, xf + 0.13, y + 0.13, z0 + hw, RED)
                if k < n:
                    ya, yb = y + 0.3, y0 + (y1 - y0) * (k + 1) / n - 0.3
                    HOUSE.box(xf - 0.03, ya, z0 + 0.5, xf + 0.03, yb, z0 + hw - 0.5, '#6a3029' if k % 2 else '#5a2a24')
    over = 0.7
    zr = z0 + hw
    ROOFS.gable(x0, y0, x1, y1, zr, rh, ROOF if r_.random() < 0.6 else ROOF_D, over=over, gcol=WALL_H, along=along, sag=0.25 * rh)
    if detail:
        # eave shadow band, tile rows (raised ribs down each slope), a ridge with swept ends
        if along == 'x':
            HOUSE.box(x0 - 0.02, y0 - 0.02, zr - 0.35, x1 + 0.02, y1 + 0.02, zr, '#4a4744')
            yc = (y0 + y1) / 2
            x = x0 - over + 0.2
            while x < x1 + over - 0.1:
                for ye in (y0 - over, y1 + over):
                    pts = [(yc + (ye - yc) * u, zr + rh * (1 - u) - 0.25 * rh * math.sin(math.pi * u)) for u in (0.0, 0.5, 1.0)]
                    for k in range(2):
                        (ya, za), (yb, zb) = pts[k], pts[k + 1]
                        ROOFS.poly([(x - 0.08, ya, za + 0.01), (x, ya, za + 0.07), (x, yb, zb + 0.07), (x - 0.08, yb, zb + 0.01)], [(0, 1, 2, 3)], '#6c7275')
                        ROOFS.poly([(x, ya, za + 0.07), (x + 0.08, ya, za + 0.01), (x + 0.08, yb, zb + 0.01), (x, yb, zb + 0.07)], [(0, 1, 2, 3)], RIDGE)
                x += 0.42
            ROOFS.box(x0 - over, yc - 0.2, zr + rh - 0.05, x1 + over, yc + 0.2, zr + rh + 0.35, RIDGE)
            for xe, sg in ((x0 - over, -1), (x1 + over, 1)):
                ROOFS.obox((xe + sg * 0.1, yc, zr + rh + 0.45), (0.25, 0.18, 0.3), 0, RIDGE, ry=sg * 25)
        else:
            HOUSE.box(x0 - 0.02, y0 - 0.02, zr - 0.35, x1 + 0.02, y1 + 0.02, zr, '#4a4744')
            xc = (x0 + x1) / 2
            y = y0 - over + 0.2
            while y < y1 + over - 0.1:
                for xe in (x0 - over, x1 + over):
                    pts = [(xc + (xe - xc) * u, zr + rh * (1 - u) - 0.25 * rh * math.sin(math.pi * u)) for u in (0.0, 0.5, 1.0)]
                    for k in range(2):
                        (xa, za), (xb, zb) = pts[k], pts[k + 1]
                        ROOFS.poly([(xa, y - 0.08, za + 0.01), (xa, y, za + 0.07), (xb, y, zb + 0.07), (xb, y - 0.08, zb + 0.01)], [(0, 1, 2, 3)], '#6c7275')
                        ROOFS.poly([(xa, y, za + 0.07), (xa, y + 0.08, za + 0.01), (xb, y + 0.08, zb + 0.01), (xb, y, zb + 0.07)], [(0, 1, 2, 3)], RIDGE)
                y += 0.42
            ROOFS.box(xc - 0.2, y0 - over, zr + rh - 0.05, xc + 0.2, y1 + over, zr + rh + 0.35, RIDGE)
            for ye, sg in ((y0 - over, -1), (y1 + over, 1)):
                ROOFS.obox((xc, ye + sg * 0.1, zr + rh + 0.45), (0.18, 0.25, 0.3), 0, RIDGE, rx=-sg * 25)
    else:
        if along == 'x':
            ROOFS.box(x0 - over, (y0 + y1) / 2 - 0.2, zr + rh - 0.05, x1 + over, (y0 + y1) / 2 + 0.2, zr + rh + 0.3, RIDGE)
        else:
            ROOFS.box((x0 + x1) / 2 - 0.2, y0 - over, zr + rh - 0.05, (x0 + x1) / 2 + 0.2, y1 + over, zr + rh + 0.3, RIDGE)


def compound(x0, y0, s, seed, detail, south_face=True):
    """a courtyard compound s x s (x0, y0 = its north-east corner in this frame: x0 the low x, y0 the low y)"""
    r_ = random.Random(seed)
    YARD.poly([(x0 + 0.5, y0 + 0.5, -12.97), (x0 + s - 0.5, y0 + 0.5, -12.97), (x0 + s - 0.5, y0 + s - 0.5, -12.97), (x0 + 0.5, y0 + s - 0.5, -12.97)],
              [(0, 1, 2, 3)], r_.choice(('#a39a8a', '#9c9282', '#aaa090')))
    hw = r_.uniform(3.4, 4.6)
    rh = r_.uniform(2.0, 2.8)
    d = r_.uniform(5.5, 7.0)
    # the main hall (north side, facing south into the court) and the south hall
    hall(x0 + 1.0, y0 + 0.8, x0 + s - 1.0, y0 + 0.8 + d, hw + 0.5, rh + 0.3, 'x', detail, seed * 7 + 1, front=1)
    if r_.random() < 0.85:
        hall(x0 + 1.5, y0 + s - 0.8 - d * 0.8, x0 + s - 1.5, y0 + s - 0.8, hw, rh, 'x', detail, seed * 7 + 2, front=-1)
    for k, (xa, xb, fr) in enumerate(((x0 + 0.8, x0 + 0.8 + d * 0.8, 1), (x0 + s - 0.8 - d * 0.8, x0 + s - 0.8, -1))):
        if r_.random() < 0.8:
            hall(xa, y0 + 1.6 + d, xb, y0 + s - 1.6 - d * 0.8, hw - 0.4, rh - 0.3, 'y', detail, seed * 7 + 3 + k, front=fr)
    if detail:
        # the compound wall with a tiled cap
        for (a, b, c_, d_) in ((x0, y0, x0 + s, y0 + 0.4), (x0, y0 + s - 0.4, x0 + s, y0 + s), (x0, y0, x0 + 0.4, y0 + s), (x0 + s - 0.4, y0, x0 + s, y0 + s)):
            HOUSE.box(a, b, -13.0, c_, d_, -10.6, 'house')
            HOUSE.box(a - 0.15, b - 0.15, -10.6, c_ + 0.15, d_ + 0.15, -10.35, ROOF_D)
    if r_.random() < 0.55:
        tree(TREE_L if detail else TREE_LF, TRK if detail else None, x0 + s * r_.uniform(0.35, 0.65), y0 + s * r_.uniform(0.45, 0.6), -13.0,
             r_.uniform(6.0, 9.0), seed * 13, sub=1 if detail else 0)


def field(xa, xb, ya, yb, seed, skip=None, det_r=230.0, pitch=28.0, ymax=1e9):
    r_ = random.Random(seed)
    x = xa
    nc = 0
    while x < xb:
        y = ya
        while y < yb:
            s = pitch - 4.0 + r_.uniform(-2.5, 2.0)
            cx, cy = x + r_.uniform(-1, 1), y + r_.uniform(-1, 1)
            if (skip and skip[0] < cx + s and cx < skip[1] and skip[2] < cy + s and cy < skip[3]) or cy + s > ymax:
                y += pitch
                continue
            if r_.random() < 0.08:          # an open yard, a lane widening, a tree clump
                for k in range(3):
                    tree(TREE_LF, None, cx + r_.uniform(4, s - 4), cy + r_.uniform(4, s - 4), -13.0, r_.uniform(6, 9), seed * 1000 + nc * 3 + k, sub=0)
            else:
                compound(cx, cy, s, seed * 10000 + nc, near_cam(cx + s / 2, cy + s / 2, det_r))
            nc += 1
            y += pitch
        x += pitch
    return nc


# the American legation compound (x -45..+35 under the wall), built by hand
LEGX0, LEGX1 = -45.0, 35.0
for (xa, xb) in ((-45.0, -6.0), (-1.0, 35.0)):           # its street wall with a gate at x -6..-1
    HOUSE.box(xa, -19.9, -13.0, xb, -19.4, -10.0, 'house')
    HOUSE.box(xa - 0.15, -20.05, -10.0, xb + 0.15, -19.25, -9.7, ROOF_D)
ROOFS.gable(-6.4, -20.6, -0.6, -18.7, -9.4, 1.2, ROOF, over=0.4, along='x', sag=0.3)
SANDG = MB()
for i in range(10):                     # the sandbagged gate
    for c in range(4):
        SANDG.obox((-5.6 + i * 0.5 + (0.25 if c % 2 else 0), -18.6, -12.9 + c * 0.18), (0.26, 0.17, 0.09), rr.uniform(-6, 6), rr.choice(SACK))
SANDG.build('legation_gate_bags', normals=True)
hall(-42.0, -24.0, -20.0, -31.0, 4.6, 2.8, 'x', True, 101, front=-1)
hall(-42.0, -46.0, -20.0, -53.0, 4.6, 2.8, 'x', True, 102, front=1)
hall(-44.0, -32.5, -38.5, -44.5, 4.0, 2.4, 'y', True, 103, front=1)
hall(-23.5, -32.5, -18.0, -44.5, 4.0, 2.4, 'y', True, 104, front=-1)
hall(16.0, -24.0, 34.0, -30.5, 4.4, 2.6, 'x', True, 105, front=-1)
hall(16.0, -40.0, 34.0, -47.0, 4.4, 2.6, 'x', True, 106, front=1)
hall(14.0, -31.5, 19.0, -39.0, 3.8, 2.2, 'y', True, 107, front=1)
# the two-storey Western building with a veranda on both floors (x -12..+12, y -26..-40)
LG = MB()
LG.box(-12.0, -40.0, -13.0, 12.0, -27.5, -4.6, 'legb')
LG.box(-12.6, -27.5, -8.95, 12.6, -25.0, -8.75, '#c9c1b0')                    # the veranda floor and roof decks
LG.box(-12.6, -27.5, -4.75, 12.6, -25.0, -4.55, '#c9c1b0')
for k in range(9):
    x = -12.3 + k * 24.6 / 8
    LG.box(x - 0.14, -25.3, -13.0, x + 0.14, -25.0, -4.6, '#dcd6c8')
for z in (-12.1, -8.0):
    LG.box(-12.4, -25.2, z, 12.4, -25.1, z + 0.08, '#dcd6c8')
    for k in range(60):
        x = -12.2 + k * 24.4 / 59
        LG.box(x - 0.02, -25.2, z - 0.75, x + 0.02, -25.12, z, '#cfc8b8')
WIN_LIT = []
for fl, z in enumerate((-11.6, -7.4)):
    for k in range(7):
        x = -10.0 + k * 20.0 / 6
        lit = (fl, k) in ((0, 2), (1, 5), (1, 1))
        if lit:
            WIN_LIT.append((x, -27.48, z, (fl, k)))
        else:
            LG.box(x - 0.6, -27.56, z, x + 0.6, -27.48, z + 2.0, '#3d4450')
roof_skirt(LG, 0.0, -32.75, 26.4, 15.5, -4.6, 8.0, 3.0, -1.2, 0.0, '#6a6f72')
LG.box(-4.0, -33.0, -1.2, 4.0, -32.5, -0.9, RIDGE)
LG.box(6.0, -36.0, -4.0, 7.0, -35.0, -0.2, '#8a6a58')                         # a chimney
LG.build('legation_western', normals=True)
# lit windows (dusk): emissive panes that flicker a little; the third lights at f80 in W2
WIN_OBS = []
for i, (x, y, z, key) in enumerate(WIN_LIT):
    m = emat(f'win_lit{i}', '#ffcf7a', 2.2)
    ob = quad(f'win_lit{i}', (x, y - 0.01, z + 1.0), (1, 0, 0), (0, 0, 1), 1.2, 2.0, m)
    WIN_OBS.append((ob, m))
    em = m.node_tree.nodes['Emission']
    r_ = random.Random(i)
    vals = []
    for f in KF:
        on = 1.0
        if i == 2 and CAMN == 'w2':
            on = 0.0 if f < 80 else min(1.0, (f - 80) / 6.0)
        elif i == 2:
            on = 0.0
        vals.append((2.2 + 0.25 * math.sin(TQ[f] * 7.0 + i) + r_.uniform(-0.15, 0.15)) * on if LOOKN == 'dusk' else 0.0)
    fkeys(m.node_tree, 'nodes["Emission"].inputs[1].default_value', 0, vals, frames=KF)
    if LOOKN != 'dusk':
        ob.hide_render = True
# the stable yard, the well, the street barricade of furniture, bare flagpoles with halyards
ST = MB()
ST.box(20.0, -52.0, -13.0, 34.0, -55.0, -10.4, 'house')
ST.poly([(19.6, -55.4, -10.2), (34.4, -55.4, -10.2), (34.4, -51.0, -11.4), (19.6, -51.0, -11.4)], [(0, 1, 2, 3)], ROOF_D)
for k in range(12):
    ST.box(16.0 + k * 1.6, -62.2, -13.0, 16.12 + k * 1.6, -62.08, -11.6, '#6e5a42')
ST.box(16.0, -62.2, -12.1, 34.0, -62.1, -12.0, '#6e5a42')
for k in range(6):
    ST.obox((23.0 + k * 1.2, -58.0 + (k % 2) * 1.1, -12.6), (0.6, 0.5, 0.4), rr.uniform(0, 90), '#b8a06a')
ST.cyl((-31.0, -38.5, -13.0), (-31.0, -38.5, -12.2), 0.8, 0.8, '#8a8984', n=10)
ST.cyl((-31.0, -38.5, -12.21), (-31.0, -38.5, -12.2), 0.6, 0.6, '#2a2c30', n=10)
for sx in (-1, 1):
    ST.box(-31.0 + sx * 0.75 - 0.06, -38.56, -12.2, -31.0 + sx * 0.75 + 0.06, -38.44, -10.6, '#6e5a42')
ST.box(-31.9, -38.56, -10.7, -30.1, -38.44, -10.58, '#6e5a42')
for k in range(14):                     # furniture piled across the wall-street (x 36..46)
    x, y = rr.uniform(36.5, 45.5), rr.uniform(-18.5, -11.5)
    ST.obox((x, y, -12.6 + rr.uniform(0, 0.6)), (rr.uniform(0.3, 0.9), rr.uniform(0.25, 0.5), rr.uniform(0.2, 0.6)), rr.uniform(0, 180),
            rr.choice(('#6b4f3a', '#5a4434', '#7a5e44', '#8a7a64')), rx=rr.uniform(-20, 20), ry=rr.uniform(-15, 15))
ST.cyl((41.0, -14.0, -12.2), (41.0, -13.85, -12.2), 0.75, 0.75, '#5a4434', n=12)
for (x, y, h) in ((-2.0, -23.0, 15.0), (24.0, -22.5, 13.0)):
    ST.cyl((x, y, -13.0), (x, y, -13.0 + h), 0.1, 0.06, '#d8d2c2', n=6)
    ST.cyl((x, y, -13.0 + h), (x + 0.05, y + 0.6, -12.0), 0.008, 0.008, '#4a4a48', n=3)
    ST.box(x - 0.15, y - 0.15, -13.0 + h, x + 0.15, y + 0.15, -12.85 + h, '#c9b46a')
ST.build('legation_yard', normals=True)
for i, (x, y, c1, c2) in enumerate(((120.0, -165.0, '#d8d4c8', '#3a4a78'), (-90.0, -215.0, '#b03a32', '#e0dcd0'), (210.0, -260.0, '#3a6a4a', '#d8d4c8'))):
    FARF = MB()
    FARF.cyl((x, y, -13.0), (x, y, 4.0), 0.12, 0.08, '#d8d2c2', n=4)
    FARF.build(f'farpole{i}', normals=True)
    banner(f'farflag{i}', (x, y, 3.9), 2.4, 1.6, c1, yaw=-130.0, tri=False, two=c2, amp=0.08)
TREES_NEAR = [(-30.0, -36.0), (-34.0, -41.0), (-26.0, -49.0), (-8.0, -22.0), (8.0, -22.5), (25.0, -35.0), (30.0, -38.0),
              (-40.0, -21.5), (40.0, -22.0), (-50.0, -15.5), (48.0, -16.0), (-15.0, -45.0), (12.0, -46.0), (3.0, -58.0)]
for i, (x, y) in enumerate(TREES_NEAR):
    tree(TREE_L, TRK, x, y, -13.0, rr.uniform(6.0, 9.0), 2000 + i, sub=1)
nn_ = field(-150.0, 470.0, -551.0, -20.0, 11, skip=(LEGX0 - 2, LEGX1 + 2, -78.0, -19.0), ymax=-20.5)
ns_ = field(-420.0, 470.0, 85.0, 860.0, 12)
print('CH9 compounds', nn_, ns_, flush=True)

# ---- south of the wall: a scrub berm (y +8..+40), the dirt road (y +40..+54, ruts, a paler centre), the moat
# (y +58..+78, shallow, reeds, mud banks, carrying the sky's colour)
SB = MB()
br_ = random.Random(77)
M_ROAD = bpy.data.materials.new('road')
M_ROAD.use_nodes = True
_rb = M_ROAD.node_tree.nodes['Principled BSDF']
_rb.inputs['Roughness'].default_value = 1.0
_rn = _nn(M_ROAD.node_tree, 'ShaderNodeTexNoise')
_rn.inputs['Scale'].default_value = 0.6
_rn.inputs['Detail'].default_value = 6.0
_rg = _nn(M_ROAD.node_tree, 'ShaderNodeNewGeometry')
M_ROAD.node_tree.links.new(_rg.outputs['Position'], _rn.inputs['Vector'])
M_ROAD.node_tree.links.new(_mixc(M_ROAD.node_tree, _mr(M_ROAD.node_tree, _rn.outputs['Fac'], 0.3, 0.7, 0.0, 1.0), lin('#9a8361'), lin('#b49d77')),
                           _rb.inputs['Base Color'])
NAMED['road'] = M_ROAD
for i in range(60):
    for j in range(8):
        xa, xb = -200.0 + i * 8.0, -200.0 + (i + 1) * 8.0
        ya, yb = 8.4 + j * 4.0, 8.4 + (j + 1) * 4.0
        h = lambda x, y: -13.0 + 0.6 * max(0.0, math.sin(x * 0.11) * math.sin(y * 0.4 + 1.0)) + 0.25 * math.sin(x * 0.37 + y * 0.9)
        pts = [(xa, ya, h(xa, ya)), (xb, ya, h(xb, ya)), (xb, yb, h(xb, yb)), (xa, yb, h(xa, yb))]
        SB.poly(pts, [(0, 1, 2, 3)], br_.choice(('#8f7f5c', '#877653', '#958562', '#7f7350')))
SB.poly([(-420, 40.0, -12.96), (470, 40.0, -12.96), (470, 54.0, -12.96), (-420, 54.0, -12.96)], [(0, 1, 2, 3)], 'road')
# (round 2) wandering wheel ruts (dark, a pale crown between), puddle-dark hollows, stones and droppings
for k, (y0, c, w) in enumerate(((42.0, '#7f6a4c', 0.4), (43.7, '#7f6a4c', 0.35), (46.7, '#b8a27c', 0.7), (49.6, '#80694b', 0.4),
                               (51.4, '#80694b', 0.38), (45.2, '#8a7556', 0.25), (52.8, '#8a7556', 0.3))):
    x = -420.0
    while x < 470.0:
        dx = 6.0 if abs(x + 50) < 120 else 30.0
        ya = y0 + 0.25 * math.sin(x * 0.07 + k) + 0.12 * math.sin(x * 0.31 + 2 * k)
        yb = y0 + 0.25 * math.sin((x + dx) * 0.07 + k) + 0.12 * math.sin((x + dx) * 0.31 + 2 * k)
        SB.poly([(x, ya, -12.955), (x + dx, yb, -12.955), (x + dx, yb + w, -12.955), (x, ya + w, -12.955)], [(0, 1, 2, 3)], c)
        x += dx
for k in range(70):
    x, y = br_.uniform(-110.0, 10.0), br_.uniform(40.5, 53.5)
    r_ = br_.uniform(0.4, 1.6)
    pts = [(x + math.cos(a) * r_ * br_.uniform(0.6, 1.0), y + math.sin(a) * r_ * 0.45 * br_.uniform(0.6, 1.0), -12.952) for a in [j * 0.785 for j in range(8)]]
    SB.poly(pts, [tuple(range(8))], br_.choice(('#8d7856', '#9c8562', '#b09a74')))
for k in range(220):
    x, y = br_.uniform(-110.0, 10.0), br_.uniform(40.2, 53.8)
    SB.box(x, y, -12.96, x + br_.uniform(0.08, 0.2), y + br_.uniform(0.06, 0.15), -12.9, br_.choice(('#8a8478', '#6e6450', '#a39a88')))
SB.poly([(-420, 54.0, -12.96), (470, 54.0, -12.96), (470, 58.0, -13.1), (-420, 58.0, -13.1)], [(0, 1, 2, 3)], '#8a7a58')
SB.poly([(-420, 58.0, -13.1), (470, 58.0, -13.1), (470, 60.5, -14.6), (-420, 60.5, -14.6)], [(0, 1, 2, 3)], '#6e5e48')
SB.poly([(-420, 75.5, -14.6), (470, 75.5, -14.6), (470, 78.0, -13.1), (-420, 78.0, -13.1)], [(0, 1, 2, 3)], '#6e5e48')
SB.poly([(-420, 78.0, -13.1), (470, 78.0, -13.1), (470, 85.0, -12.98), (-420, 85.0, -12.98)], [(0, 1, 2, 3)], '#8a7a58')
SB.build('south_ground', normals=False)
WATER = {'dusk': '#9a8a88', 'gold': '#7f979c', 'last': '#b09a84'}[LOOKN]
MW = bpy.data.materials.new('moat')
MW.use_nodes = True
bw_ = MW.node_tree.nodes['Principled BSDF']
bw_.inputs['Roughness'].default_value = 0.25
# (round 2) ripples: stretched, distorted wave bands in a lighter sky tone, drifting slowly with the wind (keyed on twos)
nt_ = MW.node_tree
tcw = _nn(nt_, 'ShaderNodeTexCoord')
mpw = _nn(nt_, 'ShaderNodeMapping')
mpw.inputs['Scale'].default_value = (0.18, 1.0, 1.0)
nt_.links.new(tcw.outputs['Object'], mpw.inputs['Vector'])
wvw = _nn(nt_, 'ShaderNodeTexWave')
wvw.wave_type, wvw.bands_direction = 'BANDS', 'Y'
wvw.inputs['Scale'].default_value = 0.9
wvw.inputs['Distortion'].default_value = 6.0
wvw.inputs['Detail'].default_value = 3.0
nt_.links.new(mpw.outputs['Vector'], wvw.inputs['Vector'])
rf = _mr(nt_, wvw.outputs['Fac'], 0.72, 0.95, 0.0, 1.0)
wc = _mixc(nt_, rf, lin(WATER), lin({'dusk': '#d8b8a0', 'gold': '#dfe0cc', 'last': '#ecd2a8'}[LOOKN]))
nzw = _nn(nt_, 'ShaderNodeTexNoise')
nzw.inputs['Scale'].default_value = 0.08
nt_.links.new(tcw.outputs['Object'], nzw.inputs['Vector'])
wc = _mixc(nt_, _mr(nt_, nzw.outputs['Fac'], 0.35, 0.65, 0.0, 0.35), wc, lin('#5f6e64'))
nt_.links.new(wc, bw_.inputs['Base Color'])
nt_.links.new(wc, bw_.inputs['Emission Color'])
bw_.inputs['Emission Strength'].default_value = 0.2
fkeys(nt_, 'nodes["%s"].inputs[1].default_value' % mpw.name, 1, [TQ[f] * 0.35 for f in KF], frames=KF)
OBW = quad('moat', (25.0, 68.0, -14.0), (1, 0, 0), (0, 1, 0), 890.0, 17.0, MW)
BUSH = [Lumps() for _ in range(3)]
for k in range(260):
    x, y = br_.uniform(-200, 270), br_.uniform(9.5, 39.0)
    if near_cam(x, y, 140.0) or br_.random() < 0.3:
        BUSH[k % 3].add((x, y, -12.9), br_.uniform(0.4, 1.1), (1.2, 1.0, 0.7), seed=k, sub=1 if near_cam(x, y, 90) else 0, flat=0.3)
for k, c in enumerate(('#65703f', '#717a46', '#5a6438')):
    BUSH[k].build(f'scrub{k}', c)
REED = MB()
for k in range(1100):
    x = br_.uniform(-250, 300) if k < 500 else br_.uniform(-110, 10)
    y = br_.choice((br_.uniform(59.0, 61.5), br_.uniform(74.5, 77.0)))
    if near_cam(x, y, 160.0) or br_.random() < 0.3:
        tuft(REED, x, y, -14.3 if 60.5 < y < 75.5 else -13.6, br_.uniform(0.9, 1.6), seed=7000 + k, n=7)
OB_REED = REED.build('reeds', normals=False)
if OB_REED:
    for m in OB_REED.data.materials:
        m.use_backface_culling = False
# a few awnings and two shop-sign poles on the lane nearest the road (plain boards, no lettering)
AW = MB()
for i, x in enumerate((-70.0, -58.0, -44.0, -31.0, -19.0)):
    AW.poly([(x, 86.0, -10.4), (x + 4.0, 86.0, -10.4), (x + 4.0, 84.2, -10.9), (x, 84.2, -10.9)], [(0, 1, 2, 3)], ('#a8906a', '#8e7a60', '#b59a6c')[i % 3])
    for xx in (x + 0.1, x + 3.9):
        AW.cyl((xx, 84.2, -13.0), (xx, 84.2, -10.9), 0.04, 0.04, '#5a4a3a', n=4)
for i, x in enumerate((-49.0, -27.0)):
    AW.cyl((x, 84.0, -13.0), (x, 84.0, -7.5), 0.09, 0.07, '#5a4434', n=5)
    AW.box(x - 0.05, 83.65, -11.8, x + 0.05, 84.35, -8.0, ('#7a2e28', '#2f3a4a')[i])
AW.build('awnings', normals=False)

# ---- the far city: low roof blocks and tree clumps out to 2 km; the Imperial City's ochre-yellow roofs far to the
# north-west (800 m+); low hills on the southern horizon for CH9-3 (no sky in its frames)
FARC = MB()
fr_ = random.Random(91)
for k in range(2600):
    side = fr_.random()
    if side < 0.45:
        x, y = fr_.uniform(-1500, 1800), fr_.uniform(860, 2300)
    elif side < 0.8:
        x, y = fr_.uniform(-1200, 1800), fr_.uniform(-2300, -690)
    else:
        x, y = fr_.uniform(470, 1800), fr_.uniform(-690, 860)
        if abs(y) < 40:
            continue
    w, d = fr_.uniform(10, 26), fr_.uniform(6, 10)
    h = fr_.uniform(4, 6)
    FARC.box(x, y, -13.0, x + w, y + d, -13.0 + h, '#8a8884')
    FARC.gable(x, y, x + w, y + d, -13.0 + h, 2.4, '#5c6265', over=0.5, along='x', sag=0.0)
# (round 2) the Imperial City: its red wall with a yellow-tiled cap across the north at y -560, the halls' ochre-yellow
# roofs rising behind it (what the roofs in CH9-2's end frame lead to)
FARC.box(-420.0, -566.0, -13.0, 900.0, -560.0, -4.5, '#8e4a3c')
FARC.box(-420.5, -567.0, -4.5, 900.5, -559.0, -3.8, '#c9a24a')
for k in range(16):
    x, y = -230.0 + k * 52.0 + fr_.uniform(-8, 8), -600.0 - (k % 3) * 38.0
    w_ = fr_.uniform(30, 44)
    FARC.box(x, y, -13.0, x + w_, y + 18.0, -2.0, '#9a3a2e')
    FARC.gable(x, y, x + w_, y + 18.0, -2.0, 7.0, '#c9a24a', over=1.5, along='x', sag=1.2)
    FARC.box(x - 1.5, y + 8.7, 4.8, x + w_ + 1.5, y + 9.3, 5.5, '#b08a3a')
for k in range(90):
    x = -2200 + k * 50.0
    h1, h2 = 40 + 35 * math.sin(k * 0.37) + 18 * math.sin(k * 1.3), 40 + 35 * math.sin((k + 1) * 0.37) + 18 * math.sin((k + 1) * 1.3)
    FARC.poly([(x, 2700.0, -13.0), (x + 50.0, 2700.0, -13.0), (x + 50.0, 2900.0, -13.0 + h2), (x, 2900.0, -13.0 + h1)], [(0, 1, 2, 3)], '#8c8f86')
FARC.build('far_city', normals=False)
for k in range(700):
    side = fr_.random()
    x, y = (fr_.uniform(-1300, 1700), fr_.uniform(860, 2200)) if side < 0.5 else (fr_.uniform(-1100, 1700), fr_.uniform(-2200, -700))
    TREE_LF[k % len(TREE_LF)].add((x, y, -13.0 + 6.0), fr_.uniform(3.0, 5.5), (1.3, 1.1, 0.8), seed=k, sub=0)

# build the house meshes and the trees
ROOFS.build('roofs', normals=True)
HOUSE.build('houses', normals=True)
YARD.build('yards', normals=False)
TRK.build('trunks', normals=True)
TREE_OBS = []
for k, lm in enumerate(TREE_L):
    TREE_OBS.append(lm.build(f'crowns{k}', LEAF[k]))
for k, lm in enumerate(TREE_LF):
    lm.build(f'crowns_far{k}', LEAF[k])
print('CH9 city built', round(time.time() - T0, 1), 's', flush=True)

# =====================================================================================================================
# life: wind on grass, saplings, reeds and crowns (gusts drift north-east); smoke; swifts; dust
for ob, w_, amp, scl in ((OB_GRASS, lambda q: max(0.0, min(1.0, (q.z - math.floor(q.z + 0.001)) / 0.35)) ** 1.3, 0.05, 1.2),
                         (OB_GRASS2, lambda q: 0.6, 0.04, 1.2),
                         (OB_WEED, lambda q: max(0.0, min(1.0, (q.z % 13.0) / 1.0)) ** 1.5, 0.06, 0.8),
                         (OB_REED, lambda q: max(0.0, min(1.0, (q.z + 14.3) / 1.5)) ** 1.5, 0.12, 0.6)):
    if ob:
        L['wind'](ob, w_, amp, scl, 1.6, axis='X', seed=zlib.crc32(ob.name.encode()) % 97)
for ob in TREE_OBS:
    if ob:
        L['wind'](ob, lambda q: max(0.0, min(1.0, (q.z + 13.0) / 9.0)) ** 1.4, 0.12, 0.08, 0.9, axis='X', seed=5)
SMOKE_AT = [(160.0, 330.0), (-60.0, 420.0), (250.0, -320.0), (-140.0, -460.0), (430.0, 230.0)]
# (round 2) smoke: thin tapering wisps, not puff columns. Each column is two or three soft ribbons turned to the lens:
# narrow at the fire, widening and fading with height, sheared north-east by the wind (more the higher it goes), with a
# slow travelling sway (keyed shape on twos: the ribbon's points are moved per key)
SMK_COL = {'dusk': ('#d6b6a0', 0.9), 'gold': ('#e8dcc4', 1.1), 'last': ('#ead0ac', 1.0)}[LOOKN]


def wisp(name, base, H, w0, w1, shear, seed, alpha=0.42):
    r_ = random.Random(seed)
    m = grad_mat(name + '_m', SMK_COL[0], SMK_COL[1], alpha, power=1.2, radial=False)
    cp = CAMPOS[NK // 2]
    to_c = (cp - Vector(base)).to_2d().normalized()
    side = Vector((-to_c.y, to_c.x, 0.0))
    nseg = 14
    me = bpy.data.meshes.new(name)
    vs, fs = [], []
    for i in range(nseg + 1):
        for sgn in (-1, 1):
            vs.append((0.0, 0.0, 0.0))
    for i in range(nseg):
        fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me.from_pydata(vs, [], fs)
    ul = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            i, sgn = divmod(vi, 2)
            ul.data[li].uv = (sgn, 1.0 - i / nseg)
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ph = r_.uniform(0, 6.28)
    wind = Vector((-0.7071, -0.7071, 0.0))
    sk = ob.shape_key_add(name='Basis')
    keys = []
    for kf in range(0, NK + 2, 6):
        t = kf / FPS
        k_ = ob.shape_key_add(name=f'k{kf}')
        for i in range(nseg + 1):
            h = i / nseg
            z = H * h
            sway = math.sin(h * 5.0 - t * 0.9 + ph) * (0.6 + 6.0 * h) + math.sin(h * 11.0 - t * 1.7 + ph * 2) * 1.2 * h
            c = Vector(base) + Vector((0, 0, z)) + wind * (shear * h ** 1.6 * H + t * 0.8 * h) + side * sway
            w = w0 + (w1 - w0) * h ** 1.3
            for sgn in (0, 1):
                k_.data[2 * i + sgn].co = c + side * (w / 2) * (1 if sgn else -1)
        keys.append((kf, k_))
    for kf, k_ in keys:                 # each shape on its own 6-frame window, linear blends between neighbours
        for f_, v in ((kf - 6, 0.0), (kf, 1.0), (kf + 6, 0.0)):
            k_.value = v
            k_.keyframe_insert('value', frame=f_)
    for fc in me.shape_keys.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    return ob


SMOKE_AT = [(160.0, 330.0), (-60.0, 420.0), (250.0, -320.0), (-140.0, -460.0), (430.0, 230.0)]
for i, (x, y) in enumerate(SMOKE_AT):
    for j in range(3):
        wisp(f'smoke{i}_{j}', (x + j * 3.0, y - j * 2.0, -9.0), 120.0 - j * 25.0, 3.0 + j, 22.0 - j * 4.0, 0.55 + 0.1 * j, 40 + i * 7 + j,
             alpha=0.34 - 0.08 * j)
# swifts: wheeling round the Qianmen, plus three that cross the mid-ground once in each shot
for k in range(26):
    c = (QX + rr.uniform(-25, 25), QY + rr.uniform(-25, 25), rr.uniform(20, 48))
    L['wheel'](f'swift{k}', c, rr.uniform(14, 40), rr.uniform(5.0, 9.0), rr.uniform(0, 6.28), col='#2b2725', span=0.9, bank=-25.0, flap=0.6)
CROSS = {'w1': [((-2, 25, 9), (6, -30, 7)), ((12, -28, 12), (25, 30, 10)), ((-4, -20, 5), (8, 22, 6))],
         'w2': [((-30, -30, -4), (20, -36, -3)), ((10, -22, -2), (-35, -26, -1)), ((-25, -45, 2), (15, -50, 3))],
         'w3': [((-80, 30, -2), (-20, 36, -4)), ((-25, 45, 3), (-85, 52, 2)), ((-70, 60, 6), (-30, 70, 5))],
         'w4': [((-10, 30, 6), (5, -30, 8)), ((20, -30, 10), (35, 30, 9)), ((-5, -25, 4), (10, 25, 5))]}[CAMN]
for k, (a, b) in enumerate(CROSS):
    t0 = N / FPS * (0.12 + 0.28 * k)
    L['flyer'](f'xswift{k}', a, b, t0, t0 + 3.2, col='#2b2725', span=0.42, flap=0.9, rate=6.0)
DUSTM = smoke_mat('dustspeck', '#e8dcc0', '#b8a888', alpha=0.7)
if CAMN in ('w1', 'w4'):
    c0 = CAMPOS[-1]                     # (start ahead of where the dolly ends, so no mote passes near the lens)
    specks('dust', ((c0.x + 4, c0.x + 30), (-5.5, 5.5), (0.03, 1.2)), 60, DUSTM, size=0.03, drift=(-0.25, -0.35, 0.02), seed=4)
if CAMN == 'w3':
    specks('dust', ((-75, -20), (41, 52), (-12.9, -10.5)), 160, DUSTM, size=0.09, drift=(-0.3, -0.5, 0.05), seed=5)
    # the low dust haze over the road, thicker low, lit gold
    DH = grad_mat('roadhaze', '#e8cf9a', 1.0, 0.22, power=1.6, radial=False)
    quad('roadhaze0', (-45.0, 53.5, -11.9), (1, 0, 0), (0, 0, -1), 140.0, 2.4, DH)
    DH2 = grad_mat('roadhaze2', '#e8cf9a', 1.0, 0.07, power=2.0, radial=False)
    quad('roadhaze1', (-45.0, 41.0, -12.4), (1, 0, 0), (0, 0, -1), 140.0, 1.2, DH2)
print('CH9 life', round(time.time() - T0, 1), 's', flush=True)

# =====================================================================================================================
# people: flat sprite cards made here (as ch67's static cards), one object per drawing a figure uses, keyed per frame:
# where its feet are, which drawing shows (4-frame cross-fades between poses, feet pinned), the mirror, a breath, and the
# turn to face the lens. Walkers step through their drawn cycles at the rate their stride needs (no foot slide).
_SETS, _CMAT, _CME = {}, {}, {}
CARDS_ALL = []
FIGS = {}
H_ADULT = 1.70                          # one adult scale for every nation (spec 5.6): the card of a standing cell is 1.70 m
# measured strides (toe-to-toe px of the widest walk cell / 680 x 1.7 m x 2 steps a cycle): see NOTES_ch9.md
STRIDE = {'marine00': 1.32, 'sikh00': 1.21, 'brit00': 1.30, 'jap00': 1.19, 'rus00': 1.30, 'us_c9': 1.25}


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


def card_h(name, cell):
    d, st, cells = sset(name)
    return H_ADULT * cells[cell]['h'] / st.get('stand_h', cells[st['stand']]['h'])


def card_mesh(name, cell, size):
    key = (name, cell, round(size, 3))
    if key not in _CME:
        m, asp = card_mat(name, cell)
        h = card_h(name, cell) * size
        w = h * asp
        me = bpy.data.meshes.new(f'cm_{name}_{cell}')
        me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
        ul = me.uv_layers.new()
        for i, l in enumerate(me.loops):
            ul.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
        me.materials.append(m)
        _CME[key] = me
    return _CME[key]


def faces(name, cell):
    return sset(name)[1].get('faces', {}).get(cell, 'right')


WALK_KITS = {'side': 'walk_side', 'away': 'walk_away', 'toward': 'walk_toward', 'away34': 'walk_away34', 'w45': 'walk'}


def kit_for(name, bearing):
    """the walk kit for a walker whose heading is `bearing` deg off the line to the camera (0 = toward it)"""
    st = sset(name)[1]
    b = abs(bearing)
    order = [(22.5, 'walk_toward'), (67.5, 'walk'), (112.5, 'walk_side'), (157.5, 'walk_away34'), (181.0, 'walk_away')]
    for lim, k in order:
        if b <= lim and st.get(k):
            return st[k]
    return st.get('walk_side') or st.get('walk')


def figure(nm, name, timeline, path, size=1.0, breath=None, roll=None, xf=4, near=0.003):
    """a card person. timeline [(f0, state)], state = ('pose', cell, flip) | ('walk', None|kit cells, flip|'auto', phase)
    | ('hide',). path(f) -> Vector (the feet). Poses cross-fade over xf frames, the feet pinned; walks pick the kit
    from the heading vs the lens (fa / ha / ea / wa / ga) unless given, stepping at speed / stride."""
    r_ = random.Random(zlib.crc32(nm.encode()))
    br = breath if breath is not None else (r_.uniform(0.005, 0.009), r_.uniform(2.6, 4.1), r_.uniform(0, 6.28))
    rl = roll if roll is not None else (r_.uniform(0.2, 0.5), r_.uniform(4.5, 7.5), r_.uniform(0, 6.28))
    stride = STRIDE.get(name, 1.3)
    starts = [t[0] for t in timeline]

    DIST = [0.0] * (NK + 2)
    for g in range(2, NK + 2, 2):
        DIST[g] = DIST[g - 2] + (path(g) - path(g - 2)).to_2d().length
        if g - 1 < len(DIST):
            DIST[g - 1] = DIST[g - 2]

    def state_i(f):
        return max([i for i, s in enumerate(starts) if s <= f] or [0])

    def cell_at(i, f):
        """(cell, flip) shown by state i at frame f (life on twos)"""
        st = timeline[i][1]
        if st[0] == 'hide':
            return None
        fq = f - f % 2
        if st[0] == 'pose':
            return st[1], st[2]
        # walking: heading from the path, the kit from the bearing to the lens, the cycle from the distance walked
        p0, p1 = path(max(0, fq - 2)), path(fq + 2)
        d = (p1 - p0).to_2d()
        if d.length < 1e-4:
            d = (path(fq + 6) - path(fq)).to_2d()
        cp = CAMPOS[min(f, NK - 1)].to_2d()
        to_c = (cp - path(fq).to_2d()).normalized()
        dn = d.normalized() if d.length > 1e-6 else Vector((1, 0))
        bearing = math.degrees(math.atan2(dn.x * to_c.y - dn.y * to_c.x, dn.dot(to_c)))
        cells = st[1] or kit_for(name, bearing)
        # distance walked so far -> the cycle phase (so the step rate always matches the ground speed)
        dist = DIST[fq]
        k = int(math.floor((dist / stride + st[3]) * len(cells))) % len(cells)
        cell = cells[k]
        fl = st[2]
        if fl == 'auto':
            right = cam_basis(f)[2].to_2d()
            fc = faces(name, cell)
            fl = (dn.dot(right) < 0) if fc == 'right' else ((dn.dot(right) > 0) if fc == 'left' else False)
        return cell, fl

    # per frame: which (cell) objects show, with what alpha and mirror
    plan = []
    used = []
    for f in range(NK):
        i = state_i(f)
        cur = cell_at(i, f)
        a_cur, prev, a_prev = 1.0, None, 0.0
        if i > 0 and f - starts[i] < xf and timeline[i - 1][1][0] == 'pose' and timeline[i][1][0] != 'hide':
            prev = cell_at(i - 1, starts[i] - 1)
            k_ = f - starts[i]
            a_cur = (k_ + 1) / (xf + 1)
            a_prev = 1.0 - k_ / xf
        plan.append((cur, a_cur, prev, a_prev))
        for c in (cur, prev):
            if c and c[0] not in used:
                used.append(c[0])
    obs = {}
    for cell in used:
        ob = bpy.data.objects.new(f'card_{nm}_{cell}', card_mesh(name, cell, size))
        sc.collection.objects.link(ob)
        obs[cell] = ob
        CARDS_ALL.append(ob)
    vals = {c: dict(x=[], y=[], z=[], rz=[], ry=[], sx=[], sz=[], a=[], hide=[]) for c in used}
    for f in range(NK):
        cur, a_cur, prev, a_prev = plan[f]
        tq = TQ[f]
        foot = path(f - f % 2)
        to_c = CAMPOS[f] - foot
        yaw = math.atan2(to_c.y, to_c.x) + math.pi / 2
        fwd = -to_c.to_2d().normalized().to_3d()
        for cell in used:
            v = vals[cell]
            a, fl, nearer = 0.0, False, 0.0
            if cur and cur[0] == cell:
                a, fl, nearer = a_cur, cur[1], near if prev else 0.0
            elif prev and prev[0] == cell and a_prev > 0:
                a, fl = a_prev, prev[1]
            p = foot - fwd * nearer
            v['x'].append(p.x); v['y'].append(p.y); v['z'].append(p.z)
            v['rz'].append(yaw)
            v['ry'].append(math.radians(rl[0] * math.sin(2 * math.pi * tq / rl[1] + rl[2])) if timeline[state_i(f)][1][0] == 'pose' else 0.0)
            v['sx'].append(-1.0 if fl else 1.0)
            v['sz'].append(1.0 + br[0] * math.sin(2 * math.pi * tq / br[1] + br[2]) if timeline[state_i(f)][1][0] == 'pose' else 1.0)
            v['a'].append(a)
            v['hide'].append(1.0 if a <= 0.0 else 0.0)
    for cell, ob in obs.items():
        v = vals[cell]
        for path_, idx, key in (('location', 0, 'x'), ('location', 1, 'y'), ('location', 2, 'z'), ('rotation_euler', 2, 'rz'),
                                ('rotation_euler', 1, 'ry'), ('scale', 0, 'sx'), ('scale', 2, 'sz'), ('color', 3, 'a'), ('hide_render', 0, 'hide')):
            if path_ == 'hide_render':
                ad = ob.animation_data or ob.animation_data_create()
                if ad.action is None:
                    ad.action = bpy.data.actions.new(ob.name + '_act')
                fc = ad.action.fcurves.new('hide_render')
                pts, last = [], None
                for f_, val in enumerate(v[key]):
                    if last is None or val != last:
                        pts.append((f_, val))
                        last = val
                fc.keyframe_points.add(len(pts))
                fc.keyframe_points.foreach_set('co', [c for p in pts for c in p])
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'
                continue
            fkeys(ob, path_, idx, v[key])
    FIGS[nm] = (name, obs, plan, path)
    return obs


def lane(p0, p1, t0, speed, f_stop=None, zf=None):
    """a straight walk from p0 at frame t0 (negative = already walking), at speed m/s; zf(x, y) gives the ground z"""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0)
    L_ = d.length
    d.normalize()

    def P(f):
        s = (f - t0) / FPS * speed
        if f_stop is not None:
            s = min(s, (f_stop - t0) / FPS * speed)
        s = max(-1e9, s)
        q = p0 + d * s
        if zf:
            q.z = zf(q.x, q.y)
        return q
    return P


def polyline(pts, t0, speed, zf=None, t_stop=None, hold=False):
    """a walk along a polyline from frame t0 at speed m/s (before t0: standing at the start; after the end: at the end)"""
    pts = [Vector(p) for p in pts]
    segs = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
    total = sum(s[2] for s in segs)

    def P(f):
        s = (f - t0) / FPS * speed
        if t_stop is not None:
            s = min(s, (t_stop - t0) / FPS * speed)
        if s <= 0:
            q = pts[0] + (pts[1] - pts[0]).normalized() * (0.0 if hold else s)
        else:
            s = min(s, total)
            for a, b, l_ in segs:
                if s <= l_:
                    q = a + (b - a) * (s / max(l_, 1e-6))
                    break
                s -= l_
            else:
                q = pts[-1].copy()
        q = q.copy()
        if zf:
            q.z = zf(q.x, q.y)
        return q
    return P


def at(x, y, z=0.0):
    p = Vector((x, y, z))
    return lambda f: p


# =====================================================================================================================
# the people of each shot
def staff_pennant(nm, xf, col, two=None):
    """a 2.8 m staff with a plain swallow-tail pennant (no device), carried by an unseen bearer on the ramp: only the
    top of the staff and the pennant rise above the plain parapet; xf(f) -> the staff's x"""
    S = MB()
    S.cyl((0, 0, 0), (0, 0, 2.8), 0.022, 0.018, '#6a5440', n=5)
    S.cyl((0, 0, 2.8), (0, 0, 2.86), 0.03, 0.0, '#b39a5a', n=5)
    ob = S.build(nm, normals=True)
    pen = banner(nm + '_pen', (0.0, 0.0, 2.78), 0.5, 0.3, col, yaw=-150.0, tri=False, two=two, amp=0.18, speed=0.14)
    pen.parent = ob
    xs, ys, zs = [], [], []
    for f in KF:
        x = xf(f)
        xs.append(x); ys.append(-8.5); zs.append((ramp_z(x) if x < RX1 else 0.0) - 0.4)
    fkeys(ob, 'location', 0, xs, frames=KF)
    fkeys(ob, 'location', 1, ys, frames=KF)
    fkeys(ob, 'location', 2, zs, frames=KF)
    return ob


def ground_z(x, y):
    if y < -6.45 and x < RXL:
        return ramp_z(x)
    return 0.0


if CAMN == 'w1':
    b = BT
    figure('M1', 'marine00', [(0, ('pose', 'pd1', True))], at(-0.85, 4.2))
    figure('M2', 'marine00', [(0, ('pose', 'pa5', False))], at(-0.8, 1.8))
    figure('M3', 'marine00', [(0, ('pose', 'pd2', False))], at(0.95, -0.9))
    figure('M4', 'marine00', [(0, ('pose', 'pa3', True))], at(0.95, -2.5))
    figure('M5', 'marine00', [(0, ('pose', 's180', False)), (b['boxers'] - 2, ('pose', 'pb2', False)), (166, ('pose', 's180', False))],
           at(-1.5, -4.2), breath=(0.006, 3.3, 0.4))
    figure('M6', 'marine00', [(0, ('walk', None, 'auto', 0.0))], lane((-3.0, -5.0, 0.0), (-3.0, 20.0, 0.0), 0, 0.95))
    figure('M7', 'marine00', [(0, ('pose', 'pe1', False))], at(1.15, -5.1), breath=(0.007, 4.1, 1.0))
    figure('M8', 'marine00', [(0, ('pose', 'pf2', False))], at(-1.25, 2.95), breath=(0.005, 2.7, 2.2))
elif CAMN == 'w2':
    figure('R', 'marine00', [(0, ('pose', 'pa4', False))], at(-6.25, -4.92), breath=(0.006, 3.6, 0.0), roll=(0.15, 6.0, 0.0))
elif CAMN == 'w3':
    b = BT
    ZR = -12.96
    figure('R1', 'marine00', [(0, ('pose', 's135', False)), (b['rescue'] - 14, ('pose', 'pb1', False))], at(-56.0, 17.0), breath=(0.006, 3.1, 0.3))
    figure('R2', 'marine00', [(0, ('pose', 's150', False)), (86, ('pose', 'pc1', False))], at(-56.0, 14.5), breath=(0.006, 3.8, 2.0))
    rc = random.Random(9)
    files = [45.6, 46.53, 47.47, 48.4]
    out_ = rc.sample(range(20), 3)
    for k in range(5):                  # the Sikhs lead: 5 ranks of 4, 1.3 m/s, in step by rank, three men a cell out
        for j, y in enumerate(files):
            # (round 2) each man 1-4 frames off his rank's step, and loose spacing
            ph = k / 6.0 + (1 / 6.0 if k * 4 + j in out_ else 0.0) + rc.choice((-1, 1)) * rc.uniform(1, 4) / (1.21 / 1.3 * FPS)
            figure(f'SK{k}{j}', 'sikh00', [(0, ('walk', None, 'auto', ph))],
                   lane((-38.0 - 1.6 * k + rc.uniform(-0.28, 0.28), y + rc.uniform(-0.16, 0.16), ZR), (200.0, y + rc.uniform(-0.3, 0.3), ZR), 24, 1.3))
    out_ = rc.sample(range(14), 2)
    for n_ in range(14):                # the British, marching behind them
        k, j = divmod(n_, 4)
        y = files[j] + 0.1
        ph = 0.5 + k / 6.0 + (1 / 6.0 if n_ in out_ else 0.0) + rc.choice((-1, 1)) * rc.uniform(1, 4) / (1.30 / 1.3 * FPS)
        figure(f'BR{n_}', 'brit00', [(0, ('walk', None, 'auto', ph))],
               lane((-47.5 - 1.6 * k + rc.uniform(-0.28, 0.28), y + rc.uniform(-0.16, 0.16), ZR), (200.0, y + rc.uniform(-0.3, 0.3), ZR), 24, 1.3))
    looks = {'JP1': 52, 'JP6': 63, 'RU2': 74}
    for n_ in range(8):                 # the Japanese, halted at ease (two look up at the wall)
        k, j = divmod(n_, 4)
        nm = f'JP{n_}'
        tl = [(0, ('pose', 's090', False))]
        if nm in looks:
            tl.append((looks[nm], ('pose', 's030', False)))
        figure(nm, 'jap00', tl, at(-56.4 - 2.1 * k + rc.uniform(-0.25, 0.25), files[j] + rc.uniform(-0.15, 0.15), ZR))
    for n_ in range(6):                 # the Russians, halted (one looks up, one shifts his weight)
        k, j = divmod(n_, 3)
        nm = f'RU{n_}'
        tl = [(0, ('pose', 's090', False))]
        if nm in looks:
            tl.append((looks[nm], ('pose', 's035', False)))
        x0_, y0_ = -60.3 - 1.7 * k + rc.uniform(-0.2, 0.2), 45.9 + j * 1.15 + rc.uniform(-0.1, 0.1)
        if nm == 'RU4':
            P_ = lambda f, x0_=x0_, y0_=y0_: Vector((x0_ + 0.04 * ease((f - 96) / 12.0), y0_, ZR))
        else:
            P_ = at(x0_, y0_, ZR)
        figure(nm, 'rus00', tl, P_)
    for n_ in range(8):                 # the Americans, in twos on the near lane, overtaking (1.4 m/s from behind the corner)
        k, j = divmod(n_, 2)
        y = 42.6 + 0.8 * j
        figure(f'US{n_}', 'marine00', [(0, ('walk', None, 'auto', 0.3 * j + k * 0.17))],
               lane((-62.0 - 1.7 * k + rc.uniform(-0.1, 0.1), y, ZR), (200.0, y, ZR), 40, 1.4))
else:
    b = BT
    figure('W1', 'marine00', [(0, ('walk', None, 'auto', 0.0))], lane((-24.0, -2.6, 0.0), (200.0, -2.6, 0.0), 24, 1.25))
    figure('W2', 'marine00', [(0, ('walk', None, 'auto', 0.5))], lane((-20.0, 1.4, 0.0), (200.0, 1.4, 0.0), 24, 1.2))
    for nm, fg, sp, ph in (('W3', 70, 1.2, 0.2), ('W4', 120, 1.15, 0.7), ('W5', 230, 1.2, 0.4), ('W6', 262, 1.2, 0.9)):
        pts = [(-46.0, -8.5, 0.0), (-18.0, -8.5, 0.0), (-15.5, -6.0, 0.0), (-12.6, -3.45, 0.0), (-8.0, -4.2, 0.0), (20.0, -4.2, 0.0)]
        t0 = fg - 28.0 / sp * FPS
        figure(nm, 'marine00', [(0, ('walk', None, 'auto', ph))], polyline(pts, t0, sp, zf=ground_z))
    # carried up the ramp by unseen bearers, stopping just short of the landing (the parapet always hides the staff's foot;
    # on the landing nothing would), and two more already planted in the traverse's top bags (seen at the logo frame)
    staff_pennant('staffA', lambda f: -19.4 - 1.2 * max(0.0, 110 - f) / FPS, '#8e3a30')
    staff_pennant('staffB', lambda f: -21.0 - 1.2 * max(0.0, 140 - f) / FPS, '#e0dccf', two='#4a5f86')
    for i, (y, c1, c2) in enumerate(((-4.3, '#a8483a', None), (-5.3, '#d8d2c2', '#3f5a80'))):
        S_ = MB()
        S_.cyl((-11.5, y, 1.1), (-11.5, y, 3.6), 0.022, 0.018, '#6a5440', n=5)
        S_.build(f'planted{i}', normals=True)
        banner(f'planted{i}_pen', (-11.5, y, 3.55), 0.5, 0.3, c1, yaw=-150.0, tri=False, two=c2, amp=0.18, speed=0.14)
    figure('B1', 'marine00', [(0, ('pose', 'pa5', False))], at(-0.85, 3.4))
    figure('B2', 'marine00', [(0, ('pose', 's000', False)), (100, ('pose', 'pc3', False))], at(-0.7, 1.15), breath=(0.006, 3.4, 0.5))
    figure('B4', 'marine00', [(0, ('pose', 's022', False)), (84, ('pose', 'pb3', False))], at(0.95, -2.9), breath=(0.006, 2.9, 1.7))
    figure('B5', 'marine00', [(0, ('pose', 's022', True))], at(-0.65, 4.7), breath=(0.007, 3.9, 2.9))
    figure('B3', 'marine00', [(0, ('pose', 's000', False)), (96, ('walk', None, 'auto', 0.0))], polyline([(-1.5, -1.5, 0.0), (-30.0, -1.5, 0.0)], 96, 1.1, hold=True))
    figure('NJ', 'jap00', [(0, ('pose', 's150', True))], at(-4.0, -5.0))
    figure('NS', 'sikh00', [(0, ('pose', 's150', False))], at(-4.9, -4.5))
    figure('NB', 'brit00', [(0, ('pose', 's145', True))], at(-5.7, -5.1))
    figure('NR', 'rus00', [(0, ('pose', 's035', False))], at(-6.4, -4.65))
    figure('NU', 'us_c9', [(0, ('pose', 'pe5', False))], at(-7.0, -5.25))
print('CH9 people', len(FIGS), 'cards', len(CARDS_ALL), round(time.time() - T0, 1), 's', flush=True)

# =====================================================================================================================
# light: three states of one set (spec 2.6). Sun azimuths in compass degrees (270 = west = +x).
def az_dir(az, alt):
    a, e = math.radians(az), math.radians(alt)
    return Vector((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


LOOKS = {
    'dusk': dict(az=275.0, alt=2.0, col='#ffb37a', energy=1.8, sky=[(0.0, '#5a6a8c'), (0.55, '#d98a6a'), (0.92, '#f2b272'), (1.0, '#ffd9a0')],
                 fillc='#7584ad', fill=1.15, hazec='#c98f78', haze=(45.0, 420.0, 0.62)),
    'gold': dict(az=250.0, alt=24.0, col='#ffd08a', energy=4.4, sky=[(0.0, '#9fb7c4'), (1.0, '#f0dcae')],
                 fillc='#8a8fb0', fill=0.5, hazec='#e8cf9a', haze=(70.0, 650.0, 0.5)),
    'last': dict(az=262.0, alt=7.0, col='#ffb866', energy=3.4, sky=[(0.0, '#8195ad'), (0.8, '#e9c493'), (1.0, '#f1c98c')],
                 fillc='#7d82a6', fill=0.55, hazec='#e6b47c', haze=(55.0, 520.0, 0.55)),
}
LK_ = LOOKS[LOOKN]
sun = bpy.data.objects['sun']
to_sun = az_dir(LK_['az'], LK_['alt'])
sun.rotation_euler = (-to_sun).to_track_quat('-Z', 'Y').to_euler()
sun.data.energy, sun.data.color, sun.data.angle = LK_['energy'], lin(LK_['col'])[:3], math.radians(1.2)
sun.data.shadow_cascade_max_distance = {'w1': 120, 'w2': 110, 'w3': 160, 'w4': 140}[CAMN]
sun.data.shadow_cascade_count = 4
sun.data.shadow_cascade_exponent = 0.75
# the horizon's height in the frame sets where the sky ramp's warm stops fall (the ramp runs top -> bottom of frame)
hz = project(CAMPOS[NK // 2] + (CAM[NK // 2][1] - CAMPOS[NK // 2]).to_2d().normalized().to_3d() * 5000.0, NK // 2)[1]
hz = min(0.95, max(0.08, hz))
wr = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp
while len(wr.elements) > 1:
    wr.elements.remove(wr.elements[-1])
for i, (pos, col) in enumerate(LK_['sky']):
    e_ = wr.elements[0] if i == 0 else wr.elements.new(min(0.999, pos * hz))
    e_.position = min(0.999, pos * hz) if i else 0.0
    e_.color = lin(col)
# the glow on the horizon behind the Qianmen (dusk: the sun is just down), the sun's disc in haze (last), a soft halo
if LOOKN == 'dusk':
    gm = grad_mat('glow', '#ffd9a0', 1.6, 0.9, power=1.4)
    gd = az_dir(275.0, 0.0)
    quad('glow', CAMPOS[0] + gd * 2400.0 + Vector((0, 0, 30.0)), Vector((gd.y, -gd.x, 0)), (0, 0, 1), 2600.0, 700.0, gm)
    gm2 = grad_mat('glow2', '#ffb37a', 1.2, 0.55, power=1.0)
    quad('glow2', CAMPOS[0] + gd * 2500.0 + Vector((0, 0, 90.0)), Vector((gd.y, -gd.x, 0)), (0, 0, 1), 4800.0, 1100.0, gm2)
elif LOOKN == 'last':
    sd = az_dir(262.0, 7.0)
    c_ = CAMPOS[24] + sd * 2400.0
    rgt = Vector((sd.y, -sd.x, 0)).normalized()
    upv = rgt.cross(sd).normalized()
    quad('sun_disc', c_, rgt, upv, 44.0, 44.0, grad_mat('sundisc', '#fff1cc', 6.0, 1.0, power=0.12))
    quad('sun_halo', c_ + sd * 10.0, rgt, upv, 520.0, 520.0, grad_mat('sunhalo', '#ffd08a', 1.6, 0.6, power=2.2))
LKM = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LKM)
RULES = {}
for c in ('#8e3a30', '#e0dccf', '#4a5f86', '#c2a24a', '#d6d0c0', '#d8d4c8', '#3a4a78', '#b03a32', '#e0dcd0', '#3a6a4a',
          '#ffcf7a', '#26262a', '#2e2c2c', '#3d4450', '#c4b48f', '#b8a883') + GRASS + LEAF + SACK:
    RULES[c] = (0.0, 1.0, None, 1.0)
for c in (ROOF, ROOF_D, RIDGE, '#6c7275', '#5c6265'):
    RULES[c] = (0.04, 0.5, None, 1.0)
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
ee.shadow_cube_size = '1024'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '24'))
ee.use_bloom = LOOKN != 'gold'
ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = 1.1, 0.05, 6.0

# ================================================================ the camera (rig + aim empty, keyed every frame)
cam, aim = sc.camera, bpy.data.objects['target']
for ob in (cam, aim):
    ob.animation_data_clear()
cam.constraints.clear()
rig = empty('cam_rig', (0, 0, 0))
cam.parent = rig
cam.location, cam.rotation_euler = (0, 0, 0), (0, 0, 0)
tt = rig.constraints.new('TRACK_TO')
tt.target, tt.track_axis, tt.up_axis = aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
cam.data.clip_start, cam.data.clip_end = 0.08, 9000.0
cam.data.sensor_fit, cam.data.sensor_width = 'HORIZONTAL', 36.0
cam.data.shift_y = SHIFT_Y
cam.data.dof.use_dof = True
cam.data.dof.focus_object = None
cam.data.dof.aperture_fstop = float(os.environ.get('FSTOP', FSTOP))
for i in range(3):
    fkeys(rig, 'location', i, [CAM[f][0][i] for f in range(NK)], interp='LINEAR', squeeze=False)
    fkeys(aim, 'location', i, [CAM[f][1][i] for f in range(NK)], interp='LINEAR', squeeze=False)
fkeys(cam.data, 'lens', 0, [CAM[f][2] for f in range(NK)], interp='LINEAR', squeeze=False)
# focus: W1 the barricade; W2 the Marine, racked to the legation roofs on "walled"; W3 the Sikhs on the road; W4 deep
foc = []
for f in range(NK):
    p = CAM[f][0]
    if CAMN == 'w1':
        d_ = (Vector((0.0, 0.0, 0.9)) - p).length
    elif CAMN == 'w2':
        dm = (Vector((-6.25, -4.92, 0.7)) - p).length
        dr = (Vector((-2.0, -26.0, -6.0)) - p).length
        u = smoother((f - (BT['walled'] - 17)) / 22.0)
        d_ = math.exp(math.log(dm) + (math.log(dr) - math.log(dm)) * u)
    elif CAMN == 'w3':
        d_ = (Vector((-40.0, 47.0, -12.0)) - p).length
    else:
        d_ = 25.0
    foc.append(d_)
fkeys(cam.data, 'dof.focus_distance', 0, foc, interp='LINEAR', squeeze=False)
sc.render.use_motion_blur = not os.environ.get('NOMB')
sc.eevee.motion_blur_shutter = 0.5
sc.eevee.motion_blur_position = 'CENTER'

# ================================================================ checks printed to the log
if CAMN == 'w4':
    for pt in ((500.0, 6.0, 0.0), (-24.2, 6.0, 0.0), (-28.45, -6.0, 0.0)):
        print('CH9 T0 projection', pt, tuple(round(v, 4) for v in project(pt, 24)), flush=True)
    print('CH9 T0 vanishing point (1e6, -1.09, 1.44)', tuple(round(v, 4) for v in project((1e6, -1.09, 1.44), 24)), flush=True)
    for nm_, pts_ in (('barricade S end', [(0.0, 6.0, 1.3)]), ('barricade N end', [(2.6, -6.0, 1.3)]),
                      ('qianmen', [(QX - 20.5, -10.5, 28.0), (QX - 20.5, 10.5, 0.5)]), ('archery', [(350.0, 95.0, 30.0), (350.0, 115.0, 0.0)]),
                      ('ramp gap', [(-18.0, -6.45, 0.9), (-12.0, -6.45, 0.9)]), ('traverse', [(-12.0, -3.8, 1.6), (-12.0, -6.0, 1.6)])):
        print('CH9 T0', nm_, [tuple(round(v, 3) for v in project(p_, 24)) for p_ in pts_], flush=True)
    for nm_ in FIGS:
        name, obs, plan, path = FIGS[nm_]
        p_ = path(24)
        print('CH9 T0 fig', nm_, tuple(round(v, 3) for v in project(p_, 24)), tuple(round(v, 3) for v in project(p_ + Vector((0, 0, 1.7)), 24)), flush=True)
    for f in (0, 24, 48, 49, 60, 120, 192, 239):
        print('CH9 W4 cam x', f, round(CAM[min(f, NK - 1)][0].x, 3), flush=True)

# ================================================================ render
W_, H_ = (int(v) for v in os.environ.get('PX', '1920x1080').split('x'))
sc.render.resolution_x, sc.render.resolution_y = W_, H_
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
if MODE == 'still':
    jobs = [(FRAME, os.path.join(OUT, f'ch9_{CAMN}_f{FRAME:03d}.png'))]
else:
    d_ = os.path.join(OUT, CAMN + ('_locked' if LOCKED else ''))
    os.makedirs(d_, exist_ok=True)
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(0, N, int(os.environ.get('STEP', '1')))
    jobs = [(f, os.path.join(d_, f'{f:04d}.png')) for f in FR]
print('CH9 built:', CAMN, LOOKN, MODE, 'frames', N, 'objects', len(bpy.data.objects), 'cards', len(CARDS_ALL),
      'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'build s', round(time.time() - T0, 1), flush=True)
for f, path in jobs:
    if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t, 2), flush=True)
