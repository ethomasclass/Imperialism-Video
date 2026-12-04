# Ep 3 ch 12: Zion church, the gable end at night, the Conestoga and its team (A1, CAM=door). Exec'd by allentown.py.
# Origin D = the centre of the door threshold at ground level; the gable wall is the plane y = 0, facing -y.
rr = random.Random(1773)
STONES = ['#6f6a60', '#7d766a', '#625d55', '#857c6c', '#76695a', '#8a8070']
QUOIN, MORTAR = '#a39b8a', '#b3ad9c'
EARTH_C = ['#4a5260', '#475061', '#4f5562']
WOOD_D, WOOD_L = '#4a3a2c', '#5e4a36'
PLASTER_I = '#e2d9c4'
TH = 0.32                                                    # the threshold's height (two steps)
DOOR_W, DOOR_H = 1.25, 2.2
WINS = [(-3.4, 1.6, 0.9, 1.3), (3.4, 1.6, 0.9, 1.3)]         # (centre x, sill, width, height)


def stone_wall(mb, O, U, N, length, height, holes, quoin_ends=True, seed=0, zmax=None):
    """rubble fieldstone: rows of individual stones as low-relief facets on a lime mortar plane.
    O origin (bottom left), U along the wall, N the outward normal; holes [(u0, u1, z0, z1)]"""
    O, U, N = Vector(O), Vector(U).normalized(), Vector(N).normalized()
    r_ = random.Random(seed)
    Z = Vector((0, 0, 1))
    P = lambda u, z, d=0.0: O + U * u + Z * z + N * d
    zt = zmax or height
    # mortar, cut round the holes (as horizontal bands)
    cuts = sorted(set([0.0, zt] + [h[2] for h in holes] + [h[3] for h in holes]))
    for za, zb in zip(cuts, cuts[1:]):
        xs = [0.0]
        for u0, u1, z0, z1 in sorted(holes):
            if z0 < (za + zb) / 2 < z1:
                xs += [u0, u1]
        xs.append(length)
        for ua, ub in zip(xs[0::2], xs[1::2]):
            mb.quad(P(ua, za), P(ub, za), P(ub, zb), P(ua, zb), MORTAR)
    n = 0
    z = 0.0
    q = 0.5
    while z < zt - 0.05:
        h = r_.uniform(0.24, 0.42)
        u = r_.uniform(-0.2, 0.0)
        row = 0
        while u < length:
            w = r_.uniform(0.28, 0.62)
            ua, ub, za, zb = max(0.0, u) + 0.015, min(length, u + w) - 0.015, z + 0.015, min(zt, z + h) - 0.015
            u += w
            if ub - ua < 0.08:
                continue
            if quoin_ends and (ua < q or ub > length - q):
                continue
            if any(ua < u1 + 0.02 and ub > u0 - 0.02 and za < z1 + 0.02 and zb > z0 - 0.02 for u0, u1, z0, z1 in holes):
                continue
            za += r_.uniform(0.0, 0.045)                       # random rubble: stones sit high and low in the course
            zb -= r_.uniform(0.0, 0.055)
            d = r_.uniform(0.03, 0.08)
            ins = min(0.12, (ub - ua) * 0.3, (zb - za) * 0.45)
            j = [r_.uniform(-0.6, 1.0) * ins for _ in range(8)]
            ring = [(ua + ins + j[0], za), (ub - ins - j[1], za + r_.uniform(0, 0.03)), (ub, za + ins + j[2]), (ub - r_.uniform(0, 0.03), zb - ins - j[3]),
                    (ub - ins - j[4], zb), (ua + ins + j[5], zb - r_.uniform(0, 0.03)), (ua, zb - ins - j[6]), (ua + r_.uniform(0, 0.03), za + ins + j[7])]
            back = [P(a, b) for a, b in ring]
            cu, cz = (ua + ub) / 2, (za + zb) / 2
            front = [P(cu + (a - cu) * 0.86, cz + (b - cz) * 0.8, d) for a, b in ring]
            fs = [tuple(range(8, 16))] + [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)]
            mb.poly(back + front, [tuple(reversed(f)) for f in fs] if U.cross(Z).dot(N) > 0 else fs, r_.choice(STONES))
            n += 1
        z += h
    if quoin_ends:                                           # dressed quoins, alternating long and short
        for end in (0, 1):
            z = 0.0
            k = 0
            while z < zt - 0.05:
                h = 0.34
                L = 0.62 if (k + end) % 2 == 0 else 0.42
                ua, ub = (0.0, L) if end == 0 else (length - L, length)
                mb.poly([P(ua, z + 0.01, 0.0), P(ub, z + 0.01, 0.0), P(ub, min(zt, z + h) - 0.01, 0.0), P(ua, min(zt, z + h) - 0.01, 0.0),
                         P(ua, z + 0.01, 0.07), P(ub, z + 0.01, 0.07), P(ub, min(zt, z + h) - 0.01, 0.07), P(ua, min(zt, z + h) - 0.01, 0.07)],
                        [(4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)], QUOIN)
                z += h
                k += 1
    return n


