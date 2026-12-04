# Ep 3 ch 8 set A (ch8_BUILDSPEC.md section 4): the line outside Manila, Feb 5-6 1899, a grey dry-season morning, after
# the first battles. A generic curving trench (no place name, no number): a circle, centre (26, 0), radius 26, built
# from theta -50 to +100 deg; P(theta) = (26 - 26 cos, 26 sin). Outer (west) side: firing step, wattle, parapet and berm;
# inner (east): a low parados, bamboo roots, the thicket inside the arc. Dry cracked paddies west and south, a Spanish
# timber blockhouse at (4.5, 38.5), a far church tower 600 m off, palms, low grey ranges. Left behind: straw hats (two
# salakots, three with a rayadillo band), a bamboo water tube, cartridge cases, a broken ladder. Nobody lies anywhere.
#
#   blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py --python ep3/blender/ch8_trench.py -- <out> [scale%] [mode]
#   CAM  a1   the line, wide: 50 mm, a 2.4 m track right over 262 frames; nobody in it; a kite crosses from frame 120
#        a2   down in the trench: 85 mm f/2, hero hat sharp, rack to the two volunteers walking away along the berm
#             (frames 94-118), push 0.4 m and a slow pan right (see NOTES_ch8.md: the spec's bearing 14 looks into the wall)
#   MODE still (FRAME=n|last, or FRAMES=a,b) | move;  A2_TH, A2_L0, A2_L1, W_TH0 override the A2 camera / walkers
import os
HERE = os.path.dirname(os.path.abspath(__file__))
CAMN = os.environ.get('CAM', 'a1')
exec(compile(open(os.path.join(HERE, 'ch8_kit.py'), encoding='utf-8').read(), os.path.join(HERE, 'ch8_kit.py'), 'exec'))

R0, CXC = 26.0, Vector((26.0, 0.0))
TH0, TH1 = -50.0, 100.0


def PT(th, rho, z=0.0):
    """the trench's polar frame: th in degrees, rho metres outward (west) of the centreline"""
    a = math.radians(th)
    return Vector((26.0 - (R0 + rho) * math.cos(a), (R0 + rho) * math.sin(a), z))


def polar(x, y):
    d = Vector((x, y)) - CXC
    r = d.length
    th = math.degrees(math.atan2(d.y, -d.x))
    return th, r - R0


rr = random.Random(1899)
# palette: slate-brown, ochre, damp base earth; dry paddy; straw; bamboo
E1, E2, E3 = '#5b5348', '#7a6a52', '#3f3a34'
FLOOR, FLOOR2, RUNNEL = '#6e6354', '#625849', '#4a443b'
CLOD = ['#6e6050', '#7a6a52', '#635647', '#84735a']
MUD1, MUD2, CRACK = '#a69a82', '#b3a78e', '#5c544a'
STUB = ['#cfc29a', '#bfb08a', '#d8cca6']
STRAW1, STRAW2, BAND = '#d2bd88', '#b89a5a', '#5d7391'
GREENS = [mixhex('#7d8f4c', '#8a8a84', 0.3), mixhex('#5f7040', '#8a8a84', 0.3), mixhex('#6c7f45', '#8a8a84', 0.3)]
CULM = ['#9a9a62', '#8a8c58', '#a8a46c']

# ================================================================ the trench, its parapet and berm: one lofted mesh
# profile (rho, z) from the far inner side to the far outer side
PROF = [(-2.6, 0.0), (-1.8, 0.16), (-1.2, 0.25), (-0.88, 0.06), (-0.66, -0.55), (-0.5, -1.18), (-0.45, -1.3), (-0.12, -1.31), (0.18, -1.3),
        (0.45, -1.3), (0.47, -0.92), (0.87, -0.9), (0.92, -0.4), (0.97, 0.02), (1.1, 0.5), (1.3, 0.88), (1.65, 0.93), (2.0, 0.87),
        (2.6, 0.46), (3.3, 0.02), (4.2, 0.0)]
KIND = ['ground', 'parados', 'parados', 'lip', 'wall_i', 'wall_i', 'wall_i', 'floor', 'floor', 'floor', 'step', 'step', 'wall_o', 'wall_o',
        'berm_i', 'berm_i', 'crest', 'crest', 'berm_o', 'berm_o', 'ground']
# slabs: the spade work, 0.4-0.9 m along the arc; loophole notches in the crest, three per 10 m
S_TOT = math.radians(TH1 - TH0) * R0
slabs, s = [0.0], 0.0
while s < S_TOT:
    s += rr.uniform(0.4, 0.9)
    slabs.append(min(s, S_TOT))
ths = sorted(set([TH0 + math.degrees(v / R0) for v in slabs] + [TH0 + (TH1 - TH0) * k / 300 for k in range(301)]))
notches = []
s = 1.5
while s < S_TOT:
    notches.append(TH0 + math.degrees(s / R0))
    s += rr.uniform(2.6, 4.2)
tm = MB()
rows = []
for i, th in enumerate(ths):
    s_ = math.radians(th - TH0) * R0
    slab = max(k for k, v in enumerate(slabs) if v <= s_ + 1e-6)
    rj = random.Random(slab * 31 + 7)
    rv = random.Random(i * 97 + 3)
    end = min(1.0, (th - TH0) / 6.0, (TH1 - th) / 6.0)       # (the last metres at each end shallow out into the ground)
    row = []
    for k, (rho, z) in enumerate(PROF):
        kd = KIND[k]
        if kd.startswith('wall') or kd in ('step', 'lip'):
            rho += rv.uniform(-0.05, 0.05) + rj.uniform(-0.05, 0.05)
            z += rv.uniform(-0.04, 0.04)
        elif kd in ('crest', 'berm_i', 'berm_o', 'parados'):
            z += rv.uniform(-0.06, 0.06) + rj.uniform(-0.05, 0.05)
            if kd == 'crest' and any(abs(th - n) < math.degrees(0.16 / R0) for n in notches):
                z -= 0.28                                     # a loophole notch
        z *= end if z < 0 else (0.3 + 0.7 * end)
        row.append(PT(th, rho, z))
    rows.append((row, slab, th))
