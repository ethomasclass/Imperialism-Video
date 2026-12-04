# Ep 3 ch 3, Manila (M1-M5): the set, the people and the cameras. exec'd by ch3.py with its globals (round 2, Dec 1:
# the polish pass after "the Manila shots are thin"). Not run on its own.
#
# Layout (metres, +x east, +y north, ground 0). STAGE SCALE, flagged for Ellis: Intramuros is built as a compact
# stage city (about 400 x 300 m across its bastions, a third of the real plan) with full-height walls (13 m, real ~8)
# and tall churches, so that it reads as a walled city and not as a band on the horizon; the Filipino line is 250 m
# from the walls on the south and east (the real lines were kilometres out), M1's knoll 1.35 km east of the centre.
#   C            the city's centre (-1350, -100)
#   shore_x(y)   the bay shore: due north-south past the city, running off south-south-east below it with a bight
#   Pasig        from the east past the walls' north side to the bay
#   road         the causeway from the east to the gate beside the east bastion (M5 walks it; M1 sees it)
#   NEAR         the Filipino breastwork from M1's knoll, beside the road (M5), on to the ring round the city
#   fort         Fort San Antonio Abad on the shore 2.3 km south of the city (M3)
C = Vector((-1350.0, -100.0, 0.0))
WH = 13.0
WZ = -0.3
FY = C.y - 2300.0
ROADZ = 0.5
KH = 6.0                                                        # M1's knoll
EXTRA_RULES = {}
r2 = random.Random(31898)


def shore_x(y):
    s = (C.y - 350.0 - y) / 1950.0
    if s <= 0:
        return C.x - 250.0
    return C.x - 250.0 + 500.0 * s + (400.0 * math.sin(math.pi * s) if s < 1 else 0.0)


FX = shore_x(FY) + 44.0
RIV = [(900, 300), (300, 255), (-300, 210), (-700, 190), (C.x + 420, 150), (C.x + 200, 125), (C.x, 115), (C.x - 180, 120), (C.x - 330, 125)]


def seg_d(p, a, b):
    a, b, p = Vector(a), Vector(b), Vector(p)
    t = max(0.0, min(1.0, (p - a).dot(b - a) / (b - a).length_squared))
    return (a + (b - a) * t - p).length


def line_d(p, pts):
    return min(seg_d(p, a, b) for a, b in zip(pts, pts[1:]))


def near_river(x, y, m=60):
    return line_d((x, y), RIV) < m


def hm(x, y):                                                   # M1's knoll: a low rise the breastwork crowns
    d = max(0.0, abs(x - 1.0) - 8.0) + max(0.0, abs(y) - 26.0)
    return KH * smoother(max(0.0, 1 - d / 15.0))


LEV_LINE = [(-1.0, 40.0), (-2.2, 22.0), (-1.6, 9.0), (-1.6, -3.0), (-4.0, -12.0), (-7.0, -26.0)]
RIDGE_H = 1.0


def ridge(x, y):                                                # the breastwork's own earth, sculpted into the knoll
    p, best = Vector((x, y)), 1e9
    for (x0, y0), (x1, y1) in zip(LEV_LINE, LEV_LINE[1:]):
        a_, b_ = Vector((x0, y0)), Vector((x1, y1))
        t = max(0.0, min(1.0, (p - a_).dot(b_ - a_) / (b_ - a_).length_squared))
        q = a_ + (b_ - a_) * t
        if (q - p).length < abs(best):
            best = (q - p).length * (1.0 if (p - q).dot(Vector((1.0, 0.25))) > 0 else -1.0)     # + = the camera's side
    d = best
    if -0.35 <= d <= 0.35:
        return RIDGE_H
    if 0.35 < d < 1.6:
        return RIDGE_H * (1 - (d - 0.35) / 1.25) ** 1.2
    if -2.6 < d < -0.35:
        return RIDGE_H * (1 - (-d - 0.35) / 2.25) ** 1.4
    return 0.0


# ---- the city's trace: five corners, an arrowhead bastion at each
WALLV = [C.to_2d() + Vector(v) for v in ((-202, 119), (151, 130), (223, -43), (76, -169), (-187, -137))]
CEN2 = C.to_2d()
BO, BSW = 34.0, 24.0
TRACE, BAST = [], []
for v in WALLV:
    out = (v - CEN2).normalized()
    side = Vector((-out.y, out.x))
    l_, tip, r_ = v + side * BSW + out * 4, v + out * BO, v - side * BSW + out * 4
    TRACE += [l_, tip, r_]
    BAST.append(dict(v=v, out=out, side=side, l=l_, tip=tip, r=r_))
GATE_T = 0.6                                                    # the gate on the east curtain, beside the east bastion
GATE = BAST[1]['r'].lerp(BAST[2]['l'], GATE_T)
GATE_N = (BAST[2]['l'] - BAST[1]['r']).normalized()
GATE_OUT = Vector((GATE_N.y, -GATE_N.x))
if GATE_OUT.dot(GATE - CEN2) < 0:
    GATE_OUT = -GATE_OUT
ROAD = [(500.0, 34.0), (-100.0, 30.0), (-300.0, 20.0), (-600.0, -10.0), (-850.0, -52.0), tuple(GATE + GATE_OUT * 52)]


def road_y(x):
    for (x0, y0), (x1, y1) in zip(ROAD, ROAD[1:]):
        if x1 <= x <= x0:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return ROAD[-1][1] if x < ROAD[-1][0] else ROAD[0][1]


def in_city(p, margin=0.0):
    p = Vector(p)
    for i in range(5):
        a, b = WALLV[i], WALLV[(i + 1) % 5]
        if (b - a).cross(p - a) * (b - a).cross(CEN2 - a) < 0 or abs((b - a).normalized().cross(p - a)) < margin:
            return False
    return True


# the Filipino line: M1's stretch from the knoll, beside the road at M5, on to the ring; the ring round the land side
NEAR = [(-7.0, -26.0), (-30.0, -22.0), (-60.0, -12.0), (-100.0, -8.0), (-150.0, 4.0), (-200.0, 13.0), (-262.0, 13.2), (-330.0, 9.0),
        (-450.0, -40.0), (-600.0, -75.0), (-760.0, -120.0), (C.x + 505.0, C.y - 40.0)]
RING_S = []
for k in range(15):                                             # the south stretch (M2 looks down on it): a zigzag trace
    RING_S.append((C.x - 244.0 + k * 30.0, C.y - 264.0 + (7.0 if k % 2 else -5.0) - 0.3 * k * k))
RING = RING_S + [(C.x + 300.0, C.y - 300.0), (C.x + 420.0, C.y - 200.0), (C.x + 492.0, C.y - 110.0), (C.x + 505.0, C.y - 40.0),
                 (C.x + 506.0, C.y + 40.0), (C.x + 480.0, C.y + 150.0)]

# =============================================================================================== builders
STONES = [STONE, STONE, STONE_DK, STONE_LT, '#9a917c', '#ada48e', '#8f8672', '#b3a78c']
STONES_F = [STONE, STONE, '#9a917c', '#ada48e', '#a89f8a', '#9f9682', STONE_LT, '#948b77']
MOSSES = [MOSS, '#6e7a4a', '#8a9460', '#66703f']
FLOOR = '#b3a88e'


def hip_r(mb, c, hx, hy, z0, h, yaw, col, over=0.5):
    """a hipped roof over a rectangle turned by yaw (degrees)"""
    R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    hx, hy = hx + over, hy + over
    rl = abs(hx - hy)
    T = lambda a, b, z: tuple(Vector((c[0], c[1], 0)) + R_ @ Vector((a, b, z)))
    if hx >= hy:
        vs = [T(-hx, -hy, z0), T(hx, -hy, z0), T(hx, hy, z0), T(-hx, hy, z0), T(-rl, 0, z0 + h), T(rl, 0, z0 + h)]
        fs = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)]
    else:
        vs = [T(-hx, -hy, z0), T(hx, -hy, z0), T(hx, hy, z0), T(-hx, hy, z0), T(0, -rl, z0 + h), T(0, rl, z0 + h)]
        fs = [(1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5)]
    mb.poly(vs, fs, col)


def house(mb, x, y, w, d, h, yaw, wall, roof, rh=3.0):
    mb.obox((x, y, h / 2), (w / 2, d / 2, h / 2), yaw, wall)
    hip_r(mb, (x, y), w / 2, d / 2, h, rh, yaw, roof)


def dome(mb, x, y, z, r, col, n=12, lantern=True, hk=1.0):
    for i in range(6):
        a0, a1 = i / 6 * math.pi / 2, (i + 1) / 6 * math.pi / 2
        mb.cyl((x, y, z + hk * r * math.sin(a0)), (x, y, z + hk * r * math.sin(a1)), r * math.cos(a0), r * math.cos(a1) + 0.02, col, n=n, caps=False)
    if lantern:
        mb.cyl((x, y, z + hk * r), (x, y, z + hk * r + r * 0.45), r * 0.2, r * 0.17, PLASTER[2], n=8)
        mb.cyl((x, y, z + hk * r + r * 0.45), (x, y, z + hk * r + r * 0.75), r * 0.22, 0.03, col, n=8)
        cross(mb, x, y, z + hk * r + r * 0.75, r * 0.3)


def cross(mb, x, y, z, s):
    mb.box(x - s * 0.07, y - s * 0.07, z, x + s * 0.07, y + s * 0.07, z + s, IRON)
    mb.box(x - s * 0.07, y - s * 0.32, z + s * 0.6, x + s * 0.07, y + s * 0.32, z + s * 0.74, IRON)


def tower(mb, x, y, w, h, col, cap='pyr', capc=TILE_DK, tiers=1):
    """a church tower: a square shaft with cornices, dark belfry openings on every face, a cap"""
    for t in range(tiers):
        z0, z1 = h * t / tiers, h * (t + 1) / tiers
        ww = w * (1 - 0.12 * t)
        mb.box(x - ww / 2, y - ww / 2, z0, x + ww / 2, y + ww / 2, z1, col)
        mb.box(x - ww / 2 - 0.35, y - ww / 2 - 0.35, z1 - 0.5, x + ww / 2 + 0.35, y + ww / 2 + 0.35, z1, '#efe6d2')
    ww = w * (1 - 0.12 * (tiers - 1))
    b0, b1 = h * 0.74, h * 0.92
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if sx:
            mb.box(x + sx * (ww / 2 + 0.03), y - ww * 0.2, b0, x + sx * (ww / 2 + 0.06), y + ww * 0.2, b1, ARCH)
        else:
            mb.box(x - ww * 0.2, y + sy * (ww / 2 + 0.03), b0, x + ww * 0.2, y + sy * (ww / 2 + 0.06), b1, ARCH)
    if cap == 'pyr':
        mb.cyl((x, y, h), (x, y, h + ww * 1.0), ww * 0.62, 0.05, capc, n=8)
        cross(mb, x, y, h + ww * 1.0, ww * 0.35)
    elif cap == 'spire':
        mb.cyl((x, y, h), (x, y, h + ww * 2.6), ww * 0.55, 0.05, capc, n=8)
        cross(mb, x, y, h + ww * 2.6, ww * 0.35)
    else:
        dome(mb, x, y, h, ww * 0.52, capc, n=8)


def church(mb, x, y, L_, W_, H_, col, roof, front='E', towers='twin', th=36.0, tw=8.0, cap='pyr', capc=TILE_DK):
    """a church with its nave along x: a gabled front (to the east or the west), one or two towers beside it"""
    mb.box(x - L_ / 2, y - W_ / 2, 0, x + L_ / 2, y + W_ / 2, H_, col)
    mb.poly([(x - L_ / 2 - 0.6, y - W_ / 2 - 0.6, H_), (x + L_ / 2 + 0.6, y - W_ / 2 - 0.6, H_), (x + L_ / 2 + 0.6, y + W_ / 2 + 0.6, H_),
             (x - L_ / 2 - 0.6, y + W_ / 2 + 0.6, H_), (x - L_ / 2 - 0.6, y, H_ + W_ * 0.36), (x + L_ / 2 + 0.6, y, H_ + W_ * 0.36)],
            [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], roof)
    s = 1 if front == 'E' else -1
    fx = x + s * L_ / 2
    mb.box(fx, y - W_ / 2 - 0.5, 0, fx + s * 1.6, y + W_ / 2 + 0.5, H_ + 1.5, '#e9dfc8')      # the front: a taller screen
    pz = H_ + 1.5                                               # (round 2) the pediment: plaster, a cornice under it, an oculus
    mb.poly([(fx + s * 0.8, y - W_ / 2 - 0.5, pz), (fx + s * 0.8, y + W_ / 2 + 0.5, pz), (fx + s * 0.8, y, pz + W_ * 0.4)], [(0, 1, 2)], col)
    mb.box(fx - s * 0.1, y - W_ / 2 - 0.9, pz - 0.6, fx + s * 2.0, y + W_ / 2 + 0.9, pz, '#d9cdb2')
    for sy in (-1, 1):                                          # the raking cornices
        mb.cyl((fx + s * 1.0, y + sy * (W_ / 2 + 0.6), pz + 0.1), (fx + s * 1.0, y, pz + W_ * 0.4 + 0.4), 0.35, 0.35, '#d9cdb2', n=4)
    mb.box(fx + s * 0.8, y - W_ * 0.08, pz + W_ * 0.1, fx + s * 0.95, y + W_ * 0.08, pz + W_ * 0.26, ARCH)
    for sy in (-1, 1):                                          # pilasters up the front
        mb.box(fx + s * 1.6, y + sy * W_ * 0.3 - 0.6, 0, fx + s * 1.95, y + sy * W_ * 0.3 + 0.6, H_ + 1.3, '#d9cdb2')
    mb.box(fx + s * 1.6, y - W_ * 0.14, 0, fx + s * 1.7, y + W_ * 0.14, H_ * 0.45, ARCH)       # the door
    mb.box(fx + s * 1.6, y - W_ * 0.1, H_ * 0.6, fx + s * 1.7, y + W_ * 0.1, H_ * 0.82, ARCH)  # the choir window
    for k in range(int(L_ / 7)):                                                               # side windows
        wx = x - L_ / 2 + 4 + k * 7
        for sy in (-1, 1):
            mb.box(wx, y + sy * (W_ / 2 + 0.03), H_ * 0.45, wx + 1.6, y + sy * (W_ / 2 + 0.06), H_ * 0.8, ARCH)
    ty = [1, -1] if towers == 'twin' else ([1] if towers == 'one' else [])
    for sy in ty:
        tower(mb, fx - s * tw * 0.1, y + sy * (W_ / 2 + tw * 0.42), tw, th, col, cap=cap, capc=capc, tiers=3)