# ---------------------------------------------------------------- the gable wall and the left side wall
gw = MB()
holes = [(5.8 - DOOR_W / 2, 5.8 + DOOR_W / 2, 0.0, TH + DOOR_H)] + [(5.8 + cx - w / 2, 5.8 + cx + w / 2, s, s + h) for cx, s, w, h in WINS]
ns = stone_wall(gw, (-5.8, 0, 0), (1, 0, 0), (0, -1, 0), 11.6, 7.5, holes, seed=3)
ns2 = stone_wall(gw, (-5.8, 13.4, 0), (0, -1, 0), (-1, 0, 0), 13.4, 5.2, [(3.0, 3.9, 1.6, 2.9), (8.2, 9.1, 1.6, 2.9)], seed=5)
print('CH12 stones: gable', ns, 'side', ns2, flush=True)
# the wall's thickness at the openings (reveals) and the flat stone lintel over the door
for u0, u1, z0, z1 in [(-DOOR_W / 2, DOOR_W / 2, 0.0, TH + DOOR_H)] + [(cx - w / 2, cx + w / 2, s, s + h) for cx, s, w, h in WINS]:
    gw.box(u0 - 0.02, 0.0, z1, u1 + 0.02, 0.6, z1 + 0.02, '#77706a')
    for x in (u0, u1):
        gw.box(x - 0.01, 0.0, z0, x + 0.01, 0.6, z1, '#7a7369')
gw.box(-0.95, -0.08, TH + DOOR_H, 0.95, 0.05, TH + DOOR_H + 0.34, QUOIN)          # the lintel
for cx, s, w, h in WINS:                                                            # flat arches: voussoirs over the windows
    for k in range(7):
        a = (k - 3) * 0.13
        x = cx + (k - 3) * w / 6.2
        gw.obox((x, -0.04, s + h + 0.15), (w / 14 + 0.005, 0.05, 0.16), (0, math.degrees(a), 0), QUOIN)
    gw.box(cx - w / 2 - 0.08, -0.1, s - 0.07, cx + w / 2 + 0.08, 0.05, s, QUOIN)      # sill
# the roof on the side wall (eaves at 5.2; only its edge ever shows)
gw.poly([(-6.2, 13.6, 5.15), (-6.2, -0.3, 5.15), (-3.0, -0.3, 7.4), (-3.0, 13.6, 7.4)], [(0, 1, 2, 3)], '#2f2b29')
gw.box(-6.2, -0.35, 5.0, -5.6, 13.6, 5.2, '#3a3029')
gw.build('church_walls')

# ---------------------------------------------------------------- the door: two plank leaves opened flat against the wall
dw = MB()
for side in (-1, 1):
    x0 = side * DOOR_W / 2
    for k in range(5):
        a = x0 + side * k * DOOR_W / 10
        b = x0 + side * (k + 1) * DOOR_W / 10 - side * 0.006
        dw.box(a, -0.12, TH, b, -0.07, TH + DOOR_H, WOOD_D if k % 2 else WOOD_L)
    for z in (TH + 0.35, TH + DOOR_H - 0.35):                                         # strap hinges
        dw.box(x0 + side * 0.02, -0.13, z - 0.03, x0 + side * 0.55, -0.12, z + 0.03, IRON)
# the steps: two stone slabs
dw.box(-0.9, -1.0, 0.0, 0.9, -0.5, 0.16, '#8a8478')
dw.box(-0.9, -0.5, 0.16, 0.9, 0.05, TH, '#958f83')
dw.box(-0.9, 0.05, TH - 0.02, 0.9, 0.6, TH, '#8a8478')                                 # the threshold stone
# the interior stub (3 m): boards, whitewash, lit amber
for k in range(10):
    y0 = 0.6 + k * 0.3
    dw.box(-2.0, y0, TH - 0.03, 2.0, y0 + 0.29, TH, rr.choice(['#a87a4a', '#9a6e42', '#b5874f']))
