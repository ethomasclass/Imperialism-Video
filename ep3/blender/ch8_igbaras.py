# Ep 3 ch 8 set C (ch8_BUILDSPEC.md section 6): the convent (convento) at Igbaras, Panay, Nov 27 1900, the blue hour
# before dawn. A long two-storey convento beside the church: a whitewashed limestone arcade below (7 bays, pitch 4.0 m),
# timber and capiz windows above, a hipped tile roof; a 100-gallon water tank on a timber stand OUTSIDE at the arcade's
# east end; the church front beyond; two saddled horses at a rail; across the road a low coral wall and a cart wheel.
# Two sentries (c_us_c9) under the lantern; one window lit. Nobody is at the tank; nothing is seen through the window.
#
#   blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py --python ep3/blender/ch8_igbaras.py -- <out> [scale%] [mode]
#   CAM  c1   the convent across the road: 50 mm f/2.8, a 1.2 m push over 403 frames; sentries, lanterns, horses, mist
#        c2   the tank: 85 mm f/2 from (0, -28), a 1 % push; the drip every 2 s; no figure, no horse
#        c3   later: C1's end position, grey first daylight; lanterns and window dark, nobody, two hens
# Layout (metres): x east along the road, y north away from the camera, the arcade's front plane at y 0. Bay i (0-6):
# pier -25.2 + 4i .. -24.0 + 4i, opening -24.0 + 4i .. -21.2 + 4i; the last pier 2.8 .. 4.0. Tank (6.6, -1.2). Church
# front x 11..27 at y -3, tower 27..33. Road y -9..-16. Roadside wall at y -38.6 (the spec's -44 is under C1's frame:
# the aim at z 5.2 puts the frame's bottom edge 9 deg below the horizon; see NOTES_ch8.md).
import os
HERE = os.path.dirname(os.path.abspath(__file__))
CAMN = os.environ.get('CAM', 'c1')
exec(compile(open(os.path.join(HERE, 'ch8_kit.py'), encoding='utf-8').read(), os.path.join(HERE, 'ch8_kit.py'), 'exec'))
GREY = CAMN == 'c3'
rr = random.Random(1900)
WASH, WASH2, BARE, DAMP, STREAK, ALGAE = '#d9d6cc', '#cfcbc0', '#a39a88', '#a9a79e', '#bdb9ae', '#8f9a86'
POST, PLNK, PLNK2, PLNK3 = '#3a2a20', '#5a4232', '#4e3a2c', '#654a38'
CAPIZ, MULL = '#d8d2c0', '#3a2c22'
TILE = ['#8a4a3a', '#7a4034', '#934f3e', '#6e3a30']
CORAL, CORAL2, LIME = '#b8a49a', '#a8968c', '#d6d0c4'
EARTH, EARTH2, RUT = '#8a7e6c', '#7e7262', '#6a604f'
TANKW = ['#6e5236', '#5e4630']
IRON = '#2e2e30'

# ================================================================ the ground: forecourt, road, the far field
gr = MB()
gr.poly([(-4000, -60, 0), (4000, -60, 0), (4000, 2600, 0), (-4000, 2600, 0)], [(0, 1, 2, 3)], EARTH)   # (to the ranges: a shorter plane let the pale sky show under them)
rg = random.Random(5)
for k in range(260):                                          # packed earth patches, paler and darker
    x, y = rg.uniform(-40, 40), rg.uniform(-45, 2)
    r_, a0, n = rg.uniform(0.6, 3.0), rg.uniform(0, 6.28), rg.randint(5, 7)
    gr.poly([(x + r_ * rg.uniform(0.6, 1) * math.cos(a0 + 6.283 * i / n), y + r_ * 0.6 * rg.uniform(0.6, 1) * math.sin(a0 + 6.283 * i / n), 0.005 + 0.001 * (k % 3))
             for i in range(n)], [tuple(range(n))], (EARTH2, '#948876', '#857967')[k % 3])
for yy in (-10.6, -12.2, -13.4, -15.0):                       # the road's ruts
    for k in range(40):
        x0 = -60 + k * 3.2
        gr.poly([(x0, yy - 0.12 + rg.uniform(-0.05, 0.05), 0.012), (x0 + 3.2, yy - 0.12, 0.012), (x0 + 3.2, yy + 0.12, 0.012), (x0, yy + 0.12, 0.012)],
                [(0, 1, 2, 3)], RUT)
for k in range(120):                                          # hoof prints and wheel marks on the forecourt and the road
    x, y = rg.uniform(-30, 30), rg.uniform(-16, -1)
    gr.poly([(x + 0.07 * math.cos(6.283 * i / 6), y + 0.07 * math.sin(6.283 * i / 6), 0.014) for i in range(6)], [tuple(range(6))], '#5e5546')
gr.build('ground')
grass = Soup()
for k in range(900):                                          # grass along the wall foot, the road edges and the convento's base
    zone = k % 3
    if zone == 0:
        x, y = rg.uniform(-26, 4), rg.uniform(-0.9, -0.5)
    elif zone == 1:
        x, y = rg.uniform(-30, 30), rg.choice((rg.uniform(-9.2, -8.6), rg.uniform(-16.5, -15.9)))
    else:
        x, y = rg.uniform(-14, 4), rg.uniform(-38.4, -37.6)
    for b in range(3):
        an, h = rg.uniform(0, 6.28), rg.uniform(0.08, 0.3)
        grass.face([(x - 0.03 * math.cos(an), y - 0.03 * math.sin(an), 0), (x + 0.03 * math.cos(an), y + 0.03 * math.sin(an), 0),
                    (x + rg.uniform(-0.08, 0.08), y + rg.uniform(-0.08, 0.08), h)])
GRASS = grass.build('grass', '#5f6a4c')

# ================================================================ the convento
X0C, X1C = -25.2, 4.0
DEP = 12.0
cv = MB()
FW_ = 0.9                                                     # ground-floor wall thickness
def arch_pts(x0, x1, zs, zc, n=10):
    r = (x1 - x0) / 2
    k_ = (zc - zs) / r
    return [((x0 + x1) / 2 - r * math.cos(math.pi * i / n), zs + k_ * r * math.sin(math.pi * i / n)) for i in range(n + 1)]
piers = [(-25.2 + 4 * i, -24.0 + 4 * i) for i in range(7)] + [(2.8, 4.0)]
for i, (p0, p1) in enumerate(piers):
    cv.box(p0, 0, 0.18, p1, FW_, 4.2, WASH if i % 2 else WASH2)
    cv.box(p0 - 0.06, -0.06, 2.48, p1 + 0.06, FW_ + 0.06, 2.64, '#e2dfd6')          # the moulded impost
    cv.box(p0 - 0.04, -0.04, 2.42, p1 + 0.04, FW_ + 0.04, 2.48, '#c9c5ba')
    cv.box(p0 - 0.03, -0.03, 0.18, p1 + 0.03, FW_ + 0.03, 0.78, DAMP)             # the damp band
    for sx in (p0, p1):                                       # chipped bases
        if rr.random() < 0.6:
            cv.box(sx - 0.05, -0.05, 0.18, sx + 0.07 * (1 if sx == p0 else -1), 0.12, 0.18 + rr.uniform(0.1, 0.3), '#8f8a7e')
