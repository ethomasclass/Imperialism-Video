# SET 3: Colon, the night of Nov 3, 1903. CAM = s03_01 (Front Street, the first sweep), s03_02 (the cold engine), s03_03 (the
# eye). Spec P/ep4/scenes/set03_colon_BUILDSPEC.md, log NOTES_set03.md, runner ep4/tools/set03.sh. Metres, +x east, +y north,
# street z 0; the bay is west. The searchlight is staging (no source says the Nashville used it on the troops).
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
SETN, TAG = 'set03', 'SET03'
CAMN = os.environ.get('CAM', 's03_01')
ED = {}
exec(compile(open(os.path.join(HERE, 'set03_edit.py'), encoding='utf-8').read(), 'set03_edit.py', 'exec'), ED)
# night: the "sun" is a faint moon behind cloud; the key is the ship's lamp
LIGHT = dict(elev=32, az=262, e=0.16, col=(0.62, 0.74, 1.0), amb=1.0, amb_col=(0.030, 0.037, 0.085), haze='#2c3157', hk=900.0,
             sky=[(0.0, '#4a4f7c'), (0.05, '#3d4070'), (0.16, '#2c2f5c'), (0.40, '#1b1d42'), (0.8, '#12132f')],
             glow='#8c9ac8', glow_k=0.14, glow_w=0.86, glow_at=(9, 286), casc=140, vend=90.0)
for part in ('set23_base.py', 'set23_kit.py'):
    exec(compile(open(os.path.join(HERE, part), encoding='utf-8').read(), part, 'exec'), globals())

# the ship: where s03_01 and s03_03 see her; in s03_02 the lamp is moved south-west (she is out of frame) so that the beam
# rakes the engine's front and side
SHIP = Vector((-315.0, 221.0, -1.6))
LAMP = SHIP + Vector((0, 0, 14.5))
if CAMN == 's03_02':
    LAMP = Vector((-290.0, -78.0, 15.0))
GO = ('ep4_colombian_soldier', 'ep4_colombian_soldier_v1', 'ep4_colombian_soldier_v2', 'ep4_colombian_soldier_v3')


# ------------------------------------------------------------------ materials
def wetten(m, lo=.10, hi=.62, scale=.55, dark=.55, spec=.55):
    """wet ground: noise patches of near-mirror water (darker, smooth) between rougher earth"""
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    src = b.inputs['Base Color'].links[0].from_socket
    geo = _n(nt, 'ShaderNodeNewGeometry')
    no = _n(nt, 'ShaderNodeTexNoise')
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = scale, 4
    nt.links.new(geo.outputs['Position'], no.inputs['Vector'])
    k = _ramp(nt, no.outputs['Fac'], [(.47, (0, 0, 0)), (.53, (1, 1, 1))])
    nt.links.new(_mix(nt, src, (dark,) * 3, _inv(nt, k), 'MULTIPLY'), b.inputs['Base Color'])
    mr = _n(nt, 'ShaderNodeMapRange')
    nt.links.new(k, mr.inputs[0])
    mr.inputs[3].default_value, mr.inputs[4].default_value = lo, hi
    nt.links.new(mr.outputs[0], b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = spec
    bn = _n(nt, 'ShaderNodeTexNoise')
    bn.inputs['Scale'].default_value, bn.inputs['Detail'].default_value = 7.0, 4
    nt.links.new(geo.outputs['Position'], bn.inputs['Vector'])
    bp = _n(nt, 'ShaderNodeBump')
    bp.inputs['Distance'].default_value = .05
    nt.links.new(k, bp.inputs['Strength'])
    nt.links.new(bn.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def _inv(nt, s):
    i = _n(nt, 'ShaderNodeInvert')
    nt.links.new(s, i.inputs['Color'])
    return i.outputs[0]


def sheen(m, rough=.35, spec=.5):
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value, b.inputs['Specular IOR Level'].default_value = rough, spec
    return m


M['earth'] = wetten(surf('c_earth', '#7a6a58', blot=.22, facet=.10))
M['mud'] = wetten(surf('c_mud', '#5d5248', blot=.25, facet=.12), scale=.8)
M['ballast'] = sheen(surf('c_ballast', '#6a6560', blot=.35, facet=.25), .5, .4)
M['tie'] = sheen(surf('c_tie', '#54443a', blot=.2, grain='x'), .5, .4)
M['rail'] = sheen(surf('c_rail', '#7b7a7c', blot=.12), .22, .7)
M['board'] = coursed(surf('c_board', '#8b96a0', blot=.18, streak=.35, grime=.35, grime_h=1.2), 5.0, .19, depth=.42, jitter=.16, mortar=.018)
M['board2'] = coursed(surf('c_board2', '#a08e74', blot=.18, streak=.35, grime=.35, grime_h=1.2), 5.0, .19, depth=.42, jitter=.16, mortar=.018)
M['board3'] = coursed(surf('c_board3', '#7f9a86', blot=.18, streak=.35, grime=.35, grime_h=1.2), 5.0, .19, depth=.42, jitter=.16, mortar=.018)
M['stonew'] = coursed(surf('c_stone', '#a39c90', blot=.16, streak=.3, grime=.3, grime_h=1.0), .8, .36, depth=.35, jitter=.18)
M['post'] = sheen(surf('c_post', '#b9b7ab', blot=.15, streak=.25), .55, .3)
M['tin'] = sheen(surf('c_tin', '#808a96', blot=.22, joints={'axis': 'y', 'every': .22}), .30, .6)
M['tinr'] = sheen(surf('c_tinr', '#8f6b58', blot=.30, joints={'axis': 'y', 'every': .22}), .36, .5)
M['shut'] = surf('c_shut', '#4c6a64', blot=.2, streak=.3)
M['dark'] = surf('c_dark', '#17171c', blot=0.0)
M['iron'] = sheen(surf('c_iron', '#3a3a3e', blot=.2), .35, .5)
M['brass'] = sheen(surf('c_brass', '#b08d46', blot=.1), .28, .7)
M['cabred'] = sheen(surf('c_cabred', '#8a3f2a', blot=.15), .45, .4)
M['wharf'] = sheen(surf('c_wharf', '#746a60', blot=.2, plank={'w': .28, 'l': 5.0, 'axis': 'x', 'gap': .02}), .45, .45)
M['pile'] = sheen(surf('c_pile', '#57504a', blot=.25, streak=.3), .5, .3)
M['sack'] = surf('c_sack', '#b7a27a', blot=.2)
M['crate'] = coursed(surf('c_crate', '#97784f', blot=.2), 3.0, .16, depth=.4, jitter=.15)
M['banana'] = surf('c_banana', '#6f8c3c', blot=.25)
M['coach'] = coursed(surf('c_coach', '#c79a4c', blot=.16, streak=.4, grime=.4, grime_h=1.6), 30.0, .12, depth=.22, jitter=.08, mortar=.012)
M['coachd'] = sheen(surf('c_coachd', '#5f3a2a', blot=.16), .4, .4)
M['cloth1'] = surf('c_cl1', '#d8d2c2', blot=.08)
M['cloth2'] = surf('c_cl2', '#8f5a4c', blot=.1)
M['trunk'] = surf('c_trunk', '#7d7468', blot=.2, joints={'axis': 'z', 'every': .35})
M['leaf'] = sheen(surf('c_leaf', '#3f6b4a', blot=.2, facet=.15), .4, .4)
M['leaf2'] = sheen(surf('c_leaf2', '#5a8454', blot=.2, facet=.15), .4, .4)
M['rope'] = surf('c_rope', '#b5a580', blot=.0, facet=0)
M['gun'] = sheen(surf('c_gun', '#4c3226', blot=.1), .4, .4)
M['steel'] = sheen(surf('c_steel', '#4a4c52', blot=.1), .3, .6)
M['blanket'] = surf('c_blanket', '#8c4a3c', blot=.15)
M['win'] = emat('c_win', '#ffbe66', 2.1)
M['winlo'] = emat('c_winlo', '#e58a3a', .75)
M['lampg'] = emat('c_lampg', '#ffd08a', 5.0)
for k_ in ('board', 'board2', 'board3', 'tin', 'tinr', 'leaf', 'leaf2', 'earth', 'mud'):
    hazed(M[k_], 420.0, .8)

# the 4-4-0 of SET 4 (set04_r4.py): its loco / tender builders, run with this set's paints
S4 = open(os.path.join(HERE, 'set04_culebra.py'), encoding='utf-8').read()
S5 = open(os.path.join(HERE, 'set04_r4.py'), encoding='utf-8').read()


def grab(src, name):
    i = src.index(f'def {name}(')
    j = i + 1
    L_ = src[i:].split('\n')
    out = [L_[0]]
    for l in L_[1:]:
        if l.strip() and not l.startswith((' ', '\t')):
            break
        out.append(l)
    return '\n'.join(out) + '\n'


exec(''.join(grab(S4, n) for n in ('ico', 'empty', 'parent', 'wheels')) + ''.join(grab(S5, n) for n in ('_cylY', 'loco', 'tender')), globals())
M['loco_blk'] = sheen(surf('c_lo_blk', '#3a3b42', blot=.16, facet=.05, streak=.2), .26, .75)
M['loco_box'] = sheen(surf('c_lo_box', '#4a4644', blot=.28, streak=.3), .40, .5)
M['loco_cab'] = sheen(surf('c_lo_cab', '#3f5f4c', blot=.16, grime=.3, grime_h=2.2, joints={'axis': 'y', 'every': .14}), .4, .5)
M['coal'] = sheen(surf('c_coal', '#26262a', blot=.2, facet=.25), .3, .6)
M['lamp'] = sheen(surf('c_lens', '#2e3a48', blot=0, facet=0), .14, .8)


# ------------------------------------------------------------------ the beam
def smk(keys, f):
    """smooth keys [(frame, value or tuple)]"""
    if f <= keys[0][0]:
        return Vector(keys[0][1])
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if f <= b:
            return Vector(va).lerp(Vector(vb), ease_io((f - a) / (b - a)) if b > a else 1)
    return Vector(keys[-1][1])


BEAM = {}
DEG = 2.9                                                      # the cone's full angle


def build_beam(aim, power=1.5e7, cone=.12):
    """the lamp (a spot at the ship's bridge) following aim(f), and its visible blade: an additive cone, soft at the edges,
    with slow drifting noise in it"""
    ld = bpy.data.lights.new('searchlight', 'SPOT')
    ld.energy, ld.color = power, (.80, .90, 1.0)
    ld.spot_size, ld.spot_blend = math.radians(DEG), .35
    ld.shadow_soft_size, ld.shadow_buffer_clip_start, ld.shadow_buffer_bias = .12, 60.0, .5
    ld.use_contact_shadow = False
    ld.specular_factor = .04 if CAMN == 's03_03' else .30      # (s03_03 looks down the beam: the rails flashed)
    lo = link(bpy.data.objects.new('searchlight', ld))
    lo.location = LAMP
    rots, prev = [], None
    for f in range(N):
        BEAM[f] = Vector(aim(f))
        e = look_rot(LAMP, BEAM[f])
        if prev is not None:
            e.make_compatible(prev)
        prev = e
        rots.append(tuple(e))
    bake_vec(lo, 'rotation_euler', list(range(N)), rots, interp='LINEAR')
    L_ = 470.0
    bm = bmesh.new()
    nseg, nl = 40, 26
    ring = []
    for i in range(nl + 1):
        z = L_ * (i / nl)
        r_ = .35 + z * math.tan(math.radians(DEG / 2)) * .92
        ring.append([bm.verts.new((r_ * math.cos(2 * math.pi * j / nseg), r_ * math.sin(2 * math.pi * j / nseg), -z)) for j in range(nseg)])
    for i in range(nl):
        for j in range(nseg):
            bm.faces.new((ring[i][j], ring[i][(j + 1) % nseg], ring[i + 1][(j + 1) % nseg], ring[i + 1][j]))
    m = bpy.data.materials.new('beamcone')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    geo = _n(nt, 'ShaderNodeNewGeometry')
    dt = _n(nt, 'ShaderNodeVectorMath', operation='DOT_PRODUCT')
    nt.links.new(geo.outputs['Normal'], dt.inputs[0])
    nt.links.new(geo.outputs['Incoming'], dt.inputs[1])
    ab = _n(nt, 'ShaderNodeMath', operation='ABSOLUTE')
    nt.links.new(dt.outputs['Value'], ab.inputs[0])
    edge = _ramp(nt, ab.outputs[0], [(0.0, (0, 0, 0)), (.25, (.25,) * 3), (.9, (1, 1, 1))])
    tc = _n(nt, 'ShaderNodeTexCoord')
    sp = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sp.inputs[0])
    dv = _n(nt, 'ShaderNodeMath', operation='DIVIDE')
    nt.links.new(sp.outputs['Z'], dv.inputs[0])
    dv.inputs[1].default_value = -L_
    fall = _ramp(nt, dv.outputs[0], [(0.0, (1, 1, 1)), (.12, (.75,) * 3), (.5, (.50,) * 3), (.9, (.34,) * 3), (1.0, (0, 0, 0))])
    no = _n(nt, 'ShaderNodeTexNoise', noise_dimensions='4D')
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = .09, 3
    nt.links.new(geo.outputs['Position'], no.inputs['Vector'])
    ix = list(no.inputs).index(no.inputs['W'])
    bake(nt, f'nodes["{no.name}"].inputs[{ix}].default_value', 0, [0, N], [0, N / 60], 'LINEAR')
    nz = _ramp(nt, no.outputs['Fac'], [(.3, (.6,) * 3), (.7, (1.25,) * 3)])
    v = _mix(nt, _mix(nt, edge, fall), nz)
    em = _n(nt, 'ShaderNodeEmission')
    em.inputs['Color'].default_value = (.70, .84, 1.0, 1)
    ml = _n(nt, 'ShaderNodeMath', operation='MULTIPLY')
    nt.links.new(v, ml.inputs[0])
    fr = list(range(N))

    def blade(f):                                                  # brighter seen from the side, held back when the lens is inside it
        a = (BEAM[f] - LAMP).normalized()
        c = cam_at(f) - LAMP
        ang = math.degrees(math.acos(max(-1, min(1, a.dot(c.normalized())))))
        return cone * (1 + 2.6 * smooth((ang - 2.0) / 5.0))
    bake(nt, f'nodes["{ml.name}"].inputs[1].default_value', 0, fr, [blade(f) for f in fr], 'LINEAR')
    nt.links.new(ml.outputs[0], em.inputs['Strength'])
    tr = _n(nt, 'ShaderNodeBsdfTransparent')
    ad = _n(nt, 'ShaderNodeAddShader')
    nt.links.new(tr.outputs[0], ad.inputs[0])
    nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs['Surface'])
    m.blend_method, m.shadow_method = 'BLEND', 'NONE'
    ob = bm_ob('beam', bm, m)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.location = LAMP
    bake_vec(ob, 'rotation_euler', list(range(N)), rots, interp='LINEAR')
    return lo