dw.box(-2.0, 3.6, TH, 2.0, 3.7, 4.0, PLASTER_I)
dw.box(-2.1, 0.6, TH, -2.0, 3.7, 4.0, PLASTER_I)
dw.box(2.0, 0.6, TH, 2.1, 3.7, 4.0, PLASTER_I)
dw.box(-2.1, 0.6, 3.0, 2.1, 3.7, 3.1, '#8a7a62')
bench_ = MB()
dw.box(-1.6, 2.9, TH, -0.2, 3.3, TH + 0.45, '#6e5236')                                 # a bench inside
# shutters closed in the windows; the left one with a thin amber line at the gap
for cx, s, w, h in WINS:
    for k in range(6):
        a = cx - w / 2 + k * w / 6
        dw.box(a + 0.004, 0.12, s, a + w / 6 - 0.004, 0.17, s + h, WOOD_D if k % 2 else '#544232')
dw.build('door_steps')
amber = emit_mat('amber_line', '#ffb060', 3.0)
ln = plane('shutter_gap', 0.012, 1.2, amber)
ln.location = (-3.4, 0.11, 1.6 + 0.65)
# straw on the steps and over the threshold, a wisp trail to the wagon
sw = MB()
STRAW_T = ['#c9ab62', '#b8964f', '#d9bf7a']
for k in range(420):
    t = rr.random() ** 1.6
    base = Vector((0.0, 0.3, TH)).lerp(Vector((-1.6, -2.7, 0.0)), t)
    p = base + Vector((rr.gauss(0, 0.35 * (1 - t) + 0.12), rr.gauss(0, 0.2), 0))
    z = TH if p.y > -0.5 and p.y < 0.6 and abs(p.x) < 0.9 else (0.16 if -1.0 < p.y <= -0.5 and abs(p.x) < 0.9 else 0.0)
    if p.y > 0.05:
        z = TH
    p.z = z + 0.004
    a = rr.uniform(0, 6.28)
    d = Vector((math.cos(a), math.sin(a), rr.uniform(0, 0.08))) * rr.uniform(0.08, 0.22)
    sw.tri(p, p + d, p + d * 0.5 + Vector((0.008, 0.008, 0.006)), rr.choice(STRAW_T))
sw.build('straw_steps')

# ---------------------------------------------------------------- the yard: packed earth, ruts, grass tufts, a mounting stone
gd = MB()
G0, G1, NG = -60.0, 60.0, 48
gv = {}
for i in range(NG + 1):
    for j in range(NG + 1):
        x = G0 + (G1 - G0) * i / NG
        y = -60.0 + 120.0 * j / NG
        gv[i, j] = Vector((x, y, 0.0 if (abs(x) < 8 and -12 < y < 1) else rr.uniform(-0.04, 0.04)))
for i in range(NG):
    for j in range(NG):
        y_ = -60.0 + 120.0 * (j + 0.5) / NG
        if y_ > 0.5 and abs(G0 + (G1 - G0) * (i + 0.5) / NG) < 6.5:
            continue
        c = rr.choice(EARTH_C)
        gd.quad(gv[i, j], gv[i + 1, j], gv[i + 1, j + 1], gv[i, j + 1], c)
for side in (-0.7, 0.7):                                       # wheel ruts curving from the road to the door
    pts = []
    for k in range(40):
        t = k / 39
        x = -30 + 29.0 * t + 6 * math.sin(math.pi * t)
        y = -14 + 13.0 * t - 4 * math.sin(math.pi * t) * 0.6
        pts.append(Vector((x, y + side, 0.006)))
    for a, b in zip(pts, pts[1:]):
        d = (b - a).normalized()
        n_ = Vector((-d.y, d.x, 0)) * 0.09
        gd.quad(a - n_, b - n_, b + n_, a + n_, '#3b4250')
for k in range(80):                                            # grass tufts at the wall foot and the yard edges
    x = rr.uniform(-5.6, 5.6) if k < 50 else rr.uniform(-20, 12)
    y = rr.uniform(-0.35, -0.08) if k < 50 else rr.uniform(-20, -6)
    if abs(x) < 1.0 and k < 50:
        continue
    for b in range(5):
        a = rr.uniform(0, 6.28)
        h = rr.uniform(0.08, 0.22)
        gd.tri((x, y, 0), (x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), 0), (x + 0.06 * math.cos(a), y + 0.06 * math.sin(a), h), rr.choice(['#4e5a44', '#5a6448', '#45503e']))
gd.box(-1.9, -1.3, 0.0, -1.3, -0.8, 0.42, '#7a7468')           # mounting stone
gd.build('yard')