for i in range(7):                                            # the spandrels over the openings, in strips round the arch
    o0, o1 = -24.0 + 4 * i, -21.2 + 4 * i
    pts = arch_pts(o0, o1, 2.6, 3.9)
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        cv.prism_y([(xa, za), (xb, zb), (xb, 4.2), (xa, 4.2)], 0.0, FW_, WASH)
    cv.box(o0 - 0.02, -0.02, 2.55, o0 + 0.02, FW_, 2.64, '#e2dfd6')
cv.box(X0C - 0.3, -0.45, 0.0, X1C + 0.3, 0.0, 0.18, '#b8b2a4')            # the stone step along the front
for k in range(40):
    x = X0C + k * 0.74
    cv.box(x, -0.46, 0.17, x + 0.02, -0.0, 0.185, '#8f8a7e')
# weathering: bare coursed stone where the lime wash has fallen, rain streaks under the sill line, algae at two downpipes
for k in range(34):
    i = rr.randrange(8)
    p0, p1 = piers[i]
    z = rr.uniform(0.9, 3.8)
    x = rr.uniform(p0 + 0.1, p1 - 0.1)
    w_, h_ = rr.uniform(0.2, 0.45), rr.uniform(0.25, 0.6)
    cv.box(x - w_ / 2, -0.012, z, x + w_ / 2, 0.0, z + h_, BARE)
    for c in range(int(h_ / 0.2)):                            # the courses showing
        cv.box(x - w_ / 2, -0.016, z + c * 0.2 + 0.18, x + w_ / 2, -0.012, z + c * 0.2 + 0.2, '#8a8170')
for k in range(60):
    x = rr.uniform(X0C, X1C)
    if any(o0 + 0.1 < x < o0 + 2.7 for o0 in [-24.0 + 4 * i for i in range(7)]):
        z1, z0 = 4.15, 3.95 - rr.uniform(0.0, 0.3)
    else:
        z1, z0 = 4.15, rr.uniform(1.8, 3.6)
    cv.box(x, -0.014, z0, x + rr.uniform(0.04, 0.12), -0.003, z1, STREAK)
for x in (-12.4, -0.4):
    cv.box(x - 0.25, -0.015, 0.2, x + 0.25, -0.004, 4.1, ALGAE)
    cv.cyl((x, -0.12, 0.2), (x, -0.12, 4.3), 0.05, 0.05, '#4a4038', n=6)          # a downpipe (bamboo, dark)
# the corridor: a flag floor, the inner wall with two plank doors and a barred window, joists overhead
for i in range(30):
    for j in range(4):
        x0, y0 = X0C + i * (X1C - X0C) / 30, FW_ + j * 0.65
        cv.box(x0 + 0.02, y0 + 0.02, 0.17, x0 + (X1C - X0C) / 30 - 0.02, y0 + 0.63, 0.19, ('#8f8a80', '#9a958a', '#85807a')[(i + j) % 3])
cv.box(X0C, FW_ + 2.6, 0.18, X1C, FW_ + 2.7, 4.2, '#b8b4aa')
for bx in (-16.0 + 1.4, -4.0 + 1.4):
    cv.box(bx - 0.6, FW_ + 2.58, 0.19, bx + 0.6, FW_ + 2.6, 2.4, '#4a3426')
    for k in range(5):
        cv.box(bx - 0.6 + k * 0.24, FW_ + 2.57, 0.19, bx - 0.6 + k * 0.24 + 0.015, FW_ + 2.58, 2.4, '#2a1e16')
cv.box(-11.0, FW_ + 2.58, 1.2, -9.8, FW_ + 2.6, 2.2, '#1a1612')
for k in range(5):
    cv.cyl((-10.9 + k * 0.25, FW_ + 2.56, 1.2), (-10.9 + k * 0.25, FW_ + 2.56, 2.2), 0.015, 0.015, IRON, n=4)
for k in range(30):
    x = X0C + 0.3 + k * 1.0
    cv.box(x, FW_, 4.0, x + 0.14, FW_ + 2.7, 4.2, POST)
cv.box(X0C, FW_, 4.18, X1C, FW_ + 2.7, 4.2, '#2e241c')
cv.box(X0C, FW_ + 2.7, 0.0, X1C, DEP, 4.2, WASH2)                   # the rooms behind (a block)
cv.box(X1C - 0.9, 0.0, 0.0, X1C, DEP, 4.2, WASH)                     # the east end wall
cv.build('convento_ground')

# the upper storey: timber, 3.4 m, overhanging 0.5 m; posts on the bay lines, capiz windows, ventanillas, plank walls
up = MB()
Y0U = -0.5
Z0U, Z1U = 4.2, 7.6
up.box(X0C - 0.5, Y0U + 0.08, Z0U - 0.12, X1C + 0.5, DEP, Z0U + 0.06, POST)         # the floor beam
for k in range(36):                                           # joist ends under the overhang
    x = X0C - 0.4 + k * 0.84
    up.box(x, Y0U - 0.02, Z0U - 0.32, x + 0.14, 0.9, Z0U - 0.12, POST)
for i in range(8):
    xc = (piers[i][0] + piers[i][1]) / 2
    up.box(xc - 0.11, Y0U - 0.06, Z0U, xc + 0.11, Y0U + 0.12, Z1U, POST)
LIT_BAY = 3
WINDOWS = []
for i in range(7):
    xa = (piers[i][0] + piers[i][1]) / 2 + 0.11
    xb = (piers[i + 1][0] + piers[i + 1][1]) / 2 - 0.11
    # below the sill: a plank band, then the ventanilla (a row of turned balusters behind a sliding panel)
    for k in range(3):
        up.box(xa, Y0U, Z0U + 0.06 + k * 0.2, xb, Y0U + 0.06, Z0U + 0.24 + k * 0.2, (PLNK, PLNK2, PLNK3)[(i + k) % 3])
    up.box(xa, Y0U + 0.04, Z0U + 0.66, xb, Y0U + 0.08, Z0U + 1.0, '#1c1510')
    nb_ = int((xb - xa) / 0.16)
    for k in range(nb_):
        x = xa + (k + 0.5) * (xb - xa) / nb_
        up.cyl((x, Y0U + 0.02, Z0U + 0.66), (x, Y0U + 0.02, Z0U + 1.0), 0.03, 0.03, '#6a4e38', n=5)
        up.cyl((x, Y0U + 0.02, Z0U + 0.79), (x, Y0U + 0.02, Z0U + 0.86), 0.045, 0.045, '#6a4e38', n=5)
    up.box(xa - 0.05, Y0U - 0.1, Z0U + 1.0, xb + 0.05, Y0U + 0.06, Z0U + 1.08, POST)    # the sill
    # two capiz windows, each 1.6 x 1.5, a lattice of 8 x 10 small panes
    wz0, wz1 = Z0U + 1.1, Z0U + 2.6
    for wk in range(2):
        wx0 = xa + 0.1 + wk * ((xb - xa - 0.2) / 2)
        wx1 = wx0 + (xb - xa - 0.2) / 2 - 0.04
        if i == LIT_BAY:
            WINDOWS.append((wx0, wx1, wz0, wz1))
        else:
            up.box(wx0, Y0U + 0.02, wz0, wx1, Y0U + 0.05, wz1, CAPIZ)
        for c in range(9):
            x = wx0 + (wx1 - wx0) * c / 8
            up.box(x - 0.012, Y0U - 0.0, wz0, x + 0.012, Y0U + 0.02, wz1, MULL)
        for r in range(11):
            z = wz0 + (wz1 - wz0) * r / 10
            up.box(wx0, Y0U - 0.0, z - 0.012, wx1, Y0U + 0.02, z + 0.012, MULL)
        up.box(wx0 - 0.04, Y0U - 0.03, wz0 - 0.04, wx0, Y0U + 0.06, wz1 + 0.04, POST)
        up.box(wx1, Y0U - 0.03, wz0 - 0.04, wx1 + 0.04, Y0U + 0.06, wz1 + 0.04, POST)
    for k in range(4):                                        # the plank wall over the windows to the eaves
        up.box(xa, Y0U, wz1 + 0.05 + k * 0.22, xb, Y0U + 0.06, wz1 + 0.25 + k * 0.22, (PLNK2, PLNK, PLNK3)[(i + k) % 3])
