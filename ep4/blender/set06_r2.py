# SET 6 round r2 (Dec 12, 2026): exec'd by set06_locks.py just before its common build. Overrides the light numbers, the
# concrete, the ground / jungle / sky, both towing locomotives (set06_mules.py, rebuilt from photographs, see
# NOTES_set06.md) and stages every shot again (set06_shots2.py: shot2_s06_xx). Drawn clouds, palms, puffs: set06_kit.py
# (copies of the landings kit).
exec(compile(open(os.path.join(HERE, 'set06_kit.py'), encoding='utf-8').read(), 'set06_kit.py', 'exec'), globals())
T99 = ERA == '1999'
LIGHT.update({
    '1914': dict(zen='#5b96b3', hor='#dfe2cc', glow_k=0.3, haze='#bccdc4', hk=1500.0, e=4.5, amb=0.48,
                 cloud=('#8ba5ad', '#d5d8c6', '#f1e8cf'), cfar=('#9db7b8', '#c3d3ca', '#dfe3d2'), frond=('#4c7439', '#2f5430')),
    'pm': dict(cloud=('#a88f92', '#e0b98c', '#f7dba8'), cfar=('#c3a58f', '#dfbd90', '#efcf9d'), frond=('#4d6a33', '#33502c')),
    '1999': dict(zen='#2f74a8', hor='#c5d8d6', haze='#b4cacb', hk=1500.0, glow_k=0.2, e=4.3, amb=0.46,
                 cloud=('#8aa4b4', '#d3dcd8', '#efeee2'), cfar=('#93b2c0', '#bcd0d2', '#dbe4df'), frond=('#487638', '#2b5230')),
}[ERA])
sun.data.energy = LIGHT['e']
build_sky()


def mth(nt, op, a, b=None):
    n = _n(nt, 'ShaderNodeMath', operation=op)
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def wrapm(nt, s, hi):
    n = _n(nt, 'ShaderNodeMath', operation='WRAP')
    nt.links.new(s, n.inputs[0])
    n.inputs[1].default_value, n.inputs[2].default_value = 0.0, hi
    return n.outputs[0]


def g3(v):
    return (v, v, v)