SLABCOL = {}
for i in range(len(rows) - 1):
    (ra, slab, th), (rb, _, _) = rows[i], rows[i + 1]
    rs_ = random.Random(slab * 13 + 1)
    tone = SLABCOL.setdefault(slab, (rs_.choice((E1, E2, E1)), rs_.choice((E2, E1, E3)), rs_.choice(CLOD)))
    for k in range(len(PROF) - 1):
        kd = KIND[k]
        q = [ra[k], ra[k + 1], rb[k + 1], rb[k]]
        if kd in ('floor',):
            col = FLOOR if (i // 3 + k) % 4 else FLOOR2
        elif kd.startswith('wall'):
            col = E3 if (k in (5, 6) and kd == 'wall_i') or k == 12 and rs_.random() < 0.4 else (tone[0] if k % 2 else tone[1])
        elif kd == 'step':
            col = tone[1] if k == 10 else FLOOR
        elif kd in ('crest', 'berm_i', 'berm_o', 'parados', 'lip'):
            col = tone[2] if (k + slab) % 3 else CLOD[(slab + k) % 4]
        else:
            col = MUD1
        tm.poly(q, [(0, 1, 2, 3)], col)
tm.build('trench')
# the drainage runnel and the prints on the floor; ash-pale dust where boots trod
fl = MB()
for th in [TH0 + 3 + k * 0.5 for k in range(int((TH1 - TH0 - 6) / 0.5))]:
    a, b = PT(th, -0.28, -1.295), PT(th + 0.5, -0.28, -1.295)
    nrm = (PT(th, 1, 0) - PT(th, 0, 0)).normalized() * 0.06
    fl.poly([a - nrm, a + nrm, b + nrm, b - nrm], [(0, 1, 2, 3)], RUNNEL)
rp = random.Random(41)
for k in range(260):
    th = rp.uniform(TH0 + 4, TH1 - 4)
    c = PT(th, rp.uniform(-0.3, 0.35), -1.296)
    an = math.radians(-th) + rp.uniform(-0.3, 0.3)
    L, W = (0.13, 0.05) if k % 3 else (0.11, 0.045)          # boot / bare foot
    fl.poly([(c.x + L * math.cos(an + 6.283 * i / 6) * (1.0 if i % 3 else 0.8), c.y + W * math.sin(an + 6.283 * i / 6) * 1.0, c.z) for i in range(6)],
            [(0, 1, 2, 3, 4, 5)], '#5a5245' if k % 2 else '#7a6f5e')
fl.build('trench_floor_marks')

# the wattle revetment on the outer wall: split bamboo woven between stakes every 0.8 m (theta -20..5 and 25..50)
wt = MB()
for (a0, a1) in ((-20.0, 5.0), (25.0, 50.0)):
    st = math.degrees(0.8 / (R0 + 0.9))
    stakes = [a0 + k * st for k in range(int((a1 - a0) / st) + 1)]
    for th in stakes:
        wt.cyl(PT(th, 0.9, -0.95), PT(th, 0.93, 0.7), 0.035, 0.03, '#8a7a56', n=5)
    for j in range(16):
        z = -0.88 + j * 0.095
        for k in range(len(stakes) - 1):
            off = 0.045 if (j + k) % 2 else -0.0
            pa, pb = PT(stakes[k], 0.86 + off, z), PT(stakes[k + 1], 0.86 + 0.045 - off, z)
            up = Vector((0, 0, 0.038))
            wt.poly([pa, pb, pb + up, pa + up], [(0, 1, 2, 3), (3, 2, 1, 0)], ('#b8a070', '#a68f62', '#c4ad7c')[(j + k) % 3])
wt.build('wattle')
# bamboo stakes showing in the parapet; clods on the berm
bt = MB()
for k in range(70):
    th = rr.uniform(TH0 + 5, TH1 - 5)
    p = PT(th, rr.uniform(1.0, 2.2), 0.5)
    bt.cyl(p, p + Vector((rr.uniform(-0.1, 0.1), rr.uniform(-0.1, 0.1), rr.uniform(0.5, 0.75))), 0.03, 0.025, '#9a8a60', n=4)
bt.build('parapet_stakes')
clods = [Lumps(), Lumps(), Lumps()]
for k in range(320):
    th = rr.uniform(TH0 + 3, TH1 - 3)
    rho = rr.uniform(1.0, 3.2)
    z = 0.9 - max(0.0, rho - 2.0) * 0.7 if rho > 1.3 else 0.5
    p = PT(th, rho, z)
    clods[k % 3].add(p, rr.uniform(0.05, 0.13), (1.2, 1.0, 0.6), 2000 + k)
for k in range(3):
    clods[k].build(f'clods{k}', CLOD[k])
# bamboo roots breaking through the inner wall (the plate), and hanging over its lip
roots = Soup()
for k in range(55):
    th = rr.uniform(-25, 75)
    p = PT(th, -0.62 + rr.uniform(-0.05, 0.05), rr.uniform(-0.9, -0.1))
    q = p
    for j in range(rr.randint(3, 6)):
        nq = q + Vector((0, 0, 0)) + (PT(th, 0, 0) - PT(th, -1, 0)).normalized() * rr.uniform(0.05, 0.18) + Vector((rr.uniform(-0.12, 0.12), rr.uniform(-0.12, 0.12), -rr.uniform(0.05, 0.25)))
        roots.tube(q, nq, 0.025 - 0.003 * j, n=4, r1=0.02 - 0.003 * j)
        q = nq
roots.build('roots', '#5e5040')

# ================================================================ the ground: dry paddies with a hole for the trench
def inside_band(x, y, pad=0.0):
    th, rho = polar(x, y)
    return TH0 - 1 < th < TH1 + 1 and -2.6 - pad < rho < 4.2 + pad


gm = MB()
G = 1.0
XS = [-60 + G * i for i in range(int(130 / G) + 1)]
YS = [-60 + G * j for j in range(int(130 / G) + 1)]
for i in range(len(XS) - 1):
    for j in range(len(YS) - 1):
        x0, x1, y0, y1 = XS[i], XS[i + 1], YS[j], YS[j + 1]
        cx_, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
        if inside_band(cx_, cy_, -0.2):
            continue
        th, rho = polar(cx_, cy_)
        col = MUD2 if (i * 7 + j * 3) % 5 else MUD1
        if TH0 < th < TH1 and rho < -2.4:                     # (inside the arc: the thicket's floor, darker)
            col = '#7d7563'
        gm.poly([(x0, y0, -0.01), (x1, y0, -0.01), (x1, y1, -0.01), (x0, y1, -0.01)], [(0, 1, 2, 3)], col)
E_ = 9000.0
for (x0, y0, x1, y1) in ((-E_, -E_, E_, -60), (-E_, 70, E_, E_), (-E_, -60, -60, 70), (70, -60, E_, 70)):
    gm.poly([(x0, y0, -0.02), (x1, y0, -0.02), (x1, y1, -0.02), (x0, y1, -0.02)], [(0, 1, 2, 3)], '#a89c84')
gm.build('paddy_ground')
# cracked mud: a jittered grid of plates (two tones) with dark cracks, where A1 sees the ground close
A1P = Vector((-9.0, -20.0))
cm_ = MB()
rc = random.Random(77)
CS = 0.42
nodes = {}
for i in range(-60, 61):
    for j in range(-10, 70):
        nodes[i, j] = Vector((A1P.x + i * CS + rc.uniform(-0.12, 0.12), A1P.y + j * CS + rc.uniform(-0.12, 0.12)))
for i in range(-60, 60):
    for j in range(-10, 69):
        c_ = (nodes[i, j] + nodes[i + 1, j + 1]) / 2
        v = c_ - A1P
        if v.length < 1.0 or v.length > 26:
            continue
        brg = math.degrees(math.atan2(v.x, v.y))
        if not (-12 < brg < 64) or inside_band(c_.x, c_.y, 0.2):
            continue
        pts = [nodes[i, j], nodes[i + 1, j], nodes[i + 1, j + 1], nodes[i, j + 1]]
        cen = sum(pts, Vector((0.0, 0.0))) / 4
        sh = [cen + (p - cen) * 0.9 for p in pts]            # the plate, shrunk: the crack shows round it
        cm_.poly([(p.x, p.y, 0.012 + rc.uniform(0, 0.02)) for p in sh], [(0, 1, 2, 3)], MUD1 if rc.random() < 0.45 else MUD2)
        cm_.poly([(p.x, p.y, 0.002) for p in pts], [(0, 1, 2, 3)], CRACK)
cm_.build('cracked_mud')
# dikes: low banks every 25-35 m (none across the trench); the near dike 1.5 m in front of A1's lens
dk = MB()
def dike(a, b, h=0.4, w=1.2, col='#8c7d62'):
    a, b = Vector(a), Vector(b)
    d = (b - a)
    n_ = max(1, int(d.length / 1.5))
    nrm = Vector((-d.y, d.x)).normalized()
    for k in range(n_):
        p0, p1 = a + d * k / n_, a + d * (k + 1) / n_
        if inside_band(p0.x, p0.y, 0.6) or inside_band(p1.x, p1.y, 0.6):
            continue
        j0, j1 = random.Random(k * 7 + int(a.x * 13)).uniform(-0.05, 0.05), random.Random(k * 7 + 1 + int(a.x * 13)).uniform(-0.05, 0.05)
        prof = [(-w / 2 - 0.25, -0.01), (-w / 2 + 0.25, h + j0), (w / 2 - 0.25, h + j1), (w / 2 + 0.25, -0.01)]
        vs = [(p.x + nrm.x * o, p.y + nrm.y * o, z) for p in (p0, p1) for o, z in prof]
        dk.poly(vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], col if k % 3 else '#97876a')
