# Ep 3 ch 12 S1: a burned town on Samar, 1901 (CAM=samar12). Exec'd by allentown.py.
# ch 8's burned kit (BURNED=1 on ph_town.py) does not exist yet, so this is a stand-alone build of the pieces spec 3 S1
# asks ch 8 for: ash rectangles + charred post sets + collapsed frames, ash mounds with smoke threads and one ember,
# fence stubs, a scorched palm and banana, the roofless stone church with soot, the grey overcast; no figures.
# Layout: the lane runs along +y from the lens; the church shell faces the lane at y ~ 34.
rr = random.Random(1901)


def CAM_PUSH(t):
    """2.0 m over the 7 s shot (render 1.0-8.0 s), fast first and easing to a creep; it continues through both handles"""
    k = 3.0
    u = (t - 1.0) / 7.0
    E = lambda v: (1 - math.exp(-k * v)) / (1 - math.exp(-k))
    if u < 0:
        return 2.0 * u * k / (1 - math.exp(-k))
    if u > 1:
        return 2.0 * (1.0 + (u - 1) * k * math.exp(-k) / (1 - math.exp(-k)))
    return 2.0 * E(u)


LENS, FSTOP, SENSOR_FIT = 35.0, 8.0, 'HORIZONTAL'


def CAM_POS(f):
    return (0.0, -2.0 + CAM_PUSH(tsec(f)), 1.5)


def CAM_AIM(f):
    return (0.3, 34.0, 3.4)


def FOCUS(f):
    return (0.3, 14.0, 1.5)


EARTH_S, LANE, ASH_L, ASH_D = '#6b5f50', '#7d6d58', '#9a958c', '#4a443e'   # (fix r3: warm ash earth)
CHARC = ['#1e1b19', '#262220', '#2e2926']
CH_STONE = ['#c49a6c', '#b8895c', '#cfa77a', '#a87c52']                       # (fix r3: weathered coral stone)
SOOT = '#2a2725'
NKS = NK
gd = MB()
for i in range(40):                                           # the ground: ash-grey earth in low facets, the lane lighter
    for j in range(40):
        x0, x1 = -60 + 3 * i, -60 + 3 * (i + 1)
        y0, y1 = -10 + 3 * j, -10 + 3 * (j + 1)
        c = LANE if abs((x0 + x1) / 2) < 2.0 and y0 < 40 else rr.choice([EARTH_S, '#5e554a', '#857d72', '#3f3a35'])
        z = [rr.uniform(-0.03, 0.03) if abs((x0 + x1) / 2) > 3 else 0.0 for _ in range(4)]
        gd.quad((x0, y0, z[0]), (x1, y0, z[1]), (x1, y1, z[2]), (x0, y1, z[3]), c)
gd.build('ground_s')


def burned_house(mb, cx, cy, yaw, w=4.0, d=4.6, seed=0):
    r_ = random.Random(seed)
    R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    C = Vector((cx, cy, 0))
    T = lambda x, y, z=0.0: C + R_ @ Vector((x, y, z))
    mb.poly([T(-w / 2, -d / 2, 0.02), T(w / 2, -d / 2, 0.02), T(w / 2, d / 2, 0.02), T(-w / 2, d / 2, 0.02)], [(0, 1, 2, 3)], ASH_L)
    for k in range(14):                                       # charcoal and ash drifts in the rectangle
        mb.ico(T(r_.uniform(-w / 2, w / 2), r_.uniform(-d / 2, d / 2), 0.02), r_.uniform(0.15, 0.4), r_.choice([ASH_D, ASH_L, CHARC[1]]), sq=(1.3, 1.0, 0.25), sub=1, seed=seed * 50 + k, jit=0.3)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):       # four charred stilts, some leaning, burned to different heights
        h = r_.uniform(1.5, 2.5)
        lean = Vector((r_.uniform(-0.25, 0.25), r_.uniform(-0.25, 0.25), 0)) if r_.random() < 0.5 else Vector((0, 0, 0))
        b = T(sx * w / 2, sy * d / 2)
        mb.cyl(b, b + Vector((0, 0, h)) + lean, 0.1, 0.07, r_.choice(CHARC), n=5)
        mb.cyl(b + Vector((0, 0, h)) + lean, b + Vector((0, 0, h + 0.15)) + lean * 1.1, 0.07, 0.02, CHARC[0], n=5)   # the burned tip
    if r_.random() < 0.6:                                     # a charred floor beam still across two stilts
        b0, b1 = T(-w / 2, -d / 2, 1.0), T(w / 2, -d / 2, 1.0 + r_.uniform(-0.5, 0.1))
        mb.beam(b0, b1, 0.12, 0.12, CHARC[0])
    for k in range(6):                                        # the collapsed bamboo frame: poles fallen across the ash
        a = T(r_.uniform(-w / 2, w / 2), r_.uniform(-d / 2, d / 2), 0.05)
        b = a + R_ @ Vector((r_.uniform(-2.2, 2.2), r_.uniform(-1.0, 1.0), r_.uniform(0.0, 0.9)))
        mb.cyl(a, b, 0.035, 0.03, r_.choice(CHARC + ['#3a342c']), n=4)


