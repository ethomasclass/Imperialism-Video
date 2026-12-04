# Ep 3 ch 12: Zion church interior, Allentown, night (A2 CAM=lower, A3 CAM=crackL). Exec'd by allentown.py.
# Origin O = the bell's axis at floor level; +x frame right, +y away from the lens, z up (spec 2a).
rr = random.Random(1777)
LANT_W = Vector((-1.5 if CAMN == 'lower' else -1.3, -3.4, 0.38))
PINE = ['#8a6440', '#7d5a38', '#946c44']
PINE_PALE = '#a07c52'
GAP = '#1a120c'
NAIL = '#2a2622'
PLASTER = ['#e4ddcb', '#ddd5c2', '#e9e3d3', '#d6cdb8']
PLASTER_SCUFF = ['#c9c0ad', '#bfb6a3']
WALNUT, WALNUT_DK = '#4f3424', '#3a261a'
TIMBER, TIMBER_LT = '#6e5236', '#87674a'
ELM = '#6a4a30'
ROPE_COL = '#ae9668'
RUBBLE = ['#5a554c', '#4d4942', '#666056']
EARTH = '#3a3026'
OX0, OX1, OY0, OY1 = -0.8, 0.8, -0.85, 0.85             # the opening
BLK = [Vector((0.0, 0.0, 2.55)), Vector((0.0, -0.12, 2.55))]   # sheave centres
SHEAVE_R = 0.075
A3 = CAMN == 'crackL'
SHOT_T0 = 16.60 if CAMN == 'lower' else 32.14             # T = 0 on each shot's clock


def Tof(f):
    return tsec(f) - SHOT_T0


def lipz(T):
    p = descent(T)
    return (0.70 - 0.60 * p) if CAMN == 'lower' else (0.45 - 0.71 * p)


# ---------------------------------------------------------------- floor: pine boards along x, each its own tilted facet
mb = MB()
y = -8.0
row = 0
while y < 2.4:
    w = rr.uniform(0.30, 0.36)
    y1 = min(2.4, y + w)
    x = -6.0 - rr.uniform(0, 2.0)
    while x < 5.0:
        L = rr.uniform(3.0, 4.5)
        xa, xb = max(-6.0, x), min(5.0, x + L)
        segs = [(xa, xb)]
        if y1 > OY0 and y < OY1:                         # the opening: boards sawn at x = -0.8 / +0.8
            segs = [(a, min(b, OX0)) for a, b in segs if a < OX0] + [(max(a, OX1), b) for a, b in segs if b > OX1]
        for a, b in segs:
            if b - a < 0.05:
                continue
            tone = rr.choice(PINE)
            pale = (-0.45 < (a + b) / 2 < 0.45 or (a < 0.3 and b > -0.3)) and y < OY0 and y > -4.5
            if pale and rr.random() < 0.7:
                tone = PINE_PALE                          # the scuffed drag track
            tl = 0.0                                  # (fix r3: tilted facets lit at a grazing angle read as hard streaks)
            dz = (y1 - y - 0.008) * math.tan(tl)
            z0, z1 = -max(0, dz) * 0.5, -max(0, -dz) * 0.5
            vs = [(a, y + 0.004, z0), (b, y + 0.004, z0), (b, y1 - 0.004, z1), (a, y1 - 0.004, z1),
                  (a, y + 0.004, -0.03), (b, y + 0.004, -0.03), (b, y1 - 0.004, -0.03), (a, y1 - 0.004, -0.03)]
            mb.poly(vs, [(0, 1, 2, 3), (4, 5, 1, 0), (7, 3, 2, 6), (4, 0, 3, 7), (1, 5, 6, 2)], tone)
            # nail heads in pairs where the board crosses a joist line (every 0.6 m)
            if y > -6.5:
                j = math.ceil(a / 0.6)
                while j * 0.6 < b - 0.04:
                    jx = j * 0.6
                    if jx > a + 0.04:
                        for ny in (y + w * 0.28, y + w * 0.72):
                            mb.box(jx - 0.009, ny - 0.009, 0.0, jx + 0.009, ny + 0.009, 0.004, NAIL)
                    j += 1
        x += L
    mb.box(-6.0, y + 0.002, -0.035, 5.0, y + 0.006, -0.002, GAP) if False else None
    y = y1
    row += 1
for (a, b, c, d) in ((-6.0, OX0 - 0.1, -8.0, 2.4), (OX1 + 0.1, 5.0, -8.0, 2.4), (OX0 - 0.1, OX1 + 0.1, -8.0, OY0), (OX0 - 0.1, OX1 + 0.1, OY1, 2.4)):
    mb.box(a, c, -0.06, b, d, -0.03, GAP)                  # the dark between the boards (under them; open over the gap)
# the joists along the opening's x edges, the middle joist sawn out (two pale stubs), sawn board ends
for jx in (OX0 - 0.05, OX1 + 0.05):
    mb.box(jx - 0.05, -3.0, -0.28, jx + 0.05, 3.0, -0.03, TIMBER)
for s_ in (-1, 1):
    yy = s_ * OY1
    mb.box(-0.05, yy, -0.28, 0.05, yy + s_ * 1.6, -0.03, TIMBER)
    mb.box(-0.05, yy - s_ * 0.004, -0.28, 0.05, yy, -0.03, '#d9b98a')          # the fresh saw cut
for (a, b) in ((OX0 - 0.012, OX0), (OX1, OX1 + 0.012)):
    mb.box(a, OY0, -0.03, b, OY1, 0.0, '#c9a06a')                          # sawn board ends
for yy in (OY0, OY1):                                                       # the boards' cut edges across the opening's ends
    mb.box(OX0, yy - 0.012 if yy > 0 else yy, -0.03, OX1, yy if yy > 0 else yy + 0.012, 0.0, '#b88f5c')
mb.build('floor')

# ---------------------------------------------------------------- under the floor: rubble sides, earth, straw, two small bells
ub = MB()
D_ = 1.5
for k in range(60):                                       # rubble stone sides of the crawl space round the opening
    side = k % 4
    u = rr.uniform(-1.4, 1.4)
    z = rr.uniform(-D_, -0.3)
    s = rr.uniform(0.12, 0.25)
    if side == 0:
        c = (u, 1.45, z)
    elif side == 1:
        c = (-1.45, u, z)
    elif side == 2:
        c = (1.45, u, z)
    else:
        c = (u, -1.45, z)
    ub.ico(c, s, rr.choice(RUBBLE), sq=(1.2, 1.0, 0.7), sub=1, seed=k, jit=0.2)
