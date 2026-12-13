# SET 6 r2: functions COPIED (Dec 12, 2026) from landing_kit.py / landing_build.py (the SET 7/8/10 kit), so later edits there
# never change SET 6. exec'd by set06_r2.py into the set's globals. `S` and `cloud` use this set's hazed() and LIGHT.
PI = math.pi
LTEX = os.path.join(HERE, 'assets', 'landing')
FR2 = sorted(set(list(range(0, N, 2)) + [N - 1]))
_CLD, _PUFF, PUFF_N, _PALM, _TREE = [0], {}, [0], {}, {}


def out_node(nt):
    return [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]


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


def palm_mesh(kind=0):
    """a coconut palm drawn properly: a curved ringed trunk, 13 arching fronds with toothed leaflets, nuts"""
    if kind in _PALM:
        return _PALM[kind]
    rp = random.Random(100 + kind)
    Hh = (9.0, 11.5, 7.5, 10.2)[kind % 4]
    lean = (0.9, -1.4, 1.8, 0.4)[kind % 4]
    B = Batch(f'palmT{kind}', kind, 0.10)
    tr = S('pl_trunk', '#8d8069', blot=0.12)
    n = 12

    def at(t):
        return Vector((lean * t * t + 0.25 * math.sin(t * 5), 0.0, Hh * t))
    for i in range(n):
        B.rod(at(i / n), at((i + 1) / n), 0.19 - 0.08 * i / n + (0.08 if i == 0 else 0), tr, n=7, r2=0.175 - 0.08 * i / n, tone=1.0 if i % 2 else 0.86)
    for i in range(5):
        a = i * 1.3
        p = at(1.0) + Vector((0.2 * math.cos(a), 0.2 * math.sin(a), -0.25))
        B.rod(p, p - Vector((0, 0, 0.25)), 0.12, S('pl_nut', '#6f7a3c'), n=5)
    o_t = B.done()
    F = Batch(f'palmF{kind}', kind + 7, 0.16)
    g1, g2 = S('pl_frond', LIGHT.get('frond', ('#4f7a3f', '#35592f'))[0], blot=0.06, facet=0.04), S('pl_frond_d', LIGHT.get('frond', ('#4f7a3f', '#35592f'))[1], blot=0.06, facet=0.04)
    top = at(1.0)
    nf = 13
    for k in range(nf):
        a = 2 * PI * k / nf + rp.uniform(-0.15, 0.15)
        up = rp.uniform(0.15, 1.0)
        L = rp.uniform(3.3, 4.2)
        d = Vector((math.cos(a), math.sin(a), 0))
        s_ = Vector((-d.y, d.x, 0))
        seg = 8
        mid = []
        for i in range(seg + 1):
            t = i / seg
            mid.append(top + d * L * (t * (1 - 0.18 * t)) + Vector((0, 0, up * 1.5 * math.sin(t * 1.7) - (2.6 - up) * t * t * 1.15)))
        gm = g1 if k % 3 else g2
        for i in range(seg):
            t = (i + 0.5) / seg
            w = 0.72 * math.sin(PI * min(1, 0.12 + t * 0.9)) + 0.05
            for sd in (-1, 1):
                a0, a1 = mid[i], mid[i + 1]
                tip = a1 + (a1 - a0) * 0.75 + s_ * sd * w + Vector((0, 0, -w * 0.55))
                F.faces([a0, a1, tip], [(0, 1, 2)], gm, tone=1 + rp.uniform(-0.12, 0.12) + (0.08 if sd > 0 else 0))
                tip2 = a0 + (a1 - a0) * 0.9 + s_ * sd * w * 0.92 + Vector((0, 0, -w * 0.5))
                F.faces([a0, a0.lerp(a1, 0.5), tip2], [(0, 1, 2)], gm, tone=1 + rp.uniform(-0.12, 0.12))
    o_f = F.done()
    _PALM[kind] = (o_t.data, o_f.data, top)
    for o in (o_t, o_f):
        bpy.data.objects.remove(o)
    return _PALM[kind]


def palm(name, p, kind=0, s=1.0, yaw=0.0, sway=1.6):
    t, fr, top = palm_mesh(kind)
    r = link(bpy.data.objects.new(name, None))
    r.location, r.rotation_euler, r.scale = p, (0, 0, yaw), (s, s, s)
    a = link(bpy.data.objects.new(name + '_t', t))
    b = link(bpy.data.objects.new(name + '_f', fr))
    a.parent = r
    e = link(bpy.data.objects.new(name + '_p', None))            # the crown pivots at the trunk's top
    e.parent, e.location = r, top
    b.parent, b.location = e, -top
    if LIFE:
        ph = random.Random(name).uniform(0, 6)
        bake(e, 'rotation_euler', 1, FR2, [math.radians(sway) * math.sin(f / FPS * 1.5 + ph) for f in FR2], 'LINEAR')
        bake(e, 'rotation_euler', 2, FR2, [math.radians(sway * 1.3) * math.sin(f / FPS * 1.1 + 2 * ph) for f in FR2], 'LINEAR')
    return r


def tree(name, p, r=4.0, kind=0, hexc='#4c7040', trunk=True):
    """a broadleaf (mango, almond) or mangrove mass: lumped crowns with a dark belly on a trunk"""
    key = (kind, hexc)
    if key not in _TREE:
        rp = random.Random(40 + kind)
        bm = bmesh.new()
        lay = bm.loops.layers.float_color.new('tone')
        for k in range(9):
            q = Vector((rp.uniform(-0.75, 0.75), rp.uniform(-0.75, 0.75), 1.0 + rp.uniform(-0.15, 0.45)))
            res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rp.uniform(0.38, 0.62), matrix=Matrix.Translation(q) @ Matrix.Diagonal((1, 1, 0.72, 1)))
            for v in res['verts']:
                v.co += Vector((rp.uniform(-1, 1), rp.uniform(-1, 1), rp.uniform(-1, 1))) * 0.07
        for f in bm.faces:
            t = 0.50 + 0.50 * smooth((f.calc_center_median().z - 0.6) / 0.8) + rp.uniform(-0.08, 0.08)
            for l in f.loops:
                l[lay] = (t, t, t, 1)
        me = bpy.data.meshes.new(f'treeM{kind}')
        bm.to_mesh(me)
        bm.free()
        me.materials.append(toned(S('tr_leaf' + hexc, hexc, blot=0.08, facet=0.05)))
        _TREE[key] = me
    ob = link(bpy.data.objects.new(name, _TREE[key]))
    ob.location, ob.scale = p, (r, r, r)
    ob.rotation_euler = (0, 0, random.Random(name).uniform(0, 6.28))
    if trunk:
        cyl(name + '_tr', (p[0], p[1], p[2] - 0.5), r * 0.09, r * 1.0 + 0.5, S('pl_trunk2', '#7d705c', blot=0.12), n=7)
    return ob