up.box(X0C - 0.5, Y0U + 0.06, Z0U, X1C + 0.5, DEP, Z1U, '#3a2c22')               # the inside dark
up.box(X1C + 0.4, Y0U, Z0U, X1C + 0.5, DEP, Z1U, PLNK2)
up.build('convento_upper')
# the lit window: warm light through the shell panes (the lattice is in 'convento_upper')
if not GREY:
    lw_m = emat('lit_capiz', '#f3c98a', 2.2)
    for k, (wx0, wx1, wz0, wz1) in enumerate(WINDOWS):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=((wx0 + wx1) / 2, Y0U + 0.035, (wz0 + wz1) / 2), rotation=(math.pi / 2, 0, 0))
        w_ = bpy.context.active_object
        w_.name = f'lit_window{k}'
        w_.scale = (wx1 - wx0, wz1 - wz0, 1)
        w_.data.materials.append(lw_m)
    sp = bpy.data.lights.new('window_spill', 'AREA')
    sp.shape, sp.size, sp.size_y = 'RECTANGLE', 3.2, 1.2
    sp.color, sp.energy = (1.0, 0.75, 0.48), 60.0
    so = bpy.data.objects.new('window_spill', sp)
    sc.collection.objects.link(so)
    so.location = ((WINDOWS[0][0] + WINDOWS[-1][1]) / 2, Y0U - 0.25, WINDOWS[0][2] + 0.4)
    so.rotation_euler = (math.radians(120), 0, 0)
else:
    dm_ = MB()
    for (wx0, wx1, wz0, wz1) in WINDOWS:
        dm_.box(wx0, Y0U + 0.02, wz0, wx1, Y0U + 0.05, wz1, CAPIZ)
    dm_.build('window_dark')

# the roof: hipped, clay tile in courses with barrel lines, eaves 0.9 m, a wooden gutter, a few slipped tiles
rf = MB()
EAV = 0.9
RY0, RY1 = Y0U - EAV, DEP + EAV
RX0, RX1 = X0C - 0.5 - EAV, X1C + 0.5 + EAV
ZE = Z1U - EAV * math.tan(math.radians(30))
HALF = (RY1 - RY0) / 2
ZR = ZE + HALF * math.tan(math.radians(30))
YM = (RY0 + RY1) / 2
rows_ = int(HALF / 0.36)
for r in range(rows_):
    u0, u1 = r / rows_, (r + 1) / rows_
    for side in (-1, 1):                                      # front (south) and back slopes, between the hips
        ya = RY0 + HALF * u0 if side < 0 else RY1 - HALF * u0
        yb = RY0 + HALF * u1 if side < 0 else RY1 - HALF * u1
        za, zb = ZE + (ZR - ZE) * u0, ZE + (ZR - ZE) * u1
        xa0, xa1 = RX0 + HALF * u0, RX1 - HALF * u0
        xb0, xb1 = RX0 + HALF * u1, RX1 - HALF * u1
        n_ = int((xa1 - xa0) / 0.3)
        for k in range(n_):
            s0, s1 = k / n_, (k + 1) / n_
            q = [(xa0 + (xa1 - xa0) * s0, ya, za + 0.04), (xa0 + (xa1 - xa0) * s1, ya, za + 0.04),
                 (xb0 + (xb1 - xb0) * s1, yb, zb + 0.04), (xb0 + (xb1 - xb0) * s0, yb, zb + 0.04)]
            col = TILE[(k + r * 3 + (k * 7919 + r * 104729) % 5) % 4]
            rf.poly(q, [(0, 1, 2, 3)] if side < 0 else [(3, 2, 1, 0)], col)
            if side < 0:
                rf.poly([(q[0][0], q[0][1] - 0.02, q[0][2] + 0.02), (q[0][0] + 0.025, q[0][1] - 0.02, q[0][2] + 0.02),
                         (q[3][0] + 0.025, q[3][1] - 0.02, q[3][2] + 0.02), (q[3][0], q[3][1] - 0.02, q[3][2] + 0.02)], [(0, 1, 2, 3)], '#5a2e26')
        if side < 0:                                          # the course's lower lip: a dark line of shadow
            rf.poly([(xa0, ya - 0.02, za + 0.02), (xa1, ya - 0.02, za + 0.02), (xa1, ya - 0.02, za + 0.09), (xa0, ya - 0.02, za + 0.09)], [(0, 1, 2, 3)], '#4a2620')
    for side in (-1, 1):                                      # the hip ends (east and west)
        xa = RX0 + HALF * u0 if side < 0 else RX1 - HALF * u0
        xb = RX0 + HALF * u1 if side < 0 else RX1 - HALF * u1
        za, zb = ZE + (ZR - ZE) * u0, ZE + (ZR - ZE) * u1
        q = [(xa, RY0 + HALF * u0, za + 0.04), (xa, RY1 - HALF * u0, za + 0.04), (xb, RY1 - HALF * u1, zb + 0.04), (xb, RY0 + HALF * u1, zb + 0.04)]
        rf.poly(q, [(0, 1, 2, 3)] if side > 0 else [(3, 2, 1, 0)], TILE[(r + (1 if side > 0 else 2)) % 4])
rf.box(RX0 + HALF, YM - 0.12, ZR, RX1 - HALF, YM + 0.12, ZR + 0.16, '#6e3a30')
for k in range(9):                                            # slipped tiles
    x = rr.uniform(RX0 + 3, RX1 - 3)
    u = rr.uniform(0.15, 0.8)
    rf.obox(x, RY0 + HALF * u - 0.15, ZE + (ZR - ZE) * u + 0.07, rr.uniform(-0.3, 0.3), 0.16, 0.22, 0.025, TILE[k % 4], pitch=0.0)
rf.box(RX0, RY0 - 0.18, ZE - 0.22, RX1, RY0, ZE - 0.02, '#4e3a2c')              # the wooden gutter along the front eave
rf.box(RX0, RY0 - 0.2, ZE - 0.24, RX1, RY0 - 0.16, ZE + 0.02, '#5a4232')
rf.cyl((RX1 - 0.3, RY0 - 0.1, ZE - 0.2), (6.35, -1.25, 3.12), 0.055, 0.05, '#8a8a52', n=6)    # the split-bamboo spout to the tank
rf.box(RX0, RY0, ZE - 0.4, RX1, RY0 + 0.5, ZE - 0.02, '#2a201a')                # the eave's underside in shadow
rf.build('roof')

# ================================================================ the tank on its stand, the tap, the stain
TX, TY = 6.6, -1.2
tk = MB()
for sx in (-1, 1):
    for sy in (-1, 1):
        tk.cyl((TX + sx * 0.75, TY + sy * 0.75, -0.05), (TX + sx * 0.55, TY + sy * 0.55, 2.0), 0.065, 0.06, '#4a3a2c', n=4)