def lit(p, f):
    """1 inside the beam's core at frame f, 0 outside"""
    a = (BEAM[min(max(f, 0), N - 1)] - LAMP).normalized()
    b = (Vector(p) - LAMP).normalized()
    ang = math.degrees(math.acos(max(-1, min(1, a.dot(b)))))
    return ang < DEG * .42


def lit_window(p):
    fr = [f for f in range(N) if lit(p, f)]
    return (fr[0], fr[-1]) if fr else None


def eye_glow(scale=1.0, k=1.0):
    """the lamp seen from the lens: a small hard disc, halo and star that swell as the beam lines up with the camera"""
    def al(f):
        a = (BEAM[min(f, N - 1)] - LAMP).normalized()
        b = (cam_at(min(f, N - 1)) - LAMP).normalized()
        ang = math.degrees(math.acos(max(-1, min(1, a.dot(b)))))
        return math.exp(-(ang / 2.6) ** 2), math.exp(-(ang / 9.0) ** 2)
    to = (cam_at(N // 2) - LAMP).normalized()
    core = quad('eye_core', soft('eye_core', '#f4f9ff', 1.0, 6.0, noise=0, add=True), 1.0)
    halo = quad('eye_halo', soft('eye_halo', '#9fc2ff', .75, 1.0, noise=0, add=True), 1.0)
    flare = quad('eye_flare', soft('eye_flare', '#cfe2ff', .8, 1.2, noise=0, add=True), 1.0, .022)
    face_bake(core, lambda f: LAMP + to * 4, lambda f: scale * (3.4 + 13 * al(f)[0]), lambda f: 1.0, step=1)
    face_bake(halo, lambda f: LAMP + to * 5, lambda f: scale * (12 + 22 * al(f)[1] + 120 * al(f)[0] * k), lambda f: .45 + .55 * al(f)[0], step=1)
    face_bake(flare, lambda f: LAMP + to * 6, lambda f: scale * (20 + 60 * al(f)[1] + 240 * al(f)[0] * k), lambda f: .35 + .65 * al(f)[0], step=1)


def rain(c, size=(13, 13, 6.5), n=1100, seed=1, wind=(.5, -.3), k=1.0):
    """drizzle: thin streaks that only show in light (a lit, part-transparent paint). Two stacked boxes fall and wrap"""
    m = bpy.data.materials.new('rain')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    d, t, tr = _n(nt, 'ShaderNodeBsdfDiffuse'), _n(nt, 'ShaderNodeBsdfTranslucent'), _n(nt, 'ShaderNodeBsdfTransparent')
    for q in (d, t):
        q.inputs['Color'].default_value = (.85, .92, 1, 1)
    a, b = _n(nt, 'ShaderNodeAddShader'), _n(nt, 'ShaderNodeMixShader')
    nt.links.new(d.outputs[0], a.inputs[0])
    nt.links.new(t.outputs[0], a.inputs[1])
    b.inputs[0].default_value = .16
    nt.links.new(tr.outputs[0], b.inputs[1])
    nt.links.new(a.outputs[0], b.inputs[2])
    nt.links.new(b.outputs[0], out.inputs['Surface'])
    m.blend_method, m.shadow_method = 'BLEND', 'NONE'
    rp = random.Random(seed)
    W, D, HH = size
    vs, fs = [], []
    slope = Vector((wind[0] / 8.0, wind[1] / 8.0, -1)).normalized()
    r_ = (Vector(c) - cam_at(N // 2)).to_2d().normalized()
    side = Vector((-r_.y, r_.x, 0))
    for _ in range(n):
        p = Vector((rp.uniform(-W / 2, W / 2), rp.uniform(-D / 2, D / 2), rp.uniform(0, HH)))
        if (Vector(c) + p - cam_at(N // 2)).length < 2.6:
            continue
        l, w = k * rp.uniform(.10, .22), k * rp.uniform(.0016, .0034)
        for z in (0, HH):
            i = len(vs)
            q = p + Vector((0, 0, z))
            vs += [q - side * w, q + side * w, q + side * w - slope * l, q - side * w - slope * l]
            fs.append((i, i + 1, i + 2, i + 3))
    ob = mesh_ob('rain', vs, fs, m)
    v = 7.5
    fr = list(range(0, N))
    zz = [-((f / FPS * v) % HH) for f in fr]
    bake_vec(ob, 'location', fr, [(c[0] - slope.x * z, c[1] - slope.y * z, c[2] + z) for z in zz], interp='CONSTANT')
    return ob


# ------------------------------------------------------------------ the place
def ground():
    B = Builder('gr')
    rp = random.Random(4)
    # the street: a gently uneven grid, ruts along it; the track bed; the mud bank and seawall
    bm = B.b(M['earth'])
    nx, ny = 26, 110
    xs = [1.0 + 13.6 * i / nx for i in range(nx + 1)]
    ys = [-26 + 130 * j / ny for j in range(ny + 1)]
    g = [[bm.verts.new((x, y, rp.uniform(-.018, .018) - .05 * math.exp(-((x - 5.2) / .25) ** 2) - .05 * math.exp(-((x - 6.9) / .25) ** 2) + .05 * math.sin(x * .5))) for x in xs] for y in ys]
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    B.box(M['mud'], -12, 1.2, -60, 130, -.5, -.07)
    B.box(M['ballast'], -5.0, -1.0, -60, 130, -.3, .06)
    B.box(M['ballast'], -10.0, -6.2, -60, 130, -.3, .04)
    for cx, sk in ((-3.0, 0), (-8.0, .2)):
        y = -40.0 + sk
        while y < 118:
            B.box(M['tie'], cx - 1.25, cx + 1.25, y, y + .24, .0, .15)
            y += .62
        for s in (-.76, .76):
            B.box(M['rail'], cx + s - .04, cx + s + .04, -60, 120, .15, .30)
            B.box(M['rail'], cx + s - .08, cx + s + .08, -60, 120, .13, .17)
    for k in range(900):                                        # ballast stones
        cx = rp.choice((-3.0, -8.0))
        B.ball(M['ballast'], (cx + rp.uniform(-2, 2), rp.uniform(-20, 40), .05), rp.uniform(.04, .10), (1, 1, .7), sub=1, jit=.25, seed=k)
    B.box(M['stonew'], -13.0, -12.0, -60, 34, -2.6, .42)        # the seawall
    B.box(M['post'], -13.1, -11.9, -60, 34, .42, .54)
    # street litter: banana skins and leaves, a crushed crate, stones
    for k in range(150):
        x, y = rp.uniform(1.5, 13), rp.uniform(-14, 40)
        a, s = rp.uniform(0, 6.28), rp.uniform(.05, .14)
        B.face(M['banana' if k % 3 else 'sack'], [(x + s * math.cos(a), y + s * math.sin(a), .07), (x - .5 * s * math.sin(a), y + .5 * s * math.cos(a), .09), (x - s * math.cos(a), y - s * math.sin(a), .07)])
    B.done()


def water_bay():
    m = bpy.data.materials.new('bay')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb('#1a2440') + (1,)
    b.inputs['Roughness'].default_value = .16
    b.inputs['Specular IOR Level'].default_value = .7
    geo = _n(nt, 'ShaderNodeNewGeometry')
    nm = None
    no = _n(nt, 'ShaderNodeTexNoise', noise_dimensions='4D')
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = .30, 6
    nt.links.new(geo.outputs['Position'], no.inputs['Vector'])
    ix = list(no.inputs).index(no.inputs['W'])
    bake(nt, f'nodes["{no.name}"].inputs[{ix}].default_value', 0, [0, N], [0, N / FPS * .5], 'LINEAR')
    bp = _n(nt, 'ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .45, .5
    nt.links.new(no.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    mesh_ob('bay', [(-3000, -3000, -1.6), (-12.5, -3000, -1.6), (-12.5, 34, -1.6), (-12.5, 3000, -1.6), (-3000, 3000, -1.6)], [(0, 1, 2, 3, 4)], m)
    # the far shore and its hills, three tones
    B = Builder('shore')
    rp = random.Random(8)
    for t, (dd, hh, hx) in enumerate(((1500, 90, '#34365f'), (1150, 46, '#2b2d52'), (900, 16, '#20223f'))):
        mt = emat(f'shore{t}', hx, 1.0)
        pts = []
        for j in range(60):
            a = math.radians(225 + 150 * j / 59)
            pts.append((dd * math.sin(a), dd * math.cos(a), hh * (.35 + .65 * abs(math.sin(j * .31 + t * 2) * math.sin(j * .12 + t))) + rp.uniform(0, hh * .08)))
        for p, q in zip(pts, pts[1:]):
            B.face(mt, [(p[0], p[1], -2), (q[0], q[1], -2), q, p])
    for k in range(9):                                          # a few lamps on the far shore
        a = math.radians(rp.uniform(268, 330))
        B.ball(M['lampg'], (890 * math.sin(a), 890 * math.cos(a), rp.uniform(2, 7)), 1.1, sub=1)
    B.done()


def reflect_lane(m_hex, p, w, n, seed, d0, d1, strength=1.0):
    """a broken lane of light on the water from p toward the lens: short bars that wink"""
    rp = random.Random(seed)
    c = cam_at(N // 2)
    u = (Vector((c.x, c.y, 0)) - Vector((p.x, p.y, 0)))
    D = u.length
    u.normalize()
    s = Vector((-u.y, u.x, 0))
    m = emat(f'lane{seed}', m_hex, strength)
    for g in range(6):
        bm = bmesh.new()
        for k in range(n):
            d = d0 + (d1 - d0) * rp.random() ** 1.3
            q = Vector((p.x, p.y, -1.50)) + u * d + s * rp.gauss(0, w * (.5 + d / D))
            if q.x > -13.5:
                continue
            a, h = rp.uniform(.5, 2.4) * (.4 + d / D), rp.uniform(.10, .35) * (2.0 - d / D)
            bm.faces.new([bm.verts.new(v) for v in (q - s * a, q - u * h * 2, q + s * a, q + u * h * 2)])
        ob = bm_ob(f'lane{seed}_{g}', bm, m)
        fr = list(range(0, N, 2))
        bake(ob, 'hide_render', 0, fr, [0 if math.sin(2 * math.pi * (f / 34 + g / 6)) > -.35 else 1 for f in fr])


def lamp_point(name, loc, w, col=(1.0, .62, .28), size=.10, spot=None):
    L_ = bpy.data.lights.new(name, 'POINT')
    L_.energy, L_.color, L_.shadow_soft_size = w, col, size
    o = link(bpy.data.objects.new(name, L_))
    o.location = loc
    return o


def house(name, y0, w, mat_, tin, seed, lit_w=(), door_lit=False, storeys=2, office=False):
    """a wooden verandah house on the street's east side: front wall x 14, two-storey verandah out to x 11.6, posts, rail,
    shutters, a pitched tin roof over it all"""
    rp = random.Random(seed)
    B = Builder(name)
    X0, X1, XV = 14.0, 24.0, 11.6
    y1 = y0 + w
    h1, h2 = 3.2, (2.9 if storeys == 2 else 0)
    top = h1 + h2
    B.box(M['stonew'] if office else mat_, X0, X1, y0, y1, 0, h1)
    if storeys == 2:
        B.box(mat_, X0, X1, y0, y1, h1, top)
    B.box(M['wharf'], XV, X0, y0 - .1, y1 + .1, -.05, .24)
    n = max(3, int(round(w / 2.7)))
    for i in range(n + 1):
        y = y0 + .12 + (w - .24) * i / n
        B.box(M['post'], XV + .02, XV + .16, y - .07, y + .07, .2, top)
        B.box(M['post'], XV - .03, XV + .21, y - .12, y + .12, .2, .55)
        for zc in ([h1 - .28, top - .28] if storeys == 2 else [h1 - .28]):
            for s in (-1, 1):                                    # brackets
                if y0 < y + s * .4 < y1:
                    B.box(M['post'], XV + .05, XV + .13, y + s * .08 - .04 * (s < 0), y + s * .55, zc, zc + .09, Matrix.Rotation(s * .6, 4, 'X'))
    if storeys == 2:
        B.box(M['post'], XV, X0, y0 - .1, y1 + .1, h1 - .12, h1 + .06)
        B.box(M['dark'], XV + .1, X0, y0, y1, h1 - .16, h1 - .12)
        for z in (h1 + .35, h1 + .95):
            B.box(M['post'], XV + .05, XV + .12, y0, y1, z, z + .07)
        for k in range(int(w / .19)):
            B.box(M['post'], XV + .065, XV + .105, y0 + .1 + k * .19, y0 + .14 + k * .19, h1 + .38, h1 + .95)
    xr = XV - .45
    bm = B.b(tin)
    rise = 2.1
    xm = (xr + X1 + .4) / 2
    for (xa, za, xb, zb) in ((xr, top - .05, xm, top + rise), (xm, top + rise, X1 + .4, top - .05)):
        bm.faces.new([bm.verts.new(p) for p in ((xa, y0 - .5, za), (xa, y1 + .5, za), (xb, y1 + .5, zb), (xb, y0 - .5, zb))])
    for k in range(int((w + 1) / .44)):                          # standing seams catch the beam
        y = y0 - .5 + k * .44
        B.cyl(tin, (xr, y, top - .03), (xm, y, top + rise + .02), .022, n=4, caps=False)
    for y in (y0 - .05, y1 + .05):
        B.face(mat_, [(xr + .4, y, top - .05), (X1, y, top - .05), (xm, y, top + rise - .05)])
    B.box(M['post'], xr - .02, xr + .04, y0 - .5, y1 + .5, top - .22, top - .02)
    # openings: a door in the middle bay, shuttered windows; some lit
    for st_ in range(storeys):
        z = st_ * h1
        for i in range(n):
            y = y0 + .12 + (w - .24) * (i + .5) / n
            idx = st_ * 10 + i
            on = idx in lit_w
            if i == n // 2:
                B.box(M['win' if (door_lit and st_ == 0) else 'dark'], X0 - .05, X0 + .02, y - .52, y + .52, z + .26, z + 2.35)
                for s in (-1, 1):
                    B.box(M['post'], X0 - .10, X0, y + s * .6 - .07, y + s * .6 + .07, z + .2, z + 2.45)
                B.box(M['post'], X0 - .12, X0, y - .75, y + .75, z + 2.38, z + 2.5)
                if door_lit and st_ == 0:
                    area(f'{name}_door', (X0 - .15, y, 1.4), (4, y - .5, .0), 1.0, 95, (1.0, .60, .26), 2.0)
                continue
            B.box(M['win' if on else 'dark'], X0 - .04, X0 + .02, y - .42, y + .42, z + .95, z + 2.25)
            if on:
                for q in (-.14, .14):
                    B.box(M['post'], X0 - .07, X0 - .03, y + q * 1.0 - .015, y + q + .015, z + .95, z + 2.25)
                B.box(M['post'], X0 - .07, X0 - .03, y - .42, y + .42, z + 1.58, z + 1.62)
                area(f'{name}_w{idx}', (X0 - .15, y, z + 1.6), (5, y, z - .4), .8, 42, (1.0, .60, .26), 1.2)
            for s in (-1, 1):
                B.box(M['shut'], X0 - .09, X0 - .03, y + s * .68 - .24, y + s * .68 + .24, z + .9, z + 2.3)
                for q in range(7):
                    B.box(M['shut'], X0 - .12, X0 - .08, y + s * .68 - .2, y + s * .68 + .2, z + 1.0 + q * .18, z + 1.08 + q * .18)
    if rp.random() < .5 or office:                                # a blank signboard
        B.box(M['board2'], XV - .06, XV + .0, (y0 + y1) / 2 - 1.5, (y0 + y1) / 2 + 1.5, h1 - .75, h1 - .2)
        B.box(M['post'], XV - .09, XV - .05, (y0 + y1) / 2 - 1.55, (y0 + y1) / 2 + 1.55, h1 - .22, h1 - .15)
    for k in range(2):                                            # benches and barrels under the verandah
        by = rp.uniform(y0 + 1, y1 - 1)
        B.cyl(M['crate'], (12.9, by, .24), (12.9, by, 1.05), .30, .28, n=10)
    B.done()
    if storeys == 2 and rp.random() < .8:                         # washing on the upper rail
        for k in range(3):
            y = y0 + 1.0 + k * 1.15
            cloth(f'{name}_wash{k}', M[rp.choice(['cloth1', 'cloth1', 'cloth2'])], .9, 1.0,
                  lambda f, u, v, y=y, k=k: Vector((XV - .02 - .13 * v * (1 + math.sin(f / 9 + k * 2 + u * 2)), y + .9 * u, h1 + .98 - v * (.95 - .1 * (k % 2)))), nx=6, nz=6, step=4)


def street():
    house('h0', -27.0, 10.5, M['board2'], M['tin'], 1, lit_w=(11,), door_lit=False)
    house('h1', -15.5, 9.5, M['board'], M['tinr'], 2, lit_w=(0, 12), door_lit=True)
    house('office', -5.0, 11.5, M['board3'], M['tin'], 3, lit_w=(1, 3, 10), door_lit=True, office=True)
    house('h3', 7.6, 8.5, M['board2'], M['tinr'], 4, lit_w=(12,), storeys=2)
    house('h4', 17.2, 10.5, M['board'], M['tin'], 5, lit_w=(0, 13), door_lit=True)
    house('h5', 28.8, 8.0, M['board3'], M['tin'], 6, lit_w=(10,), storeys=1)
    house('h6', 37.8, 11.0, M['board2'], M['tinr'], 7, lit_w=(0, 11, 12), door_lit=True)
    house('h7', 50.0, 10.0, M['board'], M['tin'], 8, lit_w=(13,))
    house('h8', 61.5, 12.0, M['board3'], M['tin'], 9, lit_w=(1, 11), door_lit=True)
    B = Builder('poles')
    for k, y in enumerate((-9, 13, 35, 57, 79)):                  # telegraph poles between the street and the track
        x = 1.35
        B.cyl(M['pile'], (x, y, -.2), (x, y, 7.6), .12, .09, n=7)
        B.box(M['pile'], x - .9, x + .9, y - .05, y + .05, 6.9, 7.02)
        for q in (-.8, -.4, .4, .8):
            B.cyl(M['post'], (x + q, y, 7.02), (x + q, y, 7.16), .035, n=6)
    for (ya, yb) in ((-9, 13), (13, 35), (35, 57), (57, 79)):
        for q in (-.8, -.4, .4, .8):
            pts = [Vector((1.35 + q, ya + (yb - ya) * t / 8, 7.14 - .5 * math.sin(math.pi * t / 8))) for t in range(9)]
            for a, b in zip(pts, pts[1:]):
                B.cyl(M['dark'], a, b, .010, n=3, caps=False)
    B.done()
    for i, (x, y, h, s) in enumerate(((27, -2, 12, 1), (29, 15, 13.5, 2), (27.5, 34, 12, 3), (30, 47, 14, 4), (26, 72, 12, 5), (10.5, 76, 10, 6))):
        palm(f'palm{i}', x, y, h, s, M['trunk'], M['leaf'], M['leaf2'], wind=70, royal=False, L=3.8, nf=12)


def wharf():
    B = Builder('wharf')
    x0, x1, y0, y1 = -46, -12, 34, 68
    B.box(M['wharf'], x0, x1, y0, y1, .12, .34)
    B.box(M['pile'], x0 - .1, x1, y0 - .12, y0 + .12, -.2, .40)
    B.box(M['pile'], x0 - .12, x0 + .12, y0, y1, -.2, .40)
    for x in range(int(x0), int(x1) + 1, 3):
        B.cyl(M['pile'], (x, y0, -2.6), (x, y0, .95 if x % 2 == 0 else .3), .19, n=8)
        B.cyl(M['pile'], (x, y0 + 4, -2.6), (x, y0 + 4, .2), .17, n=6)
    # the freight shed, a lantern post, cargo
    sy0, sy1 = 44, 66
    B.box(M['board'], -36, -17, sy0, sy1, .34, 5.0)
    bm = B.b(M['tin'])
    for (xa, za, xb, zb) in ((-37, 4.8, -26.5, 7.6), (-26.5, 7.6, -16, 4.8)):
        bm.faces.new([bm.verts.new(p) for p in ((xa, sy0 - .8, za), (xa, sy1 + .8, za), (xb, sy1 + .8, zb), (xb, sy0 - .8, zb))])
    B.face(M['board'], [(-36, sy0 - .01, 5.0), (-17, sy0 - .01, 5.0), (-26.5, sy0 - .01, 7.5)])
    for k in range(3):
        B.box(M['dark'], -33.5 + k * 6, -30.5 + k * 6, sy0 - .06, sy0, .4, 3.6)
        B.box(M['shut'], -30.4 + k * 6, -28.6 + k * 6, sy0 - .12, sy0 - .05, .4, 3.6)
    rp = random.Random(2)
    for k in range(26):
        x, y = rp.uniform(-42, -15), rp.uniform(35.4, 42.5)
        q = rp.random()
        if q < .4:
            for j in range(rp.randint(1, 3)):
                B.ball(M['sack'], (x + rp.uniform(-.1, .1), y, .50 + .26 * j), .45, (1.1, .7, .36), sub=2, jit=.06, seed=k * 5 + j)
        elif q < .7:
            B.cyl(M['crate'], (x, y, .34), (x, y, 1.22), .34, .34, n=12)
        else:
            s = rp.uniform(.6, 1.0)
            B.box(M['crate'], x - s / 2, x + s / 2, y - s / 2, y + s / 2, .34, .34 + s * .8)
    B.cyl(M['pile'], (-15.5, 35.2, .3), (-15.5, 35.2, 3.5), .09, .07, n=7)
    B.box(M['iron'], -15.6, -14.9, 35.16, 35.24, 3.4, 3.46)
    B.cyl(M['lampg'], (-15.0, 35.2, 2.95), (-15.0, 35.2, 3.25), .10, .08, n=8)
    B.cyl(M['iron'], (-15.0, 35.2, 3.25), (-15.0, 35.2, 3.40), .15, .03, n=8)
    B.done()
    lamp_point('lantern', (-15.0, 35.2, 2.85), 130, (1.0, .66, .32))
    moths(Vector((-15.0, 35.0, 3.1)), 7, 5)


def moths(c, n, seed):
    rp = random.Random(seed)
    for i in range(n):
        q = mesh_ob(f'moth{i}', [(-.05, 0, 0), (0, .015, .03), (.05, 0, 0), (0, -.015, -.025)], [(0, 1, 2, 3)], emat(f'mothm{i}', '#ffe0a8', 1.6))
        a, b, d, e = rp.uniform(3, 7), rp.uniform(2, 6), rp.uniform(0, 6), rp.uniform(.18, .55)
        fr = list(range(0, N))
        bake_vec(q, 'location', fr, [(c.x + e * math.cos(f / FPS * a + d), c.y + e * .6 * math.sin(f / FPS * b + d), c.z + .25 * math.sin(f / FPS * (a + b) * .6 + d)) for f in fr], interp='LINEAR')
        bake(q, 'rotation_euler', 1, fr, [1.2 * math.sin(f * 2.6 + d) for f in fr], 'LINEAR')


def train(y_front=10.2):
    """the idle 4-4-0 facing south on track 2, its tender, three closed coaches: no fire, no lamp, no smoke"""
    e = loco('loco')
    e.location, e.rotation_euler = (-3.0, y_front + 5.7, 0), (0, 0, math.pi)
    rp = random.Random(1)
    t = tender('tender', rp)
    t.location, t.rotation_euler = (-3.0, y_front + 12.9, 0), (0, 0, math.pi)
    B = Builder('trainx').at((-3.0, y_front + 5.7, 0), math.pi)
    for s in (-1, 1):                                            # spokes and rims, smokebox rivets, pipes, steps
        for y in (-1.6, .4):
            for k in range(12):
                a = 2 * math.pi * k / 12
                B.cyl(M['cabred'], (s * .955, y, 1.08), (s * .955, y + .60 * math.cos(a), 1.08 + .60 * math.sin(a)), .03, n=5)
            for k in range(24):
                a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
                B.cyl(M['rail'], (s * .95, y + .77 * math.cos(a0), 1.08 + .77 * math.sin(a0)), (s * .95, y + .77 * math.cos(a1), 1.08 + .77 * math.sin(a1)), .035, n=5, caps=False)
            B.cyl(M['brass'], (s * .94, y, 1.08), (s * 1.02, y, 1.08), .11, n=10)
        B.cyl(M['brass'], (s * .96, -1.3, 2.62), (s * .96, 4.2, 2.62), .025, n=6)
        B.cyl(M['rail'], (s * .60, 4.4, 1.3), (s * .45, 4.5, 2.0), .03, n=6)
        B.box(M['iron'], s * .95 - .2, s * .95 + .2, 4.35, 4.65, .55, .60)
    for k in range(22):
        a = 2 * math.pi * k / 22
        B.ball(M['rail'], (.86 * math.cos(a), 4.46, 2.35 + .86 * math.sin(a)), .030, sub=1)
        B.ball(M['rail'], (.70 * math.cos(a), 4.50, 2.35 + .70 * math.sin(a)), .020, sub=1)
    for k in range(3):                                            # door hinges, the hand wheel, number plate
        B.box(M['rail'], -.70, .10, 4.46, 4.50, 2.0 + k * .33, 2.05 + k * .33)
    B.cyl(M['brass'], (0, 4.48, 2.35), (0, 4.60, 2.35), .16, n=12)
    for k in range(8):
        a = math.pi * k / 4
        B.cyl(M['brass'], (0, 4.58, 2.35), (.24 * math.cos(a), 4.58, 2.35 + .24 * math.sin(a)), .018, n=5)
    # the headlamp: a round dead lens in a brass rim on its bracket
    B.cyl(M['brass'], (0, 4.40, 3.62), (0, 4.50, 3.62), .28, n=18)
    B.cyl(M['lamp'], (0, 4.45, 3.62), (0, 4.52, 3.62), .235, n=18)
    for s in (-1, 1):
        B.cyl(M['iron'], (s * .26, 4.1, 3.0), (s * .26, 4.1, 3.4), .035, n=5)
        B.cyl(M['iron'], (s * 1.0, 4.7, 1.15), (s * 1.0, 4.7, 1.62), .03, n=5)         # flag irons on the buffer beam
    B.box(M['iron'], -.14, .14, 4.72, 5.25, .80, .98)                                    # link and pin
    B.cyl(M['steel'], (0, 5.2, .72), (0, 5.2, 1.10), .035, n=6)
    B.done()
    L_ = 14.0
    yc = y_front + 16.4
    for c in range(3):
        B = Builder(f'coach{c}').at((-3.0, yc, 0))
        B.box(M['coach'], -1.45, 1.45, .9, L_ - .9, 1.15, 3.45)
        B.box(M['coachd'], -1.50, 1.50, .9, L_ - .9, 1.75, 1.83)
        B.box(M['coachd'], -1.50, 1.50, .9, L_ - .9, 3.02, 3.10)
        B.box(M['coachd'], -1.52, 1.52, .0, L_, 1.02, 1.18)
        for s in (-1, 1):
            for k in range(9):
                y = 2.0 + k * (L_ - 4.0) / 8
                B.box(M['coachd'], s * 1.46 - .04, s * 1.46 + .04, y - .42, y + .42, 1.86, 3.0)
                B.box(M['shut'], s * 1.49 - .04, s * 1.49 + .04, y - .34, y + .34, 1.94, 2.93)
                for q in range(7):
                    B.box(M['shut'], s * 1.52 - .03, s * 1.52 + .03, y - .30, y + .30, 2.0 + q * .13, 2.05 + q * .13)
        pr = [(-1.75, 3.42), (-1.5, 3.62), (-.8, 3.86), (0, 3.94), (.8, 3.86), (1.5, 3.62), (1.75, 3.42)]
        bm = B.b(M['tin'])
        for a, b in zip(pr, pr[1:]):
            bm.faces.new([bm.verts.new(B.T @ Vector(p)) for p in ((a[0], -.1, a[1]), (a[0], L_ + .1, a[1]), (b[0], L_ + .1, b[1]), (b[0], -.1, b[1]))])
        for y in (-.1, L_ + .1):
            B.face(M['coachd'], [(x, y, z) for x, z in pr])
        B.box(M['coach'], -.8, .8, 1.5, L_ - 1.5, 3.8, 4.22)
        B.box(M['tin'], -.95, .95, 1.3, L_ - 1.3, 4.22, 4.30)
        for (ya, yb) in ((.9, .86), (L_ - .9, L_ - .86)):        # the end doors, the padlocked chain, rails and steps
            B.box(M['coachd'], -.42, .42, min(ya, yb) - .02, max(ya, yb) + .02, 1.2, 3.1)
        for k in range(9):
            t = k / 8
            B.ball(M['steel'], (-.45 + .9 * t, .83, 2.12 - .13 * math.sin(math.pi * t)), .045, (1, .6, .7), sub=1)
        B.box(M['brass'], -.07, .07, .74, .82, 1.82, 1.98)
        for s in (-1, 1):
            for y in (.08, .8, L_ - .8, L_ - .08):
                B.cyl(M['iron'], (s * 1.4, y, 1.15), (s * 1.4, y, 2.15 if .3 < y < L_ - .3 else 3.5), .025, n=5)
            B.cyl(M['iron'], (s * 1.4, .08, 2.12), (s * 1.4, .8, 2.12), .02, n=5)
            for q in range(3):
                B.box(M['tie'], s * 1.5 - .22, s * 1.5 + .22, .12, .72, .32 + q * .27, .37 + q * .27)
            for y in (2.2, 3.9, L_ - 3.9, L_ - 2.2):
                B.cyl(M['iron'], (s * .70, y, .72), (s * .82, y, .72), .42, n=14)
            B.box(M['iron'], s * .9 - .06, s * .9 + .06, 1.7, 4.4, .62, .88)
            B.box(M['iron'], s * .9 - .06, s * .9 + .06, L_ - 4.4, L_ - 1.7, .62, .88)
        B.done()
        yc += L_ + .7
    return y_front


def rifle(B, a, b):
    """a rifle from its butt a to its muzzle b"""
    a, b = Vector(a), Vector(b)
    d = (b - a)
    B.cyl(M['gun'], a, a + d * .26, .045, .028, n=6)
    B.cyl(M['gun'], a + d * .26, a + d * .80, .026, .020, n=6)
    B.cyl(M['steel'], a + d * .5, b, .012, n=6)


def tripod(c, seed, roll=True):
    rp = random.Random(seed)
    B = Builder(f'tri{seed}')
    top = Vector(c) + Vector((0, 0, 1.12))
    a0 = rp.uniform(0, 2)
    for k in range(3):
        a = a0 + k * 2.094
        o = Vector((math.cos(a), math.sin(a), 0))
        rifle(B, Vector(c) + o * .42, top - o * .06 + Vector((0, 0, .10)))
    B.cyl(M['rope'], top - Vector((0, 0, .07)), top - Vector((0, 0, .02)), .05, n=8)
    if roll:
        B.cyl(M['blanket'], Vector(c) + Vector((.30, -.42, .14)), Vector(c) + Vector((.95, -.20, .14)), .14, n=10)
        for t in (.25, .75):
            p = Vector(c) + Vector((.30 + .65 * t, -.42 + .22 * t, .14))
            B.cyl(M['rope'], p - Vector((.03, .01, 0)), p + Vector((.03, .01, 0)), .147, n=10)
        B.ball(M['sack'], Vector(c) + Vector((-.40, -.30, .12)), .19, (1.2, .9, .62), sub=2, jit=.08, seed=seed)
        B.cyl(M['steel'], Vector(c) + Vector((-.15, -.52, .0)), Vector(c) + Vector((-.15, -.52, .17)), .07, n=10)
    B.done()


def warship():
    VK = {'__name__': 'vehicles_kit'}
    exec(compile(open(os.path.join(HERE, 'vehicles_kit.py'), encoding='utf-8').read(), 'vehicles_kit.py', 'exec'), VK)
    c = Vector((7, -4, 0)) - SHIP
    yaw = math.atan2(c.y, c.x) + math.pi / 2
    s = VK['nashville']('nash', loc=tuple(SHIP), yaw=yaw + .10, scheme='white', flags=False, smoke=.25, wear=.35)
    s.scale = (1.25,) * 3                                         # (a cheat: 1.25x, so she reads at 400 m)
    fr = list(range(0, N, 4))
    bake(s, 'rotation_euler', 0, fr, [.008 * math.sin(f / 24) for f in fr], 'LINEAR')
    u = Vector((math.cos(yaw + .10), math.sin(yaw + .10), 0))
    v = Vector((-u.y, u.x, 0))
    if v.dot(c) < 0:
        v = -v
    q = soft('riding', '#ffc070', 1.0, 3.2, noise=0, add=True)
    for k, (a, z) in enumerate(((-30, 4.6), (-14, 5.4), (4, 5.0), (17, 8.2), (33, 5.0), (25, 20.5))):
        o = quad(f'ride{k}', q, 1.7)
        p = SHIP + u * a + v * 8.5 + Vector((0, 0, z))
        face_bake(o, lambda f, p=p: p, lambda f, k=k: 1 + .08 * math.sin(f / 7 + k), step=4)
    # her own deck lights wash the white side: she stays a pale shape
    for a in (-24, 0, 24):
        lamp_point(f'deck{a}', SHIP + u * a + v * 26 + Vector((0, 0, 15)), 9000, (1.0, .84, .62), 2.0)
    area('shipfill', tuple(SHIP + v * 90 + Vector((0, 0, 50))), tuple(SHIP), 60, 52000, (.55, .66, 1.0))
    VK['face_camera'](cam)
    for k, (a, hx) in enumerate(((-30, '#ffb45e'), (4, '#ffb45e'), (33, '#ffb45e'))):
        reflect_lane(hx, SHIP + u * a + v * 9, 1.0, 16, 30 + k, 4, 150, 1.0)
    return s, u, v


def night_sky():
    tones = [('#33376a', '#2d3160', '#272a55'), ('#363b70', '#2f3364', '#292c58')]
    for i, (az, el, w, h, sd) in enumerate(((286, 3.0, 62, 8, 3), (322, 7.5, 70, 8, 8), (352, 3.5, 66, 11, 5), (24, 6.5, 60, 13, 9), (58, 5, 60, 12, 19))):
        cloud_bank(f'nc{i}', az, el, w, h, sd, tones[i % 2], dist=5200.0, n=12)


def cigarette(p, seed):
    q = quad(f'cig{seed}', soft(f'cig{seed}', '#ff7a2a', 1.0, 3.0, noise=0, add=True), .055)
    rp = random.Random(seed)
    per, ph = rp.uniform(60, 80), rp.uniform(0, 60)
    face_bake(q, lambda f: p, None, lambda f: .30 + .70 * max(0, math.sin(2 * math.pi * (f + ph) / per)) ** 3)


# ------------------------------------------------------------------ the men
LASTV = []


def variant(foot):
    best = min(GO, key=lambda g: sum(1 / (.5 + (p - foot).length) for p, v in LASTV if v == g) + R.random() * .05)
    LASTV.append((foot, best))
    return best


FLINCH = []


def soldier(nm, foot, face, react='auto', group=None, seed=0, v=None, lean0=0.0, rise=None, h=None, side=0, wait=None, off=None):
    """a conscript standing at `face` (compass). When the beam reaches him, after his own delay:
    'flinch'  head turned away, forearm across the eyes, the body tipped away from the light (cells fa1 / fb1, set23_flinch.py);
    'turn'    he turns his back to it; 'back' he steps back half a pace and turns; None he stays as he is.
    'auto' deals these out: never two flinches within 4 m. group 'pa' = seated; rise = the frame a seated man gets up"""
    foot = Vector(foot)
    v = v or variant(foot)
    if react == 'auto':
        near = any((p - foot).length < 4.0 for p in FLINCH)
        react = 'flinch' if not near and R.random() < .35 else R.choice(('turn', 'back', 'turn', None))
    if react == 'flinch' and bearing(face, foot, cam_at(N // 2)) > 92:
        react = 'turn'                                           # (from behind a raised arm still looks like a salute: turn him instead)
    if react == 'flinch':
        FLINCH.append(foot)
    P = Person(nm, h or R.uniform(1.62, 1.73), seed=R.randint(1, 99999), breath=(.006, R.uniform(2.8, 4.0)))
    w = lit_window(foot + Vector((0, 0, 1.4)))
    d_in, d_out = wait if wait is not None else R.randint(1, 13), R.randint(6, 22)
    sw, ph = R.uniform(.003, .009), R.uniform(0, 6)
    tl = (LAMP - foot).to_2d().normalized()
    tilt = R.uniform(.07, .11)
    sgn = side or R.choice((-1, 1))
    away = (math.degrees(math.atan2(tl.x, tl.y)) + 180 + (off or R.uniform(25, 50)) * sgn) % 360
    for f in range(N):
        g = twos(f)
        c_at = cam_at(g)
        hot = w is not None and w[0] + d_in <= g <= w[1] + d_out
        k = smooth((g - w[0] - d_in) / 7) if hot else 0.0
        tc = (Vector(c_at) - foot).to_2d().normalized()
        rt = Vector((-tc.y, tc.x))
        lx = tl.dot(rt)                                          # which side of the picture the light is on
        ls = (1 if lx > 0 else -1) if abs(lx) > .15 else sgn
        lean, p = lean0 + sw * math.sin(g / 19 + ph), foot
        if group == 'pa' and not (rise and g >= rise):
            c, fl, _ = pick(v, face, foot, c_at, 'pa')
            lean -= .07 * k * ls
        elif hot and react == 'flinch':
            c, fl = ('fa1' if bearing(face, foot, c_at) < 92 else 'fb1'), ls < 0
            lean -= tilt * k * ls
        elif hot and react in ('turn', 'back'):
            c, fl, _ = pick(v, away, foot, c_at)
            lean -= .035 * k * ls
        else:
            c, fl, _ = pick(v, face, foot, c_at)
        if react == 'back' and w is not None:
            p = foot - Vector((tl.x, tl.y, 0)) * .42 * smooth((g - w[0] - d_in) / 10)
        P.set(f, v, c, fl, p, lean)
    P.foot = foot
    LOG.append(f'{nm} beam {w} in +{d_in} out +{d_out} {react}')
    return P


def sentry(nm, x0, x1, y, f0, speed=.9, v=GO[1]):
    """a tired pace straight across the street: ea1 ea2 ea3 ea5 (two contacts, two passings), one drawing per 0.33 m"""
    P = Person(nm, 1.68, seed=3, breath=(0, 3))
    cyc = ('ea1', 'ea2', 'ea3', 'ea5')
    s = 1 if x1 > x0 else -1
    for f in range(N):
        d = speed * max(0, f - f0) / FPS
        x = x0 + s * d
        foot = Vector((x, y, .03))
        tc = (cam_at(f) - foot).to_2d().normalized()
        going_right = (s * -tc.y) > 0
        P.set(f, v, cyc[int(d / .33) % 4], not going_right, foot)
    LOG.append(f'{nm}: {speed} m/s, 0.33 m per drawing, {speed / .33:.1f} drawings/s')
    return P


def railman(foot, face):
    P = Person('railman', 1.75, seed=9, breath=(.005, 3.6))
    for f in range(N):
        c, fl, _ = pick('ep4_goldroll_k', face, foot, cam_at(twos(f)))
        P.set(f, 'ep4_goldroll_k', c, fl, Vector(foot))
    return P


def lightning(f0):
    """heat lightning behind the far cloud: one silent double flicker"""
    q = quad('heatl', soft('heatl', '#9fb0ff', .8, .9, noise=1.2, add=True), 1.0, .42)
    a, e, d = math.radians(318), math.radians(6), 5000
    p = cam_at(0) + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * d
    keys = {f0: .0, f0 + 1: .8, f0 + 3: .2, f0 + 4: 1.0, f0 + 10: 0}

    def al(f):
        ks = sorted(keys)
        if f <= ks[0] or f >= ks[-1]:
            return 0.0
        for a_, b_ in zip(ks, ks[1:]):
            if a_ <= f <= b_:
                return keys[a_] + (keys[b_] - keys[a_]) * (f - a_) / (b_ - a_)
    face_bake(q, lambda f: p, lambda f: 2600, al, step=1)


def dog(y, x0, speed, f0):
    """a street dog trotting across the far end of the street (a small low-poly silhouette)"""
    e = link(bpy.data.objects.new('dog', None))
    B = Builder('dog')
    m = M['tie']
    B.ball(m, (0, 0, .42), .2, (2.0, .75, .8), sub=2)
    B.ball(m, (.45, 0, .60), .13, (1.2, .8, .9), sub=2)
    B.cyl(m, (.5, 0, .58), (.72, 0, .54), .06, .035, n=6)
    B.cyl(m, (-.38, 0, .48), (-.68, 0, .72), .03, .012, n=5)
    for s in (-1, 1):
        B.cyl(m, (.42, s * .07, .70), (.40, s * .09, .84), .045, .01, n=4)
    for o in B.done():
        o.parent = e
    fr = list(range(N))
    for k, (lx, ph) in enumerate(((.28, 0), (.24, math.pi), (-.26, math.pi), (-.30, 0))):
        L_ = Builder(f'leg{k}')
        L_.cyl(m, (0, 0, 0), (0, 0, -.38), .035, .022, n=5)
        o = L_.done()[0]
        o.parent = e
        o.location = (lx, .07 * (1 if k % 2 else -1), .40)
        bake(o, 'rotation_euler', 1, fr, [.55 * math.sin(f / FPS * 17 + ph) for f in fr], 'LINEAR')
    s = 1 if speed > 0 else -1
    e.scale = (s, 1, 1)
    bake_vec(e, 'location', fr, [(x0 + speed * max(0, f - f0) / FPS, y, .02 * abs(math.sin(f / FPS * 17))) for f in fr], interp='LINEAR')


# ------------------------------------------------------------------ the shots
def common():
    ground()
    water_bay()
    street()
    wharf()
    night_sky()
    # a low blue sky fill from the bay side, so the night keeps its shapes
    area('skyfill', (-40, 10, 40), (4, 12, 0), 60, 4200, (.36, .46, 1.0))


def shot_s03_01():
    c0 = Vector((8.1, -12.4, 1.0))

    def camf(f):
        u = ease_io(f / (N - 1))
        p = c0 + Vector((-.35, 1.2, 0)) * u + Vector((0, 0, .30 * u)) + drift(f, .006)
        a = math.radians(332.5)
        return p, p + Vector((math.sin(a), math.cos(a), math.tan(math.radians(4.2)))) * 20, 22.5, 11.0, 2.8
    bake_camera(camf)
    common()
    train()
    warship()
    # out over the bay; in from the wharf (right) along the train, over the street and the near men, away down the street (left)
    build_beam(lambda f: smk([(0, (-120, 120, 0)), (30, (-70, 78, 0)), (66, (-9, 24, 1.2)), (92, (3.2, -3.5, 1.1)), (110, (3.6, -5.5, 1.0)), (138, (-3, 13, 2.2)), (164, (-3, 40, 2.2)), (N, (-3, 52, 2.2))], f), power=2.5e7, cone=.33)
    eye_glow(1.0, .5)
    reflect_lane('#cfe2ff', LAMP, 1.6, 34, 40, 3, 250, .9)
    tripod((8.7, -7.3, .03), 1)
    lantern((6.12, -8.06, .47), 120, 1)
    lantern((-.3, 1.4, .10), 60, 2)
    lantern((1.7, 11.0, .05), 60, 3)
    lantern((-10.6, 8.2, .05), 70, 4)
    tripod((-.2, -2.5, .05), 2)
    tripod((2.6, 8.5, .05), 3)
    # the near group
    soldier('n1', (4.55, -7.5, .03), 318, v=GO[0], h=1.70, react='turn', wait=3)
    soldier('n2', (3.55, -6.9, .03), 296, v=GO[2], h=1.66, react='flinch', wait=8)
    crate_seat((5.95, -8.3), 1)
    soldier('n3', (5.95, -8.45, .03), 250, group='pa', v=GO[2], h=1.68, react=None)
    soldier('n4', (2.2, -8.2, .05), 340, react='back', wait=5, v=GO[3], h=1.72)
    # along the track and the seawall, in loose knots
    knots = [(-.3, -5.2, 2), (.6, 1.2, 3), (-5.8, 3.4, 3), (2.6, 5.2, 3), (-10.8, -1.0, 3), (-10.6, 9.0, 3), (1.6, 12.0, 3), (4.4, 18.0, 3), (-.2, 24.0, 3), (3.4, 30.0, 3), (1.0, 38.0, 2)]
    for i, (x, y, n) in enumerate(knots):
        for k in range(n):
            a = k * 2.1 + i
            soldier(f'k{i}{k}', (x + .75 * math.cos(a) + R.uniform(-.15, .15), y + .75 * math.sin(a) + R.uniform(-.2, .2), .04), R.choice((300, 285, 320, 200, 150, 95, 350)))
    crate_seat((-.9, 7.4), 2)
    soldier('s2', (-.9, 7.2, .05), 200, group='pa', react=None)
    sentry('se1', -1.2, 9, 15.6, -40)
    sentry('se2', 8.6, -2, 9.3, -10, v=GO[2])
    railman((12.4, -2.4, .26), 285)
    cigarette(Vector((-10.6, 8.4, 1.45)), 1)
    cigarette(Vector((.7, 1.9, 1.40)), 2)
    dog(44.0, 12.0, -2.3, 10)
    lightning(34)
    rain((3.0, -6.0, 0), (17, 17, 7), 1900, 1)
    rain((0, 12, 0), (22, 18, 8), 1600, 2)
    finish('night', ('fgdark',), fg0=.22, fg1=.36)


def lantern(p, w=34, seed=0):
    """an oil lantern set down among the men: the warm accent before the beam comes"""
    p = Vector(p)
    B = Builder(f'lan{seed}')
    B.cyl(M['iron'], p, p + Vector((0, 0, .07)), .085, .07, n=10)
    B.cyl(M['lampg'], p + Vector((0, 0, .07)), p + Vector((0, 0, .21)), .055, .048, n=10)
    B.cyl(M['iron'], p + Vector((0, 0, .21)), p + Vector((0, 0, .29)), .075, .02, n=10)
    for k in range(3):
        a = k * 2.094
        o = Vector((math.cos(a), math.sin(a), 0)) * .075
        B.cyl(M['iron'], p + o, p + o + Vector((0, 0, .24)), .006, n=4)
    B.done()
    L_ = lamp_point(f'lanl{seed}', p + Vector((0, 0, .34)), w, (1.0, .60, .26), .06)
    fr = list(range(0, N, 3))
    bake(L_.data, 'energy', 0, fr, [w * (1 + .07 * math.sin(f * .9 + seed) + .05 * math.sin(f * 2.3)) for f in fr], 'LINEAR')


def crate_seat(xy, seed):
    B = Builder(f'seat{seed}')
    B.box(M['crate'], xy[0] - .34, xy[0] + .34, xy[1] - .02, xy[1] + .42, .02, .46)
    B.box(M['tie'], xy[0] - .36, xy[0] + .36, xy[1] - .04, xy[1] + .44, .43, .47)
    B.done()


def shot_s03_02():
    c0 = Vector((-9.9, .9, 1.35))

    def camf(f):
        u = ease_io(f / (N - 1))
        p = c0 + Vector((.55, -.28, 0)) * u + Vector((.14, .18, .02)) * u + drift(f, .006)
        return p, Vector((-3.35, 12.3, 2.30)), 41, 11.6, 2.8
    bake_camera(camf)
    common()
    train()
    # the beam slides along the coaches from the left and stops on the engine's front
    build_beam(lambda f: smk([(0, (-6, 66, 2)), (18, (-4, 46, 2)), (62, (-3.4, 12.4, 2.1)), (N, (-3.4, 12.2, 2.1))], f), power=2.3e7, cone=.13)
    B = Builder('sw')                                              # a switch stand at the left edge
    sx, sy = -9.45, 4.35
    B.cyl(M['iron'], (sx, sy, 0), (sx, sy, 1.75), .035, n=7)
    B.cyl(M['cabred'], (sx - .02, sy - .03, 1.86), (sx + .0, sy + .0, 1.86), .22, n=18)
    B.cyl(M['cloth1'], (sx - .02, sy - .045, 1.86), (sx - .01, sy - .035, 1.86), .10, n=14)
    B.cyl(M['iron'], (sx, sy, .85), (sx + .45, sy + .1, 1.15), .025, n=6)
    B.box(M['tie'], sx - .5, sx + .5, sy - .15, sy + .15, -.02, .16)
    # a stack of ties beside the pilot: the seat
    for k in range(3):
        for q in range(2):
            B.box(M['tie'], -6.25 + q * .28, -6.0 + q * .28, 9.1, 11.3, .06 + k * .155, .20 + k * .155)
    B.done()
    tripod((-5.0, 7.2, .05), 4)
    lantern((-5.8, 10.6, .55), 120, 1)
    lantern((-5.4, 25.4, .05), 120, 2)
    lantern((3.0, 14.6, .05), 120, 3)
    man = soldier('sit', (-5.97, 8.86, .05), 222, group='pa', v=GO[0], rise=100, h=1.69, react=None)
    soldier('lean', (-4.75, 12.5, .05), 250, v=GO[2], lean0=-.07, h=1.68, react='turn', wait=4)
    soldier('stand', (-2.1, 8.4, .05), 232, v=GO[3], h=1.72, react='back', wait=7)
    soldier('st2', (-.6, 7.0, .05), 262, v=GO[2], h=1.66, react='flinch', wait=3)
    for i, (x, y, fc) in enumerate(((-5.5, 24.6, 240), (-5.9, 26.4, 200), (-5.2, 28.2, 280), (-5.8, 40, 240), (-5.5, 41.5, 260), (2.6, 14.0, 250), (3.6, 15.2, 230))):
        soldier(f'b{i}', (x, y, .05), fc)
    cigarette(Vector((3.6, 15.1, 1.45)), 3)
    # the dead lens answers the beam: a flare card on the headlamp, only while it is lit
    lens = Vector((-3.0, 11.35, 3.62))
    w = [1.0 if lit(lens, f) else 0.0 for f in range(N)]
    sm = [sum(w[max(0, f - 5):f + 1]) / 6 for f in range(N)]
    q = quad('lensfl', soft('lensfl', '#e8f2ff', 1.0, 2.2, noise=0, add=True), 1.0)
    face_bake(q, lambda f: lens + Vector((-.07, 0, .08)) + (cam_at(f) - lens).normalized() * .22, lambda f: .14 + .16 * sm[min(f, N - 1)], lambda f: sm[min(f, N - 1)] * .55, step=1)
    q = quad('lensst', soft('lensst', '#d8e8ff', .9, 1.3, noise=0, add=True), 1.0, .05)
    face_bake(q, lambda f: lens + Vector((-.07, 0, .08)) + (cam_at(f) - lens).normalized() * .24, lambda f: .2 + .8 * sm[min(f, N - 1)], lambda f: sm[min(f, N - 1)] * .5, step=1)
    rain((-5.0, 8.5, 0), (13, 15, 7), 2600, 3, wind=(.6, .2))
    finish('night')


def shot_s03_03():
    c0 = Vector((5.0, 2.0, 1.52))

    def camf(f):
        u = ease_io(f / (N - 1))
        a = math.radians(304.0)
        p = c0 + Vector((math.sin(a), math.cos(a), 0)) * .45 * u + drift(f, .004)
        return p, p + Vector((math.sin(a), math.cos(a), math.tan(math.radians(1.55)))) * 20, 82, 16.0, 11.0
    bake_camera(camf)
    common()
    train()
    warship()
    cam_n = cam_at(N - 1)
    LINE = 56                                                       # the beam is down the lens from here
    build_beam(lambda f: smk([(0, (-3, 30, 2)), (14, (-3, 25, 2)), (LINE, tuple(cam_at(LINE) + Vector((0, 0, .1)))), (N, tuple(cam_n + Vector((0, 0, .1))))], f), cone=.40)
    eye_glow(1.1, 1.0)
    reflect_lane('#d6e6ff', LAMP, 1.8, 40, 40, 3, 300, 1.0)
    a = math.radians(304.0)
    d, r_ = Vector((math.sin(a), math.cos(a), 0)), Vector((math.cos(a), -math.sin(a), 0))
    row = [(-1.02, 7.0, GO[0], 'back', 1.70, 300, 9, -1), (.10, 7.6, GO[3], 'back', 1.66, 318, 3, -1), (1.12, 7.2, GO[2], 'turn', 1.72, 290, 14, 1)]
    for i, (x, dist, v, rc, hh, fc, wt, sd) in enumerate(row):
        ft = c0 + d * dist + r_ * x
        soldier(f'back{i}', (ft.x, ft.y, .08), fc, v=v, react=rc, h=hh, wait=wt, side=sd, off=(34, 88, 48)[i])
    for i, (x, dist) in enumerate(((-2.6, 14.6), (2.9, 15.2), (3.7, 14.8))):
        ft = c0 + d * dist + r_ * x
        soldier(f'far{i}', (ft.x, ft.y, .06), 300 + 12 * i, react=('turn', None, 'back')[i])
    rain(tuple(c0 + d * 9 - Vector((0, 0, 1.5))), (9, 9, 5), 2200, 4, k=.55)
    # the white-out: the exposure opens as the beam finds the lens, full white by the last body frames (and through the handle)
    e1 = N - H
    for f in range(N):
        sc.view_settings.exposure = .7 * smooth((f - LINE + 12) / 14) + 11.0 * smooth((f - (e1 - 15)) / 14) ** 1.6
        sc.keyframe_insert('view_settings.exposure', frame=f)
    bpy.data.materials['bay'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .42      # (no hot mirror of the lamp under it)
    ee.bloom_clamp = 2.5
    # the beam's pool on the water stood behind the middle man's elbow as a white patch: a darker bay takes less of it
    bpy.data.materials['bay'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = srgb('#070b18') + (1,)
    bpy.data.lights['searchlight'].specular_factor = 0      # (the patch itself was the lamp's specular on the bay)
    finish('night')


globals()['shot_' + CAMN]()
