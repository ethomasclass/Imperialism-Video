# SET 4/5 ROUND 5 overrides (Dec 12, the coordinator's review). exec'd by set04_culebra.py right after set04_r4.py and
# before the shot runs. Log and the review text: NOTES_set04.md, "Round 5".
import zlib
from mathutils.bvhtree import BVHTree


def hash(s):
    """stable across processes (Python salts str hashes): a resumed render must build the same rocks"""
    return zlib.crc32(repr(s).encode())


def ss(a, b, x):
    return smooth((x - a) / (b - a))


# ------------------------------------------------------------------ dust that keeps its body (no glowing fireballs)
_smat_r4 = smat


def smat(name, hexc, alpha, emit=0.25):
    """r4's soft card, with a shaded underside: the diffuse colour runs dark (bottom) to light (top) up the card"""
    if name in SMATS:
        return SMATS[name]
    m = _smat_r4(name, hexc, alpha, emit)
    nt = m.node_tree
    df = [n for n in nt.nodes if n.type == 'BSDF_DIFFUSE'][0]
    tc = [n for n in nt.nodes if n.type == 'TEX_COORD'][0]
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    rp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['UV'], sp.inputs[0])
    nt.links.new(sp.outputs['Y'], rp.inputs['Fac'])
    c = srgb(hexc)
    e0, e1 = rp.color_ramp.elements
    e0.position, e0.color = 0.22, (c[0] * 0.20, c[1] * 0.20, c[2] * 0.26, 1)
    e1.position, e1.color = 0.80, (c[0] * 0.48, c[1] * 0.48, c[2] * 0.48, 1)
    nt.links.new(rp.outputs['Color'], df.inputs['Color'])
    al = [n for n in nt.nodes if n.type == 'VALTORGB' and n is not rp and n != rp][0].color_ramp.elements
    for e_, p_ in zip(al, (0.24, 0.40, 0.535)):          # fully clear before the card's edge (r4 showed square corners)
        e_.position = p_
    m.show_transparent_back = True                       # no depth prepass: a near card no longer cuts a square hole in the one behind
    return m


PUFFM.update({'dust': ('sp_dust', '#dcb48e', 0.50, 0.05), 'dustd': ('sp_dustd', '#a8714f', 0.50, 0.03),
              'haze_lo': ('sp_hazelo', '#d9b48f', 0.20, 0.06), 'smoke_lo': ('sp_smokelo', '#6b625a', 0.28, 0.04)})


def crunch(b, g=1.0):
    """take the haze's lift out of the blacks on the way to the screen (a linear black level in the view transform)"""
    sc.view_settings.use_curve_mapping = True
    cm = sc.view_settings.curve_mapping
    cm.black_level = (b, b, b)
    cm.white_level = (g, g, g)
    cm.update()


# ------------------------------------------------------------------ rock: beds, not facets
M['r_grey'] = surf('r5_grey', '#8f867d', blot=0.16, facet=0.08, streak=0.22)
M['r_violet'] = surf('r5_violet', '#6a5a66', blot=0.14, facet=0.08, streak=0.2)
M['r_ochre'] = surf('r5_ochre', '#b07c47', blot=0.15, facet=0.08, streak=0.22)
M['r_tan'] = surf('r5_tan', '#c09a6c', blot=0.14, facet=0.08, streak=0.2)
M['r_red'] = surf('r5_red', '#9c4f37', blot=0.16, facet=0.08, streak=0.25)
M['r_red2'] = surf('r5_red2', '#7d3c2d', blot=0.16, facet=0.08, streak=0.22)
M['r_raw'] = surf('r5_raw', '#8a4730', blot=0.24, facet=0.10, streak=0.45)
M['r_raw2'] = surf('r5_raw2', '#6e3a2c', blot=0.24, facet=0.10, streak=0.45)
M['r_floor'] = surf('r5_floor', '#ad8f72', blot=0.20, facet=0.05, worn_path=(-6, 6, 0.1))
M['r_damp'] = surf('r5_fdamp', '#937256', blot=0.20, facet=0.06)
M['turf'] = surf('r5_turf', '#566b3c', blot=0.18, facet=0.12)
BEDS = [('violet', 'grey', 'violet'), ('grey', 'ochre', 'grey'), ('ochre', 'red2', 'ochre'), ('red', 'ochre', 'red2'),
        ('red2', 'red', 'ochre'), ('red', 'red2', 'red')]
RBEDS = [['r_violet', 'r_grey', 'r_violet', 'r_tan', 'r_grey', 'r_violet'], ['r_grey', 'r_tan', 'r_grey', 'r_ochre', 'r_violet', 'r_ochre'],
         ['r_ochre', 'r_red2', 'r_ochre', 'r_ochre', 'r_red', 'r_red2'], ['r_red', 'r_ochre', 'r_red', 'r_tan', 'r_ochre', 'r_red2', 'r_ochre'],
         ['r_red', 'r_ochre', 'r_red', 'r_red2', 'r_red2', 'r_red'], ['r_red', 'r_red2', 'r_ochre', 'r_red', 'r_red2', 'r_red']]
CUT_Y0, CUT_DY, CUT_P = -240, 7.0, NSTEP * 4 + 5


def bm_block(bm, pts):
    """a closed block from 8 corner points: 0-3 the back ring, 4-7 the front ring"""
    v = [bm.verts.new(p) for p in pts]
    for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([v[i] for i in q])


def hull_bm(bm, size, rp, M4=None, chop=0.28):
    """a broken slab: the convex hull of a box whose corners are cut back at random"""
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                a0 = rp.randrange(3)
                for k in (0, 1):
                    q = [sx, sy, sz]
                    q[(a0 + k) % 3] *= rp.uniform(1 - 2 * chop, 1.0)
                    pts.append(Vector([q[a] * size[a] / 2 * rp.uniform(0.88, 1.0) for a in range(3)]))
    vs = [bm.verts.new(M4 @ p if M4 else p) for p in pts]
    r = bmesh.ops.convex_hull(bm, input=vs)
    dead = {g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)}
    if dead:
        bmesh.ops.delete(bm, geom=list(dead), context='VERTS')


def slab(name, size, m, rp, turf=False):
    bm = bmesh.new()
    hull_bm(bm, size, rp)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = bm_ob(name, bm, m)
    if turf:
        ob.data.materials.append(M['turf'])
        for p in ob.data.polygons:
            if p.normal.z > 0.75:
                p.material_index = 1
    return ob


def rubble(name, pts, m, seed=1):
    """many small broken stones in one mesh: pts = [(x, y, z, r)]"""
    rp = random.Random(seed)
    bm = bmesh.new()
    for x, y, z, r in pts:
        R4 = Matrix.Translation((x, y, z)) @ Euler((rp.uniform(-.5, .5), rp.uniform(-.5, .5), rp.uniform(0, 6.3))).to_matrix().to_4x4()
        hull_bm(bm, (r * 2 * rp.uniform(0.8, 1.5), r * 2, r * 2 * rp.uniform(0.5, 0.9)), rp, R4, chop=0.44)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm_ob(name, bm, m)