for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):    # X-braces
    pa0 = Vector((TX + a[0] * 0.72, TY + a[1] * 0.72, 0.25))
    pb1 = Vector((TX + b[0] * 0.58, TY + b[1] * 0.58, 1.8))
    pa1 = Vector((TX + a[0] * 0.58, TY + a[1] * 0.58, 1.8))
    pb0 = Vector((TX + b[0] * 0.72, TY + b[1] * 0.72, 0.25))
    tk.cyl(pa0, pb1, 0.035, 0.035, '#55432f', n=4)
    tk.cyl(pb0, pa1, 0.035, 0.035, '#55432f', n=4)
for k in range(6):                                            # the platform planks
    y = TY - 0.65 + k * 0.22
    tk.box(TX - 0.7, y, 1.98, TX + 0.7, y + 0.2, 2.06, ('#6a523a', '#5e4834')[k % 2])
for k in range(14):                                           # the cask: 14 staves, bulging a little
    a0, a1 = 2 * math.pi * k / 14, 2 * math.pi * (k + 1) / 14
    for (za, zb, ra, rb_) in ((2.06, 2.5, 0.38, 0.41), (2.5, 2.96, 0.41, 0.38)):
        tk.poly([(TX + ra * math.cos(a0), TY + ra * math.sin(a0), za), (TX + ra * math.cos(a1), TY + ra * math.sin(a1), za),
                 (TX + rb_ * math.cos(a1), TY + rb_ * math.sin(a1), zb), (TX + rb_ * math.cos(a0), TY + rb_ * math.sin(a0), zb)], [(0, 1, 2, 3)], TANKW[k % 2])
for z, r_ in ((2.18, 0.395), (2.5, 0.415), (2.84, 0.395)):
    tk.cyl((TX, TY, z - 0.03), (TX, TY, z + 0.03), r_ + 0.012, r_ + 0.012, IRON, n=14, caps=False)
for k in range(5):                                            # the plank lid
    tk.box(TX - 0.4 + k * 0.16, TY - 0.38, 2.96, TX - 0.26 + k * 0.16, TY + 0.38, 3.0, ('#6a523a', '#5a4430')[k % 2])
TAP = Vector((TX + 0.32, TY - 0.32, 2.1))
tk.cyl((TX + 0.27, TY - 0.27, 2.12), TAP + Vector((0.12, -0.12, 0)), 0.02, 0.02, IRON, n=6)
tk.cyl(TAP + Vector((0.12, -0.12, 0.0)), TAP + Vector((0.12, -0.12, -0.1)), 0.018, 0.014, '#b08a3e', n=6)
tk.cyl(TAP + Vector((0.12, -0.12, 0.02)), TAP + Vector((0.12, -0.12, 0.07)), 0.008, 0.008, '#b08a3e', n=4)
tk.build('tank')
TAPOUT = TAP + Vector((0.12, -0.12, -0.11))
# the wet stain (roughly round, 1.4 x 0.9) and a puddle that takes L2's highlight
st_ = MB()
rs = random.Random(66)
n = 14
st_.poly([(TAPOUT.x - 0.1 + 0.7 * math.cos(6.283 * i / n) * rs.uniform(0.85, 1.1), TAPOUT.y + 0.45 * math.sin(6.283 * i / n) * rs.uniform(0.85, 1.1),
           0.016) for i in range(n)], [tuple(range(n))], '#3a342e')
st_ob = st_.build('stain')
pm = bpy.data.materials.new('puddle')
pm.use_nodes = True
bs = pm.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value = lin('#2a2824')
bs.inputs['Roughness'].default_value = 0.04
bs.inputs['Specular IOR Level'].default_value = 0.9
pud = mesh_from('puddle', [(TAPOUT.x + 0.34 * math.cos(6.283 * i / 12) * (1.15 if i % 3 else 0.95), TAPOUT.y + 0.26 * math.sin(6.283 * i / 12), 0.019) for i in range(12)],
                [tuple(range(12))], '#2a2824')
pud.data.materials[0] = pm
sm_ = pm.copy()
sm_.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.25
sm_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin('#2e2a26')
st_ob.data.materials[0] = sm_
if not GREY:                                                  # the lantern caught in the puddle: a warm sliver on the water
    hl = mesh_from('puddle_glint', [(TAPOUT.x - 0.16 + 0.12 * math.cos(6.283 * i / 10), TAPOUT.y + 0.05 + 0.03 * math.sin(6.283 * i / 10), 0.021) for i in range(10)],
                   [tuple(range(10))], '#ffcf8a')
    hl.data.materials[0] = emat('glint', '#ffc880', 2.5)
if GREY:
    for ob_ in (bpy.data.objects['stain'], pud):
        ob_.scale = (0.8, 0.8, 1)
        ob_.location = (TAPOUT.x * 0.2, TAPOUT.y * 0.2, 0)
    pud.data.materials[0] = mat('#3a3630')

# ================================================================ the church front, the tower mass
chm = MB()
FX0, FX1, FY_ = 11.0, 27.0, -3.0
for k in range(int((FX1 - FX0) / 0.5)):
    for j in range(int(13.0 / 0.45)):
        x0, z0 = FX0 + k * 0.5 + (0.25 if j % 2 else 0), j * 0.45
        if x0 + 0.48 > FX1:
            continue
        chm.box(x0 + 0.03, FY_ - 0.04, z0 + 0.03, x0 + 0.47, FY_, z0 + 0.42, (CORAL, CORAL2, '#c2ada2', '#977f74', '#ad978c')[(k * 3 + j * 7) % 5])
chm.box(FX0, FY_, 0, FX1, FY_ + 0.6, 13.0, '#4a403c')
for j in range(int(13.0 / 0.45)):                            # (its west flank, seen from C2: courses too)
    for k in range(1):
        chm.box(FX0 - 0.04, FY_ + 0.03, j * 0.45 + 0.03, FX0, FY_ + 0.57, j * 0.45 + 0.42, (CORAL, CORAL2, '#977f74')[j % 3])

for x in (FX0 + 0.6, FX0 + 4.6, FX1 - 4.6, FX1 - 0.6):       # pilasters (with a base and capital) and a string course
    chm.box(x - 0.45, FY_ - 0.35, 0, x + 0.45, FY_, 12.6, '#b6a298')
    chm.box(x - 0.6, FY_ - 0.5, 0, x + 0.6, FY_, 0.7, '#9e8a80')
    chm.box(x - 0.58, FY_ - 0.48, 6.0, x + 0.58, FY_, 6.4, '#c4b2a8')
    for z in range(1, 12):
        chm.box(x - 0.46, FY_ - 0.36, z * 1.05, x + 0.46, FY_ - 0.34, z * 1.05 + 0.04, '#7e6c64')
chm.box(FX0 - 0.1, FY_ - 0.4, 6.4, FX1 + 0.1, FY_, 6.75, '#c4b2a8')
for k in range(14):                                           # lime patches
    x, z = rr.uniform(FX0 + 0.5, FX1 - 0.5), rr.uniform(0.6, 12)
    w_, h_ = rr.uniform(0.3, 1.1), rr.uniform(0.3, 0.9)
    chm.box(x, FY_ - 0.03, z, x + w_, FY_ - 0.022, z + h_, LIME)
