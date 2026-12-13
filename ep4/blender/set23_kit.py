# SET 2 / SET 3 kit, part two (after set23_base.py): sky, clouds, merged geometry, cloth, people, soft cards, palms, render
# loop. exec'd by set02_havana.py and set03_colon.py after they define LIGHT, ED, CAMN, TAG, SETN.

# ================================================================== sun and a banded, designed sky
SUND = sun_dir(LIGHT['elev'], LIGHT['az'])
sun = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')))
sun.data.color, sun.data.energy = LIGHT['col'], LIGHT['e']
sun.data.angle = math.radians(0.4)
sun.data.use_contact_shadow, sun.data.contact_shadow_distance = True, 0.2
sun.data.shadow_cascade_max_distance = LIGHT.get('casc', 200)
sun.data.shadow_cascade_count, sun.data.shadow_cascade_exponent = 4, 0.85
sun.rotation_euler = (-SUND).to_track_quat('-Z', 'Y').to_euler()
world = bpy.data.worlds.new('w23')
sc.world = world
world.use_nodes = True


def build_sky():
    """LIGHT['sky'] = [(elevation sine, hex)...]; a glow round the sun or glow_at; surfaces get the ambient colour
    LIGHT['amb_col'] x LIGHT['amb'], camera and glossy rays see the sky"""
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nrm = nt.nodes.new('ShaderNodeVectorMath')
    nrm.operation = 'NORMALIZE'
    nt.links.new(tc.outputs['Generated'], nrm.inputs[0])
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nrm.outputs[0], sp.inputs[0])
    col = _ramp(nt, sp.outputs['Z'], [(p, srgb(c)) for p, c in LIGHT['sky']])
    dot = nt.nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    nt.links.new(nrm.outputs[0], dot.inputs[0])
    dot.inputs[1].default_value = tuple(sun_dir(*LIGHT.get('glow_at', (LIGHT['elev'], LIGHT['az']))))
    g = _ramp(nt, dot.outputs['Value'], [(LIGHT.get('glow_w', 0.6), (0, 0, 0)), (1.0, tuple(c * LIGHT['glow_k'] for c in srgb(LIGHT['glow'])))])
    col = _mix(nt, col, g, 1.0, 'ADD')
    bg1, bg2 = nt.nodes.new('ShaderNodeBackground'), nt.nodes.new('ShaderNodeBackground')
    nt.links.new(col, bg1.inputs['Color'])
    bg2.inputs['Color'].default_value = tuple(LIGHT['amb_col']) + (1,)
    bg2.inputs['Strength'].default_value = LIGHT['amb']
    lp = nt.nodes.new('ShaderNodeLightPath')
    mx = nt.nodes.new('ShaderNodeMath')
    mx.operation = 'MAXIMUM'
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    nt.links.new(lp.outputs['Is Glossy Ray'], mx.inputs[1])
    ms = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mx.outputs[0], ms.inputs['Fac'])
    nt.links.new(bg2.outputs[0], ms.inputs[1])
    nt.links.new(bg1.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs['Surface'])


build_sky()