def noise_at(nt, pos, scale3, scale=1.0, detail=3.0):
    mp = _n(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale3
    nt.links.new(pos, mp.inputs['Vector'])
    no = _n(nt, 'ShaderNodeTexNoise')
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = scale, detail
    nt.links.new(mp.outputs[0], no.inputs['Vector'])
    return no.outputs['Fac']


def cell_tone(nt, idx, lo, hi):
    cb = _n(nt, 'ShaderNodeCombineXYZ')
    for i, s in enumerate(idx):
        nt.links.new(s, cb.inputs[i])
    wn = _n(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='3D')
    nt.links.new(cb.outputs[0], wn.inputs['Vector'])
    return _ramp(nt, wn.outputs['Value'], [(0.0, g3(lo)), (1.0, g3(hi))])


def concrete2(name, hexc, wet=True):
    """the lock concrete. Faces: pours of 1.83 m with a tone each, a dark lift line with a pale lip, monolith joints every
    11 m, weeping vertical streaks (Hallen's 1913 photograph), rust under the bollards, the damp band below the high
    water line. Tops: slab joints, a tone per slab, big stains, an oily band along the towing tracks."""
    m = surf(name, hexc, rough=0.9, facet=0.03, blot=0.12)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    base = b.inputs['Base Color'].links[0].from_socket
    geo = _n(nt, 'ShaderNodeNewGeometry')
    pos = geo.outputs['Position']
    sp, sn = _n(nt, 'ShaderNodeSeparateXYZ'), _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(pos, sp.inputs[0])
    nt.links.new(geo.outputs['Normal'], sn.inputs[0])
    X, Y, Z = sp.outputs
    up = mth(nt, 'GREATER_THAN', sn.outputs['Z'], 0.5)
    fl = lambda s, k: mth(nt, 'FLOOR', mth(nt, 'DIVIDE', s, k))
    # ---- faces
    f = _mix(nt, base, cell_tone(nt, (fl(Y, 11.0), fl(Z, 1.83), fl(X, 9.0)), 0.80, 1.10))
    f = _mix(nt, f, _ramp(nt, wrapm(nt, Z, 1.83), [(0.0, g3(0.42)), (0.05, g3(0.45)), (0.07, g3(1.16)), (0.16, g3(1.0))]))
    f = _mix(nt, f, _ramp(nt, wrapm(nt, Z, 0.305), [(0.0, g3(0.86)), (0.02, g3(0.88)), (0.04, g3(1.0))]))
    f = _mix(nt, f, _ramp(nt, wrapm(nt, Y, 11.0), [(0.0, g3(0.38)), (0.09, g3(0.40)), (0.12, g3(1.12)), (0.4, g3(1.0))]))
    f = _mix(nt, f, _ramp(nt, noise_at(nt, pos, (0.55, 0.55, 0.018), 1.0, 4.0), [(0.40, g3(1.05)), (0.62, g3(0.62))]))
    f = _mix(nt, f, _ramp(nt, noise_at(nt, pos, (3.2, 3.2, 0.05), 1.0, 2.0), [(0.50, g3(1.0)), (0.68, g3(0.74))]))
    # rust under the bollards (they stand at Y0 + 9 + 18 k)
    d = mth(nt, 'ABSOLUTE', mth(nt, 'SUBTRACT', wrapm(nt, mth(nt, 'SUBTRACT', Y, Y0), 18.0), 9.0))
    wob = mth(nt, 'ADD', d, mth(nt, 'MULTIPLY', noise_at(nt, pos, (1.0, 1.0, 0.5), 1.5), 0.5))
    rust = mth(nt, 'MULTIPLY', _ramp(nt, wob, [(0.25, g3(0.75)), (0.62, g3(0.0))]),
               zramp(nt, Z, [(-9.0, g3(0.0)), (-0.6, g3(1.0))], -12.0, 0.5))
    f = _mix(nt, f, (0.80, 0.50, 0.32), rust)
    if wet:
        zz = mth(nt, 'ADD', Z, noise_at(nt, pos, (1, 1, 1), 0.6))
        hi = -2.5
        f = _mix(nt, f, zramp(nt, zz, [(-26.0, srgb('#4c5640')), (-11.0, srgb('#5d6650')), (hi - 1.4, srgb('#74775f')),
                                       (hi + 0.3, srgb('#85836c')), (hi + 0.75, srgb('#c9c2ab')), (hi + 1.2, g3(1.0))]))
        nt.links.new(zramp(nt, Z, [(-11.0, g3(0.30)), (hi, g3(0.42)), (hi + 0.6, g3(0.9))]), b.inputs['Roughness'])
    # ---- tops
    t = _mix(nt, base, cell_tone(nt, (fl(Y, 5.5), fl(X, 4.5), fl(Z, 4.0)), 0.84, 1.08))
    for s, k in ((Y, 5.5), (X, 4.5)):
        t = _mix(nt, t, _ramp(nt, wrapm(nt, s, k), [(0.0, g3(0.45)), (0.05, g3(0.5)), (0.07, g3(1.06)), (0.2, g3(1.0))]))
    t = _mix(nt, t, _ramp(nt, noise_at(nt, pos, (1, 0.6, 1), 0.22, 5.0), [(0.42, g3(1.06)), (0.62, g3(0.66))]))
    t = _mix(nt, t, _ramp(nt, noise_at(nt, pos, (1, 1, 1), 2.6, 4.0), [(0.4, g3(1.04)), (0.7, g3(0.82))]))
    dt = mth(nt, 'ABSOLUTE', mth(nt, 'SUBTRACT', mth(nt, 'ABSOLUTE', mth(nt, 'SUBTRACT', mth(nt, 'ABSOLUTE', X), 25.5)), 20.0))
    dt = mth(nt, 'ADD', mth(nt, 'DIVIDE', dt, 3.2), mth(nt, 'MULTIPLY', noise_at(nt, pos, (1, 0.25, 1), 1.2), 0.25))
    t = _mix(nt, t, _ramp(nt, dt, [(0.12, g3(0.46)), (0.42, g3(0.66)), (0.62, g3(1.0))]))
    nt.links.new(_mix(nt, f, t, up, 'MIX'), b.inputs['Base Color'])
    return hazed(m, None, 0.9)


M['conc'] = concrete2('lk2_conc', '#a8977a')
M['conc_top'] = concrete2('lk2_top', '#b3a07f', wet=False)
M['conc_dry'] = concrete2('lk2_dry', '#b1a084', wet=False)
M['stucco'] = hazed(surf('lk2_stucco', '#cdbd9b', blot=0.1, facet=0.04, streak=0.18, grime=0.25, grime_h=1.4), None, 0.9)
M['white'] = surf('lk2_white', '#cfc8b6', rough=0.6, blot=0.08, streak=0.18)
M['deck'] = surf('sh2_deck', '#7f6643', rough=0.7, blot=0.1, grain='x', plank={'w': 0.15, 'l': 6.0, 'axis': 'x'})


# ================================================================== the land: cut benches, jungle, sky
HILLS += [(-165, 250, 88, 88), (-190, -60, 34, 70), (-200, -300, 46, 100), (200, 120, 48, 100), (190, -190, 36, 90), (210, 380, 70, 120)]
OCH = [srgb(c) for c in ('#9a5836', '#b0703f', '#8a4a30', '#a8663e')]
GRN = [srgb(c) for c in (('#5a6b35', '#4b6131', '#66713c') if not T99 else ('#3f5a2e', '#37522b', '#4a6233'))]
BENCH = ((0.0, 6.5, 6.0), (19.0, 26.0, 12.0), (39.0, 47.0, 19.0))


def bank_s(x, y):
    """metres outside the flat apron (the approach channel south of the walls spreads)"""
    o = 4.0 * math.sin(y / 47.0 + (1 if x > 0 else 0)) + 2.5 * math.sin(y / 17.0)
    return abs(x) - 78.0 - o - max(0.0, (Y0 - y) * 0.38)


def ground2(x, y):
    s = bank_s(x, y)
    if y < Y0 + 2:
        half = 62 + (Y0 - y) * 0.35
        d = abs(x) - half
        if d < 0:
            return -13.0
        if d < 14:
            return -13.0 + 13.0 * d / 14
    if y > Y1 + 40 and -500 < x < 700:
        return 1.0
    z = 0.0
    for a, b_, h in BENCH[:3 if x < 0 else 2]:
        if s >= b_:
            z = h
        elif s > a:
            z = z + (h - z) * (s - a) / (b_ - a)
            break
        else:
            break
    top = 47.0 if x < 0 else 26.0
    if s > top:
        g = 0.0
        for hx, hy, hh, hr in HILLS:
            d2 = ((x - hx) ** 2 + (y - hy) ** 2) / (hr * hr)
            if d2 < 9:
                g += hh * math.exp(-d2)
        k = min(1.0, (s - top) / 45.0)
        z = max(z, z + (g - z * 0.4) * k)
    return z


def ground_h(x, y):
    return ground2(x, y)


def build_ground():
    xs = [-1500, -1100, -800, -600, -460, -380, -320, -270, -235, -205, -180, -160, -145] + [-135 + 3.5 * i for i in range(21)] + [-61.0]
    xs = xs + [0.0] + [-x for x in reversed(xs)]
    ys = [-1500, -1100, -850, -700, -600, -520, -460] + [-420 + 9 * i for i in range(112)] + [620, 720, 850, 1000, 1250, 1500]
    bm = bmesh.new()
    lay = bm.loops.layers.float_color.new('tone')
    rp = random.Random(614)
    vs = {}
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            jx = 0 if x in (-61.0, 61.0, 0.0) else rp.uniform(-0.8, 0.8)
            z = ground2(x, y)
            vs[i, j] = bm.verts.new((x + jx, y, z + (rp.uniform(-0.35, 0.35) if bank_s(x, y) > 1 else 0.0)))
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if abs(cx) < 61 and Y0 - 1 < cy < Y1 + 1:
                continue
            f = bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
            f.normal_update()
            s = bank_s(cx, cy)
            steep = f.normal.z < 0.88
            fresh = 0.5 + 0.5 * math.sin(cy / 31.0 + (2.0 if cx > 0 else 0)) + 0.3 * math.sin(cy / 11.0)
            if not T99 and steep and -15 < s < 55 and fresh > 0.12:
                c = rp.choice(OCH)
            elif not T99 and s < 50 and rp.random() < (0.5 if s < 2 else 0.35):
                c = srgb('#8d7450') if s < 2 else srgb('#8a6540')
            else:
                c = rp.choice(GRN)
            if abs(cx) > 330 or cy > 600 or cy < -560:                  # beyond the planted belt: forest seen from afar
                c = srgb(rp.choice(('#2d4a2a', '#35532e', '#294526')))
            k = rp.uniform(0.9, 1.08)
            for l in f.loops:
                l[lay] = (c[0] * k, c[1] * k, c[2] * k, 1)
    m = surf('ld2_ground', '#ffffff', blot=0.2, facet=0.06)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    src = b.inputs['Base Color'].links[0].from_socket
    at = _n(nt, 'ShaderNodeVertexColor', layer_name='tone')
    c = _mix(nt, src, (1.0, 1.0, 1.0))
    nt.links.new(at.outputs['Color'], c.node.inputs[2])
    geo = _n(nt, 'ShaderNodeNewGeometry')
    sp, sn = _n(nt, 'ShaderNodeSeparateXYZ'), _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sp.inputs[0])
    nt.links.new(geo.outputs['True Normal'], sn.inputs[0])
    # the cut banks: beds (a dark line and a tone every 1.1 m) and rain gullies down the face
    steep = mth(nt, 'MULTIPLY', mth(nt, 'LESS_THAN', sn.outputs['Z'], 0.88), mth(nt, 'LESS_THAN', mth(nt, 'ABSOLUTE', sp.outputs['X']), 200.0))
    # far canopy: lumps of light and dark at forest-crown size
    vo = _n(nt, 'ShaderNodeTexVoronoi')
    vo.inputs['Scale'].default_value = 0.05
    nt.links.new(geo.outputs['Position'], vo.inputs['Vector'])
    c = _mix(nt, c, _ramp(nt, vo.outputs['Distance'], [(0.0, g3(1.12)), (0.6, g3(0.92)), (0.9, g3(0.7))]))
    zw = mth(nt, 'ADD', sp.outputs['Z'], mth(nt, 'MULTIPLY', noise_at(nt, geo.outputs['Position'], (0.05, 0.05, 0), 1.0), 3.0))
    bed = _ramp(nt, wrapm(nt, zw, 1.1), [(0.0, g3(0.62)), (0.12, g3(0.7)), (0.18, g3(1.12)), (0.7, g3(0.94))])
    gul = _ramp(nt, noise_at(nt, geo.outputs['Position'], (0.3, 0.3, 0.03), 1.0), [(0.45, g3(1.05)), (0.62, g3(0.66))])
    c = _mix(nt, c, _mix(nt, (1.0, 1.0, 1.0), _mix(nt, bed, gul), steep, 'MIX'))
    nt.links.new(c, b.inputs['Base Color'])
    hazed(m, None, 0.8)
    bm_ob('ground', bm, m)
    for nm, x in (('apronW', -74), ('apronE', 74)):
        box(nm, (x, (Y0 + Y1) / 2, -0.6), (28, Y1 - Y0, 1.0), M['conc_dry'])