ub.box(-1.6, -1.6, -D_ - 0.05, 1.6, 1.6, -D_, EARTH)
ub.box(-1.6, 1.5, -D_, 1.6, 1.6, -0.03, '#2e2a25')
ub.box(-1.6, -1.6, -D_, -1.5, 1.6, -0.03, '#2e2a25')
ub.box(1.5, -1.6, -D_, 1.6, 1.6, -0.03, '#2e2a25')
ub.box(-1.6, -1.6, -D_, 1.6, -1.5, -0.03, '#2e2a25')
STRAW_T = ['#c9ab62', '#b8964f', '#d9bf7a']
for k in range(40):                                        # straw: 0.15 deep on the bottom, heaped toward the far side
    x = rr.uniform(-1.3, 1.3)
    yy = rr.uniform(-1.2, 1.35)
    top = -1.35 + max(0.0, (yy + 0.2) / 1.55) * 0.95
    ub.ico((x, yy, top - 0.12), rr.uniform(0.25, 0.4), rr.choice(STRAW_T), sq=(1.4, 1.2, 0.5), sub=1, seed=k + 100, jit=0.25)
for k in range(500):                                       # loose blades over the heap
    x = rr.uniform(-1.3, 1.3)
    yy = rr.uniform(-1.2, 1.35)
    top = -1.3 + max(0.0, (yy + 0.2) / 1.55) * 0.95
    a = rr.uniform(0, 6.28)
    ln = rr.uniform(0.1, 0.25)
    d = Vector((math.cos(a), math.sin(a), rr.uniform(-0.1, 0.35))) * ln
    p = Vector((x, yy, top + rr.uniform(-0.03, 0.05)))
    ub.tri(p, p + d, p + d * 0.5 + Vector((0.006, 0.006, 0.012)), rr.choice(STRAW_T))
ub.build('underfloor')
# (spec: tops at -0.35 / -0.45 at (0.25, 0.45) / (-0.35, 0.55): from A2's and A3's lenses those sit below the sight line over the
# near edge and behind the big bell, so they never show (check 19). Raised on a higher heap and moved out beside the big bell.)
for nm, dia, top, (bx, by) in (('bell_small1', 0.50, -0.16, (0.52, 0.62)), ('bell_small2', 0.42, -0.22, (-0.56, 0.66))):
    k = dia / 1.19
    sb = bell_1777(nm, k=k, sling=False, marks=False, n=16)
    # on its side, mouth toward camera-left (-x), resting on the heap; its highest point at z = top
    sb.rotation_euler = (0, math.radians(90), math.radians(-25))
    sb.location = (bx - 0.45 * k * math.cos(math.radians(25)), by + 0.45 * k * math.sin(math.radians(25)), top - 0.595 * k)

# ---------------------------------------------------------------- straw on the boards
sb_ = MB()
for k in range(420):                                       # the trampled scatter along the drag track (toward the lens)
    x = rr.gauss(0.0, 0.45)
    yy = rr.uniform(-4.2, OY0 - 0.02)
    if (Vector((x, yy)) - LANT_W.to_2d()).length < 1.6:
        continue                                            # (fix r3: no hard blade shadows streaking the lantern's pool)
    if OX0 < x < OX1 and yy > OY0:
        continue
    a = rr.uniform(0, 6.28)
    ln = rr.uniform(0.08, 0.22)
    d = Vector((math.cos(a), math.sin(a), 0.0)) * ln
    p = Vector((x, yy, 0.004 + rr.uniform(0, 0.01)))
    sb_.tri(p, p + d, p + d * 0.5 + Vector((-d.y, d.x, 0)).normalized() * 0.008, rr.choice(STRAW_T))
for k in range(160):                                       # a loose armful at (1.4, -1.2)
    p = Vector((1.4 + rr.gauss(0, 0.16), -1.2 + rr.gauss(0, 0.12), rr.uniform(0.0, 0.14)))
    a = rr.uniform(0, 6.28)
    d = Vector((math.cos(a), math.sin(a), rr.uniform(-0.3, 0.4))) * rr.uniform(0.12, 0.3)
    sb_.tri(p, p + d, p + d * 0.5 + Vector((0.008, 0.006, 0.012)), rr.choice(STRAW_T))
sb_.ico((1.4, -1.2, 0.04), 0.2, STRAW_T[0], sq=(1.5, 1.1, 0.35), sub=1, seed=3, jit=0.2)
for k in range(70):                                        # wisps on the opening's edges
    side = rr.choice(('n', 's', 'w', 'e'))
    if side in ('n', 's'):
        p = Vector((rr.uniform(OX0, OX1), OY1 + 0.04 if side == 'n' else OY0 - 0.04, 0.004))
    else:
        p = Vector((OX0 - 0.04 if side == 'w' else OX1 + 0.04, rr.uniform(OY0, OY1), 0.004))
    a = rr.uniform(0, 6.28)
    d = Vector((math.cos(a), math.sin(a), 0.0)) * rr.uniform(0.06, 0.16)
    sb_.tri(p, p + d, p + d * 0.5 + Vector((0.006, 0.006, 0.006)), rr.choice(STRAW_T))
for k in range(9):                                         # stalks hanging over the near edge
    x = rr.uniform(OX0 + 0.1, OX1 - 0.1)
    p = Vector((x, OY0 - 0.06, 0.006))
    q = Vector((x + rr.uniform(-0.05, 0.05), OY0 + 0.05, -rr.uniform(0.08, 0.2)))
    sb_.tri(p, q, p + Vector((0.008, 0.02, -0.002)), rr.choice(STRAW_T))
sb_.build('straw_boards')

# ---------------------------------------------------------------- the lifted planks, the pry bar
PLK = Vector((1.55, -2.2, 0))                            # (fix r3: spec (-0.6, -2.4) sits 1 m from the lantern: hot sideways stripes)
pk = MB()
for i in range(5):
    a = math.radians(-6 + 3 * i + rr.uniform(-1, 1))
    c = Vector((PLK.x + i * 0.04, PLK.y + i * 0.03, 0.015 + i * 0.03))
    a = a + math.pi / 2                                   # (fix r3: along y, out of the lantern's pool: no sideways stripes)
    pk.obox(c, (1.6, rr.uniform(0.15, 0.18), 0.015), (0, 0, math.degrees(a)), rr.choice(PINE))
    pk.obox(c - Vector((0, 0, 0.016)), (1.58, 0.15, 0.002), (0, 0, math.degrees(a)), '#d6bf98')   # paler dusty underside
    if i in (1, 3):
        for nx in (-0.9, 0.3):
            p = c + Matrix.Rotation(a, 3, 'Z') @ Vector((nx, 0.04, 0.015))
            pk.cyl(p, p + Vector((0.02, 0.01, 0.06)), 0.004, 0.004, NAIL, n=4)
