# Ep 3 ch 8 (and ch 12) additions to ep3/blender/ph_town3.py. NOT a script of its own: ph_town3.py execs this file in its
# own globals right after the hut templates are built (so HUT_T, HUT_INST, HERO, MB, Soup, Hgt ... are in scope).
# It builds the CH8V pieces (stone steps, fence, foreground bananas, pot and mortar, laundry) and the BURNED treatment
# (ash beds, charred posts, beams, fence stubs), and defines:
#   church_burn(ch)        soot tongues over every opening, soot under the eaves, the rafters (called before ch.build)
#   CH8_CAMS, ch8_camera_keys(set_cam)   the ch8v / ch8step / samar cameras
#   ch8_late()             life added after the kit's people and animals: smokes, laundry sway, the family, B2's bird,
#                          B3's ash flecks, ch 12's VEIL and EMBER; hides what the fire took
# Every random here is its own random.Random(seed): nothing touches ph_town3's rr / rl streams.
import bpy, math, random, zlib, os
from mathutils import Vector

CORAL = ['#cbbba6', '#bfae96', '#d4c6b2', '#b5a38c']


def hut_xf(x, y, face, s_=(1, 1, 1)):
    """local (template) xy -> world xy for a hut placed at (x, y) facing bearing `face` (template front = -y)"""
    rz = math.radians(-face) + math.pi
    c, s = math.cos(rz), math.sin(rz)
    return lambda lx, ly: (x + lx * s_[0] * c - ly * s_[1] * s, y + lx * s_[0] * s + ly * s_[1] * c)


def gz(x, y):
    return Hgt(x, y) if plat_d(x, y) > 0 else max(0.0, Hgt(x, y))


def obox(mb, cx, cy, yaw, hx, hy, z0, z1, col, jag=None):
    """a box centred (cx, cy), half sizes hx (along yaw) and hy, from z0 to z1, turned by yaw (radians)"""
    c, s = math.cos(yaw), math.sin(yaw)
    P = lambda a, b, z: (cx + a * c - b * s, cy + a * s + b * c, z)
    vs = [P(a, b, z) for z in (z0, z1) for b in (-hy, hy) for a in (-hx, hx)]
    if jag:
        vs = vs[:4] + [(v[0], v[1], v[2] + j) for v, j in zip(vs[4:], jag)]
    mb.poly(vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], col)


# ================================================================ the hero houses' stone steps (they survive the fire)
STEPS = {}
smb = MB()
for nm, x, y, ti, face in HERO:
    w, d, fl, ze, zr = HUT_T[ti]['dims']
    dx = HUT_T[ti]['dx']
    X = hut_xf(x, y, face)
    yaw = math.radians(-face) + math.pi
    rs = random.Random(zlib.crc32(nm.encode()) + 5)
    for k, (ly0, ly1, z1) in enumerate(((-d / 2 - 1.80, -d / 2 - 1.32, 0.2), (-d / 2 - 1.32, -d / 2 - 0.86, 0.4))):
        n = 3 if k == 0 else 2                                # coursed blocks, a seam between them
        for i in range(n):
            a0 = -0.6 + 1.2 * i / n + 0.012
            a1 = -0.6 + 1.2 * (i + 1) / n - 0.012
            cx, cy = X(dx + (a0 + a1) / 2, (ly0 + ly1) / 2)
            obox(smb, cx, cy, yaw, (a1 - a0) / 2, (ly1 - ly0) / 2, gz(cx, cy) - 0.08, z1 + rs.uniform(-0.015, 0.015), CORAL[rs.randrange(4)])
        if BURNED and k == 1:                                 # soot on the house side of the upper step
            cx, cy = X(dx, ly1 - 0.12)
            obox(smb, cx, cy, yaw, 0.58, 0.12, z1, z1 + 0.012, '#4a4440')
            cx, cy = X(dx, ly1 + 0.004)
            obox(smb, cx, cy, yaw, 0.6, 0.004, 0.05, z1, '#3e3936')
    STEPS[nm] = Vector((*X(dx, -d / 2 - 1.3), 0.2))
smb.build('stone_steps') if HERO else None