def rampart(mb, pts, cen, h, batter=0.17, row=1.3, blk=(3.0, 6.5), seed=0, parapet=1.3, pth=1.1, emb=11.0, emb_w=1.8,
            moss=0.45, walk=7.0, stains=0.3, fine=(), frow=0.8, fblk=(1.2, 3.2), z0=0.0, closed=True):
    """a masonry rampart round a trace (2D points): a battered face of stone courses in mixed tones, moss at the foot,
    weather streaks under a cordon moulding, a parapet with embrasures and a wall-walk. `fine` = edge numbers built
    with small stones (the edges a camera comes near). Returns [(a, b, outward normal)] for every edge."""
    r_ = random.Random(seed)
    P_ = [Vector(p).to_2d() if len(p) > 2 else Vector(p) for p in pts]
    n = len(P_)
    E = [(i, (i + 1) % n) for i in range(n if closed else n - 1)]
    EN = []
    for i, j in E:
        d = (P_[j] - P_[i]).normalized()
        o = Vector((d.y, -d.x))
        flip = o.dot((P_[i] + P_[j]) / 2 - Vector(cen)) < 0
        EN.append((-o if flip else o, flip))
    VM = []
    for i in range(n):
        adj = [EN[e][0] for e, (a, b) in enumerate(E) if i in (a, b)]
        m = sum(adj, Vector((0, 0)))
        m = m.normalized() if m.length > 1e-6 else adj[0]
        VM.append(m / max(0.45, m.dot(adj[0])))
    out_edges = []
    for e, (i, j) in enumerate(E):
        o, flip = EN[e]
        L_ = (P_[j] - P_[i]).length
        isf = e in fine
        rw, bk = (frow, fblk) if isf else (row, blk)

        def pt(t, z, k=None):
            k = batter * (h - z) if k is None else k
            q = (P_[i] + VM[i] * k).lerp(P_[j] + VM[j] * k, t)
            return (q.x, q.y, z0 + z)
        W = (0, 1, 2, 3) if not flip else (3, 2, 1, 0)
        nrow = max(2, int(round(h / rw)))
        for r in range(nrow):
            za, zb = h * r / nrow, h * (r + 1) / nrow
            zf = (za + zb) / 2 / h
            t = -r_.random() * bk[0] / L_
            while t < 1.0:
                t1 = t + r_.uniform(*bk) / L_
                ta, tb = max(0.0, t), min(1.0, t1)
                u = r_.random()
                if u < moss * max(0.0, 1 - zf * 3.0) ** 1.4 + 0.012:
                    col = r_.choice(MOSSES)
                elif r == 0 or (zf > 0.85 and u < 0.4):
                    col = r_.choice((STONE_DK, '#8f8672', '#857c6b'))
                else:
                    col = r_.choice(STONES_F if isf else STONES)
                mb.poly([pt(ta, za), pt(tb, za), pt(tb, zb), pt(ta, zb)], [W], col)
                t = t1
        for k_ in range(int(stains * L_ / 4)):                  # weather streaks running down from the cordon
            t = r_.uniform(0.02, 0.98)
            w = r_.uniform(0.5, 1.5) / L_
            dz = r_.uniform(1.5, h * 0.55)
            f_ = lambda tt, z: pt(tt, z, batter * (h - z) + 0.04)
            mb.poly([f_(t, h - dz), f_(t + w, h - dz * r_.uniform(0.6, 1.0)), f_(t + w, h - 0.1), f_(t, h - 0.1)], [W],
                    r_.choice(('#7a7262', '#847b69', '#6e7a4a')))
        # the foot: a grass bank
        mb.poly([pt(0, 0.05, batter * h), pt(1, 0.05, batter * h), pt(1, 0.05, batter * h + 3.5), pt(0, 0.05, batter * h + 3.5)],
                [(3, 2, 1, 0) if not flip else (0, 1, 2, 3)], GRASS2)
        # the cordon: a rounded moulding under the parapet
        c0, c1 = h - 0.2, h + 0.2
        mb.poly([pt(0, c0, 0.04), pt(1, c0, 0.04), pt(1, c0, 0.3), pt(0, c0, 0.3), pt(0, c1, 0.3), pt(1, c1, 0.3), pt(1, c1, 0.0), pt(0, c1, 0.0)],
                [(0, 1, 2, 3)[::1 if flip else -1], (3, 2, 5, 4)[::-1 if flip else 1], (4, 5, 6, 7)[::-1 if flip else 1]], STONE_LT)
        # the parapet: merlons between embrasures; a low sill under each embrasure
        segs = []
        if emb:
            ne = max(1, int(L_ / emb))
            pitch = L_ / ne
            s0 = 0.0
            for q in range(ne):
                mid = (q + 0.5) * pitch
                segs.append((s0, mid - emb_w / 2, parapet))
                segs.append((mid - emb_w / 2, mid + emb_w / 2, parapet * 0.38))
                s0 = mid + emb_w / 2
            segs.append((s0, L_, parapet))
        else:
            segs.append((0.0, L_, parapet))
        if isf:                                                 # near the lens: every merlon laid in three courses of cut stone
            sub = []
            for s0, s1, ph in segs:
                if ph < parapet * 0.5:
                    sub.append((s0, s1, 0.0, ph))
                    continue
                # (round 2: five courses of smaller dressed stones, each set proud or back of its neighbours by a few cm
                #  over a dark mortar core, so the joints read as lines and the faces catch the sun; a coping course on top)
                ncr = 5
                for c_ in range(ncr):
                    q0 = s0 - r_.random() * 0.4
                    while q0 < s1:
                        q1 = q0 + r_.uniform(0.45, 0.95)
                        sub.append((max(s0, q0), min(s1, q1), ph * c_ / ncr * 0.9, ph * (c_ + 1) / ncr * 0.9))
                        q0 = q1
                q0 = s0 - 0.08                                           # the coping: slabs with a little overhang
                while q0 < s1 + 0.08:
                    q1 = min(s1 + 0.08, q0 + r_.uniform(0.6, 1.1))
                    sub.append((q0, q1, ph * 0.9, ph))
                    q0 = q1
                core = [(s0_, s1_, ph_) for s0_, s1_, ph_ in segs if ph_ > parapet * 0.5]
                for s0_, s1_, ph_ in core:                               # the mortar core behind the stones
                    ta, tb = s0_ / L_, s1_ / L_
                    vs = [pt(ta, c1, -0.04), pt(tb, c1, -0.04), pt(tb, c1, -pth + 0.04), pt(ta, c1, -pth + 0.04),
                          pt(ta, h + ph_ * 0.9, -0.04), pt(tb, h + ph_ * 0.9, -0.04), pt(tb, h + ph_ * 0.9, -pth + 0.04), pt(ta, h + ph_ * 0.9, -pth + 0.04)]
                    fs = [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]
                    mb.poly(vs, [f[::-1] for f in fs] if not flip else fs, '#6f6757')
            for s0, s1, pa, pb in sub:
                cop = pb == parapet
                g = 0.035                                                # the joint
                ta, tb = (s0 + g) / L_, (s1 - g) / L_
                za, zb = (c1 if pa == 0 else h + pa) + g, h + pb - (0.0 if cop else g)
                po, pi = (0.06, -pth - 0.06) if cop else (r_.uniform(-0.03, 0.03), -pth + r_.uniform(-0.035, 0.03))
                vs = [pt(ta, za, po), pt(tb, za, po), pt(tb, za, pi), pt(ta, za, pi), pt(ta, zb, po), pt(tb, zb, po), pt(tb, zb, pi), pt(ta, zb, pi)]
                fs = [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7)]
                if cop:
                    col = r_.choice((STONE_LT, '#b3a78c', '#c1b69e', '#aea38b', '#a59a82', '#9c927c', MOSSES[2]))
                elif pa < parapet * 0.25 and r_.random() < 0.22:
                    col = r_.choice(MOSSES)
                elif r_.random() < 0.1:
                    col = r_.choice(('#7d7564', '#8b8270', '#6f6a5c'))      # weathered, damp
                else:
                    col = r_.choice(STONES_F + [STONE_LT, '#b3a78c'])
                mb.poly(vs, [f[::-1] for f in fs] if not flip else fs, col)
            segs = []
        for s0, s1, ph in segs:
            ta, tb = s0 / L_, s1 / L_
            vs = [pt(ta, c1, 0.0), pt(tb, c1, 0.0), pt(tb, c1, -pth), pt(ta, c1, -pth),
                  pt(ta, h + ph, 0.0), pt(tb, h + ph, 0.0), pt(tb, h + ph, -pth), pt(ta, h + ph, -pth)]
            col = r_.choice((STONE, STONE, '#9a917c', '#ada48e')) if ph > parapet * 0.5 else STONE_DK
            fs = [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]
            mb.poly(vs, [f[::-1] for f in fs] if not flip else fs, col)
            mb.poly(vs, [(4, 5, 6, 7)[::-1] if not flip else (4, 5, 6, 7)],
                    r_.choice((STONE_LT, STONE_LT, '#b3a78c', MOSSES[2])) if ph > parapet * 0.5 else '#8f8672')
        # the wall-walk
        mb.poly([pt(0, h, -pth), pt(1, h, -pth), pt(1, h, -walk), pt(0, h, -walk)], [(0, 1, 2, 3)[::-1] if not flip else (0, 1, 2, 3)], FLOOR)
        mb.poly([pt(0, h, -walk), pt(1, h, -walk), pt(1, 0, -walk), pt(0, 0, -walk)], [(0, 1, 2, 3)[::-1] if not flip else (0, 1, 2, 3)], STONE_DK)
        out_edges.append((Vector((*P_[i], z0)), Vector((*P_[j], z0)), Vector((o.x, o.y, 0))))
    return out_edges


def garita(mb, p, h, s=1.0, col=None):
    """a sentry box corbelled out from a corner: a round turret with a slit, a cornice and a little dome"""
    col = col or STONE_LT
    x, y = p[0], p[1]
    mb.cyl((x, y, h - 3.0 * s), (x, y, h - 0.4 * s), 0.25 * s, 1.35 * s, STONE, n=10)
    mb.cyl((x, y, h - 0.4 * s), (x, y, h + 2.5 * s), 1.35 * s, 1.35 * s, col, n=10)
    mb.cyl((x, y, h + 2.5 * s), (x, y, h + 2.75 * s), 1.6 * s, 1.6 * s, STONE, n=10)
    for a in range(0, 360, 90):
        ca, sa = math.cos(math.radians(a + 20)), math.sin(math.radians(a + 20))
        mb.obox((x + ca * 1.33 * s, y + sa * 1.33 * s, h + 1.4 * s), (0.06 * s, 0.16 * s, 0.5 * s), a + 20, '#2e2924')
    dome(mb, x, y, h + 2.75 * s, 1.45 * s, STONE_DK, n=10, lantern=False, hk=0.8)
    mb.cyl((x, y, h + 2.75 * s + 1.1 * s), (x, y, h + 2.75 * s + 1.7 * s), 0.16 * s, 0.05 * s, STONE_LT, n=6)


def cannon(mb, p, yaw, s=1.0, carriage=True):
    """an old muzzle-loader on a wooden garrison carriage, the muzzle toward yaw"""
    R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    T = lambda a, b, c: Vector(p) + R_ @ Vector((a * s, b * s, c * s))
    if carriage:
        mb.obox(T(-0.2, 0, 0.42), (1.0 * s, 0.42 * s, 0.14 * s), yaw, '#5a4330')
        for sy in (-1, 1):
            mb.obox(T(-0.2, sy * 0.36, 0.62), (0.95 * s, 0.07 * s, 0.24 * s), yaw, '#6a5038')
            for ax in (-0.75, 0.45):
                mb.cyl(T(ax, sy * 0.44, 0.24), T(ax, sy * 0.56, 0.24), 0.24 * s, 0.24 * s, '#4a3828', n=10)
    mb.cyl(T(-1.0, 0, 0.92), T(1.5, 0, 1.0), 0.23 * s, 0.15 * s, IRON, n=10)
    mb.cyl(T(-1.22, 0, 0.91), T(-1.0, 0, 0.92), 0.1 * s, 0.22 * s, IRON, n=8)
    mb.cyl(T(1.42, 0, 1.0), T(1.56, 0, 1.0), 0.19 * s, 0.19 * s, IRON, n=10)
    return T(1.6, 0, 1.0)


def gabion(mb, x, y, z, r=0.36, h=0.62, seed=0):
    """a woven bamboo basket of earth: banded wickerwork, stakes standing proud of the rim"""
    r_ = random.Random(seed)
    nb = 5
    for b in range(nb):
        mb.cyl((x, y, z + h * b / nb), (x, y, z + h * (b + 1) / nb), r * (1.0 + 0.03 * (b % 2)), r * (1.0 + 0.03 * ((b + 1) % 2)),
               (BAMBOO, '#a88d5e', '#b89a62')[b % 3], n=9, caps=False)
    mb.cyl((x, y, z + h - 0.06), (x, y, z + h - 0.02), r * 0.96, r * 0.96, EARTH_DK, n=9)
    for k in range(9):
        a = 6.283 * k / 9
        mb.cyl((x + r * math.cos(a), y + r * math.sin(a), z), (x + r * math.cos(a), y + r * math.sin(a), z + h + r_.uniform(0.04, 0.14)), 0.018, 0.014, STILT, n=3)


def rifle(mb, foot, top, s=1.0):
    foot, top = Vector(foot), Vector(top)
    d = (top - foot).normalized()
    Ln = (top - foot).length
    mb.cyl(foot, foot + d * Ln * 0.3, 0.035 * s, 0.03 * s, '#5a3a26', n=5)
    mb.cyl(foot + d * Ln * 0.3, foot + d * Ln * 0.72, 0.028 * s, 0.02 * s, '#6a442c', n=5)
    mb.cyl(foot + d * Ln * 0.42, top, 0.012 * s, 0.01 * s, IRON, n=4)


def cflag(name, hoist_top, width, height, colfun, yaw, amp=0.07, speed=0.08, nx=24, ny=12, droop=0.1):
    """a cloth flag built in its own frame (hoist at the origin, flying along local +x), so the Wave modifier's ripple
    runs down the fly whatever way it points. colfun(u, v) -> colour (u along the fly, v down from the top)"""
    mb = MB()
    vs = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx
            vs.append((u * width, 0.0, -j / ny * height - droop * height * u * u))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            mb.poly([vs[a], vs[a + 1], vs[a + nx + 2], vs[a + nx + 1]], [(0, 1, 2, 3)], colfun((i + 0.5) / nx, (j + 0.5) / ny))
    ob = mb.build(name)
    ob.location = Vector(hoist_top)
    ob.rotation_euler[2] = math.radians(yaw)
    for m in ob.data.materials:
        m.use_backface_culling = False
        EXTRA_RULES[m.name] = (0.0, 1.0, None, 1.0)
    vg = ob.vertex_groups.new(name='fly')
    for k, v in enumerate(ob.data.vertices):
        vg.add([k], ((k % (nx + 1)) / nx) ** 0.7, 'REPLACE')
    wv = ob.modifiers.new('ripple', 'WAVE')
    wv.use_x, wv.use_y, wv.use_normal = True, False, True
    wv.height, wv.width, wv.speed, wv.narrowness = amp * width, width * 0.5, speed, 1.0
    wv.vertex_group = 'fly'
    wv.start_position_object = None
    ph = r2.uniform(0, 40)
    for f in KF:
        wv.time_offset = TQ[f] * 24 + ph
        wv.keyframe_insert('time_offset', frame=f)
    _const(ob)
    ob.visible_shadow = False
    return ob


def spain_c(u, v):
    if 0.2 < u < 0.36 and 0.3 < v < 0.7:
        return '#c9a64a' if v < 0.4 else '#9c2f28'
    return '#b0302a' if (v < 0.25 or v > 0.75) else '#e2b64a'


def ph_c(u, v):
    if u < 0.433 * (1 - abs(2 * v - 1)):
        return '#e0a83a' if (u - 0.15) ** 2 * 4 + (v - 0.5) ** 2 < 0.022 else '#ece8dc'
    return '#33488c' if v < 0.5 else '#b0302a'


def us_c(u, v):
    if u < 0.4 and v < 0.54:
        return '#33406a'
    return '#b23a32' if int(v * 13) % 2 == 0 else '#ece6d8'


WHITE_C = lambda u, v: '#ece8dc'


def pole_flag(mb, name, x, y, z, hpole, fw, fh, colfun, yaw, bamboo=True, amp=0.08, speed=0.1, r=0.05, nx=24, ny=12):
    if bamboo:
        for k in range(5):
            mb.cyl((x, y, z + hpole * k / 5), (x, y, z + hpole * (k + 1) / 5), r, r * 0.92, (BAMBOO, '#b0935c')[k % 2], n=5, caps=False)
    else:
        mb.cyl((x, y, z), (x, y, z + hpole), r, r * 0.7, '#e8e2d2', n=6)
        mb.cyl((x, y, z + hpole), (x, y, z + hpole + r * 3), r * 1.6, r * 1.6, '#c9a64a', n=6)
    return cflag(name, (x, y, z + hpole - 0.05), fw, fh, colfun, yaw, amp=amp, speed=speed, nx=nx, ny=ny)


# ---- static cards (no kit person behind them): the distant lines and the crowds that only stand
_SS, _CMAT, SCARDS = {}, {}, []


def sset(name):
    if name not in _SS:
        d = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', name)
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        cells = {c['name']: c for c in json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))}
        _SS[name] = (d, st, cells)
    return _SS[name]


def card_mat(name, cell):
    key = (name, cell)
    if key not in _CMAT:
        d, st, cells = sset(name)
        img = bpy.data.images.load(os.path.join(d, cell + '.png'), check_existing=True)
        m = bpy.data.materials.new(f'sc_{name}_{cell}')
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        t = nt.nodes.new('ShaderNodeTexImage')
        t.name = 'sprite'
        t.image = img
        t.interpolation = 'Cubic'
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.9
        for k in ('Specular IOR Level', 'Specular'):
            if k in b.inputs:
                b.inputs[k].default_value = 0.0
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(t.outputs['Color'], em.inputs['Color'])
        em.inputs['Strength'].default_value = 0.45
        add = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(b.outputs['BSDF'], add.inputs[0])
        nt.links.new(em.outputs['Emission'], add.inputs[1])
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mix = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(t.outputs['Alpha'], mix.inputs['Fac'])
        nt.links.new(tr.outputs['BSDF'], mix.inputs[1])
        nt.links.new(add.outputs['Shader'], mix.inputs[2])
        nt.links.new(mix.outputs['Shader'], nt.nodes['Material Output'].inputs['Surface'])
        m.blend_method = 'HASHED'
        m.shadow_method = 'HASHED'
        m.use_backface_culling = False
        _CMAT[key] = (m, img.size[0] / img.size[1])
    return _CMAT[key]


def scard(nm, name, cell, flip, foot, campt, height=1.7, size=1.0, life_=True):
    """one static card standing at foot, turned to campt; it breathes and sways a little, each on its own clock"""
    d, st, cells = sset(name)
    m, asp = card_mat(name, cell)
    h = height * 0.93 * cells[cell]['h'] / st.get('stand_h', cells[st['stand']]['h']) * size
    w = h * asp
    me = bpy.data.meshes.new(nm)
    me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        ul.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    me.materials.append(m)
    ob = bpy.data.objects.new(nm, me)
    sc.collection.objects.link(ob)
    ob.location = Vector(foot)
    to_c = Vector(campt) - Vector(foot)
    ob.rotation_euler = (0, 0, math.atan2(to_c.y, to_c.x) + math.pi / 2)
    sx = -1 if flip else 1
    ob.scale = (sx, 1, 1)
    if life_:
        r_ = random.Random(zlib.crc32(nm.encode()))
        amp, per, ph = r_.uniform(0.004, 0.01), r_.uniform(3.2, 5.2), r_.uniform(0, 6.28)
        rdeg, rper, rph = r_.uniform(0.3, 1.1), r_.uniform(4.5, 8.0), r_.uniform(0, 6.28)
        for f in KF:
            ob.scale = (sx, 1, 1 + amp * math.sin(2 * math.pi * TQ[f] / per + ph))
            ob.rotation_euler[1] = math.radians(rdeg * math.sin(2 * math.pi * TQ[f] / rper + rph))
            ob.keyframe_insert('scale', frame=f)
            ob.keyframe_insert('rotation_euler', index=1, frame=f)
        _const(ob)
    SCARDS.append(ob)
    return ob


FIGH = {'c_phsol98': 1.62 / 0.93, 'c_spanish': 1.66 / 0.93, 'c_us_inf': 1.74 / 0.93}