pk.obox(PLK + Vector((0.2, 0.05, 0.1)), (0.16, 1.6, 0.015), (-3, 8, 4), PINE[1])             # one leaning on the stack
pk.cyl(tuple(PLK + Vector((-0.3, -1.2, 0.18))), tuple(PLK + Vector((0.15, 0.4, 0.02))), 0.014, 0.014, '#3a3a3c', n=6)               # the pry bar
pk.build('planks')

# ---------------------------------------------------------------- the back wall (whitewash over fieldstone) with the window
wb = MB()
WIN = (-0.9, -0.2, 1.5, 3.0)
NX, NZ = 30, 12
rw_ = random.Random(24)
GV = {}
for i in range(NX + 1):                                    # a jittered vertex grid (shared corners): broad uneven facets
    for j in range(NZ + 1):
        x = -6.0 + 11.0 * i / NX + (rw_.uniform(-0.12, 0.12) if 0 < i < NX else 0)
        z = 4.6 * j / NZ + (rw_.uniform(-0.12, 0.12) if 0 < j < NZ else 0)
        GV[i, j] = Vector((x, 2.4 + rw_.uniform(-0.008, 0.008), z))
for i in range(NX):
    for j in range(NZ):
        a_, b_, c_, d_ = GV[i, j], GV[i + 1, j], GV[i + 1, j + 1], GV[i, j + 1]
        cen = (a_ + c_) / 2
        if WIN[0] - 0.38 < cen.x < WIN[1] + 0.38 and WIN[2] - 0.3 < cen.z < WIN[3] + 0.3:
            continue
        rz = random.Random(i * 131 + j)
        for tri_ in ((a_, d_, c_), (a_, c_, b_)) if (i + j) % 2 else ((a_, d_, b_), (d_, c_, b_)):
            wb.tri(*tri_, rz.choice(PLASTER_SCUFF if cen.z < 1.0 else PLASTER))
# the window's surround: fill the cells skipped round the opening
M_ = 0.75                                                  # a plaster surround over the grid's jagged hole
for (xa, xb, za, zb_) in ((WIN[0] - 0.18 - M_, WIN[0] - 0.18, WIN[2] - 0.09 - M_, WIN[3] + 0.09 + M_), (WIN[1] + 0.18, WIN[1] + 0.18 + M_, WIN[2] - 0.09 - M_, WIN[3] + 0.09 + M_),
                          (WIN[0] - 0.18, WIN[1] + 0.18, WIN[2] - 0.09 - M_, WIN[2] - 0.09), (WIN[0] - 0.18, WIN[1] + 0.18, WIN[3] + 0.09, WIN[3] + 0.09 + M_)):
    wb.quad((xa, 2.385, za), (xa, 2.385, zb_), (xb, 2.385, zb_), (xb, 2.385, za), PLASTER[2])
for k in range(26):                                        # a few stones ghosting through
    x, z = rr.uniform(-5.5, 4.5), rr.uniform(0.2, 4.3)
    if WIN[0] - 0.3 < x < WIN[1] + 0.3 and WIN[2] - 0.3 < z < WIN[3] + 0.3:
        continue
    w, h = rr.uniform(0.2, 0.45), rr.uniform(0.14, 0.26)
    wb.quad((x, 2.385, z), (x, 2.385, z + h), (x + w, 2.385, z + h * 0.9), (x + w, 2.385, z), '#cfc6b1')
for k in range(9):                                         # hairline cracks
    p = Vector((rr.uniform(-5, 4), 2.383, rr.uniform(0.8, 4.0)))
    for s in range(rr.randint(3, 6)):
        q = p + Vector((rr.uniform(-0.15, 0.15), 0, rr.uniform(-0.25, -0.05)))
        wb.quad(p + Vector((-0.002, 0, 0)), q + Vector((-0.002, 0, 0)), q + Vector((0.002, 0, 0)), p + Vector((0.002, 0, 0)), '#9e9684')
        p = q
# the window: a deep splayed reveal (0.6 thick wall), 12-over-12 panes, night blue outside
x0, x1, z0, z1 = WIN
sp = 0.18
wb.quad((x0 - sp, 2.98, z0 - sp), (x1 + sp, 2.98, z0 - sp), (x1 + sp, 2.98, z1 + sp), (x0 - sp, 2.98, z1 + sp), '#1a1a1a') if False else None
for (a, b) in (((x0, z0), (x0, z1)), ((x1, z1), (x1, z0))):
    s_ = -1 if a[0] == x0 else 1
    wb.quad((a[0] - s_ * sp, 2.38, a[1] - sp * 0.5), (b[0] - s_ * sp, 2.38, b[1] + sp * 0.5), (b[0], 2.98, b[1]), (a[0], 2.98, a[1]), '#a39b88')
wb.quad((x1 + sp, 2.38, z0 - sp * 0.5), (x0 - sp, 2.38, z0 - sp * 0.5), (x0, 2.98, z0), (x1, 2.98, z0), '#aaa28f')       # the sill
wb.quad((x0 - sp, 2.38, z1 + sp * 0.5), (x1 + sp, 2.38, z1 + sp * 0.5), (x1, 2.98, z1), (x0, 2.98, z1), '#8f8877')       # the soffit
wb.build('back_wall')
glass = bpy.data.objects.new('window_night', bpy.data.meshes.new('window_night'))
glass.data.from_pydata([(x0, 3.0, z0), (x1, 3.0, z0), (x1, 3.0, z1), (x0, 3.0, z1)], [], [(0, 1, 2, 3)])
glass.data.materials.append(emit_mat('night_blue', '#16284a', 0.55))
sc.collection.objects.link(glass)
st_ = MB()
for k in range(5):
    sx, sz = rr.uniform(x0 + 0.05, x1 - 0.05), rr.uniform(z0 + 0.3, z1 - 0.05)
    st_.box(sx - 0.006, 2.995, sz - 0.006, sx + 0.006, 2.996, sz + 0.006, '#fefefe')
so_ = st_.build('stars_window')
so_.data.materials[0] = emit_mat('star_e', '#cfd8f0', 1.2)
mu = MB()                                                  # muntins: 12 over 12 (two sashes of 3 x 4)
for i in range(4):
    x = x0 + (x1 - x0) * i / 3
    mu.box(x - 0.012, 2.97, z0, x + 0.012, 2.99, z1, '#3d3226')