for k in range(-4, 5):
    dike((-80, -40 + k * 29 + 6), (90, -38 + k * 29 + 8))
    dike((-50 + k * 31, -80), (-48 + k * 31, 90))
A1F = Vector((math.sin(math.radians(26)), math.cos(math.radians(26))))
A1R = Vector((A1F.y, -A1F.x))
nd0 = A1P + A1F * 1.6 - A1R * 6.0
nd1 = A1P + A1F * 2.2 + A1R * 6.0
dike(nd0, nd1, h=0.38, w=1.1, col='#8a7b60')
dk.build('dikes')
# rice stubble: pale tufts in rows 0.25 m apart, on the near dike and the paddy before A1
stb = [Soup(), Soup(), Soup()]
rs_ = random.Random(91)
for i in range(-36, 37):
    for j in range(0, 70):
        p = A1P + A1R * (i * 0.25) + A1F * (1.0 + j * 0.25) + Vector((rs_.uniform(-0.05, 0.05), rs_.uniform(-0.05, 0.05)))
        if rs_.random() < 0.35 or inside_band(p.x, p.y, 0.3):
            continue
        dd = (p - A1P).length
        if dd > 18:
            continue
        ond = abs((p - nd0).dot(Vector((-(nd1 - nd0).y, (nd1 - nd0).x)).normalized())) < 0.4
        z0 = 0.37 if ond else 0.015
        for b in range(4):
            an = rs_.uniform(0, 6.283)
            h = rs_.uniform(0.07, 0.13) * (1.5 if ond else 1.0)
            stb[b % 3].face([(p.x - 0.012 * math.cos(an), p.y - 0.012 * math.sin(an), z0), (p.x + 0.012 * math.cos(an), p.y + 0.012 * math.sin(an), z0),
                             (p.x + rs_.uniform(-0.04, 0.04), p.y + rs_.uniform(-0.04, 0.04), z0 + h)])
STUBS = [stb[k].build(f'stubble{k}', STUB[k]) for k in range(3)]

# ================================================================ the bamboo thicket inside the arc
culm_s = [Soup(), Soup(), Soup()]
leaf_s = [Soup(), Soup(), Soup()]
node_s = Soup()
LEAF_TOPS = []
rb = random.Random(1700)
clumps = []
th = -38.0
while th < 92:
    clumps.append((th, rb.uniform(-4.2, -9.0)))
    th += rb.uniform(5.5, 9.0)
for ci, (cth, crho) in enumerate(clumps):
    c0 = PT(cth, crho)
    for k in range(rb.randint(5, 8)):
        base = c0 + Vector((rb.uniform(-0.9, 0.9), rb.uniform(-0.9, 0.9), -0.05))
        h = rb.uniform(8.0, 12.0)
        out = (c0 - PT(cth, crho - 1)).normalized()           # leaning outward, toward the trench
        lean = out * rb.uniform(0.05, 0.25) + Vector((rb.uniform(-0.08, 0.08), rb.uniform(-0.08, 0.08), 0))
        snap = len(LEAF_TOPS) % 23 == 5 and ci % 3 == 1      # (three snapped and hanging: the shellfire)
        segs = int(h / 0.45)
        pts = []
        for j in range(segs + 1):
            u = j / segs
            pts.append(base + Vector((0, 0, h * u)) + lean * h * u ** 1.6)
        if snap:
            cut = int(segs * rb.uniform(0.45, 0.6))
            hang = pts[:cut + 1]
            d_ = (out + Vector((0, 0, -1.4))).normalized()
            for j in range(segs - cut):
                hang.append(hang[-1] + d_ * 0.45 + Vector((0, 0, -0.05 * j)))
            pts = hang
        for j in range(len(pts) - 1):
            r_ = 0.06 * (1 - 0.5 * j / len(pts))
            culm_s[(j + k) % 3 if j % 2 else 0].tube(pts[j], pts[j + 1], r_, n=5, r1=r_ * 0.97)
            if j % 1 == 0:
                node_s.tube(pts[j + 1] - Vector((0, 0, 0.02)), pts[j + 1] + Vector((0, 0, 0.02)), r_ * 1.15, n=5)
        if snap:
            continue
        # leaf sprays on the upper part: narrow blades in fans
        for j in range(int(len(pts) * 0.35), len(pts), 1):
            p = pts[j]
            for q in range(rb.randint(2, 4)):
                an = rb.uniform(0, 6.283)
                L = rb.uniform(0.3, 0.6)
                dirv = Vector((math.cos(an), math.sin(an), rb.uniform(-0.5, 0.1))).normalized()
                twig = p + dirv * L
                for b in range(rb.randint(3, 6)):
                    a2 = an + rb.uniform(-0.8, 0.8)
                    ll = rb.uniform(0.22, 0.34)
                    tip = twig + Vector((math.cos(a2) * ll, math.sin(a2) * ll, -rb.uniform(0.08, 0.22)))
                    side = Vector((-math.sin(a2), math.cos(a2), 0)) * 0.025
                    leaf_s[(b + q) % 3].face([twig - side, twig + side, tip])
                LEAF_TOPS.append((twig, 1.0))
for k in range(3):
    culm_s[k].build(f'culms{k}', CULM[k])
    leaf_s[k].build(f'bamboo_leaves{k}', GREENS[k])
node_s.build('culm_nodes', '#7a7a4c')

# ================================================================ the blockhouse: a Spanish timber blockhouse, 5 x 5 m
bh = MB()
BX, BY = 4.5, 38.5
rbh = random.Random(55)
PLANK = ['#8f8a80', '#7d786e', '#9a948a', '#868076']
for k in range(10):                                           # stone footing, coursed, two greys
    z0, z1 = k * 0.1, (k + 1) * 0.1
for course in range(4):
    z0, z1 = course * 0.25, (course + 1) * 0.25
    x = -2.6 + (0.3 if course % 2 else 0)
    for side in range(4):
        n_ = 6
        for b in range(n_):
            u0, u1 = -2.6 + 5.2 * b / n_ + 0.02, -2.6 + 5.2 * (b + 1) / n_ - 0.02
            col = ('#9a968c', '#86827a')[(b + course + side) % 2]
            if side == 0:
                bh.box(BX + u0, BY - 2.62, z0, BX + u1, BY - 2.5, z1 - 0.015, col)
            elif side == 1:
                bh.box(BX + 2.5, BY + u0, z0, BX + 2.62, BY + u1, z1 - 0.015, col)
            elif side == 2:
                bh.box(BX + u0, BY + 2.5, z0, BX + u1, BY + 2.62, z1 - 0.015, col)
            else:
                bh.box(BX - 2.62, BY + u0, z0, BX - 2.5, BY + u1, z1 - 0.015, col)