# ================================================================ the burned sites: ash beds, charred posts, fallen beams
ASH_SITES = []                                                 # (name, centre Vector, bed half sizes) for the smoke and EMBER
if BURNED:
    am = MB()
    for nm, x, y, z, face, ti, s_ in HUT_INST:
        w, d, fl, ze, zr = HUT_T[ti]['dims']
        w, d = w * s_[0], d * s_[1]
        X = hut_xf(x, y, face)
        yaw = math.radians(-face) + math.pi
        rs = random.Random(zlib.crc32(nm.encode()))
        hero = nm in ('HA', 'HB', 'HC', 'HD')
        # the ash bed: the footprint + 0.3 m, a lumpy mound
        bx, by = w / 2 + 0.3, d / 2 + 0.3
        peak = rs.uniform(0.12, 0.35)
        NX, NY = 8, 8
        hgt = {}
        for j in range(NY + 1):
            for i in range(NX + 1):
                u, v = i / NX, j / NY
                bump = (1 - abs(2 * u - 1) ** 2) * (1 - abs(2 * v - 1) ** 2)
                hgt[i, j] = peak * bump ** 0.7 * rs.uniform(0.6, 1.25) if 0 < i < NX and 0 < j < NY else 0.0
        V = {}
        for j in range(NY + 1):
            for i in range(NX + 1):
                lx, ly = -bx + 2 * bx * i / NX, -by + 2 * by * j / NY
                wx, wy = X(lx, ly)
                V[i, j] = (wx, wy, gz(wx, wy) + 0.035 + hgt[i, j])
        for j in range(NY):
            for i in range(NX):
                for tri in ((V[i, j], V[i + 1, j], V[i + 1, j + 1]), (V[i, j], V[i + 1, j + 1], V[i, j + 1])):
                    r_ = rs.random()
                    am.poly(tri, [(0, 1, 2)], CHAR if r_ < 0.15 else (ASH_W if r_ < 0.25 else (ASH if r_ < 0.7 else '#aeaba3')))
        # the scorched ring: two bands out to 2 m beyond the bed, the outer one half-way to the ground colour, ragged
        NR = 28
        def ring_pt(t, off):
            per = 4 * (bx + by)
            p = (t % 1.0) * per
            if p < 2 * bx:
                lx, ly = -bx + p, -by
            elif p < 2 * bx + 2 * by:
                lx, ly = bx, -by + (p - 2 * bx)
            elif p < 4 * bx + 2 * by:
                lx, ly = bx - (p - 2 * bx - 2 * by), by
            else:
                lx, ly = -bx, by - (p - 4 * bx - 2 * by)
            n_ = Vector((lx / bx, ly / by)).normalized()
            return X(lx + n_.x * off, ly + n_.y * off)
        rag = [rs.uniform(-0.35, 0.35) for _ in range(NR)]
        for band, (o0, o1, col) in enumerate(((0.0, 1.0, SCORCH), (1.0, 2.0, _mixhex(SCORCH, DUST, 0.5)))):
            for k in range(NR):
                t0_, t1_ = k / NR, (k + 1) / NR
                e0 = o1 + (rag[k] if band else rag[k] * 0.4)
                e1 = o1 + (rag[(k + 1) % NR] if band else rag[(k + 1) % NR] * 0.4)
                pts = [ring_pt(t0_, o0 + (rag[k] * 0.4 if band else 0)), ring_pt(t1_, o0 + (rag[(k + 1) % NR] * 0.4 if band else 0)), ring_pt(t1_, e1), ring_pt(t0_, e0)]
                zz = 0.03 if band else 0.034
                am.poly([(px, py, gz(px, py) + zz) for px, py in pts], [(0, 1, 2, 3)], col)
        # the posts: 4-9 of the hut's nine, charred, broken off with jagged tops, some leaning
        grid = [(ix * (w / 2 - 0.08), iy * (d / 2 - 0.08)) for ix in (-1, 0, 1) for iy in (-1, 0, 1)]
        rs.shuffle(grid)
        posts = grid[:rs.randint(4, 9)] if not hero else grid[:rs.randint(6, 9)]
        stubs = []
        for (lx, ly) in posts:
            px, py = X(lx, ly)
            h = rs.uniform(0.35, 0.8) if rs.random() < 0.3 else rs.uniform(0.9, 2.6)
            lean = math.radians(rs.uniform(5, 14)) if rs.random() < 0.25 else 0.0
            la = rs.uniform(0, 6.283)
            r0_ = 0.085
            z0 = gz(px, py) - 0.1
            top = Vector((px + math.sin(lean) * h * math.cos(la), py + math.sin(lean) * h * math.sin(la), z0 + 0.1 + h * math.cos(lean)))
            n = 6
            vs = [(px + r0_ * math.cos(6.283 * k / n), py + r0_ * math.sin(6.283 * k / n), z0) for k in range(n)]
            lift = [0.0] * n
            for k in rs.sample(range(n), rs.choice((2, 3))):  # the jagged break: two or three facets left standing
                lift[k] = rs.uniform(0.06, 0.2)
            vs += [(top.x + 0.07 * math.cos(6.283 * k / n), top.y + 0.07 * math.sin(6.283 * k / n), top.z + lift[k] - 0.05) for k in range(n)]
            fs = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n, 2 * n))]
            for fi, f_ in enumerate(fs):
                am.poly([vs[q] for q in f_], [tuple(range(len(f_)))], CHARRED2 if rs.random() < 0.2 else CHARRED)
            if hero and nm in ('HA', 'HB'):                   # the cracked 'alligator' char on the two nearest houses
                for zc in range(int(h / 0.14)):
                    a_ = rs.uniform(0, 6.283)
                    cz = z0 + 0.15 + zc * 0.14
                    am.poly([(px + 0.088 * math.cos(a_ + dd), py + 0.088 * math.sin(a_ + dd), cz + dz) for dd, dz in ((0, 0), (0.5, 0.01), (0.5, 0.05), (0, 0.045))],
                            [(0, 1, 2, 3)], '#4a3a30')
            stubs.append((Vector((px, py, z0)), top, h))
        # one or two fallen beams across the ash, one end propped on a stub
        for b in range(rs.randint(1, 2)):
            low = min(stubs, key=lambda s: s[2] + rs.uniform(0, 0.5))
            a_ = rs.uniform(0, 6.283) + b * 1.3
            L = rs.uniform(2.0, 3.0)
            p0 = Vector((low[1].x, low[1].y, min(low[1].z, gz(low[1].x, low[1].y) + 0.6)))
            p1x, p1y = p0.x + L * math.cos(a_), p0.y + L * math.sin(a_)
            p1 = Vector((p1x, p1y, gz(p1x, p1y) + 0.12 + peak * 0.5))
            am.cyl(p0, p1, 0.085, 0.085, CHARRED if b == 0 else '#2a2421', n=4)
        # charcoal and fallen thatch knots on the bed
        for k in range(rs.randint(8, 16)):
            lx, ly = rs.uniform(-bx * 0.8, bx * 0.8), rs.uniform(-by * 0.8, by * 0.8)
            cx, cy = X(lx, ly)
            obox(am, cx, cy, rs.uniform(0, 3.14), rs.uniform(0.05, 0.25), rs.uniform(0.03, 0.08), gz(cx, cy) + 0.04,
                 gz(cx, cy) + 0.08 + peak * 0.6 + rs.uniform(0, 0.08), rs.choice((CHAR, CHARRED, '#5a544e')))
        ASH_SITES.append((nm, Vector((x, y, gz(x, y) + peak)), (bx, by), X, peak))
    am.build('ash_sites')