# ---------------------------------------------------------------- the Conestoga and the team
# (spec 2b puts the rear axle at (-1.5, -3.0) with the tongue along (-0.94, -0.34) and the camera at (-13, -9): from there
# the team lines up across the sightline and hides the door at every point of the truck. A search over layouts
# (NOTES_ch12.md) found none with the spec camera that keeps the leader's head big in the left third AND the door clear,
# so the camera is moved round to face the gable (16 deg off square) and the team points toward the lens's left.
WAG_R = Vector((-2.25, -2.25, 0))
F = Vector((math.cos(math.radians(261)), math.sin(math.radians(261)), 0)).normalized()
NEAR = Vector((-F.y, F.x, 0))                                  # wagon local +y (toward the lens)
WAGON = conestoga('wagon', (WAG_R.x, WAG_R.y), F)
WM = Matrix.Translation(WAG_R) @ Matrix.Rotation(math.atan2(F.y, F.x), 4, 'Z')
mk = MB()                                                      # the musket leaning on the rear wheel (nobody holds it)
mk.beam((0.25, 1.35, 0.0), (-0.15, 1.12, 1.4), 0.035, 0.05, '#4a3424')
mk.beam((-0.08, 1.16, 1.15), (-0.2, 1.1, 1.55), 0.018, 0.018, IRON)
mk.build('musket', WAGON)
YAW = math.atan2(F.y, F.x)
TEAM = [('near_wheeler', 5.5, -0.5, 'dkbrown', False, (), True), ('off_wheeler', 5.5, 0.5, 'bay2', False, ('HR', 'FR'), True),
        ('near_leader', 8.2, -0.5, 'bay', True, (), False), ('off_leader', 8.2, 0.5, 'chestnut', False, (), False)]
HORSES = {}
TOSS_T = float(os.environ.get('TOSS_T', '13.1'))                # (spec 14.9 s: by then the truck has taken his head out of frame)
T0_ = tsec(0)
for i, (nm, lx, ly, coat, blaze, socks, wh) in enumerate(TEAM):
    p = WM @ Vector((lx, ly, 0))
    H = horse77(nm, coat=coat, blaze=blaze, socks=socks, wheeler=wh, loc=p, yaw=YAW, seed=i + 1)
    cock = {1: int(1.4 * FPS), 3: int(3.6 * FPS)}.get(i)
    horse_idle(H, NK, T0_, toss_t=TOSS_T if nm == 'near_leader' else None, cock=cock)
    HORSES[nm] = H
# the fixed harness pieces in the wagon's frame: doubletrees, singletrees, the neck yoke, the lead chain
hn = MB()
hn.beam((4.2, -0.75, 0.75), (4.2, 0.75, 0.75), 0.07, 0.06, '#6e5236')                  # wheelers' doubletree
hn.beam((7.3, -0.75, 0.85), (7.3, 0.75, 0.85), 0.07, 0.06, '#6e5236')                  # leaders' doubletree
for x_, z_ in ((4.3, 0.76), (7.4, 0.86)):
    for s_ in (-0.5, 0.5):
        hn.beam((x_, s_ - 0.35, z_), (x_, s_ + 0.35, z_), 0.05, 0.045, '#87674a')        # singletrees
hn.beam((6.6, -0.6, 1.05), (6.6, 0.6, 1.05), 0.06, 0.06, '#6e5236')                    # the neck yoke
hn.build('harness_fixed', WAGON)
hn2 = MB()
hn2.cyl((6.9, 0, 1.0), (7.3, 0, 0.85), 0.012, 0.012, CHAIN, n=4)                       # the lead chain
hn2.build('lead_chain', WAGON)


def W(p):
    return WM @ Vector(p)


# traces (per frame from each horse's hames to its singletree), the jerk line (near leader's bit -> a ring on the near
# wheeler's hames -> a loop hung there), the neck-yoke straps
TR = []
for nm, H in HORSES.items():
    lx = 5.5 if 'wheeler' in nm else 8.2
    ly = -0.5 if nm.startswith('near') else 0.5
    st = 4.3 if 'wheeler' in nm else 7.4
    z_ = 0.76 if 'wheeler' in nm else 0.86
    for s_ in (-1, 1):
        TR.append((H, (0.0, s_ * 0.27, 0.05), W((st, ly + s_ * 0.33, z_)), f'trace_{nm}_{s_}'))
rec = {k[3]: [] for k in TR}
jl, nose = [], {nm: [] for nm in HORSES}
for f in range(NK):
    sc.frame_set(f)
    for H, hl, end, key in TR:
        a = H['neck'].matrix_world @ Vector(hl)
        rec[key].append((a, end))
    nl, nw = HORSES['near_leader'], HORSES['near_wheeler']
    bit = nl['head'].matrix_world @ Vector((0.39, -0.09, -0.47))   # the near side is frame left (local -y)
    ring = nw['neck'].matrix_world @ Vector((0.12, -0.22, 0.36))
    jl.append((bit, ring))
    for nm, H in HORSES.items():
        nose[nm].append(H['head'].matrix_world @ Vector((0.47, 0.0, -0.53)))