def cloud_bank(name, az, el, w_deg, h_deg, seed, tones, dist=3800.0, c0=None, n=10):
    """a tall cloud with a level base after the plate: round heads on a flat line, in two or three tones, each a flat
    emissive polygon. az / el of the base centre and its size in degrees, seen from the lens"""
    rp = random.Random(seed)
    c0 = Vector(c0 if c0 is not None else cam_at(N // 2))
    obs, heads = [], []
    for i in range(n):
        u = (i + 0.5) / n
        heads.append((u - 0.5 + rp.uniform(-0.03, 0.03), (0.20 + 0.34 * math.sin(math.pi * u) ** 1.3) * rp.uniform(0.75, 1.2)))
    for t, hexc in enumerate(tones):
        d = dist * (1 - .05 * t)                                       # (wide steps: 60 m apart the depth buffer mixed them)
        hd = [(hx + t * rp.uniform(-.045, .045), hr * (1 - t * rp.uniform(0, .16))) for hx, hr in heads]
        W, HH = 2 * d * math.tan(math.radians(w_deg / 2)), 2 * d * math.tan(math.radians(h_deg / 2))
        k = 1.0 - 0.22 * t
        top = []
        for j in range(160):
            x = -0.5 + j / 159
            y = 0.0
            for hx, hr in hd:
                rw = hr * HH / W * 1.25 + 0.04
                q = 1 - ((x - hx) / rw) ** 2
                if q > 0:
                    y = max(y, hr * 1.7 * math.sqrt(q))
            edge = math.sqrt(min(1.0, max(0.0, (0.5 - abs(x)) / 0.16)))
            top.append((x * W * k, max(0.015, min(y, 1.0) * edge) * HH * k))
        pts = [(top[0][0], 0.0)] + top + [(top[-1][0], 0.0)]
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((x, 0, z)) for x, z in pts])
        ob = bm_ob(f'{name}_{t}', bm, emat(f'{name}_{t}m', hexc, 1.0))
        a, e = math.radians(az), math.radians(el)
        ob.location = c0 + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * d
        ob.rotation_euler = (0, 0, -a)
        ob.location += ob.rotation_euler.to_matrix() @ Vector((0.10 * t * HH, 0, 0.02 * t * HH))
        obs.append(ob)
    sp_ = rp.uniform(8, 16)
    for ob in obs:
        x0, r = Vector(ob.location), ob.rotation_euler.to_matrix() @ Vector((1, 0, 0))
        bake_vec(ob, 'location', [0, N - 1], [tuple(x0), tuple(x0 + r * sp_ * N / 100)], interp='LINEAR')
    return obs


# ================================================================== geometry: merged per material
class Builder:
    """collects boxes, cylinders, balls and polygons into one bmesh per material; at() sets the current transform"""

    def __init__(self, name):
        self.name, self.bm, self.T = name, {}, Matrix.Identity(4)

    def b(self, m):
        return self.bm.setdefault(m, bmesh.new())

    def at(self, loc=(0, 0, 0), yaw=0.0):
        self.T = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(yaw, 4, 'Z')
        return self

    def box(self, m, x0, x1, y0, y1, z0, z1, rot=None):
        bm = self.b(m)
        r = bmesh.ops.create_cube(bm, size=1.0)
        X = self.T @ Matrix.Translation(Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))) @ (rot or Matrix.Identity(4)) \
            @ Matrix.Diagonal((abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), 1))
        bmesh.ops.transform(bm, matrix=X, verts=r['verts'])

    def cyl(self, m, a, b, r, r2=None, n=10, caps=True):
        a, b = Vector(a), Vector(b)
        d = b - a
        bm = self.b(m)
        q = bmesh.ops.create_cone(bm, cap_ends=caps, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
        bmesh.ops.transform(bm, matrix=self.T @ Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), verts=q['verts'])

    def ball(self, m, c, r, sq=(1, 1, 1), sub=1, jit=0.0, seed=0):
        bm = self.b(m)
        q = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        rp = random.Random(seed)
        if jit:
            for v in q['verts']:
                v.co *= 1 + rp.uniform(-jit, jit)
        bmesh.ops.transform(bm, matrix=self.T @ Matrix.Translation(Vector(c)) @ Matrix.Diagonal((r * sq[0], r * sq[1], r * sq[2], 1)), verts=q['verts'])

    def poly(self, m, pts, y0, y1):
        """an outline [(x, z)] in the wall plane extruded from y0 to y1"""
        bm = self.b(m)
        A = [bm.verts.new(self.T @ Vector((x, y0, z))) for x, z in pts]
        B = [bm.verts.new(self.T @ Vector((x, y1, z))) for x, z in pts]
        fs = [bm.faces.new(A), bm.faces.new(B[::-1])]
        n = len(pts)
        for i in range(n):
            fs.append(bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n])))
        bmesh.ops.recalc_face_normals(bm, faces=fs)

    def face(self, m, pts):
        bm = self.b(m)
        bm.faces.new([bm.verts.new(self.T @ Vector(p)) for p in pts])

    def done(self):
        out = [bm_ob(f'{self.name}_{m.name}', bm, m) for m, bm in self.bm.items()]
        self.bm = {}
        return out