bh.box(BX - 2.5, BY - 2.5, 0, BX + 2.5, BY + 2.5, 1.0, '#5a564f')
# the lower storey: horizontal planks with seams, corner posts, slits
def planks(x0, y0, x1, y1, z0, z1, rot, n_):
    for k in range(n_):
        za, zb = z0 + (z1 - z0) * k / n_, z0 + (z1 - z0) * (k + 1) / n_ - 0.018
        col = PLANK[rbh.randrange(4)]
        if rot == 'x':
            bh.box(x0, y0, za, x1, y1, zb, col)
        else:
            bh.box(x0, y0, za, x1, y1, zb, col)
L0, L1 = 1.0, 3.6
for (x0, y0, x1, y1) in ((-2.45, -2.45, 2.45, -2.35), (2.35, -2.45, 2.45, 2.45), (-2.45, 2.35, 2.45, 2.45), (-2.45, -2.45, -2.35, 2.45)):
    planks(BX + x0, BY + y0, BX + x1, BY + y1, L0, L1, 'x', 11)
bh.box(BX - 2.3, BY - 2.3, L0, BX + 2.3, BY + 2.3, L1, '#3a3630')
for sx in (-1, 1):
    for sy in (-1, 1):
        bh.box(BX + sx * 2.45 - 0.12, BY + sy * 2.45 - 0.12, L0, BX + sx * 2.45 + 0.12, BY + sy * 2.45 + 0.12, L1 + 2.5, '#6e6a62')
# the split corner post (south-west): a dark crack
bh.box(BX - 2.58, BY - 2.58, L0 + 0.3, BX - 2.55, BY - 2.4, L1 + 1.6, '#2a2724')
for k in range(3):                                            # horizontal loophole slits, lower storey (no windows, no door this side)
    bh.box(BX - 1.6 + k * 1.4, BY - 2.47, 2.4, BX - 1.0 + k * 1.4, BY - 2.42, 2.55, '#1e1c1a')
    bh.box(BX - 2.47, BY - 1.6 + k * 1.4, 2.4, BX - 2.42, BY - 1.0 + k * 1.4, 2.55, '#1e1c1a')
# the upper storey overhanging 0.4 m all round, its joists showing, slits; a hipped roof of weathered planks
U0, U1 = L1 + 0.15, L1 + 2.5
for k in range(9):
    y = -2.6 + k * 0.65
    bh.box(BX - 2.95, BY + y - 0.07, L1, BX + 2.95, BY + y + 0.07, L1 + 0.15, '#5e5a52')
for (x0, y0, x1, y1) in ((-2.85, -2.85, 2.85, -2.75), (2.75, -2.85, 2.85, 2.85), (-2.85, 2.75, 2.85, 2.85), (-2.85, -2.85, -2.75, 2.85)):
    planks(BX + x0, BY + y0, BX + x1, BY + y1, U0, U1, 'x', 9)
bh.box(BX - 2.7, BY - 2.7, U0, BX + 2.7, BY + 2.7, U1, '#3a3630')
for k in range(4):
    bh.box(BX - 2.1 + k * 1.2, BY - 2.87, U0 + 1.1, BX - 1.55 + k * 1.2, BY - 2.82, U0 + 1.24, '#1e1c1a')
    bh.box(BX - 2.87, BY - 2.1 + k * 1.2, U0 + 1.1, BX - 2.82, BY - 1.55 + k * 1.2, U0 + 1.24, '#1e1c1a')
RZ0, RZ1 = U1, U1 + 2.0
E = 3.35
for (ax, ay, bx_, by_) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
    for k in range(8):                                        # the roof in plank strips running down the slope
        u0, u1 = k / 8, (k + 1) / 8
        a = Vector((BX + E * (ax + (bx_ - ax) * u0), BY + E * (ay + (by_ - ay) * u0), RZ0))
        b = Vector((BX + E * (ax + (bx_ - ax) * u1), BY + E * (ay + (by_ - ay) * u1), RZ0))
        top = Vector((BX, BY, RZ1))
        bh.poly([a, b, top.lerp(b, 0.02), top.lerp(a, 0.02)], [(0, 1, 2, 3)], PLANK[(k + ax) % 4])
bh.build('blockhouse')

# ================================================================ far: a church tower 600 m off, palm lines, low ranges
A1B = 26.0
tw = A1P + Vector((math.sin(math.radians(22)), math.cos(math.radians(22)))) * 600
far = MB()
far.box(tw.x - 3, tw.y - 3, 0, tw.x + 3, tw.y + 3, 16, '#c9c4b6')
far.box(tw.x - 2.6, tw.y - 2.6, 16, tw.x + 2.6, tw.y + 2.6, 21, '#c2bdb0')
far.poly([(tw.x - 2.8, tw.y - 2.8, 21), (tw.x + 2.8, tw.y - 2.8, 21), (tw.x, tw.y, 25)], [(0, 1, 2)], '#a89c8c')
far.poly([(tw.x + 2.8, tw.y - 2.8, 21), (tw.x + 2.8, tw.y + 2.8, 21), (tw.x, tw.y, 25)], [(0, 1, 2)], '#9a8e80')
far.box(tw.x - 1.0, tw.y - 3.05, 17.0, tw.x + 1.0, tw.y - 2.95, 19.6, '#6f6a62')
far.box(tw.x - 9, tw.y + 2, 0, tw.x + 9, tw.y + 30, 11, '#c4bfb2')
far.build('far_church')
pt_ = [Soup(), Soup()]
pf_ = Soup()
rpf = random.Random(303)
for dist, n_ in ((200.0, 40), (350.0, 60), (520.0, 50)):
    for k in range(n_):
        brg = rpf.uniform(-30, 80)
        d = dist + rpf.uniform(-25, 25)
        p = A1P + Vector((math.sin(math.radians(brg)), math.cos(math.radians(brg)))) * d
        if inside_band(p.x, p.y, 4):
            continue
        h = rpf.uniform(10, 17)
        top = Vector((p.x + rpf.uniform(-1, 1), p.y + rpf.uniform(-1, 1), h))
        pt_[k % 2].tube((p.x, p.y, 0), top, 0.25, n=4, r1=0.18)
        for f_ in range(8):
            an = 6.283 * f_ / 8 + rpf.uniform(-0.3, 0.3)
            L = rpf.uniform(3.0, 4.2)
            tip = top + Vector((math.cos(an) * L, math.sin(an) * L, -rpf.uniform(0.8, 2.2)))
            mid = top.lerp(tip, 0.5) + Vector((0, 0, 0.5))
            side = Vector((-math.sin(an), math.cos(an), 0)) * 0.45
            pf_.face([top, mid + side, tip, mid - side])
pt_[0].build('far_palm_trunks', '#8a8476')
pt_[1].build('far_palm_trunks2', '#7e786a')
pf_.build('far_palm_fronds', '#6a7552')
# far tree clumps on the plain (bamboo and mango masses) and the low grey ranges
ftr = [Lumps(), Lumps()]
for k in range(260):
    brg = rpf.uniform(-60, 110)
    d = rpf.uniform(140, 1600)
    p = A1P + Vector((math.sin(math.radians(brg)), math.cos(math.radians(brg)))) * d
    if inside_band(p.x, p.y, 8) or (p - Vector((4.5, 38.5))).length < 12:
        continue
    r_ = rpf.uniform(3, 8)
    ftr[k % 2].add((p.x, p.y, r_ * 0.5), r_, (1.4, 1.2, 0.8), 5000 + k)