sc.frame_set(0)
for key, seq in rec.items():
    rope(key, (lambda f, seq=seq: [seq[f][0], seq[f][0].lerp(seq[f][1], 0.5) + Vector((0, 0, -0.06)), seq[f][1]]), 0.012, CHAIN, NK)
rope('jerk_line', lambda f: [jl[f][0], jl[f][0].lerp(jl[f][1], 0.5) + Vector((0, 0, -0.22)), jl[f][1], jl[f][1] + Vector((0.02, -0.02, -0.25)),
                             jl[f][1] + Vector((0.08, 0.05, -0.32)), jl[f][1] + Vector((0.1, 0.04, -0.02))], 0.007, '#6e5a3e', NK)
# breath steam: a soft puff from the nostrils every 3-4 s, rising and fading in 1.2 s, lit blue
pm = soft_mat('steam', '#b8c8e2', alpha=0.85, emit=0.95, edge=0.9, noise=0.4)
for i, (nm, H) in enumerate(HORSES.items()):
    r_ = random.Random(i * 17 + 5)
    t = r_.uniform(0.2, 2.5)
    k = 0
    while t < NK / FPS:
        f0 = int(t * FPS)
        pf = plane(f'steam_{nm}_{k}', 0.22, 0.22, pm)
        loc, scl, col = [], [], []
        for f in range(NK):
            u = (f - f0) / (1.2 * FPS)
            src = nose[nm][min(max(f0, 0), NK - 1)]
            if u < 0 or u > 1:
                loc.append(tuple(src)); scl.append((0.01, 0.01, 0.01)); col.append(0.0)
                continue
            loc.append(tuple(src + F * (0.25 * u) + Vector((0, 0, 0.3 * u * u + 0.05 * u))))
            s = 0.4 + 1.3 * u
            scl.append((s, s, s))
            col.append(min(1.0, u * 6) * (1 - u) ** 1.3)
        bake_obj(pf, loc, 'location')
        bake_obj(pf, scl, 'scale')
        bake(pf, 'color', 3, col)
        pf.rotation_euler = (0, 0, face_rz((0, 0, 0), (-0.82, -0.57, 0)))
        t += r_.uniform(3.0, 4.0)
        k += 1

# ---------------------------------------------------------------- beyond: log house, stone house, trees, rail fence, ridge, moon
CAMP0 = Vector((-2.02, -14.36, 1.4))
FWD = (Vector((0, 0, 1.3)) - CAMP0).normalized()
FWD2 = Matrix.Rotation(math.radians(11), 3, 'Z') @ Vector((FWD.x, FWD.y, 0)).normalized()   # the door 11 deg right of centre


def bearing(deg, dist, z=0.0):
    """a point `dist` m from the first camera, `deg` to the left of its axis"""
    R_ = Matrix.Rotation(math.radians(deg), 3, 'Z')
    p = CAMP0 + (R_ @ FWD2) * dist
    return Vector((p.x, p.y, z))


bh = MB()
c = bearing(24, 48)                                            # the log house
yaw = math.degrees(math.atan2(FWD2.y, FWD2.x)) + 70
Rb = Matrix.Rotation(math.radians(yaw), 3, 'Z')
for k in range(12):
    z = 0.12 + k * 0.24
    for s_ in (-1, 1):
        bh.cyl(c + Rb @ Vector((-3.4, s_ * 2.6, z)), c + Rb @ Vector((3.4, s_ * 2.6, z)), 0.13, 0.13, '#3c3128', n=6)
        bh.cyl(c + Rb @ Vector((s_ * 3.1, -2.9, z + 0.12)), c + Rb @ Vector((s_ * 3.1, 2.9, z + 0.12)), 0.13, 0.13, '#352b23', n=6)