def fig(nm, name, x, y, z, heading, campt, height=None, size=1.0, cell=None, flip=None):
    """a static card of a figure looking along `heading` (degrees, 0 = +x): the set's nearest drawn view from campt"""
    d, st, cells = sset(name)
    height = height or FIGH.get(name, 1.7)
    if cell is None:
        f = Vector((math.cos(math.radians(heading)), math.sin(math.radians(heading))))
        cc = (Vector(campt).to_2d() - Vector((x, y))).normalized()
        a = math.degrees(math.atan2(f.x * cc.y - f.y * cc.x, f.dot(cc)))
        best = min((tuple(t) for t in st['turn']), key=lambda t: abs((a - t[0] + 180) % 360 - 180))
        cell, flip = best[1], bool(best[2])
    return scard(nm, name, cell, bool(flip), (x, y, z), campt, height, size)


def cruiser(name, x, y, L_, yaw, nf=2, col=None, flag=True):
    """an American cruiser or gunboat of 1898 in war grey: a lofted hull with a ram bow, casemate guns, a bridge,
    funnels, two military masts with fighting tops, boats. Its own object (so one can steam). Returns (ob, info)"""
    mb = MB()
    col = col or WAR
    B_, fb = L_ * 0.15, L_ * 0.06
    n = 14
    vs = []
    for i in range(n + 1):
        s = i / n
        a = -L_ / 2 + L_ * s
        w = B_ / 2 * min(1.0, (s / 0.16) ** 0.55 if s < 0.16 else 1.0) * (1 - max(0.0, (s - 0.6) / 0.4) ** 1.7)
        w = max(w, 0.12)
        sh = fb * (1 + 0.3 * (2 * s - 1) ** 2)
        ram = L_ * 0.02 * max(0.0, (s - 0.9) / 0.1)
        vs += [(a, -w, WZ + sh), (a + ram, -w * 0.8, WZ - 0.8), (a + ram, w * 0.8, WZ - 0.8), (a, w, WZ + sh)]
    fs = []
    for i in range(n):
        b = i * 4
        fs += [(b, b + 4, b + 5, b + 1)[::-1], (b + 2, b + 6, b + 7, b + 3)[::-1], (b + 3, b + 7, b + 4, b)[::-1]]
    mb.poly(vs, fs, col)
    for i in range(n):                                          # a dark boot-topping at the waterline and a sheer strake
        b = i * 4
        for sgn, (p, q) in ((-1, (b, b + 4)), (1, (b + 3, b + 7))):
            a0, a1 = Vector(vs[p]), Vector(vs[q])
            mb.poly([(a0.x, a0.y * 1.01, WZ), (a1.x, a1.y * 1.01, WZ), (a1.x, a1.y * 1.01, WZ + fb * 0.22), (a0.x, a0.y * 1.01, WZ + fb * 0.22)],
                    [(0, 1, 2, 3)], '#4f4a48')
    dz = WZ + fb
    mb.box(-L_ * 0.22, -B_ * 0.3, dz, L_ * 0.2, B_ * 0.3, dz + L_ * 0.03, WAR_DK)                 # the superstructure deck
    for k in range(9):                                          # casemate ports along the side
        a = -L_ * 0.2 + k * L_ * 0.048
        for sgn in (-1, 1):
            mb.box(a, sgn * B_ * 0.5, WZ + fb * 0.5, a + L_ * 0.012, sgn * B_ * 0.5 + sgn * 0.05, WZ + fb * 0.72, '#3a3836')
    mb.box(L_ * 0.12, -B_ * 0.26, dz + L_ * 0.03, L_ * 0.2, B_ * 0.26, dz + L_ * 0.062, GREY_LT)   # the bridge
    mb.box(L_ * 0.1, -B_ * 0.4, dz + L_ * 0.062, L_ * 0.21, B_ * 0.4, dz + L_ * 0.068, WAR_DK)
    stacks = []
    for i in range(nf):
        fx = L_ * 0.04 - i * L_ * 0.085
        mb.cyl((fx, 0, dz + L_ * 0.03), (fx, 0, dz + L_ * 0.17), L_ * 0.021, L_ * 0.019, '#a39478', n=10)
        mb.cyl((fx, 0, dz + L_ * 0.155), (fx, 0, dz + L_ * 0.172), L_ * 0.0205, L_ * 0.0205, BLACK, n=10)
        stacks.append(Vector((fx, 0, dz + L_ * 0.175)))
    for mx in (L_ * 0.27, -L_ * 0.3):                           # military masts: a fighting top, a yard, a topmast
        mb.cyl((mx, 0, dz), (mx, 0, dz + L_ * 0.3), L_ * 0.006, L_ * 0.004, WAR_DK, n=6)
        mb.cyl((mx, 0, dz + L_ * 0.15), (mx, 0, dz + L_ * 0.165), L_ * 0.017, L_ * 0.019, WAR_DK, n=8)
        mb.cyl((mx, -B_ * 0.55, dz + L_ * 0.22), (mx, B_ * 0.55, dz + L_ * 0.22), L_ * 0.0025, L_ * 0.0025, WAR_DK, n=4)
    guns = []
    for s, mx in ((1, L_ * 0.34), (-1, -L_ * 0.37)):            # the main guns in shields, fore and aft
        mb.cyl((mx, 0, dz), (mx, 0, dz + L_ * 0.022), L_ * 0.026, L_ * 0.024, GREY_LT, n=10)
        mb.cyl((mx, 0, dz + L_ * 0.014), (mx + s * L_ * 0.07, 0, dz + L_ * 0.02), L_ * 0.004, L_ * 0.003, IRON, n=6)
        guns.append(Vector((mx + s * L_ * 0.07, 0, dz + L_ * 0.02)))
    for k in range(4):                                          # boats on their davits
        a = -L_ * 0.16 + (k // 2) * L_ * 0.13
        sgn = -1 if k % 2 else 1
        mb.obox((a, sgn * B_ * 0.36, dz + L_ * 0.045), (L_ * 0.03, B_ * 0.07, L_ * 0.008), 0, '#e6e0d0')
    for k in range(3):                                          # ventilator cowls
        mb.cyl((-L_ * 0.02 + k * L_ * 0.07, B_ * 0.18, dz + L_ * 0.03), (-L_ * 0.02 + k * L_ * 0.07, B_ * 0.18, dz + L_ * 0.07), L_ * 0.006, L_ * 0.009, GREY_LT, n=6)
    # a bow wave and a strip of wash along the side
    mb.poly([(L_ * 0.5, 0, WZ + 0.04), (L_ * 0.3, -B_ * 0.75, WZ + 0.04), (L_ * 0.36, -B_ * 0.55, WZ + 0.04)], [(0, 1, 2)], FOAM)
    mb.poly([(L_ * 0.5, 0, WZ + 0.04), (L_ * 0.36, B_ * 0.55, WZ + 0.04), (L_ * 0.3, B_ * 0.75, WZ + 0.04)], [(0, 1, 2)], FOAM)
    ob = mb.build(name)
    ob.location = (x, y, 0)
    ob.rotation_euler[2] = math.radians(yaw)
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    info = dict(ob=ob, L=L_, yaw=yaw, stacks=[mw @ s for s in stacks], guns=[mw @ g for g in guns], pos=Vector((x, y, WZ)))
    if flag:                                                    # the ensign at the stern
        st_ = mw @ Vector((-L_ * 0.47, 0, dz))
        fm = MB()
        fm.cyl(st_, st_ + Vector((0, 0, L_ * 0.09)), 0.12, 0.08, WAR_DK, n=4)
        fo = fm.build(name + '_staff')
        fl = cflag(name + '_ensign', st_ + Vector((0, 0, L_ * 0.09)), L_ * 0.085, L_ * 0.045, us_c, 20.0, amp=0.07, speed=0.1, nx=20, ny=13)
        fo.parent = ob
        fo.matrix_parent_inverse = ob.matrix_world.inverted()
        fl.parent = ob
        fl.matrix_parent_inverse = ob.matrix_world.inverted()
    return ob, info


def far_ridge(name, az0, az1, dist, hmax, col, seed=0, n=40, cen=None):
    """hills on the far horizon between two bearings (degrees, 0 = +x) from cen: a faceted silhouette"""
    r_ = random.Random(seed)
    cen = cen or (C.x, C.y)
    mb = MB()
    tops = []
    for k in range(n + 1):
        u = k / n
        env = math.sin(math.pi * u) ** 0.6
        tops.append(hmax * env * (0.45 + 0.55 * abs(math.sin(u * 7.3 + seed) * math.cos(u * 3.1 + seed * 2))) * r_.uniform(0.85, 1.1) + 20)
    for k in range(n):
        a0, a1 = math.radians(az0 + (az1 - az0) * k / n), math.radians(az0 + (az1 - az0) * (k + 1) / n)
        p0 = (cen[0] + math.cos(a0) * dist, cen[1] + math.sin(a0) * dist)
        p1 = (cen[0] + math.cos(a1) * dist, cen[1] + math.sin(a1) * dist)
        mb.poly([(*p0, -5), (*p1, -5), (*p1, tops[k + 1]), (*p0, tops[k])], [(0, 1, 2, 3)], col if k % 3 else '#93a2a4')
    return mb.build(name)


# =============================================================================================== the land and the bay
YS = sorted(set(list(range(-9000, 9001, 500)) + list(range(int(C.y) - 3200, int(C.y) + 801, 50))))
GR, SEAB = MB(), MB()
for y0, y1 in zip(YS, YS[1:]):
    GR.poly([(shore_x(y0) + 2, y0, -0.08), (60000, y0, -0.08), (60000, y1, -0.08), (shore_x(y1) + 2, y1, -0.08)], [(0, 1, 2, 3)], GRASS)
    SEAB.poly([(shore_x(y0), y0, WZ), (-60000, y0, WZ), (-60000, y1, WZ), (shore_x(y1), y1, WZ)], [(3, 2, 1, 0)], SEA)
    SEAB.poly([(shore_x(y0) + 34, y0, 0.01), (shore_x(y0) - 6, y0, 0.01), (shore_x(y1) - 6, y1, 0.01), (shore_x(y1) + 34, y1, 0.01)], [(3, 2, 1, 0)], SAND)
    SEAB.poly([(shore_x(y0) - 6, y0, WZ + 0.03), (shore_x(y0) - 11, y0, WZ + 0.03), (shore_x(y1) - 11, y1, WZ + 0.03), (shore_x(y1) - 6, y1, WZ + 0.03)],
              [(3, 2, 1, 0)], FOAM if (y0 // 50) % 3 else SEA_LT)
GR.poly([(shore_x(-9000) + 2, -9000, -0.08), (60000, -9000, -0.08), (60000, -60000, -0.08), (shore_x(-9000) + 2, -60000, -0.08)], [(0, 1, 2, 3)], GRASS)
GR.poly([(shore_x(9000) + 2, 9000, -0.08), (shore_x(9000) + 2, 60000, -0.08), (60000, 60000, -0.08), (60000, 9000, -0.08)], [(0, 1, 2, 3)], GRASS)
SEAB.poly([(shore_x(-9000), -9000, WZ), (shore_x(-9000), -60000, WZ), (-60000, -60000, WZ), (-60000, -9000, WZ)], [(0, 1, 2, 3)], SEA)
SEAB.poly([(shore_x(9000), 9000, WZ), (-60000, 9000, WZ), (-60000, 60000, WZ), (shore_x(9000), 60000, WZ)], [(0, 1, 2, 3)], SEA)
for k in range(46):                                             # bands of darker and lighter water lying off the shore
    o = 30 + k * r2.uniform(18, 60) * (1 + k / 14)
    w = r2.uniform(4, 18) * (1 + k / 18)
    for y0, y1 in zip(YS[::3], YS[3::3]):
        if r2.random() < 0.25:
            continue
        SEAB.poly([(shore_x(y0) - o, y0, WZ + 0.01), (shore_x(y0) - o - w, y0, WZ + 0.01), (shore_x(y1) - o - w, y1, WZ + 0.01),
                   (shore_x(y1) - o, y1, WZ + 0.01)], [(3, 2, 1, 0)], SEA2 if k % 3 else SEA_LT)
for k in range(1400):                                           # the faceted chop: light slivers
    y = r2.uniform(C.y - 3000, C.y + 900)
    x = shore_x(y) - r2.uniform(20, 2600)
    L_ = r2.uniform(5, 22) * (1 + (shore_x(y) - x) / 900)
    h_ = L_ * r2.uniform(0.06, 0.13)
    SEAB.poly([(x, y, WZ + 0.02), (x + h_ * 0.3, y + L_, WZ + 0.02), (x + h_, y + L_ * 0.4, WZ + 0.02)], [(0, 1, 2)], r2.choice((SEA_LT, SEA_LT, '#9cc0bc', SEA2)))
SEAB.build('mn_bay')
GR.build('mn_ground')
rv = MB()
for i, ((x0, y0), (x1, y1)) in enumerate(zip(RIV, RIV[1:])):
    w0, w1 = 64 + i * 8, 64 + (i + 1) * 8
    d = Vector((x1 - x0, y1 - y0)).normalized()
    n0, n1 = Vector((-d.y, d.x)) * w0 / 2, Vector((-d.y, d.x)) * w1 / 2
    rv.poly([(x0 - n0.x * 1.22, y0 - n0.y * 1.22, 0.02), (x1 - n1.x * 1.22, y1 - n1.y * 1.22, 0.02), (x1 + n1.x * 1.22, y1 + n1.y * 1.22, 0.02),
             (x0 + n0.x * 1.22, y0 + n0.y * 1.22, 0.02)], [(0, 1, 2, 3)], MUD)
    rv.poly([(x0 - n0.x, y0 - n0.y, 0.035), (x1 - n1.x, y1 - n1.y, 0.035), (x1 + n1.x, y1 + n1.y, 0.035), (x0 + n0.x, y0 + n0.y, 0.035)], [(0, 1, 2, 3)], RIVER)
    for k in range(5):                                          # light slivers on the river
        t = r2.random()
        c_ = Vector((x0, y0)).lerp(Vector((x1, y1)), t) + Vector((-d.y, d.x)) * r2.uniform(-0.3, 0.3) * w0
        Ls = r2.uniform(20, 60)
        rv.poly([(c_.x, c_.y, 0.05), (c_.x + d.x * Ls, c_.y + d.y * Ls, 0.05), (c_.x + d.x * Ls * 0.5 - d.y * 2.5, c_.y + d.y * Ls * 0.5 + d.x * 2.5, 0.05)],
                [(0, 1, 2)], '#bcae90')
rv.build('mn_river')
far_ridge('mn_far_west', 150, 215, 16000, 950, '#9eadb0', seed=2, cen=(C.x, C.y))         # Bataan across the bay
far_ridge('mn_far_south', 222, 300, 15000, 520, '#a2afae', seed=5, cen=(C.x, C.y))        # the Cavite and Batangas hills
far_ridge('mn_far_east', -40, 60, 17000, 700, '#a5b0a8', seed=8, cen=(C.x, C.y))          # the Sierra Madre foothills

# =============================================================================================== Intramuros
FINE = {'m4': (5, 6, 7, 8), 'm2': (11, 12, 13, 14)}.get(CAMN, ())
WL = MB()
EDGES = rampart(WL, TRACE, CEN2, WH, seed=7, fine=FINE, emb=10.0)
for i, b in enumerate(BAST):                                    # the bastion platforms, a garita on every point
    top = WH
    WL.poly([(*b['l'], top), (*b['tip'], top), (*b['r'], top), (*(b['v'] - b['out'] * 12), top)], [(3, 2, 1, 0)], FLOOR)
    garita(WL, b['tip'] + b['out'] * 0.6, WH, 1.0)
for e in (2, 5, 8, 11, 14):                                     # garitas along the curtains
    a, b_, o = EDGES[e]
    for t in (0.33, 0.66):
        q = a.lerp(b_, t) + o * 0.5
        garita(WL, q, WH, 0.8)
# the moat round the trace, a counterscarp bank outside it
r_m = random.Random(3)
nT = len(TRACE)
for e in range(nT):
    a, b_, o = EDGES[e]
    for k0, k1, z, col in ((6.0, 34.0, 0.04, '#7d9a92'), (12.0, 16.0, 0.05, '#93ada4'), (24.0, 26.5, 0.05, '#6d8a84'), (34.0, 39.0, 0.07, DIKE)):
        WL.poly([a + o * k0 + Vector((0, 0, z)), b_ + o * k0 + Vector((0, 0, z)), b_ + o * k1 + Vector((0, 0, z)), a + o * k1 + Vector((0, 0, z))],
                [(0, 1, 2, 3)], col)
for b in BAST:                                                  # (fill the moat round the bastion points)
    for k0, k1, z, col in ((4.0, 40.0, 0.035, '#7d9a92'),):
        t = b['tip']
        WL.poly([(t.x + math.cos(6.283 * k / 10) * 40, t.y + math.sin(6.283 * k / 10) * 40, z) for k in range(10)], [tuple(range(10))], col)
# the gate beside the east bastion: a gatehouse standing out from the curtain, a stone bridge over the moat
gn, go = GATE_N, GATE_OUT
gyaw = math.degrees(math.atan2(gn.y, gn.x))
gc = GATE + go * (0.17 * WH * 0.5 + 1.2)
WL.obox((gc.x, gc.y, (WH + 4.5) / 2), (9.0, 2.4, (WH + 4.5) / 2), gyaw, '#b8ae98')
WL.obox((gc.x + go.x * 2.45, gc.y + go.y * 2.45, 4.0), (2.6, 0.08, 4.0), gyaw, '#2e2924')        # the archway
WL.obox((gc.x + go.x * 2.45, gc.y + go.y * 2.45, 8.3), (3.2, 0.1, 0.35), gyaw, STONE_LT)
for s in (-1, 1):                                               # pilasters and a cornice
    WL.obox((gc.x + gn.x * s * 4.4 + go.x * 2.5, gc.y + gn.y * s * 4.4 + go.y * 2.5, (WH + 3.5) / 2), (0.6, 0.25, (WH + 3.5) / 2), gyaw, STONE_LT)
    WL.obox((gc.x + gn.x * s * 7.6 + go.x * 2.5, gc.y + gn.y * s * 7.6 + go.y * 2.5, (WH + 3.5) / 2), (0.6, 0.25, (WH + 3.5) / 2), gyaw, STONE_LT)
WL.obox((gc.x + go.x * 0.2, gc.y + go.y * 0.2, WH + 4.7), (9.6, 2.9, 0.3), gyaw, STONE_LT)
WL.obox((gc.x + go.x * 2.5, gc.y + go.y * 2.5, WH + 1.0), (1.5, 0.12, 1.3), gyaw, '#8f8672')      # the arms over the arch
WL.poly([tuple(Vector((gc.x, gc.y, WH + 5.0)) + Vector((gn.x * s_, gn.y * s_, z_)) + Vector((go.x, go.y, 0)) * 2.6)
         for s_, z_ in ((-6, 0), (6, 0), (0, 3.2))], [(0, 1, 2)], '#b8ae98')
bc0, bc1 = GATE + go * 5.0, GATE + go * 42.0                    # the bridge
byaw = math.degrees(math.atan2(go.y, go.x))
bm_ = (bc0 + bc1) / 2
WL.obox((bm_.x, bm_.y, ROADZ - 0.25 + 0.6), (18.5, 3.4, 0.35), byaw, '#a89e86')
for s in (-1, 1):
    WL.obox((bm_.x + gn.x * s * 3.3, bm_.y + gn.y * s * 3.3, ROADZ + 1.15), (18.5, 0.3, 0.45), byaw, STONE)
for k in range(4):
    q = bc0.lerp(bc1, (k + 0.5) / 4)
    WL.obox((q.x, q.y, 0.3), (1.0, 3.6, 0.6), byaw, STONE_DK)
# Fort Santiago at the river mouth: a heavier block on the north-west corner
fs_ = BAST[0]['v']
WL.box(fs_.x - 30, fs_.y - 20, 0, fs_.x + 36, fs_.y + 24, WH + 5, STONE_DK)
WL.box(fs_.x - 31, fs_.y - 21, WH + 5, fs_.x + 37, fs_.y + 25, WH + 6, STONE)
WL.build('mn_walls')
# ---- inside the walls: a street grid of two-storey houses under tile roofs; the churches above them
TOWN = MB()
CHURCHES = [  # (dx, dy, kind)
    ('cathedral', -20, 52), ('agustin', 70, -95), ('ignacio', 22, -28), ('francisco', 128, -8), ('recoletos', 118, 78),
    ('domingo', -95, 70), ('ayunt', -70, 12), ('lourdes', -40, -95), ('juan', -140, -60)]
CH_POS = {k: C.to_2d() + Vector((dx, dy)) for k, dx, dy in CHURCHES}
Rg = Matrix.Rotation(math.radians(8.0), 2)
for gx_ in range(-12, 13):
    for gy_ in range(-10, 10):
        p = C.to_2d() + Rg @ Vector((gx_ * 23.0, gy_ * 23.0))
        if not in_city(p, 15.0) or any((p - q).length < 30 for q in CH_POS.values()) or r2.random() < 0.1:
            continue
        w, d = r2.uniform(15, 20.5), r2.uniform(14, 20.5)
        h = r2.uniform(11.5, 16.5)
        house(TOWN, p.x, p.y, w, d, h, 8.0 + r2.choice((0, 90)), r2.choice(PLASTER), r2.choice((TILE, TILE, TILE_DK, '#b26a4c', '#9a5a44')), rh=r2.uniform(3, 4.6))
        if r2.random() < 0.5:                                   # a dark row of upper windows on the east face
            TOWN.obox((p.x + w / 2 + 0.05, p.y, h * 0.72), (0.05, d * 0.36, 0.7), 8.0, ARCH)
cx_, cy_ = CH_POS['cathedral']                                  # the cathedral: nave and transept, a drum and a tall dome
church(TOWN, cx_, cy_, 78, 24, 24, PLASTER[0], TILE_DK, front='E', towers='one', th=44, tw=9, cap='dome', capc='#7c8790')
TOWN.box(cx_ - 18, cy_ - 24, 0, cx_ + 2, cy_ + 24, 24, PLASTER[0])
TOWN.hip(cx_ - 18, cy_ - 24, cx_ + 2, cy_ + 24, 24, 6, TILE_DK, over=0.8)
TOWN.cyl((cx_ - 8, cy_, 24), (cx_ - 8, cy_, 37), 11.5, 11.5, PLASTER[2], n=12)
for k in range(12):
    a = 6.283 * (k + 0.5) / 12
    TOWN.obox((cx_ - 8 + math.cos(a) * 11.3, cy_ + math.sin(a) * 11.3, 31), (0.15, 1.3, 3.2), math.degrees(a), ARCH)
TOWN.cyl((cx_ - 8, cy_, 37), (cx_ - 8, cy_, 38), 12.3, 12.3, '#efe6d2', n=12)
dome(TOWN, cx_ - 8, cy_, 38, 11.5, '#7c8790', n=12, hk=1.15)
cx_, cy_ = CH_POS['agustin']                                    # San Agustin: a plain front between two towers
church(TOWN, cx_, cy_, 66, 22, 21, PLASTER[1], TILE, front='E', towers='twin', th=37, tw=8.5, cap='pyr', capc=TILE_DK)
cx_, cy_ = CH_POS['ignacio']
church(TOWN, cx_, cy_, 50, 18, 20, PLASTER[2], TILE_DK, front='E', towers='twin', th=33, tw=6.5, cap='dome', capc='#8a8f88')
cx_, cy_ = CH_POS['francisco']
church(TOWN, cx_, cy_, 48, 18, 19, PLASTER[3], TILE, front='E', towers='one', th=36, tw=7.5, cap='pyr', capc=TILE)
cx_, cy_ = CH_POS['recoletos']
church(TOWN, cx_, cy_, 52, 18, 19, PLASTER[0], TILE_DK, front='E', towers='one', th=43, tw=8.0, cap='dome', capc='#8a8f88')
cx_, cy_ = CH_POS['domingo']                                    # Santo Domingo: two slim spires
church(TOWN, cx_, cy_, 60, 20, 23, PLASTER[4], '#8a8f88', front='E', towers='twin', th=34, tw=6.0, cap='spire', capc='#7c8790')
cx_, cy_ = CH_POS['lourdes']
church(TOWN, cx_, cy_, 44, 16, 18, PLASTER[2], TILE, front='E', towers='one', th=31, tw=6.5, cap='spire', capc=TILE_DK)
cx_, cy_ = CH_POS['juan']
church(TOWN, cx_, cy_, 40, 16, 17, PLASTER[1], TILE_DK, front='E', towers='one', th=29, tw=6.5, cap='pyr', capc=TILE_DK)
cx_, cy_ = CH_POS['ayunt']                                      # the Ayuntamiento: a long block with a clock turret
TOWN.box(cx_ - 26, cy_ - 16, 0, cx_ + 26, cy_ + 16, 17, PLASTER[2])
TOWN.hip(cx_ - 26, cy_ - 16, cx_ + 26, cy_ + 16, 17, 5, TILE, over=0.8)
tower(TOWN, cx_ + 20, cy_, 7, 27, PLASTER[0], cap='dome', capc='#7c8790', tiers=2)
TOWN.build('mn_intramuros')
CT = Lumps()
for k in range(70):                                             # trees in the squares and gardens
    p = C.to_2d() + Vector((r2.uniform(-200, 220), r2.uniform(-165, 125)))
    if in_city(p, 12.0):
        CT.add((p.x, p.y, 12.5), 1.0, (r2.uniform(5, 9), r2.uniform(5, 9), r2.uniform(5, 8)), seed=k, sub=1)
CT.build('mn_city_trees', TREE[1])

# =============================================================================================== suburbs, fields, barrios
BAM, BAM2, TRK = Lumps(), Lumps(), MB()


def tree(x, y, h=7.0, seed=0):
    """a mango or acacia: a short trunk, a crown of three or four faceted heaps in two greens"""
    r_ = random.Random(seed)
    TRK.cyl((x, y, 0), (x + r_.uniform(-0.3, 0.3), y + r_.uniform(-0.3, 0.3), h * 0.5), 0.28, 0.18, TRUNK[seed % 2], n=5, caps=False)
    for q in range(r_.randint(3, 5)):
        a = r_.uniform(0, 6.283)
        d = r_.uniform(0, h * 0.28)
        (BAM if q % 2 else BAM2).add((x + math.cos(a) * d, y + math.sin(a) * d, h * r_.uniform(0.55, 0.85)), 1.0,
                                     (h * r_.uniform(0.26, 0.4), h * r_.uniform(0.26, 0.4), h * r_.uniform(0.2, 0.3)), seed=seed * 9 + q, sub=1, jit=0.22)


def tufts(mb, x0, x1, y0, y1, n, seed=0, zf=lambda x, y: 0.0, ok=lambda x, y: True, s=1.0):
    """tussocks of grass: fans of three or four blades in mixed greens"""
    r_ = random.Random(seed)
    for k in range(n):
        x, y = r_.uniform(x0, x1), r_.uniform(y0, y1)
        if not ok(x, y):
            continue
        z = zf(x, y)
        for q in range(r_.randint(3, 5)):
            a = r_.uniform(0, 6.283)
            h = r_.uniform(0.25, 0.6) * s
            w = r_.uniform(0.05, 0.1) * s
            lean = r_.uniform(0.1, 0.35) * s
            ca, sa = math.cos(a), math.sin(a)
            mb.poly([(x - sa * w, y + ca * w, z), (x + sa * w, y - ca * w, z), (x + ca * lean, y + sa * lean, z + h)], [(0, 1, 2)],
                    r_.choice(('#7a8a4c', '#93a25a', '#a8ae6a', '#6b7a44', '#b0a868')))


def banana(mbt, mbf, x, y, seed=0, z=0.0):
    palm(mbt, mbf, x, y, random.Random(seed).uniform(2.2, 3.2), seed, L=1.9, n=7, lean=0.05, z0=z)


def cart(mb, x, y, yaw):
    """a two-wheeled carabao cart, its shafts on the ground"""
    R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    T = lambda a, b, c: tuple(Vector((x, y, 0)) + R_ @ Vector((a, b, c)))
    mb.obox(T(0, 0, 0.95), (1.2, 0.65, 0.07), yaw, '#8a6c48')
    for sy in (-1, 1):
        mb.obox(T(0, sy * 0.65, 1.2), (1.2, 0.04, 0.25), yaw, '#7a5e3e')
        mb.cyl(T(0, sy * 0.72, 0.62), T(0, sy * 0.82, 0.62), 0.62, 0.62, '#5a4330', n=10)
        mb.cyl(T(1.2, sy * 0.4, 0.95), T(3.0, sy * 0.3, 0.12), 0.04, 0.035, STILT, n=4)
    for k in range(3):
        mb.obox(T(-0.5 + k * 0.5, 0.0, 1.2), (0.26, 0.4, 0.2), yaw + 10 * k, ('#c9bb96', '#b9a982', '#d2c6a4')[k])


def shelter(mb, x, y, yaw, s=1.0, seed=0):
    Rz = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    T = lambda a, b, c: tuple(Vector((x, y, 0)) + Rz @ Vector((a * s, b * s, c * s)))
    for a, b in ((-1.5, -1.0), (1.5, -1.0), (-1.5, 1.0), (1.5, 1.0)):
        mb.cyl(T(a, b, 0), T(a, b, 1.9 if b < 0 else 1.2), 0.04, 0.035, STILT, n=4)
    mb.poly([T(-1.8, -1.25, 2.0), T(1.8, -1.25, 2.0), T(1.8, 1.3, 1.15), T(-1.8, 1.3, 1.15)], [(0, 1, 2, 3)], THATCH[seed % 3])
    mb.poly([T(-1.8, -1.25, 1.97), T(-1.8, 1.3, 1.12), T(1.8, 1.3, 1.12), T(1.8, -1.25, 1.97)], [(0, 1, 2, 3)], THATCH[(seed + 1) % 3])


def campfire(mb, x, y):
    for a in range(6):
        mb.obox((x + math.cos(a) * 0.45, y + math.sin(a) * 0.45, 0.14), (0.14, 0.11, 0.09), a * 60, '#7c7464')
    for a in range(3):
        mb.cyl((x + math.cos(a * 2.09) * 0.6, y + math.sin(a * 2.09) * 0.6, 0.05), (x, y, 1.25), 0.025, 0.02, STILT, n=3)
    mb.cyl((x, y, 0.5), (x, y, 0.78), 0.2, 0.24, IRON, n=7)


def rifle_stack(mb, x, y, k=0, z=0.06):
    for a in range(3):
        rifle(mb, (x + math.cos(a * 2.09 + k) * 0.42, y + math.sin(a * 2.09 + k) * 0.42, z), (x, y, z + 1.16))


SUB, SUBT = MB(), Lumps()


def blocked(x, y):
    """ground the suburbs keep off: water, the river, the moat and the field of fire, the road, the lines, the sightlines"""
    p = Vector((x, y))
    if x < shore_x(y) + 26 or near_river(x, y, 58):
        return True
    if (p - CEN2).length < 470 and not (y > C.y + 180):       # the cleared ground round the walls (the river side is built up)
        return True
    if in_city(p, -60):
        return True
    if abs(y - road_y(x)) < 26 and x > C.x + 250:
        return True
    if line_d(p, RING) < 34 or line_d(p, NEAR) < 22:
        return True
    return False


def suburb(cx, cy, rx, ry, n, tile=0.8, seed=0, hmin=4.5, hmax=7.5):
    r_ = random.Random(seed)
    for k in range(n):
        a, d = r_.uniform(0, 6.283), r_.random() ** 0.6
        x, y = cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d
        if blocked(x, y):
            continue
        w, dd = r_.uniform(8, 16), r_.uniform(7, 12)
        h = r_.uniform(hmin, hmax)
        if r_.random() < tile:
            house(SUB, x, y, w, dd, h, r_.choice((6, 96, 18, 108)), r_.choice(PLASTER), r_.choice((TILE, TILE_DK, '#b26a4c')), rh=r_.uniform(2.2, 3.4))
        else:
            nipa_hut(HUT, x, y, r_.uniform(0, 360), w=r_.uniform(4, 5.5), d=r_.uniform(4.5, 6), fl=r_.uniform(1.6, 2.1), seed=k)
        if r_.random() < 0.3:
            tree(x + r_.uniform(-12, 12), y + r_.uniform(-12, 12), r_.uniform(6, 9.5), seed=seed * 100 + k)


HUT, PT, PF_ = MB(), MB(), MB()
suburb(C.x - 20, C.y + 400, 330, 150, 330, tile=0.92, seed=1, hmin=6, hmax=10)                 # Binondo and Santa Cruz, north of the river
church(SUB, C.x + 30, C.y + 330, 44, 16, 15, PLASTER[1], TILE, front='W', towers='one', th=34, tw=8, cap='dome', capc='#8a8f88')
church(SUB, C.x - 170, C.y + 420, 40, 15, 14, PLASTER[0], TILE_DK, front='W', towers='twin', th=27, tw=6, cap='pyr')
suburb(C.x + 420, C.y + 420, 200, 140, 120, tile=0.7, seed=2)                                  # Quiapo and San Miguel
church(SUB, C.x + 400, C.y + 380, 44, 16, 15, PLASTER[2], TILE, front='W', towers='twin', th=26, tw=6, cap='dome', capc='#8a8f88')
suburb(C.x + 30, C.y - 560, 190, 110, 120, tile=0.75, seed=3)                                  # Ermita
ERM = Vector((C.x + 20, C.y - 520))
church(SUB, ERM.x, ERM.y, 40, 15, 14, PLASTER[0], TILE, front='W', towers='one', th=26, tw=6.5, cap='pyr')
suburb(shore_x(C.y - 900) + 170, C.y - 900, 150, 170, 90, tile=0.6, seed=4)                    # Malate
MAL = Vector((shore_x(C.y - 930) + 120, C.y - 930))
church(SUB, MAL.x, MAL.y, 42, 16, 14, PLASTER[3], TILE_DK, front='W', towers='twin', th=22, tw=6.5, cap='pyr')
suburb(C.x + 560, C.y - 420, 160, 120, 60, tile=0.4, seed=5)                                   # Paco
suburb(C.x + 700, C.y + 60, 90, 60, 30, tile=0.3, seed=6)
suburb(FX + 260, FY + 260, 260, 320, 80, tile=0.4, seed=7)                                     # behind the fort
SUB.build('mn_suburbs')
SUBT.build('mn_suburb_trees', TREE[0])
# ---- the paddies: fields of water and young rice between dikes
PAD = MB()
PROT = math.radians(13.0)
Rp = Matrix.Rotation(PROT, 3, 'Z')
Rpi = Matrix.Rotation(-PROT, 3, 'Z')
gx, x_ = [], 900.0
while x_ > C.x + 300:
    gx.append(x_)
    x_ -= 13 + 0.02 * abs(x_) + r2.uniform(0, 8)
gx = gx[::-1]
gy, y_ = [0.0], 0.0
while y_ < 1500:
    y_ += 12 + 0.03 * y_ + r2.uniform(0, 8)
    gy = [-y_] + gy + [y_]
for i, (x0, x1) in enumerate(zip(gx, gx[1:])):
    for j, (y0, y1) in enumerate(zip(gy, gy[1:])):
        wc = Rp @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0))
        sz = max(x1 - x0, y1 - y0)
        if (wc.to_2d() - CEN2).length < 480 or wc.x > 330 or near_river(wc.x, wc.y, 44 + sz * 0.5) or abs(wc.y - road_y(wc.x)) < 9 + sz * 0.6 \
                or hm(wc.x, wc.y) > 0 or line_d(wc.to_2d(), NEAR) < 3.5 + sz * 0.6 or line_d(wc.to_2d(), RING) < 6 + sz * 0.5 or wc.x < shore_x(wc.y) + 60:
            continue
        j0 = r2.uniform(-2, 2)
        water = r2.random() < 0.55
        col = r2.choice((PADDY_W, PADDY_W, PADDY_W2, '#95ab9a')) if water else r2.choice((RICE, RICE2, '#88a258', '#9db266'))
        PAD.poly([(x0 + 1.0, y0 + 1.0 + j0, 0.05), (x1 - 1.0, y0 + 1.0, 0.05), (x1 - 1.0, y1 - 1.0, 0.05), (x0 + 1.0, y1 - 1.0 + j0, 0.05)], [(0, 1, 2, 3)], col)
        near = wc.length < 520 or (wc.to_2d() - Vector((-262, 13))).length < 300
        if water and near:                                      # the sky lying in the water: a light sliver or two
            for q in range(r2.randint(1, 2)):
                ax, ay = r2.uniform(x0 + 2, x1 - 5), r2.uniform(y0 + 2, y1 - 3)
                Ls = r2.uniform(3, min(11, x1 - ax - 1))
                PAD.poly([(ax, ay, 0.06), (ax + Ls, ay + r2.uniform(-0.6, 0.6), 0.06), (ax + Ls * 0.45, ay + r2.uniform(0.6, 1.5), 0.06)], [(0, 1, 2)], '#c2d2c8')
        elif near and not water:                                # rows of young rice
            for q in range(int((y1 - y0 - 2) / 1.6)):
                yy = y0 + 1.6 + q * 1.6
                PAD.poly([(x0 + 1.4, yy, 0.062), (x1 - 1.4, yy, 0.062), (x1 - 1.4, yy + 0.35, 0.062), (x0 + 1.4, yy + 0.35, 0.062)], [(0, 1, 2, 3)], '#6f8a4a')
        h = 0.3 if near else 0.1
        PAD.box(x0 - 1.0, y0, 0.0, x0 + 1.0, y1, h, DIKE)
        PAD.box(x0, y0 - 1.0, 0.0, x1, y0 + 1.0, h, DIKE)
pad_ob = PAD.build('mn_paddies')
pad_ob.rotation_euler[2] = PROT
BARRIOS = [(-260, 330), (-520, -260), (-150, -110), (-400, -420), (300, 520), (-120, 480), (-640, 120), (-380, 95), (-700, -330), (-860, 330), (-330, -85)]
for k, (bx, by) in enumerate(BARRIOS):
    for j in range(r2.randint(3, 6)):
        x, y = bx + r2.uniform(-40, 40), by + r2.uniform(-30, 30)
        if near_river(x, y, 40) or line_d((x, y), NEAR) < 14 or abs(y - road_y(x)) < 14:
            continue
        nipa_hut(HUT, x, y, r2.uniform(0, 360), w=r2.uniform(4, 5.5), d=r2.uniform(4.5, 6), fl=r2.uniform(1.6, 2.1), seed=k * 10 + j)
    for j in range(r2.randint(9, 16)):
        x, y = bx + r2.uniform(-60, 60), by + r2.uniform(-50, 50)
        if line_d((x, y), NEAR) < 8 or abs(y - road_y(x)) < 9:
            continue
        palm(PT, PF_, x, y, r2.uniform(10, 16), 500 + k * 30 + j, L=4.2)
    for j in range(4):                                          # bamboo and mango clumps
        x, y = bx + r2.uniform(-70, 70), by + r2.uniform(-60, 60)
        if line_d((x, y), NEAR) < 12 or abs(y - road_y(x)) < 12:
            continue
        tree(x, y, r2.uniform(6.5, 10.5), seed=k * 7 + j)
for k in range(260):                                            # palms along the river banks
    i = r2.randrange(len(RIV) - 1)
    (x0, y0), (x1, y1) = RIV[i], RIV[i + 1]
    t = r2.random()
    d = Vector((x1 - x0, y1 - y0)).normalized()
    n_ = Vector((-d.y, d.x)) * r2.choice((-1, 1)) * r2.uniform(46, 76)
    x, y = x0 + (x1 - x0) * t + n_.x, y0 + (y1 - y0) * t + n_.y
    if (Vector((x, y)) - CEN2).length < 330 or x < shore_x(y) + 20:
        continue
    palm(PT, PF_, x, y, r2.uniform(10, 15), 900 + k)
for k in range(60):                                             # palms and trees behind the Filipino line on the south (M2)
    x, y = C.x + r2.uniform(-230, 330), C.y - r2.uniform(300, 440)
    if x < shore_x(y) + 12:
        continue
    palm(PT, PF_, x, y, r2.uniform(9, 15), 1300 + k)
for k in range(70):                                             # palms along the shore south of the city
    y = r2.uniform(FY - 500, C.y - 420)
    if abs(y - FY) < 60:
        continue
    palm(PT, PF_, shore_x(y) + r2.uniform(40, 110), y, r2.uniform(10, 15), 1500 + k)
# ---- the causeway: a raised dirt road to the gate, ruts and rain puddles
RD = MB()
for (x0, y0), (x1, y1) in zip(ROAD, ROAD[1:]):
    d = Vector((x1 - x0, y1 - y0)).normalized()
    n_ = Vector((-d.y, d.x))
    Q = lambda a, b, o, z: (a + n_.x * o, b + n_.y * o, z)
    RD.poly([Q(x0, y0, -5, ROADZ), Q(x1, y1, -5, ROADZ), Q(x1, y1, 5, ROADZ), Q(x0, y0, 5, ROADZ)], [(0, 1, 2, 3)], EARTH_LT)
    for s in (-1, 1):
        RD.poly([Q(x0, y0, s * 6.6, 0.04), Q(x1, y1, s * 6.6, 0.04), Q(x1, y1, s * 5, ROADZ), Q(x0, y0, s * 5, ROADZ)], [(0, 1, 2, 3)], EARTH)
        RD.poly([Q(x0, y0, s * 8.2, 0.03), Q(x1, y1, s * 8.2, 0.03), Q(x1, y1, s * 6.6, 0.04), Q(x0, y0, s * 6.6, 0.04)], [(0, 1, 2, 3)], GRASS2)
        RD.poly([Q(x0, y0, s * 1.5 - 0.22, ROADZ + 0.012), Q(x1, y1, s * 1.5 - 0.22, ROADZ + 0.012), Q(x1, y1, s * 1.5 + 0.22, ROADZ + 0.012),
                 Q(x0, y0, s * 1.5 + 0.22, ROADZ + 0.012)], [(0, 1, 2, 3)], '#a08660')              # wheel ruts
for k in range(420):                                            # puddles, stones and worn patches along the road
    x = r2.uniform(-900, 60)
    y = road_y(x) + r2.uniform(-4.2, 4.2)
    r = r2.uniform(0.3, 1.3)
    a0 = r2.uniform(0, 6.28)
    col = r2.choice(('#b8c6c8', '#a9b9bc', '#c4a67a', '#a48a62', '#9a815c'))
    RD.poly([(x + math.cos(a0 + 6.283 * i / 7) * r * r2.uniform(0.7, 1.25), y + math.sin(a0 + 6.283 * i / 7) * r * 0.55, ROADZ + 0.02) for i in range(7)],
            [tuple(range(7))], col)
RD.build('mn_causeway')

# ---- the Filipino breastworks
BW, BASK, PROPS = MB(), MB(), MB()
CLOD = [Lumps(), Lumps()]


def parapet(pts, toward, h=1.25, w=2.2, seed=0, baskets=0.3, fine=True, zf=lambda x, y: 0.0, ditch=True):
    r_ = random.Random(seed)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = Vector((x1 - x0, y1 - y0))
        L_ = d.length
        d.normalize()
        n_ = Vector((-d.y, d.x))
        if n_.dot(Vector(toward) - Vector((x0, y0))) < 0:
            n_ = -n_
        step = 1.5 if fine else 12.0
        k_ = max(1, int(L_ / step))
        for k in range(k_):
            a = Vector((x0, y0)) + d * (L_ * k / k_)
            b = Vector((x0, y0)) + d * (L_ * (k + 1) / k_)
            if zf(a.x, a.y) > 0.01 or zf(b.x, b.y) > 0.01 or abs(a.y - road_y(a.x)) < 6.0:
                continue
            hh = h * r_.uniform(0.86, 1.08)
            prof = [(-0.9 * w / 2.2, 0.0), (-0.35 * w / 2.2, hh), (0.4 * w / 2.2, hh * 0.92), (1.4 * w / 2.2, 0.0)]
            if fine:
                for j in range(2):
                    q = a.lerp(b, r_.random()) + n_ * r_.uniform(-0.3, 0.3)
                    CLOD[j].add((q.x, q.y, hh - 0.05), 1.0, (r_.uniform(0.25, 0.45), r_.uniform(0.25, 0.45), r_.uniform(0.12, 0.22)),
                                seed=int(abs(q.x) * 7 + abs(q.y) * 13) + j, sub=1, jit=0.3)
            for (o0, z0), (o1, z1), col in zip(prof, prof[1:], (EARTH_DK, r_.choice((EARTH, GRASS2, EARTH_LT, EARTH)), r_.choice((EARTH, EARTH_LT)))):
                BW.poly([(a.x + n_.x * o0, a.y + n_.y * o0, z0 + r_.uniform(-0.04, 0.04)), (b.x + n_.x * o0, b.y + n_.y * o0, z0),
                         (b.x + n_.x * o1, b.y + n_.y * o1, z1), (a.x + n_.x * o1, a.y + n_.y * o1, z1 + r_.uniform(-0.06, 0.06))],
                        [(0, 1, 2, 3)], col)
            if ditch:                                           # the trench behind it: a dark strip, a lip of spoil
                BW.poly([(a.x - n_.x * 0.95, a.y - n_.y * 0.95, 0.07), (b.x - n_.x * 0.95, b.y - n_.y * 0.95, 0.07),
                         (b.x - n_.x * 2.5, b.y - n_.y * 2.5, 0.07), (a.x - n_.x * 2.5, a.y - n_.y * 2.5, 0.07)], [(0, 1, 2, 3)], '#5e4c36')
            if fine and r_.random() < baskets:
                c_ = a.lerp(b, 0.5) + n_ * 0.05
                gabion(BASK, c_.x, c_.y, hh - 0.06, seed=int(c_.x * 13 + c_.y * 7))


CITY = (C.x, C.y)
parapet(NEAR[:8], CITY, seed=1, zf=hm)
parapet(NEAR[7:], CITY, seed=5, fine=False, h=1.5, w=3.0)
parapet(RING_S, CITY, seed=4, fine=CAMN == 'm2', h=1.5, w=2.8, baskets=0.35)
parapet(RING[len(RING_S) - 1:], CITY, seed=6, fine=CAMN == 'm4', h=1.4, w=2.6, baskets=0.4)
LEV = MB()
terrain(LEV, -30, 32, -58, 58, 100, 180, lambda x, y: hm(x, y) + ridge(x, y) * min(1.0, hm(x, y) / 1.5) - 0.02,
        lambda c, n, r_: (r_.choice((EARTH, EARTH_DK, EARTH_LT, EARTH)) if (n.z < 0.86 or (ridge(c.x, c.y) > 0.05 and hm(c.x, c.y) > 1.5))
                          else r_.choice((GRASS2, GRASS, DIKE, '#96a062', EARTH_LT))), seed=9, jit=0.3)
LEV.build('mn_knoll')

# ---- Fort San Antonio Abad on the shore (M3): an angular little work, mossy, a garita on its seaward corner
FT = MB()
FH = 9.5
FTR = [Vector((FX - 30, FY - 6)), Vector((FX, FY - 26)), Vector((FX + 34, FY - 14)), Vector((FX + 34, FY + 26)), Vector((FX - 30, FY + 26))]
FEDGES = rampart(FT, FTR, (FX, FY + 4), FH, seed=21, fine=(0, 1, 2, 3, 4) if CAMN == 'm3' else (), emb=7.5, emb_w=1.5, moss=0.62, stains=0.6,
                 frow=0.55, fblk=(0.8, 2.1), walk=9.0, parapet=1.25)
FT.poly([(*FTR[0], FH), (*FTR[1], FH), (*FTR[2], FH), (*FTR[3], FH), (*FTR[4], FH)], [(4, 3, 2, 1, 0)], FLOOR)
garita(FT, FTR[0] + (FTR[0] - Vector((FX, FY + 4))).normalized() * 0.5, FH, 1.0)
FT.box(FX - 8, FY + 2, FH, FX + 16, FY + 14, FH + 3.2, PLASTER[1])                               # the old barrack on the terreplein
hip_r(FT, (FX + 4, FY + 8), 12, 6, FH + 3.2, 2.2, 0, TILE_DK)
FGUNS = []
fa_, fb_, fo_ = FEDGES[4]                                       # the west face (toward the bay): three old guns in the embrasures
for k in range(3):
    q = fa_.lerp(fb_, (k + 0.5) / 4.0) - fo_ * 1.9
    FGUNS.append(cannon(FT, (q.x, q.y, FH - 0.05), math.degrees(math.atan2(fo_.y, fo_.x)), s=1.0))
fa_, fb_, fo_ = FEDGES[0]                                       # and two on the south-west face (they show in M3)
for k in range(2):
    q = fa_.lerp(fb_, (k + 1.5) / 4.0) - fo_ * 1.9
    cannon(FT, (q.x, q.y, FH - 0.05), math.degrees(math.atan2(fo_.y, fo_.x)), s=1.0)
FFLAG = Vector((FX - 8, FY + 2, FH + 3.2))
FT.cyl(FFLAG, FFLAG + Vector((0, 0, 9.5)), 0.12, 0.08, '#e8e2d2', n=6)
FT.build('mn_fort')
cflag('flag_es_fort', FFLAG + Vector((0, 0, 9.4)), 5.4, 3.6, spain_c, 35.0, amp=0.07, speed=0.1)
# the beach by the fort: wet flats running out, rain pools
BCH = MB()
for yy in range(int(FY - 420), int(FY + 320), 20):
    bulge = 95.0 * max(0.0, 1 - abs(yy + 10 - (FY - 110)) / 190.0) ** 0.8
    BCH.poly([(shore_x(yy) - 6 - bulge, yy, 0.015), (shore_x(yy) + 60, yy, 0.015), (shore_x(yy + 20) + 60, yy + 20, 0.015),
              (shore_x(yy + 20) - 6 - 95.0 * max(0.0, 1 - abs(yy + 30 - (FY - 110)) / 190.0) ** 0.8, yy + 20, 0.015)], [(0, 1, 2, 3)], SAND_WET)
    BCH.poly([(shore_x(yy) + 8, yy, 0.02), (shore_x(yy) + 60, yy, 0.02), (shore_x(yy + 20) + 60, yy + 20, 0.02), (shore_x(yy + 20) + 8, yy + 20, 0.02)], [(0, 1, 2, 3)], SAND)
for k in range(150):
    y = r2.uniform(FY - 300, FY + 60)
    x = shore_x(y) + r2.uniform(-90, 40)
    r = r2.uniform(1.2, 7) * (2.0 if k < 12 else 1.0)
    a0 = r2.uniform(0, 6.28)
    BCH.poly([(x + math.cos(a0 + 6.283 * i / 8) * r * r2.uniform(0.6, 1.4), y + math.sin(a0 + 6.283 * i / 8) * r * r2.uniform(0.3, 0.7), 0.03 + 0.001 * (k % 5))
              for i in range(8)], [tuple(range(8))], r2.choice(('#b9c9c8', '#a7bbba', '#9db4b4', '#bfae88', '#a3916c')))
BCH.build('mn_beach')

# ---- the American squadron on the bay
SHIPS = []


def squadron(specs):
    for k, (x, y, L_, yw, nf) in enumerate(specs):
        if x > shore_x(y) - 60:
            print('CH3 WARNING: ship on land', k, round(x), round(y), flush=True)
        ob, info = cruiser(f'mn_ship{len(SHIPS)}', x, y, L_, yw, nf, flag=L_ > 0)
        SHIPS.append(info)


smk = FXG['soft_mat']('smoke', '#e9e3d8', '#a8a197', alpha=0.24, shadows=False)
smk_dk = FXG['soft_mat']('smoke_dk', '#cfc8bc', '#8c867e', alpha=0.42, shadows=False)


def ship_smoke(info, k, scale=1.0, wind_=(70, 30, 0)):
    for j, st in enumerate(info['stacks']):
        pl = FXG['Plume'](f'wsmoke{k}_{j}', st, smk_dk, n=7, r0=1.6 * scale, r1=11 * scale, rise=38 * scale, drift=tuple(v * scale for v in wind_), life=13.0, seed=40 + k * 3 + j)
        pl.key(KF, [30.0 + TQ[f] for f in KF])
        if info['ob'].animation_data:
            for ob, *_ in pl.puffs:
                ob.parent = info['ob']
                ob.matrix_parent_inverse = (Matrix.Translation((info['pos'].x, info['pos'].y, 0)) @ Matrix.Rotation(math.radians(info['yaw']), 4, 'Z')).inverted()


def cook_smoke(name, x, y, z=0.4, s=1.0, seed=0):
    pl = FXG['Plume'](name, (x, y, z), smk, n=10, r0=0.22 * s, r1=1.7 * s, rise=20 * s, drift=(8 * s * WIND[0], 8 * s * WIND[1], 0), life=11.0, seed=seed, sub=2)
    pl.key(KF, [30.0 + TQ[f] for f in KF])


# ---- clouds: wet-season cumulus
cm = FXG['soft_mat']('cloud', '#f8f0e0', '#b0b4b6', shadows=False)
SHOTS, FOCUS, FSTOP = {}, {}, {}
flag_yaw = -50.0 if CAMN == 'm2' else 35.0                      # the flags fly downwind: the sea breeze off the bay
WIND = (math.cos(math.radians(flag_yaw)), math.sin(math.radians(flag_yaw)))
CAMPT = None

# =============================================================================================== the shots
if CAMN == 'm1':
    # ---- M1, outside: from the knoll's breastwork down the line of trench and the road to the walled city
    A = Vector((3.0, 0.0, KH + 1.55))
    CAMPT = A
    city_aim = Vector((C.x, C.y - 20.0, 0.0))
    SHOTS['m1'] = [(0.0, tuple(A), tuple(city_aim + Vector((0, 0, -64))), 85.0),
                   (BT['trapped'], tuple(A + Vector((-0.4, 0, 0.56))), tuple(city_aim + Vector((0, 0, -50))), 85.0),
                   (BT['len'], tuple(A + Vector((-0.52, 0, 0.7))), tuple(city_aim + Vector((0, 0, -47))), 85.0)]
    FOCUS['m1'] = [(0.0, 3.9), (0.7, 3.9), (3.0, 900.0)]
    FSTOP['m1'] = 5.6
    LOOK = ((-0.72, 0.38, -0.58), 3.6, (1.0, 0.9, 0.72), 4.0, '#8fb0c8', '#efe2c4', (150.0, 3200.0, 0.5), '#e9dfc9', '#a8b6c4', 0.9)
    squadron([(C.x - 900, C.y + 215, 105, 12, 2), (C.x - 1450, C.y + 330, 95, 5, 3), (C.x - 1250, C.y - 470, 100, 15, 2), (C.x - 2100, C.y + 150, 90, 8, 1)])
    for k, s_ in enumerate(SHIPS):
        ship_smoke(s_, k)
    # the foreground: two soldiers behind the parapet, gabions and leaning rifles on the crest
    for nm, (x, y, cell, fl) in (('sol_a', (-0.9, 0.56, 's180', False)), ('sol_b', (-0.95, -0.58, 's150', True))):
        stander(nm, 'phsol98', x, y, -90.0, z=KH - 0.42)
        life(nm, roll=(0.5, 6.5, 1.0 if fl else 0.0), cell=cell, flip=fl)
    for k, (gx_, gy_) in enumerate(((-1.75, 1.75), (-1.7, 2.6), (-1.95, -1.9), (-1.55, -2.75), (-2.0, 4.4), (-2.6, -6.5), (-1.8, 7.5), (-2.3, 12.0), (-3.6, -10.5))):
        gabion(BASK, gx_, gy_, KH + ridge(gx_, gy_) - 0.1, seed=k)
    rifle(PROPS, (-1.2, 1.15, KH + 0.25), (-1.72, 1.2, KH + 1.45))
    rifle(PROPS, (-1.15, -1.25, KH + 0.25), (-1.7, -1.35, KH + 1.45))
    # the line below: soldiers at the breastwork (most watch the city), a cooking fire, stacked rifles, a shelter, the flag
    m1n = 0
    spots = [(2, 0.25), (2, 0.5), (2, 0.72), (2, 0.9), (3, 0.12), (3, 0.3), (3, 0.47), (3, 0.62), (3, 0.8), (3, 0.95), (4, 0.15), (4, 0.33), (4, 0.5),
             (4, 0.7), (4, 0.9), (5, 0.2), (5, 0.45), (5, 0.7), (6, 0.1), (6, 0.35), (6, 0.6), (6, 0.85), (7, 0.2), (7, 0.5), (7, 0.8)]
    for seg, t in spots:
        a_, b_ = Vector(NEAR[seg]), Vector(NEAR[seg + 1])
        p = a_.lerp(b_, t)
        d = (b_ - a_).normalized()
        n_ = Vector((-d.y, d.x))
        if n_.dot(CEN2 - p) < 0:
            n_ = -n_
        back = r2.uniform(1.5, 2.3) if r2.random() < 0.75 else r2.uniform(3.5, 7.0)
        p = p - n_ * back + d * r2.uniform(-0.6, 0.6)
        if abs(p.y - road_y(p.x)) < 7.0:
            continue
        hd = math.degrees(math.atan2(n_.y, n_.x)) + r2.uniform(-25, 25) if back < 3 else r2.uniform(0, 360)
        u = r2.random()
        if u < 0.12:
            fig(f'sc_line{m1n}', 'c_phsol98', p.x, p.y, 0.08, hd, A, cell=r2.choice(('ea3', 'ea6')), flip=r2.random() < 0.5)
        else:
            fig(f'sc_line{m1n}', 'c_phsol98', p.x, p.y, 0.08, hd, A)
        m1n += 1
    FLG = MB()
    pole_flag(FLG, 'flag_ph_a', -92.0, -11.5, 0.0, 6.5, 3.4, 1.7, ph_c, flag_yaw, amp=0.09, speed=0.11)
    pole_flag(FLG, 'flag_ph_b', -236.0, 10.5, 0.0, 6.5, 3.4, 1.7, ph_c, flag_yaw, amp=0.09, speed=0.1)
    pole_flag(FLG, 'flag_ph_c', -520.0, -62.0, 0.0, 8.0, 5.0, 2.5, ph_c, flag_yaw, amp=0.09, speed=0.09)
    FLG.build('mn_flagpoles')
    for k, (x, y, s_) in enumerate(((-84.0, -15.5, 1.0), (-178.0, 3.0, 1.1), (-300.0, 3.0, 1.3), (-470.0, -58.0, 1.8), (-640.0, -95.0, 2.2), (-800.0, -150.0, 2.6),
                                    (C.x + 430, C.y - 215, 2.6), (C.x + 505, C.y + 70, 2.6))):
        cook_smoke(f'cook{k}', x, y, s=s_, seed=70 + k)
    for k, (x, y) in enumerate(((-84.0, -15.5), (-178.0, 3.0), (-128.0, 9.0))):
        campfire(PROPS, x, y)
    for k, (x, y) in enumerate(((-70.0, -14.5), (-121.0, -5.5), (-160.0, 1.0), (-112.0, 10.0), (-142.0, 13.0))):
        rifle_stack(PROPS, x, y, k)
    for k, (x, y, yw) in enumerate(((-108.0, -17.0, 20.0), (-140.0, -9.5, 35.0), (-120.0, 14.0, -10.0), (-150.0, 17.5, 5.0), (-98.0, 6.0, 15.0), (-171.0, 15.0, 0.0))):
        shelter(PROPS, x, y, yw, seed=k)
    cart(PROPS, -134.0, 19.5, 200.0)
    cart(PROPS, -88.0, 13.0, 160.0)
    for k in range(16):
        x = r2.uniform(-190, -70)
        banana(PT, PF_, x, road_y(x) - r2.uniform(7.5, 9.0) - 0.0, seed=700 + k)
    for k, (x, y) in enumerate(((-104.0, 8.0), (-116.0, 6.5), (-126.0, 12.5), (-137.0, 8.0), (-146.0, 14.5), (-155.0, 11.0), (-93.0, 2.0), (-164.0, 12.0), (-110.0, 15.0))):
        fig(f'sc_camp{k}', 'c_phsol98', x, y, 0.08, r2.uniform(0, 360), A)
    TF = MB()
    tufts(TF, -70, 6, -40, 40, 380, seed=3, zf=lambda x, y: hm(x, y) + ridge(x, y) * min(1.0, hm(x, y) / 1.5), ok=lambda x, y: x < -3.5 and line_d((x, y), NEAR) > 3.0, s=1.0)
    tufts(TF, -200, -60, -30, 26, 520, seed=4, ok=lambda x, y: 3.0 < line_d((x, y), NEAR) < 16 or (road_y(x) - 16 < y < road_y(x) - 8.5), s=1.0)
    TF.build('mn_tufts')
    RK = Lumps()
    for k in range(40):
        x, y = r2.uniform(-40, -4), r2.uniform(-30, 30)
        RK.add((x, y, hm(x, y) + 0.05), 1.0, (r2.uniform(0.2, 0.6), r2.uniform(0.2, 0.5), r2.uniform(0.12, 0.3)), seed=k, sub=1, jit=0.3)
    RK.build('mn_rocks', '#8f8672')
    # (round 2) the near crest under the lens: the dug earth broken into clods and sods, grass coming back
    # (it was a flat tan slab at the bottom of the first frame
    zc = lambda x, y: hm(x, y) + ridge(x, y) * min(1.0, hm(x, y) / 1.5)
    rc = random.Random(4411)
    for k in range(150):
        x, y = rc.uniform(-3.4, 0.6), rc.uniform(-7.0, 7.0)
        big = rc.random() < 0.25
        r_ = rc.uniform(0.06, 0.12) if big else rc.uniform(0.025, 0.06)
        CLOD[k % 3 == 0].add((x, y, zc(x, y) + r_ * 0.2), r_, (rc.uniform(0.9, 1.6), rc.uniform(0.8, 1.3), rc.uniform(0.45, 0.7)), seed=900 + k, sub=1, jit=0.3)
    TF2 = MB()
    tufts(TF2, -3.5, 0.6, -8, 8, 170, seed=41, zf=zc, ok=lambda x, y: x < -1.7 or abs(y) > 3.2, s=0.45)
    TF2.build('mn_tufts_crest')
    # two men on the move (walk kits that alternate legs): one along a dike across the lens, one up the line
    walker('m1_walk_a', 'phsol98', [(-96.0, -34.0), (-93.0, -16.0), (-91.0, -13.0)], 0.6, 1.15, phase=1.5, z=0.08)
    life('m1_walk_a', roll=False, breath=(0.0, 4.0, 0.0))
    walker('m1_walk_b', 'phsol98', [(-58.0, -14.5), (-98.0, -10.6), (-146.0, 2.0)], 0.0, 1.1, phase=3.0, z=0.08)
    life('m1_walk_b', roll=False, breath=(0.0, 4.0, 0.0))
    FXG['bank']('cloudbank', (C.x - 9000, 0, 800), 30000, cm, seed=3, n=9, height=700)
    for k in range(9):
        FXG['cloud'](f'cloud{k}', (C.x - r2.uniform(2500, 6000), r2.uniform(-2600, 2600), r2.uniform(1100, 1900)), r2.uniform(900, 1700), r2.uniform(240, 420), cm, seed=20 + k)
    for k in range(7):
        L['flyer'](f'egret{k}', (-150 - k * 9, -70 + k * 8, 5 + k * 0.6), (-330 - k * 8, 110 + k * 6, 10 + k), 0.4 + 0.45 * k, 9.5 + 0.4 * k,
                   col='#f3f0e8', span=1.1, flap=0.8, rate=2.2)

elif CAMN == 'm4':
    # ---- M4, the white flag: from a forward sap of the Filipino line, 165 m off the east bastion, 135 mm
    EB = BAST[2]
    tip3 = Vector((*EB['tip'], 0))
    odir = Vector((EB['out'].x, EB['out'].y, 0))
    sdir = Vector((EB['side'].x, EB['side'].y, 0))
    A = tip3 + odir * 165.0 + sdir * 14.0 + Vector((0, 0, 1.9))
    CAMPT = A
    WFP = Vector((*(EB['tip'] - EB['out'] * 6.5), WH))                                         # the white flag's staff, at the point
    ESP = Vector((*(EB['v'] + EB['out'] * 9.0 + EB['side'] * 7.0), WH))                        # the Spanish colours, behind it
    FS = MB()
    FS.cyl(WFP, WFP + Vector((0, 0, 12.5)), 0.17, 0.11, '#e8e2d2', n=6)
    FS.cyl(WFP + Vector((0, 0, 12.5)), WFP + Vector((0, 0, 12.75)), 0.22, 0.22, '#c9a64a', n=6)
    FS.cyl(ESP, ESP + Vector((0, 0, 17.0)), 0.22, 0.14, '#e8e2d2', n=6)
    FS.cyl(ESP + Vector((0, 0, 17.0)), ESP + Vector((0, 0, 17.3)), 0.28, 0.28, '#c9a64a', n=6)
    for k in range(2):                                          # two old guns in the bastion's embrasures
        a_, b_, o_ = EDGES[6 + k]
        ne = max(1, int((b_ - a_).length / 10.0))
        q = a_.lerp(b_, (1.5 if k == 0 else ne - 1.5) / ne) - o_ * 1.9
        cannon(FS, (q.x, q.y, WH - 0.05), math.degrees(math.atan2(o_.y, o_.x)))
    # the forward sap in the foreground: a crest of earth and gabions along the bottom of the frame, soft
    view = (Vector((tip3.x, tip3.y, 15.0)) - A).normalized()
    v2 = Vector((view.x, view.y, 0)).normalized()
    lft = Vector((-v2.y, v2.x, 0))
    c0 = A + v2 * 4.6
    parapet([tuple((c0 + lft * 9).to_2d()), tuple((c0 - lft * 9).to_2d())], tuple((A + v2 * 50).to_2d()), h=1.72, w=2.6, seed=44, baskets=0.0, ditch=False)
    for k, o in enumerate((-0.95, -0.52, 0.62, 0.98)):
        q = c0 + lft * o + v2 * 0.25
        gabion(BASK, q.x, q.y, 1.5, r=0.2, h=0.4 + 0.04 * (k % 2), seed=k)
    FS.build('mn_flagstaffs')
    FLG = MB()
    fp = A + v2 * 46.0 + lft * 3.3
    pole_flag(FLG, 'flag_ph_fg', fp.x, fp.y, 0.0, 6.6, 2.5, 1.25, ph_c, flag_yaw, amp=0.1, speed=0.12, r=0.05, nx=56, ny=28)
    FLG.build('mn_flagpoles')
    n4 = 0
    for k, (f_, s_) in enumerate(((40.0, 5.6), (43.0, 1.5), (47.5, -3.5), (52.0, 4.2), (38.0, -6.0), (55.0, -1.0))):   # men of the line, watching the wall
        q = A + v2 * f_ + lft * s_
        fig(f'sc_fwd{k}', 'c_phsol98', q.x, q.y, 0.08, math.degrees(math.atan2(v2.y, v2.x)) + r2.uniform(-25, 25), A)
    parapet([tuple((A + v2 * 57 + lft * 14).to_2d()), tuple((A + v2 * 58 - lft * 2).to_2d()), tuple((A + v2 * 56 - lft * 14).to_2d())], tuple(tip3.to_2d()),
            h=1.3, w=2.4, seed=45, baskets=0.4)
    cflag('flag_es_east', ESP + Vector((0, 0, 16.9)), 7.4, 4.9, spain_c, flag_yaw, amp=0.06, speed=0.075, nx=30, ny=16)
    WFLAG = cflag('flag_white', (0, 0, 0), 6.6, 4.4, WHITE_C, flag_yaw, amp=0.07, speed=0.09, nx=26, ny=14, droop=0.14)
    # it is bent on behind the parapet and run up hand over hand on "raised": seven pulls, shaking out as it climbs
    t0 = BT['raised'] - 0.35
    TOPZ, LOWZ = 12.4, 1.15
    pulls = 7
    for f in range(NK):
        t = (f / FPS - t0) / 0.33
        if t <= 0:
            u = 0.0
        elif t >= pulls:
            u = 1.0
        else:
            i_ = int(t)
            u = (i_ + smoother(min(1.0, (t - i_) / 0.72))) / pulls
        open_ = smoother(min(1.0, u / 0.5))
        WFLAG.location = WFP + Vector((0, 0, LOWZ + (TOPZ - LOWZ) * u))
        WFLAG.scale = (0.1 + 0.9 * open_, 1.0, 0.22 + 0.78 * open_)
        WFLAG.keyframe_insert('location', frame=f)
        WFLAG.keyframe_insert('scale', frame=f)
    # sentries at the embrasures of the bastion and the curtain, looking out
    for e in (5, 6, 7, 8):
        a_, b_, o_ = EDGES[e]
        Le = (b_ - a_).length
        ne = max(1, int(Le / 10.0))
        for q_ in range(ne):
            if r2.random() < (0.3 if e in (6, 7) else 0.55):
                continue
            q = a_.lerp(b_, (q_ + 0.5) / ne) - o_ * 1.55
            hd = math.degrees(math.atan2(o_.y, o_.x)) + r2.uniform(-25, 25)
            fig(f'sc_sentry{n4}', 'c_spanish', q.x, q.y, WH + 0.85, hd, A)             # (on the banquette: seen from the waist up)
            n4 += 1
    q = WFP + odir * -1.2 + sdir * 2.3
    fig('sc_sentry_flag', 'c_spanish', q.x, q.y, WH + 0.85, math.degrees(math.atan2(odir.y, odir.x)) + 15, A)
    tgt = Vector((tip3.x, tip3.y, 0)) + sdir * 5.0 + Vector((0, 0, 14.8))
    d_ = (tgt - A).normalized()
    SHOTS['m4'] = [(0.0, tuple(A), tuple(tgt), 135.0), (BT['len'], tuple(A + d_ * 2.4), tuple(tgt + Vector((0, 0, 0.9))), 135.0)]
    FOCUS['m4'] = [(0.0, 165.0)]
    FSTOP['m4'] = 8.0
    LOOK = ((-0.7, 0.42, -0.58), 3.3, (1.0, 0.94, 0.84), 6.0, '#6f8698', '#b9c0c0', (100.0, 1500.0, 0.55), '#c3c9c8', '#aab6c0', 1.0)
    cmd = FXG['soft_mat']('raincloud', '#d6d6d0', '#77828c', shadows=False)            # the rain going off: a slate bank behind the city
    FXG['bank']('cloudbank', (C.x - 2600, C.y, 60), 9000, cmd, seed=3, n=7, height=1500)
    for k in range(7):
        FXG['cloud'](f'cloud{k}', (C.x - r2.uniform(900, 2400), C.y + r2.uniform(-1200, 1200), r2.uniform(250, 700)), r2.uniform(700, 1300), r2.uniform(260, 420), cmd, seed=20 + k)
    L['flyer']('bird0', (tip3.x - 30, tip3.y - 40, 24), (tip3.x + 10, tip3.y + 50, 28), 0.2, 4.6, col='#3a3532', span=1.1, flap=0.8, rate=2.6)
    L['flyer']('bird1', (tip3.x - 60, tip3.y + 30, 30), (tip3.x - 20, tip3.y - 45, 27), 2.8, 7.0, col='#3a3532', span=1.0, flap=0.8, rate=2.9)

elif CAMN == 'm2':
    # ---- M2, the wall: on the south-west bastion over two sentries' shoulders; the Filipino line on the land (left),
    # the American ships on the bay (right); the arc ends on the colours
    SB = BAST[4]
    e1 = (SB['tip'] - SB['l']).normalized()                     # along the bastion's south face, toward the point
    a_, b_, o_ = EDGES[12]
    n1 = o_.to_2d()                                             # out over the land
    P3 = lambda p, z=WH: Vector((p.x, p.y, z))
    E3 = lambda v: Vector((v.x, v.y, 0))
    A2 = P3(SB['l'] + e1 * 17.6 - n1 * 1.75)
    B2 = P3(SB['l'] + e1 * 22.4 - n1 * 1.9)
    mid = (A2 + B2) / 2 + Vector((0, 0, 1.5))
    R0 = P3(SB['l'] + e1 * 19.6 - n1 * 6.8, WH + 2.45)
    CAMPT = R0
    rel = R0 - mid
    orb = lambda deg: mid + Matrix.Rotation(math.radians(-deg), 3, 'Z') @ rel
    FLAGP = P3(SB['tip'] - SB['out'] * 6.0)
    FS = MB()
    FS.cyl(FLAGP, FLAGP + Vector((0, 0, 5.7)), 0.08, 0.055, '#e8e2d2', n=8)
    FS.cyl(FLAGP + Vector((0, 0, 5.7)), FLAGP + Vector((0, 0, 5.88)), 0.12, 0.12, '#c9a64a', n=8)
    FS.obox((FLAGP.x, FLAGP.y, WH + 0.2), (0.45, 0.45, 0.2), 0, STONE)
    Lf = (SB['tip'] - SB['l']).length
    nemb = max(1, int(Lf / 10.0))
    emb_s = lambda q: (q + 0.5) * Lf / nemb                     # the south face's embrasures, metres from the shoulder
    gq = P3(SB['l'] + e1 * emb_s(0) - n1 * 2.0, WH - 0.05)       # a gun at the embrasure left of the sentries, another beyond them
    cannon(FS, gq, math.degrees(math.atan2(n1.y, n1.x)))
    gq2 = P3(SB['l'] + e1 * emb_s(2) - n1 * 2.0, WH - 0.05)
    cannon(FS, gq2, math.degrees(math.atan2(n1.y, n1.x)))
    BL = Lumps()                                                # a pile of shot beside the gun
    bq_ = P3(SB['l'] + e1 * (emb_s(0) + 2.0) - n1 * 2.3)
    for i_, (bx_, by_, bz_) in enumerate(((0, 0, 0), (0.24, 0, 0), (0.12, 0.21, 0), (0.48, 0, 0), (0.36, 0.21, 0), (0.24, 0.42, 0), (0.12, 0.07, 0.19), (0.36, 0.07, 0.19),
                                          (0.24, 0.28, 0.19), (0.24, 0.14, 0.38))):
        BL.add((bq_.x + bx_, bq_.y + by_, WH + 0.12 + bz_), 0.12, seed=i_, sub=1, jit=0.0)
    BL.build('mn_shot', IRON)
    for k in range(160):                                        # the platform's paving: worn flags, moss in the joints
        q = SB['v'] + SB['out'] * r2.uniform(-8, 31) + SB['side'] * r2.uniform(-22, 22)
        s_ = r2.uniform(0.5, 1.2)
        FS.obox((q.x, q.y, WH + 0.012), (s_, s_ * r2.uniform(0.5, 0.9), 0.012), math.degrees(math.atan2(e1.y, e1.x)), r2.choice(('#a89e86', '#bdb298', '#9d937c', '#a39a86', MOSSES[2])))
    FS.build('mn_bastion_things')
    cflag('flag_es_m2', FLAGP + Vector((0, 0, 5.65)), 3.5, 2.3, spain_c, flag_yaw, amp=0.075, speed=0.11, nx=40, ny=20)
    # the sentries: A square on to the land, B turned toward the bay, C by the colours with his back to it all
    lookL = A2 + E3(n1) * 300
    stander('sentry_a', 'spanish', A2.x, A2.y, face_to(A2.x, A2.y, lookL.x, lookL.y), z=WH)
    life('sentry_a', roll=(0.5, 7.0, 0.3), cell='tb2', flip=False)
    stander('sentry_b', 'spanish', B2.x, B2.y, face_to(B2.x, B2.y, B2.x - 300, B2.y - 300), z=WH)
    life('sentry_b', roll=(0.6, 5.5, 2.0), cell='tb1', flip=False)
    C2 = P3(FLAGP.to_2d() + SB['side'] * 3.4 + SB['out'] * 1.4)
    stander('sentry_c', 'spanish', C2.x, C2.y, face_to(C2.x, C2.y, R0.x, R0.y), z=WH)
    life('sentry_c', roll=(0.35, 8.0, 1.0), cell='pa3', flip=False)
    # the Filipino line 130 m off across the cleared ground: men at the breastwork, flags, fires, shelters
    n2 = 0
    for seg in range(len(RING_S) - 1):
        a_, b_ = Vector(RING_S[seg]), Vector(RING_S[seg + 1])
        for q in range(r2.randint(3, 5)):
            p = a_.lerp(b_, r2.random()) + Vector((0, -1)) * (r2.uniform(1.8, 2.8) if r2.random() < 0.65 else r2.uniform(4.0, 14.0))
            if p.x < shore_x(p.y) + 8:
                continue
            hd = 90 + r2.uniform(-35, 35) if r2.random() < 0.7 else r2.uniform(0, 360)
            if r2.random() < 0.15:
                fig(f'sc_ring{n2}', 'c_phsol98', p.x, p.y, 0.08, hd, R0, cell=r2.choice(('ea3', 'ea6')), flip=r2.random() < 0.5)
            else:
                fig(f'sc_ring{n2}', 'c_phsol98', p.x, p.y, 0.08, hd, R0)
            n2 += 1
    FLG = MB()
    for k, seg in enumerate((1, 4, 7, 10, 13)):
        fx_, fy_ = RING_S[seg]
        pole_flag(FLG, f'flag_ph_{k}', fx_ + 4, fy_ - 2.5, 0.0, 8.0, 5.0, 2.5, ph_c, flag_yaw, amp=0.09, speed=0.1, r=0.07)
        cook_smoke(f'cook{k}', fx_ + 16, fy_ - 8, s=1.5, seed=70 + k)
        campfire(FLG, fx_ + 16, fy_ - 8)
        rifle_stack(FLG, fx_ - 6, fy_ - 6, k)
    for k in range(9):                                          # lean-to shelters behind the line
        x, y = C.x - 225 + k * 50 + r2.uniform(-8, 8), C.y - 284 - 0.3 * (k * 1.7) ** 2 - r2.uniform(0, 8)
        shelter(FLG, x, y, r2.uniform(-15, 15) + 180, s=1.5, seed=k)
    cart(FLG, C.x - 150, C.y - 290, 30)
    cart(FLG, C.x + 10, C.y - 300, 170)
    FLG.build('mn_flagpoles')
    GRD = MB()                                                  # the cleared ground under the walls: garden plots, paths, tufts
    okg = lambda x, y: x > shore_x(y) + 40 and line_d((x, y), RING_S) > 8 and not in_city((x, y), -1) and line_d((x, y), TRACE + [TRACE[0]]) > 46
    for k in range(260):
        x, y = C.x + r2.uniform(-245, 320), C.y - r2.uniform(190, 258)
        if not okg(x, y):
            continue
        w_, d__ = r2.uniform(5, 16), r2.uniform(3, 9)
        col = r2.choice((GRASS2, DIKE, '#96a062', '#a0a468', '#84964f', RICE, RICE2, '#9db266', EARTH_LT))
        GRD.obox((x, y, 0.03 + 0.002 * (k % 9)), (w_, d__, 0.03), r2.choice((4, 4, 94, 12)), col)
    for (x0, y0, x1, y1) in ((C.x - 120, C.y - 200, C.x - 150, C.y - 256), (C.x + 60, C.y - 215, C.x + 50, C.y - 262), (C.x - 240, C.y - 226, C.x + 320, C.y - 240)):
        dd = Vector((x1 - x0, y1 - y0)).normalized()
        nn = Vector((-dd.y, dd.x)) * 1.6
        GRD.poly([(x0 - nn.x, y0 - nn.y, 0.09), (x1 - nn.x, y1 - nn.y, 0.09), (x1 + nn.x, y1 + nn.y, 0.09), (x0 + nn.x, y0 + nn.y, 0.09)], [(0, 1, 2, 3)], EARTH_LT)
    tufts(GRD, C.x - 240, C.x + 300, C.y - 258, C.y - 195, 700, seed=8, ok=okg, s=1.4)
    GRD.build('mn_cleared_ground')
    for k in range(26):
        x, y = C.x + r2.uniform(-235, 320), C.y - r2.uniform(200, 252)
        if okg(x, y) and line_d((x, y), RING_S) > 16:
            (tree(x, y, r2.uniform(5, 8), seed=300 + k) if k % 3 else banana(PT, PF_, x, y, seed=300 + k))
    # the ships off the walls: one steaming slowly, the others at anchor; bancas on the beach
    v_end = (FLAGP - R0).to_2d().normalized()
    rgt = Vector((v_end.y, -v_end.x))
    sp = []
    for (f_, r_, L_, yw, nf) in ((560.0, 60.0, 104.0, 80.0, 2), (900.0, -210.0, 95.0, 70.0, 3), (760.0, 330.0, 100.0, 85.0, 2), (1500.0, 120.0, 90.0, 75.0, 1), (1250.0, -520.0, 96.0, 60.0, 2)):
        q = R0.to_2d() + v_end * f_ + rgt * r_
        sp.append((q.x, q.y, L_, yw, nf))
    squadron(sp)
    mover = SHIPS[0]['ob']
    for f in (0, NK - 1):
        mover.location = (SHIPS[0]['pos'].x + math.cos(math.radians(80)) * 1.8 * f / FPS, SHIPS[0]['pos'].y + math.sin(math.radians(80)) * 1.8 * f / FPS, 0)
        mover.keyframe_insert('location', frame=f)
    for fc in mover.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    for k, s_ in enumerate(SHIPS):
        ship_smoke(s_, k, scale=0.8, wind_=(70 * WIND[0], 70 * WIND[1], 0))
    BT_ = MB()
    for k in range(7):
        y = C.y - 150 - k * 22
        BT_.obox((shore_x(y) + 6 + r2.uniform(0, 7), y, 0.3), (3.2, 0.5, 0.28), r2.uniform(60, 120), JUNK_DK)
    BT_.build('mn_bancas')
    land = mid + E3(n1) * 200 + E3(e1) * -52 + Vector((0, 0, -27))
    land2 = mid + E3(n1) * 200 + E3(e1) * 6 + Vector((0, 0, -27))
    bay_flag = FLAGP + Vector((0, 0, 3.2)) - E3(rgt) * 1.3
    SHOTS['m2'] = [(0.0, tuple(orb(0)), tuple(land), 50.0), (BT['filipinos'], tuple(orb(-2.0)), tuple(land2), 50.0),
                   (BT['honor'], tuple(orb(-15)), tuple(bay_flag), 50.0), (BT['len'], tuple(orb(-16.5)), tuple(bay_flag + Vector((0, 0, 0.1))), 50.0)]
    FOCUS['m2'] = [(0.0, 90.0), (BT['honor'] - 2.5, 90.0), (BT['honor'], 34.0)]
    FSTOP['m2'] = 5.6
    LOOK = ((-0.28, -0.5, -0.82), 3.9, (1.0, 0.9, 0.72), 3.0, '#86aac8', '#ecdcba', (120.0, 3000.0, 0.5), '#e6dccb', '#a4b4c6', 0.85)
    FXG['bank']('cloudbank_s', (C.x, C.y - 9000, 700), 30000, cm, seed=3, n=9, height=800)
    FXG['bank']('cloudbank_w', (C.x - 9000, C.y - 2000, 700), 26000, cm, seed=6, n=8, height=900)
    for k in range(16):
        a = math.radians(r2.uniform(150, 330))
        d = r2.uniform(2500, 6000)
        FXG['cloud'](f'cloud{k}', (C.x + math.cos(a) * d, C.y + math.sin(a) * d, r2.uniform(900, 1700)), r2.uniform(800, 1600), r2.uniform(220, 420), cm, seed=20 + k)
    L['flyer']('bird0', (C.x - 100, C.y - 300, 24), (C.x - 330, C.y - 230, 30), 1.0, 9.0, col='#3a3532', span=0.9, flap=0.8, rate=2.6)
    L['flyer']('bird1', (C.x - 80, C.y - 315, 21), (C.x - 320, C.y - 255, 27), 1.5, 9.8, col='#3a3532', span=0.9, flap=0.8, rate=2.4)
    L['flyer']('gull0', (FLAGP.x - 60, FLAGP.y - 50, 20), (FLAGP.x - 10, FLAGP.y + 30, 24), 9.0, 15.3, col='#ece9e2', span=1.1, flap=0.7, rate=2.2)
    L['flyer']('gull1', (FLAGP.x - 90, FLAGP.y + 20, 17), (FLAGP.x - 30, FLAGP.y - 50, 22), 10.5, 15.3, col='#ece9e2', span=1.1, flap=0.7, rate=2.4)

elif CAMN == 'm3':
    # ---- M3, the fort: from the wet flats south-west of it; the ships' puffs, dust on the parapet, one answering puff
    A = Vector((FX - 47.0, FY - 104.0, 1.45))
    CAMPT = A
    tgt = Vector((A.x + math.sin(math.radians(9.5)) * 130, A.y + math.cos(math.radians(9.5)) * 130, 9.5))
    d_ = (tgt - A).normalized()
    SHOTS['m3'] = [(0.0, tuple(A), tuple(tgt), 50.0), (BT['len'], tuple(A + d_ * 1.6), tuple(tgt + Vector((0.8, 0, 0.25))), 50.0)]
    FOCUS['m3'] = [(0.0, Vector((FX - 20.0, FY - 12, 5.0)))]
    FSTOP['m3'] = 5.6
    LOOK = ((-0.62, 0.42, -0.64), 3.4, (1.0, 0.93, 0.8), 5.0, '#8eaac0', '#e8e0cc', (150.0, 3600.0, 0.5), '#e2ddd0', '#aab8c4', 0.95)
    bq = lambda brg, dist: (A.x + math.sin(math.radians(brg)) * dist, A.y + math.cos(math.radians(brg)) * dist)
    squadron([(*bq(-7.6, 1180), 96, 8, 2), (*bq(-3.4, 1420), 104, 14, 3), (*bq(0.4, 1080), 84, 4, 1)])
    for k, s_ in enumerate(SHIPS):
        ship_smoke(s_, k, scale=0.8, wind_=(40, 30, 0))
    # the soft foreground: two leaning palms at frame right, their fronds over the top corner
    FPT, FPF = MB(), MB()
    rg_ = Vector((d_.y, -d_.x, 0)).normalized()
    for k, (fwd, sd_, hh, ln, la) in enumerate(((9.0, 4.9, 7.4, 0.5, 172.0), (12.5, 5.4, 9.0, 0.34, 178.0), (34.0, 14.5, 11.0, 0.22, 150.0), (44.0, 17.0, 12.5, 0.15, 170.0))):
        q = A + d_ * fwd + rg_ * sd_
        palm(FPT, FPF, q.x, q.y, hh, 1990 + k, L=4.6, n=15, lean=ln, la=math.radians(la))
    fpt_ob, fpf_ob = FPT.build('mn_fg_palm_trunks'), FPF.build('mn_fg_palm_fronds')
    L['wind'](fpf_ob, L['height_w'](10.0, p=2.0), 0.55, 6.0, 3.2, axis='X', seed=31)
    L['wind'](fpf_ob, L['height_w'](10.0, p=2.0), 0.4, 5.0, 2.7, axis='Z', seed=32)
    pm = FXG['soft_mat']('gunsmoke', '#f4f0e8', '#b9b4ac', alpha=0.88, shadows=False)
    dm = FXG['soft_mat']('dust', '#efe7d4', '#c9bfa8', alpha=0.22, shadows=False)
    tf, tb_ = BT['fired'], BT['back']
    for k, s_ in enumerate(SHIPS):
        for j in range(2):
            t0 = tf - 0.5 + k * 0.5 + j * 1.9
            src = s_['guns'][j % 2] + Vector((0, 0, 1.5))
            flash(f'fl{k}{j}', src, t0, r=3.0)
            Puff(f'shipsmoke{k}{j}', src, pm, t0, 26.0, drift=(4, 2, 1), life=5.0, grow=1.5, n=5, seed=100 + k * 3 + j, rise=7)
    fa_, fb_, fo_ = FEDGES[0]
    for k, (t0, tt) in enumerate(((tf + 1.3, 0.3), (tf + 2.3, 0.72), (tf + 3.5, 0.5))):     # dust and chips off the south-west face
        q = fa_.lerp(fb_, tt) + fo_ * 0.6 + Vector((0, 0, FH * r2.uniform(0.55, 0.95)))
        Puff(f'dust{k}', q, dm, t0, 1.7, drift=(-0.8, -0.9, 0.5), life=2.6, grow=0.6, n=7, seed=200 + k, rise=1.2)
    g = FGUNS[1]
    flash('fortflash', g, tb_, r=0.6)
    Puff('fortpuff', g + Vector((-1.0, 0, 0.1)), pm, tb_, 3.4, drift=(-0.9, 0.5, 0.35), life=4.5, grow=0.9, n=4, seed=300, rise=1.0)
    for k in range(7):                                          # birds lift off the fort at the first gun
        a0 = Vector((FX + r2.uniform(-20, 20), FY + r2.uniform(-10, 20), FH + r2.uniform(2, 4)))
        L['flyer'](f'lift{k}', tuple(a0), (a0.x + r2.uniform(40, 110), a0.y - r2.uniform(10, 70), a0.z + r2.uniform(10, 24)), tf + 0.2 + 0.12 * k, tf + 5.5 + 0.3 * k,
                   col='#3a3532', span=0.8, flap=0.9, rate=3.2 + 0.2 * k)
    L['flyer']('gull0', (A.x - 30, A.y + 60, 5), (A.x + 14, A.y + 90, 9), 0.0, 4.2, col='#ece9e2', span=1.2, flap=0.7, rate=2.3)
    FG = MB()                                                   # on the flats: a banca drawn up, driftwood, stones
    bq0 = A + d_ * 17.0 - rg_ * 5.2
    Rb = Matrix.Rotation(math.radians(62.0), 3, 'Z')
    Tb = lambda a, b, c: tuple(Vector((bq0.x, bq0.y, 0)) + Rb @ Vector((a, b, c)))
    hv = []
    for i in range(9):
        s_ = i / 8
        a = -3.4 + 6.8 * s_
        w = 0.48 * math.sin(math.pi * (0.06 + 0.88 * s_)) ** 0.7
        top = 0.5 + 0.45 * abs(2 * s_ - 1) ** 2.5
        hv += [Tb(a, -w, top), Tb(a, 0, 0.05), Tb(a, w, top)]
    hf = []
    for i in range(8):
        b = i * 3
        hf += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]
    FG.poly(hv, hf, JUNK)
    for s_ in (-0.5, 0.6):
        FG.cyl(Tb(s_ * 3, -0.5, 0.75), Tb(s_ * 3, 2.3, 0.4), 0.03, 0.03, BAMBOO, n=4)
    FG.cyl(Tb(-1.6, 2.3, 0.38), Tb(2.0, 2.3, 0.38), 0.06, 0.06, BAMBOO, n=5)
    FG.cyl(Tb(-0.2, 0, 0.3), Tb(-0.2, 0, 2.6), 0.035, 0.03, STILT, n=4)
    for k in range(5):
        q = A + d_ * r2.uniform(8, 30) + rg_ * r2.uniform(-9, 3)
        FG.cyl((q.x, q.y, 0.08), (q.x + r2.uniform(-1.8, 1.8), q.y + r2.uniform(-1.2, 1.2), 0.12), 0.07, 0.04, '#8a7d6a', n=5)
    FG.build('mn_beach_things')
    RK = Lumps()
    for k in range(60):
        q = A + d_ * r2.uniform(5, 60) + rg_ * r2.uniform(-14, 12)
        RK.add((q.x, q.y, 0.03), 1.0, (r2.uniform(0.1, 0.45), r2.uniform(0.1, 0.4), r2.uniform(0.06, 0.2)), seed=k, sub=1, jit=0.3)
    RK.build('mn_beach_stones', '#8f8672')
    PL_ = MB()                                                  # rain pools on the flats in front of the lens (the sky lies in them)
    for k, (fwd, sd_, r) in enumerate(((7.0, -1.8, 2.6), (11.0, 1.5, 1.6), (16.0, -0.5, 3.4), (24.0, 2.5, 4.5), (30.0, -7.0, 5.0), (40.0, 0.0, 6.0), (52.0, -8.0, 7.0), (9.0, -5.0, 1.8))):
        q = A + d_ * fwd + rg_ * sd_
        a0 = r2.uniform(0, 6.28)
        for j, (rs, col) in enumerate(((1.0, SAND_WET), (0.82, '#a9c0c4'), (0.5, '#c4d4d2'))):
            PL_.poly([(q.x + math.cos(a0 + 6.283 * i / 9) * r * rs * (0.8 + 0.3 * math.sin(i * 2.3 + k)), q.y + math.sin(a0 + 6.283 * i / 9) * r * rs * 0.7 * (0.8 + 0.3 * math.cos(i * 1.7 + k)),
                       0.04 + 0.004 * j) for i in range(9)], [tuple(range(9))], col)
    PL_.build('mn_pools')
    WV = MB()                                                   # small waves running up the flats: light bars that slide in
    for k in range(26):
        y = FY - 300 + k * 11.5
        x = shore_x(y) - 9 - 95.0 * max(0.0, 1 - abs(y - (FY - 110)) / 190.0) ** 0.8
        WV.poly([(x - 2.2, y, 0.022), (x - 2.2, y + 9.5, 0.022), (x - 0.4, y + 8.5, 0.022), (x - 0.2, y + 1.0, 0.022)], [(0, 1, 2, 3)], FOAM)
    wv_ob = WV.build('mn_wavelets')
    for f in KF:
        wv_ob.location = (1.6 * math.sin(TQ[f] * 0.9), 0, 0)
        wv_ob.keyframe_insert('location', frame=f)
    _const(wv_ob)
    FXG['bank']('cloudbank', (C.x - 3000, C.y + 9000, 600), 30000, cm, seed=3, n=9, height=900)
    for k in range(12):
        FXG['cloud'](f'cloud{k}', (A.x + r2.uniform(-3500, 3500), A.y + r2.uniform(2500, 7000), r2.uniform(900, 1900)), r2.uniform(900, 1800), r2.uniform(260, 460), cm, seed=20 + k)