# ================================================================ the bamboo fence (CH8V), and its stubs when BURNED
FENCE = [(-30.0, -3.0), (-10.0, -3.0), (-4.0, 5.5)]           # (spec: on to (2, 14); stopped short so it does not hide the family)
GATE = (Vector((-14.0, -3.0, 0.0)), 1.6)                            # (centre, half width of the gap)
if CH8V:
    rf = random.Random(611)
    fm = MB()
    posts = []
    for (ax, ay), (bx_, by_) in zip(FENCE, FENCE[1:]):
        L = math.hypot(bx_ - ax, by_ - ay)
        n = max(1, round(L / 2.0))
        for k in range(n + (1 if (bx_, by_) == FENCE[-1] else 0)):
            posts.append(Vector((ax + (bx_ - ax) * k / n, ay + (by_ - ay) * k / n, 0)))
    for i, p in enumerate(posts):
        if (p - GATE[0]).length < GATE[1]:
            continue
        if not BURNED:
            fm.cyl((p.x, p.y, gz(p.x, p.y) - 0.1), (p.x + rf.uniform(-0.03, 0.03), p.y, gz(p.x, p.y) + 1.38), 0.06, 0.05, TIMBER, n=6)
        else:
            h = rf.uniform(0.15, 0.6)
            n = 6
            vs = [(p.x + 0.06 * math.cos(6.283 * k / n), p.y + 0.06 * math.sin(6.283 * k / n), gz(p.x, p.y) - 0.1) for k in range(n)]
            vs += [(p.x + 0.05 * math.cos(6.283 * k / n), p.y + 0.05 * math.sin(6.283 * k / n), gz(p.x, p.y) + h + (rf.uniform(0, 0.12) if k % 2 else 0)) for k in range(n)]
            fm.poly(vs, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n, 2 * n))], CHARRED)
    for i in range(len(posts) - 1):
        a, b = posts[i], posts[i + 1]
        mid = (a + b) / 2
        if (mid - GATE[0]).length < GATE[1] + 0.6 or (a - b).length > 3.0:
            continue
        d = (b - a).normalized()
        nr = Vector((-d.y, d.x, 0))
        L = (b - a).length
        standing = not BURNED or rf.random() < 0.2
        if BURNED and not standing:
            continue
        lean = math.radians(rf.uniform(10, 22)) * (1 if rf.random() < 0.5 else -1) if BURNED else 0.0
        top = 1.0 if not BURNED else rf.uniform(0.45, 0.65)   # (one panel in five still half up, black and leaning)
        ns = int(L / 0.12)
        for k in range(ns):
            if BURNED and rf.random() < 0.3:
                continue
            u = (k + 0.5) / ns
            p = a + (b - a) * u
            z0 = gz(p.x, p.y) - 0.05
            h = (1.25 + rf.uniform(-0.08, 0.08)) * (top if BURNED else 1.0) * (rf.uniform(0.5, 1.0) if BURNED else 1.0)
            off = nr * math.sin(lean) * h
            col = (rf.choice(BAMBOO) if not BURNED else rf.choice((CHARRED, '#2c2622', '#3a302a')))
            q = [(p.x - d.x * 0.03, p.y - d.y * 0.03, z0), (p.x + d.x * 0.03, p.y + d.y * 0.03, z0),
                 (p.x + d.x * 0.03 + off.x, p.y + d.y * 0.03 + off.y, z0 + h * math.cos(lean) + rf.uniform(-0.03, 0.05)),
                 (p.x - d.x * 0.03 + off.x, p.y - d.y * 0.03 + off.y, z0 + h * math.cos(lean))]
            fm.poly(q, [(0, 1, 2, 3)], col)
        for zr_ in ((0.35, 1.0) if not BURNED else (0.3,)):  # the rails
            p0 = a + nr * (0.04 + math.sin(lean) * zr_)
            p1 = b + nr * (0.04 + math.sin(lean) * zr_)
            fm.cyl((p0.x, p0.y, gz(p0.x, p0.y) + zr_ * math.cos(lean)), (p1.x, p1.y, gz(p1.x, p1.y) + zr_ * math.cos(lean)), 0.03, 0.03,
                   BAMBOO[1] if not BURNED else CHARRED, n=4)
    fm.build('fence')
    if BURNED:                                                # ash drifts against the fence stubs and the steps
        dm_ = Lumps()
        rd_ = random.Random(612)
        for i, p in enumerate(posts[::2]):
            dm_.add((p.x + rd_.uniform(-0.2, 0.2), p.y + rd_.uniform(-0.2, 0.2), gz(p.x, p.y) + 0.02), rd_.uniform(0.2, 0.45), (1.6, 1.0, 0.25), 900 + i)
        for nm, sp in STEPS.items():
            dm_.add((sp.x, sp.y, gz(sp.x, sp.y) + 0.03), 0.5, (1.8, 1.2, 0.25), 990 + len(nm))
        dm_.build('ash_drifts', ASH)

# ================================================================ the cameras
KPOS, KBEAR, KPITCH = Vector((-34.0, -22.0, 1.6)), 33.0, 3.0
KFWD = Vector((math.sin(math.radians(KBEAR)), math.cos(math.radians(KBEAR)), 0.0))
KRIGHT = Vector((KFWD.y, -KFWD.x, 0.0))
KDIR = Vector((KFWD.x * math.cos(math.radians(KPITCH)), KFWD.y * math.cos(math.radians(KPITCH)), math.sin(math.radians(KPITCH))))


def k_dolly(f):
    """metres travelled along the look bearing by BV frame f: 0.03 m/s, easing up to 0.05 over BV 264-336 and back"""
    s = 0.0
    for g in range(int(f)):
        v = 0.03 + (0.02 * math.sin(math.pi * (g - 264) / 72.0) ** 2 if 264 <= g <= 336 else 0.0)
        s += v / FPS
    return s


# ================================================================ the foreground banana clump (2.2 m in front of K, left)
def fg_leaf(S, base, bearing, L, up, droop, w, tear, rt):
    ca, sa = math.sin(math.radians(bearing)), math.cos(math.radians(bearing))
    a_ = len(S.v)
    seg = 8
    for i in range(seg + 1):
        s = i / seg
        px, pz = L * s, L * (up * s - droop * s * s)
        ww = w * math.sin(math.pi * min(1.0, 0.1 + s * 0.95)) ** 0.6
        for dy, dz in ((-ww, -0.2 * ww), (0.0, 0.03), (ww, -0.2 * ww)):
            S.v.append((base.x + px * ca - dy * sa, base.y + px * sa + dy * ca, base.z + pz + dz))
    for i in range(seg):
        b = a_ + i * 3
        S.f.append((b, b + 3, b + 4, b + 1))
        if not (tear and i % 2 and i > 2) and not (BURNED and i > 4 and rt.random() < 0.35):
            S.f.append((b + 1, b + 4, b + 5, b + 2))


FG = []
if CH8V:
    rt = random.Random(620)
    fgl, fgs = [Soup(), Soup()], Soup()
    base = KPOS + KFWD * 2.6 - KRIGHT * 1.45
    base.z = WATER_Z
    top = base + Vector((0, 0, 1.95))
    fgs.tube(base, top, 0.11, n=6, r1=0.08)
    fgm = Lumps()
    fgm.add((base.x, base.y, WATER_Z), 0.9, (1.3, 1.3, 0.35), 621)
    fgm.add((base.x + 3.3 * KRIGHT.x, base.y + 3.3 * KRIGHT.y, WATER_Z), 0.6, (1.3, 1.3, 0.35), 622)
    fgm.build('fg_mounds', DIKE_TOP)
    # three blades crossing frame x 0-0.22, y 0-0.75; one blade tip low at the right edge
    for k, (brg, L, up, dr, w) in enumerate(((KBEAR + 75, 1.15, 0.5, 0.4, 0.19), (KBEAR + 45, 1.0, 0.1, 0.6, 0.17),
                                             (KBEAR + 100, 0.95, 0.9, 0.55, 0.17), (KBEAR + 160, 1.0, 0.3, 0.8, 0.17))):
        if BURNED and k == 2:                                 # (burned: one in three gone)
            continue
        b_ = top + Vector((0, 0, -0.12 * k))
        fg_leaf(fgl[k % 2], b_, brg, L, up - (0.45 if BURNED else 0.0), dr + (0.25 if BURNED else 0.0), w, k == 1, rt)
    tip = KPOS + KFWD * 2.3 + KRIGHT * 1.05
    tip.z = WATER_Z
    fgs.tube(tip, tip + Vector((0, 0, 0.75)), 0.06, n=5, r1=0.05)
    fg_leaf(fgl[0], tip + Vector((0, 0, 0.75)), KBEAR - 70, 0.6, 0.35, 0.65, 0.13, False, rt)
    FG += [fgl[0].build('fg_banana_leaf0', BAN_BURN[0] if BURNED else BANANA[1]), fgl[1].build('fg_banana_leaf1', BAN_BURN[1] if BURNED else BANANA[0]),
           fgs.build('fg_banana_stem', '#6b5a45' if BURNED else '#7f8f4a')]
    FG_TOPS = [(top, 1.7), (tip + Vector((0, 0, 0.75)), 0.9)]

