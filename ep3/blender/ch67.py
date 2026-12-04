# Ep 3 ch 6-7 (scenes/ch67_SHOTS.md): Faneuil Hall, Boston, June 15, 1898 (B1-B2); the Senate chamber in the January
# debate and at the treaty vote, Feb 6, 1899 (S1-S4, the Ep 1 room re-dressed); Santa Mesa at night, Feb 4, 1899 (N1-N6).
# One object carries the three sets: a generic anti-imperialist leaflet (not the dated 1899 Address, FACTS A4).
#
#   blender -b --python render/utf8.py --python render/cards_hook.py --python ep3/blender/ch67.py -- <out_dir> [scale%] [mode]
#   (Blender 4.1, EEVEE legacy; CARDS=1 swaps the kit people for the flat cards)
#   mode (or $MODE): still (default)  one frame of $CAM -> <out_dir>/ch67_<cam>_f<frame>.png ($FRAME, or FRAME=last)
#                    move             the whole move -> <out_dir>/<cam>/0000.png ... (resumable; FORCE=1 redoes)
#   CAM   b1  Faneuil Hall from the back of the floor: seated hats, Doric columns, galleries, bunting, the Healy painting,
#             the speaker small on the stage; 35 mm push down the centre aisle 1.2 m
#         b2  the leaflet passed along a row (A -> B -> C, the woman unfolds it); 50 mm lateral track right 1.5 m
#         s1  the Senate in the January open debate, galleries packed; a senator speaking; 28 mm drift left along the rail
#             ending on the leaflet a spectator's hand rests on the rail (rack floor -> rail) (S1+S2)
#         s3  the vote: doors shut, galleries empty, senators rising for the roll; the leaflet forgotten on the rail lifts,
#             slips, falls through the chamber and covers the lens: black (S3+S4)
#         n1  the post at night: lantern up out of the black; bamboo fence, sandbag breastwork, Grayson on guard, two soft
#             comrades; paddies, banana, a blockhouse black against Manila's glow; 35 mm push in and right
#         n2  over Grayson's shoulder up the road: four small Filipino soldiers out of the dark; 85 mm
#         n3  Grayson in profile calls out; the figures soft beyond (placed for this angle); 50 mm drift left
#         n4  high behind the post: one black-powder flash and a white smoke cloud; cut 8 frames after; 28 mm locked off
#         n5  the line: very wide and high, the post's lantern a point, far flashes rippling left to right; 24 mm crane
#             up and back, easing to a near-stop (N5+N6)
#   environment: FRAME, FRAMES=a,b,c, STEP=n, FORCE=1, PX=1920x1080, SAMPLES, NOMB=1, FSTOP
#
# Layouts (metres, z up). FH: the Great Hall floor x +-11, the back wall y -1.5, the stage end wall y 31 (west in the real
#   hall); side galleries x +-7.4..11 at z 4.4 on Doric columns, Ionic columns above to the ceiling at 11.2; the stage y 27..31.
#   Audience rows y = 2.0 + 0.95 k. SE: the Ep 1 room (ep3/blender/senate_set.py, copied): floor x +-10, y -8..8, dais north,
#   gallery parapet cap top z 6.25; the camera in the south-east gallery corner. SM: the road runs north (+y) from the post
#   at the origin; Grayson at (-1.0, 0.3), the breastwork in front of him, the lantern post at its east end, the bamboo
#   fence along x -2.6; Manila's glow to the west-north-west; the Filipino lines north, the far line y 500..1200.
# Timing: ep3/blender/ch67_edit.py. Log: ep3/blender/NOTES_ch67.md.
import bpy, bmesh, math, os, sys, random, time, zlib, json
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep3_preview', 'ch67'))
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE') or (argv[2] if len(argv) > 2 else 'still')
CAMN = os.environ.get('CAM', 'b1')
SET = {'b': 'fh', 's': 'se', 'n': 'sm'}[CAMN[0]]
DEBATE = CAMN == 's1'
EP1 = os.path.join(ROOT, 'ep1', 'blender')
EP2 = os.path.join(ROOT, 'ep2', 'blender')
KIT = os.path.join(ROOT, 'tests', 'blender_church')
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')

# ---- the kit (as ch45.py): helpers, light, sky and compositor from the church scene, the people library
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
box, prism, mesh_from, ico, cyl, empty, mat, lin = (CG[k] for k in ('box', 'prism', 'mesh_from', 'ico', 'cyl', 'empty', 'mat', 'lin'))
person, stand = PG['person'], PG['stand']
P = PG
CP = {'__name__': 'card_poses'}
exec(compile(open(os.path.join(EP2, 'card_poses.py'), encoding='utf-8').read(), os.path.join(EP2, 'card_poses.py'), 'exec'), CP)
POSE = CP['POSE']
ED = {'__name__': 'ch67_edit'}
exec(compile(open(os.path.join(HERE, 'ch67_edit.py'), encoding='utf-8').read(), os.path.join(HERE, 'ch67_edit.py'), 'exec'), ED)
BT = ED['BEATS'][CAMN]
# Santa Mesa: the footpath the four come down in N2 from the north-west (joins the road's west edge at SJ, heading SD:
# ~42 deg off the N2 lens line, so they cross the frame left to right on the 3/4 front kit)
SJ, SD = Vector((-0.3, 19.3)), Vector((0.70, -0.713)).normalized()
WL = {'__name__': 'walk_lock'}                                  # stride-locked walk cycles (FIXES_V2 #15), installed last
exec(compile(open(os.path.join(HERE, 'walk_lock.py'), encoding='utf-8').read(), os.path.join(HERE, 'walk_lock.py'), 'exec'), WL)

sc = bpy.context.scene
KEEP = {'sun', 'cam', 'target', 'Human Armature', 'Human_Mesh'}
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
F_ = lambda t: int(round(t * FPS))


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


def emat(name, col, s=1.0, alpha=None):
    """a flat emissive material (lamps, glass, flashes, stars); alpha < 1 blends it"""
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
    m.shadow_method = 'NONE'
    return m


def grad_mat(name, col, s, alpha, power=1.6, radial=True):
    """an emissive soft glow / light shaft: alpha falls off from the centre (radial) or along v (a beam)"""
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
    else:                                           # a beam: bright at v = 1 (the window), fading to v = 0; soft sides
        sx = nt.nodes.new('ShaderNodeMath'); sx.operation = 'PINGPONG'; sx.inputs[1].default_value = 0.5
        nt.links.new(sep.outputs[0], sx.inputs[0])
        sx2 = nt.nodes.new('ShaderNodeMath'); sx2.operation = 'MULTIPLY'; sx2.inputs[1].default_value = 2.0
        nt.links.new(sx.outputs[0], sx2.inputs[0])
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        nt.links.new(sx2.outputs[0], mu.inputs[0]); nt.links.new(sep.outputs[1], mu.inputs[1])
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
    m['al_node'] = al.name
    return m


def quad(name, c, right, up, w, h, m, uv=True):
    """a flat rectangle centred at c spanned by the unit vectors right/up"""
    c, right, up = Vector(c), Vector(right).normalized(), Vector(up).normalized()
    vs = [c - right * w / 2 - up * h / 2, c + right * w / 2 - up * h / 2, c + right * w / 2 + up * h / 2, c - right * w / 2 + up * h / 2]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], [(0, 1, 2, 3)])
    if uv:
        ul = me.uv_layers.new()
        for i, l in enumerate(me.loops):
            ul.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


ALL = []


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

    def gable(s, x0, y0, x1, y1, z0, h, col, over=0.3):
        x0, x1, y0, y1 = x0 - over, x1 + over, y0 - over, y1 + over
        yc = (y0 + y1) / 2
        vs = [(x0, y0, z0), (x1, y0, z0), (x1, yc, z0 + h), (x0, yc, z0 + h), (x0, y1, z0), (x1, y1, z0)]
        s.poly(vs, [(0, 1, 2, 3), (3, 2, 5, 4)], col)
        s.poly([(x0 + over, y0 + over, z0), (x0 + over, y1 - over, z0), (x0 + over, yc, z0 + h - over * 0.6)], [(0, 1, 2)], col)
        s.poly([(x1 - over, y0 + over, z0), (x1 - over, y1 - over, z0), (x1 - over, yc, z0 + h - over * 0.6)], [(0, 1, 2)], col)

    def build(s, name, smooth=False, normals=False, parent=None):
        if not s.f:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        me.validate()
        for c in s.cols:
            me.materials.append(mat(c) if isinstance(c, str) else c)
        for p, mi in zip(me.polygons, s.m):
            p.material_index = mi
            p.use_smooth = smooth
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

    def add(s, loc, r, sq=(1, 1, 1), seed=0, sub=1, jit=0.15, yaw=0.0):
        r_ = random.Random(seed)
        R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        for v in bmesh.ops.create_icosphere(s.bm, subdivisions=sub, radius=r)['verts']:
            d = Vector((v.co.x * sq[0] * (1 + r_.uniform(-jit, jit)), v.co.y * sq[1] * (1 + r_.uniform(-jit, jit)), v.co.z * sq[2] * (1 + r_.uniform(-jit, jit))))
            v.co = Vector(loc) + R_ @ d
        s.n += 1

    def build(s, name, col):
        if not s.n:
            s.bm.free()
            return None
        ob = CG['obj_from_bm'](name, s.bm, col)
        ALL.append(ob)
        return ob


# ---- life and fx kits
L = {'__name__': 'life'}
exec(compile(open(os.path.join(EP2, 'life.py'), encoding='utf-8').read(), os.path.join(EP2, 'life.py'), 'exec'), L)
L['setup'](sc, FPS, NK, empty=empty, ico=ico, cyl=cyl, mesh_from=mesh_from)
FXG = {'sc': sc, 'lin': lin, '__name__': 'fx'}
exec(compile(open(os.path.join(EP1, 'fx.py'), encoding='utf-8').read(), os.path.join(EP1, 'fx.py'), 'exec'), FXG)


def smoke_mat(name='smoke', light='#e8e4dc', shadow='#9a968f', alpha=0.4):
    return FXG['soft_mat'](name, light, shadow, alpha=alpha, shadows=False)


class Puff:
    """a one-off smoke puff: born at t0, swelling to r1 over `grow` s while drifting, fading over `life` s"""
    def __init__(s, name, base, m, t0, r1, drift=(0, 0, 0), life=4.0, grow=1.2, n=4, seed=0, rise=0.0, spread=0.6):
        r_ = random.Random(seed)
        s.obs = []
        for k in range(n):
            bm = bmesh.new()
            FXG['_ball'](bm, (0, 0, 0), 1.0, (1.0, 1.0, 0.85), r_, 2)
            ob = FXG['_obj'](f'{name}{k}', bm, m)
            off = Vector((r_.uniform(-spread, spread), r_.uniform(-spread, spread), r_.uniform(-0.2, 0.5))) * r1
            sz = r_.uniform(0.55, 0.9)
            for f in range(NK):
                t = f / FPS - t0
                if t < 0:
                    ob.location, ob.scale, ob.color = Vector(base), (0.001,) * 3, (1, 1, 1, 0)
                else:
                    g = 1 - (1 - min(1.0, t / grow)) ** 3
                    ob.location = Vector(base) + off * g + Vector(drift) * t + Vector((0, 0, rise * g))
                    r = r1 * sz * (0.15 + 0.85 * g) * (1 + 0.15 * t / life)
                    ob.scale = (r, r, r * 0.85)
                    ob.color = (1, 1, 1, max(0.0, 1 - max(0.0, t - grow * 0.5) / life) ** 1.4)
                for p in ('location', 'scale', 'color'):
                    ob.keyframe_insert(p, frame=f)
            s.obs.append(ob)


# ---- the people kit (only where a card must turn, walk or take a pose through the hook: the Santa Mesa soldiers, a
# walker in the Senate); the crowds are static cards made here (below), facing the shot's camera
C_ = P['COSTUMES']
C_['grayson99'] = dict(coat='#2c3552', skin='#c99a74', hair='#2a2420', legs='#8fa3b8', shoes='#4a3a2a', parts=[])
C_['us_vol99'] = dict(coat='#2c3552', skin='#c99a74', hair='#2a2420', legs='#8fa3b8', shoes='#4a3a2a', parts=[])
C_['ph99_sol'] = dict(coat='#c9cdd2', skin='#a87a55', hair='#1f1a18', legs='#c9cdd2', shoes='#a87a55', parts=[])
C_['nyc_gent'] = dict(coat='#2b2824', skin='#d9b38f', hair='#5b4330', legs='#3a3631', shoes='#1d1b18', parts=[])
C_['nyc_clerk'] = dict(coat='#3a3631', skin='#d9b38f', hair='#5b4330', legs='#3a3631', shoes='#1d1b18', parts=[])
PEOPLE = []


def stander(name, costume, x, y, face, k=0.0, z=0.0, size=1.0):
    root, arm = person(name, costume, (x, y, z), -face)
    s_ = size
    root.scale = tuple(v * s_ for v in root.scale)
    stand(arm, max(NK, 2), pose=None, k=k)
    PEOPLE.append((name, root, arm))
    return root


def walker(name, costume, path, t0, speed, phase=0, size=1.0):
    pts = [Vector(p) if len(p) == 3 else Vector((p[0], p[1], 0.0)) for p in path]
    d = pts[1] - pts[0]
    root = stander(name, costume, pts[0].x, pts[0].y, math.degrees(math.atan2(d.x, d.y)), k=phase, size=size, z=pts[0].z)
    segs = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
    total = sum(s[2] for s in segs)
    for f in range(NK):
        s = min(total, max(0.0, (f / FPS - t0) * speed))
        for a, b, l_ in segs:
            if s <= l_:
                root.location = a + (b - a) * (s / max(l_, 1e-6))
                break
            s -= l_
        else:
            root.location = pts[-1]
        root.keyframe_insert('location', frame=f)
    return root


def life(name, breath=None, roll=None, beats=None, **kw):
    r_ = random.Random(zlib.crc32(name.encode()))
    rule = POSE.setdefault(name, {})
    rule['breath'] = breath or (r_.uniform(0.005, 0.01), r_.uniform(3.4, 5.0), r_.uniform(0, 6.28))
    if roll is not False:
        rule['roll'] = roll or (r_.uniform(0.3, 0.8), r_.uniform(4.5, 7.5), r_.uniform(0, 6.28))
    if beats:
        rule['beats'] = beats
    rule.update(kw)
    return rule


def face_to(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, ty - y))


# ---- static cards: the crowds (hundreds of seated and standing people who never walk). The same flat look as the hook's
# cards (base colour + a little emission, alpha cut-out), the drawing picked from the set's own signed bearing table for
# the shot's camera, and turned to face it. A card can change drawing on cue (a head turning, a man standing up).
_SETS, _CMAT = {}, {}
CARDS_ALL = []


def sset(name):
    if name not in _SETS:
        d = os.path.join(SPR, 'c_' + name)
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
        _SETS[name] = (d, st, cells)
    return _SETS[name]


def pick(name, facing_deg, foot, campt, group=None):
    """the drawing (cell, flip) for a figure facing `facing_deg` (0 = +y) at foot, seen from campt"""
    d, st, cells = sset(name)
    tab = st['pose_bearings'][group] if group else st.get('turn')
    f = Vector((math.sin(math.radians(facing_deg)), math.cos(math.radians(facing_deg))))
    cc = (Vector(campt).to_2d() - Vector(foot).to_2d()).normalized()
    a = math.degrees(math.atan2(f.x * cc.y - f.y * cc.x, f.dot(cc)))
    best = min(tab, key=lambda t: abs((a - t[0] + 180) % 360 - 180))
    return best[1], bool(best[2])


EMIT_CARD = 0.45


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
        em.inputs['Strength'].default_value = EMIT_CARD
        add = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(b.outputs['BSDF'], add.inputs[0])
        nt.links.new(em.outputs['Emission'], add.inputs[1])
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mix = nt.nodes.new('ShaderNodeMixShader')
        oi = nt.nodes.new('ShaderNodeObjectInfo')                  # round 2: the object's colour alpha = the crossfade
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


def scard(nm, name, cell, flip, foot, campt, height=1.7, size=1.0, breath=None, shadow=True):
    """one static card standing at foot (its bottom edge), turned to face campt"""
    m, asp = card_mat(name, cell)
    h = card_h(name, cell, height) * size
    w = h * asp
    me = bpy.data.meshes.new(nm)
    me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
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


def show_between(ob, t0, t1):
    """visible only on frames f with t0 <= f/FPS < t1 (stepped)"""
    f0 = max(0, math.ceil(t0 * FPS - 1e-6)) if t0 > -1e8 else 0
    f1 = max(0, math.ceil(t1 * FPS - 1e-6)) if t1 < 1e8 else 10 ** 6
    for f in sorted({0, f0, min(f1, NK + 1), NK + 1}):
        vis = f0 <= f < f1
        ob.hide_render = not vis
        ob.hide_viewport = not vis
        ob.keyframe_insert('hide_render', frame=f)
        ob.keyframe_insert('hide_viewport', frame=f)
    _const(ob)


def scard_seq(nm, states, foot, campt, height=1.7, size=1.0, breath=None):
    """a card that changes drawing on cue: states [(t0, set, cell, flip), ...] in time order"""
    obs = []
    for i, (t0, name, cell, flip) in enumerate(states):
        t1 = states[i + 1][0] if i + 1 < len(states) else 1e9
        ob = scard(f'{nm}_{i}', name, cell, flip, foot, campt, height, size, breath)
        if len(states) > 1:
            show_between(ob, t0 if i else -1e9, t1)
        obs.append(ob)
    return obs


# ---- round 2: drawn hands and crossfading cards. A seated set's set.json carries 'hand' (the px of each drawn hand per
# cell, ep3/tools/leaflet_hands.py) and 'chair_x' (the chair's px: every cell of one person is placed so the chair sits
# on the same spot, so a pose change never shifts the seat).
def card_right(foot, campt):
    to_c = Vector(campt) - Vector(foot)
    yaw = math.atan2(to_c.y, to_c.x) + math.pi / 2
    return Vector((math.cos(yaw), math.sin(yaw), 0.0)), yaw


def cellgeo(name, cell, height, size):
    d, st, cells = sset(name)
    W, H = cells[cell]['w'], cells[cell]['h']
    s = card_h(name, cell, height) * size / H
    return W, H, s, st.get('chair_x', {}).get(cell, W / 2)


def anchored(name, cell, flip, foot, campt, height, size):
    """where the card goes so its chair (or its centre, for a standing cell) sits at foot"""
    W, H, s, cx = cellgeo(name, cell, height, size)
    right, _ = card_right(foot, campt)
    return Vector(foot) - right * (-1 if flip else 1) * (cx - W / 2) * s


def hand_world(name, cell, flip, foot, campt, height, size):
    """the world points of the drawn hands of a cell (the card anchored by its chair at foot)"""
    W, H, s, cx = cellgeo(name, cell, height, size)
    right, _ = card_right(foot, campt)
    sg = -1 if flip else 1
    return [Vector(foot) + right * sg * (px - cx) * s + Vector((0, 0, (H - py) * s)) for px, py in sset(name)[1]['hand'][cell]]


def hero(nm, foot, campt, states, height=1.7, size=1.0, off=None, breath=None, xf=2):
    """a person whose drawing changes on cue with a 2-frame crossfade. states [(t0, set, cell, flip), ...] (the first t0
    is ignored); off(t) -> Vector added to the card (anticipation, dips), evaluated on twos. Returns {key: object}."""
    foot = Vector(foot)
    obs, order = {}, []
    for (_, name, cell, flip) in states:
        k = (name, cell, flip)
        if k not in obs:
            ob = scard(f'{nm}_{len(obs)}', name, cell, flip, foot, campt, height, size, None)
            ob.location = anchored(name, cell, flip, foot, campt, height, size)
            ob['base'] = tuple(ob.location)
            obs[k] = ob
            order.append(k)
    fwd = (foot - Vector(campt)).to_2d().normalized().to_3d()
    amp, per, ph = breath or (0, 1, 0)
    starts = [F_(s[0]) for s in states]
    for f in range(NK):
        i = max([j for j in range(len(states)) if starts[j] <= f] or [0])
        if f < starts[0]:
            i = 0
        cur = (states[i][1], states[i][2], states[i][3])
        prev = (states[i - 1][1], states[i - 1][2], states[i - 1][3]) if i > 0 else None
        k_ = f - starts[i]
        o_ = off(TQ[f]) if off else Vector()
        for key, ob in obs.items():
            a = 0.0
            if key == cur:
                a = 1.0 if (i == 0 or xf <= 1) else min(1.0, (k_ + 1) / xf)
            elif key == prev and i > 0 and k_ < xf and prev != cur:
                a = 1.0 if xf <= 2 and k_ == 0 else max(0.0, 1.0 - k_ / xf)
            ob.color = (1, 1, 1, a)
            ob.hide_render = a <= 0.0
            # the incoming drawing a hair nearer the lens (two coplanar hashed cards)
            ob.location = Vector(ob['base']) + o_ - fwd * (0.002 if key == cur else 0.0)
            sx = -1 if key[2] else 1
            ob.scale = (sx, 1, 1 + amp * math.sin(2 * math.pi * TQ[f] / per + ph))
            for p_ in ('color', 'hide_render', 'location', 'scale'):
                ob.keyframe_insert(p_, frame=f)
    for ob in obs.values():
        _const(ob)
    return obs


def state_at(states, t):
    """the (set, cell, flip) of a state list at time t, and the time it started"""
    i = max([j for j in range(len(states)) if states[j][0] <= t] or [0])
    return states[i][1:], (states[i][0] if i else -1e9), (states[i - 1][1:] if i else None)