ftr[0].build('far_trees0', '#6d7458')
ftr[1].build('far_trees1', '#7a7f62')
rg = MB()
for k in range(14):
    brg = -60 + k * 13
    d = rpf.uniform(3500, 6000)
    c_ = A1P + Vector((math.sin(math.radians(brg)), math.cos(math.radians(brg)))) * d
    w = rpf.uniform(1500, 2600)
    h = rpf.uniform(140, 320)
    tang = Vector((math.cos(math.radians(brg)), -math.sin(math.radians(brg))))
    pts = [c_ + tang * (w * (u - 0.5)) for u in (0.0, 0.25, 0.5, 0.75, 1.0)]
    hs = [0, h * rpf.uniform(0.6, 0.9), h, h * rpf.uniform(0.5, 0.85), 0]
    for j in range(4):
        rg.poly([(pts[j].x, pts[j].y, -5), (pts[j + 1].x, pts[j + 1].y, -5), (pts[j + 1].x, pts[j + 1].y, hs[j + 1]), (pts[j].x, pts[j].y, hs[j])],
                [(0, 1, 2, 3)], ('#a6a8a4', '#9da09c', '#b0b1ab')[(k + j) % 3])
rg.build('ranges')

# ================================================================ the things left behind: hats, a water tube, cases, a ladder
HATS = []


def hat(name, loc, yaw=0.0, tilt=(0.0, 0.0), kind='brim', band=False, warm=1.0, nick=True, seed=0):
    """a straw hat: 16 radial segments in 3 rings in two straw tones, a crown, a nick in the brim; or a conical salakot"""
    rh = random.Random(seed)
    m = MB()
    t1 = STRAW1 if warm == 1.0 else mixhex(STRAW1, '#e0b450', 0.35)
    t2 = STRAW2 if warm == 1.0 else mixhex(STRAW2, '#c98a2a', 0.35)
    if kind == 'brim':
        rings = [0.09, 0.14, 0.18, 0.21]
        cut = rh.randrange(16)
        for ri in range(3):
            for k in range(16):
                if nick and ri == 2 and k == cut:
                    continue
                a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
                r0, r1 = rings[ri], rings[ri + 1]
                z0, z1 = 0.012 * (2 - ri) / 2, 0.012 * (2 - ri - 1) / 2 - 0.004 * ri
                q = [(r0 * math.cos(a0), r0 * math.sin(a0), z0), (r1 * math.cos(a0), r1 * math.sin(a0), z1),
                     (r1 * math.cos(a1), r1 * math.sin(a1), z1), (r0 * math.cos(a1), r0 * math.sin(a1), z0)]
                m.poly(q, [(0, 1, 2, 3), (3, 2, 1, 0)], t1 if (k + ri) % 2 else t2)
        for k in range(12):                                   # the crown: a low dome in strips
            a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
            for (ra, za, rb_, zb) in ((0.09, 0.012, 0.085, 0.07), (0.085, 0.07, 0.05, 0.1), (0.05, 0.1, 0.0, 0.108)):
                m.poly([(ra * math.cos(a0), ra * math.sin(a0), za), (ra * math.cos(a1), ra * math.sin(a1), za), (rb_ * math.cos(a1), rb_ * math.sin(a1), zb),
                        (rb_ * math.cos(a0), rb_ * math.sin(a0), zb)], [(0, 1, 2, 3)], t2 if k % 2 else t1)
        if band:
            m.cyl((0, 0, 0.012), (0, 0, 0.038), 0.093, 0.091, BAND, n=12, caps=False)
    else:                                                     # the salakot: a shallow cone, a finial
        for ri in range(3):
            for k in range(16):
                a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
                r0, r1 = 0.25 * ri / 3, 0.25 * (ri + 1) / 3
                z0, z1 = 0.16 * (1 - ri / 3), 0.16 * (1 - (ri + 1) / 3)
                m.poly([(r0 * math.cos(a0), r0 * math.sin(a0), z0), (r1 * math.cos(a0), r1 * math.sin(a0), z1),
                        (r1 * math.cos(a1), r1 * math.sin(a1), z1), (r0 * math.cos(a1), r0 * math.sin(a1), z0)], [(0, 1, 2, 3), (3, 2, 1, 0)],
                       t1 if (k + ri) % 2 else t2)
        m.cyl((0, 0, 0.15), (0, 0, 0.2), 0.02, 0.012, '#8a6a3a', n=6)
    ob = m.build(name)
    ob.location = loc
    ob.rotation_euler = (tilt[0], tilt[1], yaw)
    HATS.append(ob)
    return ob


# A1: five on the berm crest (two nearest readable), scattered, some tipped
for k, (th, rho, yaw, tx, ty, kind, band) in enumerate(((-22, 1.55, 0.3, 0.15, -0.1, 'brim', True), (-14, 1.75, 1.1, -0.2, 0.25, 'salakot', False),
                                                        (-3, 1.5, 2.0, 0.1, 0.0, 'brim', False), (12, 1.8, 0.7, 0.3, 0.1, 'brim', True),
                                                        (31, 1.6, 2.6, -0.1, 0.2, 'brim', False))):
    p = PT(th, rho, 0.99)
    hat(f'hat_berm{k}', p, yaw, (tx, ty), kind, band, seed=10 + k)
# a broken bamboo ladder against the inner wall at theta 20 (three rungs); a split-bamboo water tube on the floor
lad = MB()
for s_ in (-0.22, 0.22):
    a = PT(20 + math.degrees(s_ / R0), -0.42, -1.3)
    b = PT(20 + math.degrees(s_ / R0), -0.75, -0.05 if s_ < 0 else -0.55)
    lad.cyl(a, b, 0.035, 0.03, '#a8946c', n=5)
for k in range(3):
    u = 0.25 + k * 0.25
    a = PT(20 - math.degrees(0.22 / R0), -0.42 - 0.33 * u, -1.3 + 1.25 * u)
    b = PT(20 + math.degrees(0.22 / R0), -0.42 - 0.33 * u, -1.3 + 1.25 * u)
    if k == 2:
        b = a.lerp(b, 0.55) + Vector((0, 0, -0.08))           # the top rung snapped
    lad.cyl(a, b, 0.025, 0.025, '#b8a070', n=4)
lad.build('ladder')
SETPIECES = {}
# ---- A2 camera (see the header): on the trench floor, the look panning right with the push
# round 2 (coordinator): on the trench's inner lip, 1 m up, looking along it at the two walkers going away round the bend
# (3/4 back), 50 mm; the trench and the far wattle are the mid-ground; the hero hat on the parados at the frame's edge
A2_TH = float(os.environ.get('A2_TH', '-5'))
A2_RHO = float(os.environ.get('A2_RHO', '-1.3'))
A2_L0 = float(os.environ.get('A2_L0', '0.0'))
A2_L1 = float(os.environ.get('A2_L1', '4.0'))
A2_PITCH = float(os.environ.get('A2_PITCH', '-3.0'))
A2_LENS = float(os.environ.get('A2_LENS', '50'))
A2P = PT(A2_TH, A2_RHO, float(os.environ.get('A2_Z', '1.2')))


def a2_hat_spot(dist, rho, z):
    """the point on (rho, z) about `dist` metres ahead of the A2 camera along the trench"""
    th = A2_TH + math.degrees(dist / R0)
    for _ in range(6):
        p = PT(th, rho, z)
        d = (p - A2P).length
        th += math.degrees((dist - d) / R0)
    return PT(th, rho, z), th