pts = arch_pts(17.4, 20.6, 2.8, 4.4)
chm.prism_y([(x, z) for x, z in pts] + [(20.6, 0.0), (17.4, 0.0)], FY_ - 0.06, FY_ + 0.02, '#2a2420')
for x in (13.0, 25.0):
    chm.box(x - 0.5, FY_ - 0.05, 8.0, x + 0.5, FY_ + 0.01, 10.0, '#2a2622')
chm.box(27.0, FY_, 0, 33.0, FY_ + 6.0, 24.0, CORAL2)               # the tower (a simple mass, for shadow and C3's sky line)
chm.box(27.4, FY_ - 0.02, 17.5, 32.6, FY_ + 0.02, 21.0, '#6e625a')
chm.poly([(26.8, FY_ - 0.2, 24), (33.2, FY_ - 0.2, 24), (30, FY_ + 3, 27.5)], [(0, 1, 2)], '#8e7a70')
chm.build('church')

# ================================================================ the near side: the roadside wall, the cart wheel and shaft
wl = MB()
WY = -38.6
for k in range(26):
    x0 = -13.0 + k * 0.48
    for j in range(2):
        if k == 14 and j == 1:
            continue                                          # the missing block
        wl.box(x0 + 0.015, WY - 0.2, j * 0.35, x0 + 0.465, WY + 0.2, j * 0.35 + 0.34, (CORAL, CORAL2, '#9e8c82')[(k + j * 2) % 3])
wl.build('road_wall')
WH = Vector((-1.95, -44.3, 0.62))                             # the cart wheel (2.9 m in front of C1's start)
if CAMN == 'c2':
    WH = Vector((-3.0, -30.5, 0.62))
whm = MB()
nsp = 12
for k in range(24):
    a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
    for (ra, rb_, col) in ((0.62, 0.55, '#4a3a2c'), (0.55, 0.53, '#3a2c22')):
        q = [(WH.x + ra * math.cos(a0), WH.y - 0.05, WH.z + ra * math.sin(a0)), (WH.x + ra * math.cos(a1), WH.y - 0.05, WH.z + ra * math.sin(a1)),
             (WH.x + rb_ * math.cos(a1), WH.y - 0.05, WH.z + rb_ * math.sin(a1)), (WH.x + rb_ * math.cos(a0), WH.y - 0.05, WH.z + rb_ * math.sin(a0))]
        whm.poly(q + [(a, b + 0.1, c) for a, b, c in q], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1)], col)
for k in range(nsp):
    a = 2 * math.pi * k / nsp
    whm.cyl((WH.x + 0.1 * math.cos(a), WH.y, WH.z + 0.1 * math.sin(a)), (WH.x + 0.54 * math.cos(a), WH.y, WH.z + 0.54 * math.sin(a)), 0.025, 0.02, '#5a4632', n=4)
whm.cyl((WH.x, WH.y - 0.15, WH.z), (WH.x, WH.y + 0.2, WH.z), 0.11, 0.1, '#3a2c22', n=8)
if CAMN == 'c2':                                              # (C2: the shaft crossing the bottom-left corner 2 m from the lens)
    whm.cyl((-1.9, -26.6, 0.4), (-0.2, -25.9, 1.05), 0.05, 0.045, '#4e3c2c', n=6)
else:
    whm.cyl((WH.x + 0.3, WH.y + 0.1, WH.z + 0.1), (WH.x + 2.6, WH.y + 2.2, 0.05), 0.05, 0.045, '#4e3c2c', n=6)
whm.build('cart_wheel')

# ================================================================ horses at a rail before the church corner
hr = MB()
for x in (11.5, 14.0):
    hr.cyl((x, -6.0, -0.1), (x, -6.0, 1.1), 0.07, 0.06, '#4a3a2c', n=6)
hr.cyl((11.4, -6.0, 1.05), (14.1, -6.0, 1.05), 0.05, 0.05, '#5a4632', n=6)
hr.build('hitching_rail')
HORSES = []


def horse(name, loc, yaw, col, dark, seed):
    """a saddled riding horse facing local +x (after ep2/blender/parkrow.py's horse(), the carriage harness stripped):
    body and legs one mesh; the neck+head, each ear and the tail split off as children so they can move"""
    root = empty(name, loc)
    root.rotation_euler = (0, 0, yaw)
    mb = MB()
    mb.cyl((-0.8, 0, 1.22), (0.75, 0, 1.24), 0.36, 0.38, col, n=9)
    for sx, sy, ph in ((0.6, -0.17, 0.05), (0.6, 0.17, -0.05), (-0.62, -0.17, -0.06), (-0.62, 0.17, 0.06)):
        mb.cyl((sx, sy, 1.05), (sx + ph, sy, 0.55), 0.1, 0.065, col, n=6)
        mb.cyl((sx + ph, sy, 0.55), (sx + ph * 0.5, sy, 0.1), 0.06, 0.05, col, n=6)
        mb.cyl((sx + ph * 0.5, sy, 0.1), (sx + ph * 0.5 + 0.02, sy, 0.0), 0.07, 0.08, dark, n=6)
    mb.cyl((-0.95, 0, 1.2), (-0.8, 0, 1.36), 0.3, 0.33, col, n=8)
    mb.cyl((0.7, 0, 1.25), (0.9, 0, 1.32), 0.34, 0.26, col, n=8)
    # the McClellan saddle (tan), a dark blanket under it, the girth
    mb.box(-0.42, -0.43, 1.46, 0.3, 0.43, 1.52, '#2a2e3a')
    mb.box(-0.38, -0.26, 1.56, 0.18, 0.26, 1.66, '#a8784a')
    mb.box(-0.42, -0.2, 1.6, -0.3, 0.2, 1.8, '#9a6a40')
    mb.box(0.12, -0.16, 1.6, 0.24, 0.16, 1.76, '#9a6a40')
    for s_ in (-1, 1):
        mb.cyl((-0.05, s_ * 0.36, 1.5), (-0.05, s_ * 0.38, 0.95), 0.025, 0.025, '#5a3e28', n=4)     # girth
        mb.cyl((-0.1, s_ * 0.4, 1.55), (-0.12, s_ * 0.42, 1.0), 0.01, 0.01, '#3a2a1c', n=3)         # stirrup leather
        mb.box(-0.17, s_ * 0.44 - 0.03, 0.92, -0.07, s_ * 0.44 + 0.03, 1.0, '#3a2a1c')
    body = mb.build(name + '_body')
    body.parent = root
    neck = empty(name + '_neck', (0.75, 0, 1.4), root)
    nb = MB()
    nb.cyl((0, 0, 0), (0.42, 0, 0.5), 0.24, 0.16, col, n=7)
    nb.cyl((0.38, 0, 0.53), (0.82, 0, 0.22), 0.15, 0.09, col, n=6)
    nb.cyl((0.8, 0, 0.23), (0.9, 0, 0.17), 0.09, 0.08, dark, n=6)
    nb.poly([(0.02, -0.02, 0.18), (0.42, -0.02, 0.66), (0.42, 0.02, 0.66), (0.02, 0.02, 0.18)], [(0, 1, 2, 3), (3, 2, 1, 0)], dark)   # the mane
    nb.cyl((0.45, -0.13, 0.5), (0.78, -0.09, 0.22), 0.012, 0.012, '#2a1e16', n=3)                 # bridle cheek straps
    nb.cyl((0.45, 0.13, 0.5), (0.78, 0.09, 0.22), 0.012, 0.012, '#2a1e16', n=3)
    nb.cyl((0.82, -0.1, 0.18), (0.82, 0.1, 0.18), 0.012, 0.012, '#2a1e16', n=3)
    nb.build(name + '_head').parent = neck
    ears = []
    for s_ in (-1, 1):
        ep = empty(f'{name}_ear{s_}', (0.4, s_ * 0.07, 0.6), neck)
        eb = MB()
        eb.poly([(0, -0.025, 0), (0, 0.025, 0), (-0.03, 0.0, 0.13)], [(0, 1, 2), (2, 1, 0)], col)
        eb.build(f'{name}_earm{s_}').parent = ep
        ears.append(ep)
    tail = empty(name + '_tail', (-1.05, 0, 1.38), root)
    tb = MB()
    tb.poly([(0, -0.05, 0), (0, 0.05, 0), (-0.14, 0.07, -0.45), (-0.12, 0.0, -0.85), (-0.15, -0.07, -0.45)], [(0, 1, 2, 4), (4, 2, 3), (4, 3, 2), (4, 2, 1, 0)], dark)
    tb.build(name + '_tailm').parent = tail
    # reins looped over the rail
    rn = MB()
    rn.cyl((1.55, -0.1, 1.62), (2.05, -0.05, 1.08), 0.01, 0.01, '#2a1e16', n=3)
    rn.cyl((1.55, 0.1, 1.62), (2.05, 0.05, 1.08), 0.01, 0.01, '#2a1e16', n=3)
    rn.build(name + '_reins').parent = root
    HORSES.append(dict(root=root, neck=neck, ears=ears, tail=tail, body=body, seed=seed))
    return HORSES[-1]