# ================================================================ the pot and the rice mortar by HA's step
PROPS8 = {}
if CH8V:
    sp = STEPS['HA']
    f20 = Vector((math.sin(math.radians(20)), math.cos(math.radians(20)), 0))
    r20 = Vector((f20.y, -f20.x, 0))
    POT = Vector((sp.x, sp.y, 0)) + r20 * 0.55 - f20 * 0.85     # (the pot's spot in B2; B3 frames it at the centre)
    HEARTH = POT - r20 * 0.3 + f20 * 0.35
    MORT = POT + r20 * 0.75 + f20 * 0.8
    pm = MB()
    # the hearth: three stones (and in B1 the pot sits on them)
    for i in range(3):
        a_ = i * 2.09 + 0.4
        cx, cy = HEARTH.x + 0.17 * math.cos(a_), HEARTH.y + 0.17 * math.sin(a_)
        obox(pm, cx, cy, a_, 0.08, 0.06, gz(cx, cy), gz(cx, cy) + 0.13, '#8a8274' if not BURNED else '#5e5852')
    obox(pm, HEARTH.x, HEARTH.y, 0.3, 0.12, 0.12, gz(HEARTH.x, HEARTH.y), gz(HEARTH.x, HEARTH.y) + 0.03, '#3a3430')
    pm.build('hearth')
    pot_at = Vector((HEARTH.x, HEARTH.y, gz(HEARTH.x, HEARTH.y) + 0.12)) if not BURNED else Vector((POT.x, POT.y, gz(POT.x, POT.y)))
    pot = ico('clay_pot', (0, 0, 0.15), 0.165, '#9a5a3a' if not BURNED else '#2e2724', 2, (1.0, 1.0, 0.86))
    rim = cyl('clay_pot_rim', (0, 0, 0.25), (0, 0, 0.31), 0.11, 0.125, '#8a4e32' if not BURNED else '#3a302b', n=12)
    rim.parent = pot
    if BURNED:                                                # a paler scorch on one side, so it reads as clay under soot
        ico('clay_pot_patch', (0.05, -0.1, 0.12), 0.09, '#6a4a3a', 1, (1.0, 0.45, 0.8), parent=pot)
    pot.location = pot_at
    # the lusong: hardwood, waisted, a dark hollow; its pestle leaning in it (B1); B2 tipped on its side, no pestle
    mo = MB()
    for k, (z0, z1, r0, r1) in enumerate(((0.0, 0.18, 0.2, 0.17), (0.18, 0.36, 0.17, 0.19), (0.36, 0.5, 0.21, 0.225))):
        mo.cyl((0, 0, z0), (0, 0, z1), r0, r1, ('#6e5438', '#5f4830', '#735a3c')[k] if not BURNED else ('#3a302a', '#2e2622', '#463a32')[k], n=10)
    mo.cyl((0, 0, 0.47), (0, 0, 0.505), 0.15, 0.15, '#1f1a16', n=10)
    for k in range(6):                                        # the grain: dark facets on the staves
        a_ = k * 1.05
        mo.poly([(0.205 * math.cos(a_), 0.205 * math.sin(a_), 0.05), (0.205 * math.cos(a_ + 0.12), 0.205 * math.sin(a_ + 0.12), 0.05),
                 (0.228 * math.cos(a_ + 0.12), 0.228 * math.sin(a_ + 0.12), 0.45), (0.228 * math.cos(a_), 0.228 * math.sin(a_), 0.45)], [(0, 1, 2, 3)],
                '#4e3a26' if not BURNED else '#1e1a18')
    mort = mo.build('mortar')
    if not BURNED:
        mort.location = (MORT.x, MORT.y, gz(MORT.x, MORT.y))
        cyl('pestle', (MORT.x + 0.05, MORT.y, gz(MORT.x, MORT.y) + 0.3), (MORT.x + 0.32, MORT.y + 0.12, gz(MORT.x, MORT.y) + 1.75), 0.04, 0.045, '#8a7050', n=6)
    else:                                                     # on its side, the hollow turned toward the B3 lens
        mort.location = (MORT.x, MORT.y, gz(MORT.x, MORT.y) + 0.2)
        mort.rotation_euler = (math.radians(90), 0, math.radians(-38))   # (hollow ~20 deg off the B3 lens)
    PROPS8.update(pot=pot, mortar=mort, POT=POT, F20=f20, R20=r20)
    if BURNED:                                                # ash everywhere round the step and the pot (pale patches, flecks)
        ax_ = MB()
        ra = random.Random(631)
        for k in range(90):
            c_ = POT + f20 * ra.uniform(-1.6, 2.5) + r20 * ra.uniform(-1.6, 1.6)
            r_, n = ra.uniform(0.05, 0.22), 7
            a0 = ra.uniform(0, 6.28)
            ax_.poly([(c_.x + r_ * math.cos(a0 + 6.283 * i / n) * ra.uniform(0.6, 1), c_.y + r_ * 0.7 * math.sin(a0 + 6.283 * i / n) * ra.uniform(0.6, 1),
                       gz(c_.x, c_.y) + 0.04 + 0.002 * (k % 5)) for i in range(n)], [tuple(range(n))], ('#a6a39c', '#97938c', '#aeaba4', '#5a5550')[k % 4])
        ax_.build('ash_yard')
    # (B3's soft foreground: a charred post base at the left edge; in B1 it is a porch post of HA's batalan)
    pb_at = POT - f20 * 2.3 - r20 * 0.36
    if BURNED:
        cyl('b3_post', (pb_at.x, pb_at.y, gz(pb_at.x, pb_at.y) - 0.1), (pb_at.x + 0.02, pb_at.y, gz(pb_at.x, pb_at.y) + 0.55), 0.05, 0.045, CHARRED, n=6)