for j in range(9):
    z = z0 + (z1 - z0) * j / 8
    mu.box(x0, 2.97, z - (0.02 if j == 4 else 0.01), x1, 2.99, z + (0.02 if j == 4 else 0.01), '#3d3226')
mu.build('muntins')
# return walls (3 m of each) and the corner
rw = MB()
for xw in (-6.0, 5.0):
    for j in range(8):
        for i in range(6):
            yy0, yy1 = 2.4 - 3.0 * i / 6, 2.4 - 3.0 * (i + 1) / 6
            zz0, zz1 = 4.6 * j / 8, 4.6 * (j + 1) / 8
            rw.quad((xw, yy0, zz0), (xw, yy1, zz0), (xw, yy1, zz1), (xw, yy0, zz1), rr.choice(PLASTER))
rw.build('return_walls')

# ---------------------------------------------------------------- the wineglass pulpit at x = 1.9
pu = MB()
PX_, PY_ = 1.9, 1.85
pu.lathe((PX_, PY_, 0), [(0.14, 0.0), (0.12, 0.1), (0.08, 0.2), (0.1, 0.5), (0.07, 0.8), (0.09, 1.0), (0.12, 1.25), (0.0, 1.3)], WALNUT, n=8)  # turned post
pu.lathe((PX_, PY_, 0), [(0.05, 1.25), (0.35, 1.42), (0.5, 1.5), (0.5, 2.45), (0.53, 2.5), (0.53, 2.56), (0.0, 2.56)], WALNUT, n=8)
for k in range(8):                                         # panelled sides
    a = 2 * math.pi * (k + 0.5) / 8
    c = Vector((PX_ + math.cos(a) * 0.5, PY_ + math.sin(a) * 0.5, 2.0))
    if math.sin(a) > 0.6:
        continue
    pu.obox(c, (0.012, 0.13, 0.33), (0, 0, math.degrees(a)), WALNUT_DK)
pu.box(PX_ - 0.6, PY_ - 0.05, 3.3, PX_ + 0.6, PY_ + 0.55, 3.38, WALNUT)    # the sounding board (above every frame)
pu.build('pulpit')

# ---------------------------------------------------------------- benches (plain board, a low back rail), one upended; the fg bench + hat


FG_B = (0.5, -3.1) if CAMN == 'lower' else (2.3, -4.6)        # (fix r3: A2 brings the bench + hat into the lower right; A3 keeps the spec spot)


def bench(mb, c, yaw, L=2.4, rail=True, up=False):
    R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    if up:
        R_ = R_ @ Matrix.Rotation(math.radians(180), 3, 'X')
    C = Vector(c)
    T = lambda v: C + R_ @ Vector(v)
    mb.obox(T((0, 0, 0.43)), (L / 2, 0.16, 0.022), R_, TIMBER_LT)
    for sx in (-L / 2 + 0.2, L / 2 - 0.2):
        mb.obox(T((sx, 0, 0.21)), (0.025, 0.14, 0.21), R_, TIMBER)
    mb.obox(T((0, 0, 0.12)), (L / 2 - 0.2, 0.02, 0.03), R_, TIMBER)
    if rail:
        for sx in (-L / 2 + 0.25, 0, L / 2 - 0.25):
            mb.obox(T((sx, 0.14, 0.6)), (0.02, 0.015, 0.16), R_, TIMBER)
        mb.obox(T((0, 0.14, 0.76)), (L / 2 - 0.15, 0.02, 0.035), R_, TIMBER_LT)


bn = MB()
bench(bn, (-3.9, 2.12, 0), 0)
bench(bn, (-2.1, 2.1, 0), 2, rail=False)
bench(bn, (-3.0, 1.7, 0), -3)
bench(bn, (-3.05, 1.7, 0.92), 3, rail=False, up=True)          # upended on another
bench(bn, (FG_B[0], FG_B[1], 0), 90, rail=False)                   # the foreground bench, end-on to the lens (moved in from x 2.3: out of A2's frame there)
bn.lathe((FG_B[0], FG_B[1] + 0.95, 0.455), [(0.0, 0.0), (0.2, 0.0), (0.2, 0.012), (0.11, 0.02), (0.1, 0.13), (0.0, 0.14)], '#16140f', n=14)   # the round black hat
bn.build('benches')

# ---------------------------------------------------------------- shear legs (in the rope plane), lashing, cleats
sl = MB()
APEX = Vector((0, 0, 2.95))
for sx in (-1.3, 1.3):
    foot = Vector((sx, 0, 0))
    d = (APEX - foot).normalized()
    top = foot + d * 3.25
    sl.beam(foot, top, 0.12, 0.12, TIMBER, up=(0, 1, 0))
    for k in range(5):                                         # adze facets: small slanted chips on the near face
        p = foot.lerp(top, 0.1 + 0.18 * k) + Vector((0, -0.062, 0))
        sl.obox(p, (0.04, 0.004, 0.09), (0, rr.uniform(-20, 20), 0), TIMBER_LT)
    cl = Vector((sx * 1.18, 0, 0.0))
    sl.prism_ = None
    sl.poly([(sx - 0.14 * (1 if sx < 0 else -1), -0.07, 0), (sx - 0.14 * (1 if sx < 0 else -1), 0.07, 0), (sx - 0.14 * (1 if sx < 0 else -1), 0.07, 0.1),
             (sx - 0.14 * (1 if sx < 0 else -1), -0.07, 0.1)], [(0, 1, 2, 3)], TIMBER_LT)
    xx = sx - 0.1 * (1 if sx < 0 else -1)
    sl.box(xx - 0.06, -0.07, 0.0, xx + 0.06, 0.07, 0.05, TIMBER_LT)        # the wedge cleat nailed behind the foot
for k in range(9):                                             # 9 turns of lashing at the apex + a frapping turn + an end
    z = APEX.z - 0.12 + 0.027 * k
    sl.torus((0, 0, z), 0.13, 0.016, '#9a8458', n=10, m=4, M=Matrix.Rotation(math.radians(8 * (k % 2 * 2 - 1)), 3, 'Y'))
sl.torus((0, 0, APEX.z), 0.1, 0.016, '#9a8458', n=10, m=4, M=Matrix.Rotation(math.pi / 2, 3, 'Y'))
sl.cyl((0.12, -0.05, APEX.z - 0.1), (0.16, -0.08, APEX.z - 0.55), 0.014, 0.012, '#9a8458', n=4)
sl.build('shear_legs')