if not GREY:
    horse('horse_bay', (12.1, -8.0, 0.0), math.radians(90), '#6a3f26', '#2a1c15', 1)
    horse('horse_brown', (13.5, -8.2, 0.0), math.radians(96), '#3e2a20', '#1e1612', 2)
    for H in HORSES:
        r_ = random.Random(H['seed'] * 31)
        # tail swish every 3-5 s (not together), one ear flick each, the bay shifts a hind hoof once at ~6 s
        t, swish = r_.uniform(0.6, 2.5), []
        while t < NK / FPS:
            swish.append(t)
            t += r_.uniform(3.0, 5.0)
        flick = r_.uniform(2.0, 9.0)
        for f in KF:
            tt = TQ[f]
            s_ = 0.0
            for t0 in swish:
                u = (tt - t0) / 0.9
                if 0 <= u <= 1:
                    s_ = math.sin(math.pi * u) * math.sin(2 * math.pi * u)
            H['tail'].rotation_euler = (0.9 * s_, 0.12 + 0.1 * abs(s_), 0.0)
            H['tail'].keyframe_insert('rotation_euler', frame=f)
            for i, e in enumerate(H['ears']):
                u = (tt - flick - 0.4 * i) / 0.5
                e.rotation_euler = (0.0, -0.4 * math.sin(math.pi * u) if 0 <= u <= 1 else 0.0, 0.0)
                e.keyframe_insert('rotation_euler', frame=f)
            H['neck'].rotation_euler = (0, 0.05 * math.sin(2 * math.pi * tt / 6.5 + H['seed']), 0.04 * math.sin(2 * math.pi * tt / 9.0 + H['seed'] * 2))
            H['neck'].keyframe_insert('rotation_euler', frame=f)
            if H['seed'] == 1:                                # the bay's weight shift at ~6 s into the body
                u = smoother((tt - 7.0) / 0.8)
                H['body'].location = (0, 0, -0.025 * u)
                H['body'].rotation_euler = (0.02 * u, 0, 0)
                H['body'].keyframe_insert('location', frame=f)
                H['body'].keyframe_insert('rotation_euler', frame=f)
        for o in [H['tail'], H['neck'], H['body']] + H['ears']:
            _const(o)

# ================================================================ behind: palm and banana masses, the low ranges
bg = MB()
rbg = random.Random(808)
FRONDS = Soup()
FRONDS_STIR = Soup()
PALMS = [(-28, 18, 15), (-21, 24, 13), (-14, 19, 16), (-6, 22, 12), (-2, 30, 17), (-30, 30, 14), (-9, 34, 15), (-18, 38, 16), (2, 18, 11),
         (36, 8, 16), (38, 20, 14), (-34, 12, 13), (-38, 26, 16), (40, 34, 17), (34, 44, 15)]
for k, (x, y, h) in enumerate(PALMS):
    top = Vector((x + rbg.uniform(-1, 1), y + rbg.uniform(-1, 1), h))
    bg.cyl((x, y, 0), top, 0.22, 0.16, '#2a2c2a', n=5)
    for f_ in range(11):
        an = 6.283 * f_ / 11 + rbg.uniform(-0.3, 0.3)
        L = rbg.uniform(3.0, 4.2)
        tip = top + Vector((math.cos(an) * L, math.sin(an) * L, -rbg.uniform(0.8, 2.4)))
        mid = top.lerp(tip, 0.5) + Vector((0, 0, 0.6))
        side = Vector((-math.sin(an), math.cos(an), 0)) * 0.42
        (FRONDS_STIR if (k in (2, 4, 8) and f_ % 4 == 0) else FRONDS).face([top, mid + side, tip, mid - side])
masses = Lumps()
for k in range(70):                                           # banana and bamboo masses: dark lumps behind the convento
    x = rbg.uniform(-40, 40)
    if 3.0 < x < 30.0:
        continue                                              # (the gap and the church side stay open to the pale horizon)                                              # (the pale gap between convento and church stays open)
    y = rbg.uniform(14, 50)
    r_ = rbg.uniform(2.5, 5.0)
    masses.add((x, y, r_ * 0.9), r_, (1.3, 1.1, 1.0), 900 + k)

bg.build('palm_trunks')
FRONDS.build('palm_fronds', '#1f2a22' if not GREY else '#4a5a44')
FST = FRONDS_STIR.build('palm_fronds_stir', '#1f2a22' if not GREY else '#4a5a44')
masses.build('tree_masses', '#1c2420' if not GREY else '#46523f')
rgm = MB()
for k in range(12):
    x0 = -1500 + k * 300
    h0, h1 = rbg.uniform(60, 180), rbg.uniform(60, 180)
    rgm.poly([(x0, 2500, -5), (x0 + 320, 2500, -5), (x0 + 320, 2500, h1), (x0 + 160, 2500, max(h0, h1) * 1.15), (x0, 2500, h0)], [(0, 1, 2, 3, 4)],
             ('#2c3a4c', '#31405a')[k % 2] if not GREY else '#8e969c')
rgm.build('ranges')

# ================================================================ sky: stars, a faint warm grey low in the east
if not GREY:
    stm = emat('star', '#dfe6f2', 3.0)
    rst = random.Random(12)
    for k in range(12):
        az = math.radians(rst.uniform(-17, 17))
        el = math.radians(rst.uniform(15.5, 20.0))
        p = Vector((-1, -47, 1.5)) + Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * 3000
        s = ico(f'star{k}', tuple(p), rst.uniform(1.0, 2.0), '#dfe6f2', 1)
        s.data.materials[0] = stm
    glow = FX['soft_mat']('east_glow', '#b9a89a', '#8f9aa3', alpha=0.55, shadows=False)
    FX['bank']('east_glow', (1600, 2600, 20), 2600, glow, seed=4, n=3, height=320)