def coursed(m, w, h, depth=0.28, jitter=0.10, mortar=0.02, off=0.5, smooth_=0.1):
    """block courses (or boards: a long w, a small h) on the vertical faces of a surf() material, on (x + y, z)"""
    if m.get('coursed'):
        return m
    m['coursed'] = 1
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    src = b.inputs['Base Color'].links[0].from_socket
    geo = _n(nt, 'ShaderNodeNewGeometry')
    sp = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sp.inputs[0])
    ad = _n(nt, 'ShaderNodeMath', operation='ADD')
    nt.links.new(sp.outputs['X'], ad.inputs[0])
    nt.links.new(sp.outputs['Y'], ad.inputs[1])
    cb = _n(nt, 'ShaderNodeCombineXYZ')
    nt.links.new(ad.outputs[0], cb.inputs[0])
    nt.links.new(sp.outputs['Z'], cb.inputs[1])
    br = _n(nt, 'ShaderNodeTexBrick')
    br.offset = off
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value, br.inputs['Row Height'].default_value = w, h
    br.inputs['Mortar Size'].default_value, br.inputs['Mortar Smooth'].default_value = mortar, smooth_
    br.inputs['Color1'].default_value = (1 + jitter * .5,) * 3 + (1,)
    br.inputs['Color2'].default_value = (1 - jitter,) * 3 + (1,)
    br.inputs['Mortar'].default_value = (1 - depth,) * 3 + (1,)
    nt.links.new(cb.outputs[0], br.inputs['Vector'])
    sn = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Normal'], sn.inputs[0])
    ab = _n(nt, 'ShaderNodeMath', operation='ABSOLUTE')
    nt.links.new(sn.outputs['Z'], ab.inputs[0])
    lt = _n(nt, 'ShaderNodeMath', operation='LESS_THAN')
    nt.links.new(ab.outputs[0], lt.inputs[0])
    lt.inputs[1].default_value = 0.6
    nt.links.new(_mix(nt, src, br.outputs['Color'], lt.outputs[0], 'MULTIPLY'), b.inputs['Base Color'])
    return m


# ================================================================== cloth: baked as absolute shape keys
def cloth(name, mat_, w, h, fn, nx=22, nz=12, step=1):
    """a cloth grid (u 0..1 from the hoist, v 0..1 down): fn(f, u, v) -> world Vector; one shape key per sampled frame"""
    frames = list(range(0, N + step, step))
    vs = [(u / nx, v / nz) for v in range(nz + 1) for u in range(nx + 1)]
    fs = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)]
    ob = mesh_ob(name, [fn(0, u, v) for u, v in vs], fs, mat_)
    me = ob.data
    ul = me.uv_layers.new()
    for l, q in zip(me.loops, ul.data):
        u, v = vs[l.vertex_index]
        q.uv = (u, 1 - v)
    for p in me.polygons:
        p.use_smooth = True
    for f in frames:
        kb = ob.shape_key_add(name=f'f{f}', from_mix=False)
        co = []
        for u, v in vs:
            co += list(fn(f, u, v))
        kb.data.foreach_set('co', co)
        kb.interpolation = 'KEY_LINEAR'
    sk = me.shape_keys
    sk.use_relative = False
    f0, f1 = sk.key_blocks[0].frame, sk.key_blocks[-1].frame
    bake(sk, 'eval_time', 0, [frames[0], frames[-1]], [f0, f1], 'LINEAR')
    return ob


