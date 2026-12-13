# The landings kit, part 2: land (ridges, the volcano), palms and trees, wood houses, cargo, ropes, boats, warships.
# exec'd by landing_kit.py.


# ================================================================== land
def zcol(m, stops, zmax, noise=0.0, nscale=0.006):
    """colour a surface by world height: stops = [(0..1, hex)]"""
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    g = _n(nt, 'ShaderNodeNewGeometry')
    s = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(g.outputs['Position'], s.inputs[0])
    z = s.outputs['Z']
    if noise:
        no = _n(nt, 'ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = nscale
        nt.links.new(g.outputs['Position'], no.inputs['Vector'])
        ad = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD')
        nt.links.new(no.outputs['Fac'], ad.inputs[0])
        ad.inputs[1].default_value = noise
        nt.links.new(z, ad.inputs[2])
        z = ad.outputs[0]
    mr = _n(nt, 'ShaderNodeMapRange')
    nt.links.new(z, mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value = 0.0, zmax
    nt.links.new(_ramp(nt, mr.outputs[0], [(p, srgb(h)) for p, h in stops]), b.inputs['Base Color'])
    return m


def ridge(name, crest, depth=600.0, hexes=('#5f7d55', '#46663f'), seed=1, rows=6, spur=0.16, k=None, foot=-4.0, away=(0, 1), amt=1.0):
    """a hand-drawn range: crest = [(x, y, z)] left to right; it falls toward the viewer (against `away`) in spurs and
    ravines; colour by height, the facets take the sun"""
    rp = random.Random(seed)
    cr = [Vector(p) for p in crest]
    fine = []
    for a, b in zip(cr, cr[1:]):
        n = max(2, int((b - a).length / (depth * 0.10)))
        for i in range(n):
            t = i / n
            q = a.lerp(b, t)
            q.z = lerp(a.z, b.z, smooth(t)) * (1 + rp.uniform(-0.035, 0.035))
            fine.append(q)
    fine.append(cr[-1])
    aw = Vector((away[0], away[1], 0)).normalized()
    side = Vector((aw.y, -aw.x, 0))
    bm = bmesh.new()
    G = [[bm.verts.new((c.x + aw.x * depth * 0.5, c.y + aw.y * depth * 0.5, foot)) for c in fine]]
    for j in range(rows + 1):
        v = j / rows
        row = []
        for i, c in enumerate(fine):
            h = c.z * (1 - v) ** 1.35
            sp = (1 if i % 4 in (0, 1) else -1) * spur * c.z * math.sin(PI * min(1, v * 1.15)) * (0.6 + 0.4 * math.sin(i * 1.7 + seed))
            p = c - aw * depth * v + side * rp.uniform(-0.015, 0.015) * depth
            z = foot if v == 1 else max(foot, h + sp * 0.6 + rp.uniform(-0.02, 0.02) * c.z * (1 if v > 0 else 0))
            row.append(bm.verts.new((p.x, p.y, z)))
        G.append(row)
    for a, b in zip(G, G[1:]):
        for i in range(len(a) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    zmax = max(c.z for c in cr)
    st = [(0.0, hexes[1]), (0.6, hexes[0])] + ([(0.95, hexes[2])] if len(hexes) > 2 else [])
    m = hazed(zcol(surf(name + '_m', hexes[0], blot=0.0, facet=0.0), st, zmax, zmax * 0.15, 0.012), k, amt)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm_ob(name, bm, m)


def volcano(name, c, R=2600.0, H=820.0, hexes=('#54704c', '#5d6f6a', '#7b7d80'), seed=3, k=None, crater=0.055, amt=1.0):
    """a hand-profiled cone: concave flanks, ribs and gullies, a notched crater"""
    rp = random.Random(seed)
    na = 44
    prof = [(0.004, 0.95), (crater * 0.8, 0.965), (crater, 1.0), (0.10, 0.90), (0.165, 0.76), (0.25, 0.585), (0.35, 0.42), (0.47, 0.28),
            (0.62, 0.155), (0.8, 0.06), (1.0, -0.01)]
    bm = bmesh.new()
    G = []
    for j, (r, h) in enumerate(prof):
        row = []
        for i in range(na):
            a = 2 * PI * i / na
            rib = (1 if i % 4 < 2 else -1) * (0.5 + 0.5 * math.sin(i * 2.3 + seed)) * 0.030 * math.sin(PI * min(1, r * 1.3))
            notch = -0.035 * max(0, math.cos(a - 4.2)) if j in (1, 2) else 0
            rr = R * r * (1 + (0.06 * math.sin(3 * a + seed) + 0.03 * math.sin(7 * a)) * min(1, r * 2)) * (1 + rp.uniform(-0.012, 0.012))
            row.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), H * max(-0.01, h + rib + notch))))
        G.append(row)
    for a, b in zip(G, G[1:]):
        for i in range(na):
            k_ = (i + 1) % na
            bm.faces.new((a[i], a[k_], b[k_], b[i]))
    m = surf(name + '_m', hexes[0], blot=0.0, facet=0.0)
    zcol(m, [(0.40, hexes[0]), (0.44, hexes[1]), (0.66, hexes[1]), (0.70, hexes[2])], H * 1.2, H * 0.28, 0.006)
    hazed(m, k, amt)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = bm_ob(name, bm, m)
    ob.location = c
    return ob