bh = MB()
HOUSES = []
for side in (-1, 1):
    for k, y in enumerate((5.5, 11.5, 17.5, 23.5)):
        x = side * (5.2 + rr.uniform(-0.5, 1.2))
        burned_house(bh, x, y + rr.uniform(-0.8, 0.8), rr.uniform(-8, 8), seed=k * 2 + (side > 0))
        HOUSES.append((x, y))
        for f_ in range(5):                                   # fence stubs along the lane
            fx = side * 2.6
            fy = y - 2.5 + f_ * 1.1
            bh.cyl((fx, fy, 0), (fx + rr.uniform(-0.05, 0.05), fy, rr.uniform(0.25, 0.7)), 0.04, 0.03, rr.choice(CHARC), n=4)
# the near charred post (soft, passes out frame left) and the ash mound right of centre with its collapsed frame
bh.cyl((-0.42, -1.05, 0), (-0.38, -1.03, 1.9), 0.09, 0.07, CHARC[0], n=6)
bh.cyl((-0.38, -1.03, 1.9), (-0.36, -1.02, 2.05), 0.07, 0.02, CHARC[0], n=6)
MOUND = Vector((2.1, 7.6, 0.0))
bh.ico(MOUND + Vector((0, 0, 0.0)), 1.2, ASH_L, sq=(1.3, 1.1, 0.5), sub=2, seed=4, jit=0.12)
bh.ico(MOUND + Vector((0.4, 0.3, 0.1)), 0.5, ASH_D, sq=(1.2, 1.0, 0.5), sub=1, seed=5, jit=0.2)
for k in range(7):
    a = MOUND + Vector((rr.uniform(-0.9, 0.9), rr.uniform(-0.6, 0.6), 0.2))
    bh.cyl(a, a + Vector((rr.uniform(-1.4, 1.4), rr.uniform(-0.6, 0.6), rr.uniform(0.1, 0.8))), 0.035, 0.03, rr.choice(CHARC), n=4)
for k in range(9):                                            # more mounds down the lane (smoke sources)
    p = Vector((rr.choice((-1, 1)) * rr.uniform(3.5, 6.5), rr.uniform(7, 24), 0))
    bh.ico(p, rr.uniform(0.5, 0.8), rr.choice([ASH_L, ASH_D]), sq=(1.3, 1.1, 0.4), sub=1, seed=20 + k, jit=0.2)
# the scorched palm (bare trunk, blackened on one side) and a browned banana clump, left of the lane at 14 m
PALM = Vector((-3.6, 12.0, 0))
for k in range(10):
    a = PALM + Vector((0.03 * k, 0.0, 0.85 * k))
    b = PALM + Vector((0.03 * (k + 1) + 0.01 * k, 0.0, 0.85 * (k + 1)))
    bh.cyl(a, b, 0.17 - 0.006 * k, 0.16 - 0.006 * k, '#6e655a' if k % 2 else '#5f574d', n=7)
    bh.cyl(a + Vector((0.04, -0.05, 0)), b + Vector((0.04, -0.05, 0)), 0.15 - 0.006 * k, 0.14 - 0.006 * k, SOOT, n=5)
for k in range(5):                                            # frond stubs, burned off
    ang = 2 * math.pi * k / 5
    top = PALM + Vector((0.33, 0, 8.5))
    bh.cyl(top, top + Vector((math.cos(ang) * 0.5, math.sin(ang) * 0.5, rr.uniform(-0.3, 0.2))), 0.03, 0.01, CHARC[1], n=4)