h1, th1 = a2_hat_spot(float(os.environ.get('HAT1_D', '5.0')), 0.6, -0.9)
hat('hat1_hero', h1 + Vector((0, 0, 0.2)), math.radians(-th1) + 0.4, (math.radians(-72), 0.15), 'brim', True, warm=1.15, seed=1)
# (hat 1 tipped against the wall, crown out: stood on its brim edge, leaning back toward the wall)
h1ob = HATS[-1]
wall_out = (PT(th1, 1, 0) - PT(th1, 0, 0)).normalized()
h1ob.rotation_euler = (0, 0, 0)
h1ob.rotation_mode = 'QUATERNION'
up = (-wall_out * 0.35 + Vector((0, 0, 0)) + (A2P - h1).normalized() * 1.0)
up.z = 0.0
up = (-(A2P - h1).normalized()).lerp(wall_out, 0.5).normalized()        # the crown points back toward the camera-ish
fwd_c = (A2P - h1).normalized()
fwd_c.z = 0
fwd_c.normalize()
q = Vector((0, 0, 1)).rotation_difference((fwd_c * 0.55 + Vector((0, 0, 0.83))).normalized())
h1ob.rotation_quaternion = q
h1ob.location = h1 + Vector((0, 0, 0.12)) + wall_out * 0.1
# round 2: the hero hat lies on the parados at the bottom-right edge of the frame, crown up, tipped
hb_ = math.radians(A2_L0 + float(os.environ.get('HAT1_BRG', '16')))
h1 = Vector((A2P.x + 5.0 * math.sin(hb_), A2P.y + 5.0 * math.cos(hb_), 0.15))
h1ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector((0.25, -0.2, 1.0)).normalized())
h1ob.location = h1
h2, _ = a2_hat_spot(8.0, 0.05, -1.29)
hat('hat2', h2, 1.4, (0.05, -0.08), 'brim', False, seed=2)
h3, _ = a2_hat_spot(11.5, -0.2, -1.29)
hat('hat3_salakot', h3, 0.6, (0.25, 0.1), 'salakot', False, seed=3)
h4, _ = a2_hat_spot(14.0, 0.68, -0.9)
hat('hat4', h4, 2.2, (-0.15, 0.1), 'brim', True, seed=4)
h5, _ = a2_hat_spot(19.0, 1.6, 0.92)
hat('hat5', h5, 0.2, (0.1, 0.2), 'brim', False, seed=5)
# the water tube at 9.5 m, a cord on it
tp, tth = a2_hat_spot(9.5, 0.2, -1.255)
tdir = (PT(tth + 1.5, 0.35, -1.255) - tp).normalized()
tb = MB()
tb.cyl(tp - tdir * 0.45, tp + tdir * 0.45, 0.045, 0.045, '#a8a860', n=8)
for u in (-0.3, 0.1, 0.4):
    tb.cyl(tp + tdir * (u - 0.012), tp + tdir * (u + 0.012), 0.05, 0.05, '#8a8a48', n=8)
tb.cyl(tp + tdir * 0.42, tp + tdir * 0.42 + Vector((0.08, 0.15, -0.03)), 0.006, 0.006, '#6a5a40', n=3)
tb.build('water_tube')
# 30 brass cases in three loose scatters 7-10 m from the camera
cs = MB()
rcs = random.Random(808)
for g in range(3):
    c_, _ = a2_hat_spot(7.0 + g * 1.4, rcs.uniform(-0.25, 0.3), -1.296)
    for k in range(10):
        p = c_ + Vector((rcs.uniform(-0.35, 0.35), rcs.uniform(-0.35, 0.35), 0.004))
        an = rcs.uniform(0, 6.283)
        d = Vector((math.cos(an), math.sin(an), 0)) * 0.028
        cs.cyl(p - d, p + d, 0.0045, 0.0042, '#b8923a', n=6)
cs.build('cases')

# ================================================================ smoke: low soft sheets drifting west to east
smm = FX['soft_mat']('trench_smoke', '#e6e2d8', '#c4c2ba', alpha=0.13, shadows=False)
SHEETS = []
rsm = random.Random(515)
for k in range(7):
    c_ = A1P + A1F * rsm.uniform(22, 70) + A1R * rsm.uniform(-25, 30)
    c_ = Vector((c_.x, c_.y, rsm.uniform(0.2, 1.2)))
    if (c_.to_2d() - Vector((4.5, 38.5))).length < 25:
        c_ += Vector((18.0, -14.0, 0.0))                      # (not over the blockhouse: it read as a ghost house)
    L = rsm.uniform(20, 60)
    sh = FX['bank'](f'smoke_sheet{k}', tuple(c_), L, smm, seed=600 + k, n=6, height=rsm.uniform(0.7, 1.4))
    for ob_ in sh:                                            # (flattened into sheets about their own centres)
        c0 = sum((v.co for v in ob_.data.vertices), Vector()) / max(1, len(ob_.data.vertices))
        ob_.data.transform(Matrix.Translation(-c0))
        ob_.location = c0
        ob_.scale = (1.0, 0.5, 0.55)
    SHEETS.append((sh, c_, 0.35 * rsm.uniform(0.8, 1.2)))
    if CAMN == 'a2':
        for ob_ in sh:
            ob_.hide_render = True
bk, bth = a2_hat_spot(30.0, 4.5, 1.6)
bank_c = PT(55, 9.0, 2.2)
smb_ = FX['soft_mat']('bank_smoke', '#f0ece2', '#cfccc2', alpha=0.62, shadows=False)
sh = FX['bank']('smoke_bank', tuple(bank_c), 34.0, smb_, seed=650, n=6, height=5.0)
if True:                                                      # (round 2: the bank read as hard pale sheets from both cameras; the far fire's smoke replaces it)
    for ob_ in sh:
        ob_.hide_render = True
SHEETS.append((sh, bank_c, 0.12))
for sh, c_, v in SHEETS:
    obs = sh if isinstance(sh, (list, tuple)) else [sh]
    for ob in obs:
        if ob is None:
            continue
        b0 = ob.location.copy()
        for f in KF:
            ob.location = b0 + Vector((v * f / FPS, 0.02 * f / FPS, 0))
            ob.keyframe_insert('location', frame=f)
        _const(ob)
# a kite gliding straight across A1's sky, right to left, from frame 120
if CAMN == 'a1':
    kite = mesh_from('kite', [(0, 0.3, 0), (1.0, -0.1, 0.1), (0.1, -0.05, 0), (-1.0, -0.1, 0.1), (-0.1, -0.05, 0), (0, -0.45, 0)],
                     [(0, 2, 1), (0, 3, 4), (2, 5, 4)], '#4a4640')
    p0 = (A1P + A1F * 180 + A1R * 95).to_3d() + Vector((0, 0, 42))
    p1 = (A1P + A1F * 190 - A1R * 110).to_3d() + Vector((0, 0, 46))
    for f in range(0, NK, 2):
        u = (f - ED['BEATS']['a1']['kite']) / 260.0
        kite.location = p0.lerp(p1, min(1.1, max(-0.1, u)))
        kite.rotation_euler = (0.08 * math.sin(f / 13.0), 0.1 * math.sin(f / 17.0), math.atan2(p1.y - p0.y, p1.x - p0.x) - math.pi / 2)
        kite.hide_render = u < 0 or u > 1
        for dp in ('location', 'rotation_euler', 'hide_render'):
            kite.keyframe_insert(dp, frame=f)
    _const(kite)

# ================================================================ wind: bamboo leaves and tips, the stubble shivering on the gust
GUST = (5.0 + 1.0, 1.2, 2.5)                                    # (about 5 s into the shot body)
from mathutils import kdtree
kd = kdtree.KDTree(len(LEAF_TOPS))
for i, (t_, L_) in enumerate(LEAF_TOPS):
    kd.insert(t_, i)