bh.poly([c + Rb @ Vector(v) for v in ((-3.7, -3.1, 2.9), (3.7, -3.1, 2.9), (3.7, 0, 4.8), (-3.7, 0, 4.8))], [(0, 1, 2, 3)], '#2b2724')
bh.poly([c + Rb @ Vector(v) for v in ((-3.7, 3.1, 2.9), (3.7, 3.1, 2.9), (3.7, 0, 4.8), (-3.7, 0, 4.8))], [(3, 2, 1, 0)], '#2b2724')
bh.box(*(c + Rb @ Vector((1.2, -2.8, 2.0))), *(c + Rb @ Vector((1.6, -2.7, 3.1))), '#262220')    # chimney stub
bh.build('log_house')
c2 = bearing(15, 66)                                           # the stone house, one window faintly amber
sh = MB()
sh.box(c2.x - 4, c2.y - 3, 0, c2.x + 4, c2.y + 3, 5.0, '#4e4b47')
sh.poly([(c2.x - 4.2, c2.y - 3.2, 5.0), (c2.x + 4.2, c2.y - 3.2, 5.0), (c2.x + 4.2, c2.y, 7.2), (c2.x - 4.2, c2.y, 7.2)], [(0, 1, 2, 3)], '#2d2a28')
sh.poly([(c2.x - 4.2, c2.y + 3.2, 5.0), (c2.x + 4.2, c2.y + 3.2, 5.0), (c2.x + 4.2, c2.y, 7.2), (c2.x - 4.2, c2.y, 7.2)], [(3, 2, 1, 0)], '#2d2a28')
sh.build('stone_house')
win = plane('stone_house_window', 0.7, 0.9, emit_mat('amber_dim', '#e09a50', 1.2))
d_ = (CAMP0 - c2).normalized()
win.location = c2 + Vector((0, 0, 2.2)) + Vector((d_.x, d_.y, 0)) * 3.05
win.rotation_euler = (0, 0, face_rz(win.location, CAMP0))
TREE_C = ['#2f3a33', '#344036', '#3a4438']
tr_ = MB()
for k, (deg, dist, h) in enumerate(((30, 36, 9.0), (10, 42, 11.0), (36, 58, 8.0))):
    c3 = bearing(deg, dist)
    tr_.cyl(c3, c3 + Vector((0.2, 0.1, h * 0.55)), 0.28, 0.15, '#2a2420', n=6)
    for b in range(7):                                         # bare-ish limbs, a few clumps of leaves left
        a = 2 * math.pi * b / 7 + k
        p0 = c3 + Vector((0, 0, h * (0.35 + 0.06 * b)))
        p1 = p0 + Vector((math.cos(a) * h * 0.3, math.sin(a) * h * 0.3, h * 0.28))
        tr_.cyl(p0, p1, 0.09, 0.03, '#2a2420', n=4)
        if b % 2 == 0:
            tr_.ico(p1, h * 0.09, rr.choice(TREE_C), sq=(1.3, 1.3, 0.8), sub=1, seed=b + k * 10, jit=0.3)
tr_.build('trees')
fn = MB()                                                      # a rail fence along the yard's edge (zig-zag)
for k in range(16):
    a = bearing(32 - k * 1.2, 22 + k * 1.6)
    b = bearing(32 - (k + 1) * 1.2, 22 + (k + 1) * 1.6)
    off = Vector((0.3, 0.3, 0)) * (1 if k % 2 else -1)
    for z in (0.4, 0.75, 1.1):
        fn.cyl(a + off + Vector((0, 0, z)), b - off + Vector((0, 0, z + 0.05)), 0.045, 0.045, '#3d342c', n=4)
fn.build('rail_fence')
rg = MB()                                                      # a low wooded ridge (three depth planes, lighter and bluer)
for layer, (dist, hgt, col) in enumerate(((150, 18, '#26324a'), (260, 30, '#2d3a55'), (420, 46, '#34425f'))):
    pts = []
    for k in range(25):
        deg = 70 - k * 140 / 24
        p = bearing(deg, dist)
        h = hgt * (0.55 + 0.45 * math.sin(k * 0.7 + layer * 1.3) * math.sin(k * 0.23 + layer))
        pts.append((p, h))
    for (a, ha), (b, hb) in zip(pts, pts[1:]):
        rg.quad(a + Vector((0, 0, -2)), b + Vector((0, 0, -2)), b + Vector((0, 0, hb)), a + Vector((0, 0, ha)), col)
rg.build('ridge')
# the sky: night gradient, stars, a half moon high frame left
_rp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
_rp.color_ramp.elements[0].color = lin('#2c3d60')
_rp.color_ramp.elements[1].color = lin('#0c1428')
_rp.color_ramp.elements[1].position = 0.55
stm = emit_mat('stars', '#dfe6f6', 2.0)
sm = MB()
rs = random.Random(9)
for k in range(140):
    deg, el = rs.uniform(-40, 40), rs.uniform(4, 30)
    p = bearing(deg, 380, 0) + Vector((0, 0, 380 * math.tan(math.radians(el)) + 1.4))
    s = rs.uniform(0.25, 0.6)
    sm.ico(p, s, '#fefefe', sub=0)
so_ = sm.build('stars')
so_.data.materials[0] = stm
mp = bearing(20, 300, 0) + Vector((0, 0, 300 * math.tan(math.radians(13)) + 1.4))
moon = MB()
for k in range(16):                                            # a half moon: the lit half disc
    a0, a1 = -math.pi / 2 + math.pi * k / 16, -math.pi / 2 + math.pi * (k + 1) / 16
    moon.tri((0, 0, 0), (math.cos(a0) * 5, 0, math.sin(a0) * 5), (math.cos(a1) * 5, 0, math.sin(a1) * 5), '#fefefe')