BAN = Vector((-5.0, 13.5, 0))
for k in range(4):
    p = BAN + Vector((rr.uniform(-0.6, 0.6), rr.uniform(-0.5, 0.5), 0))
    h = rr.uniform(1.6, 2.6)
    bh.cyl(p, p + Vector((0, 0, h)), 0.1, 0.08, '#5a5240', n=6)
    for j in range(3):
        a = rr.uniform(0, 6.28)
        tip = p + Vector((math.cos(a) * 1.1, math.sin(a) * 1.1, h - rr.uniform(0.6, 1.4)))
        bh.poly([p + Vector((0, 0, h)), tip, tip + Vector((0.1, 0.1, -0.3))], [(0, 1, 2)], rr.choice(['#6b5a3a', '#5a4a32', '#7a6644']))
bh.build('burned_town')
# the roofless stone church shell at 30-40 m: facade with door and windows (sky through them), side walls, soot fans
ch = MB()
CY, CW, CH_, CD = 34.0, 14.0, 9.5, 22.0


def wall_box(mb, x0, x1, y0, y1, z0, z1, holes=()):
    """a stone wall (box) along x with rectangular holes (x0, x1, z0, z1), in courses of facets"""
    zs = sorted(set([z0, z1] + [h[2] for h in holes] + [h[3] for h in holes]))
    for za, zb in zip(zs, zs[1:]):
        xs = [x0]
        for hx0, hx1, hz0, hz1 in sorted(holes):
            if hz0 < (za + zb) / 2 < hz1:
                xs += [hx0, hx1]
        xs.append(x1)
        for xa, xb in zip(xs[0::2], xs[1::2]):
            z = za
            while z < zb - 1e-3:
                zz = min(zb, z + 0.6)
                x = xa
                while x < xb - 1e-3:
                    xx = min(xb, x + rr.uniform(0.7, 1.4))
                    mb.box(x, y0 - rr.uniform(0, 0.03), z, xx, y1, zz, rr.choice(CH_STONE))
                    x = xx
                z = zz


holes = [(-1.1, 1.1, 0.0, 3.8), (-4.8, -3.6, 3.0, 6.0), (3.6, 4.8, 3.0, 6.0), (-0.7, 0.7, 6.4, 8.0)]
wall_box(ch, -CW / 2, CW / 2, CY, CY + 0.9, 0.0, CH_, holes)
for k in range(9):                                                                                                   # the broken gable: jagged remains
    xa = -CW / 2 + k * CW / 9
    xb = xa + CW / 9
    top = CH_ + max(0.0, 2.6 * (1 - abs((xa + xb) / 2) / (CW / 2))) * rr.uniform(0.1, 0.9)
    ch.box(xa, CY, CH_, xb, CY + 0.9, top, rr.choice(CH_STONE))
ch.box(-CW / 2 - 0.4, CY - 0.4, 0, -CW / 2 + 0.6, CY + 0.9, CH_ + 0.2, CH_STONE[2])                                 # buttresses
ch.box(CW / 2 - 0.6, CY - 0.4, 0, CW / 2 + 0.4, CY + 0.9, CH_ + 0.2, CH_STONE[2])
for s_ in (-1, 1):                                                                                                   # side walls, broken tops
    x = s_ * CW / 2
    for k in range(11):
        y0 = CY + 0.9 + k * 2.0
        top = CH_ - rr.uniform(0, 2.5) - (1.5 if k > 7 else 0)
        ch.box(x - 0.45, y0, 0, x + 0.45, y0 + 2.0, top, rr.choice(CH_STONE))
        if k % 3 == 1:
            ch.box(x - 0.5, y0 + 0.6, 3.0, x + 0.5, y0 + 1.4, 6.0, '#e2cfae')       # a window opening (sky) through the side wall
ch.build('church_shell')
chr_ = MB()
smat = soft_mat('soot_fan', '#141210', alpha=0.95, emit=0.08, edge=1.0, noise=0.45)
for k, (hx0, hx1, hz0, hz1) in enumerate(holes):                                                                     # soot fans above the openings
    w = hx1 - hx0
    sf = plane(f'soot{k}', w * 3.0, 4.0, smat)
    sf.location = ((hx0 + hx1) / 2, CY - 0.06, hz1 + 0.6)
    for sx_ in (hx0 - 0.12, hx1 + 0.12):                       # charred black jambs and lintel round the opening
        chr_.box(sx_ - 0.12, CY - 0.05, hz0, sx_ + 0.12, CY + 0.05, hz1 + 0.15, CHARC[0])
    chr_.box(hx0 - 0.24, CY - 0.05, hz1, hx1 + 0.24, CY + 0.05, hz1 + 0.3, CHARC[1])