# ================================================================ laundry between HB and a post (B1 only)
LAUNDRY = []
if CH8V and not BURNED:
    la = Vector((-20.5, 6.3, 0))
    ld = Vector((math.sin(math.radians(117)), math.cos(math.radians(117)), 0))
    lb = la + ld * 3.0
    for p in (la, lb):
        cyl(f'laundry_post{len(LAUNDRY)}', (p.x, p.y, gz(p.x, p.y) - 0.1), (p.x, p.y, gz(p.x, p.y) + 1.98), 0.04, 0.035, BAMBOO[0], n=5)
        LAUNDRY.append(None)
    LAUNDRY = []
    cyl('laundry_line', (la.x, la.y, 1.92), (lb.x, lb.y, 1.92), 0.008, 0.008, '#8a7a60', n=3)
    for k, (u0, u1, h, col) in enumerate(((0.18, 0.42, 0.95, '#6f7fa0'), (0.55, 0.78, 0.7, '#e6dfcf'))):
        piv = empty(f'cloth{k}_piv', tuple(la + ld * ((u0 + u1) / 2) + Vector((0, 0, 1.92))))
        piv.rotation_mode = 'XYZ'
        hw = (u1 - u0) * 3.0 / 2
        cl = mesh_from(f'cloth{k}', [(-hw, 0, 0), (hw, 0, 0), (hw * 0.96, 0, -h), (-hw * 0.94, 0, -h * 1.03)], [(0, 1, 2, 3)], col, parent=piv)
        piv.rotation_euler = (0, 0, math.atan2(ld.y, ld.x))
        LAUNDRY.append((piv, k))


# ================================================================ the church after the fire (called from ph_town3.py)
def church_burn(ch):
    rc = random.Random(4242)
    yf = FY - FT - 0.37                                       # (in front of the pilasters and cornices)

    def tongue(cx, z0, w, h, plane, side=0):
        """a tapering soot patch above an opening: three tones from the lintel out to the wall colour"""
        for li, (sc_, col) in enumerate(((1.0, _mixhex(SOOT, WHITE, 0.62)), (0.72, _mixhex(SOOT, WHITE, 0.3)), (0.45, SOOT))):
            ww, hh = w * (0.55 + 0.45 * sc_), h * sc_
            n = 9
            pts = []
            for i in range(n + 1):                            # the right edge up, the flame-like top, the left edge down
                u = i / n
                xx = ww * (1 - 0.75 * u ** 1.3) * (1 + rc.uniform(-0.08, 0.08))
                pts.append((xx, hh * u))
            pts += [(-x_ * rc.uniform(0.85, 1.1), z_) for x_, z_ in reversed(pts[:-1])]
            pts = [(x_, z0 + z_) for x_, z_ in pts]
            plane(cx, pts, li)
    def facade(cx, pts, li):
        ch.poly([(cx + x_, yf - 0.004 * li, z_) for x_, z_ in pts], [tuple(range(len(pts)))[::-1]], (_mixhex(SOOT, WHITE, 0.62), _mixhex(SOOT, WHITE, 0.3), SOOT)[li])
    tongue(CX, 5.05, 1.6, 6.0, facade)                        # the door
    tongue(CX, 8.85, 0.95, 3.4, facade)                       # the choir window
    for sx in (-1, 1):
        tongue(CX + sx * 4.5, 8.1, 0.45, 2.0, facade)          # the small windows over the niches
    tongue(CX, CHH + 2.85, 0.7, 1.8, facade)                  # the oculus
    for sxw in (-1, 1):                                       # the nave's side windows and a band under the eaves
        xw = (X0 - 0.06) if sxw < 0 else (X1 + 0.06)
        def side(cy, pts, li, xw=xw, sxw=sxw):
            vs = [(xw + sxw * 0.004 * li, cy + x_, z_) for x_, z_ in pts]
            ch.poly(vs, [tuple(range(len(vs)))] if sxw > 0 else [tuple(range(len(vs)))[::-1]], (_mixhex(SOOT, WHITE, 0.62), _mixhex(SOOT, WHITE, 0.3), SOOT)[li])
        for k in range(5):
            by = FY + 5.0 + k * 6.0
            tongue(by + 2.9, 7.8, 0.6, min(2.0, CHH - 0.6 - 7.8), side)
        ch.box(xw - 0.02, FY + 0.6, CHH - 1.5, xw + 0.02, FY + CL - 0.2, CHH - 0.6, _mixhex(SOOT, WHITE, 0.45))
        ch.box(xw - 0.025, FY + 0.6, CHH - 0.95, xw + 0.025, FY + CL - 0.2, CHH - 0.6, _mixhex(SOOT, WHITE, 0.2))
    # the belfry openings: soot on the south and west faces (the ones the cameras see)
    for (z0, zs, hw, ins) in ((CHH + 1.6, CHH + 3.8, 0.75, 0.35), (CHH + 6.5, CHH + 8.2, 0.55, 0.8)):
        half = (BX1 - BX0) / 2 - ins
        def tsouth(cx, pts, li, half=half):
            ch.poly([(cx + x_, BCY - half - 0.06 - 0.004 * li, z_) for x_, z_ in pts], [tuple(range(len(pts)))[::-1]], (_mixhex(SOOT, WHITE, 0.62), _mixhex(SOOT, WHITE, 0.3), SOOT)[li])
        def twest(cy, pts, li, half=half):
            ch.poly([(BCX - half - 0.06 - 0.004 * li, cy - x_, z_) for x_, z_ in pts], [tuple(range(len(pts)))], (_mixhex(SOOT, WHITE, 0.62), _mixhex(SOOT, WHITE, 0.3), SOOT)[li])
        tongue(BCX, zs + hw, hw * 1.1, 1.6, tsouth)
        tongue(BCY, zs + hw, hw * 1.1, 1.6, twest)
    # the convento's windows (east face) and its eaves
    for k in range(4):
        y = KY0 + 1.8 + k * 3.6
        def tc(cy, pts, li):
            ch.poly([(KX1 + 0.07 + 0.004 * li, cy + x_, z_) for x_, z_ in pts], [tuple(range(len(pts)))], (_mixhex(SOOT, WHITE, 0.62), _mixhex(SOOT, WHITE, 0.3), SOOT)[li])
        tongue(y + 0.6, 5.0, 0.7, 1.1, tc)
    # the nave roof: 7 charred rafter pairs over the open part, 3 broken and hanging; the ridge beam snapped
    zr0, zr1 = CHH - 0.4, CHH + 4.4
    ys = [FY + 0.4 * CL + 1.6 + k * (0.6 * CL - 3.0) / 6 for k in range(7)]
    broken = set(rc.sample(range(7), 3))
    for k, y in enumerate(ys):
        for sx in (-1, 1):
            xe = (X0 - 0.05) if sx < 0 else (X1 + 0.05)
            a = Vector((xe, y, zr0))
            b = Vector((CX, y, zr1))
            if k in broken and sx == (1 if k % 2 else -1):    # snapped half way, the upper part hanging down inside
                m = a.lerp(b, rc.uniform(0.35, 0.6))
                ch.cyl(a, m, 0.09, 0.08, CHARRED, n=4)
                hang = m + Vector((sx * -0.3, rc.uniform(-0.3, 0.3), -rc.uniform(1.6, 2.6)))
                ch.cyl(m, hang, 0.08, 0.07, '#2a2421', n=4)
            else:
                ch.cyl(a, b, 0.09, 0.08, CHARRED if k % 2 else '#2a2421', n=4)
    ymid = FY + 0.4 * CL + 0.6 * CL * 0.55
    ch.cyl((CX, FY + 0.4 * CL, zr1), (CX, ymid - 0.3, zr1 - 0.15), 0.11, 0.1, CHARRED, n=4)
    ch.cyl((CX, ymid + 0.3, zr1 - 0.6), (CX, FY + CL - 0.3, zr1), 0.11, 0.1, CHARRED, n=4)
    ch.cyl((CX, ymid + 0.3, zr1 - 0.6), (CX + 0.4, ymid - 1.4, zr1 - 2.8), 0.1, 0.09, '#2a2421', n=4)
    # the burned edge of the surviving tiles: a ragged black line
    for k in range(10):
        x = X0 + (X1 - X0) * k / 9
        u = abs(x - CX) / (CW / 2)
        z = zr1 - (zr1 - zr0) * u
        ch.box(x - 0.7, FY + 0.4 * CL - 0.15, z - 0.15, x + 0.7, FY + 0.4 * CL + rc.uniform(0.1, 0.6), z + 0.12, '#1e1b1a')
    # the convento roof down to its rafters
    for k in range(8):
        y = KY0 + 0.6 + k * (KY1 - KY0 - 1.2) / 7
        for sx in (-1, 1):
            xe = KX0 if sx < 0 else KX1
            ch.cyl((xe, y, 6.2), ((KX0 + KX1) / 2, y, 8.6 - (0.5 if k in (2, 5) else 0)), 0.08, 0.07, CHARRED, n=4)
    ch.cyl(((KX0 + KX1) / 2, KY0 + 0.6, 8.6), ((KX0 + KX1) / 2, KY1 - 0.6, 8.6), 0.1, 0.1, CHARRED, n=4)
    ch.box(KX1 + 0.02, KY0, 5.4, KX1 + 0.06, KY1, 6.2, _mixhex(SOOT, WHITE, 0.4))