def far_ridge(name, dist_xy, ang, width, hmax, hexc, seed):
    """a far jungle ridge: a lumpy canopy crest, spurs down the face"""
    r = random.Random(seed)
    n = 150
    ph = [r.uniform(0, 6.28) for _ in range(6)]
    xs = [-width / 2 + width * i / n for i in range(n + 1)]

    def hgt(x):
        v = 0.55 + 0.25 * math.sin(x / (width / 7) + ph[0]) + 0.15 * math.sin(x / (width / 17) + ph[1]) + 0.07 * math.sin(x / (width / 41) + ph[2])
        return max(0.1, v) * hmax
    bm = bmesh.new()
    rows = []
    for k, (u, d) in enumerate(((0.0, 0), (0.3, 40), (0.62, 90), (1.0, 160))):
        row = []
        for x in xs:
            spur = math.sin(x / (width / 33) + ph[3]) * 10 * (1 - u)
            z = -20 + (hgt(x) + 20) * u
            if k:
                z += r.uniform(-1, 1) * (7 if k == 3 else 5) + (abs(math.sin(x / 19.0 + ph[4])) * 8 if k == 3 else 0)
            row.append(bm.verts.new((x + r.uniform(-5, 5), d - spur, z)))
        rows.append(row)
    rows.append([bm.verts.new((x, 420, hgt(x) * 0.5)) for x in xs])
    for a, b_ in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[i + 1], b_[i + 1], b_[i]))
    hexd = '#3f5f3c' if abs(dist_xy[0]) + abs(dist_xy[1]) < 2300 else '#4d6b5a'
    ob = bm_ob(name, bm, hazed(surf(name + '_m', hexd, blot=0.16, facet=0.2), None, 0.8))
    ob.location = (dist_xy[0], dist_xy[1], 0)
    ob.rotation_euler = (0, 0, ang)
    return ob