for k in range(3):                                                                                                   # soot streaks down the side walls' tops
    sf = plane(f'soot_s{k}', 2.5, 3.5, smat)
    sf.location = (-CW / 2 + 0.2 + k * 0.01, CY + 3 + k * 6, CH_ - 2.0)
    sf.rotation_euler = (0, 0, math.pi / 2)
# hills: two grey silhouettes in haze (no volcano, no cone)
hl = MB()
for layer, (dist, hgt, col) in enumerate(((160, 22, '#8d918f'), (320, 40, '#a2a5a3'))):
    pts = []
    for k in range(31):
        x = -260 + k * 520 / 30
        h = hgt * (0.55 + 0.25 * math.sin(k * 0.45 + layer) + 0.2 * math.sin(k * 1.3 + layer * 2))
        pts.append((x, h))
    for (xa, ha), (xb, hb) in zip(pts, pts[1:]):
        hl.quad((xa, dist, -2), (xb, dist, -2), (xb, dist, hb), (xa, dist, ha), col)
hl.build('hills')
# the ember: one dull glow in the mound (the only warm pixel), pulsing slowly
em = MB()
em.ico((0, 0, 0), 0.08, '#fefefe', sq=(1.4, 1.0, 0.5), sub=1)
eo = em.build('ember')
eo.location = MOUND + Vector((-0.45, -0.95, 0.32))
emm = emit_mat('ember_e', '#d9541c', 1.2)
eo.data.materials[0] = emm
_es = emm.node_tree.nodes['Emission'].inputs['Strength']
bake(emm.node_tree, 'nodes["Emission"].inputs[1].default_value', 0, [0.7 + 0.9 * (0.5 + 0.5 * math.sin(2 * math.pi * tsec(f) / 2.6)) for f in range(NK)])
# smoke threads: 6 sources, each a column of soft puffs rising, widening and fading, each with its own lean and speed
smk = soft_mat('smoke_thread', '#3a3632', alpha=0.85, emit=0.9, edge=0.95, noise=0.55)
SRC = [MOUND + Vector((0.1, 0.2, 0.3))] + [Vector((x, y, 0.3)) for x, y in ((-5.5, 9.0), (4.8, 13.0), (-4.2, 19.0), (6.0, 22.0), (-6.5, 26.5))]
for si, src in enumerate(SRC):
    r_ = random.Random(si * 13 + 2)
    rise = r_.uniform(0.35, 0.7)
    lean = Vector((r_.uniform(0.08, 0.3), r_.uniform(-0.05, 0.05), 0))
    life = r_.uniform(5.0, 8.0)
    n_ = 12
    for k in range(n_):
        pl = plane(f'smoke{si}_{k}', 0.7, 0.9, smk)
        off = life * k / n_
        loc, scl, al = [], [], []
        for f in range(NK):
            u = ((tsec(f) + off) % life) / life
            h = rise * u * life
            p = src + Vector((0, 0, h)) + lean * h + Vector((0.12 * math.sin(2 * math.pi * (u * 1.7 + si * 0.3)), 0, 0)) * h * 0.3
            loc.append(tuple(p))
            s = (0.5 + 2.6 * u) * (1.0 if si else 0.9)
            scl.append((s, s, s * 1.3))
            al.append(min(1.0, u * 8) * (1 - u) ** 1.5)
        bake_obj(pl, loc, 'location')
        bake_obj(pl, scl, 'scale')
        bake(pl, 'color', 3, al)
        pl.rotation_euler = (0, 0, face_rz(src, (0, -2, 0)))