# ================================================================ cameras: ch8v (K), ch8step (B3), samar (ch 12)
def _v(s, default):
    return Vector(tuple(float(v) for v in os.environ.get(s, default).split(',')))


CH8_CAMS = {}
if CH8V:
    CH8_CAMS['ch8v'] = ((tuple(KPOS), tuple(KPOS + KDIR * 36.0), 50.0), None, tuple(KPOS + KDIR * 36.0), 4.0)   # (f/4, not 5.6: the banana must go soft)
    p3 = PROPS8['POT'] - PROPS8['F20'] * 3.5 + Vector((0, 0, 0.4))
    p3.z = gz(p3.x, p3.y) + 0.4
    l3 = Vector((PROPS8['POT'].x, PROPS8['POT'].y, gz(PROPS8['POT'].x, PROPS8['POT'].y) + 0.2))
    l3 = p3 + (l3 - p3).normalized() * 3.6
    CH8_CAMS['ch8step'] = ((tuple(p3), tuple(l3), 85.0), None, tuple(l3), 2.8)
SAMAR_P = _v('SAMAR_POS', '-19.0,-3.2,1.5')
SAMAR_L = _v('SAMAR_LOOK', '-12.0,14.0,2.4')
CH8_CAMS['samar'] = ((tuple(SAMAR_P), tuple(SAMAR_L), float(os.environ.get('SAMAR_LENS', '35'))), None, tuple(SAMAR_L), 4.0)


def ch8_camera_keys(set_cam):
    """keys every frame of the move (or sets the still's frame) with eased, never-stopping moves"""
    frames = range(N) if MODE == 'move' else [FRAME]
    for f in frames:
        if CAMN == 'ch8v':
            p = KPOS + KFWD * k_dolly(f)
            set_cam(p, p + KDIR * 36.0, 50.0, frame=f if MODE == 'move' else None)
        elif CAMN == 'ch8step':
            (p0, l0, lens0), _, _, _ = CH8_CAMS['ch8step']
            u = f / max(1, 143)
            u = 0.85 * smoother(u) + 0.15 * u
            d = (Vector(l0) - Vector(p0)).normalized()
            p = Vector(p0) + d * 0.036 * u
            set_cam(p, Vector(l0), lens0, frame=f if MODE == 'move' else None)
        else:
            (p0, l0, lens0), _, _, _ = CH8_CAMS['samar']
            tot = MOVES['samar'] * FPS
            u = min(1.0, f / max(1.0, tot - 1))
            u = 0.85 * smoother(u) + 0.15 * u
            d = (Vector(l0) - Vector(p0)).normalized()
            p = Vector(p0) + d * float(os.environ.get('SAMAR_PUSH', '2.0')) * u
            set_cam(p, Vector(l0), lens0, frame=f if MODE == 'move' else None)
    if MODE == 'move':
        for idb in (cam, tgt, cam.data):
            for fc in idb.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'