def build_banks():
    pass                                    # (planted in clouds(), once the camera is baked)


def leaf_mat():
    m = surf('ld2_leaf', '#ffffff', blot=0.16, facet=0.05)
    if m.get('leaf'):
        return m
    m['leaf'] = 1
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    src = b.inputs['Base Color'].links[0].from_socket
    oi = _n(nt, 'ShaderNodeObjectInfo')
    pal = {'1914': ('#3a5c30', '#4c6f36', '#2f5230', '#5d7a3c', '#446a3c'), 'pm': ('#42582c', '#556a33', '#374d2b', '#6a7338', '#4a6034'),
           '1999': ('#2f5a30', '#416b35', '#284c2c', '#527a3b', '#386338')}[ERA]
    g = _ramp(nt, oi.outputs['Random'], [(i / 4, srgb(c)) for i, c in enumerate(pal)])
    at = _n(nt, 'ShaderNodeVertexColor', layer_name='tone')
    c = _mix(nt, src, g)
    c2 = _mix(nt, c, (1.0, 1.0, 1.0))
    nt.links.new(at.outputs['Color'], c2.node.inputs[2])
    nt.links.new(c2, b.inputs['Base Color'])
    return hazed(m)


_PATCH = {}


def lump(bm, lay, rp, p, r, flat, sub, belly=0.42):
    res = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r, matrix=Matrix.Translation(p) @ Matrix.Diagonal((1, 1, flat, 1)))
    vs = res['verts']
    for v in vs:
        v.co += Vector((rp.uniform(-1, 1), rp.uniform(-1, 1), rp.uniform(-1, 1))) * r * (0.11 if sub > 1 else 0.16)
    t0 = rp.uniform(0.82, 1.12)
    for f in {f for v in vs for f in v.link_faces}:
        u = (f.calc_center_median().z - p.z) / (r * flat)
        t = t0 * (belly + (1.08 - belly) * smooth((u + 0.75) / 1.5)) * rp.uniform(0.92, 1.08)
        for l in f.loops:
            l[lay] = (t, t, t, 1)