# ash flecks drifting left to right
fm = emit_mat('fleck_e', '#b9b6ae', 0.9)
fm2 = emit_mat('fleck_d', '#3a3632', 0.6)
for k in range(36):
    fb = MB()
    fb.poly([(0, 0, 0), (0.012, 0, 0.004), (0.016, 0, -0.006), (0.004, 0, -0.008)], [(0, 1, 2, 3)], '#fefefe')
    o = fb.build(f'fleck{k}')
    o.data.materials[0] = fm if k % 3 else fm2
    p0 = Vector((rr.uniform(-6, 2), rr.uniform(0.5, 9.0), rr.uniform(0.3, 3.2)))
    v = Vector((rr.uniform(0.35, 0.8), rr.uniform(-0.05, 0.1), rr.uniform(-0.08, 0.05)))
    ph = rr.uniform(0, 6.28)
    bake_obj(o, [tuple(p0 + v * (f / FPS) + Vector((0, 0, 0.08 * math.sin(1.7 * f / FPS + ph)))) for f in range(NK)], 'location')
    bake_obj(o, [(2.0 * f / FPS + ph, 1.3 * f / FPS, 0.7 * f / FPS) for f in range(NK)], 'rotation_euler')
# the smoke veil (head): 7 large soft cards 0.6-2.5 m from the lens, parting sideways and thinning; gone by 2.5 s
vm = soft_mat('veil', '#9a9a94', alpha=0.7, emit=1.0, edge=0.75, noise=0.7)
for k in range(7):
    r_ = random.Random(400 + k)
    dist = 0.6 + 1.9 * k / 6
    side = -1 if k % 2 else 1
    x0 = r_.uniform(-0.3, 0.3)
    z0 = 1.5 + r_.uniform(-0.25, 0.25)
    sz = dist * 2.2
    pl = plane(f'veil{k}', sz, sz * 0.8, vm)
    loc, al, scl = [], [], []
    for f in range(NK):
        t = tsec(f)
        u = smooth((t - 0.85 - 0.01 * k) / 0.5)          # (fix r3: a haze that clears in ~12 frames, f20-f33)
        cam_y = -2.0 + CAM_PUSH(t)
        loc.append((x0 + side * u * dist * 1.4, cam_y + dist + u * 0.6, z0 + 0.15 * u))
        al.append((1 - u) ** 1.4)
        scl.append((1 + 0.5 * u, 1, 1 + 0.3 * u))
    bake_obj(pl, loc, 'location')
    bake_obj(pl, scl, 'scale')
    bake(pl, 'color', 3, al)
    pl.rotation_euler = (0, 0, 0)


# ---------------------------------------------------------------- light: flat overcast, grey, desaturated
sun.hide_render = False
sun.data.energy = float(os.environ.get('SUNE', '3.4'))
sun.data.color = (1.0, 0.78, 0.55)                        # (fix r3: a warm, low morning sun: long shadows)
sun.data.angle = math.radians(1.5)
sun.rotation_euler = Vector((-0.85, 0.32, -0.2)).normalized().to_track_quat('-Z', 'Y').to_euler()
_rp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
_rp.color_ramp.elements[0].color = lin('#e0c79c')
_rp.color_ramp.elements[1].color = lin('#9fb0bf')
band = plane('smoke_band', 260, 40, soft_mat('band', '#6e6d6a', alpha=0.55, emit=1.0, edge=1.0, noise=0.4))
band.location = (140, 240, 18)
band.rotation_euler = (0, 0, math.radians(-20))
LKM = {'__name__': 'look'}
exec(compile(open(os.path.join(ROOT, 'ep1', 'blender', 'look.py'), encoding='utf-8').read(), os.path.join(ROOT, 'ep1', 'blender', 'look.py'), 'exec'), LKM)
RULES = {c: (0.08, 1.0, 0.6, 0.9) for c in CH_STONE}
LKM['finish'](sc, rules=RULES, haze=(14.0, 240.0, float(os.environ.get('HAZE', '0.42'))), shadow_fill='#8a9bb0', fill_strength=float(os.environ.get('AMB', '0.75')))
ctn = sc.node_tree
mixn = [n for n in ctn.nodes if n.type == 'MIX_RGB'][0]
mixn.inputs[2].default_value = lin('#d4c09e')
sc.eevee.use_soft_shadows = True
sc.eevee.shadow_cascade_size = '4096'
sun.data.shadow_cascade_max_distance = 80
os.environ.setdefault('LOOK_V2_MOOD', 'day')