# ================================================================ late life (called by ph_town3.py after the animals)
def ch8_late():
    hide = lambda ob: (setattr(ob, 'hide_render', True), setattr(ob, 'hide_viewport', True)) if ob else None
    if CH8V:
        for piv, body, wings, per, ph, sz in FLYERS:          # (the kit's circling birds: not in this view)
            for o in [piv, body] + [w_ for w_, _ in wings]:
                hide(o)
        _kf = kd_of(FG_TOPS)
        wfg = lambda p: min(1.0, (_kf.find(p)[2] / 1.4) ** 1.2)
        for ob in FG[:2]:
            wind(ob, wfg, 0.09 if not BURNED else 0.05, 2.2, 2.6, axis='Z', mid=0.45, seed=13)
            wind(ob, wfg, 0.06 if not BURNED else 0.03, 2.6, 2.0, axis='X', mid=0.5, seed=14)
    if BURNED:                                                # gone: hens, carabao, egrets, people, laundry
        for root, neck, rc, _ in HENS:
            for o in [root] + list(root.children_recursive):
                hide(o)
        for root, head, tail, ears, rc in CARABAO:
            for o in [root] + list(root.children_recursive):
                hide(o)
        for e in EGRETS:
            for o in (e if isinstance(e, (tuple, list)) else (e,)):
                if hasattr(o, 'children_recursive'):
                    for q in [o] + list(o.children_recursive):
                        hide(q)
    # smoke: B1 two cooking threads behind HB and HD; BURNED four thin threads from the ash beds
    alpha = 0.55 if BURNED else 0.42
    smk = FX['soft_mat']('smoke8', '#8e8a84' if BURNED else '#e9e2d4', '#5e5a56' if BURNED else '#a8a49a', alpha=alpha, shadows=False)
    threads = []
    if CH8V and not BURNED:
        for k, (hx, hy) in enumerate(((-15.7, 13.7), (-12.1, 27.5))):
            threads.append(FX['Plume'](f'cook8_{k}', (hx, hy, 0.4), smk, n=12, r0=0.1, r1=1.2, rise=13.0, drift=(2.5, 0.6, 0.0),
                                       life=8.0 + 1.3 * k, seed=850 + k, sub=1))
    if BURNED:
        names = ['HA', 'HB', 'HC', 'hut5'] if CH8V else [s_[0] for s_ in ASH_SITES[:4]]
        for k, nm in enumerate(names):
            site = next((s_ for s_ in ASH_SITES if s_[0] == nm), None)
            if site is None:
                continue
            c_ = site[1]
            threads.append(FX['Plume'](f'ash_smoke{k}', (c_.x + 0.4, c_.y - 0.3, c_.z + 0.05), smk, n=14, r0=0.15, r1=1.7, rise=12.0,
                                       drift=(2.5, 0.6, 0.0), life=7.0 + 1.1 * k, seed=870 + k, sub=1))
        if CAMN == 'ch8step':                                 # one thread rising behind the step
            sp = STEPS['HA']
            b3s = PROPS8['POT'] + PROPS8['F20'] * 1.4 + PROPS8['R20'] * 0.32     # (round 2: behind the pot, between it and the mortar, in view)
            sp = STEPS['HA']
            threads.append(FX['Plume']('b3_smoke', (b3s.x, b3s.y, gz(b3s.x, b3s.y) + 0.1), smk, n=14, r0=0.06, r1=0.45, rise=4.0,
                                       drift=(0.5, 0.2, 0.0), life=6.0, seed=880, sub=1))
            threads.append(FX['Plume']('b3_smoke2', (b3s.x - 0.9, b3s.y + 0.8, gz(b3s.x, b3s.y) + 0.1), smk, n=12, r0=0.05, r1=0.4, rise=3.5,
                                       drift=(0.4, 0.2, 0.0), life=7.0, seed=881, sub=1))
            # embers: a few coals glowing in the ash behind the pot, and a faint warm light on the ground
            em8 = emis_mat('b3_ember', '#ff6a1e', 5.0)
            rg8 = random.Random(882)
            for k in range(7):
                q = b3s + PROPS8['R20'] * rg8.uniform(-0.6, 0.5) + PROPS8['F20'] * rg8.uniform(-0.5, 0.3)
                e = ico(f'b3_coal{k}', (q.x, q.y, gz(q.x, q.y) + 0.06), rg8.uniform(0.025, 0.05), '#ff6a1e', 1, (1.4, 1.0, 0.5))
                e.data.materials[0] = em8
            lt = bpy.data.lights.new('b3_glow', 'POINT')
            lt.color, lt.energy, lt.shadow_soft_size = (1.0, 0.45, 0.15), 6.0, 0.3
            lo = bpy.data.objects.new('b3_glow', lt)
            sc.collection.objects.link(lo)
            lo.location = (b3s.x, b3s.y, gz(b3s.x, b3s.y) + 0.2)
            rf8 = random.Random(883)
            for f in KF:
                lt.energy = 6.0 * (1 + 0.25 * math.sin(2 * math.pi * TQ[f] / 2.3) * rf8.uniform(0.5, 1.0))
                lt.keyframe_insert('energy', frame=f)
    for k, pm_ in enumerate(threads):
        pm_.key(KF, [30.0 + 3.7 * k + TQ[f] for f in KF])
    # laundry sway (B1)
    for piv, k in LAUNDRY:
        for f in KF:
            t = TQ[f]
            piv.rotation_euler[0] = math.radians(7 + 3 * k) * math.sin(2 * math.pi * t / (2.6 + 0.7 * k) + k * 1.7) + math.radians(4) * math.sin(2 * math.pi * t / 0.9 + k)
            piv.keyframe_insert('rotation_euler', index=0, frame=f)
        _const(piv)
    # the family walking away up the lane (B1): the man with his carrying pole, the mother leading her boy (one card)
    if CH8V and FLEE and not BURNED:
        C_['ph_flee_man'] = dict(C_['ph_man'])
        C_['ph_flee_pair'] = dict(C_['ph_woman'])
        PH['ph_flee_man'], PH['ph_flee_pair'] = 1.70, 1.60
        # round 2: straight away from K up the lane's first leg (bearing 45), 15 -> 21 m from the lens over B1's body
        # (about 22 -> 17 % of the frame height), in the sun, clear of the fence
        d = Vector((math.sin(math.radians(45)), math.cos(math.radians(45))))
        n_ = Vector((-d.y, d.x))
        m0 = KPOS.to_2d() + d * (15.6 - 0.88 * 91 / FPS) + n_ * 0.35
        w0 = m0 - d * 1.6 - n_ * 0.75
        for nm, cos_, a, ph_ in (('flee_man', 'ph_flee_man', m0, 0), ('flee_pair', 'ph_flee_pair', w0, 2)):
            b = a + d * 14.0
            walker(nm, cos_, ((a.x, a.y), (b.x, b.y)), 0.0, 0.88, phase=ph_)
        # (Dec 2, FIXES_V2 #16) the walks were wrong three ways: card_extras ran each 4-drawing ping-pong (two steps)
        # as ONE step, so their feet shuffled at ~4 steps a second; it sized the pair by her cell's px height while the
        # hook used stand_h (640 of 744), so she popped 16 % bigger whenever their picks agreed; and the man's fa4-6 are
        # mirrors, which swapped his carrying pole's bags every step. Now (walk_lock.py): fa1 fa2 fa3 fa2 for both (fa1
        # and fa3 lift opposite heels: legs alternate, nothing mirrored), the drawings locked to the ground walked (her
        # step 0.50 m beside the boy, his 0.60 m under the pole), on opposite twos, a small rise on the passing drawing.
        SPRD = os.path.join(HERE, '..', '..', 'tests', 'lookdev', 'assets', 'sprites')
        WL['LOCK']['flee_man'] = dict(dir=os.path.join(SPRD, 'c_ph_flee_man'), seq=['fa1', 'fa2', 'fa3', 'fa2'], cyc=1.20,
                                      phase=0.1, par=0, flip=False, bob={'fa2': 0.007})
        WL['LOCK']['flee_pair'] = dict(dir=os.path.join(SPRD, 'c_ph_flee_pair'), seq=['fa1', 'fa2', 'fa3', 'fa2'], cyc=1.00,
                                       phase=0.6, par=1, flip=False, bob={'fa2': 0.006})
    # B2: one far bird gliding straight across the sky, once, from BV 360
    if BURNED and CAMN == 'ch8v':
        bird = mesh_from('glider', [(0, 0.35, 0), (0.9, -0.1, 0.12), (0.05, -0.05, 0), (-0.9, -0.1, 0.12), (-0.05, -0.05, 0)],
                         [(0, 2, 1), (0, 3, 4)], '#3a3633')
        p0 = KPOS + KFWD * 260 - KRIGHT * 120 + Vector((0, 0, 48))
        p1 = KPOS + KFWD * 240 + KRIGHT * 140 + Vector((0, 0, 52))
        for f in KF:
            u = (f - 360) / 180.0
            bird.location = p0.lerp(p1, min(1.2, max(-0.2, u)))
            bird.rotation_euler = (0, 0.05 * math.sin(f / 9.0), math.atan2(p1.y - p0.y, p1.x - p0.x) - math.pi / 2)
            bird.hide_render = not (0.0 <= u <= 1.0)
            for dp in ('location', 'rotation_euler', 'hide_render'):
                bird.keyframe_insert(dp, frame=f)
        _const(bird)
    # B3: 6-8 pale ash flecks drifting through the frame
    if BURNED and CAMN == 'ch8step':
        (p0, l0, _), _, _, _ = CH8_CAMS['ch8step']
        p0, l0 = Vector(p0), Vector(l0)
        fw = (l0 - p0).normalized()
        rgt = Vector((fw.y, -fw.x, 0)).normalized()
        ra = random.Random(890)
        for k in range(7):
            fl_ = ico(f'ash_fleck{k}', (0, 0, 0), 0.006, '#e4e1da', 1, (1.4, 1.0, 0.4))
            dep, lat0, z0 = ra.uniform(1.6, 3.4), ra.uniform(-0.7, 0.4), ra.uniform(0.25, 0.75)
            vx, vz, ph = ra.uniform(0.05, 0.12), ra.uniform(-0.04, -0.01), ra.uniform(0, 6.28)
            for f in KF:
                t = TQ[f]
                fl_.location = p0 + fw * dep + rgt * (lat0 + vx * t + 0.03 * math.sin(t * 1.3 + ph)) + Vector((0, 0, z0 - p0.z + vz * t + 0.025 * math.sin(t * 0.9 + ph)))
                fl_.rotation_euler = (t * 2.0 + ph, t * 1.3, 0)
                fl_.keyframe_insert('location', frame=f)
                fl_.keyframe_insert('rotation_euler', frame=f)
            _const(fl_)
    # ch 12: the ember in the nearest ash bed, and the smoke veil the push passes through
    if BURNED and EMBER:
        cp = Vector(CH8_CAMS[CAMN][0][0]) if CAMN in CH8_CAMS else KPOS
        site = min(ASH_SITES, key=lambda s_: (s_[1] - cp).length)
        c_ = site[1]
        em_ = emis_mat('ember', '#ff7a2a', 6.0)
        for k in range(5):
            a_ = k * 1.3
            e = ico(f'ember{k}', (c_.x + 0.4 * math.cos(a_), c_.y + 0.4 * math.sin(a_), c_.z - 0.05), 0.06 + 0.02 * (k % 2), '#ff7a2a', 1, (1.4, 1.0, 0.5))
            e.data.materials[0] = em_
        lt = bpy.data.lights.new('ember_glow', 'POINT')
        lt.color, lt.energy, lt.shadow_soft_size = (1.0, 0.48, 0.16), 60.0, 0.3
        lo = bpy.data.objects.new('ember_glow', lt)
        sc.collection.objects.link(lo)
        lo.location = (c_.x, c_.y, c_.z + 0.25)
        rf_ = random.Random(895)
        for f in KF:
            lt.energy = 60.0 * (1 + 0.2 * math.sin(2 * math.pi * TQ[f] / 3.1) * rf_.uniform(0.6, 1.0))
            lt.keyframe_insert('energy', frame=f)
    if VEIL:
        (p0, l0, _), _, _, _ = CH8_CAMS.get(CAMN, ((tuple(KPOS), tuple(KPOS + KDIR), 50), None, None, 0))
        p0, l0 = Vector(p0), Vector(l0)
        fw = (l0 - p0).normalized()
        vm = veil_mat()
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=tuple(p0 + fw * 1.5))
        v = bpy.context.active_object
        v.name = 'veil'
        v.scale = (6.0, 4.0, 1.0)
        v.rotation_euler = (math.pi / 2, 0, math.atan2(fw.y, fw.x) - math.pi / 2)
        v.data.materials.append(vm)
        v.visible_shadow = False
        for f in KF:
            v.color = (1, 1, 1, 0.9 * max(0.0, 1.0 - TQ[f] / 2.0))
            v.keyframe_insert('color', frame=f)
        _const(v)
    print('PH_TOWN3 ch8:', 'CH8V' if CH8V else '', 'BURNED' if BURNED else '', 'FLEE' if FLEE else '', len(ASH_SITES), 'ash sites,',
          len(threads), 'smoke threads', flush=True)