def flag_fn(w, h, yaw, top_fn, fill_fn=lambda f: 1.0, speed=1.35, amp=0.085, seed=0.0, kick=None):
    """a flag: hoist top at top_fn(f), flying toward compass yaw; fill 0 = hanging limp .. 1 = streaming; kick = the frame
    the fly snaps open"""
    d = Vector((math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0))
    s = Vector((-d.y, d.x, 0))

    def fn(f, u, v):
        t = f / FPS
        e = max(0.0, min(1.1, fill_fn(f)))
        top = Vector(top_fn(f))
        ang = math.radians(8 + (1 - e) * 70)
        L = w * u
        an = ang * (0.35 + 0.65 * u)
        out, down = L * math.cos(an) * 0.95, L * math.sin(an) * 0.85
        a = amp * w * (0.10 + u) * (1 + 0.12 * math.sin(t * 2.1 + seed)) * (0.65 + 0.5 * e)
        ph = 2 * math.pi * (1.45 * u - speed * t) + 0.9 * v + seed
        y = a * (math.sin(ph) + 0.38 * math.sin(2.1 * ph + 1.3 + 1.2 * v)) * min(1, u * 6)
        if kick is not None and f >= kick:
            q = (f - kick) / 14.0
            y += 0.10 * w * u * math.exp(-q) * math.sin(2 * math.pi * (2.2 * u - 5.2 * (f - kick) / FPS))
        z = -down - h * v * (1 - 0.05 * u * e) + 0.03 * w * u * math.sin(ph * 0.7 + v)
        return top + d * out + s * y + Vector((0, 0, z))
    return fn


# ================================================================== people: one quad per drawing, with lean and hop
def card_scale(name, cell, height):                        # (override of the kit: body_px = head top to feet, arms excluded)
    d, st, cells = sset(name)
    bp = st.get('body_px')
    if bp and cell in bp:
        return height / bp[cell]
    ref = st.get('stand', 's000')
    return height / cells[ref if ref in cells else 's180']['h']


class Person(Card):
    """Card + lean (radians about the feet, in the picture plane) and hop (m): set(f, set, cell, flip, foot, lean, hop)"""

    def __init__(self, nm, height=1.7, seed=0, breath=(0.006, 3.2), sil=False):
        super().__init__(nm, height, (1, 1, 1), breath, seed or 1, sil)
        self.ex = {}

    def set(self, f, name, cell, flip, foot, lean=0.0, hop=0.0):
        self.fr[f] = [((name, cell, bool(flip)), Vector(foot), 1.0)]
        self.ex[f] = (lean, hop)

    def realise(self, cam_fn):
        self.obs = {}
        frames = sorted(self.fr)
        keys = []
        for f in frames:
            if self.fr[f][0][0] not in keys:
                keys.append(self.fr[f][0][0])
        loc, rot, scl = [], [], []
        for f in frames:
            k, foot, _ = self.fr[f][0]
            lean, hop = self.ex[f]
            to_c = Vector(cam_fn(f)) - foot
            yaw = math.atan2(to_c.y, to_c.x) + math.pi / 2
            b = 1 + self.breath[0] * math.sin(2 * math.pi * twos(f) / FPS / self.breath[1] + self.ph)
            loc.append(tuple(foot + Vector((0, 0, hop))))
            rot.append((0, lean, yaw))
            scl.append((1, 1, b))
        still = all(l == loc[0] for l in loc)
        for i, k in enumerate(keys):
            name, cell, flip = k
            m, W, HH = card_mat(name, cell, self.sil)
            s = card_scale(name, cell, self.height)
            w, h = W * s, HH * s
            ax = sset(name)[1].get('anchor', {}).get(cell, W / 2) * s
            me = bpy.data.meshes.new(f'{self.nm}_{i}')
            x0, x1 = (-ax, w - ax) if not flip else (-(w - ax), ax)
            me.from_pydata([(x0, 0, 0), (x1, 0, 0), (x1, 0, h), (x0, 0, h)], [], [(0, 1, 2, 3)])
            ul = me.uv_layers.new()
            uv = ((0, 0), (1, 0), (1, 1), (0, 1)) if not flip else ((1, 0), (0, 0), (0, 1), (1, 1))
            for l in me.loops:
                ul.data[l.index].uv = uv[l.vertex_index]
            me.materials.append(m)
            ob = link(bpy.data.objects.new(f'card_{self.nm}_{i}', me))
            self.obs[k] = ob
            if len(keys) > 1:
                fv, vv, last = [], [], None
                for f in frames:
                    v = 0 if self.fr[f][0][0] == k else 1
                    if v != last:
                        fv.append(f)
                        vv.append(v)
                        last = v
                bake(ob, 'hide_render', 0, fv, vv)
                bake(ob, 'hide_viewport', 0, fv, vv)
            if still:
                ob.location = loc[0]
            else:
                bake_vec(ob, 'location', frames, loc)
            bake_vec(ob, 'rotation_euler', frames, rot)
            bake_vec(ob, 'scale', frames, scl)
        return self.obs