elif CAMN == 'm5':
    # ---- M5, the road in: the American column goes up the causeway to the city; the Filipino line stands and watches
    A = Vector((-257.6, 8.6, 2.05))
    CAMPT = A
    tgt = Vector((-307.0, road_y(-307.0) + 0.5, 1.45))
    d_ = (tgt - A).normalized()
    SHOTS['m5'] = [(0.0, tuple(A), tuple(tgt), 40.0), (BT['len'], tuple(A + d_ * 0.45), tuple(tgt + Vector((0, -0.8, -0.05))), 40.0)]
    lf_ = Vector((-d_.y, d_.x, 0)).normalized()
    SOLM5 = A + Vector((d_.x, d_.y, 0)) * 3.35 + lf_ * 0.5
    SOLM5.z = 1.0
    parapet([(-261.4, 12.6), (SOLM5.x, SOLM5.y), (SOLM5.x + 0.5, SOLM5.y - 3.5)], (-400.0, 0.0), h=1.0, w=3.4, seed=12, baskets=0.0, ditch=False)   # (the traverse he stands on)
    stander('sol_m5', 'phsol98', SOLM5.x, SOLM5.y, face_to(SOLM5.x, SOLM5.y, -290.0, road_y(-290.0)), z=SOLM5.z)
    life('sol_m5', roll=(0.3, 7.0, 0.5), cell='s150', flip=False)
    col_c = Vector((-281.0, road_y(-281.0), 1.6))
    FOCUS['m5'] = [(0.0, col_c), (BT['stay_out'] - 0.6, col_c), (BT['stay_out'] + 0.8, SOLM5 + Vector((0, 0, 1.4)))]
    FSTOP['m5'] = 2.8
    LOOK = ((0.5, 0.58, -0.62), 3.9, (1.0, 0.87, 0.66), 3.0, '#84a8c8', '#eedcb8', (120.0, 3000.0, 0.5), '#e8dac4', '#a4b4c8', 0.85)
    # the column: route step in twos, the legs alternating (us_vol99's kits), every man on his own beat
    nW = 0
    HEAD = -296.0
    for row in range(31):
        for file_ in (0, 1):
            x0 = HEAD + row * 1.95 + r2.uniform(-0.2, 0.2)
            off = (file_ - 0.5) * 1.5 + r2.uniform(-0.12, 0.12) + 0.6
            path = [(x, road_y(x) + off) for x in (x0, x0 - 30.0, x0 - 60.0)]
            walker(f'inf{nW}', 'us_vol99', path, 0.0, 1.32, phase=r2.uniform(0, 6), z=ROADZ)
            life(f'inf{nW}', roll=False, breath=(0.0, 4.0, 0.0))
            nW += 1
    x0 = HEAD - 3.6                                             # the officer out in front
    walker('inf_lead', 'us_vol99', [(x, road_y(x) + 0.4) for x in (x0, x0 - 30.0, x0 - 60.0)], 0.0, 1.32, phase=2.2, z=ROADZ)
    life('inf_lead', roll=False, breath=(0.0, 4.0, 0.0))
    # American sentries posted along the road's edge, facing the line (rifles at the port)
    for k, x in enumerate((-268.5, -287.0, -312.0)):
        y = road_y(x) - 4.6
        fig(f'sc_guard{k}', 'c_us_inf', x, y, ROADZ, -90.0, A, cell='pa1', flip=False)
    # the Filipino soldiers held back: along the breastwork and the verge, watching the column go by
    held = [(-264.6, 11.7, 0.1), (-265.7, 11.9, 0.1), (-268.3, 13.2, 1.2), (-270.3, 15.0, 0.1), (-272.2, 11.6, 0.1), (-275.5, 15.1, 0.1), (-276.6, 11.8, 0.1),
            (-277.5, 11.5, 0.1), (-281.0, 14.9, 0.1), (-282.9, 13.2, 1.2), (-286.5, 11.6, 0.1), (-288.4, 14.9, 0.1), (-293.0, 11.5, 0.1), (-294.1, 11.2, 0.1),
            (-296.0, 14.6, 0.1), (-300.5, 11.2, 0.1), (-305.0, 14.2, 0.1), (-311.0, 10.6, 0.1), (-318.0, 13.6, 0.1), (-326.0, 9.9, 0.1)]
    for k, (x, y, z) in enumerate(held):
        hd = math.degrees(math.atan2(road_y(x - 6) - y, -6.0)) + r2.uniform(-30, 25)
        fig(f'sc_held{k}', 'c_phsol98', x, y, z, hd, A)
    for k, x in enumerate((-270.0, -276.5, -284.0, -291.0, -299.0, -309.0, -322.0, -340.0)):       # and across the road, facing us
        y = road_y(x) + 7.6 + r2.uniform(0, 2.5)
        fig(f'sc_far{k}', 'c_phsol98', x, y, 0.08, -90 + r2.uniform(-25, 25), A)
    FLG = MB()
    pole_flag(FLG, 'flag_ph_a', -279.2, 12.3, 0.9, 5.6, 2.6, 1.3, ph_c, flag_yaw, amp=0.09, speed=0.11, nx=56, ny=28)
    pole_flag(FLG, 'flag_ph_b', -236.0, 10.5, 0.0, 6.5, 3.4, 1.7, ph_c, flag_yaw, amp=0.09, speed=0.1)
    FLG.build('mn_flagpoles')
    for k, (x, y) in enumerate(((-266.0, 12.9), (-284.2, 12.9), (-297.5, 12.6), (-321.0, 11.6))):
        gabion(BASK, x, y, 0.95, r=0.3, h=0.45, seed=k)
    for k, (x, y, s_) in enumerate(((-352.0, 0.0, 1.2), (-470.0, -58.0, 1.8), (-640.0, -95.0, 2.2), (C.x + 430, C.y - 215, 2.6), (C.x + 505, C.y + 70, 2.6))):
        cook_smoke(f'cook{k}', x, y, s=s_, seed=70 + k)
    EB = BAST[2]                                                # the flags on the east bastion, far up the road
    WFP = Vector((*(EB['tip'] - EB['out'] * 9.0 + EB['side'] * 3.0), WH))
    ESP = Vector((*(EB['v'] + EB['out'] * 6.0 - EB['side'] * 6.0), WH))
    FS = MB()
    FS.cyl(WFP, WFP + Vector((0, 0, 15.5)), 0.2, 0.12, '#e8e2d2', n=6)
    FS.cyl(ESP, ESP + Vector((0, 0, 21.0)), 0.26, 0.15, '#e8e2d2', n=6)
    FS.build('mn_flagstaffs')
    cflag('flag_es_east', ESP + Vector((0, 0, 20.9)), 8.6, 5.7, spain_c, flag_yaw, amp=0.06, speed=0.07)
    cflag('flag_white', WFP + Vector((0, 0, 15.4)), 7.4, 4.9, WHITE_C, flag_yaw, amp=0.07, speed=0.085, droop=0.16)
    FXG['bank']('cloudbank', (C.x - 9000, 0, 800), 30000, cm, seed=3, n=9, height=700)
    for k in range(10):
        FXG['cloud'](f'cloud{k}', (C.x - r2.uniform(1500, 6000), r2.uniform(-3000, 3000), r2.uniform(1100, 1900)), r2.uniform(900, 1700), r2.uniform(240, 420), cm, seed=20 + k)
    for k in range(5):
        L['flyer'](f'egret{k}', (-300 - k * 9, -40 + k * 8, 6 + k * 0.6), (-420 - k * 8, 70 + k * 6, 12 + k), 1.0 + 0.4 * k, 9.0 + 0.4 * k,
                   col='#f3f0e8', span=1.1, flap=0.8, rate=2.2)