# ================================================================== palms, trees, plants
_PALM = {}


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


_TREE = {}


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


def plants(name, pts, seed=1, hexc='#5d7d42', big=1.0):
    """ground tufts and broad leaves, batched"""
    rp = random.Random(seed)
    B = Batch(name, seed, 0.2)
    m = S('gr_tuft' + hexc, hexc, blot=0.05)
    for p in pts:
        p = Vector(p)
        for k in range(rp.randint(5, 9)):
            a = rp.uniform(0, 6.28)
            L = rp.uniform(0.3, 0.9) * big
            d = Vector((math.cos(a), math.sin(a), 0))
            s_ = Vector((-d.y, d.x, 0)) * 0.08 * big
            B.faces([p - s_ * 0.4, p + s_ * 0.4, p + d * L * 0.45 + Vector((0, 0, L * 0.8)) + s_, p + d * L + Vector((0, 0, L * 0.55)), p + d * L * 0.45 + Vector((0, 0, L * 0.8)) - s_],
                    [(0, 1, 2, 3, 4)], m)
    return B.done()


# ================================================================== a wood house
def wood_house(name, c, yaw, rp, w=9.0, d=7.0, storeys=1, wall='#b58f63', roof='#9c9a94', trim='#e3d8bf', z0=0.6, gallery=True, shut='#4d6f63',
               rust=True, lamps=None):
    """a Caribbean / Pacific-coast wood house: board walls, a post gallery on the front (local -y), shutters, a corrugated
    hip or gable roof with rusted sheets. Returns the root. lamps (a list) gets (root, window points) for dusk"""
    e = link(bpy.data.objects.new(name, None))
    e.location, e.rotation_euler = c, (0, 0, yaw)
    B = Batch(name + '_b', rp.random(), 0.09)
    W_ = S('hw' + wall, wall, blot=0.16, streak=0.22, facet=0.04)
    R_ = S('hr' + roof, roof, blot=0.2, facet=0.05)
    T_ = S('ht' + trim, trim, blot=0.10, streak=0.12)
    D_, SH = S('h_dark', '#26262a', blot=0.05), S('hs' + shut, shut, blot=0.12, streak=0.15)
    RU = S('h_rust', '#9a5f3c', blot=0.25)
    fh = 3.1
    H = z0 + fh * storeys
    nq = int(w / 2.2)
    for i in range(nq + 1):                                              # short piers
        for y in (-d / 2 + 0.2, d / 2 - 0.2):
            B.box((-w / 2 + 0.2 + i * (w - 0.4) / nq, y, z0 / 2), (0.3, 0.3, z0), T_, tone=0.7)
    B.box((0, 0, z0 + fh * storeys / 2), (w, d, fh * storeys), W_, tone=1.0)
    nb = int(w / 0.42)                                                   # battens: the board rhythm
    for i in range(nb):
        B.box((-w / 2 + (i + 0.5) * w / nb, -d / 2 - 0.02, z0 + fh * storeys / 2), (0.05, 0.05, fh * storeys), W_, tone=0.80)
    for s in (-1, 1):
        for i in range(int(d / 0.5)):
            B.box((s * (w / 2 + 0.02), -d / 2 + (i + 0.5) * 0.5, z0 + fh * storeys / 2), (0.05, 0.05, fh * storeys), W_, tone=0.80)
    no = max(2, int(w / 2.3))
    wins = []
    for st in range(storeys):
        zf = z0 + st * fh
        B.box((0, -d / 2 - 0.03, zf + 0.05), (w + 0.1, 0.08, 0.16), T_)
        for i in range(no):
            x = -w / 2 + (i + 0.5) * w / no
            B.box((x, -d / 2 - 0.04, zf + 1.22), (1.0, 0.08, 2.1), D_, tone=1.0)
            wins.append((x, -d / 2 - 0.10, zf + 1.22))
            for s in (-1, 1):
                a = rp.choice((0.0, 0.0, 0.9))
                B.box((x + s * (0.5 + 0.23 * (1 if a == 0 else 0.7)), -d / 2 - 0.09 - 0.15 * a, zf + 1.22), (0.46, 0.05, 2.05), SH, rot=s * a)
                if a == 0:
                    for q in range(5):
                        B.box((x + s * 0.73, -d / 2 - 0.125, zf + 0.5 + q * 0.36), (0.38, 0.02, 0.04), SH, tone=0.72)
            B.box((x, -d / 2 - 0.06, zf + 2.36), (1.2, 0.1, 0.14), T_)
        for s in (-1, 1):
            for i in range(2):
                y = -d / 4 + i * d / 2
                B.box((s * (w / 2 + 0.04), y, zf + 1.4), (0.08, 0.9, 1.5), SH)
                B.box((s * (w / 2 + 0.05), y, zf + 2.2), (0.1, 1.1, 0.1), T_)
    g = 2.0
    o = 0.45
    if gallery:
        for st in range(storeys):
            zf = z0 + st * fh
            B.box((0, -d / 2 - g / 2, zf - 0.05), (w + 0.3, g, 0.14), T_, tone=0.8)
            for i in range(no + 1):
                x = -w / 2 + i * w / no
                B.box((x, -d / 2 - g + 0.1, zf + fh / 2 - 0.1), (0.14, 0.14, fh - 0.1), T_)
                for s in (-1, 1):                                        # brackets
                    if -w / 2 <= x + s * 0.4 <= w / 2:
                        B.box((x + s * 0.28, -d / 2 - g + 0.1, zf + fh - 0.42), (0.07, 0.06, 0.6), T_, rot=Matrix.Rotation(s * 0.8, 4, 'Y'))
            if st or z0 > 0.4:
                B.box((0, -d / 2 - g + 0.1, zf + 0.95), (w, 0.08, 0.08), T_)
                for i in range(int(w / 0.32)):
                    B.box((-w / 2 + 0.16 + 0.32 * i, -d / 2 - g + 0.1, zf + 0.5), (0.05, 0.05, 0.88), T_)
        z = H + 0.12                                                     # the lean-to roof of the gallery
        B.faces([(-w / 2 - 0.4, -d / 2 - g - 0.35, z - 0.55), (w / 2 + 0.4, -d / 2 - g - 0.35, z - 0.55), (w / 2 + 0.4, -d / 2 + 0.1, z + 0.1), (-w / 2 - 0.4, -d / 2 + 0.1, z + 0.1)], [(0, 1, 2, 3)], R_, tone=0.95)
    rh = d * 0.30
    hip = rp.random() < 0.5
    rx = w / 2 - d * 0.42 if hip else w / 2 + o
    A = [(-w / 2 - o, -d / 2 - o, H), (w / 2 + o, -d / 2 - o, H), (w / 2 + o, d / 2 + o, H), (-w / 2 - o, d / 2 + o, H), (-rx, 0, H + rh), (rx, 0, H + rh)]
    B.faces(A, [(0, 1, 5, 4)], R_, tone=1.06)
    B.faces(A, [(2, 3, 4, 5)], R_, tone=0.92)
    B.faces(A, [(1, 2, 5)], R_ if hip else W_, tone=1.0)
    B.faces(A, [(3, 0, 4)], R_ if hip else W_, tone=0.9)
    nr = int((w + 2 * o) / 0.45)
    for i in range(nr):                                                  # corrugation seams, some sheets rusted
        x = -w / 2 - o + (i + 0.5) * (w + 2 * o) / nr
        t = max(0.0, (abs(x) - rx) / max(0.01, w / 2 + o - rx)) if hip else 0.0
        y1, z1 = lerp(0, -d / 2 - o, t), lerp(H + rh, H, t)
        B.faces([(x - 0.03, -d / 2 - o, H + 0.03), (x + 0.03, -d / 2 - o, H + 0.03), (x + 0.03, y1, z1 + 0.03), (x - 0.03, y1, z1 + 0.03)], [(0, 1, 2, 3)], R_, tone=0.74)
        if rust and rp.random() < 0.16:
            q = rp.uniform(0.3, 0.8)
            B.faces([(x, -d / 2 - o, H + 0.02), (x + 0.42, -d / 2 - o, H + 0.02), (x + 0.42, lerp(-d / 2 - o, y1, q), lerp(H, z1, q) + 0.02), (x, lerp(-d / 2 - o, y1, q), lerp(H, z1, q) + 0.02)], [(0, 1, 2, 3)], RU)
    B.done(e)
    if lamps is not None:
        lamps.append((e, wins))
    return e