SWAPS = set()


def collect_swaps():
    for c in CARDS:
        prev = None
        for f in sorted(c.fr):
            k = c.fr[f][0][0]
            if prev is not None and k != prev:
                SWAPS.update((f, f + 1))
            prev = k


# ================================================================== soft smoke / mist / glow cards
def soft(name, hexc, alpha, emit=1.0, noise=2.5, add=False):
    """a camera-facing quad's material: radial alpha with a noisy edge (object colour alpha fades it)"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = _n(nt, 'ShaderNodeTexCoord')
    oi = _n(nt, 'ShaderNodeObjectInfo')
    mp = _n(nt, 'ShaderNodeVectorMath', operation='MULTIPLY_ADD')
    nt.links.new(tc.outputs['UV'], mp.inputs[0])
    mp.inputs[1].default_value, mp.inputs[2].default_value = (2, 2, 0), (-1, -1, 0)
    ln = _n(nt, 'ShaderNodeVectorMath', operation='LENGTH')
    nt.links.new(mp.outputs[0], ln.inputs[0])
    val = ln.outputs['Value']
    if noise:
        no = _n(nt, 'ShaderNodeTexNoise', noise_dimensions='4D')
        no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = noise, 3
        nt.links.new(tc.outputs['UV'], no.inputs['Vector'])
        wm = _n(nt, 'ShaderNodeMath', operation='MULTIPLY')
        nt.links.new(oi.outputs['Random'], wm.inputs[0])
        wm.inputs[1].default_value = 40
        nt.links.new(wm.outputs[0], no.inputs['W'])
        a = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD')
        nt.links.new(no.outputs['Fac'], a.inputs[0])
        a.inputs[1].default_value, a.inputs[2].default_value = 0.9, -0.45
        s = _n(nt, 'ShaderNodeMath', operation='ADD')
        nt.links.new(val, s.inputs[0])
        nt.links.new(a.outputs[0], s.inputs[1])
        val = s.outputs[0]
    al = _ramp(nt, val, [(0.0, (alpha,) * 3), (0.35, (alpha * .7,) * 3), (0.92 if noise else 1.0, (0, 0, 0))])
    am = _n(nt, 'ShaderNodeMath', operation='MULTIPLY')
    nt.links.new(al, am.inputs[0])
    nt.links.new(oi.outputs['Alpha'], am.inputs[1])
    em = _n(nt, 'ShaderNodeEmission')
    em.inputs['Color'].default_value = srgb(hexc) + (1,)
    em.inputs['Strength'].default_value = emit
    tr = _n(nt, 'ShaderNodeBsdfTransparent')
    if add:
        st = _n(nt, 'ShaderNodeMath', operation='MULTIPLY')
        nt.links.new(am.outputs[0], st.inputs[0])
        st.inputs[1].default_value = emit
        nt.links.new(st.outputs[0], em.inputs['Strength'])
        sh = _n(nt, 'ShaderNodeAddShader')
        nt.links.new(tr.outputs[0], sh.inputs[0])
        nt.links.new(em.outputs[0], sh.inputs[1])
    else:
        sh = _n(nt, 'ShaderNodeMixShader')
        nt.links.new(am.outputs[0], sh.inputs[0])
        nt.links.new(tr.outputs[0], sh.inputs[1])
        nt.links.new(em.outputs[0], sh.inputs[2])
    nt.links.new(sh.outputs[0], out.inputs['Surface'])
    m.blend_method, m.shadow_method = 'BLEND', 'NONE'
    m.show_transparent_back = False
    return m


def quad(name, m, w, h=None):
    h = h or w
    ob = mesh_ob(name, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], m)
    ul = ob.data.uv_layers.new()
    for l in ob.data.loops:
        ul.data[l.index].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    return ob


def face_bake(ob, pos_fn, size_fn=None, alpha_fn=None, step=2):
    """bake a soft card: position, size, alpha, always square to the lens"""
    fr = list(range(0, N + step, step))
    loc, rot, scl, al = [], [], [], []
    prev = None
    for f in fr:
        p = Vector(pos_fn(f))
        e = (Vector(cam_at(f)) - p).to_track_quat('-Y', 'Z').to_euler()
        if prev is not None:
            e.make_compatible(prev)
        prev = e
        loc.append(tuple(p))
        rot.append(tuple(e))
        s = size_fn(f) if size_fn else 1.0
        scl.append((s, s, s))
        al.append((1, 1, 1, alpha_fn(f) if alpha_fn else 1.0))
    for path, v, n in (('location', loc, 3), ('rotation_euler', rot, 3), ('scale', scl, 3), ('color', al, 4)):
        bake_vec(ob, path, fr, v, n=n, interp='LINEAR')
    return ob


def vol_box(name, lo, hi, dens, aniso=0.5, col=(1.0, 0.95, 0.88)):
    if NOVOL:
        return None
    ob = box(name, [(a + b) / 2 for a, b in zip(lo, hi)], [b - a for a, b in zip(lo, hi)])
    vm = bpy.data.materials.new(name)
    vm.use_nodes = True
    vt = vm.node_tree
    vt.nodes.clear()
    out = vt.nodes.new('ShaderNodeOutputMaterial')
    pv = vt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value, pv.inputs['Anisotropy'].default_value = dens, aniso
    pv.inputs['Color'].default_value = col + (1,)
    vt.links.new(pv.outputs['Volume'], out.inputs['Volume'])
    ob.data.materials.append(vm)
    return ob


# ================================================================== palms: ringed trunk, crownshaft, feathered fronds
def palm(name, x, y, h, seed, trunk, leaf, leaf2, z0=0.0, wind=335.0, r=0.26, L=3.6, nf=13, royal=True):
    rp = random.Random(seed)
    B = Builder(name)
    lean = Vector((rp.uniform(-.04, .04), rp.uniform(-.04, .04), 0)) * h

    def P(t):
        return Vector((x, y, z0)) + lean * t * t + Vector((0, 0, h * t))
    sg = 7
    for i in range(sg):
        a, b = i / sg, (i + 1) / sg
        bulge = 1 + (0.22 * math.sin(math.pi * min(1, (a + .1) * 1.1)) if royal else 0)
        B.cyl(trunk, P(a), P(b), r * bulge * (1 - .25 * a), r * bulge * (1 - .25 * b), n=8)
    top = P(1.0)
    if royal:
        B.cyl(leaf, top, top + Vector((0, 0, 1.1)), r * .72, r * .45, n=8)
        top = top + Vector((0, 0, 1.0))
    B.done()
    e = link(bpy.data.objects.new(name + '_crown', None))
    e.location = top
    for k in range(nf):
        a = 2 * math.pi * k / nf + rp.uniform(-.18, .18)
        up = rp.uniform(0.15, 1.05)
        Lk = L * rp.uniform(.85, 1.12)
        bm = bmesh.new()
        pts = [Vector((Lk * t * math.cos(up * .9) * (1 - .10 * t), 0, Lk * t * math.sin(up) - (0.55 + .25 * (1.1 - up)) * Lk * t * t * 1.05))
               for t in [j / 8 for j in range(9)]]
        for j in range(8):
            p, q = pts[j], pts[j + 1]
            t = (j + .5) / 8
            wd = 0.62 * math.sin(math.pi * min(1, t * .92 + .12)) ** .7 * L / 3.6
            for s in (-1, 1):
                for g in range(2):
                    a0, a1 = p.lerp(q, g * .5), p.lerp(q, g * .5 + .40)
                    tip = p.lerp(q, g * .5 + .55) + Vector((.16, s * wd, -.30 * wd))
                    bm.faces.new([bm.verts.new(v) for v in ((a0, a1, tip) if s > 0 else (a1, a0, tip))])
            w = .04
            bm.faces.new([bm.verts.new(v) for v in (p + Vector((0, -w, .01)), q + Vector((0, -w, .01)), q + Vector((0, w, .01)), p + Vector((0, w, .01)))])
        fr = bm_ob(f'{name}_fr{k}', bm, leaf if k % 3 else leaf2)
        fr.parent = e
        ph = rp.uniform(0, 6.28)
        toward = math.cos(a - math.radians(90 - wind))
        frs = list(range(0, N + 4, 4))
        bake_vec(fr, 'rotation_euler', frs, [(0.10 * math.sin(f / FPS * 2.0 + ph), -0.06 * toward + 0.055 * math.sin(f / FPS * 1.5 + ph),
                                              a + 0.04 * math.sin(f / FPS * 1.2 + ph)) for f in frs], interp='LINEAR')
    return e


# ================================================================== render settings and loop
ee = sc.eevee
sc.render.engine = 'BLENDER_EEVEE'
ee.taa_render_samples = int(os.environ.get('SAMPLES', '24'))
ee.use_gtao, ee.gtao_distance, ee.gtao_factor = True, 1.6, 1.4
ee.use_soft_shadows = True
ee.shadow_cube_size, ee.shadow_cascade_size, ee.use_shadow_high_bitdepth = '1024', '4096', True
ee.light_threshold = 0.002
ee.use_bloom = True
ee.bloom_threshold, ee.bloom_intensity, ee.bloom_radius = 0.9, 0.06, 5.0
ee.use_ssr, ee.use_ssr_refraction, ee.ssr_quality, ee.ssr_max_roughness = True, False, 0.6, 0.35
ee.use_volumetric_lights = ee.use_volumetric_shadows = True
ee.volumetric_tile_size, ee.volumetric_samples = LIGHT.get('vtile', '8'), 48
ee.volumetric_start, ee.volumetric_end = 0.5, LIGHT.get('vend', 400.0)
sc.render.use_motion_blur = not os.environ.get('NOMB')
ee.motion_blur_shutter = 0.5
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = SCALE
sc.view_settings.view_transform, sc.view_settings.look = 'Standard', 'None'


def finish(mood='day', extra=(), **params):
    for c in CARDS:
        c.realise(cam_at)
    if MODE == 'move':
        collect_swaps()
    print(TAG, CAMN, 'frames', N, 'cards', len(CARDS), 'objects', len(bpy.data.objects), flush=True)
    for l in LOG:
        print(TAG, 'LOG', l, flush=True)
    lv = bpy.app.driver_namespace.get('look_v2')
    if lv and os.environ.get('LOOK_V2'):
        lv['enable'](['cardlight', 'levels', 'rim', 'contact', 'grade', 'key'] + list(extra), mood=mood, **params)
    g = globals()
    g['PF_FRAMES'] = [H, N - H - 1]
    exec(compile(open(os.path.join(HERE, 'preflight_cam.py'), encoding='utf-8').read(), 'preflight_cam.py', 'exec'), g)
    os.makedirs(OUT, exist_ok=True)
    base = ee.taa_render_samples

    def shoot(f, path):
        sc.frame_set(f)
        ee.taa_render_samples = max(48, base) if (MODE == 'move' and f in SWAPS) else base
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    if MODE == 'still':
        fr = os.environ.get('FRAMES')
        for f in ([int(x) for x in fr.split(',')] if fr else ED.get('STILLS', {}).get(CAMN, [H, N - H - 1])):
            shoot(f, os.path.join(OUT, f'{SETN}_{CAMN}_f{f:03d}.png'))
    else:
        d = os.path.join(OUT, CAMN)
        os.makedirs(d, exist_ok=True)
        t0 = time.time()
        for f in range(0, N, int(os.environ.get('STEP', '1'))):
            p = os.path.join(d, f'{f:04d}.png')
            if os.path.exists(p) and os.path.getsize(p) > 1000 and not os.environ.get('FORCE'):
                continue
            shoot(f, p)
        print(TAG, 'move done', CAMN, round(time.time() - t0), 's', flush=True)