def patch(kind, sub):
    """a piece of jungle canopy, about 15 m across: broad crowns at different heights over an understorey"""
    key = (kind, sub)
    if key not in _PATCH:
        rp = random.Random(500 + kind)
        bm = bmesh.new()
        lay = bm.loops.layers.float_color.new('tone')
        for k in range(9):                                        # the understorey fills the gaps
            lump(bm, lay, rp, Vector((rp.uniform(-8, 8), rp.uniform(-8, 8), rp.uniform(0.5, 3))), rp.uniform(2.4, 4.0), 0.8, 1, 0.3)
        for k in range(8):                                        # the crowns: each one three to five lumps
            c = Vector((rp.uniform(-7.5, 7.5), rp.uniform(-7.5, 7.5), rp.uniform(5.0, 11.0)))
            R0 = rp.uniform(2.0, 3.6)
            for j in range(rp.randint(3, 5)):
                a = rp.uniform(0, 6.28)
                lump(bm, lay, rp, c + Vector((math.cos(a) * R0 * 0.75, math.sin(a) * R0 * 0.75, rp.uniform(-0.6, 0.9))), R0 * rp.uniform(0.55, 0.85), 0.72, sub)
        me = bpy.data.meshes.new(f'patch{kind}_{sub}')
        bm.to_mesh(me)
        bm.free()
        me.materials.append(leaf_mat())
        _PATCH[key] = me
    return _PATCH[key]


def emergent(kind):
    """a tall emergent (cuipo, ceiba): a pale bare trunk and a flat umbrella crown standing over the canopy"""
    key = ('em', kind)
    if key not in _PATCH:
        rp = random.Random(800 + kind)
        bm = bmesh.new()
        lay = bm.loops.layers.float_color.new('tone')
        H_ = (21.0, 25.0, 18.0)[kind % 3]
        for k in range(8):
            a = k * 0.8 + rp.uniform(-0.2, 0.2)
            d = rp.uniform(1.2, 4.6)
            lump(bm, lay, rp, Vector((math.cos(a) * d, math.sin(a) * d, H_ + rp.uniform(-0.7, 1.0))), rp.uniform(1.7, 2.9), 0.5, 2, 0.35)
        nl = len(bm.faces)
        bmesh.ops.create_cone(bm, cap_ends=False, segments=7, radius1=0.75, radius2=0.35, depth=H_, matrix=Matrix.Translation((0, 0, H_ / 2)))
        for j in range(4):
            a = j * 1.57 + 0.4
            q = Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, 2.6)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cone(bm, cap_ends=False, segments=5, radius1=0.26, radius2=0.14, depth=4.2,
                                  matrix=Matrix.Translation((math.cos(a) * 1.0, math.sin(a) * 1.0, H_ - 1.6)) @ q)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[nl:]:
            f.material_index = 1
        me = bpy.data.meshes.new(f'emerg{kind}')
        bm.to_mesh(me)
        bm.free()
        me.materials.append(leaf_mat())
        me.materials.append(S('ld2_trunk', '#a79c84', blot=0.12))
        _PATCH[key] = me
    return _PATCH[key]