chr_.build('char_frames')
# ---------------------------------------------------------------- fix r3: richer dressing
vg = MB()
GREEN = ['#5f7a3e', '#6d8746', '#56703a', '#7a8f4a']
for k in range(26):                                           # vegetation: ferns and shrubs in the wall's ledges and at its foot
    if k < 12:
        p = Vector((rr.uniform(-CW / 2, CW / 2), CY - 0.1, rr.uniform(0.0, 0.3)))
    elif k < 20:
        p = Vector((rr.uniform(-CW / 2, CW / 2), CY + 0.45, CH_ + rr.uniform(-0.3, 1.2)))
    else:
        p = Vector((rr.choice((-1, 1)) * CW / 2, CY + rr.uniform(1, 18), rr.uniform(4, 7)))
    vg.ico(p, rr.uniform(0.25, 0.6), rr.choice(GREEN), sq=(1.3, 1.0, 0.8), sub=1, seed=300 + k, jit=0.35)
vg.build('vegetation')


def burnt_palm(mb, base, h, lean, seed):
    """a burnt palm: a blackened trunk and a crown of drooping, scorched fronds"""
    r_ = random.Random(seed)
    top = base + Vector((lean[0], lean[1], h))
    n = 9
    for k in range(n):
        a = base.lerp(top, k / n) + Vector((0, 0, 0)) * 0
        b = base.lerp(top, (k + 1) / n)
        mb.cyl(a, b, 0.17 - 0.006 * k, 0.16 - 0.006 * k, '#4a4038' if k % 2 else '#3a322c', n=7)
    for k in range(r_.randint(6, 9)):
        ang = 2 * math.pi * k / 8 + r_.uniform(-0.3, 0.3)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        L = r_.uniform(1.6, 2.6)
        pts = [top + d * (L * u) + Vector((0, 0, 0.5 * u - 2.2 * u * u)) for u in (0, 0.3, 0.6, 1.0)]
        side = Vector((-d.y, d.x, 0))
        for u, (pa, pb) in enumerate(zip(pts, pts[1:])):
            w = 0.28 * (1 - u / 3)
            col = r_.choice(['#5c4a30', '#3f3428', '#6e5a3a', '#2c2622'])
            mb.quad(pa - side * w, pb - side * w * 0.7, pb + side * w * 0.7, pa + side * w, col)
            mb.quad(pa + side * w, pb + side * w * 0.7, pb - side * w * 0.7, pa - side * w, col)


pb_ = MB()
for k, (x, y, h, lean) in enumerate(((-7.5, 16.0, 9.5, (0.6, 0.0)), (8.0, 20.0, 10.5, (-0.4, 0.3)), (-10.0, 27.0, 8.0, (0.2, 0.2)), (11.5, 9.0, 8.8, (-0.5, -0.2)))):
    burnt_palm(pb_, Vector((x, y, 0)), h, lean, 900 + k)
# foreground: a toppled charred stilt frame (left) and a tall charred post (right), both beyond the push's reach
for a, b in (((-2.4, 3.0, 0.1), (-0.6, 3.8, 0.35)), ((-2.2, 3.6, 0.05), (-1.0, 2.6, 1.1)), ((-1.8, 2.7, 0.1), (-1.9, 4.2, 0.12)), ((-0.9, 3.5, 0.0), (-1.0, 3.4, 1.3))):
    pb_.beam(a, b, 0.13, 0.13, CHARC[0])
pb_.cyl((1.15, 2.6, 0), (1.1, 2.62, 2.6), 0.11, 0.08, CHARC[1], n=6)
pb_.cyl((1.1, 2.62, 2.6), (1.08, 2.63, 2.8), 0.08, 0.02, CHARC[0], n=6)
pb_.beam((1.1, 2.62, 1.0), (2.6, 2.9, 0.2), 0.1, 0.1, CHARC[0])
pb_.build('palms_fg')
for k in range(7):                                             # more embers in the ash, each on its own slow pulse
    ek = MB()
    ek.ico((0, 0, 0), rr.uniform(0.035, 0.06), '#fefefe', sq=(1.4, 1.0, 0.4), sub=1)
    o = ek.build(f'ember{k}')
    hx, hy = HOUSES[rr.randrange(len(HOUSES))]
    o.location = (hx + rr.uniform(-1.2, 1.2), hy + rr.uniform(-1.4, 1.4), 0.06)
    m_ = emit_mat(f'ember_m{k}', '#e0601e', 1.0)
    o.data.materials[0] = m_
    ph = rr.uniform(0, 6.28)
    bake(m_.node_tree, 'nodes["Emission"].inputs[1].default_value', 0, [0.6 + 1.0 * (0.5 + 0.5 * math.sin(2 * math.pi * tsec(f) / rr.uniform(2.0, 3.4) + ph)) for f in range(NK)])