# ---- built last (the shots add to them)
BW.build('mn_breastworks')
CLOD[0].build('mn_clods_a', EARTH)
CLOD[1].build('mn_clods_b', GRASS2)
BASK.build('mn_baskets')
PROPS.build('mn_props')
HUT.build('mn_huts')
BAM.build('mn_clumps', TREE[2])
BAM2.build('mn_clumps_lt', TREE[3])
TRK.build('mn_tree_trunks')
palm_ob = PT.build('mn_palm_trunks')
frond_ob = PF_.build('mn_palm_fronds')
if frond_ob:
    L['wind'](frond_ob, L['height_w'](14.0, p=2.5), 0.5, 9.0, 3.0, axis='X', seed=10)
    L['wind'](frond_ob, L['height_w'](14.0, p=2.5), 0.35, 7.0, 2.6, axis='Y', seed=20)
if CAMN in ('m1', 'm5'):
    EG, CB = MB(), MB()
    for (x, y, yw) in ((-205.0, -52.0, 30.0), (-150.0, -75.0, 120.0), (-330.0, -30.0, 200.0)):
        CB.obox((x, y, 1.0), (1.2, 0.5, 0.5), yw, '#4a4440')
        Rz = Matrix.Rotation(math.radians(yw), 3, 'Z')
        hd = Vector((x, y, 0)) + Rz @ Vector((1.5, 0, 1.15))
        CB.obox(hd, (0.4, 0.3, 0.3), yw, '#4a4440')
        CB.cyl(hd + Rz @ Vector((0, -0.2, 0.3)), hd + Rz @ Vector((-0.4, -0.7, 0.5)), 0.08, 0.03, '#3a3430', n=4)
        CB.cyl(hd + Rz @ Vector((0, 0.2, 0.3)), hd + Rz @ Vector((-0.4, 0.7, 0.5)), 0.08, 0.03, '#3a3430', n=4)
        for lx, ly in ((0.8, 0.3), (0.8, -0.3), (-0.8, 0.3), (-0.8, -0.3)):
            p = Vector((x, y, 0)) + Rz @ Vector((lx, ly, 0))
            CB.cyl(p, p + Vector((0, 0, 0.7)), 0.12, 0.12, '#4a4440', n=4)
    EG.build('mn_egrets')
    CB.build('mn_carabao')
if CAMN in ('m1', 'm5'):                                        # the city's own colours for the far views
    if CAMN == 'm1':
        EB = BAST[2]
        ESP = Vector((*(EB['v'] + EB['out'] * 6.0 - EB['side'] * 6.0), WH))
        FS = MB()
        FS.cyl(ESP, ESP + Vector((0, 0, 26.0)), 0.3, 0.18, '#e8e2d2', n=6)
        FS.build('mn_flagstaffs')
        cflag('flag_es_east', ESP + Vector((0, 0, 25.9)), 15.0, 10.0, spain_c, flag_yaw, amp=0.06, speed=0.06)
for k in range(0 if CAMN == 'm4' else 2):                       # chimney smoke over the city
    cook_smoke(f'citysmoke{k}', C.x - 120 + k * 160, C.y - 60 + k * 70, z=17.0, s=1.6, seed=190 + k)
SUNYAW = 0.0