# ---------------------------------------------------------------- the blocks (each its own object: they rock at the checks)
BLOCKS = []
for i, c in enumerate(BLK):
    e = new_empty(f'block_piv{i}', (c.x, c.y, 2.83))
    bm_ = MB()
    cc = c - Vector((c.x, c.y, 2.83))
    bm_.obox(cc + Vector((0, 0, 0.0)), (0.05, 0.04, 0.13), (0, 0, 0), ELM)
    bm_.obox(cc + Vector((0, 0.045, 0.0)), (0.11, 0.008, 0.13), (0, 0, 0), ELM)
    bm_.obox(cc + Vector((0, -0.045, 0.0)), (0.11, 0.008, 0.13), (0, 0, 0), ELM)
    bm_.lathe(cc, [(SHEAVE_R, -0.03), (SHEAVE_R + 0.005, 0.0), (SHEAVE_R, 0.03)], '#8a6a46', n=16, M=Matrix.Rotation(math.pi / 2, 3, 'X'))
    bm_.obox(cc + Vector((0, 0, 0.0)), (0.13, 0.055, 0.012), (0, 90, 0), IRON)               # the iron strap
    bm_.cyl(cc + Vector((0, 0, 0.13)), cc + Vector((0, 0, 0.27)), 0.018, 0.018, IRON, n=5)     # hook to the lashing
    bm_.torus(cc + Vector((0, 0, 0.28)), 0.04, 0.01, IRON, n=8, m=3, M=Matrix.Rotation(math.pi / 2, 3, 'X'))
    ob_ = bm_.build(f'block{i}', e)
    BLOCKS.append(e)

# ---------------------------------------------------------------- the bell, hung from the blocks (pendulum), and its ropes
BELL = bell_1777('bell_1777')
PIV = Vector((0.0, -0.06, 2.55))
EYE_H = 0.91 + 0.15 + 0.30
BX = []                                                       # per frame: (lip centre, rotation matrix)
for f in range(NK):
    T = Tof(f)
    a, b, tw, bz = swing(T)
    Rp = Matrix.Rotation(math.radians(a), 3, 'Y') @ Matrix.Rotation(math.radians(b), 3, 'X')
    L_ = PIV.z - lipz(T)
    lip = PIV + Rp @ Vector((0, 0, -L_)) + Vector((0, 0, bz))
    R_ = Rp @ Matrix.Rotation(math.radians(tw), 3, 'Z')
    BX.append((lip, R_))
bake_obj(BELL, [tuple(l) for l, R_ in BX], 'location')
bake_obj(BELL, [tuple(R_.to_euler()) for l, R_ in BX], 'rotation_euler')
# the sling: a doubled rope through the crown loops knotted into an eye 0.30 above them (rides with the bell)
sg = MB()
for s_ in (-1, 1):
    sg.cyl((s_ * 0.12, 0, 0.98), (0.0, 0.0, EYE_H - 0.04), 0.016, 0.016, ROPE_COL, n=5)
    sg.cyl((0, s_ * 0.12, 0.98), (0.0, 0.0, EYE_H - 0.04), 0.016, 0.016, ROPE_COL, n=5)
sg.ico((0, 0, EYE_H - 0.05), 0.04, ROPE_COL, sq=(1, 1, 1.3), sub=1)
sg.torus((0, 0, EYE_H + 0.0), 0.035, 0.014, ROPE_COL, n=8, m=4, M=Matrix.Rotation(math.pi / 2, 3, 'X'))
sling = sg.build('sling', BELL)

# blocks rock 2 deg at each check (damped), dust drops from them
for i, e in enumerate(BLOCKS):
    vals = []
    for f in range(NK):
        T = Tof(f)
        r = sum(2.0 * math.exp(-(T - tc) / 0.35) * math.sin(2 * math.pi * 1.6 * (T - tc) + i * 0.6) for tc in CHECKS if T > tc)
        vals.append((0.0, math.radians(r), 0.0))
    bake_obj(e, vals, 'rotation_euler')

# ---------------------------------------------------------------- cameras
if CAMN == 'lower':
    LENS, FSTOP, SENSOR_FIT = 50.0, 2.8, 'HORIZONTAL'

    def CAM_POS(f):
        T = Tof(f)
        u = (T + 1.0) / 7.35                              # the render window, 0..1
        z = 0.9 + 0.6 * smooth((T - 0.0) / 5.35) + 0.02 * min(0.0, T)
        push = 0.10 * smooth(T / 5.35) + 0.02 * max(0.0, T - 5.35) + 0.008 * min(0.0, T)
        return (-0.8, -6.2 + push, z)

    def CAM_AIM(f):
        lip, R_ = BX[f]
        T = Tof(f)
        # the aim rides the bell's lip (-0.8 in x so the bell sits in the right third), held a little high early so
        # the blocks stay in the top of the frame, and settling onto the gap at the end
        return (lip.x - 0.8, lip.y, lip.z + 0.55 - 0.25 * smooth(T / 5.35))

    def FOCUS(f):
        return tuple(BX[f][0])
else:
    LENS, FSTOP, SENSOR_FIT = 35.0, 4.0, 'VERTICAL'
    PITCH = math.radians(-12.0)
    AX = Vector((0, math.cos(PITCH), math.sin(PITCH)))

    def CAM_POS(f):
        return tuple(Vector((-0.40, -6.85, 1.70)) + AX * (0.14 * f / (NK - 1)))

    def CAM_AIM(f):
        return tuple(Vector(CAM_POS(f)) + AX * 5.0)

    def FOCUS(f):
        return tuple(BX[f][0])

# ---------------------------------------------------------------- the men (cards) and the elder
CAM0 = {'lower': Vector((-0.8, -6.2, 0.9)), 'crackL': Vector((-0.40, -6.85, 1.70))}[CAMN]
CH12_FIST = {'farmer_pa3n': (270, 128), 'hand_pa3n': (254, 130)}   # where the rope enters each forward fist (px, y down)
TAILS = {'farmer_pa3n': (204, 500), 'hand_pa3n': (118, 700)}        # where each drawn tail ends (the coil goes under it)
MEN = [dict(name='H1', cell='farmer_pa3n', foot=Vector((-1.75, 0.0, 0.0)), lean=2.5, lag=0, blk=0),
       dict(name='H2', cell='hand_pa3n', foot=Vector((-2.40, -0.55, 0.0)), lean=2.0, lag=3, blk=1)]