def emis_mat(name, col, s):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = lin(col)
    em.inputs['Strength'].default_value = s
    nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs[0])
    return m


def veil_mat():
    """a soft smoke sheet: pale, its alpha = the object's colour alpha x a cloudy noise x a soft edge"""
    m = bpy.data.materials.new('veil')
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n_)
    N_ = nt.nodes.new
    em, tr, mx = N_('ShaderNodeEmission'), N_('ShaderNodeBsdfTransparent'), N_('ShaderNodeMixShader')
    em.inputs['Color'].default_value = lin('#d8d3c8')
    em.inputs['Strength'].default_value = 0.9
    tc, nz, oi = N_('ShaderNodeTexCoord'), N_('ShaderNodeTexNoise'), N_('ShaderNodeObjectInfo')
    nz.inputs['Scale'].default_value = 2.5
    nt.links.new(tc.outputs['Generated'], nz.inputs['Vector'])
    m1, m2 = N_('ShaderNodeMath'), N_('ShaderNodeMath')
    m1.operation = m2.operation = 'MULTIPLY'
    nt.links.new(nz.outputs['Fac'], m1.inputs[0])
    m1.inputs[1].default_value = 1.6
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(oi.outputs['Alpha'], m2.inputs[1])
    nt.links.new(m2.outputs[0], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    m.blend_method, m.shadow_method = 'BLEND', 'NONE'
    return m