def beds_not_facets():
    """recolour both walls: each riser row is one bed along the whole Cut; the treads lose their patchwork"""
    for sign in (1, -1):
        me = bpy.data.objects['cut_%+d' % sign].data
        idx = {mt.name: i for i, mt in enumerate(me.materials)}
        key = {k: idx[M[k].name] for k in ('berm', 'berm3', 'violet', 'grey', 'ochre', 'red', 'red2')}
        for p in me.polygons:
            i, j = divmod(p.index, CUT_P - 1)
            if j >= NSTEP * 4:
                continue
            k, row = divmod(j, 4)
            if row == 3:
                p.material_index = key['berm' if (i // 9 + k) % 3 else 'berm3']
            else:
                p.material_index = key[BEDS[k][row]]


def rock_face(sign, k, y0, y1, seed=0, toe=True, size=0.85):
    """built-up riser: courses of broken blocks along dipping beds, standing proud of the terrain (which is pushed back)"""
    rp = random.Random(900 + 10 * k + sign + seed)
    me = bpy.data.objects['cut_%+d' % sign].data
    d0 = FLOOR + k * (RISER + BERM)
    for i in range(len(me.vertices) // CUT_P):
        y = CUT_Y0 + CUT_DY * i
        if y0 - 1 <= y <= y1 + 1:
            for r, (dd, zz) in enumerate(((1.9, 0.0), (RISER * 0.33 + 1.6, STEP_H * 0.33), (RISER * 0.68 + 1.2, STEP_H * 0.68),
                                          (RISER + 0.5, STEP_H - 0.02))):
                me.vertices[i * CUT_P + 4 * k + r].co = (xc(y) + sign * (d0 + dd), y, k * STEP_H + zz)
    bms = {}
    z, bed = -0.3, 0
    pal = RBEDS[k]
    while z < STEP_H - 0.01:
        h = size * rp.choice((rp.uniform(0.35, 0.7), rp.uniform(0.8, 1.3), rp.uniform(1.3, 2.1)))
        if z + h > STEP_H - 0.5:
            h = STEP_H + 0.05 - z
        set_ = rp.uniform(-0.25, 0.3)                    # each bed stands out or is eaten back
        y = y0 + rp.uniform(-1.5, 0)

        def P(yy, zz, dd):
            return Vector((xc(yy) + sign * (d0 + RISER * max(0, zz) / STEP_H + dd), yy, k * STEP_H + zz))

        def chunk(y, w, zb, hh, out, mk):
            """one broken block: the hull of its back face and a front face whose corners are knocked off"""
            bm = bms.setdefault(mk, bmesh.new())
            pts = [P(y, zb, 2.2), P(y + w, zb, 2.2), P(y + w, zb + hh, 1.9), P(y, zb + hh, 1.9)]
            for cy, cz in ((0, 0), (1, 0), (1, 1), (0, 1)):
                cut = rp.uniform(0.03, 0.34)
                a, b = y + w * (cut if cy == 0 else 1 - cut), zb + hh * (cut if cz == 0 else 1 - cut)
                e_, c_ = y + w * cy, zb + hh * cz
                pts += [P(a, c_, -out + 0.25 + rp.uniform(0, 0.3)), P(e_, b, -out + 0.25 + rp.uniform(0, 0.3)),
                        P(lerp(a, y + w / 2, 0.3), lerp(b, zb + hh / 2, 0.3), -out + rp.uniform(-0.22, 0.12))]
            vs = [bm.verts.new(p) for p in pts]
            rr = bmesh.ops.convex_hull(bm, input=vs)
            dead = {g for g in rr['geom_interior'] + rr['geom_unused'] if isinstance(g, bmesh.types.BMVert)}
            if dead:
                bmesh.ops.delete(bm, geom=list(dead), context='VERTS')
        while y < y1:
            w = size * min(4.2, max(0.45, rp.lognormvariate(0.35, 0.55)))
            out = set_ + rp.uniform(-0.25, 0.38)
            if rp.random() < 0.12:
                out -= rp.uniform(0.5, 1.1)              # a block has fallen out
            mk = pal[(bed + (1 if rp.random() < 0.10 else 0)) % len(pal)]
            if h > 0.9 and rp.random() < 0.4:            # split along a joint
                q = h * rp.uniform(0.35, 0.65)
                chunk(y, w, z, q, out, mk)
                chunk(y, w, z + q, h - q, out + rp.uniform(-0.35, 0.2), mk)
            else:
                chunk(y, w, z, h, out, mk)
            y += w
        z += h
        bed += 1
    for mk, bm in bms.items():
        for v in bm.verts:                               # the beds dip a little along the Cut
            v.co.z += 0.35 * math.sin(v.co.y / 17.0 + k) * ss(0.0, 2.5, v.co.z - k * STEP_H) * (1 - ss(STEP_H - 2.5, STEP_H, v.co.z - k * STEP_H))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm_ob(f'face{sign}_{k}_{int(y0)}_{mk}', bm, M[mk])
    if toe:                                             # a scree apron at the foot: big near the wall, small further out
        for q, mk in enumerate((pal[0], pal[1], pal[3])):
            pts = []
            for _ in range(int((y1 - y0) * 1.1)):
                y, u = rp.uniform(y0, y1), rp.random() ** 1.7
                r = lerp(0.55, 0.13, u) * rp.uniform(0.6, 1.2)
                pts.append((xc(y) + sign * (d0 - 0.2 - 1.6 * u), y, k * STEP_H + r * 0.3 + 0.35 * (1 - u), r))
            rubble(f'scree{sign}_{k}_{int(y0)}_{q}', pts, M[mk], seed=seed + q)


_build_cut_r4 = build_cut


def build_cut():
    _build_cut_r4()
    beds_not_facets()
    fl = bpy.data.objects['cut_floor']
    fl.data.materials.clear()
    fl.data.materials.append(M['r_floor'])
    for v in fl.data.vertices:                           # level enough that feet and stones sit on it
        v.co.z *= 0.12
    rp = random.Random(52)
    pts = {'r_red2': [], 'r_ochre': [], 'r_grey': []}
    for ob in [o for o in bpy.data.objects if o.name.startswith('heap')]:      # smooth red lumps -> broken spoil
        c, r = ob.location.copy(), ob.scale.x
        bpy.data.objects.remove(ob, do_unlink=True)
        mk = rp.choice(list(pts))
        for _ in range(16):
            a, u = rp.uniform(0, 6.28), rp.random() ** 0.7
            pts[mk if rp.random() < 0.8 else 'r_ochre'].append((c.x + 1.9 * u * math.cos(a), c.y + 1.4 * u * math.sin(a), 0.45 * (1 - u), rp.uniform(0.12, 0.42) * (1.2 - 0.7 * u)))
    for mk, pp in pts.items():
        rubble(f'spoil_{mk}', pp, M[mk], seed=53)
    vs, fs = [], []                                      # damp, trampled patches in the floor
    for _ in range(90):
        y, d = rp.uniform(-70, 330), rp.uniform(-13.5, 13.5)
        rx, ry, ph, i0 = rp.uniform(0.8, 2.6), rp.uniform(2.0, 7.0), rp.uniform(0, 6.3), len(vs)
        for i in range(30):
            a = i * 2 * math.pi / 30
            k = 1 + 0.2 * math.sin(2 * a + ph) + 0.14 * math.sin(5 * a + ph * 2)
            yy = y + ry * k * math.sin(a)
            vs.append((xc(yy) + max(-15.5, min(15.5, d + rx * k * math.cos(a))), yy, 0.045 + 0.0001 * i0 / 30))
        fs.append(tuple(range(i0, i0 + 30)))
    mesh_ob('floor_damp', vs, fs, M['r_damp'])


def flat_tread(sign, k, y0, y1):
    """the tread on top of riser k, level under a close shot (the terrain's jitter left stones and feet in the air)"""
    me = bpy.data.objects['cut_%+d' % sign].data
    for i in range(len(me.vertices) // CUT_P):
        y = CUT_Y0 + CUT_DY * i
        if y0 <= y <= y1:
            me.vertices[i * CUT_P + 4 * k + 3].co = (xc(y) + sign * (FLOOR + k * (RISER + BERM) + RISER + 0.15), y, (k + 1) * STEP_H - 0.005)


_blast_r4 = blast


def blast(c, f0, seed=3, big=1.0):
    keep = PUFFM['dust'], PUFFM['dustd']                 # the blast's own dust is thicker than the drift
    PUFFM.update({'dust': ('sp_blast', '#9c7355', 0.92, 0.02), 'dustd': ('sp_blastd', '#57392b', 0.95, 0.0)})
    _blast_r4(c, f0, seed, big)
    burst('plume_core', c, f0, n=26, up=32 * big, spread=8 * big, wind=(6, 3), r1=7.5 * big, m=M['dustd'], seed=seed + 5)
    PUFFM['dust'], PUFFM['dustd'] = keep
    hz_ = bpy.data.objects.get('blast_dust')
    if hz_:                                              # a 60 m fog box stood there before the blast and hid the plume
        bpy.data.objects.remove(hz_, do_unlink=True)
    L = bpy.data.lights['blast_l']                       # r4's lamp lit the whole haze: three white frames. A local flash now
    L.animation_data_clear()
    bake(L, 'energy', 0, [0, f0 - 1, f0, f0 + 1, f0 + 3, f0 + 6, N - 1], [0, 0, 2.2e5 * big, 1.6e5 * big, 4e4 * big, 0, 0], 'LINEAR')
    L.volume_factor = 0.15
    for n_ in M['flash'].node_tree.nodes:
        if n_.type == 'EMISSION':
            n_.inputs['Strength'].default_value = 5.0


_shovels_cut_r4 = shovels_cut


def shovels_cut(anim=None):
    """the banks the shovels dig: broken rock instead of three smooth red balls"""
    S = _shovels_cut_r4(anim)
    rp = random.Random(77)
    for nm in ('f1', 'f2', 'f3'):
        obs = [bpy.data.objects[f'face_{nm}{k}'] for k in range(5)]
        pts = {'r_red': [], 'r_ochre': [], 'r_red2': []}
        bpy.context.view_layer.update()
        for o in obs:
            c, r = o.location.copy(), max(o.dimensions) / 2.9
            bpy.data.objects.remove(o, do_unlink=True)
            for q in range(34):
                a, u = rp.uniform(0, 6.283), rp.random() ** 0.6
                rr = r * 1.45 * u
                z = max(0.0, (c.z + r * 0.7) * (1 - u) ** 0.8)
                off = c.x + rr * math.cos(a) - xc(c.y + rr * 0.8 * math.sin(a))
                if -7.4 < off < -1.8 or 6.4 < off < 11.6 and nm != 'f1':      # keep the rails clear
                    continue
                pts[rp.choice(list(pts))].append((c.x + rr * math.cos(a), c.y + rr * 0.8 * math.sin(a), z, rp.uniform(0.35, 1.3) * (1.25 - 0.8 * u)))
        for mk, pp in pts.items():
            rubble(f'bank_{nm}_{mk}', pp, M[mk], seed=5)
    return S


# ------------------------------------------------------------------ s04_04: the slide
SL_Y0, SL_Y1, SL_D0, SL_D1 = 60.0, 116.0, 15.0, 66.0


def SZ(d, y=88.0):
    """the failure surface: a shovel-shaped hollow in the bank, floor (d 15) to near the rim (d 66)"""
    if d <= SL_D0:
        return 0.0
    u = (d - SL_D0) / (SL_D1 - SL_D0)
    bowl = 3.0 * math.sin(math.pi * min(1, u)) * max(0.0, 1 - ((y - 88) / 30) ** 2)
    return max(0.0, 46.0 * u - bowl)


def slide_carve():
    """cut the hollow into the east wall and take the buried rails out of it"""
    me = bpy.data.objects['cut_+1'].data
    for v in me.vertices:
        x, y, z = v.co
        d = x - xc(y)
        w = ss(SL_Y0 - 7, SL_Y0 + 2, y) * (1 - ss(SL_Y1 - 2, SL_Y1 + 7, y)) * ss(13, 16, d) * (1 - ss(66, 72, d))
        if w > 0:
            v.co.z = lerp(z, SZ(d, y) - 1.0, w)
    for tr in ('e0', 'e2'):
        for part in ('ties', 'rails', 'ballast'):
            ob = bpy.data.objects[f'tr_{tr}_{part}']
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if SL_Y0 - 5 < v.co.y < SL_Y1 + 5], context='VERTS')
            bm.to_mesh(ob.data)
            bm.free()
    for ob in list(bpy.data.objects):                  # loose r3 rocks that would hang over the hollow
        if ob.name.startswith('rock') and SL_Y0 - 6 < ob.location.y < SL_Y1 + 6 and ob.location.x - xc(ob.location.y) > 14:
            bpy.data.objects.remove(ob, do_unlink=True)
    # the scar: a fine raw surface with gullies, coloured by bed
    rp = random.Random(12)
    ys = [SL_Y0 - 4 + 1.6 * i for i in range(41)]
    ds = [14 + 1.6 * j for j in range(34)]
    vs, fs, fm = [], [], []
    for y in ys:
        for d in ds:
            w = ss(SL_Y0 - 3, SL_Y0 + 3, y) * (1 - ss(SL_Y1 - 3, SL_Y1 + 3, y)) * (1 - ss(63, 67, d))
            gul = 0.55 * math.sin(y * 1.3 + 0.6 * math.sin(d * 0.35)) + 0.3 * math.sin(y * 2.9 + d * 0.2)
            z = SZ(d, y) + gul * ss(16, 24, d) + rp.uniform(-0.3, 0.3) - 5.0 * (1 - w)
            vs.append((xc(y) + d + rp.uniform(-0.3, 0.3), y + rp.uniform(-0.3, 0.3), z if d > 15.5 else min(z, -0.1)))
    nd = len(ds)
    bandm = ['r_raw2', 'r_violet', 'r_raw', 'r_ochre', 'r_raw2', 'r_raw', 'r_ochre', 'r_raw', 'r_raw2', 'r_raw']
    names = sorted(set(bandm))
    for i in range(len(ys) - 1):
        for j in range(nd - 1):
            a, b = i * nd + j, (i + 1) * nd + j
            fs.append((a, a + 1, b + 1, b))
            zc = (vs[a][2] + vs[b + 1][2]) / 2 + 0.8 * math.sin(ys[i] / 9)
            fm.append(names.index(bandm[max(0, min(len(bandm) - 1, int(zc / 4.6)))]))
    me2 = bpy.data.meshes.new('slide_scar')
    me2.from_pydata(vs, [], fs)
    for k in names:
        me2.materials.append(M[k])
    for p, m_ in zip(me2.polygons, fm):
        p.material_index = m_
    link(bpy.data.objects.new('slide_scar', me2))


SLABPAL = ['r_grey', 'r_violet', 'r_ochre', 'r_grey', 'r_red', 'r_tan', 'r_red2', 'r_ochre', 'r_red', 'r_red2']


def slide_run(f0):
    """the slide itself: 80 bed slabs, 100 blocks and 170 rolling stones. Each one is let go at its own moment (the toe
    first, then the bank above it), speeds up, turns a little, and comes to rest on a pile built slab by slab."""
    rp = random.Random(44)
    th = math.atan(46.0 / 51.0)
    items = []
    ny, nd_ = 10, 8
    for i in range(ny):
        for j in range(nd_):
            y = SL_Y0 + 3 + (SL_Y1 - SL_Y0 - 6) * (i + 0.5) / ny + rp.uniform(-0.8, 0.8)
            d = 19.5 + 5.3 * j + rp.uniform(-0.7, 0.7)
            items.append(('big', y, d, (rp.uniform(5.4, 7.6), rp.uniform(4.2, 6.6), rp.uniform(1.6, 2.9))))
    for i in range(100):
        r = rp.uniform(1.1, 2.6)
        items.append(('mid', rp.uniform(SL_Y0 + 1, SL_Y1 - 1), rp.uniform(18, 60), (r * 1.4, r * 1.1, r * 0.75)))
    for i in range(170):
        r = rp.uniform(0.4, 1.15)
        items.append(('small', rp.uniform(SL_Y0 - 1, SL_Y1), rp.uniform(16, 44), (r * 1.2, r, r * 0.85)))
    order = sorted(range(len(items)), key=lambda q: items[q][2] + (0 if items[q][0] != 'big' else -2))
    heap = {}
    fr = list(range(N))
    for q in order:
        kind, y, d, s = items[q]
        u = (d - 16) / 44.0
        if kind == 'big':
            de = 13.4 + 19 * u + rp.uniform(-1.0, 1.6)
        elif kind == 'mid':
            de = 11.2 + 17 * u + rp.uniform(-0.5, 3.0)
        else:
            de = rp.uniform(10.9, 18)
            if y < 67.5:
                de = rp.uniform(1.5, 13)                 # past the tail of the train: stones run out on the floor
        ye = y + (88 - y) * 0.10 + rp.uniform(-1.5, 1.5)
        if y < 67.5 and kind == 'small':
            ye = min(ye, 66.0)
        zc0 = SZ(d, y)
        cs = [(int((ye + a) // 2), int((de + b) // 2)) for a in (-s[1] / 3, s[1] / 3) for b in (-s[0] / 3, s[0] / 3)]
        hz_ = min(sum(heap.get(c_, 0.0) for c_ in cs) / 4, 7.5)
        fill = 0.50 if kind == 'big' else 0.18 if kind == 'mid' else 0.02
        for c_ in set(cs):
            heap[c_] = heap.get(c_, 0.0) + s[2] * fill
        off1 = hz_ + s[2] * 0.34
        off0 = s[2] * 0.30 if kind == 'big' else s[2] + 1.2
        mk = SLABPAL[max(0, min(9, int((zc0 + 1.2 * math.sin(y / 9)) / 4.3)))]
        ob = slab(f'sl_{kind}{q}', s, M[mk], rp, turf=(kind == 'big' and d > 52))
        yaw0 = rp.uniform(-0.12, 0.12) if kind == 'big' else rp.uniform(-3, 3)
        r0 = Vector((rp.uniform(-.07, .07), -th + rp.uniform(0.10, 0.38), yaw0))
        if kind != 'big':
            r0.x, r0.y = rp.uniform(-.5, .5), rp.uniform(-.9, .3)
        L = max(0.5, d - de)
        slope_e = -math.atan2(SZ(de + 2, ye) - SZ(de - 2, ye), 4.0)
        if kind == 'big':
            r1 = Vector((rp.uniform(-.35, .35), slope_e * 0.6 + rp.uniform(-.45, .30), yaw0 + rp.uniform(-.55, .55)))
        elif kind == 'mid':
            r1 = r0 + Vector((rp.uniform(-1.2, 1.2), -rp.uniform(1.5, 5.0), rp.uniform(-.8, .8)))
        else:
            r1 = r0 + Vector((rp.uniform(-1.5, 1.5), -min(16.0, L / (0.55 * s[0])), rp.uniform(-.6, .6)))
        dl = 24 * (1.15 * max(0, u) + 0.45 * abs(y - 88) / 27 + rp.uniform(0, 0.30))
        if kind == 'small':
            dl = 24 * (0.55 * max(0, u) + rp.uniform(0, 1.9))
        dur = 24 * (0.85 + 0.44 * math.sqrt(L)) * (0.86 if kind == 'small' else 1.0)
        hop = 0.0 if kind == 'big' else (0.5 if kind == 'mid' else 1.3)
        nh = rp.uniform(2.0, 4.0)
        locs, rots = [], []
        for f in fr:
            t = max(0.0, min(1.0, (f - f0 - dl) / dur))
            p = math.sin(math.pi / 2 * t ** 1.35) ** 2
            dd, yy = lerp(d, de, p), lerp(y, ye, p)
            z = SZ(dd, yy) + lerp(off0, off1, p ** 1.4) + hop * abs(math.sin(nh * math.pi * p)) * (1 - p) ** 0.7
            locs.append((xc(yy) + dd, yy, z))
            rots.append(tuple(r0.lerp(r1, p ** 1.1)))
        bake_vec(ob, 'location', fr, locs, interp='LINEAR')
        bake_vec(ob, 'rotation_euler', fr, rots, interp='LINEAR')


def shot_s04_01():
    setup_cut()

    def fn(f):                                    # a crane: from beside a shovel on the floor up over the Cut
        u = ease_io(body_t(f))
        p = Vector((xc(-56) - 9 + lerp(0, 4, u), lerp(-58, -46, u), lerp(6.0, 30, u))) + drift(f, 0.03)
        t = Vector((xc(80) + lerp(2, 3, u), lerp(80, 110, u), lerp(16, 5, u)))
        return p, t, 24, (t - p).length, 11
    bake_camera(fn)
    for sg, k, a, b in ((-1, 0, -62, 64), (1, 0, -34, 80), (-1, 1, -48, 30), (1, 1, -34, 50)):
        rock_face(sg, k, a, b, size=1.35)
    S1, S2, S3 = shovels_cut()
    S0 = shovel('sh0', (xc(-30) + 3.0, -30, 0), math.degrees(tyaw(-30)) + 20, cab='cabgrey')
    shovel_cycle(S0, [(0, 25, 35, 0, 1), (HH + 40, 60, 50, 0, 1), (HH + 88, 60, 50, 70, 0), (N, 25, 15, 0, 0)], list(range(N)))
    shovel_cycle(S1, [(0, 0, -8, 0, 1), (40, 0, 62, 0, 1), (84, 92, 55, 0, 1), (94, 92, 55, 75, 0), (136, 0, -8, 0, 0),
                      (N, 0, 55, 0, 1)], list(range(N)))
    TA, TB, TC, TD = trains_cut()
    fr = list(range(N))
    move_train(TB, lambda f: 40 + 3.2 * f / FPS, fr)
    move_train(TC, lambda f: 200 - 2.6 * f / FPS, fr)
    for T, ph in ((TA, 0.1), (TB, 0.4), (TC, 0.7), (TD, 0.2)):
        sm_loco(T, phase=ph)
    floor_crowd()
    walker('fgw', (xc(-44) - 6, -44, 0.05), (xc(-44) + 2, -41, 0.05), 0, N - 1, seed=950)     # a tiny man under the shovel
    blast((xc(300) + FLOOR + 6.5, 300, 9.5), F_(2.9), seed=7, big=1.4)
    crunch(0.035)


_s04_02_r4 = shot_s04_02


def shot_s04_02():
    _s04_02_r4()
    rock_face(1, 0, 26, 92, size=1.3)
    rock_face(1, 1, 26, 100, toe=False, size=1.5)


def shot_s04_03():
    setup_cut()
    k, y0 = 0, 40
    zc = (k + 1) * STEP_H
    cp = Vector((xc(y0) - (FLOOR + RISER + 1.2) + 0.6, y0 + 3, zc + 1.45))
    tgt = Vector((xc(300) + 8, 300, 9))
    bake_camera(lambda f: (cp + Vector((0.2 * ease_io(body_t(f)), lerp(0, 1.6, ease_io(body_t(f))), 0)) + drift(f, 0.012),
                           tgt + Vector((-14, 0, lerp(0, 3, ease_io(body_t(f))))), 38, 9, 8))
    rock_face(-1, 1, 34, 112, size=0.7)
    flat_tread(-1, 0, 20, 130)
    rock_face(1, 0, 60, 190, toe=False, size=1.4)
    rock_face(1, 1, 70, 200, toe=False, size=1.6)
    shovels_cut()
    TA, TB, TC, TD = trains_cut()
    sm_loco(TB, phase=0.2)
    sm_loco(TC, phase=0.5)
    floor_crowd(n=14, ys=(120, 330))
    rp = random.Random(3)
    for i, (dd, yy, kind) in enumerate([(-6.0, 10, 'dig'), (-5.2, 14, 'pick'), (-6.3, 19, 'dig'), (-4.8, 24, 'pick'),
                                        (-6.0, 30, 'dig')]):
        foot = (xc(y0 + yy) - (FLOOR + RISER + BERM) + abs(dd) * 0.4 + 0.8, y0 + yy, zc)
        worker_loop(f'dc{i}', foot, 270 + rp.uniform(-20, 20), kind, seed=40 + i)
    tripod_drill('dr_fg', (xc(y0 + 16) - (FLOOR + RISER + 4.5), y0 + 16, zc), rp)
    stander('fmn', GF, (xc(y0 + 21) - (FLOOR + RISER + 2.6), y0 + 21, zc), 20, group='pb', seed=7, height=1.76)
    blast((xc(240) + FLOOR + 6.5, 240, 9.5), F_(3.08), seed=9, big=1.3)        # on "blasted" (ch 5, 5.68 s)
    for q, mk in enumerate(('r_red2', 'r_ochre')):     # broken rock along the lip, and spoil on the tread
        lip = [rp.uniform(7, 60) for _ in range(46)]
        rubble(f'lip{q}', [(xc(y0 + yy) - (FLOOR + RISER - 0.4) + rp.uniform(-0.6, 0.5), y0 + yy, zc + 0.03, rp.uniform(0.07, 0.30))
                           for yy in lip], M[mk], seed=60 + q)
        trd = [rp.uniform(7, 50) for _ in range(70)]
        rubble(f'tread{q}', [(xc(y0 + yy) - (FLOOR + RISER + rp.uniform(1, 6.6)), y0 + yy, zc + 0.01, rp.uniform(0.03, 0.09))
                             for yy in trd], M[mk], seed=70 + q)
    vs, fs = [], []                                      # trampled, darker ground on the tread
    for q in range(16):
        yy, d, rx, ry, i0 = y0 + rp.uniform(5, 46), rp.uniform(1.4, 6.4), rp.uniform(0.35, 1.1), rp.uniform(0.6, 2.2), len(vs)
        ph = rp.uniform(0, 6.3)
        for i in range(14):
            a = i * 2 * math.pi / 14
            k_ = 1 + 0.22 * math.sin(2 * a + ph) + 0.15 * math.sin(5 * a + 2 * ph)
            yq = yy + ry * k_ * math.sin(a)
            vs.append((xc(yq) - (FLOOR + RISER) - max(0.6, min(6.9, d + rx * k_ * math.cos(a))), yq, zc + 0.012 + 0.0004 * q))
        fs.append(tuple(reversed(range(i0, i0 + 14))))
    mesh_ob('tread_damp', vs, fs, surf('r5_tdamp', '#b98a62', blot=0.2, facet=0.05))
    crunch(0.030)


def shot_s04_04():
    setup_cut()
    yc = 88
    cp = Vector((xc(yc - 38) - 8.5, yc - 38, 2.5))
    tgt = Vector((xc(yc) + 9.5, yc, 9.3))
    f0 = F_(0.0)

    def shake(f):
        return Vector((0.05 * math.sin(f * 1.7), 0, 0.10 * math.sin(f * 0.9))) * ss(F_(0.6), F_(1.4), f) * (1 - ss(F_(2.6), F_(4.0), f))
    bake_camera(lambda f: (cp + Vector((0, -lerp(0, 2.0, ease_io(body_t(f))), 0)) + drift(f, 0.03) + shake(f), tgt, 25,
                           (tgt - cp).length, 11))
    slide_carve()
    rock_face(-1, 0, 50, 124, size=1.1)
    rock_face(1, 0, 34, 57)
    rock_face(1, 1, 34, 57, toe=False)
    rock_face(1, 2, 34, 57, toe=False)
    rock_face(1, 0, 120, 176, size=1.3)
    rock_face(1, 1, 121, 180, toe=False, size=1.5)
    S1, S2, S3 = shovels_cut()
    TA, TB, TC, TD = trains_cut()
    for ob in [o for o in bpy.data.objects if o.name.startswith(('ta_', 'bank_f1'))]:
        bpy.data.objects.remove(ob, do_unlink=True)      # the near train and the first shovel's bank stood in front of the slide
    TS = train('ts', 'floor2', 112, 3, loads=[0.8, 0.5, 0.3])
    sm_loco(TS, phase=0.5)
    slide_run(f0)
    for i, (tip, f1) in enumerate([(-13, 2.0), (-19, 1.85), (-9, 2.2)]):      # cars 1-3 are shoved over by the toe
        c = TS['cars'][i]
        r0, l0 = c.rotation_euler.copy(), c.location.copy()
        frc = list(range(N))

        def pk(f, f1=f1):
            t = (f - F_(f1)) / 24
            return 0.0 if t <= 0 else 1 - math.exp(-3.2 * t) * math.cos(5.5 * t)
        bake_vec(c, 'rotation_euler', frc, [(0, math.radians(tip) * pk(f), r0.z) for f in frc], interp='LINEAR')
        bake_vec(c, 'location', frc, [tuple(l0 + Vector((-0.55, 0, 0.0)) * min(1, pk(f))) for f in frc], interp='LINEAR')
    # dust BEHIND: off the upper scar and past the engine's far side; thin cards, so the slabs and the men stay readable
    rp = random.Random(8)
    for i in range(7):
        y = 70 + 7 * i
        d = rp.uniform(34, 46)
        burst(f'sdust{i}', (xc(y) + d, y, SZ(d, y) + 1), F_(0.5) + int(18 * rp.random()), n=6, up=7, spread=6, wind=(5, 4), r1=3.6,
              m=M['dust'], seed=30 + i)
    burst('sdust_far', (xc(128) + 13, 128, 1.5), F_(1.5), n=14, up=11, spread=11, wind=(5, 8), r1=5.0, m=M['dust'], seed=41)
    burst('sdust_fard', (xc(124) + 20, 124, 2.0), F_(1.2), n=8, up=8, spread=8, wind=(5, 6), r1=4.4, m=M['dustd'], seed=42)
    for i, (y, d, grp) in enumerate([(61, -1.0, 'pd'), (69, 3.2, None), (73, 2.6, 'pd'), (80, 1.2, None), (87, 3.4, 'pd'), (95, 2.2, None),
                                     (103, 3.2, None)]):
        p0 = (xc(y) + d, y, 0.02)
        fs = F_(0.8) + [26, 14, 8, 18, 2, 12, 6][i]
        stander(f'lk{i}', WK, p0, 75, frames=range(0, fs), seed=60 + i, group=grp)
        walker(f'run{i}', p0, (p0[0] - 8.5, y - 2.5, 0.02), fs, fs + 88, seed=60 + i, phase=i, frames=range(fs, N))
    stander('slfm', GF, (xc(66) - 1.5, 66, 0.02), 60, group='pb', seed=9, height=1.76)
    floor_crowd(n=8, ys=(150, 300))
    for k in range(9):                                   # a stack of spare ties and powder boxes by the near track
        box(f'sp_tie{k}', (xc(59) + 1.6 + 0.30 * (k % 5), 58.5, 0.10 + 0.14 * (k // 5)), (0.22, 2.4, 0.13), M['tie'], rot=0.04 * (k % 3) - 0.2)
    for k, (dx, y, zz) in enumerate([(4.9, 57.9, 0.22), (5.5, 58.3, 0.22), (5.2, 58.0, 0.66)]):
        box(f'sp_box{k}', (xc(60) + dx, y, zz), (0.58, 0.42, 0.44), M['plank'], rot=0.3 * k)
    crunch(0.036)


_s04_05_r4 = shot_s04_05


def shot_s04_05():
    global walker
    keep, walker = walker, lambda nm, *a, **k: None if nm == 'bw1' else keep(nm, *a, **k)
    _s04_05_r4()
    walker = keep
    o, z, _, _ = TRACKS['e2']                            # (a side-view walk coming up the lens slid: he shovels ballast instead)
    worker_loop('bw1', (xc(30) + o - 2.75, 30, z), 90, 'dig', seed=81)
    rock_face(1, 3, 6, 92, size=0.62)
    rock_face(1, 4, 6, 92, toe=False)
    o, z, _, _ = TRACKS['e2']
    flat_tread(1, 2, 0, 100)
    crunch(0.006, 0.80)
    for ob in list(bpy.data.objects):
        if ob.name.startswith('rock') and abs(ob.location.z - z) < 1.5 and 5 < ob.location.y < 75 and ob.location.x > xc(ob.location.y):
            bpy.data.objects.remove(ob, do_unlink=True)
    rp = random.Random(19)
    for q, mk in enumerate(('r_red2', 'r_tan', 'r_grey')):
        yy = [rp.uniform(18, 70) for _ in range(60)]
        rubble(f'bench{q}', [(xc(y) + o - rp.choice((rp.uniform(1.9, 2.15), rp.uniform(3.05, 3.4))), y, z + 0.01, rp.uniform(0.04, 0.13)) for y in yy], M[mk], seed=80 + q)


# ------------------------------------------------------------------ SET 5: ground that everything sits on
H5_FORM = H5
_build_ground5_r4 = build_ground5


def patch(name, verts2, faces, m, lift=0.07):
    return mesh_ob(name, [(x, y, H5(x, y) + lift) for x, y in verts2], faces, m)


def strip(name, pts, w, m, lift=0.07, nw=4):
    """a lane laid on the ground: pts = centre points, w = width"""
    vs, fs = [], []
    rp = random.Random(len(pts))
    for i, p in enumerate(pts):
        a, b = Vector(pts[max(0, i - 1)]), Vector(pts[min(len(pts) - 1, i + 1)])
        t = (b - a).normalized()
        n = Vector((-t.y, t.x))
        ww = w * rp.uniform(0.9, 1.12)
        vs += [tuple(Vector(p) + n * ww * (j / nw - 0.5)) for j in range(nw + 1)]
    for i in range(len(pts) - 1):
        for j in range(nw):
            a, b = i * (nw + 1) + j, (i + 1) * (nw + 1) + j
            fs.append((a, b, b + 1, a + 1))
    return patch(name, vs, fs, m, lift)


def blob(name, c, rx, ry, m, seed=0, lift=0.07, rings=4, n=22, rot=0.0):
    """an irregular flat patch that follows the ground"""
    rp = random.Random(seed)
    ph = [rp.uniform(0, 6.28) for _ in range(3)]
    vs, fs = [(c[0], c[1])], []
    for r in range(1, rings + 1):
        for i in range(n):
            a = 2 * math.pi * i / n
            k = (1 + 0.16 * math.sin(2 * a + ph[0]) + 0.10 * math.sin(3 * a + ph[1]) + 0.07 * math.sin(5 * a + ph[2])) * r / rings
            x, y = rx * k * math.cos(a), ry * k * math.sin(a)
            vs.append((c[0] + x * math.cos(rot) - y * math.sin(rot), c[1] + x * math.sin(rot) + y * math.cos(rot)))
    for i in range(n):
        fs.append((0, 1 + i, 1 + (i + 1) % n))
        for r in range(rings - 1):
            a, b = 1 + r * n + i, 1 + r * n + (i + 1) % n
            fs.append((a, a + n, b + n, b))
    return patch(name, vs, fs, m, lift)


M['damp'] = surf('r5_damp', '#8f7553', rough=0.7, blot=0.16, facet=0.04)
M['pud'] = surf('r5_pud', '#75674f', rough=1.0, blot=0.16, facet=0.0, spec=0.0)
for _m in ('mud', 'puddle'):                         # (low sun on any specular ground read as a white mirror)
    for _n_ in M[_m].node_tree.nodes:
        if _n_.type == 'BSDF_PRINCIPLED':
            _n_.inputs['Specular IOR Level'].default_value, _n_.inputs['Roughness'].default_value = 0.0, 1.0
M['trod'] = surf('r5_trod', '#a88c64', blot=0.18, facet=0.06)


def build_ground5():
    """r5: H5 becomes the real ground mesh (feet, posts and lanes sit on it); the road is a lane, not loose slabs"""
    _build_ground5_r4()
    g = bpy.data.objects['ground5'].data
    bvh = BVHTree.FromPolygons([v.co.copy() for v in g.vertices], [tuple(p.vertices) for p in g.polygons])

    def ground(x, y):
        h = bvh.ray_cast(Vector((x, y, 400)), Vector((0, 0, -1)))[0]
        return h.z if h else H5_FORM(x, y)
    globals()['H5'] = ground
    bpy.data.objects.remove(bpy.data.objects['p_road'], do_unlink=True)
    strip('p_road', [(2.0 * math.sin((2 + 1.5 * j) / 30.0), 2 + 1.5 * j) for j in range(95)], 5.2, M['road'])
    # puddles: shallow brown water in a damp hollow, dull (the r4 ones were mirrors)
    bpy.context.view_layer.update()
    for ob in [o for o in bpy.data.objects if o.name.startswith('puddle')]:
        c, dm = ob.location.copy(), ob.dimensions.copy()
        bpy.data.objects.remove(ob, do_unlink=True)
        pud(c.x, c.y, dm.x / 2, dm.y / 2)


def pud(x, y, rx, ry):
    sd = int(abs(x * 13 + y * 7)) + 1
    for nm, k, m, z in (('damp', 1.5, M['damp'], 0.048), ('pud', 0.9, M['pud'], 0.054)):
        o = blob(f'{nm}_{sd}', (x, y), rx * k, ry * k, m, seed=sd, lift=0.0, rot=0.3 * math.sin(sd))
        for v in o.data.vertices:
            v.co.z = z


_s05_01_r4 = shot_s05_01


def shot_s05_01():
    _s05_01_r4()
    ob = bpy.data.objects.get('puddle_big')
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
    pud(-6.0, -10.5, 1.7, 0.7)
    ee.use_ssr = False


_build_towns_r4 = build_towns


STAIR_FOOT = {}


def porch_stairs(i, x, y, yaw):
    """a real flight from the porch to the lawn (r4: a blank box in the air), a screen door at its head, stilts to the ground"""
    n, base = f'bg{i}', bpy.data.objects[f'bg{i}'].location.z
    for k in ('steps', 'bal3', 'scr3'):
        bpy.data.objects.remove(bpy.data.objects[f'{n}_{k}'], do_unlink=True)

    def w(lx, ly):
        return x + lx * math.cos(yaw) - ly * math.sin(yaw), y + lx * math.sin(yaw) + ly * math.cos(yaw)

    def bx(nm, lx, ly, z, sz, m):
        return box(f'{n}_{nm}', (*w(lx, ly), z), sz, m, rot=yaw)
    zf = base + 1.5
    bx('sdoor', 1.0, -5.6, zf + 1.5, (1.82, 0.03, 3.0), M['screen'])
    for nm, lx, z, sz in (('sd_m', 1.0, zf + 1.05, (1.0, 0.06, 0.10)), ('sd_t', 1.0, zf + 2.15, (1.82, 0.06, 0.10)), ('sd_b', 1.0, zf + 0.12, (1.0, 0.06, 0.24)),
                          ('sd_l', 0.47, zf + 1.07, (0.08, 0.06, 2.14)), ('sd_r', 1.53, zf + 1.07, (0.08, 0.06, 2.14))):
        bx(nm, lx, -5.63, z, sz, M['whitetrim'])
    k = 0
    while k < 24:
        ly, z = -5.85 - 0.30 * k, zf - 0.19 * (k + 1)
        if z < H5(*w(1.0, ly)) + 0.06:
            break
        bx(f'tread{k}', 1.0, ly, z - 0.03, (1.6, 0.34, 0.06), M['whitetrim'])
        bx(f'riser{k}', 1.0, ly + 0.14, z - 0.11, (1.5, 0.03, 0.17), M['barr2'])
        k += 1
    for s_ in (-1, 1):
        a = Vector((*w(1.0 + 0.8 * s_, -5.7), zf))
        b = Vector((*w(1.0 + 0.8 * s_, -5.7 - 0.30 * k), zf - 0.19 * k))
        beam(f'{n}_string{s_}', a - Vector((0, 0, 0.22)), b - Vector((0, 0, 0.22)), 0.07, 0.26, M['whitetrim'])
        beam(f'{n}_hand{s_}', a + Vector((0, 0, 0.9)), b + Vector((0, 0, 0.9)), 0.06, 0.08, M['whitetrim'])
        for u in (0.02, 0.5, 0.98):
            q = a.lerp(b, u)
            box(f'{n}_newel{s_}{u}', (q.x, q.y, q.z + 0.35), (0.09, 0.09, 1.15), M['whitetrim'], rot=yaw)
    STAIR_FOOT[i] = w(1.0, -5.85 - 0.30 * k - 0.9)
    for a in range(6):
        for b in range(5):
            px, py = w(-5.8 + 2.4 * a, -4.0 + 2.6 * b)
            g = H5(px, py)
            if g < base:
                box(f'{n}_leg{a}{b}', (px, py, (base + g) / 2 - 0.1), (0.25, 0.25, base - g + 0.3), M['post'], rot=yaw)
    bpy.data.objects.remove(bpy.data.objects[f'pkr{i}'], do_unlink=True)      # the rail ran across the gate
    for s_ in (-1, 1):
        for h in (0.35, 0.78):
            pa, pb = [Vector((x + s_ * d, y - 14.8, H5(x + s_ * d, y - 14.8) + h)) for d in (1.2, 10.0)]
            for q in range(6):
                u0, u1 = [Vector((lerp(pa.x, pb.x, t), y - 14.8, H5(lerp(pa.x, pb.x, t), y - 14.8) + h)) for t in (q / 6, (q + 1) / 6)]
                beam(f'pkr{i}_{s_}{h}{q}', u0, u1, 0.05, 0.07, M['whitetrim'])


def beam(nm, a, b, w_, h_, m):
    d = b - a
    o = box(nm, (a + b) / 2, (w_, h_, d.length), m)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return o


def build_towns():
    keep = M['white'], M['whitetrim']                     # at dusk, 20 m from the lens, r4's whites burnt out
    M['white'], M['whitetrim'] = surf('pc_white_g', '#c9bda6', blot=0.06), surf('pc_wtrim_g', '#d6ccb8', blot=0.05)
    _build_towns_r4()
    for i, (x, y, yaw) in enumerate([(22, 46, -0.05), (44, 52, 0.04), (28, 72, 0.0), (56, 78, 0.06)]):
        porch_stairs(i, x, y, yaw)
    M['white'], M['whitetrim'] = keep
    for ob in [o for o in bpy.data.objects if o.name.startswith(('walk', 'lawn', 'mud')) and o.type == 'MESH']:
        bpy.data.objects.remove(ob, do_unlink=True)           # flat plates hanging over the slope
    for i, (x, y) in enumerate([(22, 46), (44, 52), (28, 72), (56, 78)]):
        xs = [x - 10 + 20 * a / 14 for a in range(15)]
        ys = [y - 15 + 22 * b / 15 for b in range(16)]
        patch(f'lawn{i}', [(a, b) for b in ys for a in xs], [(b * 15 + a, b * 15 + a + 1, (b + 1) * 15 + a + 1, (b + 1) * 15 + a)
                                                             for b in range(15) for a in range(14)], M['lawn'], 0.06)
        strip(f'walk{i}', [(x + ease_io(min(1, k / 9)), y - 16 + (STAIR_FOOT[i][1] + 1.0 - y + 16) * k / 11) for k in range(12)], 1.4, M['road'], 0.11, nw=2)
    for i, (x, y) in enumerate([(-62, 52), (-34, 50), (-74, 70), (-46, 68), (-20, 66), (-60, 88), (-33, 86)]):
        blob(f'yard{i}', (x, y - 8.5), 13, 4.6, M['trod'], seed=70 + i, rings=6, n=28, lift=0.08)
        blob(f'mudp{i}', (x + 5, y - 9), 3.2, 1.4, M['damp'], seed=90 + i, lift=0.13)


def lantern(nm, p, e=120, r=0.11, col=(1.0, 0.72, 0.40)):
    L = bpy.data.lights.new(nm, 'POINT')
    L.energy, L.color, L.shadow_soft_size, L.use_shadow = e, col, 0.15, False
    link(bpy.data.objects.new(nm, L)).location = p


def shot_s05_03():
    setup_pay(dusk=True)
    aim_sun(13, 222, 6.6, (1.0, 0.66, 0.40))          # r5: round to the south-west, so the faces we see are the lit ones
    bpy.data.lights['fill'].energy = 0.5
    rp = random.Random(9)

    ze, zt = H5(9, 20) + 2.3, H5(24, 45) + 2.4

    def fn(f):        # 7 s: the barracks (1.2 s), swing and walk over, then hold the bungalows from 4.6 s to the end
        u = ease_io((body_t(f) * 7.0 - 1.2) / 3.4)
        p = Vector((lerp(-11, 9, u), lerp(15.5, 20, u), lerp(2.4, ze, u))) + drift(f, 0.02) + Vector((0, 0.35 * f / FPS, 0)) * (1 - u)
        p.y += 0.25 * max(0.0, body_t(f) * 7.0 - 3.6) * u
        t = Vector((lerp(-39, 23.5, u), lerp(52, 46, u), lerp(8.6, zt, u)))
        return p, t, 32, (t - p).length, 11
    bake_camera(fn)
    strip('lane_w', [(1.2 - 1.4 * j, 24 + 12 * math.sin(j / 30) + 0.12 * j) for j in range(48)], 3.2, M['trod'], 0.05)
    for i, (x, y, g) in enumerate([(-30, 34.0, 'pd'), (-28.8, 34.4, None), (-22, 31.0, 'pc'), (-37, 37.5, None), (-36, 37.0, 'pd'), (-26, 40.5, None),
                                   (-42, 40, 'pd'), (-45, 41, 'pc'), (-33, 42.0, None), (-19, 39, None), (-50, 43, None), (-39.5, 42.4, 'pd')]):
        stander(f'ts{i}', WK, (x, y, H5(x, y)), [80, 250, 170, 100, 260, 200, 70, 150, 215, 160, 120, 240][i], group=g, tint=tintv(rp), seed=500 + i)
    for i, (x, y, s_) in enumerate([(-27, 28.5, -1), (-47, 35.5, 1), (-16, 34, 1)]):
        walker(f'tw{i}', (x, y, H5(x, y)), (x + s_ * 8, y + 0.6, H5(x + s_ * 8, y + 0.6)), 0, N - 1, seed=520 + i, phase=i)
    for i, (x, y, yaw) in enumerate([(-62, 52, 0.18), (-34, 50, 0.12), (-46, 68, 0.15), (-20, 66, 0.08)]):
        for k in range(3):
            lx, ly = -6 + 5.5 * k + rp.uniform(-1, 1), -(8.5 / 2 + 1.0)
            wx = x + lx * math.cos(yaw) - ly * math.sin(yaw)
            wy = y + lx * math.sin(yaw) + ly * math.cos(yaw)
            stander(f'gal{i}_{k}', WK, (wx, wy, H5(x, y) - 0.2 + 4.18), rp.uniform(150, 210), group=rp.choice([None, 'pd']),
                    tint=tintv(rp), seed=800 + 3 * i + k)
            if k != 1:
                lantern(f'gl{i}_{k}', (wx + 1.6, wy - 0.4, H5(x, y) + 5.9), 130)
                lantern(f'gg{i}_{k}', (wx - 1.5, wy - 1.6, H5(wx, wy) + 2.7), 110)
    worker_loop('gardener', (33.0, 35.5, H5(33, 35.5) + 0.05), 90, 'dig', seed=901)
    for i, (x, y) in enumerate([(22, 40.6), (45.5, 46.6)]):
        stander(f'porch{i}', GK if i == 0 else GF, (*STAIR_FOOT[i], H5(*STAIR_FOOT[i]) + 0.11), 180, seed=600 + i, height=1.75)
    for i, (x, y) in enumerate([(4.5, 33), (12, 30.5)]):
        walker(f'rw{i}', (x, y, H5(x, y) + 0.05), (x - 6, y - 1, H5(x - 6, y - 1) + 0.05), 0, N - 1, seed=700 + i, phase=i)
    stander('road0', GF, (14.5, 33.5, H5(14.5, 33.5)), 60, seed=711, height=1.76)
    for ob in [o for o in bpy.data.objects if o.name.startswith('pm7')]:
        ob.hide_render = True                                # this trunk stood in front of the barracks
    crunch(0.022)
    # (no foreground palm: pm0 and pm1 already frame the bungalow)


# ------------------------------------------------------------------ a card that exists for part of a shot is hidden outside it
_realise_kit = Card.realise


def _realise_r5(self, cam_at):
    """(set11_kit holds the first / last drawing for ever: the men who turn and run were on screen twice)"""
    obs = _realise_kit(self, cam_at)
    fs = sorted(self.fr)
    for ob in obs.values():
        for f in ([fs[0] - 1] if fs[0] > 0 else []) + ([fs[-1] + 1] if fs[-1] < N - 1 else []):
            for p in ('hide_render', 'hide_viewport'):
                setattr(ob, p, True)
                ob.keyframe_insert(p, frame=f)
    return obs


Card.realise = _realise_r5


# ------------------------------------------------------------------ speed: ~7,800 objects -> a few hundred before rendering
import numpy as np
_sway_fronds_r4 = sway_fronds


def merge_static():
    """join every plain mesh that never moves on its own into one mesh per (moving parent, material). Cards, puffs, haze
    boxes, modified and animated objects are left alone. Positions are exact; only the per-object +-4 % tone jitter goes."""
    sc.frame_set(0)
    bpy.context.view_layer.update()

    def moves(o):
        return bool(o.animation_data and o.animation_data.action) or len(o.constraints) > 0

    def plain(o):
        if o.type != 'MESH' or moves(o) or o.modifiers or o.hide_render or o.name.startswith(('card', 'lv2', 'blob')) or not o.data.polygons:
            return False
        if o.data.animation_data or o.data.shape_keys or not o.data.materials or not o.visible_shadow:
            return False
        for m in o.data.materials:
            if m is None or not m.use_nodes or m.blend_method != 'OPAQUE' or 'sprite' in m.node_tree.nodes:
                return False
            if any(n.type in ('VOLUME_PRINCIPLED', 'TEX_IMAGE', 'UVMAP', 'ATTRIBUTE') for n in m.node_tree.nodes):
                return False
        return True
    groups = {}
    for o in list(bpy.data.objects):
        if not plain(o):
            continue
        a = o.parent
        while a and not moves(a):
            a = a.parent
        mats = [m.name for m in o.data.materials]
        groups.setdefault((a.name if a else '', '|'.join(mats)), []).append(o)
    before, n = len(bpy.data.objects), 0
    for (an, mats), obs in groups.items():
        if len(obs) < 2:
            continue
        anc = bpy.data.objects[an] if an else None
        inv = anc.matrix_world.inverted() if anc else Matrix.Identity(4)
        co, loops, starts, totals, mi, nv, nl = [], [], [], [], [], 0, 0
        for o in obs:
            me = o.data
            M4 = np.array(inv @ o.matrix_world)
            v = np.empty(len(me.vertices) * 3, dtype=np.float64)
            me.vertices.foreach_get('co', v)
            v = v.reshape(-1, 3) @ M4[:3, :3].T + M4[:3, 3]
            lv_ = np.empty(len(me.loops), dtype=np.int64)
            me.loops.foreach_get('vertex_index', lv_)
            st, tt, mm = (np.empty(len(me.polygons), dtype=np.int64) for _ in range(3))
            me.polygons.foreach_get('loop_start', st)
            me.polygons.foreach_get('loop_total', tt)
            me.polygons.foreach_get('material_index', mm)
            co.append(v)
            loops.append(lv_ + nv)
            starts.append(st + nl)
            totals.append(tt)
            mi.append(mm)
            nv += len(v)
            nl += len(lv_)
        me = bpy.data.meshes.new(f'mg{n}')
        me.vertices.add(nv)
        me.vertices.foreach_set('co', np.concatenate(co).ravel())
        me.loops.add(nl)
        me.loops.foreach_set('vertex_index', np.concatenate(loops).astype(np.int32))
        st = np.concatenate(starts)
        me.polygons.add(len(st))
        me.polygons.foreach_set('loop_start', st.astype(np.int32))
        me.polygons.foreach_set('loop_total', np.concatenate(totals).astype(np.int32))
        for m in obs[0].data.materials:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', np.concatenate(mi).astype(np.int32))
        me.polygons.foreach_set('use_smooth', np.zeros(len(st), dtype=bool))
        me.update(calc_edges=True)
        me.validate()
        g = link(bpy.data.objects.new(f'mg{n}_{obs[0].name}', me))
        if anc:
            parent(g, anc)
        for o in obs:
            if o.children:                               # someone hangs on it: keep the object, drop its faces
                o.hide_render = True
            else:
                bpy.data.objects.remove(o, do_unlink=True)
        n += 1
    LOG.append(f'merged {before} -> {len(bpy.data.objects)} objects')
    if os.environ.get('PROFILE'):
        import collections, re
        c = collections.Counter(re.sub(r'[\d_.-]+', '', o.name) for o in bpy.data.objects if not o.hide_render)
        LOG.append(str(c.most_common(25)))
        for kw in ({}, {'use_volumetric_shadows': False}, {'use_gtao': False}, {'mb': False}, {'vol': False}, {'casc': '2048'}):
            PROF.append(kw)


PROF = []


def profile():
    r = sc.render
    for kw in PROF:
        keep = {k: getattr(ee, k) for k in kw if hasattr(ee, k)}
        for k in keep:
            setattr(ee, k, kw[k])
        hz_ = [o for o in bpy.data.objects if o.name in ('cut_haze', 'floor_dust')]
        if 'mb' in kw:
            r.use_motion_blur = False
        if 'casc' in kw:
            ee.shadow_cascade_size = '2048'
        if 'vol' in kw:
            for o in hz_:
                o.hide_render = True
        t0 = time.time()
        sc.frame_set(60)
        t1 = time.time()
        r.filepath = os.path.join(OUT, 'prof.png')
        bpy.ops.render.render(write_still=True)
        print('SET04 PROF', kw, 'frame_set', round(t1 - t0, 2), 'render', round(time.time() - t1, 2), flush=True)
        for k, v in keep.items():
            setattr(ee, k, v)
        r.use_motion_blur, ee.shadow_cascade_size = True, '4096'
        for o in hz_:
            o.hide_render = False


def sway_fronds(amp=4.0):
    if SPACE == 'pay':                                   # on the Cut's rim the palms stand 70 m off and more: no visible sway, 2,000 keyed objects
        _sway_fronds_r4(amp)
    if not os.environ.get('NOMERGE'):
        merge_static()