for m_ in MEN:
    ob = card(m_['name'], os.path.join(CELLS, m_['cell'] + '.png'), lantern='right', shadow='CLIP')
    m_['ob'] = ob
    rz = face_rz(m_['foot'], CAM0)
    m_['rz'] = rz
    ph = random.Random(m_['name']).uniform(0, 6.28)
    Ms = []
    for f in range(NK):
        fq = f - (f % 2) - m_['lag']                         # on twos, the second man 3 frames late
        T = Tof(fq)
        ln = lean(T, m_['lean'])
        br = 1 + 0.004 * math.sin(2 * math.pi * 0.3 * tsec(fq) + ph)
        M = Matrix.Translation(m_['foot']) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(math.radians(ln), 4, 'Y') @ Matrix.Diagonal((1, 1, br, 1))
        Ms.append(M)
    m_['M'] = Ms
    bake_obj(ob, [tuple(M.to_translation()) for M in Ms], 'location')
    bake_obj(ob, [tuple(M.to_euler()) for M in Ms], 'rotation_euler')
    bake_obj(ob, [tuple(M.to_scale()) for M in Ms], 'scale')
    tp = card_local(ob, *TAILS[m_['cell']])
    tw_ = Matrix.Translation(m_['foot']) @ Matrix.Rotation(rz, 4, 'Z') @ (tp + Vector((0, 0.05, 0)))
    coil(m_['name'] + '_coil', (tw_.x, tw_.y, 0.0), ROPE_COL, radius=0.02, R=0.2, seed=len(m_['name']) + m_['lag'])

# the elder kneeling with the lantern; the lantern's panes are the light
E_CELL = 'elder_pa2'
LANT_PX = (393, 344)
eld = card('E', os.path.join(CELLS, E_CELL + '.png'), lantern='right', shadow='NONE')
LANT_W = Vector((-1.5 if CAMN == 'lower' else -1.3, -3.4, 0.38))   # (fix r3: A2 -1.5 so the elder covers ~12 %)
_ll = card_local(eld, *LANT_PX)
E_RZ = face_rz(Vector((LANT_W.x - 0.45, -3.4, 0)), CAM0)
E_FOOT = LANT_W - Matrix.Rotation(E_RZ, 3, 'Z') @ Vector((_ll.x, 0, 0))
E_FOOT.z = 0.0
ph_e = 1.9
EM = []
for f in range(NK):
    fq = f - (f % 2)
    T = Tof(fq)
    dip = smooth((T - 3.0) / 0.5) if CAMN == 'lower' else 0.0
    br = 1 + 0.004 * math.sin(2 * math.pi * 0.27 * tsec(fq) + ph_e)
    M = Matrix.Translation(E_FOOT + Vector((0, 0, -0.04 * dip))) @ Matrix.Rotation(E_RZ, 4, 'Z') @ Matrix.Rotation(math.radians(1.0 * dip), 4, 'Y') @ Matrix.Diagonal((1, 1, br, 1))
    EM.append(M)
bake_obj(eld, [tuple(M.to_translation()) for M in EM], 'location')
bake_obj(eld, [tuple(M.to_euler()) for M in EM], 'rotation_euler')
bake_obj(eld, [tuple(M.to_scale()) for M in EM], 'scale')

# ---------------------------------------------------------------- the ropes: two falls (each ends in its man's drawn fist,
# 2 cm behind the card along the view ray), over the sheaves, down to the sling eye; straight, quiver only at the checks


def cam_at(f):
    return Vector(CAM_POS(f))


def fall_pts(i, f):
    m_ = MEN[i]
    lip, R_ = BX[f]
    eye = lip + R_ @ Vector((0, 0, EYE_H))
    C = BLK[i].copy()
    blk_rot = sum(2.0 * math.exp(-(Tof(f) - tc) / 0.35) * math.sin(2 * math.pi * 1.6 * (Tof(f) - tc) + i * 0.6) for tc in CHECKS if Tof(f) > tc)
    C = Vector((C.x - 0.28 * math.sin(math.radians(blk_rot)), C.y, C.z))
    fist = m_['M'][f] @ card_local(m_['ob'], *CH12_FIST[m_['cell']])
    c_ = cam_at(f)
    end = c_ + (fist - c_) * (1.0 + 0.02 / max(0.1, (fist - c_).length))
    # wrap: up the sheave's +x side, over the top, off toward the fist
    d = Vector((end.x - C.x, end.z - C.z))
    D = d.length
    phi = math.atan2(d.y, d.x)
    th = phi - math.acos(min(1.0, SHEAVE_R / D))
    if math.sin(th) < 0:
        th = phi + math.acos(min(1.0, SHEAVE_R / D))
    th = th % (2 * math.pi)
    arc = []
    for k in range(6):
        a = th * k / 5
        arc.append(Vector((C.x + SHEAVE_R * math.cos(a), C.y, C.z + SHEAVE_R * math.sin(a))))
    tp = arc[-1]
    # quiver at the checks: a 1 cm transverse kick over 3 frames at the fall's midpoint
    q = 0.0
    for tc in CHECKS:
        k = f - int(round((tc + SHOT_T0 - T_START) * FPS))
        if 0 <= k < 3:
            q = (0.01, -0.006, 0.003)[k]
    mid = tp.lerp(end, 0.5)
    nrm = (end - tp).cross(Vector((0, 1, 0)))
    nrm = nrm.normalized() if nrm.length > 1e-6 else Vector((0, 0, 1))
    mid = mid + nrm * q
    vtop = Vector((C.x + SHEAVE_R, C.y, C.z))
    vq = eye.lerp(vtop, 0.5) + Vector((q * 0.6, 0, 0))
    return [eye, vq, vtop] + arc[1:] + [mid, end]


FALLS = [rope(f'fall{i}', (lambda f, i=i: fall_pts(i, f)), 0.022, ROPE_COL, NK) for i in range(2)]
_fp = fall_pts(0, 0)
print('CH12 fall angles (deg above horizontal):', [round(math.degrees(math.atan2((fall_pts(i, 0)[3] - fall_pts(i, 0)[-1]).z,
      (fall_pts(i, 0)[3] - fall_pts(i, 0)[-1]).to_2d().length)), 1) for i in range(2)], flush=True)