kd.balance()
lw = lambda p: min(1.0, 0.3 + (kd.find(p)[2] / 0.4))
for k in range(3):
    wind(bpy.data.objects.get(f'bamboo_leaves{k}'), lw, 0.12, 2.0, 2.4, seed=21 + k, gust=GUST)
    wind(bpy.data.objects.get(f'bamboo_leaves{k}'), lw, 0.08, 2.5, 1.8, axis='Y', mid=0.5, seed=31 + k, gust=GUST)
    wind(bpy.data.objects.get(f'culms{k}'), lambda p: max(0.0, p.z / 11.0) ** 2, 0.25, 9.0, 2.2, seed=41 + k, gust=GUST)
wind(bpy.data.objects.get('culm_nodes'), lambda p: max(0.0, p.z / 11.0) ** 2, 0.25, 9.0, 2.2, seed=41, gust=GUST)
for k, ob in enumerate(STUBS):
    if ob:
        wind(ob, lambda p: min(1.0, max(0.0, (p.z % 1.0) - 0.0) / 0.12), 0.02, 0.8, 1.0, seed=51 + k, gust=(GUST[0], 0.8, 6.0))

# ================================================================ the walkers (A2): two 1899 volunteers, 3/4 back (H kit)
WALK = []
if CAMN == 'a2':
    C_ = P['COSTUMES']
    C_['us_vol99'] = dict(coat='#27324b', skin='#d6ae8a', hair='#8a7a5f', legs='#8ea2b9', shoes='#3a2f26', parts=[])
    W_TH0 = float(os.environ.get('W_TH0', '22'))
    for k, (rad, v, lag, ph) in enumerate(((28.4, 1.0, 0.0, 0), (28.7, 0.96, 2.2, 3))):
        root, arm = person(f'vol{k}', 'us_vol99', tuple(PT(W_TH0, rad - R0, 0.6)), 0)
        stand(arm, max(NK, 2), k=k * 1.7)
        root['walk_phase'] = ph
        th_of = lambda f, rad=rad, v=v, lag=lag: W_TH0 + math.degrees((v * f / FPS - lag) / rad)
        for f in range(NK):
            th = th_of(f)
            p = PT(th, rad - R0, 0.0)
            th_, rho_ = polar(p.x, p.y)
            p.z = 0.9 - max(0.0, (rad - R0) - 2.0) * 0.7 - 0.02     # on the berm's back slope, 0.3 m under the crest
            root.location = p
            root.keyframe_insert('location', frame=f)
        WALK.append((root, th_of, rad))
    print('A2 walkers from theta', W_TH0, 'at 1.00 / 0.96 m/s', flush=True)

# ================================================================ round 2 (coordinator): A1's life, no violence
# the line is held: volunteers sitting and standing on the parapet at the near bend (a third of the frame), a line of
# campaign hats and rifle barrels resting along the far parapet, a guidon, smoke from a distant fire, birds; puddles and
# green tufts in the cracked mud.
def pick(name, facing_deg, foot, campt, group=None):
    d, st, cells = sset(name)
    tab = st['pose_bearings'][group] if group else st.get('turn')
    f = Vector((math.sin(math.radians(facing_deg)), math.cos(math.radians(facing_deg))))
    cc = (Vector(campt).to_2d() - Vector(foot).to_2d()).normalized()
    a = math.degrees(math.atan2(f.x * cc.y - f.y * cc.x, f.dot(cc)))
    best = min(tab, key=lambda t: abs((a - t[0] + 180) % 360 - 180))
    return best[1], bool(best[2])


def outward(th):
    v = PT(th, 1, 0) - PT(th, 0, 0)
    return math.degrees(math.atan2(v.x, v.y))


if CAMN == 'a1':
    A1C = Vector((-7.9, -20.5, 1.4))
    rl_ = random.Random(1898)
    # the near group on the crest (theta -20 .. -8): standing (facing out over the paddy, some turned to talk) and seated
    for k, (th, rho, kind, turn) in enumerate(((-19.5, 1.75, 's', 25), (-17.0, 1.55, 'p', 0), (-14.6, 1.8, 's', -40), (-12.2, 1.6, 'p', 15),
                                               (-10.0, 1.85, 's', 60), (-7.8, 1.6, 's', -20))):
        foot = PT(th, rho, 0.93)
        face = outward(th) + turn
        if kind == 'p':
            cell, flip = pick('us_vol99', face, foot, A1C, 'pa')
        else:
            cell, flip = pick('us_vol99', face, foot, A1C)
        scard(f'vol_a1_{k}', 'us_vol99', cell, flip, tuple(foot), tuple(A1C), height=1.72, size=rl_.uniform(0.97, 1.03),
              breath=(0.006, rl_.uniform(3.8, 5.0), rl_.uniform(0, 6)))
    # the far line: men on the firing step, only their campaign hats over the crest; rifles resting on the parapet
    rif = MB()
    for k, th in enumerate([1.5 + 4.6 * i for i in range(9)]):
        foot = PT(th, 0.62, -0.5)
        cell, flip = pick('us_vol99', outward(th) + rl_.uniform(-30, 30), foot, A1C)
        scard(f'vol_line{k}', 'us_vol99', cell, flip, tuple(foot), tuple(A1C), height=1.72, breath=(0.005, 4.4, k))
        if k % 2 == 0:
            a_ = PT(th + 0.6, 0.85, 0.35)
            b_ = PT(th + 0.9, 2.35, 1.12)
            rif.cyl(a_, a_.lerp(b_, 0.55), 0.028, 0.026, '#4a3424', n=5)            # the stock and fore-end
            rif.cyl(a_.lerp(b_, 0.55), b_, 0.012, 0.011, '#2a2a2c', n=5)            # the barrel, resting on the crest
    rif.build('rifles_resting')
    # a guidon on its staff by the near group (plain swallowtail, red over white, no lettering)
    gp = PT(-15.8, 1.3, 0.9)
    cyl('guidon_staff', tuple(gp), tuple(gp + Vector((0.05, 0, 2.9))), 0.025, 0.02, '#5a4632', n=5)
    tip = gp + Vector((0.05, 0, 2.85))
    dirg = Vector((math.sin(math.radians(80)), math.cos(math.radians(80)), 0))
    gv, gf = [], []
    for i in range(7):
        u = i / 6
        x_ = tip + dirg * (0.9 * u)
        gv += [x_ + Vector((0, 0, 0)), x_ + Vector((0, 0, -0.27)), x_ + Vector((0, 0, -0.54 + (0.18 * max(0, u - 0.7) / 0.3)))]
    for i in range(6):
        a = i * 3
        gf.append((a, a + 3, a + 4, a + 1))
        gf.append((a + 1, a + 4, a + 5, a + 2))
    gd = mesh_from('guidon', gv, gf, '#b23a32')
    gd.data.materials.append(mat('#ece6d8'))
    for pi, poly in enumerate(gd.data.polygons):
        poly.material_index = pi % 2
    wind(gd, lambda p: min(1.0, (p - tip).length / 0.9), 0.12, 1.2, 2.6, axis='Y', mid=0.5, seed=61)