mo = moon.build('moon')
mo.data.materials[0] = emit_mat('moon_e', '#e8ecf4', 3.0)
mo.location = mp
mo.rotation_euler = (0, math.radians(-25), face_rz(mp, CAMP0))
# ground mist beyond the wagon, a few falling leaves
mm = soft_mat('mist', '#4a5a7a', alpha=0.22, emit=0.6, edge=1.0, noise=0.5)
for k in range(9):
    p = bearing(rr.uniform(-25, 30), rr.uniform(17, 40), 0.35)
    m_ = plane(f'mist{k}', rr.uniform(8, 14), 1.4, mm)
    m_.location = p
    m_.rotation_euler = (0, 0, face_rz(p, CAMP0))
    bake_obj(m_, [tuple(p + Vector((0.12 * f / FPS, 0, 0))) for f in range(NK)], 'location')
lf = ['#6a5530', '#7a4a2a', '#5c4a2a']
for k in range(5):
    lb = MB()
    lb.poly([(0, 0, 0), (0.05, 0.0, 0.02), (0.07, 0.0, 0.0), (0.05, 0.0, -0.02)], [(0, 1, 2, 3)], lf[k % 3])
    o = lb.build(f'leaf{k}')
    p0 = bearing(rr.uniform(-15, 20), rr.uniform(6, 14), rr.uniform(3.0, 5.0))
    ph = rr.uniform(0, 6.28)
    t0 = rr.uniform(-1, 3)
    bake_obj(o, [tuple(p0 + Vector((0.35 * (f / FPS - t0) + 0.15 * math.sin(2.1 * f / FPS + ph), 0.1 * math.sin(1.3 * f / FPS + ph), -0.55 * (f / FPS - t0)))) for f in range(NK)], 'location')
    bake_obj(o, [(3.1 * f / FPS + ph, 1.7 * f / FPS, 0.5 * f / FPS) for f in range(NK)], 'rotation_euler')

# ---------------------------------------------------------------- the people: the farmer walks to the door; the driver waits
FARM = os.path.join(SPR, 'c_pa77_farmer')
DRV = os.path.join(SPR, 'c_pa77_driver')
farmer = card('farmer_walk', os.path.join(FARM, 's180.png'), lantern='right', shadow='CLIP')
_cells = {k: bpy.data.images.load(os.path.join(FARM, k + '.png'), check_existing=True) for k in ('s180', 'fa1', 'fa2', 'fa3', 'fa4', 'fa5', 'fa6')}
_rp_ = farmer.data.materials[0].node_tree.nodes['ramp']                       # walking away into the light: no lantern ramp
_rp_.color_ramp.elements[0].color = (0.75, 0.78, 0.9, 1)
_rp_.color_ramp.elements[1].color = (0.75, 0.78, 0.9, 1)
P0, P1, P2 = Vector((0.55, -1.9, 0)), Vector((0.0, -0.2, 0)), Vector((0.05, 0.3, 0))   # (fix r3: starts right of the driver's line)
TW1 = 16.55
TW0 = TW1 - (P1 - P0).length / 1.2                       # 1.2 m/s


def farmer_at(t):
    if t <= TW0:
        return P0.copy(), 's180'
    if t <= TW1:
        p = P0.lerp(P1, (t - TW0) / (TW1 - TW0))
    else:
        p = P1 + (P2 - P1).normalized() * min((P2 - P1).length, 1.2 * (t - TW1))
    k = int((t - TW0) * FPS) // 4
    return p, 'fa%d' % (k % 6 + 1)                          # straight away from the lens


def ground_z(p):
    if abs(p.x) < 0.9 and -1.0 < p.y <= -0.5:
        return 0.16
    if abs(p.x) < 0.9 and p.y > -0.5:
        return TH
    return 0.0


FC = []
for f in range(NK):
    p, cell = farmer_at(tsec(f))
    p.z = ground_z(p)
    FC.append((p, cell))
bake_obj(farmer, [tuple(p) for p, c in FC], 'location')
drv_p = W((6.0, 0.5 + 0.95, 0))                            # (fix r3: on the off wheeler's shoulder, frame right: every near-side spot hides behind the leader)                          # at the near wheeler's shoulder, 0.5 m clear (frame left)
driver = card('driver', os.path.join(DRV, 's150.png'), lantern='right', shadow='CLIP')
driver.location = drv_p
for el in driver.data.materials[0].node_tree.nodes['ramp'].color_ramp.elements:
    el.color = (0.8, 0.84, 0.96, 1)
dph = 0.7
bake(driver, 'scale', 2, [1 + 0.004 * math.sin(2 * math.pi * 0.3 * tsec(f) + dph) for f in range(NK)])