# ---------------------------------------------------------------- the lantern: point light at the drawn panes (3 cm toward
# the lens), a glowing quad over the panes; flicker
LANT = bpy.data.lights.new('lantern', 'POINT')
LANT.color = (1.0, 0.67, 0.37)                       # #ffab5e
LANT.shadow_soft_size = 0.035
LANT.use_contact_shadow = True
LANT.shadow_buffer_bias = 0.02
lo = bpy.data.objects.new('lantern', LANT)
sc.collection.objects.link(lo)
E0 = float(os.environ.get('LANT_P', '120'))
rf = random.Random(8)
phs = [rf.uniform(0, 6.28) for _ in range(4)]
lp, en = [], []
for f in range(NK):
    t = tsec(f)
    p = EM[f] @ _ll
    c_ = cam_at(f)
    p = p + (c_ - p).normalized() * 0.03
    lp.append(tuple(p))
    nz = (math.sin(2 * math.pi * 8 * t + phs[0]) + 0.6 * math.sin(2 * math.pi * 5.3 * t + phs[1]) + 0.4 * math.sin(2 * math.pi * 11.7 * t + phs[2])) / 2.0
    en.append(E0 * (1 + 0.05 * nz + 0.03 * math.sin(2 * math.pi * 0.4 * t + phs[3])))
bake_obj(lo, lp, 'location')
bake(LANT, 'energy', 0, en)
tin = MB()                                               # the lantern's solid tin base: no light falls straight down
tin.lathe((0, 0, 0), [(0.0, 0.0), (0.065, 0.0), (0.065, 0.012), (0.0, 0.012)], '#3a3632', n=10)
tino = tin.build('lantern_base', eld)
tino.location = card_local(eld, 393, 372) + Vector((0, -0.03, 0))
glow = plane('lantern_glow', 0.07, 0.11, soft_mat('glow', '#ffc27a', alpha=0.95, emit=6.0, edge=0.85), parent=eld)
glow.location = _ll + Vector((0, -0.01, 0))
# the gap bounce (the only cheat): shadowless warm area light in the gap so the small bells are glimpsed
gl = bpy.data.lights.new('gap_bounce', 'AREA')
gl.shape, gl.size, gl.size_y = 'RECTANGLE', 1.5, 1.6
gl.energy = 0.12 * E0 * float(os.environ.get('GAPK', '3.0'))
gl.color = (0.79, 0.54, 0.29)
gl.use_shadow = False
go = bpy.data.objects.new('gap_bounce', gl)
sc.collection.objects.link(go)
go.location = (0, 0.1, -0.35)
go.rotation_euler = (0, 0, 0)                      # area lights face -z: down onto the straw

# ---------------------------------------------------------------- life: motes, dust at the checks, a straw stalk falling
mo = MB()
MOTES = []
rm = random.Random(31)
for k in range(30):
    mo_ = MB()
    mo_.ico((0, 0, 0), rm.uniform(0.0014, 0.0024), '#fefefe', sub=1)
    o = mo_.build(f'mote{k}')
    o.data.materials[0] = emit_mat('mote_e', '#ffd49a', 0.6) if k == 0 else bpy.data.materials['mote_e']
    p0 = LANT_W + Vector((rm.uniform(-0.5, 0.5), rm.uniform(-0.4, 0.5), rm.uniform(-0.2, 1.1)))
    v = Vector((rm.uniform(-0.02, 0.02), rm.uniform(-0.01, 0.01), rm.uniform(0.02, 0.05)))
    ph_ = rm.uniform(0, 6.28)
    bake_obj(o, [tuple(p0 + v * (f / FPS) + Vector((0.02 * math.sin(f / FPS * 0.9 + ph_), 0, 0))) for f in range(NK)], 'location')
dmat = emit_mat('dust_e', '#d8c49a', 0.25)
rd = random.Random(55)
for ci, tc in enumerate(CHECKS):
    f0 = int(round((tc + SHOT_T0 - T_START) * FPS))
    if f0 >= NK:
        continue
    srcs = [BLK[0] + Vector((0, -0.06, -0.12)), BLK[1] + Vector((0, -0.06, -0.12))]
    for m_ in MEN:                                       # dust knocked off the rope near each man's hands
        srcs.append(m_['M'][min(f0, NK - 1)] @ card_local(m_['ob'], *CH12_FIST[m_['cell']]) + Vector((0.25, 0, 0.1)))
    for k in range(14):
        s0 = srcs[k % len(srcs)] + Vector((rd.uniform(-0.05, 0.05), rd.uniform(-0.04, 0.04), 0))
        db = MB()
        db.ico((0, 0, 0), rd.uniform(0.003, 0.006), '#fefefe', sub=0)
        o = db.build(f'dust{ci}_{k}')
        o.data.materials[0] = dmat
        vx = Vector((rd.uniform(-0.08, 0.08), rd.uniform(-0.05, 0.05), 0))
        loc, scl = [], []
        for f in range(NK):
            t = (f - f0) / FPS
            if t < 0:
                loc.append(tuple(s0)); scl.append((0, 0, 0))
                continue
            z = -0.5 * 1.2 * t * t if t < 0.5 else -0.15 - 0.6 * (t - 0.5)      # falls, then drifts (air drag)
            loc.append(tuple(s0 + vx * t + Vector((0, 0, z))))
            s = 1.0 if t < 1.6 else max(0.0, 1 - (t - 1.6) / 0.4)
            scl.append((s, s, s))
        bake_obj(o, loc, 'location')
        bake_obj(o, scl, 'scale')
if CAMN == 'lower':                                      # one straw stalk slides off the near edge at 19.5 s and drops
    sk = MB()
    sk.tri((0, 0, 0), (0.18, 0.0, 0.0), (0.09, 0.009, 0.003), STRAW_T[2])
    so = sk.build('stalk_fall')
    f0 = int(round((19.5 - T_START) * FPS))
    p0 = Vector((-0.35, OY0 - 0.08, 0.006))
    loc, rot = [], []
    for f in range(NK):
        t = (f - f0) / FPS
        if t < 0:
            loc.append(tuple(p0)); rot.append((0, 0, 0.3))
        elif t < 0.25:
            loc.append(tuple(p0 + Vector((0, 0.1 * t / 0.25, 0)))); rot.append((0, 0.6 * t / 0.25, 0.3))
        else:
            u = t - 0.25
            loc.append(tuple(p0 + Vector((0.02 * u, 0.1 + 0.05 * u, -min(1.35, 4.9 * u * u))))); rot.append((0.4 * u, 0.6 + 2.2 * u, 0.3 + 1.1 * u))
    bake_obj(so, loc, 'location')
    bake_obj(so, rot, 'rotation_euler')

# shift so the visible half is the outer 960 px: the frame is 1056 wide, the bleed is on the right; the camera axis
# stays at the frame centre (the contract's numbers are measured in the full 1056 frame)