if CAMN in ('a1', 'a2'):
    # smoke from a distant fire, far out over the paddies (left of the blockhouse)
    fsm = FX['soft_mat']('far_fire_smoke', '#a8a49c', '#6e6a66', alpha=0.6, shadows=False)
    fb = A1P + Vector((math.sin(math.radians(-6)), math.cos(math.radians(-6)))) * 380
    ff_ = FX['Plume']('far_fire', (fb.x, fb.y, 2.0), fsm, n=22, r0=3.0, r1=26.0, rise=110.0, drift=(45.0, 12.0, 0.0), life=14.0, seed=707, sub=1)
    ff_.key(KF, [40.0 + TQ[f] for f in KF])
    # birds: three small dark shapes flying straight across at different heights and times (the kite is the fourth)
    for k, (f0, h, sp, side) in enumerate(((10, 30, 1.0, 1), (70, 22, 1.3, -1), (170, 38, 0.9, 1))):
        bd = mesh_from(f'bird{k}', [(0, 0.18, 0), (0.45, -0.05, 0.06), (0.05, -0.03, 0), (-0.45, -0.05, 0.06), (-0.05, -0.03, 0)],
                       [(0, 2, 1), (0, 3, 4)], '#3a3836')
        q0 = (A1P + A1F * (90 + 30 * k) + A1R * 70 * side).to_3d() + Vector((0, 0, h))
        q1 = (A1P + A1F * (100 + 30 * k) - A1R * 70 * side).to_3d() + Vector((0, 0, h + 4))
        for f in range(0, NK, 2):
            u = (f - f0) / (200.0 * sp)
            bd.location = q0.lerp(q1, min(1.1, max(-0.1, u)))
            bd.rotation_euler = (0, 0.35 * math.sin(f * 0.9 + k) if (f // 12) % 3 else 0, math.atan2(q1.y - q0.y, q1.x - q0.x) - math.pi / 2)
            bd.scale = (1.0, 1.0, 1.0 + 0.6 * math.sin(f * 1.3 + k))
            bd.hide_render = u < 0 or u > 1
            for dp in ('location', 'rotation_euler', 'scale', 'hide_render'):
                bd.keyframe_insert(dp, frame=f)
        _const(bd)
    # puddles (glossy, catching the grey sky) and green tufts in the cracked mud
    pzm = bpy.data.materials.new('puddle_a1')
    pzm.use_nodes = True
    bs_ = pzm.node_tree.nodes['Principled BSDF']
    bs_.inputs['Base Color'].default_value = lin('#3e3c38')
    bs_.inputs['Roughness'].default_value = 0.04
    bs_.inputs['Specular IOR Level'].default_value = 0.8
    rp_ = random.Random(717)
    for k in range(7):
        c_ = A1P + A1F * rp_.uniform(3.0, 11.0) + A1R * rp_.uniform(-4.0, 3.0)
        if inside_band(c_.x, c_.y, 0.5):
            continue
        rx, ry, n = rp_.uniform(0.35, 1.1), rp_.uniform(0.25, 0.6), 10
        pz = mesh_from(f'puddle_a1_{k}', [(c_.x + rx * math.cos(6.283 * i / n) * rp_.uniform(0.8, 1.1), c_.y + ry * math.sin(6.283 * i / n) * rp_.uniform(0.8, 1.1), 0.035)
                                         for i in range(n)], [tuple(range(n))], '#3e3c38')
        pz.data.materials[0] = pzm
    gt = [Soup(), Soup()]
    for k in range(260):
        c_ = A1P + A1F * rp_.uniform(1.5, 16.0) + A1R * rp_.uniform(-7.0, 7.0)
        if inside_band(c_.x, c_.y, 0.3):
            continue
        for b in range(rp_.randint(4, 8)):
            an, hh = rp_.uniform(0, 6.283), rp_.uniform(0.1, 0.3)
            gt[b % 2].face([(c_.x - 0.015 * math.cos(an), c_.y - 0.015 * math.sin(an), 0.02), (c_.x + 0.015 * math.cos(an), c_.y + 0.015 * math.sin(an), 0.02),
                            (c_.x + rp_.uniform(-0.08, 0.08), c_.y + rp_.uniform(-0.08, 0.08), 0.02 + hh)])
    for k in range(2):
        ob_ = gt[k].build(f'tufts_a1_{k}', ('#7d8a52', '#6a7a46')[k])
        wind(ob_, lambda p: min(1.0, max(0.0, p.z / 0.3)), 0.04, 1.0, 1.2, seed=71 + k, gust=(GUST[0], 0.8, 3.0))

# ================================================================ light: overcast, a soft low key from the east
SUN_DIR = Vector((-math.sin(math.radians(100)) * math.cos(math.radians(15)), -math.cos(math.radians(100)) * math.cos(math.radians(15)), -math.sin(math.radians(15))))
RULES = {E1: (0.12, 2.0, None, 1.0), E2: (0.12, 2.0, None, 1.0), E3: (0.1, 2.0, None, 1.0), FLOOR: (0.08, 1.5, None, 1.0), FLOOR2: (0.08, 1.5, None, 1.0),
         MUD1: (0.06, 1.2, None, 1.0), MUD2: (0.06, 1.2, None, 1.0), CRACK: (0.0, 1.0, None, 1.0)}
for c in PLANK:
    RULES[c] = (0.1, 3.0, 0.12, 0.85)
for c in (STRAW1, STRAW2, BAND, '#b8923a'):
    RULES[c] = (0.0, 1.0, None, 1.0)
finish_light(SUN_DIR, 1.6, (0.98, 0.96, 0.92), 12.0, '#9aa4a6', '#d9d5c8', (40.0, 300.0, 0.62), '#d6d2c6', '#8e949c', 1.05 if CAMN == 'a1' else 1.7, rules=RULES,
             cascade=120.0 if CAMN == 'a1' else 60.0)

# ================================================================ cameras
if CAMN == 'a1':
    P0, P1 = Vector((-9.0, -20.0, 1.4)), Vector((-6.84, -21.05, 1.4))
    LD = Vector((math.sin(math.radians(26)) * math.cos(math.radians(1)), math.cos(math.radians(26)) * math.cos(math.radians(1)), math.sin(math.radians(1))))

    def path(f):
        u = (f) / (N - 1)
        u = 0.8 * smoother(u) + 0.2 * u                      # eased, still moving at both cuts
        p = P0.lerp(P1, u)
        return p, p + LD * 22.0
    cam, rig, aim = cam_rig(path, lambda f: 50.0, 4.0, lambda f, p: 22.0)
else:
    FWD = lambda b, pitch=A2_PITCH: Vector((math.sin(math.radians(b)) * math.cos(math.radians(pitch)), math.cos(math.radians(b)) * math.cos(math.radians(pitch)),
                                             math.sin(math.radians(pitch))))
    R94, R118 = ED['BEATS']['a2']['rack']

    def a2_look(f):
        u = f / (N - 1)
        u = 0.35 * smoother(u) + 0.65 * u                     # (mostly even: the walkers keep pace with it)
        return A2_L0 + (A2_L1 - A2_L0) * u

    def path(f):
        b = a2_look(f)
        u = f / (N - 1)
        u = 0.8 * smoother(u) + 0.2 * u
        p = A2P + Vector((math.sin(math.radians(b)), math.cos(math.radians(b)), 0)) * 0.4 * u
        return p, p + FWD(b) * 10.0

    def focus(f, p):
        dh = (h1 + Vector((0, 0, 0.15)) - p).length
        if WALK:
            root, th_of, rad = WALK[0]
            dw = (PT(th_of(f), rad - R0, 1.5) - p).length
        else:
            dw = 22.0
        if f <= R94:
            return dh
        if f >= R118:
            return dw
        u = smoother((f - R94) / (R118 - R94))
        return math.exp(math.log(dh) + (math.log(dw) - math.log(dh)) * u)
    cam, rig, aim = cam_rig(path, lambda f: A2_LENS, 2.8, focus)
    for f in (0, R94, R118, N - 1):
        if f < NK and WALK:
            root, th_of, rad = WALK[0]
            wp = PT(th_of(f), rad - R0, 0)
            p, _ = path(f)
            v = wp - p
            print('A2 f', f, 'look', round(a2_look(f), 1), 'walker1 bearing', round(math.degrees(math.atan2(v.x, v.y)), 1), 'dist', round(v.length, 1),
                  'focus', round(focus(f, p), 2), flush=True)
render('')