# ---------------------------------------------------------------- camera: 35 mm, 1.4 high, trucks 1.2 m to its own right
LENS, FSTOP, SENSOR_FIT = 35.0, 2.8, 'HORIZONTAL'
PUSH = float(os.environ.get('A1_PUSH', '1.4'))
AIM0 = CAMP0 + FWD2 * 14.5 + Vector((0, 0, 0.35))
RIGHT = Vector((FWD2.y, -FWD2.x, 0))
C0 = CAMP0 + FWD2 * PUSH


def CAM_POS(f):
    t = tsec(f)
    u = (t - 12.30) / (16.60 - 12.30)
    s = 0.94 * smooth(u) + 0.06 * u                        # eased, never dead: a creep through the handles
    # the truck (1.2 m right) with the rig sliding forward along its aim as it goes (spec: slide forward if the door is
    # under 26 %; starting forward would put the leader's head beside the lens, so the slide happens during the move)
    return tuple(CAMP0 + RIGHT * (1.2 * s) + FWD2 * (PUSH * s))


def CAM_AIM(f):
    t = tsec(f)
    u = (t - 12.30) / (16.60 - 12.30)
    return tuple(AIM0 - RIGHT * (0.35 * (0.94 * smooth(u) + 0.06 * u)))   # the aim slides a little with the truck


def FOCUS(f):
    return (0, 0, 1.3)


for ob in (farmer, driver):
    ob.rotation_euler = (0, 0, face_rz(ob.location, C0 + RIGHT * 0.6))
bake(farmer, 'rotation_euler', 2, [face_rz(FC[f][0], CAM_POS(f)) for f in range(NK)])


def PER_FRAME(f):
    im = _cells[FC[f][1]]
    farmer.data.materials[0].node_tree.nodes['sprite'].image = im
    w, h = im.size[0] * CELL_MPP, im.size[1] * CELL_MPP              # each cell at its own size (one px scale for the set)
    for v, (x, z) in zip(farmer.data.vertices, ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))):
        v.co = (x, 0, z)


# ---------------------------------------------------------------- light: a weak blue moon; the doorway is the only warm thing
sun.hide_render = False
sun.data.energy = float(os.environ.get('MOON', '0.9'))
sun.data.color = (0.62, 0.71, 0.88)
sun.data.angle = math.radians(3.0)
sun.rotation_euler = Vector((RIGHT.x * 0.6 + FWD2.x * 0.3, RIGHT.y * 0.6 + FWD2.y * 0.3, -0.42)).normalized().to_track_quat('-Z', 'Y').to_euler()
sp_ = bpy.data.lights.new('door_spill', 'SPOT')
sp_.energy = float(os.environ.get('DOORW', '700'))
sp_.color = (1.0, 0.62, 0.32)
sp_.spot_size = math.radians(80)
sp_.spot_blend = 0.25
sp_.shadow_soft_size = 0.06
spo = bpy.data.objects.new('door_spill', sp_)
sc.collection.objects.link(spo)
spo.location = (0.1, 1.6, 2.2)
spo.rotation_euler = (Vector((-1.5, -3.2, 0.0)) - spo.location).to_track_quat('-Z', 'Y').to_euler()
ia = bpy.data.lights.new('door_inside', 'AREA')
ia.energy, ia.size, ia.color = 70, 2.0, (1.0, 0.66, 0.36)
iao = bpy.data.objects.new('door_inside', ia)
sc.collection.objects.link(iao)
iao.location = (0.0, 2.6, 3.0)
LKM = {'__name__': 'look'}
exec(compile(open(os.path.join(ROOT, 'ep1', 'blender', 'look.py'), encoding='utf-8').read(), os.path.join(ROOT, 'ep1', 'blender', 'look.py'), 'exec'), LKM)
RULES = {c: (0.1, 1.2, None, 1.0) for c in STONES + [QUOIN]}
RULES.update({c: (0.06, 0.12, None, 1.0) for c in EARTH_C})
LKM['finish'](sc, rules=RULES, haze=(14.0, 160.0, float(os.environ.get('HAZE', '0.45'))), shadow_fill='#1c2c4c', fill_strength=float(os.environ.get('AMB', '2.2')))
ctn = sc.node_tree
mixn = [n for n in ctn.nodes if n.type == 'MIX_RGB'][0]
mixn.inputs[2].default_value = lin('#25324f')
ee = sc.eevee
ee.use_soft_shadows = True
ee.shadow_cube_size = '2048'
ee.shadow_cascade_size = '4096'
sun.data.shadow_cascade_max_distance = 60
ee.use_bloom = True
ee.bloom_threshold = 1.0
ee.bloom_intensity = 0.05
os.environ.setdefault('LOOK_V2_MOOD', 'night')