# ---------------------------------------------------------------- light and look: one lantern, a dim blue world
sun.data.energy = 0.0
sun.hide_render = True
LKM = {'__name__': 'look'}
exec(compile(open(os.path.join(ROOT, 'ep1', 'blender', 'look.py'), encoding='utf-8').read(), os.path.join(ROOT, 'ep1', 'blender', 'look.py'), 'exec'), LKM)
RULES = {c: (0.08, 1.4, None, 0.95) for c in PINE + [PINE_PALE]}
RULES.update({c: (0.05, 0.9, None, 1.0) for c in PLASTER + PLASTER_SCUFF})
RULES.update({c: (0.12, 1.8, None, 1.0) for c in STRAW_T})
RULES.update({BRONZE: (0.1, 3.0, None, 1.0), BRONZE_LT: (0.08, 3.0, None, 1.0)})
LKM['finish'](sc, rules=RULES, haze=(2.5, 14.0, float(os.environ.get('HAZE', '0.14'))), shadow_fill='#1a2740', fill_strength=float(os.environ.get('AMB', '1.6')))
ctn = sc.node_tree
mixn = [n for n in ctn.nodes if n.type == 'MIX_RGB'][0]
mixn.inputs[2].default_value = lin('#1c2436')
_rp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
for el in _rp.color_ramp.elements:
    el.color = lin('#0b1120')


def bronze_rim(m_):
    """fix r3: a warm bronze rim on the lantern side and a cool edge on the window side (Layer Weight facing x the normal's
    turn toward each), into the emission: the bell's shape reads against the dark without a second light"""
    nt, L = m_.node_tree, m_.node_tree.links
    b_ = nt.nodes['Principled BSDF']
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    out = None
    for dvec, col, k in (((-0.35, -0.92, -0.17), (1.0, 0.62, 0.3), RIMW), ((-0.17, 0.72, 0.67), (0.35, 0.5, 0.85), RIMC)):
        dp = nt.nodes.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
        dp.inputs[1].default_value = Vector(dvec).normalized()
        L.new(geo.outputs['Normal'], dp.inputs[0])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.clamp = True
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -0.1, 0.8
        L.new(dp.outputs['Value'], mr.inputs['Value'])
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        L.new(mr.outputs['Result'], mu.inputs[0]); L.new(lw.outputs['Facing'], mu.inputs[1])
        mu2 = nt.nodes.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.inputs[1].default_value = k
        L.new(mu.outputs[0], mu2.inputs[0])
        sc_ = nt.nodes.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'
        sc_.inputs[0].default_value = col
        L.new(mu2.outputs[0], sc_.inputs['Scale'])
        if out is None:
            out = sc_.outputs[0]
        else:
            ad = nt.nodes.new('ShaderNodeVectorMath'); ad.operation = 'ADD'
            L.new(out, ad.inputs[0]); L.new(sc_.outputs[0], ad.inputs[1])
            out = ad.outputs[0]
    L.new(out, b_.inputs['Emission Color'])
    b_.inputs['Emission Strength'].default_value = 1.0


RIMW, RIMC = float(os.environ.get('RIMW', '0.38')), float(os.environ.get('RIMC', '0.18'))
for m_ in bpy.data.materials:                            # the bronze catches the lantern: a little metal, a little gloss
    if m_.name.lower() in (BRONZE, BRONZE_LT, BRONZE_DK) and m_.use_nodes:
        b_ = m_.node_tree.nodes.get('Principled BSDF')
        if b_:
            b_.inputs['Metallic'].default_value = 0.25
            b_.inputs['Roughness'].default_value = 0.4
            b_.inputs['Specular IOR Level'].default_value = 0.5
            bronze_rim(m_)
ee = sc.eevee
ee.use_soft_shadows = True
ee.shadow_cube_size = '4096'
ee.use_gtao = True
ee.gtao_distance = 0.6
ee.gtao_factor = 1.0
ee.use_gtao_bent_normals = False
ee.use_bloom = True
ee.bloom_threshold = 1.2
ee.bloom_intensity = 0.06
ee.bloom_radius = 4.0
ee.use_ssr = False
if os.environ.get('VT'):
    sc.view_settings.view_transform = os.environ['VT']
    sc.view_settings.look = os.environ.get('VLOOK', 'None')
for lt in bpy.data.lights:
    lt.use_contact_shadow = True
    lt.contact_shadow_distance = 0.15
LANT.use_contact_shadow = True
if 'look_v2' in bpy.app.driver_namespace and os.environ.get('LOOK_V2'):
    pass
os.environ.setdefault('LOOK_V2_MOOD', 'night')


def AFTER_BUILD():
    # projection report for the crack contract (full-frame px, y from the bottom), at T = 0, 5.7, 7.7
    if CAMN != 'crackL':
        return
    from bpy_extras.object_utils import world_to_camera_view
    W, H = 1056, 1080
    for T in (0.0, 2.84, 5.7, 7.7):
        f = int(round((T + 1.0) * FPS))
        if f >= NK:
            continue
        sc.frame_set(f)
        lip, R_ = BX[f]
        L_ = world_to_camera_view(sc, cam, lip + R_ @ Vector((-0.595, 0, 0)))
        R2 = world_to_camera_view(sc, cam, lip + R_ @ Vector((0.595, 0, 0)))
        C_ = world_to_camera_view(sc, cam, lip)
        nearedge = world_to_camera_view(sc, cam, Vector((0, OY0, 0)))
        fists = [world_to_camera_view(sc, cam, m_['M'][f] @ card_local(m_['ob'], *CH12_FIST[m_['cell']])) for m_ in MEN]
        hat = world_to_camera_view(sc, cam, MEN[0]['M'][f] @ Vector((0, 0, MEN[0]['ob']['ch'])))
        body = world_to_camera_view(sc, cam, MEN[0]['M'][f] @ Vector((0, 0, 0.9)))
        print(f'CH12 CONTRACT T={T}: lip width {round((R2.x - L_.x) * W)} px (317), axis x {round(C_.x * W)} px (634), '
              f'lip y {round(C_.y * 100, 1)} % ({round(55 - 17 * descent(T), 1)}), near edge y {round(nearedge.y * 100, 1)} %, '
              f'H1 body x {round(body.x * W / 960 * 100, 1)} % of 960, fist y {round(fists[0].y * 100, 1)} %, hat y {round(hat.y * 100, 1)} %', flush=True)
    sc.frame_set(0)