# ================================================================ lanterns: L1 in bay 5, L2 on the east end pier
LAMPS = []


def lantern(name, loc, energy, chain_top=None):
    lm = MB()
    x, y, z = loc
    lm.box(x - 0.09, y - 0.09, z - 0.14, x + 0.09, y + 0.09, z - 0.12, '#2a2622')
    lm.box(x - 0.07, y - 0.07, z + 0.12, x + 0.07, y + 0.07, z + 0.15, '#2a2622')
    for sx in (-1, 1):
        for sy in (-1, 1):
            lm.box(x + sx * 0.08 - 0.008, y + sy * 0.08 - 0.008, z - 0.12, x + sx * 0.08 + 0.008, y + sy * 0.08 + 0.008, z + 0.12, '#2a2622')
    lm.poly([(x - 0.07, y - 0.07, z + 0.15), (x + 0.07, y - 0.07, z + 0.15), (x, y, z + 0.24)], [(0, 1, 2)], '#2a2622')
    if chain_top:
        lm.cyl((x, y, z + 0.24), chain_top, 0.008, 0.008, '#2a2622', n=3)
    lm.build(name + '_frame')
    gl = ico(name + '_glass', (x, y, z), 0.075, '#ffcf8a' if not GREY else '#8a8a84', 1, (1, 1, 1.5))
    if not GREY:
        gl.data.materials[0] = emat(name + '_flame', '#ffb060', 6.0)
        L = bpy.data.lights.new(name, 'POINT')
        L.color, L.energy, L.shadow_soft_size = (1.0, 0.69, 0.38), energy, 0.12
        L.use_contact_shadow = True
        lo = bpy.data.objects.new(name, L)
        sc.collection.objects.link(lo)
        lo.location = (x, y, z)
        LAMPS.append((L, energy, gl))


lantern('L1', (-2.6, 0.45, 2.5), 420.0, chain_top=(-2.6, 0.45, 3.9))
lantern('L2', (4.0, -0.42, 2.4), 140.0, chain_top=(4.0, -0.18, 2.66))
rfl = random.Random(31)
for L, e0, gl in LAMPS:                                       # an oil flame: +-8 %, irregular, stepped on twos
    for f in KF:
        L.energy = e0 * (1 + rfl.uniform(-0.08, 0.08))
        L.keyframe_insert('energy', frame=f)
    _const(L)

# ================================================================ mist: soft sheets on the road and forecourt, west to east
mm = FX['soft_mat']('mist', '#8e9cb0' if not GREY else '#c9cdd0', '#5d6c84' if not GREY else '#a9aeb2', alpha=0.3 if not GREY else 0.22, shadows=False)
MIST = []
rm = random.Random(44)
for k in range(5 if not GREY else 2):
    c_ = (rm.uniform(-30, 10), rm.uniform(-24, -3) if k % 2 else rm.uniform(-15, -9), 0.0)
    obs = FX['bank'](f'mist{k}', c_, rm.uniform(18, 34), mm, seed=70 + k, n=3, height=rm.uniform(0.3, 0.8))
    for ob in obs:
        b0 = ob.location.copy()
        for f in KF:
            ob.location = b0 + Vector((0.15 * f / FPS, 0, 0))
            ob.keyframe_insert('location', frame=f)
        _const(ob)
        ob.visible_shadow = False

# ================================================================ the bench, the sentries (C1 only)
bn = MB()
BNX0, BNX1, BNY = -8.62, -7.22, -0.82
bn.box(BNX0, BNY - 0.17, 0.44, BNX1, BNY + 0.17, 0.49, '#5a4232')
for x in (BNX0 + 0.15, BNX1 - 0.15):
    for s_ in (-1, 1):
        bn.cyl((x + s_ * 0.12, BNY - 0.12, 0.0), (x, BNY - 0.02, 0.44), 0.025, 0.025, '#4a3628', n=4)
        bn.cyl((x + s_ * 0.12, BNY + 0.12, 0.0), (x, BNY + 0.02, 0.44), 0.025, 0.025, '#4a3628', n=4)
bn.build('bench')
C1P0, C1P1 = Vector((-1.0, -47.2, 1.5)), Vector((-1.0, -46.0, 1.5))
SENTRY = {}
C1B0 = Vector((-6.4, -15.5, 1.45))                            # (round 2: C1b, closer on the two sentries, 70 mm)
C1B_AIM = Vector((-6.4, -0.8, 1.1))
if CAMN in ('c1', 'c1b'):
    campt = (C1P0 + C1P1) / 2 if CAMN == 'c1' else C1B0
    SENTRY['stand'] = scard('sentry_stand', 'us_c9', 'pe1', False, (-4.6, -0.9, 0.18), campt, height=1.72, breath=(0.006, 4.4, 0.7))
    # the seated man: ph cells (round 4: cup at the mouth > chest > on the knee), right profile mirrored to face west.
    # Card height 1.36 m (hat top 1.36 m; seat line 0.42 on the bench top). (The spec's equal brim width needs ~1.6 m:
    # a seated head at 1.6 m; see NOTES_ch8.md.)
    # round 2: the seated cells at the standing man's px scale, so the hat brims match (117-118 px in pe1 and ph2/ph3);
    # hat top 1.61 m, the seat line 0.49 m on the bench top
    H_SIT = card_h('us_c9', 'pe1', 1.72) * 678 / 674
    size = H_SIT / card_h('us_c9', 'ph1', 1.7)
    states = [(0.0, 'ph3'), (5.2, 'ph2'), (5.7, 'ph1'), (8.4, 'ph2'), (8.9, 'ph3')] if CAMN == 'c1' else         [(0.0, 'ph1'), (2.2, 'ph2'), (2.7, 'ph3')]          # (C1b picks up the drink at the cut and lowers the cup)
    obs = []
    for i, (t0, cell) in enumerate(states):
        w_ = H_SIT * sset('us_c9')[2][cell]['w'] / sset('us_c9')[2][cell]['h']
        foot = (-8.27 - w_ / 2, BNY - 0.2, 0.0)
        ob = scard(f'sentry_sit_{i}', 'us_c9', cell, True, foot, campt, height=1.7, size=size, breath=(0.005, 4.9, 2.1))
        obs.append((ob, t0))
    for i, (ob, t0) in enumerate(obs):                        # a 2-frame crossfade at each change, on twos
        t1 = obs[i + 1][1] if i + 1 < len(obs) else 1e9
        fa, fb = F_(t0), F_(t1)
        for f in KF:
            a = 1.0
            if i and f < fa:
                a = 0.0
            elif i and f < fa + 2:
                a = 0.5
            if f >= fb + 2:
                a = 0.0
            elif f >= fb:
                a = 0.5 if i + 1 < len(obs) else a
            ob.color = (1, 1, 1, a)
            ob.hide_render = a <= 0.0
            ob.keyframe_insert('color', frame=f)
            ob.keyframe_insert('hide_render', frame=f)
        _const(ob)
    SENTRY['sit'] = obs