def view_test():
    dep = []
    for f in (0, N // 2, N - 1):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        dep.append((cam.matrix_world.inverted().copy(), camd.lens))

    def ok(p, pad=14.0):
        for mi, L in dep:
            q = mi @ Vector(p)
            d = max(1.0, -q.z)
            if q.z < 5 and abs(q.x) < d * 18.0 / L + pad and abs(q.y) < d * 10.125 / L + pad + 12:
                return True
        return False
    return ok


def plant():
    ok = view_test()
    rp = random.Random(77)
    c0 = cam_at(0)
    n = [0, 0, 0, 0]
    start = {-1: 5.0 if T99 else 50.0, 1: 5.0 if T99 else 29.0}    # 1914: the benches are cut bare, the forest starts above
    for ring, (step, smin, smax, sub, sc0) in enumerate(((13.0, 0, 190, 2, 1.0), (25.0, 190, 560, 1, 1.9))):
        y = -640.0
        while y < 780:
            for sd in (-1, 1):
                x0 = 78
                while x0 < 78 + smax:
                    x, yy = sd * (x0 + rp.uniform(-0.35, 0.35) * step), y + rp.uniform(-0.35, 0.35) * step
                    x0 += step
                    s = bank_s(x, yy)
                    if s < start[sd] or not (smin <= abs(x) - 78 < smax):
                        continue
                    z = ground2(x, yy)
                    dist = (Vector((x, yy)) - c0.to_2d()).length
                    if z < 0.8 or (yy > Y1 + 30 and -500 < x < 700) or dist < 26 or not ok((x, yy, z + 6), 16 * sc0):
                        continue
                    k = sc0 * rp.uniform(0.8, 1.2)
                    edge = s < start[sd] + 8
                    if edge:
                        k *= 0.62
                    ob = link(bpy.data.objects.new(f'jg{n[0]}', patch(rp.randrange(5), 1 if dist > 330 else sub)))
                    ob.location, ob.scale, ob.rotation_euler = (x, yy, z - 1.5), (k, k, k * rp.uniform(0.85, 1.25)), (0, 0, rp.uniform(0, 6.28))
                    n[0] += 1
                    if rp.random() < (0.10 if ring == 0 else 0.28) and not edge:
                        e = link(bpy.data.objects.new(f'em{n[1]}', emergent(rp.randrange(3))))
                        q = rp.uniform(0.8, 1.15)
                        e.location, e.scale, e.rotation_euler = (x, yy, z - 1), (q, q, q), (0, 0, rp.uniform(0, 6.28))
                        n[1] += 1
            y += step
    # palms along the aprons and the top edge of the cut; bushes on the benches
    for i in range(170):
        sd = rp.choice((-1, 1))
        y = rp.uniform(-420, 440)
        s = rp.choice((rp.uniform(-7, -2), rp.uniform(8, 17), rp.uniform(28, 37), rp.uniform(48, 60)))
        x = sd * (78 + s + 4.0 * math.sin(y / 47.0 + (1 if sd > 0 else 0)) + 2.5 * math.sin(y / 17.0) + max(0.0, (Y0 - y) * 0.38))
        z = ground2(x, y)
        if z < -0.2 or not ok((x, y, z + 6), 6) or (Vector((x, y)) - c0.to_2d()).length < 14:
            continue
        if n[2] < 46 and rp.random() < 0.55:
            palm(f'pm{i}', (x, y, z - 0.3), rp.randrange(4), rp.uniform(0.9, 1.35), rp.uniform(0, 6.28))
            n[2] += 1
        else:
            ob = link(bpy.data.objects.new(f'bsh{i}', patch(rp.randrange(5), 1)))
            k = rp.uniform(0.16, 0.34)
            ob.location, ob.scale, ob.rotation_euler = (x, y, z - 0.3), (k, k, k * 0.8), (0, 0, rp.uniform(0, 6.28))
            n[3] += 1
    LOG.append(f'planted: canopy {n[0]}, emergents {n[1]}, palms {n[2]}, bushes {n[3]}')


def works():
    """1914: what the builders left on the aprons: timber sheds with red iron roofs, lumber, barrels; 1999: low stores"""
    B = Batch('works', 14, 0.10)
    wall, roof, dark, tim = S('wk_wall', '#9b8a68' if not T99 else '#a9a491', streak=0.15), S('wk_roof', '#8c3f2a' if not T99 else '#8d8f88'), S('wk_dark', '#2d2a26'), S('wk_tim', '#8d6c45')
    for x, y, w, d, h in ((-69, -205, 6, 14, 3.6), (-70, -150, 5.5, 10, 3.2), (-69.5, -95, 6, 18, 4.0), (-70, -20, 6, 12, 3.6), (-69, 60, 6, 16, 4.0),
                          (70, -185, 6, 14, 3.6), (69.5, -110, 6, 16, 4.0), (70, -30, 6, 12, 3.4), (69, 70, 6, 18, 4.0)):
        B.box((x, y, h / 2), (w, d, h), wall)
        e = 0.6
        for sg in (-1, 1):
            xo = x + sg * (w / 2 + e)
            B.faces([(xo, y - d / 2 - e, h - 0.25), (xo, y + d / 2 + e, h - 0.25), (x, y + d / 2 + e, h + 1.5), (x, y - d / 2 - e, h + 1.5)], [(0, 1, 2, 3)], roof)
            yo = y + sg * d / 2
            B.faces([(x - w / 2, yo, h), (x + w / 2, yo, h), (x, yo, h + 1.4)], [(0, 1, 2)], wall)
        s = 1 if x < 0 else -1
        k = y - d / 2 + 1.8
        while k < y + d / 2 - 1:
            B.box((x + s * (w / 2 + 0.03), k, h * 0.55), (0.08, 1.1, 1.3), dark)
            k += 2.8
        B.box((x, y - d / 2 - 0.03, 1.2), (1.5, 0.08, 2.4), dark)
    rp = random.Random(5)
    if not T99:
        for x, y in ((-64, -188), (-65, -128), (-64.5, -60), (65, -150), (65, -75)):
            for k in range(14):
                B.box((x + rp.uniform(-0.2, 0.2), y + rp.uniform(-0.3, 0.3), 0.15 + (k // 4) * 0.3), (0.3, 5.0, 0.26), tim, rot=rp.uniform(-0.05, 0.05))
        for x, y in ((-63.5, -176), (-63, -112), (64, -135)):
            for k in range(5):
                q = (x + (k % 3) * 0.75, y + (k // 3) * 0.75)
                B.rod(q + (0,), q + (0.95,), 0.34, tim, n=10)
    B.done()


def edge_dress():
    """the coping: an iron angle on the edge, coils of line, fender timbers, chain round the bollards, tool boxes"""
    B = Batch('edge', 21, 0.10)
    ir, rop, tim, gr = S('ed_iron', '#4a4038', rough=0.6, spec=0.3), S('ed_rope', '#a98d5c'), S('ed_tim', '#6d5136'), S('ed_box', '#55624f')
    rp = random.Random(6)
    for xf, s in ((-42.5, 1), (-9.0, -1), (9.0, 1), (42.5, -1)):
        for a, b_ in ((Y0, YG - 1), (YG + 21.5, YM)):
            B.box((xf + s * 0.14, (a + b_) / 2, 0.03), (0.14, b_ - a, 0.22), ir, tone=1)
        y = Y0 + 9
        while y < YM - 8:
            if not (YG - 4 < y < YG + 24):
                for k in range(8):                                # chain wrapped on the bollard, then lying to the edge
                    a = k * 0.785
                    B.box((xf - s * 1.4 + 0.42 * math.cos(a), y + 0.42 * math.sin(a), 0.36), (0.2, 0.09, 0.09), ir, rot=a + 1.57)
                for k in range(6):
                    B.box((xf - s * (1.0 - k * 0.14), y + 0.35 + 0.05 * math.sin(k * 2), 0.17), (0.17, 0.08, 0.07), ir, rot=(k % 2) * 0.6)
                q = rp.random()
                px, py = xf - s * 2.2, y + rp.uniform(2, 5)
                if q < 0.5:                                        # a coil
                    for t in range(4):
                        r0 = 0.5 - 0.03 * t
                        for k in range(12):
                            a0, a1 = k * PI / 6, (k + 1) * PI / 6
                            z = 0.17 + t * 0.09
                            B.rod((px + r0 * math.cos(a0), py + r0 * math.sin(a0), z), (px + r0 * math.cos(a1), py + r0 * math.sin(a1), z), 0.055, rop, n=5, caps=False)
                elif q < 0.72:
                    B.box((px, py, 0.42), (0.7, 1.3, 0.6), gr)
                    B.box((px, py, 0.75), (0.76, 1.36, 0.06), gr)
                else:
                    for k in range(3):
                        B.box((px + k * 0.34, py, 0.26), (0.3, 2.6, 0.28), tim)
            y += 18.0
    B.done()


# the shot's aim: (the point the camera looks at, the clouds' lift in degrees, the near clouds)
AIM = [(0, 0, 0), 0.0, (('cum2', -20, 7, 26, False), ('cum0', 19, 9, 22, True))]


def clouds():
    """(the main file calls this once the shot is staged) the drawn cumulus, the jungle, the sheds, the coping things"""
    v = (Vector(AIM[0]) - cam_at(0)).to_2d()
    az = math.degrees(math.atan2(v.x, v.y))
    far, lift = LIGHT['cfar'], AIM[1]
    # (r2b: the low far cumulus wall read as pale striped cliffs over the ridges: only the high cumulus now)
    cloud('cum4', az - 1, 13.0 + lift, 26, hz=0.1)
    for img, da, el, w, fl in AIM[2]:
        cloud(img, az + da, el + 3.0 + lift, w, hz=0.12, flip=fl)
    for fn in LATER:
        fn()
    plant()
    works()
    edge_dress()


LATER = []
for part_ in ('set06_mules.py', 'set06_shots2.py'):
    exec(compile(open(os.path.join(HERE, part_), encoding='utf-8').read(), part_, 'exec'), globals())


# ---- r2b (coordinator, Dec 12): the far ridges forest green into haze; the container hull dressed; clouds in range
def far_ridge(name, dist_xy, ang, width, hmax, hexc, seed):
    """a far jungle ridge: a lumpy canopy crest, faceted shoulders, forest green going into the haze (no spurs)"""
    r = random.Random(seed)
    n = 150
    ph = [r.uniform(0, 6.28) for _ in range(6)]
    xs = [-width / 2 + width * i / n for i in range(n + 1)]

    def hgt(x):
        v = 0.55 + 0.25 * math.sin(x / (width / 7) + ph[0]) + 0.15 * math.sin(x / (width / 17) + ph[1]) + 0.07 * math.sin(x / (width / 41) + ph[2])
        return max(0.1, v) * hmax
    bm = bmesh.new()
    lay = bm.loops.layers.float_color.new('tone')
    rows = []
    for k, (u, d) in enumerate(((0.0, 0), (0.45, 70), (0.8, 125), (1.0, 160))):
        rows.append([bm.verts.new((x + r.uniform(-6, 6), d + r.uniform(-8, 8), -20 + (hgt(x) + 20) * u + (r.uniform(-1, 1) * 6 + abs(math.sin(x / 23.0 + ph[4])) * 9 if k == 3 else r.uniform(-3, 3) * (k > 0))))
                     for x in xs])
    rows.append([bm.verts.new((x, 420, hgt(x) * 0.5)) for x in xs])
    for k, (a, b_) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            f = bm.faces.new((a[i], a[i + 1], b_[i + 1], b_[i]))
            t = (0.78, 0.9, 1.02, 0.95)[k] * r.uniform(0.9, 1.08)
            for l in f.loops:
                l[lay] = (t, t, t, 1)
    near = abs(dist_xy[0]) + abs(dist_xy[1]) < 2300
    m = toned(surf(name + '_m', '#35562f' if near else '#46664a', blot=0.12, facet=0.04))
    ob = bm_ob(name, bm, hazed(m, None, (0.62 if near else 0.8) * (0.7 if ERA == 'pm' else 1.0)))
    ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons))     # (flat facets striped in raking light)
    ob.location = (dist_xy[0], dist_xy[1], 0)
    ob.rotation_euler = (0, 0, ang)
    return ob


_box_ship0 = box_ship


def box_ship(root_name='boxship'):
    """the r1 Panamax, dressed: plate seams and strakes, the light falling off down the side and toward the ends, rust
    weeps, a white draft-mark ladder at bow and stern, a name on the bow, the bulb at the waterline"""
    root, chocks, ftop = _box_ship0(root_name)
    L = 294.0
    m = bpy.data.materials['bx_hull']
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    src = b.inputs['Base Color'].links[0].from_socket
    tc = _n(nt, 'ShaderNodeTexCoord')
    sp = _n(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sp.inputs[0])
    X, Y, Z = sp.outputs
    c = _mix(nt, src, _ramp(nt, wrapm(nt, X, 12.2), [(0.0, g3(0.55)), (0.06, g3(0.6)), (0.09, g3(1.1)), (0.5, g3(1.0))]))
    c = _mix(nt, c, _ramp(nt, wrapm(nt, mth(nt, 'ADD', Z, 20.0), 2.45), [(0.0, g3(0.45)), (0.05, g3(0.5)), (0.08, g3(1.3)), (0.3, g3(1.05))]))
    c = _mix(nt, c, _ramp(nt, noise_at(nt, tc.outputs['Object'], (0.9, 0.9, 0.04), 0.4, 3.0), [(0.45, g3(1.04)), (0.66, g3(0.72))]))
    c = _mix(nt, c, (0.88, 0.55, 0.38), _ramp(nt, noise_at(nt, tc.outputs['Object'], (2.0, 2.0, 0.06), 0.3, 2.0), [(0.6, g3(0.0)), (0.75, g3(0.55))]), 'MIX')
    c = _mix(nt, c, zramp(nt, Z, [(-12.0, g3(0.6)), (0.0, g3(0.85)), (6.0, g3(1.35)), (9.6, g3(1.6)), (10.0, g3(0.9))], -12.0, 12.0))
    c = _mix(nt, c, _ramp(nt, mth(nt, 'ABSOLUTE', mth(nt, 'DIVIDE', X, L / 2)), [(0.0, g3(1.06)), (0.7, g3(1.0)), (1.0, g3(0.78))]))
    nt.links.new(c, b.inputs['Base Color'])
    wh = surf('bx_marks', '#e6e1d2', rough=0.6, blot=0.04)
    rd = surf('bx_bulbm', '#8a3428', rough=0.6, blot=0.1)
    for sy, rz in ((1, PI), (-1, 0.0)):
        y = sy * 16.18
        for xm in (L / 2 - 42.0, 0.0, -L / 2 + 12.0):                 # draft marks: 2 m apart up from the waterline
            for k in range(6):
                letters(f'bx_dm{sy}{xm}{k}', f'{4 + 2 * k}M' if k % 2 == 0 else f'{4 + 2 * k}', (xm, y, -8.0 + 2.0 * k + 0.5), (PI / 2, 0, rz), 0.55, wh, root)
            letters(f'bx_dmt{sy}{xm}', 'I\nI\nI', (xm + 1.2 * (-sy), y, -1.5), (PI / 2, 0, rz), 0.5, wh, root)
        letters(f'bx_name{sy}', 'ORIENT TRADER', (L / 2 - 36.0, y, 7.6), (PI / 2, 0, rz), 1.5, wh, root)
        letters(f'bx_port{sy}', 'MONROVIA', (-L / 2 + 30.0, y * 0.97, 7.9), (PI / 2, 0, rz), 0.9, wh, root)
        letters(f'bx_imo{sy}', 'IMO 9083425', (-L / 2 + 50.0, y, 8.6), (PI / 2, 0, rz), 0.55, wh, root)
    bu = link(bpy.data.objects.new('bx_bulb', bpy.data.meshes.new('bx_bulb')))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
    bm.to_mesh(bu.data)
    bm.free()
    bu.data.materials.append(rd)
    bu.parent, bu.location, bu.scale = root, (L / 2 - 3.0, 0, -5.5), (7.0, 3.0, 3.4)
    return root, chocks, ftop


_clouds0 = clouds


def clouds():
    camd.clip_end = 40000                                           # (the cumulus cards stand 15-20 km out)
    _clouds0()