# ---- the leaflet (the transition object): a generic anti-imperialist leaflet, the same design in Boston and the Senate
# (FACTS A4: not the Address of Feb 10, 1899). Cream folio, a black title block of illegible type, a small woodcut flag,
# two columns of grey type; the back plain with faint show-through. Drawn here into an image (no lettering).
def leaflet_images():
    W, H = 320, 420
    rr_ = random.Random(67)
    base = np.array([0.91, 0.87, 0.77, 1.0])
    a = np.ones((H, W, 4)) * base
    yy, xx = np.mgrid[0:H, 0:W]
    a[..., :3] *= (1 - 0.05 * ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2))[..., None]
    back = a.copy()

    def blk(img, x0, y0, x1, y1, c):
        img[H - y1:H - y0, x0:x1, :3] = c
    ink = (0.13, 0.12, 0.11)
    blk(a, 22, 18, W - 22, 92, ink)                           # the title block (reversed: cream "letters" in black)
    for row in range(2):
        x = 34
        while x < W - 40:
            wl = rr_.randint(8, 30)
            blk(a, x, 34 + row * 30, min(W - 34, x + wl), 50 + row * 30, (0.86, 0.82, 0.72))
            x += wl + rr_.randint(6, 12)
    blk(a, 22, 100, W - 22, 104, ink)
    # the woodcut flag, small, centred
    fx0, fy0, fw, fh = W // 2 - 34, 116, 68, 42
    for k in range(7):
        blk(a, fx0, fy0 + k * 6, fx0 + fw, fy0 + k * 6 + 3, ink)
    blk(a, fx0, fy0 + fh - 22, fx0 + 28, fy0 + fh, ink)
    blk(a, fx0 - 4, fy0 - 6, fx0 - 2, fy0 + fh, ink)
    # two columns of type
    for col in range(2):
        cx0 = 24 + col * (W // 2 - 10)
        cx1 = cx0 + W // 2 - 34
        y = 174
        while y < H - 30:
            if rr_.random() < 0.12:
                y += 10
                continue
            x = cx0
            while x < cx1:
                wl = rr_.randint(6, 26)
                blk(a, x, y, min(cx1, x + wl), y + 5, (0.38, 0.36, 0.33))
                x += wl + 4
            y += 10
    blk(back, 22, 18, W - 22, 92, (0.84, 0.80, 0.70))
    imgs = []
    for nm, arr in (('leaflet_front', a), ('leaflet_back', back)):
        im = bpy.data.images.new(nm, W, H, alpha=True)
        im.pixels = arr.astype(np.float32).ravel().tolist()
        im.pack()
        imgs.append(im)
    return imgs


def leaflet_mat(img, name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    dk = nt.nodes.new('ShaderNodeValue')
    dk.name = 'dark'
    dk.outputs[0].default_value = 1.0
    mu = nt.nodes.new('ShaderNodeMixRGB')
    mu.blend_type = 'MULTIPLY'
    mu.inputs['Fac'].default_value = 1.0
    nt.links.new(t.outputs['Color'], mu.inputs[1])
    cm = nt.nodes.new('ShaderNodeCombineColor')
    for i in range(3):
        nt.links.new(dk.outputs[0], cm.inputs[i])
    nt.links.new(cm.outputs[0], mu.inputs[2])
    nt.links.new(mu.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.95
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs:
            b.inputs[k].default_value = 0.1
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(mu.outputs[0], em.inputs['Color'])
    em.inputs['Strength'].default_value = 0.12
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(b.outputs['BSDF'], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    if 'Subsurface Weight' in b.inputs:
        pass
    m.use_backface_culling = True
    return m


LEAF_W, LEAF_H = 0.21, 0.28


def leaflet(name, fold=False):
    """the leaflet as an empty (origin at the sheet's centre, the sheet in its local XY plane, the front facing +z).
    fold=True: two halves hinged on the local y axis (returns (root, left_hinge, right_hinge)) for the unfolding"""
    imf, imb = LEAF_IMGS
    mf, mbk = leaflet_mat(imf, name + '_mf'), leaflet_mat(imb, name + '_mb')
    LEAF_MATS.extend([mf, mbk])
    root = empty(name, (0, 0, 0))

    def half(nm, u0, u1, parent, xoff):
        w2, h2 = LEAF_W / 2, LEAF_H / 2
        xs = (-w2 + u0 * LEAF_W - xoff, -w2 + u1 * LEAF_W - xoff)
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.new()
        for z, m_i, rev in ((0.0004, 0, False), (-0.0004, 1, True)):
            vs = [bm.verts.new((x, y, z)) for x, y in ((xs[0], -h2), (xs[1], -h2), (xs[1], h2), (xs[0], h2))]
            fc = bm.faces.new(vs[::-1] if rev else vs)
            fc.material_index = m_i
            uvs = ((u0, 0), (u1, 0), (u1, 1), (u0, 1))
            for l in fc.loops:
                i = vs.index(l.vert)
                u, v = uvs[i]
                l[uvl].uv = (1 - u, v) if rev else (u, v)
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mf)
        me.materials.append(mbk)
        ob = bpy.data.objects.new(nm, me)
        sc.collection.objects.link(ob)
        ob.parent = parent
        return ob
    if not fold:
        half(name + '_sheet', 0.0, 1.0, root, 0.0)
        return root
    hl = empty(name + '_hl', (0, 0, 0), root)
    hr = empty(name + '_hr', (0, 0, 0), root)
    half(name + '_l', 0.0, 0.5, hl, 0.0)
    half(name + '_r', 0.5, 1.0, hr, 0.0)
    return root, hl, hr


LEAF_MATS = []
LEAF_IMGS = leaflet_images()


def leaf_dark(t_dark):
    """darken every leaflet material to black over the frames listed in t_dark [(frame, value), ...]"""
    for m in LEAF_MATS:
        v = m.node_tree.nodes['dark'].outputs[0]
        for f, val in t_dark:
            v.default_value = val
            v.keyframe_insert('default_value', frame=f)


SHOTS, FOCUS, FSTOP = {}, {}, {}
CUSTOM = {}                                                     # cam -> per-frame (pos, aim, lens) list, overrides SHOTS
EMIT = None                                                     # card emission override for the hook's cards (night)
CAMPT = None                                                    # the point static cards turn to face
LIGHTS = {}

# =====================================================================================================================
# FANEUIL HALL, Boston, the evening of June 15, 1898. The Great Hall from the back of the floor toward the stage end.
if SET == 'fh':
    XW, YB, YE, ZGAL, ZCEIL = 11.0, -1.5, 31.0, 4.4, 11.2
    XG = 7.4                                                   # the gallery front (and the Doric colonnade) at x +-XG
    CREAM, CREAM_DK, WHITE, WOOD, WOOD_DK, FLOOR = '#e8dec6', '#d6c9aa', '#f0eadb', '#7a5434', '#5a3c26', '#8c6b4a'
    GOLDF, PANELC = '#b8954e', '#dccfae'
    mb = MB()
    mb.box(-XW - 0.5, YB - 0.5, -0.1, XW + 0.5, YE + 0.5, 0.0, FLOOR)
    for k in range(44):                                        # the floor boards (seams)
        x = -XW + k * 0.5
        mb.box(x, YB, 0.0, x + 0.012, YE, 0.002, '#6e5238')
    mb.box(-0.8, YB, 0.0, 0.8, 27.0, 0.008, '#6d4d3a')         # the aisle runner
    mb.box(-0.7, YB, 0.008, 0.7, 27.0, 0.01, '#7c5a44')
    # the side walls: pilasters, tall windows below and arched windows above the galleries; the end walls
    for sx in (-1, 1):
        x = sx * XW
        mb.box(x, YB, 0, x + sx * 0.4, YE, ZCEIL, CREAM)
        mb.box(x - sx * 0.02, YB, 0, x, YE, 0.9, WOOD_DK)        # the dado
        mb.box(x - sx * 0.03, YB, 0.9, x, YE, 1.0, WOOD)
        for k in range(9):
            yc = 1.6 + k * 3.25
            mb.box(x - sx * 0.12, yc - 1.62, 0, x, yc - 1.32, ZCEIL - 0.6, CREAM_DK)     # pilasters
            if k < 8:
                ym = yc
                # lower window (under the gallery) and the upper arched window
                for (z0, z1, wv) in ((1.4, 3.5, 0.75), (5.6, 9.2, 0.85)):
                    mb.box(x - sx * 0.05, ym - wv - 0.1, z0 - 0.1, x - sx * 0.01, ym + wv + 0.1, z1 + 0.1, WHITE)
                    LIGHTS.setdefault('win', []).append((sx, ym, z0, z1, wv))
    mb.box(-XW, YE, 0, XW, YE + 0.4, ZCEIL, CREAM)              # the stage end wall
    mb.box(-XW, YB - 0.4, 0, XW, YB, ZCEIL, CREAM)              # the back wall
    # the ceiling: a flat panelled ceiling, a deep cornice, a central rosette
    mb.box(-XW, YB, ZCEIL, XW, YE, ZCEIL + 0.3, '#ece4d0')
    for sx in (-1, 1):
        mb.box(sx * XW, YB, ZCEIL - 0.55, sx * (XW - 0.5), YE, ZCEIL, WHITE)
    for i in range(3):
        for j in range(6):
            x0 = -6.6 + i * 4.5
            y0 = 0.6 + j * 4.9
            mb.box(x0, y0, ZCEIL - 0.12, x0 + 4.1, y0 + 4.5, ZCEIL, '#e2d8c0')
            mb.box(x0 + 0.25, y0 + 0.25, ZCEIL - 0.14, x0 + 3.85, y0 + 4.25, ZCEIL - 0.12, '#efe8d6')
    mb.cyl((0, 14.5, ZCEIL - 0.15), (0, 14.5, ZCEIL), 1.3, 1.3, WHITE, n=20)
    mb.cyl((0, 14.5, ZCEIL - 0.3), (0, 14.5, ZCEIL - 0.15), 0.7, 0.9, '#e8dfc8', n=16)
    # the galleries on Doric columns: floor slab, soffit, panelled front, risers behind; Ionic columns above
    for sx in (-1, 1):
        xg = sx * XG
        mb.box(xg, YB, ZGAL - 0.35, sx * XW, 26.0, ZGAL, CREAM_DK)                       # the gallery floor / soffit
        mb.box(xg - sx * 0.08, YB, ZGAL - 0.55, xg + sx * 0.25, 26.0, ZGAL - 0.3, WHITE)  # the beam
        mb.box(xg - sx * 0.05, YB, ZGAL, xg + sx * 0.12, 26.0, ZGAL + 1.1, '#efe7d4')     # the front (parapet)
        mb.box(xg - sx * 0.09, YB, ZGAL + 1.05, xg + sx * 0.16, 26.0, ZGAL + 1.17, WOOD)  # the rail
        for k in range(12):
            y0 = 0.2 + k * 2.15
            mb.box(xg - sx * 0.07, y0 + 0.2, ZGAL + 0.18, xg - sx * 0.05, y0 + 1.95, ZGAL + 0.92, PANELC)
        for r in range(4):                                                                # the risers
            x0 = sx * (XG + 0.6 + r * 0.85)
            mb.box(x0, YB, ZGAL, sx * XW, 26.0, ZGAL + 0.35 * (r + 1), '#cbbd9c' if r % 2 else '#c4b694')
        mb.box(xg, 26.0, ZGAL - 0.35, sx * XW, 26.3, ZGAL + 1.1, CREAM_DK)               # the gallery's end
        for k in range(108):                                                              # dentils under the front
            y = YB + 0.1 + k * 0.255
            mb.box(xg - sx * 0.14, y, ZGAL - 0.72, xg - sx * 0.06, y + 0.13, ZGAL - 0.6, WHITE)
        mb.box(xg - sx * 0.16, YB, ZGAL - 0.6, xg + sx * 0.25, 26.0, ZGAL - 0.55, '#e4dcc8')
        for k in range(9):                                                                # column plinths
            y = 1.0 + k * 3.0
            mb.box(xg - 0.4, y - 0.4, 0.0, xg + 0.4, y + 0.4, 0.12, '#e2dccb')
        for k in range(9):                                                                # Doric columns
            y = 1.0 + k * 3.0
            mb.cyl((xg, y, 0.0), (xg, y, 0.25), 0.36, 0.36, WHITE, n=4)
            mb.cyl((xg, y, 0.25), (xg, y, ZGAL - 0.75), 0.27, 0.23, WHITE, n=14)
            mb.cyl((xg, y, ZGAL - 0.75), (xg, y, ZGAL - 0.65), 0.23, 0.31, WHITE, n=14)
            mb.box(xg - 0.36, y - 0.36, ZGAL - 0.65, xg + 0.36, y + 0.36, ZGAL - 0.55, WHITE)
            # Ionic above
            mb.cyl((xg + sx * 0.05, y, ZGAL + 1.17), (xg + sx * 0.05, y, ZCEIL - 0.85), 0.2, 0.17, WHITE, n=14)
            mb.box(xg + sx * 0.05 - 0.3, y - 0.3, ZCEIL - 0.85, xg + sx * 0.05 + 0.3, y + 0.3, ZCEIL - 0.72, WHITE)
            for sy in (-1, 1):
                mb.cyl((xg + sx * 0.05 - 0.12, y + sy * 0.26, ZCEIL - 0.92), (xg + sx * 0.05 + 0.12, y + sy * 0.26, ZCEIL - 0.92), 0.09, 0.09, CREAM_DK, n=8)
    # the back gallery (over the camera) and its front
    mb.box(-XG, YB, ZGAL - 0.35, XG, 1.0, ZGAL, CREAM_DK)
    mb.box(-XG, 0.9, ZGAL, XG, 1.07, ZGAL + 1.1, '#efe7d4')
    # the stage and the alcove: Healy's painting in its gold frame, flanking columns, the lectern, chairs
    mb.box(-6.5, 27.0, 0, 6.5, YE, 1.0, WOOD)
    mb.box(-6.55, 26.95, 0.95, 6.55, YE, 1.04, WOOD_DK)
    for k in range(13):
        mb.box(-6.5 + k * 1.0 + 0.05, 26.97, 0.12, -6.5 + k * 1.0 + 0.95, 26.99, 0.85, '#6b4a2e')
    for sx in (-1, 1):
        mb.cyl((sx * 5.6, 30.4, 1.0), (sx * 5.6, 30.4, ZCEIL - 0.7), 0.38, 0.33, WHITE, n=16)
        mb.box(sx * 5.6 - 0.45, 29.95, ZCEIL - 0.75, sx * 5.6 + 0.45, 30.85, ZCEIL - 0.55, WHITE)
        mb.box(sx * 6.0, 30.6, 0, sx * 7.4, 31.0, ZCEIL, CREAM_DK)
    mb.box(-4.95, 30.82, 2.15, 4.95, 30.98, 7.55, GOLDF)       # the frame
    mb.box(-4.75, 30.78, 2.35, 4.75, 30.84, 7.35, '#8e6f38')
    mb.box(-4.68, 30.74, 2.42, 4.68, 30.78, 7.28, '#a9884a')
    mb.box(0.15, 27.9, 1.0, 0.95, 28.4, 2.15, WOOD_DK)          # the lectern
    mb.box(0.1, 27.85, 2.15, 1.0, 28.45, 2.22, WOOD)
    mb.box(-6.2, 27.5, 1.0, -1.8, 27.8, 1.75, '#7a2c27')        # a draped table, left of the lectern
    mb.build('hall')
    # Healy's "Webster Replying to Hayne": a dark-gold mass of tiny figures (no detail, no lettering), drawn here
    PW, PH_ = 480, 260
    rr_ = random.Random(1851)
    arr = np.zeros((PH_, PW, 4))
    yy, xx = np.mgrid[0:PH_, 0:PW]
    arr[..., 0] = 0.20 + 0.10 * np.exp(-((xx - 300) ** 2) / 9000.0 - ((yy - 150) ** 2) / 6000.0)
    arr[..., 1] = arr[..., 0] * 0.78
    arr[..., 2] = arr[..., 0] * 0.5
    arr[..., 3] = 1
    for k in range(6):                                         # the painted architecture: pale columns and an arch
        cx = 40 + k * 80
        arr[20:150, cx:cx + 14, :3] = (0.42, 0.33, 0.2)
    arr[8:22, :, :3] = (0.36, 0.28, 0.17)
    for tier in range(5):                                      # the senators in tiers, far to near
        n_t = 70 - tier * 8
        hgt = 26 + tier * 9
        base = 120 + tier * 26
        for k in range(n_t):
            cx = rr_.randint(0, PW - 1)
            if 250 < cx < 330 and tier == 4:
                continue
            tone = rr_.choice((0.06, 0.08, 0.1, 0.12, 0.2))
            bw = max(3, hgt // 4)
            y0, y1 = max(0, base - hgt), min(PH_, base)
            arr[y0 + hgt // 4:y1, max(0, cx - bw):min(PW, cx + bw), :3] = (tone, tone * 0.85, tone * 0.7)
            hr = max(2, hgt // 9)
            lit = 0.55 if abs(cx - 290) < 120 else 0.38
            arr[max(0, y0):y0 + hr * 2, max(0, cx - hr):min(PW, cx + hr), :3] = (lit, lit * 0.78, lit * 0.56)
            if rr_.random() < 0.3:
                arr[y0 + hgt // 4:y0 + hgt // 4 + 3, max(0, cx - 1):min(PW, cx + 2), :3] = (0.7, 0.66, 0.6)
    # Webster standing in the light at the centre, a pale figure with a raised arm
    arr[95:178, 284:298, :3] = (0.14, 0.11, 0.08)
    arr[86:96, 286:296, :3] = (0.75, 0.6, 0.45)
    arr[100:106, 270:286, :3] = (0.14, 0.11, 0.08)
    arr[int(PH_ * 0.72):, :, :3] *= 0.6
    for _ in range(1):                                         # soften (a painted mass, not a grid)
        arr[1:-1, 1:-1, :3] = (arr[:-2, 1:-1, :3] + arr[2:, 1:-1, :3] + arr[1:-1, :-2, :3] + arr[1:-1, 2:, :3] + arr[1:-1, 1:-1, :3]) / 5
    arr[..., :3] *= 0.8
    pim = bpy.data.images.new('healy', PW, PH_)
    pim.pixels = arr[::-1].astype(np.float32).ravel().tolist()
    pim.pack()
    pm = bpy.data.materials.new('healy')
    pm.use_nodes = True
    pt = pm.node_tree.nodes.new('ShaderNodeTexImage')
    pt.image = pim
    pm.node_tree.links.new(pt.outputs['Color'], pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    pm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.7
    quad('healy', (0, 30.73, 4.85), (1, 0, 0), (0, 0, 1), 9.36, 4.86, pm)
    # windows: the last daylight, cool, through the glass (emissive panes behind white glazing bars)
    WINM = emat('window', '#cbd9de', 1.6)
    WINL = emat('window_lo', '#b8c7cc', 0.9)
    mbw = MB()
    for sx, ym, z0, z1, wv in LIGHTS['win']:
        x = sx * (XW - 0.012)
        if z0 > 5:
            arch = [(ym + wv * math.cos(math.pi * k / 10), z1 - wv + wv * math.sin(math.pi * k / 10)) for k in range(11)]
            pts = [(ym + wv, z0)] + arch + [(ym - wv, z0)]
            mbw.poly([(x, y_, z_) for y_, z_ in pts], [tuple(range(len(pts)))], WINM)
        else:
            mbw.poly([(x, ym - wv, z0), (x, ym + wv, z0), (x, ym + wv, z1), (x, ym - wv, z1)], [(0, 1, 2, 3)], WINL)
        for k in range(1, 3):                                   # glazing bars
            yb = ym - wv + k * 2 * wv / 3
            mbw.box(x - 0.01, yb - 0.02, z0, x + 0.01, yb + 0.02, z1 - (wv * 0.4 if z0 > 5 else 0), WHITE)
        for k in range(1, 5):
            zb = z0 + k * (z1 - z0) / 5
            mbw.box(x - 0.01, ym - wv, zb - 0.02, x + 0.01, ym + wv, zb + 0.02, WHITE)
    mbw.build('windows')
    # bunting: red-white-blue swags on every gallery bay (no words); a fan rosette at each column
    mbb = MB()
    for sx in (-1, 1):
        xg = sx * (XG - 0.08)
        for k in range(8):
            y0, y1 = 1.0 + k * 3.0 + 0.3, 1.0 + (k + 1) * 3.0 - 0.3
            for band, (col, d0) in enumerate((('#b23a32', 0.0), ('#ece6d8', 0.16), ('#33406a', 0.32))):
                pts = []
                for i in range(13):
                    u = i / 12
                    sag = 0.62 * math.sin(math.pi * u)
                    pts.append((y0 + (y1 - y0) * u, ZGAL + 1.0 - d0 - sag))
                top = [(xg, y_, z_) for y_, z_ in pts]
                bot = [(xg - sx * 0.02, y_, z_ - 0.17) for y_, z_ in pts]
                vs = top + bot
                n_ = len(pts)
                mbb.poly(vs, [(i, i + 1, n_ + i + 1, n_ + i) for i in range(n_ - 1)], col)
            yc = 1.0 + (k + 1) * 3.0
            if k < 7:
                for j in range(8):
                    a0, a1 = math.pi * j / 8 + math.pi, math.pi * (j + 1) / 8 + math.pi
                    col = ('#b23a32', '#ece6d8', '#33406a', '#ece6d8')[j % 4]
                    c0 = (xg - sx * 0.03, yc, ZGAL + 1.0)
                    mbb.poly([c0, (xg - sx * 0.03, yc + 0.38 * math.cos(a0), ZGAL + 1.0 + 0.38 * math.sin(a0)),
                              (xg - sx * 0.03, yc + 0.38 * math.cos(a1), ZGAL + 1.0 + 0.38 * math.sin(a1))], [(0, 1, 2)], col)
    mbb.build('bunting', normals=True)
    # globe lamps on the gallery fronts (gas, warm), a bracket each; point lights on a few
    GLOBE = emat('globe', '#ffd9a0', 3.2)
    mbg = MB()
    gl_i = 0
    for sx in (-1, 1):
        for k in range(9):
            y = 1.0 + k * 3.0
            c = Vector((sx * (XG - 0.45), y, ZGAL + 0.45))
            mbg.cyl((sx * (XG - 0.05), y, ZGAL + 0.35), c - Vector((0, 0, 0.12)), 0.02, 0.02, '#4a3a28', n=5)
            g = ico(f'globe{sx}{k}', tuple(c), 0.17, '#ffffff', 2)
            g.data.materials.clear()
            g.data.materials.append(GLOBE)
            g.visible_shadow = False
            if k % 2 == 0:
                lt = bpy.data.lights.new(f'gl{gl_i}', 'POINT')
                lt.energy, lt.color, lt.shadow_soft_size = 140, (1.0, 0.76, 0.46), 0.17
                lt.use_shadow = k in (2, 4)
                lo = bpy.data.objects.new(f'gl{gl_i}', lt)
                sc.collection.objects.link(lo)
                lo.location = c - Vector((sx * 0.25, 0, 0))
                L['flicker'](lo, 140, amp=0.03, seed=gl_i)
                gl_i += 1
    mbg.build('brackets')
    # light shafts from the upper windows (the low sun of a June evening comes in from the left, high)
    BEAM = grad_mat('beam', '#f0e2c4', 1.0, 0.075, power=1.4, radial=False)
    for k in range(1, 8, 2):
        ym = 1.6 + k * 3.25
        top = Vector((-XW + 0.05, ym, 7.4))
        dirv = Vector((0.75, 0.25, -0.62)).normalized()
        ln = 9.5
        c = top + dirv * ln / 2
        b = quad(f'beam{k}', c, Vector((0, 1, 0)), dirv * -1, 1.7, ln, BEAM)
        b.visible_shadow = False

    # ---- the audience (round 2): seated from behind, facing the stage, in June dress: the derived sets of
    # ep3/tools/aud_variants.py (boaters, bowlers, bare heads, light summer cloth, white shirtwaists) mixed with the drawn
    # originals; no two identical neighbours. Row 7 left holds the four B2 heroes (A, B, C, D) on seats solved so their
    # drawn hands meet. Staging note: bare heads and boaters indoors are a staging choice (men often took hats off).
    rp = random.Random(615)
    CAMPT = Vector((0.0, 1.5, 1.4)) if CAMN == 'b1' else Vector((-2.9, -40.0, 1.2))
    ROWY = [2.0 + 0.95 * k for k in range(26)]
    SEATX = [s * (1.0 + 0.62 * i) for s in (-1, 1) for i in range(10)] + [s * (7.95 + 0.62 * i) for s in (-1, 1) for i in range(5)]
    MEN_V = [('fh_gent_a', 12), ('fh_gent_b', 12), ('fh_gent_c', 11), ('fh_gent_d', 9), ('fh_gent_e', 8), ('fh_gent_h', 8),
             ('fh_gent_f', 11), ('fh_gent_g', 11), ('nyc_gent_sit', 18)]
    WOM_V = [('fh_woman_a', 23), ('fh_woman_b', 22), ('nyc_woman_sit', 40), ('fh_woman_c', 15)]

    def pickv(tab, avoid):
        r = rp.random() * sum(w for _, w in tab if _ not in avoid)
        for nm_, w in tab:
            if nm_ in avoid:
                continue
            r -= w
            if r <= 0:
                return nm_
        return tab[0][0]
    # the B2 heroes: A (drawn top hat), B (woman, dark), C (brown coat, drawn top hat), D (woman, white shirtwaist)
    HROW = 7
    HY = ROWY[HROW]
    HERO = {'A': ['nyc_gent_sit', 1.7, 1.0], 'B': ['nyc_woman_sit', 1.6, 0.97], 'C': ['fh_gent_i', 1.7, 1.0], 'D': ['fh_woman_b', 1.6, 0.97]}
    HCAM = Vector((-2.9, -40.0, 1.2))

    def hold_c(who, cell, flip, foot, campt=HCAM):
        """the leaflet's centre (and roll, deg) when `who` holds it in this drawing"""
        nm_, ht, sz = HERO[who][:3]
        reach = -1 if flip else 1
        right, _ = card_right(foot, campt)
        g = cell[:2]
        if (g == 'ps' and cell != 'ps1') or cell not in sset(nm_)[1].get('hand', {}):
            return anchored(nm_, cell, flip, foot, campt, ht, sz) + Vector((0, 0, 0.72)), 0.0
        pts = hand_world(nm_, cell, flip, foot, campt, ht, sz)
        if g == 'pr':
            return (pts[0] + pts[1]) / 2 + Vector((0, 0, 0.025)), 7.0 * reach
        if g == 'po':
            return pts[0] + right * reach * 0.05 - Vector((0, 0, 0.075)), -5.0 * reach
        if g == 'pt':
            return pts[0] + right * reach * 0.058 + Vector((0, 0, 0.075)), 4.0 * reach
        return pts[0] + Vector((0, 0, 0.08)), 12.0 * reach
    # solve the seats: each receiver's take-hold centre on the giver's offer-hold centre (in x)
    HX = {'A': -4.30}
    for g_, r_, gc, rc in (('A', 'B', ('po1', False), ('pt1', True)), ('B', 'C', ('po1', False), ('pt1', True)),
                           ('C', 'D', ('po1', False), ('pt1', True))):
        cg, _ = hold_c(g_, gc[0], gc[1], Vector((HX[g_], HY, 0)))
        cr0, _ = hold_c(r_, rc[0], rc[1], Vector((0.0, HY, 0)))
        HX[r_] = cg.x - cr0.x
        crr, _ = hold_c(r_, rc[0], rc[1], Vector((HX[r_], HY, 0)))
        hg = hand_world(HERO[g_][0], gc[0], gc[1], Vector((HX[g_], HY, 0)), HCAM, HERO[g_][1], HERO[g_][2])[0]
        hr = hand_world(HERO[r_][0], rc[0], rc[1], Vector((HX[r_], HY, 0)), HCAM, HERO[r_][1], HERO[r_][2])[0]
        print(f'B2 seat {r_} x {HX[r_]:+.3f} (from {g_} {HX[g_]:+.3f}): hands dx {abs(hr.x - hg.x) * 100:.1f} cm dz {(hr.z - hg.z) * 100:+.1f} cm; '
              f'the slide between holds {(crr - cg).length * 100:.1f} cm', flush=True)
    HFOOT = {k: Vector((x, HY + (-0.01 if k in 'AC' else 0.0), 0.0)) for k, x in HX.items()}
    hero_lo, hero_hi = HX['A'] - 0.45, HX['D'] + 0.45
    TURNERS = []
    chairs = MB()
    n_aud = 0
    prev_row = {}
    seats = []
    for k, y in enumerate(ROWY):
        left = None
        for x in SEATX:
            if CAMN == 'b2' and k == 6 and -5.6 < x < -0.6:
                # the camera's own row: empty folding chairs (back slats, X legs, as the drawn ones), a soft foreground
                cx, cy = x, y
                for sx_ in (-1, 1):
                    chairs.box(cx + sx_ * 0.2 - 0.015, cy - 0.21, 0.0, cx + sx_ * 0.2 + 0.015, cy - 0.18, 0.9, '#5e4028')      # back uprights
                    chairs.obox((cx + sx_ * 0.2, cy, 0.22), (0.014, 0.29, 0.014), 0, WOOD, rx=48)                            # the X legs
                    chairs.obox((cx + sx_ * 0.2, cy, 0.22), (0.014, 0.29, 0.014), 0, WOOD, rx=-48)
                chairs.box(cx - 0.21, cy - 0.215, 0.82, cx + 0.21, cy - 0.185, 0.88, '#6a4a30')                              # top rail
                for zz in (0.66, 0.54):
                    chairs.box(cx - 0.19, cy - 0.215, zz, cx + 0.19, cy - 0.185, zz + 0.05, '#8a6440')                     # slats
                chairs.box(cx - 0.21, cy - 0.2, 0.44, cx + 0.21, cy + 0.2, 0.47, '#8a6440')                                 # seat
                if abs(x + 2.86) < 0.05:
                    chairs.cyl((cx + 0.05, cy + 0.02, 0.47), (cx + 0.05, cy + 0.02, 0.485), 0.17, 0.17, '#18181a', n=16)   # a top hat
                    chairs.cyl((cx + 0.05, cy + 0.02, 0.485), (cx + 0.05, cy + 0.02, 0.63), 0.085, 0.09, '#1c1c1f', n=14)  # on the seat
                continue
            if CAMN == 'b2' and k < 6:
                continue                                         # behind the camera
            if k == HROW and hero_lo - 0.35 < x < hero_hi + 0.35:
                continue                                         # the heroes' stretch of row 7 (placed below)
            if rp.random() < (0.04 if k < 18 else 0.1):
                left = None
                continue
            jx, jy = rp.uniform(-0.05, 0.05), rp.uniform(-0.06, 0.06)
            foot = Vector((x + jx, y + jy, 0.0))
            if CAMN == 'b1' and (foot - CAMPT).to_2d().length > 30:
                continue
            woman = rp.random() < 0.32
            avoid = {left, prev_row.get(round(x, 2))}
            name = pickv(WOM_V if woman else MEN_V, avoid)
            left = name
            prev_row[round(x, 2)] = name
            seats.append((k, x, foot, name, woman))
    # the heroes join row 7
    for hk in 'ABCD':
        seats.append((HROW, HX[hk], HFOOT[hk], HERO[hk][0], hk in 'BD', hk))
    # individual actions in B1 (each its own start; nothing in sync); B2 has its own row
    ACT = {}
    if CAMN == 'b1':
        near = [s for s in seats if len(s) == 5 and (s[2] - CAMPT).length < 9 and s[0] >= 1]
        rp2 = random.Random(77)
        rp2.shuffle(near)
        starts = []

        def slot(t):
            while any(abs(t - u) < 6.5 / FPS for u in starts):
                t += 6.5 / FPS
            if t > 6.2:                                          # past the live end: wrap into the early gap
                t = 1.0 + (t - 6.2)
            starts.append(t)
            return t
        # 10 head turns to a neighbour and back
        for s in near[:10]:
            t0 = slot(rp2.uniform(1.1, 5.2))
            ACT[id(s)] = ('turn', t0, rp2.uniform(1.0, 2.0), rp2.random() < 0.5)
        # 3 pairs turned to each other, talking (1.5-2.5 s)
        byk = {}
        for s in seats:
            if len(s) == 5 and 2 <= s[0] <= 5 and abs(s[1]) < 4.5:
                byk.setdefault(s[0], []).append(s)
        pairs = 0
        for kk in (2, 4, 5):
            row = sorted(byk.get(kk, []), key=lambda s: s[1])
            for a_, b_ in zip(row, row[1:]):
                if id(a_) in ACT or id(b_) in ACT or abs(a_[1] - b_[1]) > 0.7:
                    continue
                t0 = slot(rp2.uniform(1.4, 3.6))
                du = rp2.uniform(1.5, 2.5)
                ACT[id(a_)] = ('pair', t0, du, False)
                ACT[id(b_)] = ('pair', slot(t0 + 0.3), du - 0.3, True)
                pairs += 1
                break
        # 6 with a leaflet on the knee (rows 2-6)
        kn = [s for s in seats if len(s) == 5 and 1 <= s[0] <= 5 and id(s) not in ACT and abs(s[1]) < 5]
        rp2.shuffle(kn)
        for s in kn[:6]:
            ACT[id(s)] = ('knee', 0, 0, False)
        print('B1 actions', len(ACT), 'pairs', pairs, 'starts', sorted(round(u, 2) for u in starts), flush=True)
    LEAFKNEE = []
    for s in seats:
        k, x, foot, name, woman = s[:5]
        hk = s[5] if len(s) > 5 else None
        nm = f'aud{k}_{x:+.2f}'
        cell, flip = pick(name, rp.uniform(-6, 6), foot, CAMPT, 'ps')
        near = (foot - CAMPT).length < 9
        br = (rp.uniform(0.004, 0.009), rp.uniform(3.4, 5.0), rp.uniform(0, 6.3)) if near else None
        sz = rp.uniform(0.95, 1.04) * (0.97 if woman else 1.0)
        ht = 1.6 if woman else 1.7
        act = ACT.get(id(s))
        if hk:
            HERO[hk].append(foot)
            if CAMN == 'b1':
                st_ = [(0, name, 'ps3', False)]
                if hk == 'A':
                    st_.append((BT['turnA'], name, 'ps1', False))     # B2 opens on him turned toward B
                hero(nm, foot, CAMPT, st_, ht, HERO[hk][2], breath=br)
            n_aud += 1
            continue
        if act and act[0] in ('turn', 'pair'):
            t0, du, side = act[1], act[2], act[3]
            a0 = lambda t, t0=t0: Vector((0, 0, -0.015)) * (1.0 if t0 - 2 / FPS <= t < t0 else 0.0)   # anticipation dip
            fl = side
            hero(nm, foot, CAMPT, [(0, name, cell, flip), (t0, name, 'ps1', fl), (t0 + du, name, cell, flip)], ht, sz, off=a0, breath=br)
        elif act and act[0] == 'knee':
            o = scard(nm, name, 'ps1', False, foot, CAMPT, ht, sz, br)
            o.location = anchored(name, 'ps1', False, foot, CAMPT, ht, sz)
            if 'hand' in sset(name)[1] and 'ps1' in sset(name)[1]['hand']:
                LEAFKNEE.append((hand_world(name, 'ps1', False, foot, CAMPT, ht, sz)[0], foot))
        elif CAMN == 'b1' and k == 7 and abs(x - 3.48) < 0.05:
            # one man stands up to see (seated -> standing from behind), 2-frame crossfade and a dip before
            t0 = BT['stand']
            hero(nm, foot, CAMPT, [(0, name, cell, flip), (t0, 'nyc_gent', 'tb2', False)], ht, sz,
                 off=lambda t, t0=t0: Vector((0, 0, -0.02)) if t0 - 2 / FPS <= t < t0 else Vector(), breath=br)
        else:
            o = scard(nm, name, cell, flip, foot, CAMPT, ht, sz, br)
            if 'chair_x' in sset(name)[1]:
                o.location = anchored(name, cell, flip, foot, CAMPT, ht, sz)
            if woman and near and rp.random() < 0.35:
                TURNERS.append((foot, rp))
        n_aud += 1
    chairs.build('emptychairs')
    # fans: women fanning themselves (a small flat fan beside the head, waving on twos), periods 0.5-0.8 s
    FANM = [mat(c) for c in ('#e8d9b8', '#d9a7a0', '#f0ebe0')]
    for i, (foot, rq) in enumerate(TURNERS[:14]):
        side = 1 if i % 2 else -1
        bm = bmesh.new()
        c0 = bm.verts.new((0, 0, 0))
        rim = [bm.verts.new((0.16 * math.cos(math.radians(a)), 0, 0.16 * math.sin(math.radians(a)))) for a in range(20, 161, 20)]
        for a_, b_ in zip(rim, rim[1:]):
            bm.faces.new((c0, a_, b_))
        me = bpy.data.meshes.new(f'fan{i}')
        bm.to_mesh(me)
        bm.free()
        me.materials.append(FANM[i % 3])
        fo = bpy.data.objects.new(f'fan{i}', me)
        sc.collection.objects.link(fo)
        base = foot + Vector((side * 0.2, 0.08, 1.0))
        ph, per = rq.uniform(0, 6.3), rq.uniform(0.5, 0.8)
        to_c = CAMPT - base
        yaw = math.atan2(to_c.y, to_c.x) + math.pi / 2
        for f in KF:
            fo.location = base
            fo.rotation_euler = (0.25 * math.sin(2 * math.pi * TQ[f] / per + ph), 0.3, yaw + 0.5 * math.sin(2 * math.pi * TQ[f] / per + ph))
            fo.keyframe_insert('location', frame=f)
            fo.keyframe_insert('rotation_euler', frame=f)
        _const(fo)
    # the leaflets resting on knees (B1: six people; B2: two in rows 8-9 are placed below), pinched under the knee hand
    for i, (hp, foot) in enumerate(LEAFKNEE):
        lk_ = leaflet(f'kneeleaf{i}')
        right, yaw = card_right(foot, CAMPT)
        fwd = (foot - CAMPT).to_2d().normalized().to_3d()
        lk_.scale = (0.714, 0.786, 1.0)
        lk_.location = hp + Vector((0, 0, 0.07)) + fwd * 0.03
        lk_.rotation_euler = (math.radians(82), math.radians(-12), yaw)
    # the speaker small on the stage (businessman pa1 / pa2 / pa3: three gestures) and five seated on the stage
    spk = Vector((0.0, 28.6, 1.0))
    sp_t = BT.get('speaker', (1.8, 3.4, 5.0))
    hero('speaker', spk, CAMPT, [(0, 'businessman', 'pa1', False), (sp_t[0], 'businessman', 'pa2', False), (sp_t[1], 'businessman', 'pa1', False),
                                 (sp_t[2], 'businessman', 'pa3', False)], 1.7, 1.0)
    for i, x in enumerate((-5.2, -4.4, -3.6, 3.2, 4.0)):
        nm_ = 'nyc_gent_sit' if i != 1 else 'nyc_woman_sit'
        foot = Vector((x, 29.6, 1.0))
        cell, flip = pick(nm_, -90 if x > 0 else 90, foot, CAMPT, 'ps')
        scard(f'stage{i}', nm_, cell, flip, foot, CAMPT, 1.7 if i != 1 else 1.6, 1.0)
    # the gallery crowd: standing at the fronts, facing the floor, 2-3 deep (thinned 20%); six turn their heads in B1
    gturn = 0
    rg = random.Random(98)
    for sx in (-1, 1):
        for r in range(3):
            xg = sx * (XG + 0.32 + r * 0.85)
            z = ZGAL + (0.0 if r == 0 else 0.35 * (r))
            y = 0.6 + rp.uniform(0, 0.4)
            while y < 25.5:
                if rp.random() < 0.68:
                    woman = rp.random() < 0.35
                    name = 'nyc_woman' if woman else 'nyc_gent'
                    face = -90 * sx + rp.uniform(-35, 35)
                    foot = Vector((xg + rp.uniform(-0.1, 0.1), y, z))
                    cell, flip = pick(name, face, foot, CAMPT)
                    if CAMN == 'b1' and r == 0 and gturn < 6 and 3 < y < 16 and rg.random() < 0.3:
                        c2, f2 = pick(name, face + (50 if rg.random() < 0.5 else -50), foot, CAMPT)
                        t0 = rg.uniform(1.2, 5.2)
                        hero(f'gal{sx}{r}_{y:.1f}', foot, CAMPT, [(0, name, cell, flip), (t0, name, c2, f2), (t0 + rg.uniform(1.0, 1.8), name, cell, flip)],
                             1.6 if woman else 1.7, rp.uniform(0.95, 1.04))
                        gturn += 1
                    else:
                        scard(f'gal{sx}{r}_{y:.1f}', name, cell, flip, foot, CAMPT, 1.6 if woman else 1.7, rp.uniform(0.95, 1.04))
                y += rp.uniform(0.55, 0.85)
    if CAMN == 'b1':
        # the latecomer: down the left side aisle (between the seats and the columns) toward the stage, 1.0 m/s, the hook's
        # back walk (its step rate follows the speed)
        walker('latecomer', 'nyc_gent', [(-7.0, 1.2), (-7.0, 12.0)], 0.0, 1.0, size=1.0)
        life('latecomer', roll=False)
    print('FH audience', n_aud, flush=True)

    if CAMN == 'b1':
        # the push down the centre aisle at seated head height; focus on the speaker, the near rows soft
        SHOTS['b1'] = [(0.0, (0.0, 0.85, 1.4), (0.0, 28.6, 2.35), 35), (N / FPS, (0.0, 2.05, 1.4), (0.0, 28.6, 2.3), 35)]
        FOCUS['b1'] = [(0.0, spk + Vector((0, 0, 1.2)))]
        FSTOP['b1'] = 2.2
    else:
        # ---- B2: the leaflet passes along row 7, A -> B -> C -> (D at the cut). Each person's drawing changes with a
        # 2-frame crossfade: ps3 (back) -> ps1 (turned to the neighbour) -> pt (open hand out) -> pr (reading) -> ps3 /
        # pr (turned the other way) -> po (offering). The leaflet is always in a drawn hand (or hidden behind its
        # holder's torso during a turn through the back view); the holder changes only in a frame where both drawn hands
        # are on it. No 3D arms. Times: live seconds + 1.0 (the handle).
        H0 = 1.0
        L_ = lambda t: t + H0
        TL = {
            'A': [(-9, 'pr1', False), (L_(0.90), 'po1', False), (L_(1.60), 'ps1', False), (L_(2.30), 'ps3', False)],
            'B': [(-9, 'ps3', False), (L_(0.50), 'ps1', True), (L_(1.05), 'pt1', True), (L_(1.70), 'pr1', True), (L_(2.94), 'ps3', False),
                  (L_(3.20), 'pr1', False), (L_(3.62), 'po1', False), (L_(4.40), 'ps1', False), (L_(4.90), 'ps3', False)],
            'C': [(-9, 'ps3', False), (L_(3.30), 'ps1', True), (L_(3.80), 'pt1', True), (L_(4.42), 'pr1', True), (L_(5.20), 'ps3', False),
                  (L_(5.40), 'pr1', False), (L_(5.72), 'po1', False), (L_(6.80), 'ps1', False)],
            'D': [(-9, 'ps3', False), (L_(5.30), 'ps1', True), (L_(5.86), 'pt1', True), (L_(6.65), 'pr1', True)],
        }
        # the passes: (grip start, grip end, giver, receiver): both drawn hands are on the sheet for the whole window
        GRIP = [(L_(1.20), L_(1.50), 'A', 'B'), (L_(3.92), L_(4.22), 'B', 'C'), (L_(5.98), L_(6.28), 'C', 'D')]

        def anticip(who):
            """2 frames before each turn the card leans 2 cm away from where it turns; a dip-nod while reading"""
            tl = TL[who]

            def off(t):
                v = Vector()
                for j in range(1, len(tl)):
                    t0, c0, f0 = tl[j]
                    if t0 - 2 / FPS <= t < t0:
                        away = 1 if f0 else -1
                        v += Vector((0.02 * away, 0, -0.008))
                rd = [(tl[j][0], tl[j + 1][0] if j + 1 < len(tl) else 99) for j in range(len(tl)) if tl[j][1] == 'pr1' and j > 0]
                for a_, b_ in rd:
                    if a_ + 0.45 < t < a_ + 0.95:
                        v += Vector((0, 0, -0.015 * math.sin(math.pi * (t - a_ - 0.45) / 0.5)))
                return v
            return off
        def held(who, t):
            """the leaflet's (centre, roll) in `who`'s drawn hand at t. Round 3: at a pose change of the holder the
            new drawing is slid so its hand starts where the paper is and eases home (body_shift): the paper moves on
            one continuous path, no jump. Through a back view (hidden) it slides over the 2-frame fade."""
            tl = TL[who]
            (cell, flip), ts, prev = (lambda r: ((r[0][1], r[0][2]), r[1], r[2]))(state_at([(a, None, c, f) for a, c, f in tl], t))
            off_ = anticip(who)(t)
            p1, r1 = hold_c(who, cell, flip, HFOOT[who])
            if prev is not None and (hid(who, cell) or hid(who, prev[1])) and t < ts + 2 / FPS:
                p0, r0 = hold_c(who, prev[1], prev[2], HFOOT[who])
                u = smoother((t - ts + 1 / FPS) / (3 / FPS))
                return p0.lerp(p1, u) + off_, r0 + (r1 - r0) * u
            sh_, ru = body_shift(who, t, full=True)
            if prev is not None and ru < 1.0:
                r0 = hold_c(who, prev[1], prev[2], HFOOT[who])[1]
                return p1 + sh_ + off_, r0 + (r1 - r0) * ru
            return p1 + off_, r1

        def hid(who, c_):
            return c_[:2] == 'ps' and c_ not in sset(HERO[who][0])[1].get('hand', {})

        def holder(t):
            who = 'A'
            for g0, g1, gv, rc in GRIP:
                if t >= g1:
                    who = rc
            return who
        SHIFT_W = 0.9

        def body_shift(who, t, full=False):
            """the eased slide of a holder's drawing after a pose change: (offset, progress). full=False clamps the
            vertical part to 5 cm (the card), full=True is the paper's whole offset"""
            tl = TL[who]
            for j_ in range(1, len(tl)):
                tj, cj, fj = tl[j_]
                if not (tj <= t < tj + SHIFT_W):
                    continue
                pc, pf = tl[j_ - 1][1], tl[j_ - 1][2]
                if hid(who, cj) or hid(who, pc) or holder(tj + 0.01) != who and holder(tj - 0.01) != who:
                    continue
                d = hold_c(who, pc, pf, HFOOT[who])[0] - hold_c(who, cj, fj, HFOOT[who])[0]
                if not full:
                    d.z = max(-0.05, min(0.05, d.z))
                u = smoother((t - tj) / SHIFT_W)
                return d * (1 - u), u
            return Vector(), 1.0

        HOBS = {}
        for who in 'ABCD':
            nm_, ht, sz = HERO[who][:3]
            st_ = [(t, nm_, c_, f_) for (t, c_, f_) in TL[who]]
            HOBS[who] = hero(f'hero{who}', HFOOT[who], CAMPT, st_, ht, sz, off=lambda t, who=who: anticip(who)(t) + body_shift(who, t)[0], xf=4,
                             breath=(0.005, 4.0 + 0.3 * 'ABCD'.index(who), 1.1 * 'ABCD'.index(who)))

        lf = leaflet('leaflet')
        lf.scale = (0.714, 0.786, 1.0)
        for m_ in LEAF_MATS:                                        # the brightest cream in frame (not clipped)
            for n_ in m_.node_tree.nodes:
                if n_.type == 'EMISSION':
                    n_.inputs['Strength'].default_value = 0.55
        LEAF_PATH, ROLLS = [], []
        fwd = Vector((0, 1, 0))
        for f in range(NK):
            t = TQ[f]
            grip = next(((g0, g1, gv, rc) for g0, g1, gv, rc in GRIP if g0 <= t < g1), None)
            if grip:
                g0, g1, gv, rc = grip
                pa, ra = held(gv, t)
                pb, rb = held(rc, t)
                u = smoother((t - g0) / (g1 - g0))
                p, rl = pa.lerp(pb, u), ra + (rb - ra) * u
            else:
                p, rl = held(holder(t), t)
            # a 2-degree tremble on fours while it is read
            who = holder(t)
            if state_at([(a, None, c, f_) for a, c, f_ in TL[who]], t)[0][1] == 'pr1':
                rl += 2.0 * math.sin(math.floor(f / 4) * 2.1)
            p = p + fwd * 0.03                                   # 3 cm behind the figure cards: the drawn hands lie over it
            LEAF_PATH.append(p)
            ROLLS.append(rl)
            lf.location = p
            lf.rotation_euler = (math.radians(90 - 8), math.radians(-rl), 0.0)     # the printed side to the lens
            lf.keyframe_insert('location', frame=f)
            lf.keyframe_insert('rotation_euler', frame=f)
        _const(lf)
        mv = [((LEAF_PATH[f] - LEAF_PATH[f - 2]).length * 100, f) for f in range(2, NK, 2)]
        print('B2 leaflet: largest moves between poses (cm, frame):', sorted(mv, reverse=True)[:6], flush=True)
        # two others in rows 8-9 already hold a leaflet on the knee (static, soft); one woman in row 8 fans herself
        for i, (x, kk, nm_) in enumerate(((-4.9, 8, 'fh_gent_b'), (-2.0, 9, 'fh_woman_a'))):
            foot = Vector((x, ROWY[kk], 0.0))
            o = scard(f'kneeheld{i}', nm_, 'ps1', False, foot, CAMPT, 1.7 if 'gent' in nm_ else 1.6, 1.0, (0.006, 4.4, i * 1.7))
            o.location = anchored(nm_, 'ps1', False, foot, CAMPT, 1.7 if 'gent' in nm_ else 1.6, 1.0)
            if 'ps1' in sset(nm_)[1].get('hand', {}):
                hp = hand_world(nm_, 'ps1', False, foot, CAMPT, 1.7, 1.0)[0]
                lk_ = leaflet(f'kneeleafb{i}')
                lk_.scale = (0.714, 0.786, 1.0)
                lk_.location = hp + Vector((0, 0.03, 0.07))
                lk_.rotation_euler = (math.radians(82), math.radians(-12), 0.0)
        # the warm soft light over the pair: the paper the brightest cream in frame
        al_ = bpy.data.lights.new('leaflight', 'AREA')
        al_.size, al_.energy, al_.color = 1.5, 300, (1.0, 0.85, 0.66)
        alo = bpy.data.objects.new('leaflight', al_)
        sc.collection.objects.link(alo)
        alo.location = (-3.0, HY - 0.3, 3.2)
        # the camera: 50 mm behind row 6, tracking right with the paper (smoothed, a little lag), still drifting at the cut
        xs_ = [p.x for p in LEAF_PATH]
        CUSTOM['b2'] = []
        sig = 0.7 * FPS
        for f in range(NK):
            wsum = xsum = 0.0
            for g in range(max(0, f - 60), min(NK, f + 61)):
                w_ = math.exp(-0.5 * ((g - f) / sig) ** 2)
                wsum += w_
                xsum += w_ * xs_[g]
            cx_ = xsum / wsum - 0.06
            CUSTOM['b2'].append((Vector((cx_, 6.45, 1.36)), Vector((cx_ + 0.02, HY, 0.76)), 50))
        FOCUS['b2'] = [(0.0, 'leaf')]
        FSTOP['b2'] = 2.0
        CUSTOM_FOCUS_PATH = LEAF_PATH
    LOOK = dict(sky=('#2a2622', '#2a2622'), haze=(10.0, 60.0, 0.22), hazec='#e8d6b4', fillc='#c9b896', fill=0.42)
    sun = bpy.data.objects['sun']
    sun.data.energy = 0.0
    # the hall's light: the window daylight (cool, from the high windows on the left), warm globes, a warm fill from the
    # stage end, and a soft light on the speaker
    for sx, e in ((-1, 650), (1, 260)):
        a = bpy.data.lights.new(f'winlight{sx}', 'AREA')
        a.shape, a.size, a.size_y = 'RECTANGLE', 25.0, 3.0
        a.energy, a.color = e * 3, (0.86, 0.92, 1.0)
        ao = bpy.data.objects.new(f'winlight{sx}', a)
        sc.collection.objects.link(ao)
        ao.location = (sx * (XW - 0.3), 13.0, 7.4)
        ao.rotation_euler = (0, math.radians(-sx * 70), math.radians(90))
    for i, (p, e, col) in enumerate((((0, 24.0, 8.5), 2600, (1.0, 0.82, 0.6)), ((0, 8.0, 9.5), 2000, (1.0, 0.85, 0.66)))):
        a = bpy.data.lights.new(f'warm{i}', 'AREA')
        a.size, a.energy, a.color = 9.0, e, col
        ao = bpy.data.objects.new(f'warm{i}', a)
        sc.collection.objects.link(ao)
        ao.location = p
    sp = bpy.data.lights.new('stagelight', 'SPOT')
    sp.energy, sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = 2400, (1.0, 0.86, 0.66), math.radians(30), 0.7, 0.6
    so = bpy.data.objects.new('stagelight', sp)
    sc.collection.objects.link(so)
    so.location = (0.0, 22.0, 8.0)
    so.rotation_euler = (Vector((0, 29.5, 3.0)) - so.location).to_track_quat('-Z', 'Y').to_euler()
    # dust in the window light
    SPECKM = emat('speck', '#f6ead0', 2.0)
    r_ = random.Random(4)
    for k in range(70 if CAMN == 'b1' else 30):
        s_ = 0.012 * r_.uniform(0.6, 1.5)
        b = Vector((r_.uniform(-6, 2), r_.uniform(2, 20), r_.uniform(1.8, 7))) if CAMN == 'b1' else Vector((r_.uniform(-5, -1.5), r_.uniform(8, 11), r_.uniform(1.0, 2.0)))
        ob = mesh_from(f'speck{k}', [(0, 0, 0), (s_, 0, s_ * 0.4), (s_ * 0.3, 0, s_)], [(0, 1, 2)], '#ffffff')
        ob.data.materials.clear()
        ob.data.materials.append(SPECKM)
        ob.visible_shadow = False
        ph = r_.uniform(0, 6.3)
        for f in KF:
            t = TQ[f]
            ob.location = b + Vector((0.05 * t + 0.04 * math.sin(t * 0.9 + ph), 0.02 * math.cos(t * 0.7 + ph), -0.015 * t + 0.03 * math.sin(t * 0.5 + ph)))
            ob.rotation_euler = (t * 0.8 + ph, ph, t * 0.6)
            ob.keyframe_insert('location', frame=f)
            ob.keyframe_insert('rotation_euler', frame=f)
        _const(ob)

# =====================================================================================================================
# THE SENATE CHAMBER: the Ep 1 room (copied into ep3/blender/senate_set.py), by day. S1 = the January open debate,
# galleries packed; S3 = the vote in executive session, Feb 6, 1899: galleries cleared, doors shut.
elif SET == 'se':
    # ---- round 2: the treaty was debated AND voted in closed executive session (FACTS; VERIFY in the Senate Executive
    # Journal): galleries empty and the doors shut in S1 and S3. S1 = the debate at midday (bone skylight, a senator on
    # his feet); S3 = the vote at about 3:25 p.m. in February (greyer, gas globes lit, the roll call).
    NS = dict(globals())
    exec(compile(open(os.path.join(HERE, 'senate_set.py'), encoding='utf-8').read(), os.path.join(HERE, 'senate_set.py'), 'exec'), NS)
    XF, YS, YN, ZG, ZGT, ZC = NS['XF'], NS['YS'], NS['YN'], NS['ZG'], NS['ZGT'], NS['ZC']
    XO, YSO, YNO = NS['XO'], NS['YSO'], NS['YNO']
    DESKS = NS['DESKS']
    DEBATE = CAMN == 's1'
    rp = random.Random(1899 if DEBATE else 206)
    CAMPT = Vector((10.7, -8.9, 7.5))
    ZCAP = ZG + 1.05
    # -- the parapet cap and its faces (the soft foreground of S1, S3 and S4): stepped mouldings, joints, a worn inner
    # edge, the line where hands rested; recessed panels on the gallery face. Built for all four sides.
    for nm_ in ('pcapN', 'pcapS', 'pcapW', 'pcapE'):
        if nm_ in bpy.data.objects:
            bpy.data.objects[nm_].hide_render = True
    mbc = MB()
    CAPC, CAPW, CAPJ, CAPH, CAPS = '#d9d2b8', '#e9e4d2', '#b9b096', '#c6bea2', '#bdb498'

    def side_P(side):
        if side == 'S':
            return (lambda u, d, z: (u, YS + 0.05 - d, z)), (-XF - 0.45, XF + 0.45)
        if side == 'N':
            return (lambda u, d, z: (u, YN - 0.05 + d, z)), (-XF - 0.45, XF + 0.45)
        if side == 'E':
            return (lambda u, d, z: (XF - 0.05 + d, u, z)), (YS + 0.05, YN - 0.05)
        return (lambda u, d, z: (-XF + 0.05 - d, u, z)), (YS + 0.05, YN - 0.05)

    def lbox(P, u0, u1, d0, d1, z0, z1, col):
        vs = [P(u, d, z) for z in (z0, z1) for d in (d0, d1) for u in (u0, u1)]
        mbc.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)
    for side in 'SENW':
        if side in 'NW':
            mbc.build('capdetail_near')
            mbc = MB()
        P, (u0, u1) = side_P(side)
        lbox(P, u0, u1, 0.0, 0.45, ZCAP - 0.045, ZCAP, CAPC)                       # the 45 cm flat
        lbox(P, u0, u1, -0.03, 0.0, ZCAP - 0.03, ZCAP - 0.002, CAPC)              # the 3 cm lip
        lbox(P, u0, u1, 0.0, 0.02, ZCAP - 0.07, ZCAP - 0.045, CAPS)               # the 2 cm cove (set back, in shade)
        lbox(P, u0, u1, 0.0, 0.07, ZCAP, ZCAP + 0.0015, CAPW)                     # the paler worn inner edge
        lbox(P, u0, u1, 0.12, 0.16, ZCAP, ZCAP + 0.0012, CAPH)                    # the line where hands rested
        lbox(P, u0, u1, 0.43, 0.47, ZCAP - 0.06, ZCAP - 0.01, CAPS)               # the outer roll
        u = u0 + 1.6
        while u < u1:
            lbox(P, u - 0.003, u + 0.003, -0.03, 0.47, ZCAP - 0.03, ZCAP + 0.002, CAPJ)   # a joint every 1.6 m
            u += 1.6
        # the gallery face (toward the benches, d 0.40): recessed panels 1.2 x 0.6 in a 4 cm frame
        u = u0 + 0.25
        while u + 1.2 < u1 - 0.1:
            lbox(P, u, u + 1.2, 0.395, 0.41, ZG + 0.22, ZG + 0.26, '#d6caa8')
            lbox(P, u, u + 1.2, 0.395, 0.41, ZG + 0.78, ZG + 0.82, '#d6caa8')
            lbox(P, u, u + 0.04, 0.395, 0.41, ZG + 0.22, ZG + 0.82, '#d6caa8')
            lbox(P, u + 1.16, u + 1.2, 0.395, 0.41, ZG + 0.22, ZG + 0.82, '#d6caa8')
            lbox(P, u + 0.04, u + 1.16, 0.385, 0.395, ZG + 0.26, ZG + 0.78, '#c4b794')
            u += 1.35
    mbc.build('capdetail_far')
    # -- the gallery benches (S and E sides, the ones in view): two-tone wood, slatted backs, leather pads with a button
    # row, an end scroll; traces of the cleared public on them
    for k in range(5):
        for s_ in 'SE':
            for nm_ in (f'gb{s_}{k}', f'gbb{s_}{k}'):
                if nm_ in bpy.data.objects:
                    bpy.data.objects[nm_].hide_render = True
    mbb = MB()
    BW1, BW2, LEA = '#6a4630', '#7d573c', '#5a2a22'
    BENCH_TOP = []
    for k in range(5):
        z = ZG + k * (ZGT - ZG) / 5
        d0 = 0.4 + k * 0.8
        for s_ in 'SE':
            if s_ == 'S':
                y1 = YS - d0
                P = lambda u, d, zz, y1=y1: (u, y1 - d, zz)
                ua, ub = -XO + 0.3, XO - 0.3
            else:
                x0 = XF + d0
                P = lambda u, d, zz, x0=x0: (x0 + d, u, zz)
                ua, ub = YS - d0 + 0.3, YN + d0 - 0.3

            def bb(u0, u1, da, db, za, zb, col, P=P):
                vs = [P(u, d, zz) for zz in (za, zb) for d in (da, db) for u in (u0, u1)]
                mbb.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)
            bb(ua, ub, 0.3, 0.65, z + 0.36, z + 0.42, BW1)                        # the seat board
            bb(ua + 0.05, ub - 0.05, 0.33, 0.62, z + 0.42, z + 0.455, LEA)         # the leather pad
            u = ua + 0.2
            while u < ub - 0.2:
                bb(u - 0.01, u + 0.01, 0.46, 0.48, z + 0.455, z + 0.462, '#2a1612')  # a button
                u += 0.35
            for j in range(5):                                                    # the slatted back
                zz = z + 0.5 + j * 0.09
                bb(ua, ub, 0.6, 0.64, zz, zz + 0.055, BW2 if j % 2 else BW1)
            u = ua
            while u <= ub:
                bb(u - 0.03, u + 0.03, 0.31, 0.64, z, z + 0.36, BW1)              # legs / standards
                mbb.cyl(P(u, 0.28, z + 0.5), P(u, 0.66, z + 0.5), 0.05, 0.05, BW2, n=8)   # the end scroll (arm)
                u += 3.6
            BENCH_TOP.append((s_, k, P, ua, ub, z + 0.455))
    mbb.build('benchdetail')
    # traces of the public, near the camera: a folded newspaper, a glove, a fan, two leaflets, a walking stick, a hat
    mbt = MB()
    rtr = random.Random(5)
    props = [('E', 0, -6.2), ('E', 1, -4.6), ('E', 0, -3.1), ('S', 0, 7.4), ('S', 1, 5.6), ('S', 0, 3.9), ('E', 2, -6.8), ('S', 2, 8.2)]
    for i, (s_, k, u) in enumerate(props):
        P, ua, ub, zt = next((b[2], b[3], b[4], b[5]) for b in BENCH_TOP if b[0] == s_ and b[1] == k)
        c = Vector(P(u, 0.47, zt))
        kind = i % 7
        if kind == 0:
            mbt.obox(c + Vector((0, 0, 0.006)), (0.16, 0.11, 0.006), rtr.uniform(0, 90), '#e8e2d0')          # newspaper
            mbt.obox(c + Vector((0, 0, 0.013)), (0.15, 0.1, 0.002), rtr.uniform(0, 90), '#cfc8b6')
        elif kind == 1:
            mbt.obox(c + Vector((0, 0, 0.01)), (0.05, 0.11, 0.012), rtr.uniform(0, 90), '#3a3330')           # a glove
        elif kind == 2:
            mbt.poly([tuple(c + Vector((0, 0, 0.01)))] + [tuple(c + Vector((0.18 * math.cos(math.radians(a)), 0.18 * math.sin(math.radians(a)), 0.01))) for a in range(0, 181, 30)],
                     [tuple(range(8))], '#d9a7a0')                                                              # a fan
        elif kind in (3, 4):
            lfp = leaflet(f'benchleaf{i}')
            lfp.scale = (0.714, 0.786, 1.0)
            lfp.location = c + Vector((0, 0, 0.004))
            lfp.rotation_euler = (0, 0, rtr.uniform(-1, 1))
        elif kind == 5:
            a_ = Vector(P(u + 0.2, 0.64, zt + 0.5))
            mbt.cyl(c + Vector((0, 0, -0.42)), a_, 0.012, 0.012, '#2a1a12', n=6)                                # a stick
        else:
            mbt.cyl(c, c + Vector((0, 0, 0.012)), 0.16, 0.16, '#202024', n=14)                                  # a hat
            mbt.cyl(c + Vector((0, 0, 0.012)), c + Vector((0, 0, 0.13)), 0.08, 0.085, '#26262a', n=12)
    mbt.build('traces')
    # -- the upper walls: pilasters every 3.2 m and a cornice shadow line; brass handles on the shut gallery doors
    mbw = MB()
    for s_ in 'NSEW':
        if s_ in 'NS':
            yy = YNO if s_ == 'N' else YSO
            sg = -1 if s_ == 'N' else 1
            u = -XO + 0.4
            while u < XO:
                mbw.box(u - 0.2, yy, ZGT + 0.3, u + 0.2, yy + sg * 0.14, ZC - 0.4, '#c3ae84')
                u += 3.2
            mbw.box(-XO, yy, ZC - 0.55, XO, yy + sg * 0.3, ZC - 0.35, '#e0d3b2')
            mbw.box(-XO, yy, ZC - 0.62, XO, yy + sg * 0.26, ZC - 0.55, '#9c8a66')
        else:
            xx = XO if s_ == 'E' else -XO
            sg = -1 if s_ == 'E' else 1
            u = YSO + 0.4
            while u < YNO:
                mbw.box(xx, u - 0.2, ZGT + 0.3, xx + sg * 0.14, u + 0.2, ZC - 0.4, '#c3ae84')
                u += 3.2
            mbw.box(xx, YSO, ZC - 0.55, xx + sg * 0.3, YNO, ZC - 0.35, '#e0d3b2')
            mbw.box(xx, YSO, ZC - 0.62, xx + sg * 0.26, YNO, ZC - 0.55, '#9c8a66')
    for ob in list(bpy.data.objects):
        if ob.name.startswith('og') and ob.type == 'MESH':
            bb_ = [ob.matrix_world @ Vector(v) for v in ob.bound_box]
            mn = Vector((min(v.x for v in bb_), min(v.y for v in bb_), min(v.z for v in bb_)))
            mx = Vector((max(v.x for v in bb_), max(v.y for v in bb_), max(v.z for v in bb_)))
            c = (mn + mx) / 2
            thin_x = (mx.x - mn.x) < 0.1
            # panel mouldings on every door and panel (shut), and a brass handle on the doors
            if thin_x:
                ins = -0.03 if c.x > 0 else 0.03
                for zz in (mn.z + 0.3, mn.z + 1.35):
                    mbw.box(c.x + ins - 0.01, mn.y + 0.15, zz, c.x + ins + 0.01, mx.y - 0.15, zz + 0.9, '#4a2f1d')
                mbw.box(c.x + ins * 1.6 - 0.012, c.y + 0.5, mn.z + 1.0, c.x + ins * 1.6 + 0.012, c.y + 0.56, mn.z + 1.08, NS['GOLD'])
            else:
                ins = -0.03 if c.y > 0 else 0.03
                for zz in (mn.z + 0.3, mn.z + 1.35):
                    mbw.box(mn.x + 0.15, c.y + ins - 0.01, zz, mx.x - 0.15, c.y + ins + 0.01, zz + 0.9, '#4a2f1d')
                mbw.box(c.x + 0.5, c.y + ins * 1.6 - 0.012, mn.z + 1.0, c.x + 0.56, c.y + ins * 1.6 + 0.012, mn.z + 1.08, NS['GOLD'])
    # brass spittoons at 8 aisle ends; three page stools on the dais steps
    for i, (x, y) in enumerate(((-3.9, -1.0), (3.9, -1.0), (-5.0, -2.6), (5.0, -2.6), (-6.1, -4.1), (6.1, -4.1), (-1.0, -1.3), (1.0, -1.3))):
        mbw.cyl((x, y, 0.0), (x, y, 0.16), 0.11, 0.13, '#b08a3e', n=12)
        mbw.cyl((x, y, 0.16), (x, y, 0.2), 0.09, 0.07, '#8a6a2c', n=12)
    for x in (-2.0, 0.0, 2.0):
        mbw.box(x - 0.16, 3.25, 0.0, x + 0.16, 3.5, 0.42, NS['DESK_DK'])
        mbw.box(x - 0.18, 3.23, 0.42, x + 0.18, 3.52, 0.46, NS['LEATHER'])
    mbw.build('roomdetail')
    # -- light. S1: bone daylight through the skylight, the pane bars throwing a soft grid on the carpet; S3: greyer and
    # 0.7 stop darker, teal-grey shadows, a low grey-gold shaft, the gas globes lit
    bpy.data.objects['sun'].data.energy = 0.0
    skc = ('#eeeae0', '#e4e2da', '#d6d8d0', '#f4f0e6', '#b4c2be') if DEBATE else ('#d4d6d2', '#cacdca', '#bcc2c0', '#dadbd6', '#9aaaa8')
    for i, m_ in enumerate(NS['SKP']):
        m_.node_tree.nodes['Emission'].inputs['Color'].default_value = lin(skc[i])
        m_.node_tree.nodes['Emission'].inputs['Strength'].default_value = 1.1 if DEBATE else 0.7
        m_.shadow_method = 'NONE'
    NS['SKM'].shadow_method = 'NONE'
    NS['EMB'].node_tree.nodes['Emission'].inputs['Color'].default_value = lin('#9fb7b2')
    NS['SKM'].node_tree.nodes['Emission'].inputs['Color'].default_value = lin('#ede7dc')
    dim = 1.0 if DEBATE else 0.62
    sk = bpy.data.lights.new('skylight', 'AREA')
    sk.shape, sk.size, sk.size_y = 'RECTANGLE', 15.0, 11.0
    sk.energy, sk.color = (2300 * dim, (0.95, 0.95, 0.92)) if DEBATE else (2300 * dim, (0.84, 0.89, 0.91))
    sko = bpy.data.objects.new('skylight', sk)
    sc.collection.objects.link(sko)
    sko.location = (0, 0, ZC - 0.1)
    fp = bpy.data.lights.new('floorpool', 'SPOT')                   # above the glass: the iron bars cast the pane grid
    fp.energy, fp.color, fp.spot_size, fp.spot_blend, fp.shadow_soft_size = 14000 * dim, (0.97, 0.96, 0.92) if DEBATE else (0.86, 0.9, 0.93), math.radians(80), 0.6, 0.12
    fpo = bpy.data.objects.new('floorpool', fp)
    sc.collection.objects.link(fpo)
    fpo.location = (0.5, 0.0, ZC + 1.6)
    gfill = bpy.data.lights.new('galfill', 'AREA')
    gfill.size, gfill.energy, gfill.color = 24.0, 1300 * dim, (0.92, 0.93, 0.92) if DEBATE else (0.8, 0.88, 0.89)
    gfo = bpy.data.objects.new('galfill', gfill)
    sc.collection.objects.link(gfo)
    gfo.location = (0, 0, ZC - 1.5)
    if not DEBATE:
        lo_ = bpy.data.lights.new('lowsun', 'SPOT')
        lo_.energy, lo_.color, lo_.spot_size, lo_.spot_blend = 2600, (1.0, 0.86, 0.68), math.radians(22), 0.9
        loo = bpy.data.objects.new('lowsun', lo_)
        sc.collection.objects.link(loo)
        loo.location = (-6, -4, ZC + 0.5)
        loo.rotation_euler = (Vector((3.0, 4.5, 0.5)) - loo.location).to_track_quat('-Z', 'Y').to_euler()
    GASM = emat('gasglobe', '#ffe2b8', 2.0 if not DEBATE else 0.6)
    for i, (x, y) in enumerate([(-XF - 0.1, yy) for yy in (-5, 0, 5)] + [(XF + 0.1, yy) for yy in (-5, 0, 5)] + [(xx, YS - 0.1) for xx in (-6, 0, 6)] + [(xx, YN + 0.1) for xx in (-7, 7)]):
        inw = Vector((1 if x < -XF + 1 else (-1 if x > XF - 1 else 0), 1 if y < YS + 1 else (-1 if y > YN - 1 else 0), 0))
        p = Vector((x, y, ZG - 0.9)) + inw * 0.45
        gb = ico(f'gasglobe{i}', tuple(p), 0.13, '#ffffff', 1)
        gb.data.materials.clear()
        gb.data.materials.append(GASM)
        gb.visible_shadow = False
        cyl(f'gasarm{i}', tuple(p - inw * 0.45), tuple(p - Vector((0, 0, 0.12))), 0.02, 0.02, NS['GOLD'], n=5)
        if not DEBATE and i % 3 == 0:
            gl_ = bpy.data.lights.new(f'gaslt{i}', 'POINT')
            gl_.energy, gl_.color, gl_.shadow_soft_size = 60, (1.0, 0.8, 0.55), 0.13
            gl_.use_shadow = False
            glo = bpy.data.objects.new(f'gaslt{i}', gl_)
            sc.collection.objects.link(glo)
            glo.location = p + inw * 0.2
    # -- desk tops dressed (papers, journals, inkstands)
    mbd = MB()
    rd = random.Random(31)
    for (root, x, y, z, ar, row) in DESKS:
        R_ = Matrix.Rotation(ar, 3, 'Z')
        for _ in range(rd.randint(1, 3)):
            lx, ly = rd.uniform(-0.25, 0.25), rd.uniform(-0.15, 0.15)
            c = Vector((x, y, z)) + R_ @ Vector((lx, ly, 0.765))
            kind = rd.random()
            if kind < 0.55:
                mbd.obox(c, (0.11, 0.075, 0.004), math.degrees(ar) + rd.uniform(-20, 20), rd.choice(('#ece6d6', '#e2dccb', '#f0ead8')))
            elif kind < 0.8:
                mbd.obox(c + Vector((0, 0, 0.02)), (0.1, 0.07, 0.02), math.degrees(ar) + rd.uniform(-15, 15), rd.choice(('#5a2a22', '#2e3a4a', '#3a3226')))
            else:
                mbd.obox(c + Vector((0, 0, 0.02)), (0.035, 0.035, 0.025), math.degrees(ar), '#2a2826')
    mbd.build('desktops')
    # round 5 (Dec 2): the Senate rebuilt (senate_r5.py: s1 dolly, s3 roll call, s4a tally, s4b gavel); SEN5=0 = rounds 2-4
    if os.environ.get('SEN5', '1') == '1':
        exec(compile(open(os.path.join(HERE, 'senate_r5.py'), encoding='utf-8').read(), os.path.join(HERE, 'senate_r5.py'), 'exec'), globals())
    else:
        # -- the senators (winter: no boaters; 80% bare heads, grey and white hair, some bald), seated cells picked by bearing
        SEN_SIT = [('fh_gent_d', 22), ('fh_gent_e', 20), ('fh_gent_h', 22), ('fh_gent_j', 16), ('nyc_gent_sit', 20)]
        SEN = ('nyc_gent', 'gentleman', 'businessman', 'preacher')

        def pick_sen(avoid):
            r = rp.random() * sum(w for n_, w in SEN_SIT if n_ != avoid)
            for n_, w in SEN_SIT:
                if n_ == avoid:
                    continue
                r -= w
                if r <= 0:
                    return n_
            return SEN_SIT[0][0]
        occ = 0.95 if DEBATE else 1.01
        seated = []
        last = None
        for (root, x, y, z, ar, row) in DESKS:
            if rp.random() > occ:
                continue
            chair = Vector((x + 0.6 * math.sin(ar), y - 0.6 * math.cos(ar), z))
            face = math.degrees(math.atan2(-math.sin(ar), math.cos(ar)))
            for ch in root.children:
                if any(ch.name.endswith(s) for s in ('seat', 'cbase', 'cback', 'carm-1', 'carm1')):
                    ch.hide_render = True
            nm_ = pick_sen(last)
            last = nm_
            seated.append((root, chair, face, ar, nm_))
        # S1: the senator on his feet speaking (second row, right of the aisle, toward the chair); four turn toward him
        risers = {}
        turners = {}
        if DEBATE:
            spk_ = Vector((3.9, -2.6, 0.2))
            near_s = sorted(seated, key=lambda s: (s[1] - spk_).length)[1:5]
            for i, s in enumerate(near_s):
                turners[id(s)] = BT['speak'][0] + 0.5 + i * 0.9
        else:
            # S3: 13 rise in turn, sweeping left to right across the arc as the camera sees it, never two within 0.4 s
            cand = [s for s in seated if (s[1] - CAMPT).length < 17]
            rr_ = random.Random(57)
            rr_.shuffle(cand)
            cand = cand[:13]
            cam_dir = (Vector((-2.0, 2.5, 1.0)) - CAMPT).to_2d().normalized()
            cand.sort(key=lambda s: -(cam_dir.x * (s[1] - CAMPT).y - cam_dir.y * (s[1] - CAMPT).x))
            r0, r1 = BT['rise']
            for i, s in enumerate(cand):
                risers[id(s)] = r0 + (r1 - r0 - 1.6) * i / (len(cand) - 1) + rr_.uniform(-0.05, 0.05)
        n_sen = 0
        for s in seated:
            root, chair, face, ar, nm_ = s
            cell, flip = pick(nm_, face, chair, CAMPT, 'ps')
            nm = f'sen{root.name}'
            br = (rp.uniform(0.004, 0.008), rp.uniform(3.5, 5), rp.uniform(0, 6.3))
            sz = rp.uniform(0.96, 1.03)
            if id(s) in risers:
                t0 = risers[id(s)]
                stn = rp.choice(SEN)
                side = Vector((math.cos(ar), math.sin(ar), 0)) * 0.42           # beside the chair (along the row), not on it
                foot2 = chair + side
                sc2, sf2 = pick(stn, face, foot2, CAMPT)
                up = rp.uniform(1.4, 2.2)
                ob_ = hero(nm, chair, CAMPT, [(0, nm_, cell, flip), (t0, stn, sc2, sf2), (t0 + up, nm_, cell, flip)], 1.7, sz,
                           off=lambda t, t0=t0, up=up, d=foot2 - chair: (d if t0 <= t < t0 + up else Vector()) +
                           (Vector((0, 0, -0.015)) if t0 - 2 / FPS <= t < t0 else Vector()), breath=br)
            elif id(s) in turners:
                t0 = turners[id(s)]
                to_s = (Vector((3.9, -2.6)) - chair.to_2d())
                c2, f2 = pick(nm_, math.degrees(math.atan2(to_s.x, to_s.y)), chair, CAMPT, 'ps')
                if c2 == cell and f2 == flip:
                    c2, f2 = 'ps1', not flip
                hero(nm, chair, CAMPT, [(0, nm_, cell, flip), (t0, nm_, c2, f2)], 1.7, sz,
                     off=lambda t, t0=t0: Vector((0, 0, -0.012)) if t0 - 2 / FPS <= t < t0 else Vector(), breath=br)
            else:
                o = scard(nm, nm_, cell, flip, chair, CAMPT, 1.7, sz, br)
                o.location = anchored(nm_, cell, flip, chair, CAMPT, 1.7, sz)
            n_sen += 1
        print('Senate: seated', n_sen, 'risers', len(risers), sorted(round(v, 2) for v in risers.values()), flush=True)
        if DEBATE:
            spk_ = Vector((3.9, -2.6, 0.2))
            a_ = BT['speak']
            hero('speaking', spk_, CAMPT, [(0, 'businessman', 'pa1', True), (a_[1], 'businessman', 'pa2', True), (a_[2], 'businessman', 'pa1', True)],
                 1.7, 1.02, breath=(0.006, 4.2, 0.3))
            # a page carries a note from the dais steps to a desk on the east side (the profile walk, 1.1 m/s), stops at it
            wk = walker('page', 'nyc_clerk', [(1.2, 3.3), (3.4, 1.2), (5.6, -1.2)], 1.6, 1.1, size=0.85)
            life('page', roll=False)
        # the clerk at the dais (S3: his head turns with the roll, every 1.6 s), the presiding officer, a second clerk
        clerk = Vector((0.9, 4.15, 0.3))
        cc_, cf_ = pick('gentleman', 180, clerk, CAMPT)
        st_ = [(0, 'gentleman', cc_, cf_)]
        if not DEBATE:
            for k in range(5):
                t0 = 1.5 + k * 1.6
                st_ += [(t0, 'gentleman', 'ta2', k % 2 == 0), (t0 + 0.8, 'gentleman', cc_, cf_)]
        hero('clerk', clerk, CAMPT, st_, 1.7)
        scard('presiding', 'businessman', pick('businessman', 180, (0, 6.3), CAMPT)[0], False, Vector((0.0, 6.3, 0.85)), CAMPT, 1.7)
        scard('clerk2', 'nyc_gent', pick('nyc_gent', 180, (-1.6, 4.1), CAMPT)[0], True, Vector((-1.6, 4.1, 0.3)), CAMPT, 1.7)
        # the leaflet left on the south cap: one corner 3 cm over the inner edge (curled up 1 cm), a soft contact shadow
        yaw0 = 17.0 if DEBATE else -24.0
        hx_, hy_ = 0.075, 0.11
        ext = hx_ * abs(math.sin(math.radians(yaw0))) + hy_ * math.cos(math.radians(yaw0))
        LEAF0 = Vector((8.80 if DEBATE else 9.40, YS + 0.05 + 0.03 - ext, ZCAP + 0.0025))
        lf = leaflet('leaflet')
        lf.scale = (0.714, 0.786, 1.0)
        lf.location = LEAF0
        lf.rotation_euler = (math.radians(1.5), 0, math.radians(yaw0))
        shq = quad('leafshadow', LEAF0 - Vector((0, 0, 0.0018)), (math.cos(math.radians(yaw0)), math.sin(math.radians(yaw0)), 0),
                   (-math.sin(math.radians(yaw0)), math.cos(math.radians(yaw0)), 0), 0.19, 0.26, grad_mat('leafsh', '#2a2418', 0.0, 0.35, power=1.2))
        shq.visible_shadow = False
        RAILOBS = ['capdetail_near', 'paraS', 'paraE']                 # the near rail (the foreground): south and east
        if DEBATE:
            # S1: drift left along the south rail (same aim) to the rack; then sink and turn to the grazing end frame, 37 cm
            # over the cap, the leaflet in the lower third, sharp; still creeping at the end
            r0_, r1_ = BT['rack']
            keys = [(0.0, Vector((11.05, -9.0, 7.78)), Vector((-2.0, 2.5, 1.7))), (BT['drift'], Vector((10.2, -8.9, 7.35)), Vector((-2.0, 2.5, 1.9))),
                    (r1_ + 0.15, Vector((9.6, -8.76, 6.64)), Vector((7.2, -5.2, 5.75))), (N / FPS, Vector((9.5, -8.74, 6.6)), Vector((7.1, -5.1, 5.72)))]
            raw = []
            for f in range(NK):
                t = f / FPS
                i = min(max([j for j in range(len(keys)) if keys[j][0] <= t] or [0]), len(keys) - 2)
                (ta, pa, aa), (tb, pb, ab) = keys[i], keys[i + 1]
                u = min(1.0, max(0.0, (t - ta) / (tb - ta)))
                raw.append((pa.lerp(pb, u), aa.lerp(ab, u)))
            sig = 10
            CUSTOM['s1'] = []
            for f in range(NK):
                ws, ap_, aa_ = 0.0, Vector(), Vector()
                for g in range(f - 3 * sig, f + 3 * sig + 1):
                    gg = min(NK - 1, max(0, g))
                    w_ = math.exp(-0.5 * ((g - f) / sig) ** 2)
                    if g > NK - 1:                                    # extrapolate past the end: still creeping
                        d_ = raw[-1][0] - raw[-2][0]
                        ap_ += (raw[-1][0] + d_ * (g - NK + 1)) * w_
                        aa_ += raw[-1][1] * w_
                    else:
                        ap_ += raw[gg][0] * w_
                        aa_ += raw[gg][1] * w_
                    ws += w_
                CUSTOM['s1'].append((ap_ / ws, aa_ / ws, 28))
            FOCUS['s1'] = [(0.0, Vector((0, 0, 1.0))), (r0_, Vector((0, 0, 1.0))), (r1_, LEAF0)]
            FSTOP['s1'] = 2.8
        else:
            # S3 + S4 (one shot): the hold with a very slow push; the draught; the slip over the inner edge; the camera moves
            # forward over the cap and tilts down after it; the falling-leaf swing out and back; the sheet at the lens; black
            lift, sl, clr, sw1, bk, cv = BT['lift'], BT['slip'], BT['clear'], BT['swing1'], BT['back'], BT['cover']
            cam0, aim0 = Vector((11.05, -9.0, 7.78)), Vector((-2.0, 2.5, 1.7))
            push = (aim0 - cam0).normalized() * 0.3
            q_rest = Matrix.Rotation(math.radians(yaw0), 4, 'Z').to_quaternion()
            P_slip = LEAF0 + Vector((-0.35, 1.0, -0.6))                  # tipped over the edge, sliding off inward
            P_sw = Vector((7.0, -5.6, 5.5))
            q_slip = (Matrix.Rotation(math.radians(-40), 4, 'X') @ Matrix.Rotation(math.radians(yaw0), 4, 'Z')).to_quaternion()
            q_sw = (Matrix.Rotation(math.radians(35), 4, 'Y') @ Matrix.Rotation(math.radians(yaw0 + 100), 4, 'Z')).to_quaternion()
            CAMP, AIMP, LP, LQ = [], [], [], []
            for f in range(NK):
                t = f / FPS
                # the camera path (raw; smoothed below)
                if t < sl - 0.25:
                    u = t / (sl - 0.25)
                    cp = cam0 + push * 0.9 * (0.6 * u + 0.4 * u * u)
                elif t < clr + 0.1:
                    u = smoother((t - (sl - 0.25)) / (clr + 0.1 - (sl - 0.25)))
                    cp = (cam0 + push * 0.9).lerp(Vector((8.9, -7.45, 7.45)), u)
                elif t < bk:
                    u = smoother((t - clr - 0.1) / (bk - clr - 0.1))
                    cp = Vector((8.9, -7.45, 7.45)).lerp(Vector((8.6, -6.8, 6.85)), u)
                else:
                    cp = Vector((8.6, -6.8, 6.85)) + Vector((-0.02, 0.015, -0.01)) * smoother((t - bk) / (cv - bk))
                CAMP.append(cp)
                # the leaflet
                if t < sl:
                    p, q = LEAF0.copy(), q_rest.copy()
                    if t >= lift:
                        k_ = (t - lift) / (sl - lift)
                        beat = abs(math.sin(math.pi * 3 * k_)) * (0.4 + 0.6 * k_)
                        q = (Matrix.Rotation(math.radians(-4.0 * beat), 4, 'X') @ q_rest.to_matrix().to_4x4()).to_quaternion()
                        p = LEAF0 + Vector((0, 0, 0.005 * beat))
                elif t < clr:
                    u = smoother((t - sl) / (clr - sl))
                    p = LEAF0.lerp(P_slip, u)
                    q = q_rest.slerp(q_slip, u)
                elif t < sw1:
                    u = (t - clr) / (sw1 - clr)
                    us = smoother(u)
                    p = P_slip.lerp(P_sw, us) + Vector((0.25, -0.15, 0.0)) * math.sin(math.pi * u)
                    q = q_slip.slerp(q_sw, us)
                else:
                    p, q = P_sw, q_sw
                LP.append(p)
                LQ.append(q)
            # the return swing and the lens: the second half is keyed against the (smoothed) camera
            def smooth(vs, sig):
                out = []
                for f in range(len(vs)):
                    ws = vsum = 0.0
                    acc = Vector()
                    for g in range(max(0, f - 3 * sig), min(len(vs), f + 3 * sig + 1)):
                        w_ = math.exp(-0.5 * ((g - f) / sig) ** 2)
                        acc += vs[g] * w_
                        ws += w_
                    out.append(acc / ws)
                return out
            CAMP = smooth(CAMP, 4)
            fsw, fbk, fcv = F_(sw1), F_(bk), F_(cv)
            for f in range(fsw, NK):
                t = f / FPS
                cp = CAMP[f]
                if t < bk:
                    u = (t - sw1) / (bk - sw1)
                    tgt = cp + (P_sw - cp).normalized() * 0.55 + Vector((0, 0, 0.1))
                    LP[f] = P_sw.lerp(tgt, smoother(u)) + Vector((-0.2, 0.25, 0.12)) * math.sin(math.pi * u)
                    fwd_ = (P_sw - cp).normalized()
                    q_face = fwd_.to_track_quat('-Z', 'Y')
                    LQ[f] = q_sw.slerp(q_face, smoother(u))
                else:
                    u = min(1.0, (t - bk) / (cv - bk - 2 / FPS))          # full frame for the last 2 frames before black
                    fwd_ = (P_sw - cp).normalized()
                    p0 = cp + fwd_ * 0.55 + Vector((0, 0, 0.1))
                    LP[f] = p0.lerp(cp + fwd_ * 0.045, u ** 1.6)
                    LQ[f] = fwd_.to_track_quat('-Z', 'Y')
            # the aim: the floor until the slip, then onto the sheet with a 4-frame lag
            fs = F_(sl)
            for f in range(NK):
                t = f / FPS
                if t < sl:
                    AIMP.append(aim0.copy())
                else:
                    g = max(fs, f - (2 if t < clr else 0))
                    w_ = smoother((t - sl) / 0.3)
                    inward = Vector((-0.6, 0.8, 0.0)) * 0.5 * (1 - smoother((t - clr) / (bk - clr)))   # keep the cap out of the frame
                    AIMP.append(aim0.lerp(LP[g] + inward, w_))
            AIMP = smooth(AIMP, 2)
            CUSTOM['s3'] = [(CAMP[f], AIMP[f], 28) for f in range(NK)]
            for f in range(NK):
                lf.location = LP[f]
                lf.rotation_mode = 'QUATERNION'
                lf.rotation_quaternion = LQ[f]
                lf.keyframe_insert('location', frame=f)
                lf.keyframe_insert('rotation_quaternion', frame=f)
            show_between(shq, -1e9, sl)
            fc_ = F_(cv)
            leaf_dark([(0, 1.0), (fc_ - 6, 1.0), (fc_ - 1, 0.05), (fc_, 0.0)])
            blk = quad('black', (0, 0, -0.02), (1, 0, 0), (0, 1, 0), 0.2, 0.2, emat('blackm', '#000000', 0.0))
            blk.parent = sc.camera
            show_between(blk, cv, 1e9)
            FOCUS['s3'] = [(0.0, Vector((0, 0, 1.0))), (sl, Vector((0, 0, 1.0))), (sl + 10 / FPS, 'leafob')]
            FSTOP['s3'] = 2.8
            LEAF_OB = lf
    LOOK = dict(sky=('#101214', '#101214'), haze=(14.0, 70.0, 0.22 if DEBATE else 0.3), hazec='#d9dcd6' if DEBATE else '#aebcbc',
                fillc='#a9b4b0' if DEBATE else '#5d6f72', fill=0.35 if DEBATE else 0.3)
    SENATE_RULES = {NS['WALL']: (0.10, 0.4, None, 1.0), NS['PARA']: (0.08, 0.4, None, 1.0), NS['CEIL']: (0.08, 0.3, None, 1.0),
                    NS['PANEL']: (0.08, 0.6, None, 1.0), NS['DESK']: (0.07, 1.5, None, 1.0), NS['DESK_DK']: (0.07, 1.5, None, 1.0),
                    NS['LEATHER']: (0.08, 1.5, None, 1.0), NS['DRAPE']: (0.12, 1.0, None, 1.0)}
    # dust motes in the skylight's column
    SPECKM = emat('speck', '#f4f2ea', 1.6)
    r_ = random.Random(6)
    for k in range(60):
        s_ = 0.02 * r_.uniform(0.6, 1.4)
        b = Vector((r_.uniform(-6, 6), r_.uniform(-6, 6), r_.uniform(1.5, 9)))
        ob = mesh_from(f'speck{k}', [(0, 0, 0), (s_, 0, s_ * 0.4), (s_ * 0.3, 0, s_)], [(0, 1, 2)], '#ffffff')
        ob.data.materials.clear()
        ob.data.materials.append(SPECKM)
        ob.visible_shadow = False
        ph = r_.uniform(0, 6.3)
        for f in KF:
            t = TQ[f]
            ob.location = b + Vector((0.04 * t + 0.05 * math.sin(t * 0.9 + ph), 0.03 * math.cos(t * 0.7 + ph), -0.02 * t))
            ob.rotation_euler = (t + ph, ph, t * 0.7)
            ob.keyframe_insert('location', frame=f)
            ob.keyframe_insert('rotation_euler', frame=f)
        _const(ob)

# =====================================================================================================================
# SANTA MESA, the edge of Manila, about 8:30 p.m., Feb 4, 1899. No moon (it rose after midnight, FACTS C2): the lantern,
# the stars and Manila's faint glow. The post: a bamboo fence, a sandbag breastwork by a dirt road, paddies beyond.
else:
    # round 2: night values (a pale dusty road over dark paddies, a paler horizon band), the ground dressed at the post,
    # flat layered smoke, the far line in three depths. North (the soldiers' side) is frame right in N1, N3 and N4.
    rs = random.Random(1899)
    GROUND, DIRT, PADDY = '#141a28', '#3c4660', ('#161d2e', '#181f30', '#141b2b', '#1a2132')
    DIKE, DIKE_TOP = '#222b40', '#2e3852'
    EARTH, SANDB = '#4a3c2c', '#8a7a5c'
    BAMBOO, BAMBOO_DK, LEAF, LEAF_DK = '#8a7a50', '#6e6040', '#3a4a30', '#2c3826'
    mbg = MB()
    mbg.box(-3000, -3000, -0.2, 3000, 3000, -0.02, GROUND)
    for i in range(-30, 31):
        for j in range(-6, 46):
            x0, y0 = i * 18.0 + rs.uniform(-1, 1), j * 14.0 + rs.uniform(-1, 1)
            if -24 < x0 < 6 and -20 < y0 < 400:
                if not (x0 < -4 or x0 > 2):
                    continue
            if -48 < x0 < 12 and -34 < y0 < 10:
                continue                                          # the village (Santol)
            mbg.box(x0 + 0.35, y0 + 0.35, -0.02, x0 + 17.65, y0 + 13.65, 0.0, rs.choice(PADDY))
            if abs(x0) < 400 and y0 < 640:
                mbg.box(x0, y0, -0.02, x0 + 18, y0 + 0.35, 0.22, DIKE)
                mbg.box(x0, y0 + 0.05, 0.22, x0 + 18, y0 + 0.3, 0.235, DIKE_TOP)
                mbg.box(x0, y0, -0.02, x0 + 0.35, y0 + 14, 0.22, DIKE)
    # the road: dusty pale, north into the dark (a slight bend); two wheel ruts and a hoof-pocked centre
    pts = [(0.6 + 1.2 * math.sin(y / 90.0), y) for y in range(-40, 900, 4)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        mbg.poly([(xa - 2.1, ya, 0.01), (xa + 2.1, ya, 0.01), (xb + 2.1, yb, 0.01), (xb - 2.1, yb, 0.01)], [(0, 1, 2, 3)], DIRT)
        for o in (-0.8, 0.8):
            mbg.poly([(xa + o - 0.12, ya, 0.012), (xa + o + 0.12, ya, 0.012), (xb + o + 0.12, yb, 0.012), (xb + o - 0.12, yb, 0.012)], [(0, 1, 2, 3)], '#323b52')
    # (Dec 2, FIXES_V2 #15) a raised earthen footpath (pilapil) from the north-west joining the road at SJ: the four come
    # down it in N2 at ~42 deg to the lens, so they walk on the 3/4 front kit (wa, legs alternate, rifle stays on one
    # shoulder) instead of the square-on ga kit (whose mirrored half swapped the rifle's shoulder every step)
    for (sa, za), (sb, zb) in (((0.0, 0.02), (2.5, 0.24)), ((2.5, 0.24), (70.0, 0.24))):
        pa_, pb_ = SJ - SD * sa, SJ - SD * sb
        nx = Vector((-SD.y, SD.x))
        for (wa_, za_), (wb_, zb_) in (((0.75, za), (0.75, zb)), ((-0.75, za), (-0.75, zb))):
            mbg.poly([(*(pa_ + nx * wa_), za_), (*(pa_ + nx * wa_ * 1.6), -0.02), (*(pb_ + nx * wb_ * 1.6), -0.02),
                      (*(pb_ + nx * wb_), zb_)], [(0, 1, 2, 3)], DIKE)
        mbg.poly([(*(pa_ - nx * 0.75), za), (*(pa_ + nx * 0.75), za), (*(pb_ + nx * 0.75), zb), (*(pb_ - nx * 0.75), zb)],
                 [(0, 1, 2, 3)], DIRT)
    for k in range(40):                                          # stones and darker patches on the footpath
        s_, o_ = rs.uniform(1.0, 30.0), rs.uniform(-0.6, 0.6)
        c_ = SJ - SD * s_ + Vector((-SD.y, SD.x)) * o_
        z_ = 0.02 + 0.22 * min(1.0, s_ / 2.5) + 0.004
        r_ = rs.uniform(0.04, 0.12)
        mbg.poly([(c_.x - r_, c_.y - r_ * 0.7, z_), (c_.x + r_, c_.y - r_ * 0.6, z_), (c_.x, c_.y + r_, z_)], [(0, 1, 2)], '#333c54')
    for k in range(60):                                          # hoof pocks near the post
        x, y = 0.6 + rs.uniform(-0.3, 0.3), rs.uniform(-6, 14)
        mbg.poly([(x - 0.05, y - 0.04, 0.013), (x + 0.05, y - 0.04, 0.013), (x, y + 0.05, 0.013)], [(0, 1, 2)], '#333c54')
    # the water main on its berm, crossing under the road at y 14
    for x0, x1 in ((-260, -2.6), (3.8, 260)):
        mbg.poly([(x0, 12.8, 0.0), (x1, 12.8, 0.0), (x1, 13.6, 0.6), (x0, 13.6, 0.6)], [(0, 1, 2, 3)], '#232a3a')
        mbg.poly([(x0, 13.6, 0.6), (x1, 13.6, 0.6), (x1, 15.2, 0.0), (x0, 15.2, 0.0)], [(0, 1, 2, 3)], '#1e2534')
        mbg.cyl((x0, 14.0, 0.85), (x1, 14.0, 0.85), 0.36, 0.36, '#3a3c3e', n=10)
    mbg.build('ground')
    # the post: the breastwork, slumped sandbags with stitched seams, stones, dry grass, a tin cup and a blanket roll
    lm = Lumps()
    for k in range(9):
        u = k / 8
        x = -2.3 + 2.5 * u
        y = 1.15 + 0.35 * math.sin(math.pi * u)
        lm.add((x, y + 0.25, 0.1), 0.55, (1.0, 0.8, 0.45), seed=k, yaw=rs.uniform(0, 90))
    lm.build('earth', EARTH)
    sb = Lumps()
    for row in range(3):
        for k in range(8 - row):
            u = (k + 0.5 * row) / 7.5
            x = -2.25 + 2.45 * u
            y = 1.05 + 0.35 * math.sin(math.pi * u) - 0.05 * row
            sb.add((x, y, 0.2 + row * 0.22), 0.2, (1.5, 0.75, 0.55), seed=100 + row * 10 + k, sub=2, jit=0.06,
                   yaw=math.degrees(math.atan2(0.35 * math.pi * math.cos(math.pi * u) / 7.5, 2.45 / 7.5)) + rs.uniform(-6, 6))
    # the comrade's seat at the breastwork's south end: a low pile (hides him below the chest)
    for (x, y, z, yaw) in ((-2.05, -0.9, 0.11, 30), (-2.0, -1.25, 0.11, 10), (-2.05, -0.55, 0.11, 80), (-2.0, -1.0, 0.33, 20),
                           (-2.02, -0.7, 0.33, 75), (-2.05, -0.85, 0.55, 40), (0.95, 0.4, 0.11, 70), (1.25, 0.1, 0.1, 15), (1.05, -0.25, 0.09, 50)):
        sb.add((x, y, z), 0.2, (1.5, 0.75, 0.55 if z > 0.2 else 0.42), seed=int(x * 100 + y * 10), sub=2, jit=0.08, yaw=yaw)
    sb.build('sandbags', SANDB)
    mbd = MB()
    for (x, y, yaw) in ((0.95, 0.4, 70), (1.25, 0.1, 15), (1.05, -0.25, 50), (-2.0, -1.0, 20)):
        R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        c = Vector((x, y, 0.2 if y > -0.9 else 0.42))
        mbd.poly([c + R_ @ Vector((-0.28, 0.0, 0.0)), c + R_ @ Vector((0.28, 0.0, 0.0)), c + R_ @ Vector((0.28, 0.005, 0.02)), c + R_ @ Vector((-0.28, 0.005, 0.02))],
                 [(0, 1, 2, 3)], '#5e5038')                                       # the stitched seams (a dark line)
    for k in range(14):                                                           # stones
        a_ = rs.uniform(0, 2 * math.pi)
        d_ = rs.uniform(0.6, 3.5)
        c = Vector((0.3 + math.cos(a_) * d_, 0.2 + math.sin(a_) * d_, 0.0))
        s_ = rs.uniform(0.04, 0.11)
        mbd.obox(c + Vector((0, 0, s_ * 0.4)), (s_, s_ * 0.8, s_ * 0.5), rs.uniform(0, 90), rs.choice(('#5a5448', '#4a463e', '#6a6458')))
    for k in range(40):                                                           # dry grass tufts at the breastwork foot
        u = rs.uniform(0, 1)
        x = -2.4 + 2.7 * u + rs.uniform(-0.1, 0.1)
        y = 0.75 + 0.35 * math.sin(math.pi * u) + rs.uniform(-0.15, 0.05)
        for j in range(3):
            a_ = rs.uniform(-0.5, 0.5)
            h_ = rs.uniform(0.12, 0.28)
            mbd.poly([(x, y, 0), (x + 0.02, y, 0), (x + math.sin(a_) * h_, y + rs.uniform(-0.03, 0.03), h_)], [(0, 1, 2)], rs.choice(('#7a6a44', '#8a7a50', '#5e5236')))
    # the tin cup and the blanket roll on the breastwork; the haversack hangs on the lantern post
    mbd.cyl((-1.95, 1.2, 0.86), (-1.95, 1.2, 0.95), 0.04, 0.045, '#8a8a84', n=10)
    mbd.cyl((-1.7, 1.15, 0.86), (-1.05, 1.32, 0.88), 0.09, 0.09, '#5a4a3a', n=10)
    for k in range(3):
        mbd.cyl((-1.65 + k * 0.25, 1.17 + k * 0.06, 0.86), (-1.65 + k * 0.25 + 0.02, 1.17 + k * 0.06, 0.86), 0.095, 0.095, '#3a2e22', n=10)
    if CAMN != 'n4':
        mbd.box(0.31, 1.40, 1.25, 0.35, 1.62, 1.6, '#6a5a3e')                     # the haversack, its flap, the strap
        mbd.box(0.30, 1.40, 1.5, 0.36, 1.62, 1.6, '#5a4c34')
        mbd.box(0.34, 1.49, 1.6, 0.36, 1.53, 2.05, '#4a3e2c')
    # ground texture up the road (stones and darker rut patches) for the long lenses
    for k in range(140):
        y_ = rs.uniform(8, 70)
        x_ = 0.6 + 1.2 * math.sin(y_ / 90.0) + rs.uniform(-1.9, 1.9)
        s_ = rs.uniform(0.05, 0.16)
        mbd.obox((x_, y_, 0.02), (s_, s_ * 0.8, 0.02), rs.uniform(0, 90), rs.choice(('#2c3448', '#4a5470', '#333b52')))
    mbd.build('postdressing')
    # (N4 round 3: the lantern post moved behind him, so the shot aims into darkness, never at a light)
    LOFF = Vector((-2.6, -2.0, 0.0)) if CAMN == 'n4' else Vector()
    LAMP = Vector((0.12, 1.25, 1.95)) + LOFF
    mbp = MB()
    mbp.box(0.35, 1.45, 0.0, 0.47, 1.57, 2.25, '#4a3a28')
    mbp.box(0.0, 1.47, 2.12, 0.5, 1.55, 2.2, '#4a3a28')
    mbp.cyl((0.12, 1.25, 2.15), (0.12, 1.25, LAMP.z + 0.22), 0.006, 0.006, '#222222', n=4)
    mbp.cyl((0.12, 1.25, LAMP.z - 0.16), (0.12, 1.25, LAMP.z - 0.12), 0.07, 0.07, '#2a2420', n=8)
    mbp.cyl((0.12, 1.25, LAMP.z + 0.12), (0.12, 1.25, LAMP.z + 0.2), 0.06, 0.02, '#2a2420', n=8)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        mbp.box(0.12 + 0.065 * math.cos(a) - 0.006, 1.25 + 0.065 * math.sin(a) - 0.006, LAMP.z - 0.12,
                0.12 + 0.065 * math.cos(a) + 0.006, 1.25 + 0.065 * math.sin(a) + 0.006, LAMP.z + 0.12, '#2a2420')
    mbp.build('lanternpost').location = LOFF
    GLASS = emat('lampglass', '#ffb85e', 6.0)
    lg = ico('lampglass', tuple(LAMP), 0.06, '#ffffff', 2, (1, 1, 1.6))
    lg.data.materials.clear()
    lg.data.materials.append(GLASS)
    lg.visible_shadow = False
    lamp = bpy.data.lights.new('lantern', 'POINT')
    lamp.energy, lamp.color, lamp.shadow_soft_size = 110, (1.0, 0.62, 0.3), 0.04
    lamp.use_contact_shadow = True
    lamp.use_custom_distance, lamp.cutoff_distance = True, 9.0
    lpo = bpy.data.objects.new('lantern', lamp)
    sc.collection.objects.link(lpo)
    lpo.location = LAMP
    LIGHTS['lantern'] = lamp
    GLOW = grad_mat('lampglow', '#ffb060', 2.2, 0.55, power=2.2)
    gq = quad('lampglowq', (0, 0, 0), (1, 0, 0), (0, 1, 0), 1.1, 1.1, GLOW)
    gq.location = LAMP
    gq.visible_shadow = False
    LIGHTS['glowq'] = gq
    # the lantern's pool on the ground (reaches about 6 m): a faint warm fill low over the ground
    pool = bpy.data.lights.new('lanternpool', 'SPOT')
    pool.energy, pool.color, pool.spot_size, pool.spot_blend, pool.shadow_soft_size = 130, (1.0, 0.64, 0.34), math.radians(150), 1.0, 0.3
    poo = bpy.data.objects.new('lanternpool', pool)
    sc.collection.objects.link(poo)
    poo.location = LAMP + Vector((0, 0, 0.3))
    LIGHTS['pool'] = pool
    # the bamboo fence: poles with node rings every 35 cm, split-bamboo lashings, two poles broken short
    mbf = MB()

    def fence(p0, p1, h=1.75, sp=0.085, seed=0, broken=()):
        r_ = random.Random(seed)
        p0, p1 = Vector(p0), Vector(p1)
        n_ = int((p1 - p0).length / sp)
        d = (p1 - p0).normalized()
        for k in range(n_):
            p = p0 + d * (k * sp + r_.uniform(-0.01, 0.01))
            hh = h * r_.uniform(0.9, 1.06) * (0.55 if k in broken else 1.0)
            mbf.cyl((p.x, p.y, 0.0), (p.x + r_.uniform(-0.02, 0.02), p.y, hh), 0.036, 0.03, r_.choice((BAMBOO, BAMBOO_DK, '#7d6e48')), n=6)
            z_ = 0.35
            while z_ < hh - 0.05:
                mbf.cyl((p.x, p.y, z_), (p.x, p.y, z_ + 0.018), 0.041, 0.041, '#5e5236', n=6)
                z_ += 0.35
            if k in broken:
                mbf.poly([(p.x - 0.03, p.y, hh), (p.x + 0.03, p.y, hh), (p.x, p.y, hh + 0.08)], [(0, 1, 2)], '#a89868')
        for zr in (0.45, 1.25):
            mbf.cyl((p0.x - d.y * 0.05, p0.y + d.x * 0.05, zr), (p1.x - d.y * 0.05, p1.y + d.x * 0.05, zr), 0.025, 0.025, BAMBOO_DK, n=5)
            for k in range(0, n_, 3):                                  # the lashings
                p = p0 + d * k * sp
                mbf.cyl((p.x - d.y * 0.07, p.y + d.x * 0.07, zr - 0.04), (p.x - d.y * 0.07, p.y + d.x * 0.07, zr + 0.04), 0.03, 0.03, '#a6966a', n=4)
        for k in range(0, n_, 14):
            p = p0 + d * k * sp
            mbf.cyl((p.x, p.y, 0), (p.x, p.y, h * 1.12), 0.06, 0.055, '#5a4c30', n=6)
    fence((-2.6, -9.5), (-2.6, -0.4), seed=1, broken=(30, 61))
    fence((-2.6, -9.5), (-12.0, -9.5), seed=2)
    fence((-12.0, -4.0), (-26.0, -4.0), h=1.5, seed=3)
    fence((3.6, -12.0), (3.6, -2.5), h=1.6, seed=4)
    mbf.build('fences')
    # the village (Santol): nipa houses on stilts behind the post, dark; one window a dim warm glow
    mbh = MB()
    for i, (x, y, w, d) in enumerate((([] if CAMN == 'n5' else [(-8.5, -7.0, 4.2, 3.6)]) + [(-16.0, -9.5, 5.0, 4.0), (-22.0, -6.5, 4.0, 3.4), (8.5, -9.0, 4.6, 3.8)])):
        for sx_ in (0, 1):
            for sy_ in (0, 1):
                mbh.box(x + sx_ * (w - 0.15), y + sy_ * (d - 0.15), 0, x + sx_ * (w - 0.15) + 0.15, y + sy_ * (d - 0.15) + 0.15, 1.3, '#2a2620')
        mbh.box(x, y, 1.3, x + w, y + d, 3.2, '#353024')
        mbh.gable(x, y, x + w, y + d, 3.2, 2.0, '#2c281e', over=0.5)
        mbh.box(x + w * 0.3, y - 0.02, 1.3, x + w * 0.5, y, 1.33, '#2a2418')
        mbh.cyl((x + 0.5, y - 0.6, 0.0), (x + 0.6, y - 0.05, 1.3), 0.04, 0.04, '#3a3022', n=4)
    mbh.build('nipa')
    WIN = emat('nipawin', '#b8763a', 0.35)
    wq = quad('nipawin', (-16.0 + 1.6, -9.52, 2.2), (1, 0, 0), (0, 0, 1), 0.32, 0.26, WIN)
    mbk = MB()
    for (x, y, s) in ((22.0, 135.0, 1.0), (-70.0, 210.0, 0.9), (150.0, 160.0, 0.9)):
        mbk.box(x - 3 * s, y - 3 * s, 0, x + 3 * s, y + 3 * s, 2.6 * s, '#2a2c30')
        mbk.box(x - 3.4 * s, y - 3.4 * s, 2.6 * s, x + 3.4 * s, y + 3.4 * s, 5.0 * s, '#2a2620')
        r0 = 3.8 * s
        mbk.poly([(x - r0, y - r0, 5.0 * s), (x + r0, y - r0, 5.0 * s), (x + r0, y + r0, 5.0 * s), (x - r0, y + r0, 5.0 * s), (x, y, 7.4 * s)],
                 [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], '#201e1a')
    mbk.build('blockhouses')
    mbt, mbl = MB(), MB()
    TREES = []

    def banana(x, y, h, seed):
        r_ = random.Random(seed)
        mbt.cyl((x, y, 0), (x + r_.uniform(-0.1, 0.1), y, h), 0.13, 0.09, '#2e3226', n=7)
        for k in range(7):
            a = r_.uniform(0, 2 * math.pi)
            L_ = r_.uniform(1.4, 2.2)
            base = Vector((x, y, h))
            dv = Vector((math.cos(a), math.sin(a), 0))
            nv = Vector((-dv.y, dv.x, 0))
            mid = base + dv * L_ * 0.5 + Vector((0, 0, 0.35))
            tip = base + dv * L_ + Vector((0, 0, -0.2 - r_.uniform(0, 0.4)))
            w_ = r_.uniform(0.28, 0.4)
            mbl.poly([base, mid + nv * w_, tip, mid - nv * w_ * 0.9], [(0, 1, 2, 3)], r_.choice((LEAF, LEAF_DK, '#34442c')))

    def bamboo(x, y, h, seed, n=16, spread=1.0, mb=None):
        mb = mb or mbl
        r_ = random.Random(seed)
        for k in range(n):
            a = r_.uniform(0, 2 * math.pi)
            lean = r_.uniform(0.05, 0.28) * spread
            p0 = Vector((x + math.cos(a) * r_.uniform(0, 0.5), y + math.sin(a) * r_.uniform(0, 0.5), 0))
            hh = h * r_.uniform(0.7, 1.1)
            p1 = p0 + Vector((math.cos(a) * lean * hh, math.sin(a) * lean * hh, hh))
            mbt.cyl(p0, p1, 0.05, 0.025, r_.choice(('#3a3828', '#46402a', '#2e2c22')), n=5)
            for j in range(5):
                q = p0.lerp(p1, 0.55 + 0.09 * j)
                for _ in range(2):
                    b_ = r_.uniform(0, 2 * math.pi)
                    dv = Vector((math.cos(b_), math.sin(b_), -0.35)) * r_.uniform(0.7, 1.3)
                    nv = Vector((-math.sin(b_), math.cos(b_), 0)) * 0.09
                    mb.poly([q, q + dv * 0.5 + nv, q + dv, q + dv * 0.5 - nv], [(0, 1, 2, 3)], r_.choice((LEAF, LEAF_DK)))
    for i, (x, y, h) in enumerate(((5.5, 6.5, 2.6), (7.0, 8.2, 2.2), (-5.0, 7.0, 2.4), (9.5, 22.0, 2.8), (-7.5, 26.0, 2.5),
                                   (12.0, 40.0, 2.6), (-14.0, 2.0, 2.7), (6.0, -4.0, 2.4), (-4.4, -12.0, 2.5), (-18.0, 30.0, 2.6),
                                   (14.0, 60.0, 2.8), (-9.0, 55.0, 2.6))):
        banana(x, y, h, i)
    for i, (x, y, h) in enumerate(((-6.5, 3.5, 7.0), (11.0, 14.0, 8.0), (-12.0, 18.0, 7.5), (16.0, 75.0, 8.5), (-20.0, 90.0, 8.0),
                                   (30.0, 120.0, 9.0), (-40.0, 140.0, 9.0), (-26.0, -14.0, 8.0), (14.0, -14.0, 7.5),
                                   (-15.0, -23.0, 9.5), (60.0, 210.0, 9.0), (-90.0, 250.0, 9.0), (90.0, 330.0, 9.0), (-150.0, 420.0, 10.0),
                                   (200.0, 520.0, 10.0), (-260.0, 300.0, 9.5), (120.0, 640.0, 10.0))):
        bamboo(x, y, h, 50 + i)
    if CAMN == 'n5':
        mbl5 = MB()
        bamboo(-6.6, -9.0, 8.5, 99, n=12, spread=1.3, mb=mbl5)              # the soft foreground clump top, upper left
        fl5 = mbl5.build('fgleaves')
    tob = mbt.build('trunks')
    lob = mbl.build('leaves')
    if lob:
        L['wind'](lob, lambda q: min(1.0, max(0.0, (q.z - 1.0) / 3.0)), 0.025, 0.6, 0.35, seed=3)
    mbf2 = MB()
    rh = random.Random(8)
    ridge = [(x, 2600 + rh.uniform(-200, 200), rh.uniform(30, 110)) for x in range(-2600, 3400, 200)]
    for (xa, ya, ha), (xb, yb, hb) in zip(ridge, ridge[1:]):
        mbf2.poly([(xa, ya, 0), (xb, yb, 0), (xb, yb, hb), (xa, ya, ha)], [(0, 1, 2, 3)], '#0e131c')
    mbf2.build('hills')
    # Manila to the WNW: 26 small steady pale lights (half round 1's size, no bloom)
    CITY = emat('citylight', '#e8d8a0', 0.9)
    mbc = MB()
    rc = random.Random(9)
    for k in range(26):
        a = math.radians(rc.uniform(-80, -55))
        d = rc.uniform(1800, 3400)
        x, y = math.sin(a) * d, math.cos(a) * d
        s_ = rc.uniform(0.8, 1.6)
        mbc.box(x - s_, y - s_, rc.uniform(2, 6), x + s_, y + s_, rc.uniform(6, 8), CITY)
    co = mbc.build('city')
    co.visible_shadow = False
    STAR = emat('star', '#f2f0e6', 6.0)
    mbs = MB()
    rst = random.Random(2)
    for k in range(2200):
        az = rst.uniform(0, 2 * math.pi)
        el = math.asin(rst.uniform(0.04, 1.0))
        R = 4200.0
        c = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el))) * R
        s_ = R * 0.00055 * (rst.uniform(0.6, 1.0) if rst.random() < 0.85 else rst.uniform(1.4, 2.4))
        rt = c.cross(Vector((0, 0, 1))).normalized() if el < 1.5 else Vector((1, 0, 0))
        up = rt.cross(c).normalized()
        mbs.poly([c - rt * s_ - up * s_, c + rt * s_ - up * s_, c + rt * s_ + up * s_, c - rt * s_ + up * s_], [(0, 1, 2, 3)], STAR)
    so_ = mbs.build('stars')
    so_.visible_shadow = False
    # the sky's horizon band: a ring of soft panels, #2b3a5c at the horizon fading to the zenith blue by 25 degrees up
    BAND = grad_mat('skyband', '#2b3a5c', 1.0, 0.95, power=1.3, radial=False)
    for k in range(24):
        a0 = 2 * math.pi * k / 24
        a1 = 2 * math.pi * (k + 1) / 24
        R = 3900.0
        hgt = R * math.tan(math.radians(25))
        c0 = Vector((math.sin(a0) * R, math.cos(a0) * R, 0))
        c1 = Vector((math.sin(a1) * R, math.cos(a1) * R, 0))
        me = bpy.data.meshes.new(f'band{k}')
        me.from_pydata([tuple(c0 + Vector((0, 0, -60))), tuple(c1 + Vector((0, 0, -60))), tuple(c1 + Vector((0, 0, hgt))), tuple(c0 + Vector((0, 0, hgt)))], [], [(0, 1, 2, 3)])
        ul = me.uv_layers.new()
        for i_, l_ in enumerate(me.loops):
            ul.data[i_].uv = ((0.5, 1), (0.5, 1), (0.5, 0), (0.5, 0))[l_.vertex_index]
        me.materials.append(BAND)
        bo = bpy.data.objects.new(f'band{k}', me)
        sc.collection.objects.link(bo)
        bo.visible_shadow = False
    SKYG = grad_mat('cityglow', '#c58a52', 1.0, 0.45, power=1.8)
    a = math.radians(-74.0)                                     # Manila to the WNW
    gc = Vector((math.sin(a) * 3800, math.cos(a) * 3800, 160))
    sg = quad('cityglowq', gc, Vector((math.cos(a), -math.sin(a), 0)), (0, 0, 1), 7000, 2600, SKYG)
    sg.visible_shadow = False
    sun = bpy.data.objects['sun']
    sun.data.energy, sun.data.color = (0.75 if CAMN in ('n2', 'n5') else 0.3), (0.55, 0.65, 0.9)
    sun.rotation_euler = Vector((0.4, -0.3, -1.0)).normalized().to_track_quat('-Z', 'Y').to_euler()
    sun.data.use_shadow = False
    rim = bpy.data.lights.new('cityrim', 'SUN')
    rim.energy, rim.color, rim.angle = 0.06, (1.0, 0.75, 0.5), math.radians(8)
    rim.use_shadow = False
    rio = bpy.data.objects.new('cityrim', rim)
    sc.collection.objects.link(rio)
    rio.rotation_euler = Vector((0.92, -0.38, -0.1)).normalized().to_track_quat('-Z', 'Y').to_euler()
    if CAMN in ('n2', 'n5'):
        # a cool sky rim from the north (the bright horizon band behind the soldiers and along the road and fences)
        skr = bpy.data.lights.new('skyrim', 'SUN')
        skr.energy, skr.color, skr.angle, skr.use_shadow = 1.4, (0.62, 0.74, 1.0), math.radians(10), False
        sko_ = bpy.data.objects.new('skyrim', skr)
        sc.collection.objects.link(sko_)
        sko_.rotation_euler = Vector((0.15, -1.0, -0.22)).normalized().to_track_quat('-Z', 'Y').to_euler()
        # a lantern at depth: the window of Blockhouse 7 up the road
        bw_ = quad('bh7win', (22.0, 131.55, 3.8), (1, 0, 0), (0, 0, 1), 1.2, 0.5, emat('bh7m', '#ffb060', 4.0))
        bg_ = quad('bh7glow', (22.0, 131.4, 3.8), (1, 0, 0), (0, 0, 1), 9.0, 9.0, grad_mat('bh7g', '#ff9a48', 1.6, 0.5, power=2.0))
        bg_.constraints.new('COPY_ROTATION').target = sc.camera
        bl_ = bpy.data.lights.new('bh7light', 'POINT')
        bl_.energy, bl_.color = 3000, (1.0, 0.65, 0.35)
        blo_ = bpy.data.objects.new('bh7light', bl_)
        sc.collection.objects.link(blo_)
        blo_.location = (22.0, 130.5, 3.6)
    MOTH = emat('moth', '#f4e2c0', 2.0)
    rm = random.Random(12)
    for k in range(7):
        ob = mesh_from(f'moth{k}', [(0, 0, 0), (0.012, 0, 0.006), (0.0, 0, 0.012), (-0.012, 0, 0.006)], [(0, 1, 2, 3)], '#ffffff')
        ob.data.materials.clear()
        ob.data.materials.append(MOTH)
        ob.visible_shadow = False
        ph, rr2 = rm.uniform(0, 6.3), rm.uniform(0.12, 0.3)
        for f in KF:
            t = TQ[f]
            ob.location = LAMP + Vector((rr2 * math.cos(t * 5.3 + ph) + 0.03 * math.sin(t * 17 + k), rr2 * math.sin(t * 4.1 + ph),
                                         0.1 * math.sin(t * 3.3 + ph) + 0.05))
            ob.rotation_euler = (0, 0, t * 9 + ph)
            ob.keyframe_insert('location', frame=f)
            ob.keyframe_insert('rotation_euler', frame=f)
        _const(ob)
    if CAMN == 'n1':
        # a bat crosses the stars (black, flapping on twos)
        bat = mesh_from('bat', [(-0.18, 0, 0.02), (0, 0, 0), (0.18, 0, 0.02), (0, 0.06, -0.01)], [(0, 1, 3), (1, 2, 3)], '#06070a')
        tb_ = BT['bat']
        for f in KF:
            t = TQ[f]
            u = (t - tb_) / 1.6
            bat.location = Vector((-6.0, -3.0 + 14 * u, 6.5 + 0.8 * math.sin(u * 5)))
            bat.rotation_euler = (0, 0.6 * math.sin(t * 22), math.radians(90))
            bat.scale = (1, 1, 1) if 0 <= u <= 1 else (0.001,) * 3
            for p_ in ('location', 'rotation_euler', 'scale'):
                bat.keyframe_insert(p_, frame=f)
        _const(bat)
    # the people (hook cards): Grayson; two comrades soft and dark (never featured); four Filipino soldiers far up the road
    GPOS = Vector((-1.0, 0.3, 0.0))
    gr = stander('grayson', 'grayson99', GPOS.x, GPOS.y, 0.0, k=0.3)
    gr['pose'] = 'pa'
    life('grayson', breath=(0.006, 4.0, 0.5), roll=(0.4, 6.0, 1.0))
    GKEY = {}                                                                # per-frame offsets of his card root

    def groot(off_fn):
        for f in range(NK):
            gr.location = GPOS + off_fn(TQ[f])
            gr.keyframe_insert('location', frame=f)
        _const(gr)
    if CAMN in ('n1', 'n2'):
        POSE['grayson']['beats'] = [(0, NK, {'cell': 'pa3' if CAMN == 'n1' else 'pa5', 'flip': 'face'})]
    if CAMN == 'n1':                                               # the head lift: the stand profile for 16 frames
        POSE['grayson']['beats'].append((F_(BT['lift']), F_(BT['lift']) + 16, {'cell': 's090', 'flip': 'face'}))
    if CAMN == 'n1':
        ts_ = BT['shift']
        groot(lambda t: Vector((0, 0.015 * math.sin(math.pi * min(1, max(0, (t - ts_) / 0.5))), 0)))
    if CAMN == 'n3':
        cl = BT['call']
        POSE['grayson']['beats'] = [(F_(cl), NK, {'cell': 'pb3', 'flip': 'face'})]
        groot(lambda t: Vector((0, -0.015 if cl - 2 / FPS <= t < cl else (0.01 * math.exp(-max(0, t - cl) * 4) if t >= cl else 0), 0)))
    if CAMN == 'n4':
        POSE['grayson']['beats'] = [(0, NK, {'cell': 'pc3', 'flip': 'face'})]
        ff_ = BT['flash']
        groot(lambda t: Vector((0, -0.02 * max(0.0, 1 - (t - ff_) / (4 / FPS)) if t >= ff_ else 0, 0)))
    if CAMN == 'n5':
        POSE['grayson']['beats'] = [(0, NK, {'cell': 'pa3', 'flip': 'face'})]
    COM = {'n1': (((-2.4, -0.8, 30, -0.55)), (-4.3, -1.6, 60, 0.25)), 'n2': None, 'n3': None,
           'n4': (((-2.4, -0.8, 30, -0.55)), None), 'n5': ((-2.4, -0.8, 30, -0.55), (-4.3, -1.6, 60, 0.25))}[CAMN] or ()
    for i, cp_ in enumerate(COM):
        if cp_:
            rt_ = stander(f'comrade{i + 1}', 'us_vol99', cp_[0], cp_[1], cp_[2], k=1.0 + i, z=cp_[3])
            life(f'comrade{i + 1}', roll=False)
            if CAMN == 'n4' and i == 0:
                ff_ = BT['flash']
                for f in range(NK):
                    t = f / FPS
                    rt_.location = Vector((cp_[0], cp_[1], cp_[3] - (0.03 if ff_ + 3 / FPS <= t < ff_ + 7 / FPS else 0.0)))
                    rt_.keyframe_insert('location', frame=f)
                _const(rt_)
    if CAMN == 'n2':
        # (Dec 2, FIXES_V2 #15) the four come down the footpath in a loose file, left to right across the lens at ~42 deg
        # (the 3/4 front kit wa as drawn: legs alternate, the rifle stays on one shoulder). Each has his own pace, stride,
        # start in the cycle and twos parity; the drawings are locked to the ground walked (walk_lock.py), the card held
        # where each drawing began, so the planted foot stays put. Lead from just off the left edge to the road at SJ.
        nx_ = Vector((-SD.y, SD.x))
        file_ = [(0.0, 0.0, 1.15, 0.70), (1.5, 0.30, 1.21, 0.73), (2.9, -0.22, 1.12, 0.67), (4.2, 0.18, 1.18, 0.71)]
        rw_ = random.Random(1899204)
        for i, (back, lat, spd, step) in enumerate(file_):
            a_ = SJ - SD * (spd * N / FPS + back) + nx_ * lat
            pts_ = [(a_.x, a_.y, 0.24)]
            b_ = a_ + SD * (spd * (N + 4) / FPS)
            sb = (b_ - SJ).dot(-SD)                           # distance short of the junction at the end
            if sb < 2.5:                                      # (only the lead reaches the ramp down to the road)
                m_ = SJ - SD * 2.5 + nx_ * lat
                pts_ += [(m_.x, m_.y, 0.24), (b_.x, b_.y, 0.02 + 0.22 * max(0.0, sb) / 2.5)]
            else:
                pts_.append((b_.x, b_.y, 0.24))
            walker(f'sol{i}', 'ph99_sol', pts_, 0.0, spd)
            life(f'sol{i}', roll=False, breath=(rw_.uniform(0.004, 0.007), rw_.uniform(3.0, 4.2), rw_.uniform(0, 6.28)))
            WL['LOCK'][f'sol{i}'] = dict(dir=os.path.join(SPR, 'c_ph99_sol'), seq=['wa1', 'wa2', 'wa3', 'wa4', 'wa5', 'wa6'],
                                         w=[0.26, 0.28, 0.46] * 2, cyc=2 * step, phase=rw_.random(), par=i % 2,
                                         bob={'wa3': 0.008, 'wa6': 0.008})
    if CAMN == 'n5':
        # the four, front walk up the pale road toward the post (N2: 9-11% of the frame high), 1.0 m/s, phases offset
        y0 = 22.5 if CAMN == 'n2' else 44.0                    # N2 round 3: 25-35% of the frame high
        xr = 0.6 + 1.2 * math.sin(y0 / 90.0)
        offs = [(-1.5, 0.0), (-0.45, 0.9), (0.6, 0.4), (1.65, 1.6)]
        for i, (dx, dy) in enumerate(offs):
            p0 = (xr + dx, y0 + dy)
            p1 = (xr + dx * 0.8, (3.0 if CAMN == 'n2' else 8.0) + dy)
            walker(f'sol{i}', 'ph99_sol', [p0, p1], 0.0, 1.0, phase=i * 0.7)
            life(f'sol{i}', roll=False)
    LOOK = dict(sky=('#0c1220', '#0c1220'), haze=(25.0, 900.0, 0.3), hazec='#1a2234', fillc='#34425e', fill=0.22)
    if CAMN == 'n1':
        f0, f1 = BT['flare']
        for f in range(NK):
            t = f / FPS
            u = smoother((t - f0) / (f1 - f0))
            uu = min(1.0, max(0.0, (t - f0) / (f1 - f0)))
            lamp.energy = 110 * min(1.0, uu * 4) ** 1.5 * (1 + 0.05 * math.sin(t * 23))       # the flame catches: a point
            lamp.keyframe_insert('energy', frame=f)
            pool.energy = 130 * u ** 1.5                                                   # the pool spreads outward
            pool.keyframe_insert('energy', frame=f)
            pool.spot_size = math.radians(40 + 110 * u)
            pool.keyframe_insert('spot_size', frame=f)
            GLASS.node_tree.nodes['Emission'].inputs['Strength'].default_value = 6.0 * min(1.0, uu * 5)
            GLASS.node_tree.nodes['Emission'].inputs['Strength'].keyframe_insert('default_value', frame=f)
            GLOW.node_tree.nodes[GLOW['al_node']].inputs[1].default_value = 0.55 * min(1.0, u * 2.5)
            GLOW.node_tree.nodes[GLOW['al_node']].inputs[1].keyframe_insert('default_value', frame=f)
        blk = quad('black', (0, 0, -0.06), (1, 0, 0), (0, 1, 0), 0.4, 0.4, emat('blackm', '#000000', 0.0))
        blk.parent = sc.camera
        show_between(blk, -1e9, BT['black'][1])
    else:
        L['flicker'](lpo, 110, amp=0.06, seed=4)

    # flat soft smoke: billboard discs, the colour and alpha per object (warm on the lantern side, blue-grey beyond)
    def disc_mat(name, s=1.0, power=1.5):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        for n_ in list(nt.nodes):
            if n_.type != 'OUTPUT_MATERIAL':
                nt.nodes.remove(n_)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['UV'], sep.inputs[0])
        gx = nt.nodes.new('ShaderNodeMath'); gx.operation = 'SUBTRACT'; gx.inputs[1].default_value = 0.5
        gy = nt.nodes.new('ShaderNodeMath'); gy.operation = 'SUBTRACT'; gy.inputs[1].default_value = 0.5
        nt.links.new(sep.outputs[0], gx.inputs[0]); nt.links.new(sep.outputs[1], gy.inputs[0])
        cmb = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(gx.outputs[0], cmb.inputs[0]); nt.links.new(gy.outputs[0], cmb.inputs[1])
        ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
        nt.links.new(cmb.outputs[0], ln.inputs[0])
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'MULTIPLY_ADD'; inv.inputs[1].default_value = -2.0; inv.inputs[2].default_value = 1.0
        nt.links.new(ln.outputs['Value'], inv.inputs[0])
        cl_ = nt.nodes.new('ShaderNodeMath'); cl_.operation = 'MAXIMUM'; cl_.inputs[1].default_value = 0.0
        nt.links.new(inv.outputs[0], cl_.inputs[0])
        pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power
        nt.links.new(cl_.outputs[0], pw.inputs[0])
        oi = nt.nodes.new('ShaderNodeObjectInfo')
        al = nt.nodes.new('ShaderNodeMath'); al.operation = 'MULTIPLY'
        nt.links.new(pw.outputs[0], al.inputs[0]); nt.links.new(oi.outputs['Alpha'], al.inputs[1])
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(oi.outputs['Color'], em.inputs['Color'])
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

    def disc(name, m):
        ob = quad(name, (0, 0, 0), (1, 0, 0), (0, 1, 0), 1.0, 1.0, m)
        ob.visible_shadow = False
        ob.constraints.new('COPY_ROTATION').target = sc.camera
        return ob

    def puffs(name, base, t0, r0, r1, grow, drift, n, seed, warm, cool, alpha=0.5, life_=6.0, spread=0.5, m=None, start_scale=None):
        """6-8 overlapping soft discs born small at `base`, growing r0 -> r1 over `grow` s, drifting; on twos"""
        r_ = random.Random(seed)
        m = m or disc_mat(name + '_m', 0.35)
        obs = []
        for k in range(n):
            ob = disc(f'{name}{k}', m)
            off = Vector((r_.uniform(-1, 1), r_.uniform(-1, 1) * 0.6, r_.uniform(-0.3, 0.6))) * spread
            sz = r_.uniform(0.6, 1.0)
            dl = r_.uniform(0, 0.12)
            wmix = r_.uniform(0, 1)
            col = Vector(lin(warm)[:3]).lerp(Vector(lin(cool)[:3]), wmix)
            for f in KF:
                t = TQ[f] - t0 - dl
                if t < 0:
                    ob.scale = (0.001,) * 3
                    ob.color = (col.x, col.y, col.z, 0.0)
                    ob.location = Vector(base)
                else:
                    g = 1 - (1 - min(1.0, t / grow)) ** 2.2
                    r = (r0 + (r1 - r0) * g) * sz
                    ob.location = Vector(base) + off * g * r1 + Vector(drift) * t
                    ob.scale = (r, r, r)
                    ob.color = (col.x, col.y, col.z, alpha * max(0.0, 1 - max(0.0, t - grow) / life_) * min(1.0, 0.4 + t / 0.15))
                for p_ in ('location', 'scale', 'color'):
                    ob.keyframe_insert(p_, frame=f)
            _const(ob)
            obs.append(ob)
        return obs
    # the muzzle: the drawn rifle tip of the aim cell (pc2 in N4: 0.84 m to screen right of his feet, 1.42 m up)
    _d = (Vector((-1.0, 0.5)) - Vector((5.2, 2.5))).normalized()
    RIGHT = Vector((_d.y, -_d.x, 0.0))
    MUZ = GPOS + RIGHT * 1.0 + Vector((0, 0, 1.42))                         # (pc3: the tip 1.0 m right of his feet)
    if CAMN == 'n4':
        ff = F_(BT['flash'])
        fl = bpy.data.lights.new('flash', 'POINT')
        fl.color, fl.shadow_soft_size = (1.0, 0.68, 0.36), 0.05
        flo = bpy.data.objects.new('flash', fl)
        sc.collection.objects.link(flo)
        flo.location = MUZ + RIGHT * 0.3
        for f, e in ((0, 0), (ff - 1, 0), (ff, 2000), (ff + 1, 1100), (ff + 2, 400), (ff + 3, 0)):
            fl.energy = e
            fl.keyframe_insert('energy', frame=max(0, f))
        _const(flo)
        FL = emat('flashm', '#fff0c8', 40.0)
        fb = ico('flashbloom', tuple(MUZ + RIGHT * 0.25), 0.25, '#ffffff', 2, (0.22, 1.0, 0.22))   # 0.5 m long, stretched
        fb.rotation_euler = (0, 0, math.atan2(RIGHT.y, RIGHT.x) - math.pi / 2)
        fb.data.materials.clear()
        fb.data.materials.append(FL)
        fb.visible_shadow = False
        FLO = emat('flasho', '#ff9a40', 18.0)
        fb2 = ico('flashbloom2', tuple(MUZ + RIGHT * 0.18), 0.16, '#ffffff', 2, (0.45, 1.0, 0.45))
        fb2.rotation_euler = (0, 0, math.atan2(RIGHT.y, RIGHT.x) - math.pi / 2)
        fb2.data.materials.clear()
        fb2.data.materials.append(FLO)
        fb2.visible_shadow = False
        show_between(fb, ff / FPS, (ff + 2) / FPS)
        show_between(fb2, ff / FPS, (ff + 2) / FPS)
        # the smoke: white black-powder smoke born at the muzzle, 15 cm growing to 1.6 m in 10 frames, drifting right
        puffs('smoke', MUZ + RIGHT * 0.15, ff / FPS, 0.15, 1.6, 10 / FPS, tuple(RIGHT * 0.3 + Vector((0.08, 0.08, 0.05))), 8, 4, '#f0d8b8', '#9aa4b4',
              alpha=0.55, life_=6.0, spread=0.35)
    if CAMN == 'n5':
        # the post's smoke still hanging; the far lines: near (the American outposts, 120-350 m), middle (the Filipino
        # line, 450-800 m), far (beyond 900 m). Each flash: a core, a 3:1 horizontal glow, a ground pool (near/middle)
        # that shows dikes for an instant, a pale puff that hangs; a low smoke haze builds along both lines
        puffs('postsmoke', MUZ + Vector((0.3, 0.4, 0.3)), -3.0, 1.2, 2.2, 1.0, (0.05, 0.12, 0.04), 7, 4, '#d8c8b0', '#7a8496', alpha=0.4, life_=30.0, spread=0.5)
        FCORE = emat('fcore', '#fff2d0', 30.0)
        HGLOW = grad_mat('hglow', '#ffa04a', 5.0, 0.9, power=1.8)
        POOLM = grad_mat('fpool', '#ff9440', 1.4, 0.5, power=1.6)
        FSM = disc_mat('farsmoke', 0.25)
        HAZEM = grad_mat('linehaze', '#5a6478', 0.5, 0.35, power=1.2)
        rq = random.Random(21)
        r0, r1 = BT['ripple']
        busy = BT['busy']
        th1 = BT['thin'][1]
        lines = []
        for k in range(14):
            x = -560 + 1120 * (k + rq.uniform(0.2, 0.8)) / 14
            lines.append(('near', x, rq.uniform(90, 260), rq.uniform(1.6, 2.4), 25.0))
        for k in range(30):
            x = -900 + 1800 * (k + rq.uniform(0.2, 0.8)) / 30
            lines.append(('mid', x, rq.uniform(450, 800), rq.uniform(2.4, 3.6), 12.5))
        for k in range(40):
            x = rq.uniform(-2200, 2200)
            lines.append(('far', x, rq.uniform(900, 1500), rq.uniform(3.4, 5.0), 0.0))
        # palms and bamboo at the near and middle posts: each flash pool silhouettes them for an instant
        mbp5 = MB()
        for kind, x, y, s_, pr in lines:
            if pr <= 0:
                continue
            r5 = random.Random(int(x * 7 + y))
            for _ in range(2 if pr > 20 else 1):
                px_, py_ = x + r5.uniform(-14, 14), y + r5.uniform(6, 16)
                h_ = r5.uniform(5, 9)
                mbp5.cyl((px_, py_, 0), (px_ + r5.uniform(-0.6, 0.6), py_, h_), 0.25, 0.18, '#0a0c10', n=5)
                for k5 in range(7):
                    a5 = r5.uniform(0, 2 * math.pi)
                    L5 = r5.uniform(2.5, 4.0)
                    b5 = Vector((px_, py_, h_))
                    d5 = Vector((math.cos(a5), math.sin(a5), 0))
                    n5 = Vector((-d5.y, d5.x, 0))
                    mbp5.poly([b5, b5 + d5 * L5 * 0.5 + n5 * 0.6 + Vector((0, 0, 0.6)), b5 + d5 * L5 - Vector((0, 0, 1.0)),
                               b5 + d5 * L5 * 0.5 - n5 * 0.5 + Vector((0, 0, 0.6))], [(0, 1, 2, 3)], '#0c1014')
        mbp5.build('linepalms')
        # flash times: the first answers at r0 from the middle line straight up the road; spread both ways to the
        # frame edges by r1; then sporadic 6-9 a second until `busy`, thinning to 1-2 a second by the end
        events = []
        for i, (kind, x, y, s_, pr) in enumerate(lines):
            d = abs(x) / (900 if kind != 'near' else 560)
            first = r0 + (r1 - r0) * min(1.0, d) + (0.25 if kind == 'near' else (0.5 if kind == 'far' else 0.0)) + rq.uniform(-0.08, 0.08)
            events.append((max(r0, first), i))
        t = r1
        while t < N / FPS:
            rate = 7.5 if t < busy else 7.5 + (1.5 - 7.5) * min(1.0, (t - busy) / (th1 - busy))
            t += rq.expovariate(rate)
            events.append((t, rq.randrange(len(lines))))
        print('N5 flashes', len(events), flush=True)
        objs = {}
        nfl = {}
        for tf, i in sorted(events):
            kind, x, y, s_, pr = lines[i]
            j = nfl.get(i, 0)
            nfl[i] = j + 1
            if j >= 6:
                continue
            f = F_(tf)
            sz = s_ * rq.uniform(0.75, 1.3)
            z = rq.uniform(1.2, 2.2)
            core = ico(f'fc{i}_{j}', (x, y, z), sz * 1.6, '#ffffff', 1, (1.6, 1, 0.8))
            core.data.materials.clear()
            core.data.materials.append(FCORE)
            core.visible_shadow = False
            hg = quad(f'fg{i}_{j}', (x, y, z), (1, 0, 0), (0, 0, 1), sz * 42, sz * 14, HGLOW)
            hg.constraints.new('COPY_ROTATION').target = sc.camera
            hg.visible_shadow = False
            show_between(core, tf, tf + 2 / FPS)
            show_between(hg, tf, tf + 2 / FPS)
            if pr > 0:
                po_ = quad(f'fp{i}_{j}', (x, y, 0.3), (1, 0, 0), (0, 1, 0), pr * 2 * rq.uniform(0.8, 1.2), pr * 2, POOLM)
                po_.visible_shadow = False
                show_between(po_, tf, tf + 6 / FPS)
            if (pr > 20 and j < 2) or (pr > 0 and j < 1):           # (EEVEE's light budget: near line twice, middle line once)
                pl_ = bpy.data.lights.new(f'fpl{i}_{j}', 'POINT')
                pl_.energy, pl_.color, pl_.use_shadow = 4.0e5 * (pr / 25.0) ** 2, (1.0, 0.62, 0.3), False
                pl_.use_custom_distance, pl_.cutoff_distance = True, pr * 2.0
                plo = bpy.data.objects.new(f'fpl{i}_{j}', pl_)
                sc.collection.objects.link(plo)
                plo.location = (x, y, 4.0)
                for ff_, e in ((0, 0), (f - 1, 0), (f, pl_.energy), (f + 3, pl_.energy * 0.3), (f + 6, 0)):
                    pl_.energy = e
                    pl_.keyframe_insert('energy', frame=max(0, ff_))
                _const(plo)
                if pl_.animation_data and pl_.animation_data.action:
                    for fc in pl_.animation_data.action.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = 'LINEAR'
            if pr > 0 and j < 2:
                    puffs(f'fs{i}_{j}', (x, y, z + 1.0), tf, sz * 1.5, sz * 6.0, 1.2, (1.2, 0.4, 0.5), 2, i * 7 + j, '#c8c0b0', '#7a808c',
                          alpha=0.4, life_=8.0, spread=0.6, m=FSM)
        # the low haze along both lines (thin flat layers 3 m up), building from the ripple on
        for kind, yc, w_ in (('near', 230, 1400), ('mid', 620, 2200)):
            hz = quad(f'haze_{kind}', (0, yc, 3.0), (1, 0, 0), (0, 1, 0), w_, 180 if kind == 'near' else 320, HAZEM)
            hz.visible_shadow = False
            for f in KF:
                g = smoother((TQ[f] - r0) / 4.0)
                hz.scale = (1.0, max(0.02, g), 1.0)
                hz.location = (0, yc, 3.0 + 1.5 * g)
                hz.keyframe_insert('scale', frame=f)
                hz.keyframe_insert('location', frame=f)
            _const(hz)
        # the plain lifted: a faint cool fill from the sky over the whole flat
        sky_f = bpy.data.lights.new('plainfill', 'SUN')
        sky_f.energy, sky_f.color, sky_f.use_shadow = 1.1, (0.55, 0.65, 0.95), False
        sfo = bpy.data.objects.new('plainfill', sky_f)
        sc.collection.objects.link(sfo)
        sfo.rotation_euler = (0.2, 0.0, 0.0)
    # cameras
    if CAMN == 'n1':
        SHOTS['n1'] = [(0.0, (4.75, -1.55, 1.0), (-0.8, 0.6, 1.25), 35), (N / FPS, (3.95, -0.65, 1.0), (-0.8, 0.6, 1.25), 35)]
        FOCUS['n1'] = [(0.0, GPOS + Vector((0, 0, 1.3)))]
        FSTOP['n1'] = 2.8
    elif CAMN == 'n2':
        SHOTS['n2'] = [(0.0, (-0.5, -1.72, 1.25), (0.9, 45.0, 1.0), 85), (N / FPS, (-0.5, -1.6, 1.25), (0.9, 45.0, 1.0), 85)]
        FOCUS['n2'] = [(0.0, Vector((-1.6, 21.0, 1.1)))]                   # (Dec 2: on the four, so the feet read)
        FSTOP['n2'] = 2.8
    elif CAMN == 'n3':
        SHOTS['n3'] = [(0.0, (2.4, 0.95, 1.45), (-1.0, 0.45, 1.45), 50), (N / FPS, (2.4, 0.45, 1.45), (-1.0, 0.45, 1.45), 50)]
        FOCUS['n3'] = [(0.0, GPOS + Vector((0, 0, 1.45)))]
        FSTOP['n3'] = 2.0
    elif CAMN == 'n4':
        SHOTS['n4'] = [(0.0, (5.2, 2.5, 2.6), (-1.0, 0.5, 1.1), 28), (N / FPS, (5.18, 2.53, 2.6), (-1.0, 0.5, 1.1), 28)]
        FOCUS['n4'] = [(0.0, GPOS + Vector((0, 0, 1.2)))]
        FSTOP['n4'] = 4.0
    else:
        st_ = BT['stop']
        SHOTS['n5'] = [(0.0, (-4.0, -13.0, 4.5), (20.0, 300.0, 0.0), 24), (BT['reach'], (-6.85, -29.2, 10.7), (29.5, 414.0, -28.5), 24),
                       (st_, (-7.0, -30.0, 11.0), (30.0, 420.0, -30.0), 24), (N / FPS, (-7.02, -30.08, 11.02), (30.0, 420.0, -30.1), 24)]
        FOCUS['n5'] = [(0.0, 300.0)]
        FSTOP['n5'] = 5.6

# ================================================================ light finishing (look.py), haze, compositor
SKY0, SKY1 = LOOK['sky']
ramp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
ramp.color_ramp.elements[0].color = lin(SKY0)
ramp.color_ramp.elements[1].color = lin(SKY1)
ramp.color_ramp.elements[1].position = 0.6
LK = {'__name__': 'look'}
exec(compile(open(os.path.join(EP1, 'look.py'), encoding='utf-8').read(), os.path.join(EP1, 'look.py'), 'exec'), LK)
RULES = {}
if SET == 'se':
    RULES.update(SENATE_RULES)
for c in ('#b23a32', '#ece6d8', '#33406a'):
    RULES[c] = (0.0, 1.0, None, 1.0)
LK['finish'](sc, rules=RULES, haze=LOOK['haze'], shadow_fill=LOOK['fillc'], fill_strength=LOOK['fill'])
sc.view_layers[0].use_pass_z = True
ct = sc.node_tree
rlay = [n for n in ct.nodes if n.type == 'R_LAYERS'][0]
mmul = [n for n in ct.nodes if n.type == 'MATH'][0]
mixn = [n for n in ct.nodes if n.type == 'MIX_RGB'][0]
mixn.inputs[2].default_value = lin(LOOK['hazec'])
gt = ct.nodes.new('CompositorNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 50000.0
ct.links.new(rlay.outputs['Depth'], gt.inputs[0])
k1 = ct.nodes.new('CompositorNodeMath'); k1.operation = 'MULTIPLY_ADD'; k1.inputs[1].default_value = -1.0 if SET == 'sm' else -0.75; k1.inputs[2].default_value = 1.0
ct.links.new(gt.outputs[0], k1.inputs[0])
k2 = ct.nodes.new('CompositorNodeMath'); k2.operation = 'MULTIPLY'
ct.links.new(mmul.outputs[0], k2.inputs[0]); ct.links.new(k1.outputs[0], k2.inputs[1])
ct.links.new(k2.outputs[0], mixn.inputs['Fac'])
if SET != 'sm':
    wn = sc.world.node_tree                                     # interiors: the camera never sees the sky
    mixw = [n for n in wn.nodes if n.type == 'MIX_SHADER'][0]
    seen = mixw.inputs[2].links[0].from_node
    for l_ in list(seen.inputs['Color'].links):
        wn.links.remove(l_)
    seen.inputs['Color'].default_value = (0.02, 0.018, 0.016, 1)
if SET == 'sm':
    # the night grade: a cool lift in the shadows, saturation down a little
    cb_ = [n for n in ct.nodes if n.type == 'COLORBALANCE']
    if cb_:
        cb_[0].lift = (0.985, 0.995, 1.03)
ee = sc.eevee
ee.use_soft_shadows = True
ee.use_gtao_bent_normals = False
ee.gtao_distance = 0.8
ee.shadow_cascade_size = '4096'
ee.shadow_cube_size = '2048'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '32'))
ee.use_bloom = True
ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = (0.9, 0.12, 6.0) if SET == 'sm' else (1.2, 0.04, 5.0)
sun = bpy.data.objects['sun']
sun.data.shadow_cascade_max_distance = 120
sun.data.shadow_cascade_count = 4

# ================================================================ cameras (rig + aim empty, Bezier keys, focus per frame)
cam, aim = sc.camera, bpy.data.objects['target']
for ob in (cam, aim):
    ob.animation_data_clear()
cam.constraints.clear()
rig = empty('cam_rig', (0, 0, 0))
cam.parent = rig
cam.location, cam.rotation_euler = (0, 0, 0), (0, 0, 0)
tt = rig.constraints.new('TRACK_TO')
tt.target, tt.track_axis, tt.up_axis = aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
cam.data.clip_start, cam.data.clip_end = {'fh': (0.03, 200), 'se': (0.01, 120), 'sm': (0.05, 9000)}[SET]
cam.data.sensor_fit, cam.data.sensor_width = 'HORIZONTAL', 36.0
cam.data.dof.use_dof = True
cam.data.dof.focus_object = None
if CAMN in CUSTOM:
    for f, (p, l, n) in enumerate(CUSTOM[CAMN]):
        rig.location, aim.location, cam.data.lens = p, l, n
        rig.keyframe_insert('location', frame=f)
        aim.keyframe_insert('location', frame=f)
        cam.data.keyframe_insert('lens', frame=f)
else:
    for t, p, l, n in SHOTS[CAMN]:
        f = F_(t)
        rig.location, aim.location, cam.data.lens = p, l, n
        rig.keyframe_insert('location', frame=f)
        aim.keyframe_insert('location', frame=f)
        cam.data.keyframe_insert('lens', frame=f)
    for idb in (rig, aim, cam.data):
        for fc in idb.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
            fc.update()


def _ev(idb, path, f):
    act = idb.animation_data.action
    return [act.fcurves.find(path, index=i).evaluate(f) for i in range(3)]


if SET == 'fh' and CAMN == 'b1':
    # a hand-held breath on the push (stepped smooth)
    pts_ = [Vector(_ev(rig, 'location', f)) for f in range(NK)]
    rig.animation_data_clear()
    for f in range(NK):
        t = f / FPS
        rig.location = pts_[f] + Vector((0.006 * math.sin(t * 0.8), 0, 0.008 * math.sin(t * 1.1 + 0.6)))
        rig.keyframe_insert('location', frame=f)
if 'glowq' in LIGHTS:
    cr_ = LIGHTS['glowq'].constraints.new('COPY_ROTATION')
    cr_.target = cam
cam.data.dof.aperture_fstop = float(os.environ.get('FSTOP', FSTOP[CAMN]))
sc.render.use_motion_blur = not os.environ.get('NOMB')
sc.eevee.motion_blur_shutter = 0.5
sc.eevee.motion_blur_position = 'CENTER'
FK = FOCUS[CAMN]
for f in range(NK):
    t = f / FPS
    p_ = Vector(_ev(rig, 'location', f))

    def dist(v):
        if isinstance(v, (int, float)):
            return v
        if v == 'leaf':
            return max(0.15, (CUSTOM_FOCUS_PATH[f] - p_).length)
        if v == 'leafob':
            return max(0.04, (Vector(_ev(LEAF_OB, 'location', f)) - p_).length)
        return max(0.15, (v - p_).length)
    if t <= FK[0][0] or len(FK) == 1:
        d_ = dist(FK[0][1])
    elif t >= FK[-1][0]:
        d_ = dist(FK[-1][1])
    else:
        i = max(j for j in range(len(FK)) if FK[j][0] <= t)
        (ta, va), (tb_, vb) = FK[i], FK[i + 1]
        u = smoother((t - ta) / max(1e-6, tb_ - ta))
        da, db = dist(va), dist(vb)
        d_ = math.exp(math.log(da) + (math.log(db) - math.log(da)) * u)
    cam.data.dof.focus_distance = d_
    cam.data.dof.keyframe_insert('focus_distance', frame=f)

# ================================================================ render
CX_ = {'__name__': 'card_extras'}
exec(compile(open(os.path.join(EP2, 'card_extras.py'), encoding='utf-8').read(), os.path.join(EP2, 'card_extras.py'), 'exec'), CX_)
if os.environ.get('CARDS'):
    CX_['install']()
CP['install']()
if os.environ.get('CARDS') and WL['LOCK']:
    WL['install']()                                           # (after card_extras and card_poses: it has the last word)
if EMIT is not None:
    def _dim_cards(scene, *a):
        for m in bpy.data.materials:
            if m.use_nodes and 'sprite' in m.node_tree.nodes:
                for n_ in m.node_tree.nodes:
                    if n_.type == 'EMISSION':
                        n_.inputs['Strength'].default_value = EMIT
    bpy.app.handlers.frame_change_post.append(_dim_cards)
    bpy.app.handlers.render_pre.append(_dim_cards)
SHADE = {}
if SET == 'sm':
    SHADE = {'card_comrade1': 0.35, 'card_comrade2': 0.35}
    if CAMN == 'n2':
        SHADE.update({'card_grayson': 0.28, 'card_sol0': 0.6, 'card_sol1': 0.6, 'card_sol2': 0.6, 'card_sol3': 0.6})


def _shade(scene, *a):
    for mn, v in SHADE.items():
        m = bpy.data.materials.get(mn)
        if not m or 'shade' in m.node_tree.nodes:
            continue
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        em = next((n for n in nt.nodes if n.type == 'EMISSION'), None)
        for inp in [b.inputs['Base Color']] + ([em.inputs['Color']] if em else []):
            if not inp.links:
                continue
            src = inp.links[0].from_socket
            mu = nt.nodes.new('ShaderNodeMixRGB')
            mu.name = 'shade' if inp is b.inputs['Base Color'] else 'shade2'
            mu.blend_type, mu.inputs['Fac'].default_value = 'MULTIPLY', 1.0
            mu.inputs[2].default_value = (v, v, v * 1.12, 1)
            nt.links.new(src, mu.inputs[1])
            nt.links.new(mu.outputs[0], inp)
if SHADE:
    bpy.app.handlers.frame_change_pre.append(_shade)
    bpy.app.handlers.render_pre.append(_shade)
W_, H_ = (int(v) for v in os.environ.get('PX', '1920x1080').split('x'))
sc.render.resolution_x, sc.render.resolution_y = W_, H_
sc.render.resolution_percentage = SCALE
os.makedirs(OUT, exist_ok=True)
if MODE == 'still':
    jobs = [(FRAME, os.path.join(OUT, f'ch67_{CAMN}_f{FRAME:03d}.png'))]
else:
    d_ = os.path.join(OUT, CAMN)
    os.makedirs(d_, exist_ok=True)
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(0, N, int(os.environ.get('STEP', '1')))
    jobs = [(f, os.path.join(d_, f'{f:04d}.png')) for f in FR]
print('CH67 built:', CAMN, MODE, 'frames', N, 'objects', len(bpy.data.objects), 'cards', len(CARDS_ALL), 'kit people', len(PEOPLE),
      'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render), flush=True)


def rail_mask(f):
    """the share of the frame covered by the parapet and its cap (polygons projected and filled, 192 x 108)"""
    from bpy_extras.object_utils import world_to_camera_view
    gy, gx = np.mgrid[0:108, 0:192]
    gx, gy = (gx + 0.5) / 192.0, 1.0 - (gy + 0.5) / 108.0
    a = np.zeros((108, 192), bool)
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    cam_ = sc.camera
    for nm_ in RAILOBS:
        ob = bpy.data.objects.get(nm_)
        if not ob or ob.hide_render:
            continue
        me = ob.evaluated_get(dg).to_mesh()
        mw = ob.matrix_world
        for p_ in me.polygons:
            pts = [world_to_camera_view(sc, cam_, mw @ me.vertices[i].co) for i in p_.vertices]
            if any(q.z <= 0.01 for q in pts):
                continue
            xs, ys = [q.x for q in pts], [q.y for q in pts]
            if max(xs) < 0 or min(xs) > 1 or max(ys) < 0 or min(ys) > 1:
                continue
            inside_p = np.ones_like(a)
            inside_n = np.ones_like(a)
            for k in range(len(pts)):
                x0, y0, x1, y1 = xs[k], ys[k], xs[(k + 1) % len(pts)], ys[(k + 1) % len(pts)]
                cr = (x1 - x0) * (gy - y0) - (y1 - y0) * (gx - x0)
                inside_p &= cr >= 0
                inside_n &= cr <= 0
            a |= inside_p | inside_n
        ob.evaluated_get(dg).to_mesh_clear()
    return a.mean()


if SET == 'se' and os.environ.get('RAILMASK'):
    for f in [int(v) for v in os.environ['RAILMASK'].split(',')]:
        r_ = rail_mask(f)
        print(f'RAIL f{f}: {100 * r_:.1f}% of the frame  cam {tuple(round(v, 2) for v in sc.camera.matrix_world.translation)} '
              f'aim {tuple(round(v, 2) for v in aim.matrix_world.translation)}', flush=True)
if os.environ.get('NORENDER'):
    jobs = []
for f, path in jobs:
    if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t, 2), flush=True)