# ================================================================== cargo, ropes, pier furniture
def cargo(B, c, kind, rp, yaw=0.0, n=3):
    """stacked goods into a Batch: 'sacks', 'logs', 'crates', 'barrels'"""
    c = Vector(c)
    R_ = Matrix.Rotation(yaw, 4, 'Z')
    if kind == 'sacks':
        m = S('cg_sack', '#c2a273', blot=0.2, facet=0.10)
        for lv in range(n):
            q_ = 4 - min(lv, 2)
            for i in range(q_):
                for j in range(2):
                    p = c + R_ @ Vector(((i - (q_ - 1) / 2) * 0.62 + rp.uniform(-0.04, 0.04), (j - 0.5) * 0.82, 0.14 + lv * 0.26))
                    Y = R_ @ Matrix.Rotation(rp.uniform(-0.12, 0.12), 4, 'Z')
                    pts, fs = [], []
                    for u, w_, h_ in ((-0.5, 0.10, 0.05), (-0.36, 0.28, 0.13), (0, 0.31, 0.15), (0.36, 0.28, 0.13), (0.5, 0.10, 0.05)):
                        for a in range(6):
                            t = 2 * PI * a / 6 + 0.5
                            pts.append(p + Y @ Vector((w_ * math.cos(t), u * 0.86, h_ * math.sin(t))))
                    for q in range(4):
                        fs += [(q * 6 + a, q * 6 + (a + 1) % 6, q * 6 + 6 + (a + 1) % 6, q * 6 + 6 + a) for a in range(6)]
                    B.faces(pts, fs + [tuple(range(6)), tuple(range(24, 30))], m)
    elif kind == 'logs':
        m, m2 = S('cg_log', '#6d4a34', blot=0.2), S('cg_logend', '#c48f5e', blot=0.1)
        for lv in range(n):
            for i in range(4 - lv):
                o = R_ @ Vector(((i - (3 - lv) / 2) * 0.55, 0, 0.27 + lv * 0.47))
                a, b = c + o + R_ @ Vector((0, -1.9 + rp.uniform(-0.2, 0.2), 0)), c + o + R_ @ Vector((0, 1.9 + rp.uniform(-0.2, 0.2), 0))
                B.rod(a, b, 0.26, m, n=8)
                dv = (b - a).normalized()
                for p, s in ((a, -1), (b, 1)):
                    B.rod(p + dv * s * 0.005, p + dv * s * 0.02, 0.23, m2, n=8)
    elif kind == 'crates':
        m, m2 = S('cg_crate', '#a8835a', blot=0.15), S('cg_crate_d', '#7d5d3f', blot=0.15)
        for lv in range(n):
            for i in range(max(1, 3 - lv)):
                s = rp.uniform(0.7, 0.95)
                p = c + R_ @ Vector(((i - (2 - lv) / 2) * 1.02, rp.uniform(-0.1, 0.1), 0.42 + lv * 0.84))
                Y = R_ @ Matrix.Rotation(rp.uniform(-0.1, 0.1), 4, 'Z')
                B.box(p, (0.92, s, 0.82), m, rot=Y)
                for z in (-0.34, 0.34):
                    B.box(p + Vector((0, 0, z)), (0.97, s + 0.05, 0.12), m2, rot=Y)
                for x in (-0.42, 0.42):
                    B.box(p + Y @ Vector((x, 0, 0)), (0.11, s + 0.05, 0.82), m2, rot=Y)
    elif kind == 'barrels':
        m, m2 = S('cg_brl', '#8a6241', blot=0.15), S('cg_hoop', '#3b3a38')
        for i in range(n):
            p = c + R_ @ Vector(((i % 3 - 1) * 0.72, (i // 3) * 0.7, 0))
            for z0_, z1_, r0, r1 in ((0, 0.28, 0.26, 0.32), (0.28, 0.62, 0.32, 0.32), (0.62, 0.9, 0.32, 0.26)):
                B.rod(p + Vector((0, 0, z0_)), p + Vector((0, 0, z1_)), r0, m, n=12, r2=r1)
            for z in (0.06, 0.28, 0.62, 0.82):
                B.rod(p + Vector((0, 0, z)), p + Vector((0, 0, z + 0.05)), 0.33 if 0.2 < z < 0.7 else 0.295, m2, n=12)


def bollard(B, p):
    p = Vector(p)
    m = S('ir_bol', '#34363a', blot=0.15, spec=0.2)
    B.rod(p, p + Vector((0, 0, 0.42)), 0.15, m, n=10)
    B.rod(p + Vector((0, 0, 0.42)), p + Vector((0, 0, 0.52)), 0.23, m, n=10)


def rope_m():
    return S('rope_m', '#b79d6e', blot=0.15)


def coil(B, p, r=0.42, turns=4):
    p = Vector(p)
    for k in range(turns):
        rr = r * (1 - 0.06 * k)
        n, q, t = 24, 6, 0.042
        V_ = [p + Vector(((rr + t * math.cos(2 * PI * j / q)) * math.cos(2 * PI * i / n), (rr + t * math.cos(2 * PI * j / q)) * math.sin(2 * PI * i / n), t + 0.078 * k + t * math.sin(2 * PI * j / q)))
              for i in range(n) for j in range(q)]
        B.faces(V_, [(i * q + j, (i + 1) % n * q + j, (i + 1) % n * q + (j + 1) % q, i * q + (j + 1) % q) for i in range(n) for j in range(q)], rope_m(), tone=0.80 + 0.10 * (k % 2))


def rope(name, a, b, sag=0.3, r=0.02, m=None, n=12):
    B = Batch(name, 1, 0.0)
    a, b = Vector(a), Vector(b)

    def at(t):
        return a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
    for i in range(n):
        B.rod(at(i / n), at((i + 1) / n), r, m or rope_m(), n=5, caps=False)
    return B.done()


def live_rope(name, fa, fb, sag=0.3, r=0.02, m=None, n=8):
    """a rope between two moving points: n straight links re-aimed every frame (sag a number or a function of f)"""
    for i in range(n):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=5, radius1=r, radius2=r, depth=1.0)
        bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=bm.verts)
        ob = bm_ob(f'{name}_{i}', bm, m or rope_m())
        L, R_, S_, prev = [], [], [], None
        for f in range(N):
            a, b = Vector(fa(f)), Vector(fb(f))
            sg = sag(f) if callable(sag) else sag
            q = [a.lerp(b, t) - Vector((0, 0, sg * 4 * t * (1 - t))) for t in (i / n, (i + 1) / n)]
            e = (q[1] - q[0]).to_track_quat('Z', 'Y').to_euler()
            if prev is not None:
                e.make_compatible(prev)
            prev = e.copy()
            L.append(tuple(q[0]))
            R_.append(tuple(e))
            S_.append((1, 1, (q[1] - q[0]).length * 1.02))
        bake_vec(ob, 'location', range(N), L, interp='LINEAR')
        bake_vec(ob, 'rotation_euler', range(N), R_, interp='LINEAR')
        bake_vec(ob, 'scale', range(N), S_, interp='LINEAR')


# ================================================================== boats
class Boat:
    """a floating thing on a path: at(f) -> (x, y, yaw); its own bob, roll and pitch; riders are cards fixed to it.
    Forward is +Y (yaw 0 = north, + = to port). mat(f) = its world matrix; kicks add a rock when a man steps off"""

    def __init__(self, name, at, seed=1, amp=0.07, roll=1.6, pitch=0.9, z=0.0):
        self.name, self.at, self.z = name, at, z
        self.amp, self.roll, self.pitch, self.ph = amp, roll, pitch, random.Random(seed).uniform(0, 6)
        self.kicks = []
        self.root = link(bpy.data.objects.new(name, None))
        self.path = link(bpy.data.objects.new(name + '_path', None))     # level on the water (for the wake)

    def mat(self, f):
        f = min(max(f, 0), N - 1)
        x, y, yaw = self.at(f)
        t = f / FPS
        L = 1.0 if LIFE else 0.0
        r = math.radians(self.roll) * math.sin(t * 1.45 + self.ph) * L
        p = math.radians(self.pitch) * math.sin(t * 1.15 + 2 * self.ph) * L
        z = self.z + swell(f, (x, y), self.amp)
        for f0, dz, dr in self.kicks:
            if f >= f0:
                u = (f - f0) / FPS
                d = math.exp(-u * 2.2) * smooth(u * 6)
                z += dz * d * math.cos(u * 6.5)
                p += math.radians(dr) * d * math.sin(u * 6.5)
        return Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(p, 4, 'X') @ Matrix.Rotation(r, 4, 'Y')

    def pt(self, f, local):
        return self.mat(f) @ Vector(local)

    def bake(self):
        locs, rots, pl, pr, prev = [], [], [], [], None
        for f in range(N):
            m = self.mat(f)
            e = m.to_euler()
            if prev is not None:
                e.make_compatible(prev)
            prev = e.copy()
            locs.append(tuple(m.translation))
            rots.append(tuple(e))
            x, y, yaw = self.at(f)
            pl.append((x, y, self.z))
            pr.append((0, 0, yaw))
        bake_vec(self.root, 'location', range(N), locs, interp='LINEAR')
        bake_vec(self.root, 'rotation_euler', range(N), rots, interp='LINEAR')
        bake_vec(self.path, 'location', range(N), pl, interp='LINEAR')
        bake_vec(self.path, 'rotation_euler', range(N), pr, interp='LINEAR')
        return self


WB = dict(L=8.6, B=2.15, floor=0.16, seat=0.46)                  # the pulling whaleboat
WB_T = (-2.5, -1.55, -0.6, 0.35, 1.3, 2.25)                       # its thwarts


def wb_half(u):
    return WB['B'] / 2 * max(0.0, 1 - abs(u) ** 2.5) ** 0.72


def whaleboat(name, boat, hull='#e7e2d2', oars='shipped', seed=1, trim='#7a5236'):
    """a Navy pulling whaleboat, double-ended: clinker strakes, a dark rubbing strake, an inside with thwarts and bottom
    boards, oars laid along the thwarts ('shipped') or none. Built on boat.root (forward +Y, waterline z 0)"""
    rp = random.Random(seed)
    L = WB['L']
    B = Batch(name + '_hull', seed, 0.05)
    Hm = S('wb_hull' + hull, hull, blot=0.10, streak=0.15, spec=0.15, rough=0.6)
    In, Tr, Bt = S('wb_in', '#a78558', blot=0.15), S('wb_trim' + trim, trim, blot=0.12), S('wb_boot', '#7c3b30', blot=0.1)
    n = 22
    lev = [(-0.30, 0.02), (-0.16, 0.48), (0.04, 0.74), (0.22, 0.88), (0.42, 0.96), (0.60, 1.0), (0.76, 1.0)]
    K = len(lev) - 1

    def pt(u, k, s, inset=0.0):
        z, w = lev[k]
        return Vector((s * max(0.012, wb_half(u) * w - inset), u * L / 2 * (0.90 + 0.10 * k / K), z + 0.34 * abs(u) ** 2.4 * k / K))
    us = [-1 + 2 * i / n for i in range(n + 1)]
    up = Vector((0, 0, 0.045))
    for s in (-1, 1):
        for k in range(K):
            lp = Vector((s * (0.018 if k > 1 else 0.0), 0, 0))
            for a, b in zip(us, us[1:]):
                B.faces([pt(a, k, s) + lp, pt(b, k, s) + lp, pt(b, k + 1, s), pt(a, k + 1, s)], [(0, 1, 2, 3)], Bt if lev[k + 1][0] < 0.05 else Hm, tone=1.0 - 0.045 * (k % 2))
                if k >= 2:
                    B.faces([pt(a, k, s, 0.05), pt(b, k, s, 0.05), pt(b, k + 1, s, 0.05), pt(a, k + 1, s, 0.05)], [(3, 2, 1, 0)], In, tone=0.82 + 0.05 * (k % 2))
        o = Vector((s * 0.035, 0, 0))
        for a, b in zip(us, us[1:]):                                     # the gunwale and the rubbing strake
            p0, p1 = pt(a, K, s), pt(b, K, s)
            B.faces([p0 + o, p1 + o, p1 - o * 1.6, p0 - o * 1.6, p0 + o + up, p1 + o + up, p1 - o * 1.6 + up, p0 - o * 1.6 + up], [(4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)], Tr)
            q0, q1 = pt(a, K - 1, s) + o * 0.8, pt(b, K - 1, s) + o * 0.8
            B.faces([q0, q1, q1 + up * 1.3, q0 + up * 1.3], [(0, 1, 2, 3)], Tr)
        B.box((0, s * L / 2 * 0.985, 0.55), (0.09, 0.12, 1.25), Tr)      # stem and stern posts
    for i in range(5):                                                   # bottom boards
        B.box(((i - 2) * 0.24, 0, WB['floor'] - 0.02), (0.22, L * 0.74, 0.03), In, tone=0.7 + 0.06 * (i % 2))
    for y in WB_T:
        B.box((0, y, WB['seat']), (2 * wb_half(y / (L / 2)) * 0.96 - 0.1, 0.24, 0.045), In, tone=1.08)
        B.box((0, y, WB['seat'] - 0.15), (0.06, 0.08, 0.26), In, tone=0.8)
    for y in (-3.55, 3.5):
        B.box((0, y, WB['seat'] + 0.08), (2 * wb_half(y / (L / 2)) * 0.95, 0.62, 0.04), In)
    if oars == 'shipped':
        O = S('wb_oar', '#c9a673', blot=0.1)
        for x in (-0.62, -0.55, -0.48, 0.48, 0.55, 0.62):
            y = rp.uniform(-0.3, 0.3)
            B.rod((x, y - 1.9, 0.53), (x, y + 1.2, 0.54), 0.028, O, n=6)
            B.box((x, y + 1.5, 0.54), (0.12, 0.75, 0.025), O)
    return B.done(boat.root)


def launch_boat(name, boat, hull='grey', smoke=True, smoke_k=1.0):
    """the kit's 40-foot steam launch on a Boat path (the kit's forward is +X: turned to +Y). Returns its info dict"""
    r = VK['launch'](name + '_vk', crew=0, smoke=0, flags=True, hull='hull_grey' if hull == 'grey' else 'white', wear=0.5)
    r.parent = boat.root
    r.rotation_euler = (0, 0, PI / 2)
    vk = VK['info'](r)
    ship_haze(r)
    tp = vk['funnel_tops'][0]
    if smoke:
        w = LIGHT.get('wind', (2.0, 0.6))
        puffs(name + 'smk', lambda f: boat.pt(f, (-tp[1], tp[0], tp[2])), n=12, period=64, rise=3.2 * smoke_k, wind=w, r0=0.16, r1=1.3 * smoke_k, alpha=0.5, seed=hsh(name) & 99)
    return vk


def launch_pt(p):
    """a point of the launch's own space (+X forward) in boat space (+Y forward)"""
    return Vector((-p[1], p[0], p[2]))


# ================================================================== ships
def ship_haze(root, k=None, amt=1.0):
    seen = set()

    def walk(o):
        if o.type == 'MESH':
            for s in o.material_slots:
                if s.material and s.material.name not in seen:
                    seen.add(s.material.name)
                    hazed(s.material, k, amt)
        for c in o.children:
            walk(c)
    walk(root)
    return root


def cage_mast(P, x, z0, z1, r0, r1, key='mast', n=14, w=0.2, topw=1.5):
    """a lattice (cage) mast: two crossing families of straight rods on a hyperboloid, hoops, a top platform"""
    tw = 2 * PI * 0.30
    for i in range(n):
        a = 2 * PI * i / n
        for s in (-1, 1):
            P.rod((x + r0 * math.cos(a), r0 * math.sin(a), z0), (x + r1 * math.cos(a + s * tw), r1 * math.sin(a + s * tw), z1), w, key, n=3)
    for q in range(1, 7):
        t = q / 7
        rr = Vector((r0, 0)).lerp(Vector((r1 * math.cos(tw), r1 * math.sin(tw))), t).length
        z = lerp(z0, z1, t)
        for i in range(12):
            b0, b1 = 2 * PI * i / 12, 2 * PI * (i + 1) / 12
            P.rod((x + rr * math.cos(b0), rr * math.sin(b0), z), (x + rr * math.cos(b1), rr * math.sin(b1), z), w * 0.7, key, n=3)
    P.cyl((x, 0, z1), (x, 0, z1 + 0.4), r1 * topw, key, n=10)
    P.cyl((x, 0, z1 + 0.4), (x, 0, z1 + 1.5), r1 * topw * 0.84, key, n=10, key_cap='dark')
    P.cyl((x, 0, z1 + 1.5), (x, 0, z1 + 11), 0.18, key, n=5, r2=0.08)
    P.cyl((x, -2.6, z1 + 6), (x, 2.6, z1 + 6), 0.09, key, n=4)


def _warship(name, kind, loc, yaw, wind=(-1.0, 0.12), train=0.0, detail=1, flags=True, cage_w=0.2):
    """the two big grey ships of 1914-15, built with the vehicle kit's parts (forward +X, waterline z 0).
    'florida': dreadnought, 159 m, two cage masts with two funnels between, five twin 12-inch turrets (2 fore, 3 aft).
    'washington': armoured cruiser, 154 m, four tall funnels, a cage mast forward, a pole mast aft, twin 10-inch turrets"""
    Part, Hull = VK['Part'], VK['Hull']
    mats = VK['Mats'](name, 0.4, VK['_scheme']('grey', {}))
    root = VK['_root'](name, loc, yaw, kind, mats)
    fl = kind == 'florida'
    L, Bm, D = (159.0, 26.9, 6.2) if fl else (153.8, 22.2, 6.6)
    H = Hull(L, Bm, D, 8.0, VK['WARSHIP_LV'], eb=0.36, es=0.27, sheer=(1.6, 0.3), n=34)
    Ph, P = Part(name + '_hull', mats, root), Part(name + '_body', mats, root)
    H.build(Ph)
    H.strake(Ph, -50, 48, 1.4, 0.14, 'boot_black', out=0.07)

    def hs(x, z, s):
        return Vector((x, s * H.side(x, z), z))
    Z1 = D + 2.5
    tur = []
    mm = None
    if fl:
        H.block(P, -14, 30, D, Z1, 'citadel', inset=2.2, key_top='deck', wmax=9.5)
        tops = [VK['funnel'](P, x, Z1, 23.5, 2.5, 'funnel', casing=1.6, key_casing='upper', ribs=3) for x in (12.0, -3.0)]
        cage_mast(P, 23.5, Z1, 34.0, 3.6, 1.7, w=cage_w)
        cage_mast(P, -11.5, Z1, 34.0, 3.6, 1.7, w=cage_w)
        P.cyl((30.0, 0, Z1), (30.0, 0, Z1 + 3.2), 2.1, 'citadel', n=12)
        P.box((26.5, 0, Z1 + 2.9), (5.5, 14.0, 0.18), 'deck')
        P.box((27.3, 0, Z1 + 4.0), (3.2, 5.0, 2.2), 'upper')
        VK['windows'](P, -2.2, 2.2, 28.93, Z1 + 4.4, 6, 0.5, 0.6, axis='y')
        guns = [(52.0, 0.0, D + 0.9), (41.0, 0.0, D + 3.2), (-27.0, PI, D + 3.2), (-41.5, PI, D + 0.9), (-54.0, PI, D + 0.9)]
        for i, (x, a, z) in enumerate(guns):
            if z > D + 2:
                P.cyl((x, 0, D), (x, 0, z), 4.0, 'citadel', n=14)
            tur.append(VK['turret'](f'{name}_t{i}', mats, root, (x, 0, z), a + math.radians(train) * (1 if a == 0 else -1), (9.8, 8.2, 2.6), 0.305, 10.2, 1.25).name)
        cas, boats = (34.0, 26.0, 18.0, 10.0, 2.0, -6.0, -14.0, -21.0), (4.0, -2.0)
    else:
        H.block(P, -36, 36, D, Z1, 'citadel', inset=1.6, key_top='deck', wmax=8.6)
        tops = [VK['funnel'](P, x, Z1, 28.5, 1.95, 'funnel', casing=1.8, key_casing='upper', ribs=3) for x in (19.5, 8.0, -3.5, -15.0)]
        cage_mast(P, 29.0, Z1, 35.0, 3.3, 1.5, w=cage_w)
        mm = VK['mast'](P, -27.5, Z1, 45.0, 0.55, 'mast', tops=[(24.0, 1.9, 1.1)], yards=[(35.0, 4.6)])
        P.box((31.5, 0, Z1 + 2.7), (5.5, 14.0, 0.18), 'deck')
        P.box((32.5, 0, Z1 + 3.9), (3.2, 4.8, 2.2), 'upper')
        P.cyl((36.5, 0, Z1), (36.5, 0, Z1 + 2.8), 1.9, 'citadel', n=12)
        for i, (x, a) in enumerate(((48.0, 0.0), (-46.0, PI))):
            tur.append(VK['turret'](f'{name}_t{i}', mats, root, (x, 0, D + 0.9), a, (9.0, 7.2, 2.5), 0.25, 10.0, 1.15).name)
        cas, boats = (32.0, 22.0, 12.0, 2.0, -8.0, -18.0, -28.0), (14.0, 2.0, -9.5)
    for s in (1, -1):
        for x in cas:
            VK['casemate'](Ph, hs(x, 4.1, s), H.yaw(x, 4.1, s), ang=0.25 if x > 0 else -0.25, blen=5.0, cal=0.14, w=1.8, h=1.3)
        for x in boats:
            VK['boat'](P, (x, s * 7.0, Z1 + 1.2), 9.2)
        if detail:
            H.ports(Ph, [i * 3.1 - 66 for i in range(43)], 2.7, 0.17)
            VK['rail'](P, H.edge(-72, 72, 3.2, s), 1.05)
            VK['davits'](P, boats[0] - 4, boats[0] + 4, 7.6, Z1, 3.6, 1.0, 'vent', s=s)
        for x in (tops[0][0] + 4.2, tops[-1][0] - 4.4):
            VK['cowl'](P, (x, s * 3.6, Z1), 4.6, 0.6, yaw=0.25 * s)
        nrm = H.yaw(L / 2 - 8, 4.6, s)
        Ph.disc(hs(L / 2 - 8, 4.6, s) + nrm * 0.05, 0.42, nrm, 'dark', n=8, oval=0.7)
        VK['anchor'](Ph, (L / 2 - 11.5, s * (H.side(L / 2 - 11.5, 4.2) + 0.05), 3.3), s, size=1.7)
        P.cyl((16, s * Bm / 2 * 0.95, D - 0.8), (18, s * (Bm / 2 + 13), D - 0.3), 0.14, 'mast', n=5)     # the boat boom
    stem = Vector((H.ends(H.top)[1] - 0.3, 0, D + 1.6))
    stern = Vector((H.ends(H.top)[0] + 0.5, 0, D + 0.3))
    P.rod(stem, stem + Vector((0.4, 0, 4.0)), 0.12, 'mast')
    P.rod(stern, stern + Vector((-1.6, 0, 6.2)), 0.14, 'mast')
    if mm:
        VK['rig'](P, Vector((29, 0, 44)), stem, w=0.09)
        VK['rig'](P, mm(43.0), Vector((29, 0, 44)), w=0.07)
        VK['rig'](P, mm(43.0), stern, w=0.09)
    Ph.finish()
    P.finish()
    vk = dict(length=L, beam=Bm, deck_z=D, funnel_tops=[list(t) for t in tops], turrets=tur, hull=Ph.ob.name, body=P.ob.name)
    return VK['_ship_done'](root, vk, mats, 0, tops, wind, 1.9, 70.0, flags, [('ensign', tuple(stern + Vector((-1.55, 0, 6.1))), 5.2, 'us', 48)])


def florida(name, loc, yaw, **kw):
    return _warship(name, 'florida', loc, yaw, **kw)


def washington(name, loc, yaw, **kw):
    return _warship(name, 'washington', loc, yaw, **kw)


def collier(name, loc, yaw, flags=True):
    """a Navy collier (the Justin's kind): a long low hull, machinery and one thin funnel aft of midships, kingposts with
    coaling booms, two pole masts"""
    Part, Hull = VK['Part'], VK['Hull']
    mats = VK['Mats'](name, 0.7, VK['_scheme']('grey', {}))
    root = VK['_root'](name, loc, yaw, 'collier', mats)
    H = Hull(118.0, 15.5, 5.4, 6.5, VK['WARSHIP_LV'], eb=0.30, es=0.26, sheer=(2.2, 1.2), n=28)
    Ph, P = Part(name + '_hull', mats, root), Part(name + '_body', mats, root)
    H.build(Ph)
    D = H.D
    H.block(P, 45, 57, D, D + 2.6, 'citadel', inset=0.3, key_top='deck', zfun=lambda x: H.deck_z(x) + 2.2)
    H.block(P, -57, -46, D, D + 2.4, 'citadel', inset=0.3, key_top='deck')
    P.box((-18, 0, D + 1.5), (20, 10.5, 3.0), 'upper')
    P.box((-18, 0, D + 3.9), (13, 8.0, 1.9), 'upper')
    P.box((6, 0, D + 2.0), (9, 11, 4.0), 'upper')
    P.box((7, 0, D + 5.2), (6, 8, 2.4), 'upper')
    VK['windows'](P, -3.5, 3.5, 10.06, D + 5.6, 6, 0.6, 0.7, axis='y')
    top = VK['funnel'](P, -19.0, D + 4.8, 22.5, 1.35, 'funnel', ribs=2)
    for x in (39, 27, 15.5, -33):
        for s in (1, -1):
            P.cyl((x, s * 5.0, D), (x, s * 5.0, D + 13.5), 0.34, 'mast', n=6, r2=0.24)
            for d in (-1, 1):
                P.cyl((x, s * 5.0, D + 1.6), (x + d * 8.5, s * 3.4, D + 11.5), 0.16, 'mast', n=5)
                VK['rig'](P, (x, s * 5.0, D + 13.4), (x + d * 8.5, s * 3.4, D + 11.5), w=0.06)
        P.cyl((x, -5, D + 13.2), (x, 5, D + 13.2), 0.2, 'mast', n=5)
        P.box((x - 5.5, 0, D + 0.45), (6.5, 7.0, 0.9), 'dark')
    for x, z in ((33, 30), (-38, 28)):
        P.cyl((x, 0, D), (x, 0, z), 0.36, 'mast', n=6, r2=0.12)
    VK['rig'](P, (33, 0, 29.5), (57, 0, D + 4), w=0.07)
    VK['rig'](P, (33, 0, 29.5), (-38, 0, 27.5), w=0.06)
    for s in (1, -1):
        VK['boat'](P, (-12, s * 5.6, D + 3.2), 8.0)
        H.ports(Ph, [i * 4.0 - 54 for i in range(28)], 3.3, 0.18)
    Ph.finish()
    P.finish()
    stern = Vector((H.ends(H.top)[0] + 0.5, 0, D + 2.4))
    vk = dict(length=118.0, beam=15.5, deck_z=D, funnel_tops=[list(top)], hull=Ph.ob.name, body=P.ob.name)
    return VK['_ship_done'](root, vk, mats, 0, [top], (-1, 0.1), 1.4, 50.0, flags, [('ensign', tuple(stern + Vector((0, 0, 5.0))), 4.0, 'us', 48)])


def ship_smoke(name, root, n=10, period=200, rise=26, wind=(40, 12), r0=1.6, r1=8.5, alpha=0.42, cols=('#4c4b4c', '#66635f', '#86807a'), only=None):
    bpy.context.view_layer.update()
    for i, t in enumerate(VK['info'](root)['funnel_tops']):
        if only is not None and i not in only:
            continue
        p = Vector(VK['world_pt'](root, t))
        puffs(f'{name}{i}', lambda f, p=p: p, n=n, period=period, rise=rise, wind=wind, r0=r0, r1=r1, alpha=alpha, cols=cols, phase=0.37 * i, seed=11 + i)
