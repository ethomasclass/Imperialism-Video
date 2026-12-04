# Ep 3 ch 12: shared pieces for allentown.py (exec'd into its namespace, so sc, mat, lin, FPS, NK are the scene's):
# the mesh builder, the State House bell (bell_1777), the rope (straight, keyed per frame, three-strand look), the flat
# cards with a lantern ramp, the 3D draught horse (horse77) with harness and idle, the Conestoga wagon, smoke/puff cards.
import bpy, bmesh, math, random, zlib
from mathutils import Vector, Matrix, Euler


def smooth(s):
    s = max(0.0, min(1.0, s))
    return s * s * (3 - 2 * s)


class MB:
    """one mesh from many coloured boxes / cylinders / polygons (one material per colour)"""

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

    def quad(s, a, b, c, d, col):
        s.poly([a, b, c, d], [(0, 1, 2, 3)], col)

    def tri(s, a, b, c, col):
        s.poly([a, b, c], [(0, 1, 2)], col)

    def box(s, x0, y0, z0, x1, y1, z1, col):
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        z0, z1 = min(z0, z1), max(z0, z1)
        vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        s.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)

    def obox(s, c, half, rot, col):
        """oriented box: centre, half extents, rotation (Euler degrees tuple, or a 3x3 Matrix)"""
        R_ = rot if isinstance(rot, Matrix) else Euler([math.radians(a) for a in rot]).to_matrix()
        vs = [Vector(c) + R_ @ Vector((x * half[0], y * half[1], z * half[2])) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
        s.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)

    def beam(s, p0, p1, w, h, col, up=(0, 0, 1)):
        """a squared timber from p0 to p1, w wide, h deep"""
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        L = d.length
        if L < 1e-6:
            return
        x = d / L
        z = Vector(up) - x * x.dot(Vector(up))
        if z.length < 1e-4:
            z = Vector((1, 0, 0)) - x * x.dot(Vector((1, 0, 0)))
        z.normalize()
        y = z.cross(x)
        R_ = Matrix((x, y, z)).transposed()
        s.obox((p0 + p1) / 2, (L / 2, w / 2, h / 2), R_, col)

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

    def ico(s, c, r, col, sq=(1, 1, 1), sub=1, seed=0, jit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        r_ = random.Random(seed)
        vs = [Vector((c[0] + v.co.x * sq[0] * (1 + r_.uniform(-jit, jit)), c[1] + v.co.y * sq[1] * (1 + r_.uniform(-jit, jit)),
                      c[2] + v.co.z * sq[2] * (1 + r_.uniform(-jit, jit)))) for v in bm.verts]
        fs = [tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        s.poly(vs, fs, col)

    def lathe(s, c, prof, col, n=12, M=None, cap_top=False, cap_bot=False):
        """revolve prof [(r, z)] about the local z axis at c; M an optional 3x3 rotation"""
        c = Vector(c)
        R_ = M or Matrix.Identity(3)
        vs = []
        for r, z in prof:
            for k in range(n):
                a = 2 * math.pi * k / n
                vs.append(c + R_ @ Vector((r * math.cos(a), r * math.sin(a), z)))
        fs = []
        for i in range(len(prof) - 1):
            for k in range(n):
                fs.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
        if cap_bot:
            fs.append(tuple(range(n))[::-1])
        if cap_top:
            fs.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
        s.poly(vs, fs, col)

    def torus(s, c, R, r, col, n=16, m=5, M=None):
        c = Vector(c)
        R_ = M or Matrix.Identity(3)
        vs = []
        for i in range(n):
            a = 2 * math.pi * i / n
            for j in range(m):
                b = 2 * math.pi * j / m
                vs.append(c + R_ @ Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        fs = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]
        s.poly(vs, fs, col)

    def build(s, name, parent=None):
        if not s.f:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        me.validate()
        for c in s.cols:
            me.materials.append(mat(c) if isinstance(c, str) else c)
        for p, mi in zip(me.polygons, s.m):
            p.material_index = mi
            p.use_smooth = False
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        if parent is not None:
            ob.parent = parent
        return ob


def new_empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    sc.collection.objects.link(e)
    e.location = loc
    if parent is not None:
        e.parent = parent
    return e


def emit_mat(name, hexcol, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = lin(hexcol)
    em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m


def soft_mat(name, hexcol, alpha=0.5, emit=0.0, edge=0.5, noise=0.0, shadow='NONE'):
    """a soft round card (radial falloff) for puffs, smoke, haze, ground mist; alpha x Object colour alpha (keyable)"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.remove(N['Principled BSDF'])
    tc = N.new('ShaderNodeTexCoord')
    gr = N.new('ShaderNodeTexGradient')
    gr.gradient_type = 'SPHERICAL'
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (0.0, 0.0, 0.0)
    L.new(tc.outputs['Generated'], mp.inputs['Vector'])
    sub = N.new('ShaderNodeVectorMath')
    sub.operation = 'SUBTRACT'
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    L.new(tc.outputs['UV'], sub.inputs[0])                       # (the planes' UVs: Generated is degenerate on a flat card)
    sc2 = N.new('ShaderNodeVectorMath')
    sc2.operation = 'SCALE'
    sc2.inputs['Scale'].default_value = 2.0
    L.new(sub.outputs[0], sc2.inputs[0])
    L.new(sc2.outputs[0], gr.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].position = edge
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(gr.outputs['Fac'], ramp.inputs['Fac'])
    a_ = ramp.outputs['Color']
    if noise:
        nz = N.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 4.0
        nz.inputs['Detail'].default_value = 3.0
        L.new(tc.outputs['Object'], nz.inputs['Vector'])
        mr = N.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.3, 0.7
        mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = 1.0 - noise, 1.0
        L.new(nz.outputs['Fac'], mr.inputs['Value'])
        mu0 = N.new('ShaderNodeMath')
        mu0.operation = 'MULTIPLY'
        L.new(a_, mu0.inputs[0])
        L.new(mr.outputs['Result'], mu0.inputs[1])
        a_ = mu0.outputs[0]
    oi = N.new('ShaderNodeObjectInfo')
    mu = N.new('ShaderNodeMath')
    mu.operation = 'MULTIPLY'
    L.new(a_, mu.inputs[0])
    L.new(oi.outputs['Alpha'], mu.inputs[1])
    mu2 = N.new('ShaderNodeMath')
    mu2.operation = 'MULTIPLY'
    mu2.inputs[1].default_value = alpha
    L.new(mu.outputs[0], mu2.inputs[0])
    body = N.new('ShaderNodeEmission')
    body.inputs['Color'].default_value = lin(hexcol)
    body.inputs['Strength'].default_value = emit if emit > 0 else 1.0
    tr = N.new('ShaderNodeBsdfTransparent')
    mix = N.new('ShaderNodeMixShader')
    L.new(mu2.outputs[0], mix.inputs['Fac'])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(body.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N['Material Output'].inputs['Surface'])
    m.blend_method = 'BLEND'
    m.shadow_method = shadow
    m.show_transparent_back = True
    m.use_backface_culling = False
    return m


def plane(name, w, h, m, origin='center', parent=None):
    z0 = 0.0 if origin == 'bottom' else -h / 2
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, z0 + h), (-w / 2, 0, z0 + h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='uv')
    for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = co
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def bake(idb, path, idx, vals, interp='LINEAR'):
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(idb.name + '_act')
    fc = ad.action.fcurves.find(path, index=idx) or ad.action.fcurves.new(path, index=idx)
    kp = fc.keyframe_points
    n0 = len(kp)
    kp.add(len(vals))
    co = [0.0] * (2 * (n0 + len(vals)))
    kp.foreach_get('co', co) if n0 else None
    co = co[:2 * n0]
    for f, v in enumerate(vals):
        co += [float(f), float(v)]
    kp.foreach_set('co', co)
    kp.foreach_set('interpolation', [{'LINEAR': 1, 'CONSTANT': 0}[interp]] * len(kp))
    fc.update()


def bake_obj(ob, frames_vals, what='location'):
    """frames_vals: list over frames of 3-tuples"""
    for c in range(3):
        bake(ob, what, c, [v[c] for v in frames_vals])


# ------------------------------------------------------------------------------------------------ the bell (2c)
BRONZE, BRONZE_LT, BRONZE_DK, BRONZE_MK = '#5e4528', '#9a7a46', '#3a2c1c', '#2a2016'   # (fix r3: warmer, lighter bronze)
# outer profile (r, z) from the lip up: flared lip, thick sound bow, concave waist, rounded shoulder, flat crown
BELL_OUT = [(0.595, 0.0), (0.592, 0.035), (0.575, 0.075), (0.535, 0.13), (0.49, 0.2), (0.452, 0.29), (0.42, 0.39), (0.395, 0.5),
            (0.375, 0.6), (0.36, 0.68), (0.345, 0.75), (0.33, 0.8), (0.305, 0.855), (0.26, 0.892), (0.17, 0.908), (0.0, 0.91)]
BELL_IN = [(0.0, 0.84), (0.2, 0.83), (0.27, 0.8), (0.305, 0.72), (0.335, 0.6), (0.36, 0.48), (0.395, 0.36), (0.44, 0.25),
           (0.49, 0.15), (0.52, 0.07), (0.545, 0.02), (0.56, 0.0)]


def _bell_r(z):
    for (r0, z0), (r1, z1) in zip(BELL_OUT, BELL_OUT[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(1e-6, z1 - z0)
    return 0.0


def bell_1777(name, k=1.0, parent=None, sling=True, marks=True, n=24):
    """the State House bell: lip 1.19, lip to crown 0.91, canons 0.15 more; origin = lip centre (z up). k scales it
    (the small bells under the floor)."""
    mb = MB()
    # body: outer surface in three tone bands (worn lip, body), inner surface dark
    lip = [(r * k, z * k) for r, z in BELL_OUT[:3]]
    body = [(r * k, z * k) for r, z in BELL_OUT[2:]]
    mb.lathe((0, 0, 0), lip, BRONZE_LT, n=n)
    mb.lathe((0, 0, 0), body, BRONZE, n=n)
    mb.lathe((0, 0, 0), [(r * k, z * k) for r, z in BELL_IN], BRONZE_DK, n=n)
    mb.lathe((0, 0, 0), [(0.56 * k, 0.0), (0.595 * k, 0.0)], BRONZE_LT, n=n)      # the lip's flat underside
    # raised lines: two pairs near the lip, two near the shoulder
    for z in (0.105, 0.125, 0.155, 0.175, 0.62, 0.64, 0.745, 0.765):
        r = _bell_r(z) + 0.004
        mb.lathe((0, 0, 0), [(r * k, (z - 0.006) * k), ((r + 0.006) * k, z * k), (r * k, (z + 0.006) * k)], BRONZE_LT if z < 0.3 else BRONZE, n=n)
    if marks:                                                     # a faint band of unreadable marks between the shoulder lines
        rr_ = random.Random(1753)
        for i in range(70):
            a = 2 * math.pi * i / 70 + rr_.uniform(-0.02, 0.02)
            z = rr_.uniform(0.665, 0.72)
            r = _bell_r(z) + 0.003
            hgt = rr_.choice((0.012, 0.018, 0.022, 0.009))
            c = Vector((math.cos(a) * r, math.sin(a) * r, z)) * k
            mb.obox(c, (0.002 * k, rr_.uniform(0.003, 0.008) * k, hgt / 2 * k), (0, 0, math.degrees(a)), BRONZE_MK)
    # the crown: six loops round a centre loop (canons), 0.15 tall
    top = 0.905
    for i in range(6):
        a = 2 * math.pi * i / 6
        c = Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, top + 0.075)) * k
        M = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(math.pi / 2, 3, 'X')
        mb.torus(c, 0.05 * k, 0.017 * k, BRONZE, n=10, m=4, M=M)
    mb.torus(Vector((0, 0, top + 0.09)) * k, 0.06 * k, 0.02 * k, BRONZE, n=10, m=4, M=Matrix.Rotation(math.pi / 2, 3, 'X'))
    mb.lathe((0, 0, 0), [(0.15 * k, top * k), (0.13 * k, (top + 0.035) * k), (0.0, (top + 0.035) * k)], BRONZE, n=12)
    if sling:                                                     # the lashed clapper: one turn of cord seen in the mouth
        mb.cyl((-0.5, 0, 0.16), (0.5, 0, 0.12), 0.008, 0.008, '#8f7d58', n=4)
        mb.cyl((0, 0, 0.82), (0, 0, 0.18), 0.03, 0.03, '#2a2a22', n=6)
        mb.ico((0, 0, 0.15), 0.07, '#2a2a22', sub=1)
    ob = mb.build(name, parent)
    return ob


# ------------------------------------------------------------------------------------------------ the rope
_PROF = {}


def rope_profile(radius):
    if radius in _PROF:
        return _PROF[radius]
    cu = bpy.data.curves.new(f'rope_prof_{radius:.3f}', 'CURVE')
    cu.dimensions = '2D'
    sp = cu.splines.new('POLY')
    NP = 18
    sp.points.add(NP - 1)
    for i in range(NP):
        a = 2 * math.pi * i / NP
        r = radius * (0.74 + 0.26 * abs(math.cos(1.5 * a)) ** 0.6)
        sp.points[i].co = (r * math.cos(a), r * math.sin(a), 0, 1)
    sp.use_cyclic_u = True
    ob = bpy.data.objects.new(cu.name, cu)
    sc.collection.objects.link(ob)
    ob.hide_render = ob.hide_viewport = True
    _PROF[radius] = ob
    return ob


def rope(name, pts_fn, radius, col, nf, lay=0.21, frame=0):
    """a rope through the points pts_fn(f) (list of Vectors, the same count every frame; POLY spline, so the spans are
    dead straight), keyed on every frame; the strands' twist is fixed (it does not travel)"""
    P0 = pts_fn(0)
    n = len(P0)
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_mode = 'OBJECT'
    cu.bevel_object = rope_profile(round(radius, 4))
    cu.use_fill_caps = True
    cu.twist_mode = 'MINIMUM'
    sp = cu.splines.new('POLY')
    sp.points.add(n - 1)
    ob = bpy.data.objects.new(name, cu)
    sc.collection.objects.link(ob)
    cu.materials.append(mat(col))
    L = 0.0
    for i in range(n):
        if i:
            L += (P0[i] - P0[i - 1]).length
        sp.points[i].tilt = 2 * math.pi * L / lay
    recs = [pts_fn(f) for f in range(nf)] if nf > 1 else [P0]
    for i in range(n):
        sp.points[i].co = (*recs[min(frame, len(recs) - 1)][i], 1.0)
    if nf > 1:
        for i in range(n):
            for c in range(3):
                bake(cu, f'splines[0].points[{i}].co', c, [recs[f][i][c] for f in range(nf)])
    return ob


def coil(name, c, col, radius=0.022, R=0.22, turns=4, seed=0):
    """a loose coil of rope on the floor (the drawn tail lands on it)"""
    r_ = random.Random(seed)
    pts = []
    N_ = turns * 14
    for i in range(N_ + 1):
        a = 2 * math.pi * i / 14
        rr_ = R * (0.75 + 0.25 * math.sin(i * 0.7 + seed)) + r_.uniform(-0.02, 0.02)
        pts.append(Vector(c) + Vector((math.cos(a) * rr_, math.sin(a) * rr_ * 0.85, radius + 0.03 * (i / N_) + r_.uniform(0, 0.01))))
    return rope(name, lambda f: pts, radius, col, 1)


# ------------------------------------------------------------------------------------------------ cards
CELL_MPP = 1.7 / 680                                              # m per px: the sets are normalised to 680 px = 1.7 m


def card(name, img_path, mpp=CELL_MPP, warm=(1.0, 0.85, 0.65), cool=(0.5, 0.56, 0.69), lantern='right', shadow='CLIP'):
    """a flat card (origin at the bottom centre, image in local x-z, local -y toward the lens) with the hook's card
    material, a horizontal warm/cool ramp across it (the lantern's side warm) and its own shadow mode"""
    img = bpy.data.images.load(img_path, check_existing=True)
    W, H = img.size
    w, h = W * mpp, H * mpp
    me = bpy.data.meshes.new('card_' + name)
    me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='uv')
    for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = co
    m = bpy.data.materials.new('card_' + name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage')
    t.name = 'sprite'
    t.image = img
    t.interpolation = 'Cubic'
    tc = N.new('ShaderNodeTexCoord')
    sx = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['UV'], sx.inputs[0])
    rp = N.new('ShaderNodeValToRGB')
    rp.name = 'ramp'
    e0, e1 = rp.color_ramp.elements
    lo, hi = (cool, warm) if lantern == 'right' else (warm, cool)
    e0.position, e1.position = 0.15, 0.85
    e0.color, e1.color = (*lo, 1), (*hi, 1)
    L.new(sx.outputs[0], rp.inputs['Fac'])
    mul = N.new('ShaderNodeMixRGB')
    mul.name = 'ramp_mul'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Fac'].default_value = 1.0
    L.new(t.outputs['Color'], mul.inputs['Color1'])
    L.new(rp.outputs['Color'], mul.inputs['Color2'])
    L.new(mul.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    b.inputs['Specular IOR Level'].default_value = 0.0
    em = N.new('ShaderNodeEmission')
    L.new(mul.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 0.45
    add = N.new('ShaderNodeAddShader')
    L.new(b.outputs['BSDF'], add.inputs[0])
    L.new(em.outputs['Emission'], add.inputs[1])
    tr = N.new('ShaderNodeBsdfTransparent')
    mix = N.new('ShaderNodeMixShader')
    L.new(t.outputs['Alpha'], mix.inputs['Fac'])
    L.new(tr.outputs['BSDF'], mix.inputs[1])
    L.new(add.outputs['Shader'], mix.inputs[2])
    L.new(mix.outputs['Shader'], N['Material Output'].inputs['Surface'])
    m.blend_method = 'HASHED'
    m.shadow_method = shadow
    m.alpha_threshold = 0.5
    m.use_backface_culling = False
    me.materials.append(m)
    ob = bpy.data.objects.new('card_' + name, me)
    sc.collection.objects.link(ob)
    ob['cw'], ob['ch'], ob['W'], ob['H'] = w, h, W, H
    return ob


def card_local(ob, px, py, mpp=CELL_MPP):
    """an image pixel (x right, y down) -> the card's local coordinates"""
    return Vector(((px - ob['W'] / 2) * mpp, 0.0, (ob['H'] - py) * mpp))


def face_rz(foot, cam):
    d = Vector(cam) - Vector(foot)
    return math.atan2(d.y, d.x) + math.pi / 2


# ------------------------------------------------------------------------------------------------ the horse (2d)
HARN, HARN_DK, BRASS, IRON, CHAIN = '#2b2019', '#1c1511', '#b08a3e', '#2e2e30', '#3a3a3c'
COATS = {'bay': ('#6a3f26', '#2a1c15', '#efe6d6'), 'chestnut': ('#8a4a2a', '#5a2e19', '#efe6d6'),
         'dkbrown': ('#3f2a1e', '#1e1612', '#e9e0cf'), 'bay2': ('#74462a', '#2a1c15', '#efe6d6')}


def _loft(mb, rings, col, n):
    """rings: list of (centre Vector, rx (side), rz (up)) along +x; closed ends"""
    vs = []
    for c, ry, rz in rings:
        for k in range(n):
            a = 2 * math.pi * k / n
            vs.append(Vector(c) + Vector((0, ry * math.cos(a), rz * math.sin(a))))
    fs = []
    for i in range(len(rings) - 1):
        for k in range(n):
            fs.append((i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n))
    fs.append(tuple(range(n)))
    fs.append(tuple(range((len(rings) - 1) * n, len(rings) * n))[::-1])
    mb.poly(vs, fs, col)


def horse77(name, coat='bay', blaze=False, socks=(), wheeler=False, loc=(0, 0, 0), yaw=0.0, seed=0):
    """a heavy farm horse facing local +x, 1.60 at the withers, 2.4 nose to tail; parts: body (barrel, breathes),
    neck -> head (bob, toss), ears (flick), tail strips (swish), legs in three segments (a hind leg can cock).
    Returns a dict of the moving objects."""
    col, dark, white = COATS[coat]
    root = new_empty(name, loc)
    root.rotation_euler = (0, 0, yaw)
    # the barrel (its own object: breathing scales it)
    mb = MB()
    rings = [((-0.78, 0, 1.22), 0.17, 0.2), ((-0.7, 0, 1.24), 0.3, 0.33), ((-0.5, 0, 1.25), 0.36, 0.38), ((-0.2, 0, 1.22), 0.38, 0.4),
             ((0.15, 0, 1.22), 0.38, 0.42), ((0.45, 0, 1.27), 0.35, 0.43), ((0.68, 0, 1.3), 0.3, 0.38), ((0.82, 0, 1.33), 0.2, 0.28)]
    _loft(mb, rings, col, 9)
    mb.ico((-0.55, 0, 1.38), 0.3, col, sq=(1.1, 1.15, 0.75), sub=1)          # the croup
    mb.ico((0.55, 0, 1.38), 0.27, col, sq=(1.0, 1.15, 0.85), sub=1)          # the shoulders / withers
    # harness on the body: back band + belly band, breeching on the wheelers
    mb.lathe((0.18, 0, 1.22), [(0.405, -0.05), (0.405, 0.05)], HARN, n=12, M=Matrix.Rotation(math.pi / 2, 3, 'Y') @ Matrix.Diagonal((1.05, 1.0, 1)).to_3x3())
    mb.box(0.08, -0.12, 1.62, 0.28, 0.12, 1.68, HARN)                          # the back pad (saddle)
    mb.box(0.15, -0.03, 1.68, 0.21, 0.03, 1.74, BRASS)                         # its terret
    if wheeler:
        for s_ in (-1, 1):                                                     # breeching: a strap round the quarters
            mb.cyl((-0.95, s_ * 0.33, 1.1), (-0.15, s_ * 0.39, 1.1), 0.025, 0.025, HARN, n=4)
            mb.cyl((-0.6, s_ * 0.36, 1.55), (-0.62, s_ * 0.36, 1.12), 0.02, 0.02, HARN, n=4)
            mb.cyl((-0.25, s_ * 0.39, 1.55), (-0.25, s_ * 0.39, 1.12), 0.02, 0.02, HARN, n=4)
        mb.cyl((-0.95, -0.33, 1.1), (-0.95, 0.33, 1.1), 0.026, 0.026, HARN, n=4)
    body = mb.build(name + '_body', root)
    # legs: thigh / gaskin-forearm / cannon + hoof, three objects each, the lower two parented down the chain
    legs = {}
    for key, (lx, ly, front) in {'FL': (0.55, 0.2, True), 'FR': (0.55, -0.2, True), 'HL': (-0.58, 0.2, False), 'HR': (-0.58, -0.2, False)}.items():
        sock = key in socks
        up = MB()
        if front:
            up.cyl((0, 0, 0), (0.03, 0, -0.42), 0.13, 0.085, col, n=6)
        else:
            up.cyl((0, 0, 0), (-0.12, 0, -0.45), 0.16, 0.09, col, n=6)
        o1 = up.build(f'{name}_{key}1', root)
        o1.location = (lx, ly, 1.08)
        mid = MB()
        if front:
            mid.cyl((0, 0, 0), (-0.01, 0, -0.3), 0.075, 0.055, col, n=6)
            j2 = (0.03, 0, -0.42)
        else:
            mid.cyl((0, 0, 0), (0.08, 0, -0.32), 0.08, 0.05, col, n=6)              # the hock angles back down
            j2 = (-0.12, 0, -0.45)
        o2 = mid.build(f'{name}_{key}2', o1)
        o2.location = j2
        lo_ = MB()
        lc = white if sock else col
        lo_.cyl((0, 0, 0), (0, 0, -0.24), 0.05, 0.045, lc, n=6)
        lo_.cyl((0, 0, -0.24), (0.02, 0, -0.3), 0.06, 0.1, white if sock else dark, n=7)     # feathered fetlock (one flared facet)
        lo_.cyl((0.02, 0, -0.3), (0.03, 0, -0.33), 0.085, 0.09, '#2a2420', n=7)            # hoof
        o3 = lo_.build(f'{name}_{key}3', o2)
        o3.location = (-0.01, 0, -0.3) if front else (0.08, 0, -0.32)
        legs[key] = (o1, o2, o3)
    # neck (pivot at the withers) -> head (pivot at the poll)
    neck = new_empty(name + '_neckp', (0.72, 0, 1.45), root)
    nb = MB()
    _loft(nb, [((0.0, 0, 0.0), 0.2, 0.3), ((0.18, 0, 0.12), 0.17, 0.25), ((0.36, 0, 0.27), 0.14, 0.19), ((0.52, 0, 0.42), 0.11, 0.14)], col, 8)
    # mane: a faceted strip along the crest
    mane = [(0.02, 0.27), (0.18, 0.36), (0.34, 0.45), (0.5, 0.56)]
    for (x0, z0), (x1, z1) in zip(mane, mane[1:]):
        nb.poly([(x0 - 0.05, 0, z0 - 0.02), (x1 - 0.05, 0, z1 - 0.02), (x1 + 0.02, 0.03, z1 + 0.05), (x0 + 0.02, 0.03, z0 + 0.06),
                 (x1 + 0.02, -0.03, z1 + 0.05), (x0 + 0.02, -0.03, z0 + 0.06)], [(0, 1, 2, 3), (1, 0, 5, 4)], dark)
    # the collar (padded) and the wooden hames with brass knobs
    Mc = Matrix.Rotation(math.radians(-50), 3, 'Y') @ Matrix.Rotation(math.pi / 2, 3, 'Y')
    nb.torus((0.06, 0, 0.06), 0.25, 0.075, '#3a2a1f', n=14, m=5, M=Matrix.Rotation(math.radians(40), 3, 'Y') @ Matrix.Rotation(math.pi / 2, 3, 'Y') @ Matrix.Diagonal((1.25, 0.95, 1)).to_3x3())
    for s_ in (-1, 1):
        nb.cyl((-0.06, s_ * 0.27, -0.2), (0.12, s_ * 0.2, 0.36), 0.025, 0.02, '#8a6a42', n=4)
        nb.ico((0.13, s_ * 0.2, 0.39), 0.03, BRASS, sub=1)
        nb.ico((0.0, s_ * 0.27, 0.05), 0.022, BRASS, sub=1)                    # trace hook
    neck_ob = nb.build(name + '_neck', neck)
    head = new_empty(name + '_headp', (0.52, 0, 0.42), neck)
    hb = MB()
    _loft(hb, [((0.0, 0, 0.0), 0.11, 0.13), ((0.08, 0, -0.08), 0.12, 0.15), ((0.2, 0, -0.22), 0.09, 0.11), ((0.33, 0, -0.38), 0.075, 0.085),
               ((0.4, 0, -0.47), 0.075, 0.07)], col, 8)
    hb.ico((0.42, 0, -0.5), 0.075, dark, sq=(1.0, 1.0, 0.8), sub=1)            # muzzle
    if blaze:
        hb.poly([(0.08, -0.002, 0.02), (0.38, 0.0, -0.44), (0.42, 0.0, -0.46)], [(0, 1, 2)], white)
        hb.cyl((0.06, 0, -0.02), (0.4, 0, -0.45), 0.025, 0.02, white, n=4)
    # bridle: crownpiece, browband, noseband, cheek straps, bit ring, blinkers
    hb.lathe((0.02, 0, 0.0), [(0.125, -0.012), (0.125, 0.012)], HARN, n=10, M=Matrix.Rotation(math.radians(-30), 3, 'Y'))
    hb.lathe((0.33, 0, -0.38), [(0.085, -0.012), (0.085, 0.012)], HARN, n=10, M=Matrix.Rotation(math.radians(-35), 3, 'Y'))
    for s_ in (-1, 1):
        hb.cyl((0.04, s_ * 0.115, -0.04), (0.38, s_ * 0.08, -0.46), 0.01, 0.01, HARN, n=4)
        hb.torus((0.39, s_ * 0.085, -0.47), 0.025, 0.006, IRON, n=8, m=3, M=Matrix.Rotation(math.pi / 2, 3, 'X'))
        hb.poly([(0.08, s_ * 0.15, 0.0), (0.2, s_ * 0.14, -0.1), (0.16, s_ * 0.135, -0.2), (0.05, s_ * 0.145, -0.1)], [(0, 1, 2, 3)], HARN_DK)   # blinker
        hb.ico((0.16, s_ * 0.118, -0.12), 0.018, '#120d0a', sub=1)              # eye (behind the blinker)
    # forelock
    hb.poly([(0.0, 0.0, 0.06), (0.1, 0.0, -0.02), (0.05, 0.04, -0.06), (0.05, -0.04, -0.06)], [(0, 1, 2), (0, 3, 1)], dark)
    head_ob = hb.build(name + '_head', head)
    ears = []
    for s_ in (-1, 1):
        ep = new_empty(f'{name}_earp{s_}', (0.0, s_ * 0.06, 0.1), head)
        eb = MB()
        eb.poly([(0, -0.025, 0), (0, 0.025, 0), (-0.02, 0.0, 0.13), (0.02, 0, 0.02)], [(0, 1, 2), (0, 3, 2), (3, 1, 2)], col)
        eb.build(f'{name}_ear{s_}', ep)
        ears.append(ep)
    # tail: three hanging strips from the dock
    tails = []
    for i, dy in enumerate((-0.04, 0.0, 0.04)):
        tp = new_empty(f'{name}_tailp{i}', (-0.82, dy, 1.34), root)
        tb = MB()
        tb.poly([(0, -0.03, 0), (0, 0.03, 0), (-0.12, 0.04, -0.45), (-0.1, 0.0, -0.8), (-0.13, -0.04, -0.45)], [(0, 1, 2, 4), (4, 2, 3)], dark)
        tb.build(f'{name}_tail{i}', tp)
        tails.append(tp)
    return dict(root=root, body=body, neck=neck, head=head, ears=ears, tails=tails, legs=legs, seed=seed)


def horse_idle(H, nf, t0, toss_t=None, cock=None):
    """per-horse idle on its own phases: breathing (1.5 %, 0.25 Hz), head bob 3 cm, an ear flick every 2-5 s, a tail
    swish every 3-6 s, optionally a weight shift (hip drop 3 cm + hind leg cocked over 20 frames at frame `cock`),
    optionally a head toss at time toss_t. Hooves stay planted (only the cocked leg's hoof tips onto its toe)."""
    r_ = random.Random(H['seed'] * 977 + 3)
    ph = r_.uniform(0, 6.28)
    T = [t0 + f / FPS for f in range(nf)]
    bake(H['body'], 'scale', 0, [1.0] * nf)
    bake(H['body'], 'scale', 1, [1 + 0.015 * math.sin(2 * math.pi * 0.25 * t + ph) for t in T])
    bake(H['body'], 'scale', 2, [1 + 0.012 * math.sin(2 * math.pi * 0.25 * t + ph) for t in T])
    # neck: a slow bob + the toss
    nk = []
    for t in T:
        a = 0.06 * math.sin(2 * math.pi * 0.17 * t + ph * 1.3) + 0.02 * math.sin(2 * math.pi * 0.41 * t + ph)
        y = 0.04 * math.sin(2 * math.pi * 0.09 * t + ph)
        if toss_t is not None and t > toss_t:
            u = (t - toss_t) / 0.9
            if u < 1:
                a += -0.32 * math.sin(math.pi * min(1, u * 2.2)) * (1 - u) ** 0.5 + 0.08 * math.sin(math.pi * u)
                y += 0.12 * math.sin(math.pi * u) * math.sin(2 * math.pi * u * 1.5)
        nk.append((0, a, y))
    bake_obj(H['neck'], nk, 'rotation_euler')
    bake_obj(H['head'], [(0, 0.5 * a, 0) for _, a, _ in nk], 'rotation_euler')
    # ears
    for i, ep in enumerate(H['ears']):
        vals = [0.0] * nf
        t = r_.uniform(0.5, 2.5)
        while t < T[-1] - t0 + 1:
            f0 = int(t * FPS)
            for k, v in enumerate((0.5, 0.9, 0.6, 0.2)):
                if 0 <= f0 + k < nf:
                    vals[f0 + k] = v
            t += r_.uniform(2.0, 5.0)
        bake_obj(ep, [((-1 if i == 0 else 1) * 0.25 * v, -0.3 * v, (-1 if i == 0 else 1) * 0.6 * v) for v in vals], 'rotation_euler')
    # tail swish
    sw = [0.0] * nf
    t = r_.uniform(0.6, 3.0)
    while t < T[-1] - t0 + 1:
        f0 = int(t * FPS)
        for k in range(12):
            if 0 <= f0 + k < nf:
                sw[f0 + k] = math.sin(math.pi * k / 11) * math.sin(2 * math.pi * k / 11)
        t += r_.uniform(3.0, 6.0)
    for i, tp in enumerate(H['tails']):
        bake_obj(tp, [(0.5 * sw[max(0, f - i)], 0.05 * math.sin(2 * math.pi * 0.2 * T[f] + i), 0.9 * sw[max(0, f - i)]) for f in range(nf)], 'rotation_euler')
    # weight shift: the hip drops 3 cm and the near hind leg cocks over 20 frames
    if cock is not None:
        u = [smooth((f - cock) / 20.0) for f in range(nf)]
        bake_obj(H['body'], [(0, 0, -0.03 * v) for v in u], 'location')
        o1, o2, o3 = H['legs']['HL']
        bake_obj(o1, [(0, -0.05 * v, 0) for v in u], 'rotation_euler')
        bake_obj(o2, [(0, 0.35 * v, 0) for v in u], 'rotation_euler')
        bake_obj(o3, [(0, -0.6 * v, 0) for v in u], 'rotation_euler')


# ------------------------------------------------------------------------------------------------ the Conestoga (2b)
BED_BLUE, BED_BLUE_LT, GEAR_RED, GEAR_RED_DK, CANVAS, CANVAS_DK, ASH = '#3f5f86', '#5a7698', '#8e3328', '#6e2820', '#e6e0cf', '#c9c2ae', '#d2c3a0'
STRAW = ['#c9ab62', '#b8964f', '#d9bf7a']


def wheel(mb, c, R, nsp, axis, col=GEAR_RED, tyre=IRON):
    """a spoked wheel in the plane normal to `axis` (unit Vector) at c"""
    c, ax = Vector(c), Vector(axis).normalized()
    M = ax.to_track_quat('Z', 'Y').to_matrix()
    mb.lathe(c, [(R - 0.05, -0.04), (R, -0.04), (R, 0.04), (R - 0.05, 0.04), (R - 0.05, -0.04)], tyre, n=28, M=M)
    mb.lathe(c, [(R - 0.11, -0.035), (R - 0.05, -0.035), (R - 0.05, 0.035), (R - 0.11, 0.035), (R - 0.11, -0.035)], col, n=28, M=M)
    mb.lathe(c, [(0.02, -0.16), (0.1, -0.13), (0.12, 0.0), (0.1, 0.12), (0.06, 0.16), (0.02, 0.16)], col, n=10, M=M)
    for k in range(nsp):
        a = 2 * math.pi * k / nsp
        d = M @ Vector((math.cos(a), math.sin(a), 0))
        mb.cyl(c + d * 0.1 + ax * 0.03, c + d * (R - 0.1), 0.028, 0.02, col, n=4, caps=False)


def conestoga(name, rear_axle, fdir, straw=True):
    """the wagon in its own frame: +x = toward the tongue. Returns (object, the world transform)."""
    f = Vector(fdir).normalized()
    yaw = math.atan2(f.y, f.x)
    root = new_empty(name, (rear_axle[0], rear_axle[1], 0))
    root.rotation_euler = (0, 0, yaw)
    mb = MB()
    L, Wd, sag, x0 = 4.9, 1.2, 0.25, -0.75           # bed from x0 to x0 + L (the rear axle at 0, front axle at 3.2)
    NS = 12

    def zb(s):                                       # the floor: sags 0.25 in the middle
        return 1.05 - sag * (1 - (2 * s - 1) ** 2)
    rake = math.tan(math.radians(20))
    side_h = 0.72
    for side in (-1, 1):
        y = side * Wd / 2
        for i in range(NS):
            s0, s1 = i / NS, (i + 1) / NS
            xa, xb = x0 + L * s0, x0 + L * s1
            # the ends rake outward: the top of the side runs longer than the bottom
            za, zbb = zb(s0), zb(s1)
            ta, tb = za + side_h + 0.12 * (2 * s0 - 1) ** 2, zbb + side_h + 0.12 * (2 * s1 - 1) ** 2
            xta = xa - rake * (side_h) * (1 - s0) ** 6 + rake * side_h * s0 ** 6
            xtb = xb - rake * (side_h) * (1 - s1) ** 6 + rake * side_h * s1 ** 6
            for j in range(4):                       # four boards up the side
                u0, u1 = j / 4, (j + 1) / 4
                p = [(xa + (xta - xa) * u0, y, za + (ta - za) * u0), (xb + (xtb - xb) * u0, y, zbb + (tb - zbb) * u0),
                     (xb + (xtb - xb) * u1, y, zbb + (tb - zbb) * u1), (xa + (xta - xa) * u1, y, za + (ta - za) * u1)]
                p2 = [(a, b_ + side * 0.03, c) for a, b_, c in p]
                tone = BED_BLUE if (i + j) % 3 else BED_BLUE_LT
                mb.poly(p + p2, [(0, 1, 2, 3)[::side], (4, 5, 6, 7)[::-side], (3, 2, 6, 7)[::side]], tone)
            # the top rail (worn: lighter)
            mb.beam((xta, y + side * 0.015, ta + 0.02), (xtb, y + side * 0.015, tb + 0.02), 0.07, 0.05, BED_BLUE_LT)
            if i % 2 == 0:                           # upright stakes and iron straps outside
                mb.beam((xa, y + side * 0.05, za - 0.05), (xta, y + side * 0.05, ta), 0.06, 0.05, GEAR_RED_DK)
        # the end boards (raked 20 deg outward)
    for e, s_ in ((0, 0.0), (1, 1.0)):
        xa = x0 + L * s_
        xt = xa + (rake * side_h if e else -rake * side_h)
        z0_ = zb(s_)
        zt = z0_ + side_h + 0.12
        mb.poly([(xa, -Wd / 2, z0_), (xa, Wd / 2, z0_), (xt, Wd / 2, zt), (xt, -Wd / 2, zt)], [(0, 1, 2, 3)], BED_BLUE)
        mb.poly([(xa, -Wd / 2, z0_), (xa, Wd / 2, z0_), (xt, Wd / 2, zt), (xt, -Wd / 2, zt)], [(3, 2, 1, 0)], BED_BLUE)
    for i in range(NS):                              # the floor
        s0, s1 = i / NS, (i + 1) / NS
        mb.quad((x0 + L * s0, -Wd / 2, zb(s0)), (x0 + L * s1, -Wd / 2, zb(s1)), (x0 + L * s1, Wd / 2, zb(s1)), (x0 + L * s0, Wd / 2, zb(s0)), '#5a4a38')
        mb.quad((x0 + L * s0, Wd / 2, zb(s0) - 0.06), (x0 + L * s1, Wd / 2, zb(s1) - 0.06), (x0 + L * s1, -Wd / 2, zb(s1) - 0.06), (x0 + L * s0, -Wd / 2, zb(s0) - 0.06), BED_BLUE)
    # running gear (red): axles, bolsters, the reach pole, hounds, the tongue
    for ax_x, R, nsp in ((0.0, 0.75, 14), (3.2, 0.575, 12)):
        mb.beam((ax_x, -0.95, R), (ax_x, 0.95, R), 0.12, 0.12, GEAR_RED)
        mb.beam((ax_x, -0.7, R + 0.12), (ax_x, 0.7, R + 0.12), 0.14, 0.12, GEAR_RED)          # bolster
        for side in (-1, 1):
            wheel(mb, (ax_x, side * 0.98, R), R, nsp, (0, 1, 0))
    mb.beam((-0.4, 0, 0.66), (3.5, 0, 0.6), 0.09, 0.09, GEAR_RED_DK)                    # reach
    for side in (-1, 1):
        mb.beam((3.2, side * 0.4, 0.62), (4.3, 0, 0.6), 0.07, 0.07, GEAR_RED_DK)          # hounds
    mb.beam((3.4, 0, 0.6), (6.9, 0, 1.0), 0.08, 0.08, GEAR_RED)                       # the tongue between the wheelers
    # the hoops (8 bare ash bows) and the cover rolled back onto the front three
    hoops = []
    for k in range(8):
        s_ = 0.04 + 0.92 * k / 7
        x = x0 + L * s_ + (-rake * 0.7 * (1 - s_) ** 6 + rake * 0.7 * s_ ** 6)
        zt = zb(s_) + side_h + 0.12 * (2 * s_ - 1) ** 2
        lean = (-0.35 if k == 0 else (0.35 if k == 7 else 0.0))
        pts = [Vector((x + lean * math.sin(math.pi * u) ** 0.5 * 0.0 + lean * (math.sin(math.pi * u)), -0.62 * math.cos(math.pi * u), zt + 1.05 * math.sin(math.pi * u))) for u in [i / 10 for i in range(11)]]
        for a, b_ in zip(pts, pts[1:]):
            mb.beam(a, b_, 0.04, 0.025, ASH, up=(1, 0, 0))
        hoops.append((x, zt, lean))
    for k in range(5, 7):                            # the cover over the front three hoops (5, 6, 7)
        xa, za, la = hoops[k]
        xb, zbb, lb = hoops[k + 1]
        for i in range(10):
            u0, u1 = i / 10, (i + 1) / 10
            P = lambda x, z, l, u: (x + l * math.sin(math.pi * u), -0.64 * math.cos(math.pi * u), z + 1.07 * math.sin(math.pi * u))
            mb.quad(P(xa, za, la, u0), P(xa, za, la, u1), P(xb, zbb, lb, u1), P(xb, zbb, lb, u0), CANVAS if i % 2 else CANVAS_DK)
            mb.quad(P(xa, za, la, u0), P(xb, zbb, lb, u0), P(xb, zbb, lb, u1), P(xa, za, la, u1), CANVAS_DK)
    xr, zr, _ = hoops[5]                             # the rolled edge
    roll = [(xr - 0.08, -0.66 * math.cos(math.pi * u), zr + 1.08 * math.sin(math.pi * u)) for u in [i / 12 for i in range(13)]]
    for a, b_ in zip(roll, roll[1:]):
        mb.cyl(a, b_, 0.09, 0.09, CANVAS_DK, n=6)
    # the tool box on the near side (-y), the feed trough at the rear, the brake lever
    mb.box(1.0, 0.66, 0.95, 1.6, 0.9, 1.25, BED_BLUE)                         # (+y is the near side in A1)
    mb.box(0.98, 0.68, 1.25, 1.62, 0.92, 1.29, BED_BLUE_LT)
    mb.box(1.25, 0.93, 1.05, 1.35, 0.94, 1.15, IRON)
    mb.box(-1.05, -0.5, 1.15, -0.85, 0.5, 1.35, '#5a4a38')
    mb.beam((2.0, 0.7, 0.9), (1.7, 0.75, 1.9), 0.04, 0.04, IRON)
    ob = mb.build(name + '_body', root)
    if straw:                                        # straw in the empty bed
        st = MB()
        r_ = random.Random(77)
        for k in range(260):
            s_ = r_.uniform(0.05, 0.95)
            x = x0 + L * s_
            y = r_.uniform(-0.55, 0.55)
            z = zb(s_) + 0.01 + r_.uniform(0, 0.08)
            a = r_.uniform(0, 6.28)
            ln = r_.uniform(0.12, 0.3)
            d = Vector((math.cos(a), math.sin(a), r_.uniform(-0.15, 0.3))) * ln
            st.tri((x, y, z), (x + d.x, y + d.y, z + d.z), (x + d.x * 0.5 + 0.008, y + d.y * 0.5 + 0.008, z + d.z * 0.5 + 0.01), r_.choice(STRAW))
        for k in range(10):
            s_ = r_.uniform(0.15, 0.85)
            st.ico((x0 + L * s_, r_.uniform(-0.4, 0.4), zb(s_) + 0.04), 0.22, r_.choice(STRAW), sq=(1.4, 1.0, 0.35), sub=1, seed=k, jit=0.2)
        st.build(name + '_straw', root)
    return root