# ================================================================ C2: the drip; C3: two hens on the forecourt
if CAMN == 'c2':
    dm = mat('#9aa6b0')
    drop = ico('drop', (0, 0, 0), 0.03, '#9aa6b0', 1, (1, 1, 1.4))
    ring = mesh_from('ring', [(0.5 * math.cos(6.283 * i / 16), 0.5 * math.sin(6.283 * i / 16), 0) for i in range(16)] +
                     [(0.42 * math.cos(6.283 * i / 16), 0.42 * math.sin(6.283 * i / 16), 0) for i in range(16)],
                     [(i, (i + 1) % 16, 16 + (i + 1) % 16, 16 + i) for i in range(16)], '#b8c0c6')
    rmat = emat('ring_mat', '#c8d0d6', 0.6, alpha=0.7)
    ring.data.materials[0] = rmat
    d0, every = ED['BEATS']['c2']['drip0'], ED['BEATS']['c2']['drip_every']
    for f in range(NK):
        k = (f - d0) // every if f >= d0 else -1
        u = (f - d0 - k * every) if k >= 0 else -99
        if 0 <= u < 15:
            drop.location = TAPOUT + Vector((0, 0, -2.08 * (u / 15) ** 2))
            drop.hide_render = False
        else:
            drop.location = TAPOUT
            drop.hide_render = u >= 15 or u < 0
            if u < 0:
                drop.hide_render = True
        drop.keyframe_insert('location', frame=f)
        drop.keyframe_insert('hide_render', frame=f)
        v = u - 15
        if 0 <= v < 12:
            s_ = 0.06 + 0.4 * (v / 12) ** 0.6
            ring.scale = (s_ * 2, s_ * 2, 1)
            ring.location = (TAPOUT.x, TAPOUT.y, 0.021)
            ring.color = (1, 1, 1, 1 - v / 12)
            ring.hide_render = False
        else:
            ring.hide_render = True
        for dp in ('scale', 'location', 'color', 'hide_render'):
            ring.keyframe_insert(dp, frame=f)
    _const(drop)
    _const(ring)
if GREY:
    for k, (x, y) in enumerate(((-6.2, -2.2), (-4.9, -3.1))):
        root = empty(f'hen{k}', (x, y, 0))
        col = ('#8a4a2c', '#d9d0bc')[k]
        ico(f'hen{k}_body', (0, 0, 0.2), 0.12, col, 1, (0.85, 1.3, 0.9), parent=root)
        mesh_from(f'hen{k}_tail', [(0, -0.12, 0.22), (0.03, -0.25, 0.38), (-0.03, -0.25, 0.38)], [(0, 1, 2)], '#2f2a26', parent=root)
        for sx in (-1, 1):
            cyl(f'hen{k}_leg{sx}', (sx * 0.04, 0, 0.12), (sx * 0.04, 0.01, 0.0), 0.012, 0.01, '#c9a24a', n=3, parent=root)
        neck = empty(f'hen{k}_neck', (0, 0.12, 0.26), root)
        ico(f'hen{k}_head', (0, 0.05, 0.06), 0.055, col, 1, (0.9, 1.1, 1.0), parent=neck)
        ico(f'hen{k}_comb', (0, 0.05, 0.12), 0.03, '#b8322a', 1, (0.5, 1.2, 0.8), parent=neck)
        ph = k * 1.7
        for f in KF:
            t = TQ[f]
            peck = max(0.0, math.sin(2 * math.pi * t / 1.3 + ph)) ** 4
            neck.rotation_euler = (-1.0 * peck, 0, 0)
            root.location = (x + 0.3 * math.sin(t * 0.25 + ph), y + 0.25 * math.cos(t * 0.2 + ph), 0.0)
            root.rotation_euler = (0, 0, ph + 0.7 * math.sin(t * 0.4 + ph))
            for ob_, dp in ((neck, 'rotation_euler'), (root, 'location'), (root, 'rotation_euler')):
                ob_.keyframe_insert(dp, frame=f)
        _const(root)
        _const(neck)

# ================================================================ wind: three palm fronds stir
if FST:
    wind(FST, lambda p: min(1.0, max(0.0, (p.z - 10.0) / 3.0)), 0.35, 6.0, 1.6, seed=3)
wind(GRASS, lambda p: min(1.0, p.z / 0.3), 0.03, 1.5, 0.8, seed=4)

# ================================================================ light: the blue hour (LOOK=dawn), or the grey after (c3)
RULES = {WASH: (0.06, 0.8, None, 1.0), WASH2: (0.06, 0.8, None, 1.0), EARTH: (0.08, 0.6, None, 1.0), CAPIZ: (0.0, 1.0, None, 1.0),
         MULL: (0.0, 1.0, None, 1.0)}
for c in TILE + [CORAL, CORAL2]:
    RULES[c] = (0.1, 1.5, None, 1.0)
if not GREY:
    finish_light((0.55, -0.35, -0.75), 0.35, (0.62, 0.7, 0.86), 20.0, '#1f2f4a', '#8f9aa3', (35.0, 400.0, 0.45), '#3e4c62', '#5d7391', 0.55,
                 rules=RULES, cascade=90.0)
else:
    # (round 2: C3 is the dawn after C1's blue hour: a low warm sun from the east, frame right, cool shadow)
    finish_light((-0.95, 0.12, -0.12), 2.2, (1.0, 0.78, 0.55), 3.0, '#4e6488', '#e6c4a0', (35.0, 450.0, 0.4), '#c9b6a8', '#6c7ea0', 0.75,
                 rules=RULES, cascade=90.0)
ramp = [n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB'][0]
ramp.color_ramp.elements[1].position = 0.45

# ================================================================ cameras
AIM = Vector((-1.0, 0.0, 5.2))
if CAMN in ('c1', 'c3'):
    if CAMN == 'c1':
        P0, P1, NN = C1P0, C1P1, N
    else:
        P0, P1, NN = C1P1, C1P1 + (AIM - C1P1).normalized() * 0.3, N

    def path(f):
        u = f / (NN - 1)
        u = 0.8 * smoother(u) + 0.2 * u
        p = P0.lerp(P1, u)
        return p, AIM + (p - P0) * 0.0
    cam, rig, aim = cam_rig(path, lambda f: 50.0, 2.8, lambda f, p: (Vector((-1.0, 0.45, 2.0)) - p).length)
elif CAMN == 'c1b':
    P1b = C1B0 + (C1B_AIM - C1B0).normalized() * 0.35

    def path(f):
        u = f / (N - 1)
        u = 0.8 * smoother(u) + 0.2 * u
        return C1B0.lerp(P1b, u), C1B_AIM
    cam, rig, aim = cam_rig(path, lambda f: 70.0, 2.8, lambda f, p: (Vector((-8.6, -0.9, 1.0)) - p).length)
else:
    P0 = Vector((0.0, -28.0, 1.5))
    TA = Vector((TX, TY, 2.3))
    P1 = P0 + (TA - P0).normalized() * 0.25

    def path(f):
        u = f / (N - 1)
        u = 0.8 * smoother(u) + 0.2 * u
        return P0.lerp(P1, u), TA
    cam, rig, aim = cam_rig(path, lambda f: 85.0, 2.0, lambda f, p: (TAP - p).length)
if CAMN == 'c2':                                              # (round 2: a weak cool fill on the church front so its courses read)
    cf = bpy.data.lights.new('church_fill', 'AREA')
    cf.shape, cf.size, cf.size_y = 'RECTANGLE', 8.0, 6.0
    cf.color, cf.energy = (0.62, 0.72, 0.9), 900.0
    co = bpy.data.objects.new('church_fill', cf)
    sc.collection.objects.link(co)
    co.location = (14.0, -14.0, 7.0)
    co.rotation_euler = Vector((5.0, 11.0, -1.0)).to_track_quat('-Z', 'Y').to_euler()
render('')
