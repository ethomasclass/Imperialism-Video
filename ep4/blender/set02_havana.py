# SET 2: Havana, May 20, 1902, the Plaza de Armas. CAM = s02_01 (the 45-star flag comes down), s02_02 (Cuba's flag goes up, the
# hats), s02_03 (the crane up to the harbour and the U.S. warship). Spec P/ep4/scenes/set02_havana_BUILDSPEC.md, log
# NOTES_set02.md, runner ep4/tools/set02.sh. Metres, +x east, +y north. The palace front is x = -45, facing east; plaza z 0.
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
SETN, TAG = 'set02', 'SET02'
CAMN = os.environ.get('CAM', 's02_01')
GREY = bool(os.environ.get('GREY'))
ED = {}
exec(compile(open(os.path.join(HERE, 'set02_edit.py'), encoding='utf-8').read(), 'set02_edit.py', 'exec'), ED)

# ------------------------------------------------------------------ the Ep 1 harbour (s02_03 only), executed first
KEEP_OBS = set()
OFF = Vector((530.0, -500.0, -2.2))           # havana.py's metres -> this plaza (the Fuerza lands at the plaza's north-east)
if CAMN == 's02_03':
    EP1 = os.path.join(HERE, '..', '..', 'ep1', 'blender')
    src = open(os.path.join(EP1, 'havana.py'), encoding='utf-8').read()
    src = src[:src.index('# ================================================================ shipping')]
    os.environ['LOOK'], os.environ['NO_MAINE'], os.environ['N'] = 'day', '1', '300'
    sv = sys.argv
    sys.argv = [sys.argv[0], '--', '/tmp/unused', '50', 'still']
    HV = {'__file__': os.path.join(EP1, 'havana.py'), '__name__': 'havana'}
    exec(compile(src, HV['__file__'], 'exec'), HV)
    sys.argv = sv
    sc0 = bpy.context.scene                           # the Ep 1 kit's mist compositor would veil everything: back to a plain pass-through
    sc0.use_nodes = False                              # (the other shots have no compositor either)
    for ob in bpy.data.objects:
        if ob.name not in ('sun', 'cam', 'target') and (ob.type == 'MESH' or ob.name == 'water_drift'):
            KEEP_OBS.add(ob.name)

# ------------------------------------------------------------------ light and colour script
# noon cheated lower: s02_01 sun 48 / 128; s02_02 sun 50 / 168 (behind the Cuban flag for the lens); s02_03 sun 46 / 140
LIGHT = dict(elev=48, az=128, e=5.6, col=(1.0, 0.93, 0.80), amb=0.62, amb_col=(0.42, 0.50, 0.82), haze='#cfd9d6', hk=2600.0,
             sky=[(0.0, '#dfe6d2'), (0.05, '#cfe0d4'), (0.14, '#9cc6cc'), (0.30, '#5c9dbd'), (0.48, '#3a7aa8'), (0.8, '#2a5c90')],
             glow='#ffe9b8', glow_k=0.5, glow_w=0.80, casc=170)
if CAMN == 's02_02':
    LIGHT.update(elev=44, az=146, e=6.0, col=(1.0, 0.91, 0.74), amb=0.60)
if CAMN == 's02_03':
    LIGHT.update(elev=42, az=158, casc=420, hk=4600.0, e=4.2, amb=.55, haze='#a3bfc4',
                 sky=[(0.0, '#b4d0ca'), (0.04, '#98c0c4'), (0.12, '#6ea6bb'), (0.26, '#4a8fb5'), (0.48, '#33709f'), (0.8, '#2a5c90')])
for part in ('set23_base.py', 'set23_kit.py'):
    exec(compile(open(os.path.join(HERE, part), encoding='utf-8').read(), part, 'exec'), globals())

WIND = 335.0
STAFF = Vector((-46.6, 0.0, 15.0))
ZP = 16.6                                   # the flag party's platform
TRUCK = 26.6
BREAK = ED['BREAK']

# ------------------------------------------------------------------ materials
M['stone'] = coursed(surf('h_stone', '#d9cba8', blot=0.13, facet=0.06, streak=0.22, grime=0.30, grime_h=1.6), 1.15, 0.48, depth=0.24, jitter=0.13)
M['trim'] = surf('h_trim', '#e9dec2', blot=0.10, facet=0.04, streak=0.20)
M['shade'] = coursed(surf('h_shade', '#6d6880', blot=0.22, facet=0.08, grime=0.4, grime_h=1.6), 1.2, 0.5, depth=0.2)
M['door'] = surf('h_door', '#4a3a3c', blot=0.18, joints={'axis': 'y', 'every': 0.24})
M['shut'] = surf('h_shut', '#4f8a86', blot=0.20, streak=0.3)
M['shut2'] = surf('h_shut2', '#6a9a6c', blot=0.20, streak=0.3)
M['glass'] = surf('h_glass', '#2c3444', rough=0.35, spec=0.3)
M['iron'] = surf('h_iron', '#2c2b30', blot=0.25)
M['pave'] = surf('h_pave', '#b3a385', blot=0.14, facet=0.09, plank={'w': 0.95, 'l': 1.5, 'axis': 'y', 'gap': 0.022})
M['walk'] = surf('h_walk', '#c4b08a', blot=0.20, facet=0.12, plank={'w': 1.5, 'l': 1.5, 'axis': 'y', 'gap': 0.04})
M['grass'] = surf('h_grass', '#6f8a45', blot=0.22, facet=0.18)
M['hedge'] = surf('h_hedge', '#466b38', blot=0.25, facet=0.25)
M['hedge2'] = surf('h_hedge2', '#5d8443', blot=0.25, facet=0.25)
M['fl_p'] = surf('h_flp', '#e58f8c', blot=0.1)
M['fl_w'] = surf('h_flw', '#f4ecd8', blot=0.05)
M['trunk'] = surf('h_trunk', '#b9ad97', blot=0.16, joints={'axis': 'z', 'every': 0.42}, streak=0.15)
M['leaf'] = surf('h_leaf', '#4f7f3c', blot=0.20, facet=0.16)
M['leaf2'] = surf('h_leaf2', '#7ba24b', blot=0.18, facet=0.16)
M['ochre'] = coursed(surf('h_ochre', '#e0b36c', blot=0.14, streak=0.25, grime=0.3, grime_h=1.5), 2.0, 0.9, depth=0.05, jitter=0.05)
M['rose'] = coursed(surf('h_rose', '#d99a86', blot=0.14, streak=0.25, grime=0.3, grime_h=1.5), 2.0, 0.9, depth=0.05, jitter=0.05)
M['sage'] = coursed(surf('h_sage', '#b7c2a2', blot=0.14, streak=0.25, grime=0.3, grime_h=1.5), 2.0, 0.9, depth=0.05, jitter=0.05)
M['tile'] = surf('h_tile', '#b5573c', blot=0.22, facet=0.14, joints={'axis': 'x', 'every': 0.34})
M['lime'] = surf('h_lime', '#c8ba99', blot=0.16, facet=0.08)
M['tile2'] = surf('h_tile2', '#97503c', blot=0.25, facet=0.14, joints={'axis': 'y', 'every': 0.34})
M['wood'] = surf('h_wood', '#a5814f', blot=0.16, grain='z')
M['white'] = surf('h_white', '#efe8d6', rough=0.5, blot=0.05)
M['brass'] = surf('h_brass', '#c79a45', rough=0.35, spec=0.5, blot=0.08)
M['rope'] = surf('h_rope', '#e6d8b4', blot=0.0, facet=0.0)
M['straw'] = surf('h_straw', '#cfae6c', blot=0.08)
M['band'] = surf('h_band', '#3a3238', blot=0.0)
M['b_blue'] = surf('h_bblue', '#2f55a0', blot=0.10)
M['b_red'] = surf('h_bred', '#c2373a', blot=0.10)
M['b_white'] = surf('h_bwhite', '#f1e9d4', blot=0.08)
M['bronze'] = surf('h_bronze', '#5c7d6c', blot=0.2, streak=0.3)
for k_ in ('stone', 'trim', 'shade', 'ochre', 'rose', 'sage', 'tile', 'lime', 'pave', 'leaf', 'leaf2', 'shut', 'shut2'):
    hazed(M[k_])
if GREY:
    g_ = surf('grey', '#b4b0a8', blot=0.0, facet=0.0)
    for k_ in list(M):
        M[k_] = g_


# ------------------------------------------------------------------ architecture
def arch_outline(w, pier, spring, H_):
    """one arcade bay: a wall panel w wide, H_ high, with a round arch opening between two half piers"""
    r = (w - 2 * pier) / 2
    pts = [(0, 0), (pier, 0), (pier, spring)]
    pts += [(w / 2 - r * math.cos(math.pi * i / 12), spring + r * math.sin(math.pi * i / 12)) for i in range(1, 12)]
    pts += [(w - pier, spring), (w - pier, 0), (w, 0), (w, H_), (0, H_)]
    return pts


def facade(name, loc, yaw, nb, bay, h1, h2, wall, seed, palace=False, depth=16.0, bunting=(), roof=None, deep=4.2, pier=1.05):
    """an arcaded two-storey front after the stereo view and the plate. Local x along the front, outward = -y"""
    rp = random.Random(seed)
    B = Builder(name).at(loc, yaw)
    W = nb * bay
    tr = M['trim']
    spring = h1 * 0.52
    top = h1 + h2
    ol = arch_outline(bay, pier, spring, h1)
    for i in range(nb):
        x = i * bay
        B.poly(wall, [(x + a, b) for a, b in ol], 0.0, 1.1)
        cx = x + bay / 2
        r = bay / 2 - pier
        for s in (-1, 1):                                              # imposts and the pier's plinth
            B.box(tr, cx + s * (r + pier / 2) - pier / 2 - .08, cx + s * (r + pier / 2) + pier / 2 + .08, -.10, 1.2, spring - .16, spring + .12)
            B.box(tr, cx + s * (r + pier / 2) - pier / 2 - .10, cx + s * (r + pier / 2) + pier / 2 + .10, -.14, 1.2, 0, .62)
        n = 13                                                        # voussoirs standing proud of the arch
        for j in range(n):
            a0, a1 = math.pi * (j + .06) / n, math.pi * (j + .94) / n
            q = [(cx - rr * math.cos(a), spring + rr * math.sin(a)) for rr, a in ((r, a0), (r + .42, a0), (r + .42, a1), (r, a1))]
            B.poly(tr, q, -.06 - (.07 if j == n // 2 else 0), .02)
        # behind the arch: the back wall's door or window, a lantern
        if i % 2 == (nb // 2) % 2:
            B.box(M['door'], cx - 1.0, cx + 1.0, deep - .12, deep, 0, 3.5)
            for u in (-.5, .5):
                for v in (.7, 1.7, 2.7):
                    B.box(M['iron'], cx + u - .34, cx + u + .34, deep - .16, deep - .1, v, v + .10)
        else:
            B.box(M['glass'], cx - .8, cx + .8, deep - .1, deep, 1.1, 3.3)
            for g in range(5):
                B.cyl(M['iron'], (cx - .7 + .35 * g, deep - .18, 1.05), (cx - .7 + .35 * g, deep - .18, 3.35), .025, n=4)
        # upper floor: pilasters, a framed window with louvred shutters, its balcony
        B.box(wall, x, x + bay, 0.0, .9, h1, top)
        for px in (x, x + bay):
            B.box(tr, px - .42, px + .42, -.22, .1, h1 + .1, top - .5)
            B.box(tr, px - .52, px + .52, -.30, .1, h1, h1 + .55)
            B.box(tr, px - .52, px + .52, -.30, .1, top - .95, top - .5)
        z0, z1 = h1 + .35, h1 + h2 * .62
        ww = .72
        B.box(M['glass'], cx - ww, cx + ww, -.03, .02, z0, z1)
        for s in (-1, 1):
            B.box(tr, cx + s * (ww + .14) - .14, cx + s * (ww + .14) + .14, -.14, .05, z0, z1 + .2)
        sh = M['shut'] if rp.random() < .7 or palace else M['shut2']
        op = rp.random()
        for s in (-1, 1):
            hx = cx + s * ww
            if op < .62:                                                # folded open against the wall
                B.box(sh, hx + (0.28 if s > 0 else -.28 - ww * .9), hx + (0.28 + ww * .9 if s > 0 else -.28), -.22, -.14, z0 + .05, z1)
                for q in range(9):
                    zz = z0 + .2 + q * (z1 - z0 - .3) / 9
                    B.box(sh, hx + (0.34 if s > 0 else -.34 - ww * .75), hx + (0.34 + ww * .75 if s > 0 else -.34), -.27, -.2, zz, zz + .09)
            else:
                B.box(sh, min(cx, hx), max(cx, hx), -.10, -.04, z0 + .05, z1)
                for q in range(9):
                    zz = z0 + .2 + q * (z1 - z0 - .3) / 9
                    B.box(sh, min(cx, hx) + .08, max(cx, hx) - .08, -.16, -.08, zz, zz + .09)
        if palace:                                                     # a pediment on brackets
            B.poly(tr, [(cx - 1.35, z1 + .28), (cx + 1.35, z1 + .28), (cx + 1.35, z1 + .44), (cx, z1 + 1.12), (cx - 1.35, z1 + .44)], -.34, .0)
            B.box(M['shade'], cx - .85, cx + .85, -.36, -.33, z1 + .42, z1 + .50)
        else:
            B.box(tr, cx - 1.1, cx + 1.1, -.28, .0, z1 + .2, z1 + .42)
        # the balcony: slab, brackets, iron rail
        bz = h1 + .18
        B.box(tr, cx - 1.75, cx + 1.75, -1.15, 0, bz - .18, bz)
        for s in (-1.3, 1.3):
            B.poly(tr, [(cx + s - .1, bz - .7), (cx + s + .1, bz - .7), (cx + s + .1, bz - .18), (cx + s - .1, bz - .18)], -.55, 0)
        B.box(M['iron'], cx - 1.72, cx + 1.72, -1.12, -1.05, bz + .95, bz + 1.02)
        B.box(M['iron'], cx - 1.72, cx + 1.72, -1.12, -1.07, bz + .12, bz + .17)
        for g in range(15):
            gx = cx - 1.7 + g * 3.4 / 14
            B.box(M['iron'], gx - .016, gx + .016, -1.11, -1.07, bz, bz + .98)
        if i in bunting:                                               # a fan of Cuba's colours over the rail
            for k_, (mm, rr) in enumerate((('b_blue', 1.55), ('b_white', 1.08), ('b_red', .62))):
                q = [(cx + rr * math.cos(math.pi + math.pi * j / 12), bz + 1.0 + rr * .85 * math.sin(math.pi + math.pi * j / 12)) for j in range(13)]
                B.poly(M[mm], q, -1.20 - .03 * k_, -1.16 - .03 * k_)
    # the string course, the arcade's ceiling, floor and back wall, the cornice and parapet
    B.box(tr, -.2, W + .2, -.30, .2, h1 - .32, h1 + .02)
    B.box(M['shade'], 0, W, deep, deep + .4, 0, h1)
    B.box(M['shade'], 0, W, 1.0, deep + .1, h1 - .5, h1 - .2)
    B.box(M['pave'], -.4, W + .4, -.8, deep + .1, -.1, .16 if palace else .12)
    B.box(wall, 0, W, .8, depth, h1, top)
    for s_ in (0, W):                                                   # the end walls
        B.box(wall, s_ - (.0 if s_ == 0 else .9), s_ + (.9 if s_ == 0 else 0), .9, depth, 0, top)
    B.box(tr, -.4, W + .4, -.62, .3, top - .50, top - .22)
    B.box(tr, -.6, W + .6, -.92, .3, top - .22, top + .04)
    for k in range(int(W / .9)):
        B.box(tr, k * .9 + .2, k * .9 + .55, -.82, -.5, top - .42, top - .22)
    if palace:
        for i in range(nb):                                            # the balustrade, pedestals and urns
            if i == nb // 2:
                continue
            x = i * bay
            B.box(tr, x + .5, x + bay - .5, -.28, -.02, top + .04, top + .22)
            B.box(tr, x + .5, x + bay - .5, -.28, -.02, top + .98, top + 1.16)
            for k in range(13):
                bx = x + .75 + k * (bay - 1.5) / 12
                B.cyl(tr, (bx, -.15, top + .2), (bx, -.15, top + .6), .07, .13, n=6, caps=False)
                B.cyl(tr, (bx, -.15, top + .6), (bx, -.15, top + 1.0), .13, .06, n=6, caps=False)
        for i in range(nb + 1):
            x = i * bay
            B.box(wall, x - .5, x + .5, -.42, .5, top, top + 1.3)
            B.box(tr, x - .6, x + .6, -.52, .6, top + 1.3, top + 1.45)
            if i not in (nb // 2, nb // 2 + 1):
                B.cyl(tr, (x, 0, top + 1.45), (x, 0, top + 1.7), .14, .10, n=8)
                B.cyl(tr, (x, 0, top + 1.7), (x, 0, top + 2.1), .12, .34, n=8)
                B.cyl(tr, (x, 0, top + 2.1), (x, 0, top + 2.4), .34, .12, n=8)
    else:
        B.box(wall, 0, W, -.1, .25, top, top + .95)
        B.box(tr, -.1, W + .1, -.2, .35, top + .95, top + 1.1)
    if roof == 'tile':
        B.poly(M['tile'], [(-.5, top + .9), (W + .5, top + .9), (W + .5, top + 1.05), (-.5, top + 1.05)], .3, depth)
        bm_ = B.b(M['tile'])
        for (ya, za, yb, zb) in ((.2, top + 1.0, depth / 2, top + 3.6), (depth / 2, top + 3.6, depth, top + 1.0)):
            bm_.faces.new([bm_.verts.new(B.T @ Vector(p)) for p in ((-.5, ya, za), (W + .5, ya, za), (W + .5, yb, zb), (-.5, yb, zb))])
    else:
        B.box(M['lime'], 0.2, W - .2, .2, depth, top - .1, top + .12)
    B.done()
    return top


def palace():
    top = facade('palace', (-45.0, -31.5, 0), math.pi / 2, 9, 7.0, 7.4, 7.4, M['stone'], 3, palace=True, depth=26.0, bunting=(1, 3, 5, 7), pier=1.25)
    B = Builder('attic').at((-45.0, 0, 0), math.pi / 2)
    tr = M['trim']
    # the raised centre (the plate's attic block) that carries the staff and the platform
    B.box(M['stone'], -3.5, 3.5, -.45, 2.6, top, top + 1.55)
    B.box(tr, -3.75, 3.75, -.65, 2.8, top + 1.55, top + 1.8)
    for s in (-1, 1):
        B.poly(tr, [(s * 3.5, top), (s * 5.2, top), (s * 4.6, top + .5), (s * 4.2, top + 1.2), (s * 3.5, top + 1.5)][::s], -.35, .25)
    B.poly(tr, [(-.9, top + .2), (0, top - .1), (.9, top + .2), (.9, top + 1.2), (0, top + 1.42), (-.9, top + 1.2)], -.62, -.4)     # a blank shield
    # garlands between the arches' heads
    for i in range(10):
        x = -31.5 + i * 7.0
        for k in range(9):
            t = k / 8
            B.ball(M['hedge2' if k % 3 else 'fl_p'], (x - .9 + 1.8 * t, -.36, 6.2 - .55 * math.sin(math.pi * t)), .17, sub=1, jit=.2, seed=i * 10 + k)
    # the carved doorway in the centre bay
    B.box(tr, -1.7, -1.1, 3.6, 4.2, 0, 4.4)
    B.box(tr, 1.1, 1.7, 3.6, 4.2, 0, 4.4)
    B.poly(tr, [(-1.9, 4.4), (1.9, 4.4), (1.2, 5.2), (0, 5.6), (-1.2, 5.2)], 3.6, 4.2)
    # the platform: planks and a low rail at the back
    zt = ZP
    B.box(M['wood'], -3.3, 3.3, -.2, 2.5, zt - .14, zt)
    for k in (-2.9, 0, 2.9):
        B.cyl(M['wood'], (k, 2.4, zt), (k, 2.4, zt + 1.0), .05, n=6)
    B.box(M['wood'], -3.0, 3.0, 2.36, 2.44, zt + .95, zt + 1.03)
    B.done()
    # roof life behind: a stair hut, a water tank, chimneys
    B = Builder('proof')
    B.box(M['lime'], -60, -55, 8, 13, 14.8, 17.6)
    B.box(M['tile'], -60.4, -54.6, 7.6, 13.4, 17.6, 17.9)
    B.cyl(M['wood'], (-58, -14, 14.8), (-58, -14, 17.2), 1.3, 1.2, n=12)
    B.box(M['lime'], -66, -62, -24, -20, 14.8, 17.2)
    B.done()


def staff():
    B = Builder('staff')
    s = STAFF
    B.cyl(M['white'], (s.x, s.y, ZP - 1.5), (s.x, s.y, TRUCK), .13, .07, n=10)
    B.cyl(M['brass'], (s.x, s.y, TRUCK), (s.x, s.y, TRUCK + .14), .17, .17, n=10)
    B.ball(M['brass'], (s.x, s.y, TRUCK + .3), .19, sub=2)
    for a in (0.6, 2.2, 3.9, 5.5):                                       # timber braces (the stereo view's foot) and guys
        d = Vector((math.cos(a), math.sin(a), 0))
        B.cyl(M['wood'], s * 1 + d * 1.15 + Vector((0, 0, ZP - s.z)), Vector((s.x, s.y, ZP + 1.5)), .055, n=6)
        B.cyl(M['iron'], Vector((s.x, s.y, TRUCK - 2.6)), Vector((s.x, s.y, 15.0)) + d * 5.0, .012, n=4, caps=False)
    B.box(M['brass'], s.x + .1, s.x + .2, s.y - .12, s.y + .12, ZP + 1.0, ZP + 1.06)
    B.done()


def garden(skip_beds=()):
    B = Builder('plaza')
    B.box(M['pave'], -46, 75, -60, 48, -.4, 0)
    B.box(M['pave'], -240, 75, -240, 60, -.8, -.12)
    rp = random.Random(5)
    beds = [(-30, -14, -32, -14), (-30, -14, 12, 30), (12, 30, -32, -14), (12, 30, 12, 30)]
    B.box(M['walk'], -33, 33, -35, 33, -.2, .03)
    for i, (x0, x1, y0, y1) in enumerate(beds):
        if i in skip_beds:
            continue
        B.box(M['trim'], x0 - .3, x1 + .3, y0 - .3, y1 + .3, 0, .28)
        B.box(M['grass'], x0, x1, y0, y1, 0, .34)
        for (a, b, c, d) in ((x0, x1, y0, y0 + .9), (x0, x1, y1 - .9, y1), (x0, x0 + .9, y0, y1), (x1 - .9, x1, y0, y1)):
            n = int(max(b - a, d - c) / .8)
            for k in range(n):
                t = (k + .5) / n
                p = (a + (b - a) * (t if b - a > d - c else .5), c + (d - c) * (t if d - c > b - a else .5), .62)
                B.ball(M['hedge' if k % 4 else 'hedge2'], p, .56, (1, 1, .8), sub=1, jit=.14, seed=i * 100 + k)
                for q in range(3):
                    B.ball(M['fl_p' if rp.random() < .5 else 'fl_w'], (p[0] + rp.uniform(-.4, .4), p[1] + rp.uniform(-.4, .4), 1.05 + rp.uniform(-.06, .05)), .075, sub=1)
        for k in range(8):                                             # agaves and shrubs
            cx, cy = rp.uniform(x0 + 2, x1 - 2), rp.uniform(y0 + 2, y1 - 2)
            for j in range(9):
                a = j * .7 + rp.uniform(-.1, .1)
                B.cyl(M['leaf2' if j % 2 else 'leaf'], (cx, cy, .3), (cx + .8 * math.cos(a), cy + .8 * math.sin(a), 1.1 + .25 * (j % 3)), .12, .01, n=4)
        for (a, b) in (((x0 - .5, y0 - .5), (x1 + .5, y0 - .5)), ((x0 - .5, y1 + .5), (x1 + .5, y1 + .5)), ((x0 - .5, y0 - .5), (x0 - .5, y1 + .5)), ((x1 + .5, y0 - .5), (x1 + .5, y1 + .5))):
            L_ = math.hypot(b[0] - a[0], b[1] - a[1])
            for z in (.35, .72):
                B.cyl(M['iron'], (*a, z), (*b, z), .022, n=4)
            for k in range(int(L_ / 1.2) + 1):
                t = k * 1.2 / L_
                B.cyl(M['iron'], (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0), (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, .85), .028, n=4)
    # the centre: stepped marble plinth and a weathered figure
    for k in range(3):
        B.cyl(M['trim'], (0, 0, k * .22), (0, 0, k * .22 + .22), 3.2 - .55 * k, n=8)
    B.box(M['trim'], -.8, .8, -.8, .8, .66, 3.1)
    B.box(M['trim'], -.98, .98, -.98, .98, 3.1, 3.3)
    B.cyl(M['fl_w'], (0, 0, 3.3), (0, 0, 4.7), .46, .30, n=9)
    B.cyl(M['fl_w'], (0, 0, 4.7), (0, 0, 5.35), .36, .20, n=9)
    B.ball(M['fl_w'], (0, 0, 5.6), .20, sub=2)
    B.cyl(M['fl_w'], (0, .28, 5.1), (.5, .5, 5.0), .09, .07, n=6)
    # leaf litter, scuffs
    for k in range(260):
        x, y = rp.uniform(-42, 20), rp.uniform(-38, 34)
        a = rp.uniform(0, 6.28)
        s = rp.uniform(.05, .13)
        B.face(M['leaf2' if k % 3 else 'wood'], [(x + s * math.cos(a), y + s * math.sin(a), .045), (x - .5 * s * math.sin(a), y + .5 * s * math.cos(a), .05), (x - s * math.cos(a), y - s * math.sin(a), .045)])
    for (x, y) in ((-34.5, -34), (-34.5, 33), (-34.5, -11), (-34.5, 11), (34, -11), (34, 11)):    # lamp standards
        B.cyl(M['iron'], (x, y, 0), (x, y, .7), .16, .10, n=8)
        B.cyl(M['iron'], (x, y, .7), (x, y, 3.6), .06, .045, n=8)
        B.cyl(M['glass'], (x, y, 3.65), (x, y, 4.15), .13, .22, n=6)
        B.cyl(M['iron'], (x, y, 4.15), (x, y, 4.45), .26, .03, n=6)
    B.done()


PALMS = [(-15.8, -10.6, 10.5, 1), (-19.0, 8.6, 11.5, 2), (-24.8, 28.0, 8.6, 3), (-37.5, -26.0, 12.0, 4), (-37.0, 25.5, 12.5, 5), (14, -16, 11, 6), (16, 16, 12, 7),
         (28, -28, 12, 8), (28, 28, 11, 9)]


def palms(skip=()):
    for i, (x, y, h, s) in enumerate(PALMS):
        if i not in skip:
            palm(f'palm{i}', x, y, h, s, M['trunk'], M['leaf'], M['leaf2'], wind=WIND)


def neighbours(flat=False):
    facade('north', (-38.0, 36.0, 0), 0.0, 9, 5.6, 5.4, 5.2, M['ochre'], 11, depth=14, bunting=(2, 6), roof=None if flat else 'tile')
    facade('south', (14.0, -45.0, 0), math.pi, 9, 5.6, 5.4, 5.0, M['rose'], 12, depth=14, bunting=(3,), roof='tile')


# ------------------------------------------------------------------ people
CROWD = 'ep4_cuban_crowd'
MEN = {'pa1', 'pa3', 'pb1', 'pc1', 'pc3', 'pd1', 'pe1', 'pe3'}
WHO = {'pa1': 'A', 'pa2': 'B', 'pa3': 'C', 'pb1': 'D', 'pb2': 'E', 'pb3': 'F', 'pc1': 'D', 'pc2': 'B', 'pc3': 'C', 'pd1': 'G', 'pd2': 'H', 'pd3': 'I',
       'pe1': 'J', 'pe2': 'K', 'pe3': 'L'}
DOWN = {'pa1', 'pa3', 'pb1', 'pc1', 'pc3', 'pd1'}                       # cells with an arm-down twin
FRONT = ['pa1', 'pa2', 'pa3', 'pb1', 'pb2', 'pb3']
BACK = ['pc1', 'pc2', 'pc3', 'pd1', 'pd2', 'pd3', 'pe1', 'pe2', 'pe3']
VARS = ['', '_v1', '_v2', '_v3']
USED = []


def cast(foot, backs, ban=()):
    """(cell, variant) with no same person within 4 m and no same person + colour within 11 m"""
    pool = [(c, v) for c in (BACK if backs else FRONT) for v in VARS if c not in ban and not (c == 'pe1' and v in ('_v1', '_v2'))]
    R.shuffle(pool)

    def cost(q):
        s = 0.0
        for p, c, v in USED:
            d = (p - foot).length
            if WHO[c] == WHO[q[0]]:
                s += 30 * max(0, 1 - d / 4.0) + 4 * max(0, 1 - d / 9.0) + (12 * max(0, 1 - d / 11.0) if v == q[1] else 0)
            elif v and v == q[1]:
                s += .6 * max(0, 1 - d / 3.0)
        return s
    q = min(pool, key=cost)
    USED.append((foot, q[0], q[1]))
    return q


def scatter(n, zone, mind, avoid, seed, beds=((-30, -14, -32, -14), (-30, -14, 12, 30), (12, 30, -32, -14), (12, 30, 12, 30))):
    """n feet in zone(rp) -> (x, y), mind apart, clear of avoid [(x, y, r)] and the beds"""
    rp = random.Random(seed)
    out = []
    for _ in range(n * 60):
        if len(out) >= n:
            break
        x, y = zone(rp)
        if any(x0 - 1.0 < x < x1 + 1.0 and y0 - 1.0 < y < y1 + 1.0 for x0, x1, y0, y1 in beds):
            continue
        if math.hypot(x, y) < 4.0 or any(math.hypot(x - a, y - b) < r for a, b, r in avoid):
            continue
        if any(math.hypot(x - p.x, y - p.y) < mind for p in out):
            continue
        out.append(Vector((x, y, .03)))
    return out


def citizen(nm, foot, t_up=None, ban=(), q=None, height=None, backs=None, calm=False):
    """one of the crowd: watching the staff; at t_up the arm goes up and he or she bounces (two-beat, own phase)"""
    cam0 = cam_at(0)
    look = (STAFF - foot).to_2d().normalized()
    tc = (cam0 - foot).to_2d().normalized()
    ang = math.degrees(math.acos(max(-1, min(1, look.dot(tc)))))
    if backs is None:
        backs = ang > 88
    cell, v = q or cast(foot, backs, ban)
    rt = Vector((-tc.y, tc.x))                                           # screen right for the lens (the card's +x)
    flip = look.dot(rt) < -0.05 if abs(look.dot(rt)) > .12 else R.random() < .5
    h = height or (R.uniform(1.66, 1.78) if cell in MEN else R.uniform(1.56, 1.65))
    P = Person(nm, h, seed=R.randint(1, 10 ** 6), breath=(.005, R.uniform(2.6, 3.8)))
    per, ph, amp = R.uniform(11, 17), R.uniform(0, 6.28), R.uniform(.5, 1.0)
    sway = R.uniform(.004, .012)
    for f in range(N):
        g = twos(f)
        up = t_up is not None and g >= t_up
        c = cell if (up or cell not in DOWN) else cell + '_d'
        lean = sway * math.sin(2 * math.pi * g / 60 + ph)
        hop = 0.0
        if up and not calm:
            e = min(1.0, (g - t_up) / 6)
            b = math.sin(2 * math.pi * (g - t_up) / per)
            lean += e * amp * .055 * b
            hop = e * amp * .055 * max(0, math.sin(2 * math.pi * (g - t_up) / per * 1.0 + .8))
            if g - t_up < 4:
                lean -= .05 * amp
        P.set(f, CROWD + v, c, flip, foot, lean, hop)
    P.foot, P.cell, P.flip = foot, cell, flip
    return P


def us_soldier(nm, foot, face, seed, name='us_inf'):
    P = Person(nm, 1.75, seed=seed, breath=(.003, 3.4))
    for f in range(N):
        c, fl, _ = pick(name, face, foot, cam_at(twos(f)))
        P.set(f, name, c, fl, foot)
    return P


# ------------------------------------------------------------------ the halyard and the flags
PULL = [('pa1', 4), ('pa2', 4), ('pa3', 8), ('pa2', 2), ('pa1', 6)]         # one haul, 24 frames: the flag moves on the first 12
CYC = sum(n for _, n in PULL)


def haul_cell(f, f0, f1):
    """(cell, share of the hauls done) at frame f, hauling from f0 to f1; before and after, both fists hold (pa2)"""
    if f < f0:
        return 'pa2', 0.0
    tot = (f1 - f0) / CYC
    if f >= f1:
        return 'pa2', 1.0
    k = (f - f0) % CYC
    done = ((f - f0) // CYC + ease_io(min(1.0, k / 12.0))) / tot
    for c, n in PULL:
        if k < n:
            return c, min(1.0, done)
        k -= n


def flag_party(name, flagimg, w, h, z0, z1, f0, f1, side, fill, kick=None, seed=0, other=True):
    """a puller at the staff and the flag on the halyard. z0 -> z1 = the hoist top's travel; side = the screen side of the
    staff he stands on (-1 left: the cells face right)"""
    tc = (cam_at(N // 2) - STAFF).to_2d().normalized()
    rt = Vector((-tc.y, tc.x, 0))
    near = Vector((tc.x, tc.y, 0))
    base = Vector((STAFF.x, STAFF.y, ZP))
    st = sset(name)[1]
    P = Person('puller', st.get('height_m') or 1.73, seed=5, breath=(0, 3))
    cells = [haul_cell(twos(f), f0, f1) for f in range(N)]
    s = card_scale(name, 'pa2', P.height)
    reach = (st['fist']['pa2'][0][0] - st['anchor']['pa2']) * s
    foot = base + rt * side * (reach + .16) + near * .30
    for f in range(N):
        P.set(f, name, cells[f][0], side > 0, foot)
    zs = [z0 + (z1 - z0) * haul_cell(f, f0, f1)[1] for f in range(N + 1)]
    hx = rt * (.16 if side < 0 else -.16) * 1.0
    hoist = base + rt * .15 * (-side) + near * .05
    ob = cloth('flag_' + flagimg, img_mat('flag_' + flagimg, os.path.join(TEX, flagimg + '.png'), translucent=.50), w, h,
               flag_fn(w, h, WIND, lambda f: (hoist.x, hoist.y, zs[min(N, int(f))]), fill, seed=seed, kick=kick), nx=26, nz=13)
    nt = ob.data.materials[0].node_tree
    fist = st['fist']

    def fp(i):
        def q(f):
            c = cells[f][0]
            e = fist[c][min(i, len(fist[c]) - 1)]
            return P.cell_px_world(f, *e)
        return q
    sheave = base + rt * side * .10 + Vector((0, 0, TRUCK - ZP - .05)) + near * .05
    for k, (a, b) in enumerate(((fp(0), lambda f: sheave), (fp(0), fp(1)), (fp(1), lambda f: base + rt * side * .12 + Vector((0, 0, 1.0))),
                                (lambda f: sheave, lambda f: Vector((hoist.x, hoist.y, zs[f]))), (lambda f: Vector((hoist.x, hoist.y, zs[f] - h)), lambda f: hoist + Vector((0, 0, 1.0))))):
        rope_bake(rope_ob(f'hal{k}', .014, M['rope']), a, b)
    # the rope ends sit on the fists by construction: log the largest gap between the drawn fist and the rope's end
    LOG.append(f'halyard: fists at frames 0, {f0 + 4}, {f0 + 10}: ' + ' '.join(str(tuple(round(v, 2) for v in fp(0)(f))) for f in (0, f0 + 4, f0 + 10)))
    LOG.append(f'flag width on screen (cos of its bearing to the lens): {abs(Vector((math.sin(math.radians(WIND)), math.cos(math.radians(WIND)), 0)).dot(rt)):.2f}; '
               f'fly to screen {"right (hoist left, reads true)" if Vector((math.sin(math.radians(WIND)), math.cos(math.radians(WIND)), 0)).dot(rt) > 0 else "LEFT"}')
    return P, foot, rt, near


def paper_flag(nm, foot, z, t0, seed):
    """a small Cuban flag on a stick shaken over the heads"""
    rp = random.Random(seed)
    e = link(bpy.data.objects.new(nm, None))
    e.location = foot + Vector((rp.uniform(-.2, .2), rp.uniform(-.2, .2), z))
    B = Builder(nm)
    B.cyl(M['wood'], (0, 0, -.35), (0, 0, .42), .010, n=5)
    st = B.done()[0]
    st.parent = e
    q = quad(nm + '_f', bpy.data.materials.get('pflag') or img_mat('pflag', os.path.join(TEX, 'flag_cuba.png'), translucent=.4), .46, .25)
    q.location = (.235, 0, .28)
    q.parent = e
    tc = cam_at(N // 2) - e.location
    yaw = math.atan2(tc.y, tc.x) + math.pi / 2
    fr = list(range(0, N + 2, 2))
    ph, sp_ = rp.uniform(0, 6), rp.uniform(7, 11)

    def k(f):
        return min(1.0, max(.12, (f - t0) / 8))
    bake_vec(e, 'rotation_euler', fr, [(.1 * math.sin(f / 5 + ph), k(f) * .42 * math.sin(2 * math.pi * f / sp_ + ph), yaw + .25 * math.sin(f / 6 + ph)) for f in fr], interp='LINEAR')
    bake(e, 'location', 2, fr, [e.location.z + .20 * (k(f) - .12) for f in fr], 'LINEAR')


def thrown_hat(nm, p, t0, seed, apex):
    rp = random.Random(seed)
    B = Builder(nm)
    B.cyl(M['straw'], (0, 0, 0), (0, 0, .022), .20, n=16)
    B.cyl(M['straw'], (0, 0, .02), (0, 0, .125), .108, .098, n=14)
    B.cyl(M['band'], (0, 0, .024), (0, 0, .062), .112, n=14, caps=False)
    e = link(bpy.data.objects.new(nm, None))
    for o in B.done():
        o.parent = e
    g = 9.81 * .72                                                   # a touch of hang time
    v = math.sqrt(2 * g * apex)
    d = Vector((rp.uniform(-.5, .5), rp.uniform(-.5, .5), 0))
    fr = list(range(0, N))
    loc, rot = [], []
    tc_ = (cam_at(min(N - 1, t0 + 12)) - p).normalized()
    ax = Vector((tc_.x * rp.uniform(.6, 1.0) + rp.uniform(-.25, .25), tc_.y * rp.uniform(.6, 1.0) + rp.uniform(-.25, .25), rp.uniform(.55, .9))).normalized()
    prev = None
    for f in fr:
        t = max(0.0, (f - t0) / FPS)
        z = v * t - g * t * t / 2
        loc.append(tuple(p + d * min(t, 2 * v / g) + Vector((0, 0, max(z, -2.0)))))
        a_ = (ax + .22 * Vector((math.sin(t * 6 + seed), math.cos(t * 5 + seed), 0))).normalized()      # the crown stays toward the lens: it reads as a hat
        e_ = (a_.to_track_quat('Z', 'Y') @ Matrix.Rotation(t * 7 + seed, 4, 'Z').to_quaternion()).to_euler('XYZ')
        if prev is not None:
            e_.make_compatible(prev)
        prev = e_
        rot.append(tuple(e_))
    bake_vec(e, 'location', fr, loc, interp='LINEAR')
    bake_vec(e, 'rotation_euler', fr, rot, interp='LINEAR')
    vis = [1 if (f < t0 or f > t0 + 2 * v / g * FPS + 4) else 0 for f in fr]
    for c in e.children:
        bake(c, 'hide_render', 0, fr, vis)


def pigeons(perches, t0, seed, ahead):
    PGN = {'__name__': 'pigeon3d'}
    exec(compile(open(os.path.join(ROOT, 'ep3', 'blender', 'pigeon3d.py'), encoding='utf-8').read(), 'pigeon3d.py', 'exec'), PGN)
    kit = PGN['Kit'](sc, lambda h_: surf('pg_' + h_.strip('#'), h_, blot=0))
    rp = random.Random(seed)
    for i, p in enumerate(perches):
        p = Vector(p)
        d = Vector((ahead.x + rp.uniform(-.5, .5), ahead.y + rp.uniform(-.5, .5), 0)).normalized()
        L_, up = rp.uniform(26, 44), rp.uniform(5, 12)
        side = Vector((-d.y, d.x, 0)) * rp.uniform(-9, 9)
        path = lambda u, p=p, d=d, L_=L_, up=up, side=side: p + d * L_ * u + side * math.sin(math.pi * u * .8) + Vector((0, 0, up * (1 - (1 - u) ** 2)))
        yaw = math.degrees(math.atan2(-d.x, d.y))
        b = PGN['Pigeon'](f'p{i}', seed=seed + i, perch=p, yaw=yaw, takeoff=t0 + rp.randint(0, 22), path=path, dur=rp.uniform(3.2, 4.6), size=1.25)
        kit.bake(b, N, FPS)


def sky_clouds(lst):
    for i, (az, el, w, h, sd) in enumerate(lst):
        cloud_bank(f'cl{i}', az, el, w, h, sd, ('#cdd6d1', '#eee4cd', '#faf2dd'))


# ------------------------------------------------------------------ the shots
def shot_s02_01():
    c0 = Vector((8.0, -7.0, 1.12))
    d = (STAFF - c0)
    d = Vector((d.x, d.y, 0)).normalized()

    def camf(f):
        u = ease_io(f / (N - 1))
        p = c0 + d * .65 * u + drift(f, .006)
        return p, Vector((STAFF.x, STAFF.y + 1.2, 13.9 + .9 * u)), 46, 54.0, 3.4
    bake_camera(camf)
    palace()
    staff()
    garden()
    palms(skip=(5, 6, 7, 8))
    neighbours()
    P, foot, rt, near = flag_party('ep4_flagparty_u', 'flag_us45', 9.2, 4.85, 26.3, 22.6, 14, 158, -1, lambda f: .93 + .07 * math.sin(f / 17), seed=1.1)
    us_soldier('us2', Vector((STAFF.x, STAFF.y, ZP)) + rt * 2.3 + near * .5, 92, 8)
    us_soldier('us3', Vector((STAFF.x, STAFF.y, ZP)) - rt * 2.6 + near * .4, 92, 9, 'us_vol99')
    for i in range(12):                                              # the line on the palace step
        y = -24 + 4.1 * i + (2.6 if i >= 6 else 0)
        us_soldier(f'line{i}', Vector((-43.6, y, .18)), 90, 20 + i, 'us_inf' if i % 3 else 'us_vol99')
    right = Vector((-d.y, d.x, 0)) * -1.0
    calm_ban = ('pd2', 'pd3')
    # the foreground row: named backs at the frame's edges, soft
    for k, (a, dist, cell, v, hh) in enumerate(((-19.0, 2.15, 'pe2', '', 1.60), (19.0, 2.5, 'pe1', '', 1.72), (-9.5, 4.2, 'pc3', '_v1', 1.72), (11.5, 4.0, 'pe3', '_v3', 1.70),
                                                (6.2, 6.0, 'pc2', '_v2', 1.60), (-23.5, 3.5, 'pd1', '', 1.70), (-2.0, 5.4, 'pc1', '_v3', 1.73))):
        q = c0 + (d * math.cos(math.radians(a)) + right * math.sin(math.radians(a))) * dist
        q.z = .03
        USED.append((q, cell, v))
        citizen(f'fg{k}', q, q=(cell, v), height=hh, backs=True)
    axis = lambda p: (math.degrees(math.atan2((p - c0).dot(right), (p - c0).dot(d))), (p - c0).to_2d().length)
    av = [(x, y, .9) for x, y, _, _ in PALMS]
    feet = [p for p in scatter(150, lambda rp: (rp.uniform(-41, 2.5), rp.uniform(-22, 20)), 1.15, av, 3)
            if abs(axis(p)[0]) < 26 and axis(p)[1] > 6.4]
    for i, p in enumerate(sorted(feet, key=lambda p: -axis(p)[1])):
        citizen(f'c{i}', p, ban=calm_ban, backs=True)
    LOG.append(f'crowd cards {len(feet) + 7}')
    for k, (a, dist) in enumerate(((-11, 7.5), (12.5, 9.0), (4.5, 14.0), (-5.0, 17.0))):
        q = c0 + (d * math.cos(math.radians(a)) + right * math.sin(math.radians(a))) * dist
        paper_flag(f'pf{k + 1}', q * 1.0 - Vector((0, 0, c0.z)), 1.78, 400, 10 + k)
    sky_clouds([(252, 7, 34, 15, 4), (283, 12, 30, 11, 9), (301, 6, 30, 17, 12)])
    area('fillw', (0, -10, 14), (-45, 0, 8), 30, 2600, (.72, .80, 1.0))
    area('arc', (-46, -14, 3.0), (-50, -14, 3.0), 12, 70, (.60, .66, 1.0), 4)
    area('arc2', (-46, 14, 3.0), (-50, 14, 3.0), 12, 70, (.60, .66, 1.0), 4)


def balcony_fg(c0, d, right):
    """the near iron rail and its strip of bunting along the bottom edge"""
    B = Builder('fgrail')
    yaw = math.atan2(-right.y, -right.x) + math.pi
    o = c0 + d * 1.25 - Vector((0, 0, .98))
    B.at(o, math.atan2(right.y, right.x))
    B.box(M['iron'], -2.6, 2.6, -.04, .04, .50, .56)
    B.box(M['iron'], -2.6, 2.6, -.02, .02, .30, .33)
    for k in range(27):
        B.box(M['iron'], -2.6 + k * .2 - .012, -2.6 + k * .2 + .012, -.012, .012, -.4, .52)
    for k in range(4):
        cx = -1.95 + 1.3 * k
        for q, (mm, rr) in enumerate((('b_blue', .62), ('b_white', .43), ('b_red', .25))):
            B.poly(M[mm], [(cx + rr * math.cos(math.pi + math.pi * j / 12), .49 + rr * .55 * math.sin(math.pi + math.pi * j / 12)) for j in range(13)], -.07 - .012 * q, -.06 - .012 * q)
    B.done()


def shot_s02_02():
    c0 = Vector((-5.0, 21.0, 2.9))
    d = STAFF - c0
    d = Vector((d.x, d.y, 0)).normalized()
    right = Vector((d.y, -d.x, 0))

    def camf(f):                                       # on the flag, then back, wider and down to hold the flag and the crowd
        u = ease_io((f - 44) / 80.0)
        p = c0 - d * 1.4 * u + d * 1.5 * smooth((f - 118) / 80) + drift(f, .010)
        el = math.radians(20.5 - 12.0 * u)
        t = p + d * 40.0 + right * (1.5 + 1.5 * u) + Vector((0, 0, 40.0 * math.tan(el)))
        return p, t, 44 - 17.0 * u, 44.0 - 20 * u, 4.0
    bake_camera(camf)
    palace()
    staff()
    garden(skip_beds=(1,))
    PALMS[:3] = [(-13.8, -13.0, 9.5, 1), (-21.5, 24.0, 7.6, 3), (-33.0, 22.5, 9.0, 2)]
    palms(skip=(5, 6, 7, 8))
    neighbours()
    P, foot, rt, near = flag_party('ep4_flagparty_c', 'flag_cuba', 9.4, 4.7, 21.9, 26.3, 0, BREAK - 7, -1,
                                   lambda f: .34 + .10 * math.sin(f / 9) if f < BREAK else min(1.05, .34 + .75 * smooth((f - BREAK) / 9)), kick=BREAK, seed=2.2)
    base = Vector((STAFF.x, STAFF.y, ZP))
    q = base + rt * 1.7 + near * .6
    citizen('cub2', q, t_up=BREAK + 4, q=('pa3', ''), height=1.73, backs=False)
    for i, dx in enumerate((2.7, 3.2)):
        us_soldier(f'usb{i}', base + rt * dx + near * (-.2 - .7 * i), 110, 40 + i, 'us_inf' if i else 'us_vol99')
    for i in range(12):
        us_soldier(f'line{i}', Vector((-43.6, -24 + 4.1 * i + (2.6 if i >= 6 else 0), .18)), 90, 20 + i, 'us_inf' if i % 3 else 'us_vol99')
    av = [(x, y, 1.0) for x, y, _, _ in PALMS]
    feet = scatter(560, lambda rp: (rp.uniform(-42, 0), rp.uniform(-24, 24)), .92, av, 8, beds=((-30, -14, -32, -14),))

    def seen(p):
        v = p - c0
        return abs(math.degrees(math.atan2(v.dot(right), v.dot(d)))) < 36
    feet = [p for p in feet if seen(p) and (p - c0).to_2d().length > 8.0][:260]
    cit = []
    for i, p in enumerate(feet):
        dist = (p - STAFF).to_2d().length
        t = BREAK + 3 + dist / 45 * 26 + R.uniform(0, 14)
        calm = R.random() < .2
        cit.append((citizen(f'c{i}', p, t_up=None if calm else t, calm=calm), t, calm))
    LOG.append(f'crowd cards {len(feet)}; hats wave frames {BREAK + 3}-{BREAK + 3 + 40}')
    rp = random.Random(44)
    hats = rp.sample([c for c in cit if not c[2] and (c[0].foot - c0).length < 44], 18)
    for k, (P_, t, _) in enumerate(hats):
        thrown_hat(f'hat{k}', P_.foot + Vector((0, 0, 1.95)), int(t + rp.uniform(0, 34)), 70 + k, rp.uniform(1.6, 3.2))
    for k, (P_, t, _) in enumerate(rp.sample(cit, 22)):
        paper_flag(f'pf{k}', P_.foot, 1.95, t, 100 + k)
    pigeons([(-45.0 + .1, y, 14.8 + 1.28) for y in (-20.5, -18.8, -13.0, -11.2, -9.6, 8.4, 9.7, 11.0, 12.4, 16.1, 18.0)], BREAK + 4, 60, Vector((.55, -.6, 0)))
    sky_clouds([(214, 4, 40, 20, 5), (262, 6, 34, 17, 7)])
    area('fillw', (-5, 20, 24), (-45, 0, 8), 30, 2600, (.72, .80, 1.0))
    area('flagback', (-58, -14, 22), (-48, 3, 23), 8, 5200, (1.0, .90, .70))
    # sun bells: the cathedral tower far left over the roofs
    far_town()


def far_town():
    """roofs and a bell tower behind the palace and the south side"""
    B = Builder('fartown')
    rp = random.Random(9)
    for k in range(46):
        a = math.radians(rp.uniform(176, 300))
        r_ = rp.uniform(95, 190)
        x, y = -20 + r_ * math.sin(a), r_ * math.cos(a)
        if x > -74 and y > -62:
            continue
        w, h = rp.uniform(9, 17), rp.uniform(9, 16)
        m = M[rp.choice(['ochre', 'rose', 'sage', 'stone'])]
        B.box(m, x - w / 2, x + w / 2, y - w / 2, y + w / 2, 0, h)
        B.box(M['tile' if rp.random() < .55 else 'lime'], x - w / 2 - .4, x + w / 2 + .4, y - w / 2 - .4, y + w / 2 + .4, h, h + .8)
        for q in range(3):
            B.box(M['glass'], x - w / 2 + 1.5 + q * w / 3.4, x - w / 2 + 2.6 + q * w / 3.4, y + w / 2, y + w / 2 + .06, h - 4, h - 1.6)
    tx, ty = -70, -66
    B.box(M['stone'], tx - 3.4, tx + 3.4, ty - 3.4, ty + 3.4, 0, 20)
    B.box(M['trim'], tx - 3.8, tx + 3.8, ty - 3.8, ty + 3.8, 20, 20.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box(M['stone'], tx + sx * 2.7 - .6, tx + sx * 2.7 + .6, ty + sy * 2.7 - .6, ty + sy * 2.7 + .6, 20.6, 25)
    B.box(M['trim'], tx - 3.8, tx + 3.8, ty - 3.8, ty + 3.8, 25, 25.6)
    B.cyl(M['tile'], (tx, ty, 25.6), (tx, ty, 30), 3.4, .2, n=8)
    B.done()
    bell = cyl('bell', (0, 0, 0), .9, 1.3, M['brass'], n=12, r2=.45)
    piv = link(bpy.data.objects.new('bellp', None))
    piv.location = (tx, ty, 24.4)
    bell.parent = piv
    bell.location = (0, 0, -1.0)
    fr = list(range(0, N, 2))
    bake(piv, 'rotation_euler', 0, fr, [.75 * smooth((f - BREAK) / 20) * math.sin(2 * math.pi * f / 30) for f in fr], 'LINEAR')


def shot_s02_03():
    import time as _t
    sh = Vector((316.0, 280.0, 0))                                        # the warship's berth

    def camf(f):
        u = ease_io((f - 12) / 82.0)
        v = smooth((f - 10) / 84.0)
        p = Vector((-10.0, -24.0, 3.4)).lerp(Vector((6.0, 20.0, 32.0)), u)
        p = Vector((p.x, p.y, 3.4 + 28.6 * v))
        az = 311 + (46 + 360 - 311) * ease_io((f - 12) / 78.0)
        el = 13.0 - 18.0 * smooth((f - 14) / 72.0)
        cr = max(0.0, (f - 84) / 60.0)
        dd = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
        p = p + (sh - p).normalized() * (2.4 * cr * cr) + drift(f, .02)
        return p, p + dd * 50, 28 + 9.0 * smooth((f - 44) / 84), 40 + 360 * smooth((f - 34) / 40), 8.0
    bake_camera(camf)
    harbour(sh)
    palace()
    staff()
    garden()
    palms(skip=(1, 2))
    neighbours(flat=True)
    east_side()
    top = 26.3
    tc = (cam_at(26) - STAFF).to_2d().normalized()
    rt = Vector((-tc.y, tc.x, 0))
    cloth('flag_cuba', img_mat('flag_cuba', os.path.join(TEX, 'flag_cuba.png'), translucent=.5), 9.4, 4.7,
          flag_fn(9.4, 4.7, 12.0, lambda f: (STAFF.x + .15, STAFF.y + .1, top), seed=2.2), nx=26, nz=13)
    base = Vector((STAFF.x, STAFF.y, ZP))
    for i, dx in enumerate((-1.6, 1.5)):
        citizen(f'cub{i}', base + rt * dx + Vector((.4, 0, 0)), t_up=-20 - 5 * i, q=(('pa3', ''), ('pa1', '_v1'))[i], height=1.73, backs=False)
    av = [(x, y, 1.0) for x, y, _, _ in PALMS] + [(-10, -24, 4.5)]
    feet = [p for p in scatter(260, lambda rp: (rp.uniform(-43, 30), rp.uniform(-22, 34)), 1.2, av, 8)]
    feet = [p for p in feet if p.x < -8 or p.y > 8][:190]
    for i, p in enumerate(feet):
        citizen(f'c{i}', p, t_up=-R.randint(0, 40) if R.random() > .15 else None)
    LOG.append(f'crowd cards {len(feet)}')
    rp = random.Random(44)
    for k, p in enumerate(rp.sample([p for p in feet if p.x < -12], 12)):
        thrown_hat(f'hat{k}', p + Vector((0, 0, 1.95)), rp.randint(0, 60), 70 + k, rp.uniform(1.6, 3.2))
    for k, p in enumerate(rp.sample(feet, 20)):
        paper_flag(f'pf{k}', p, 1.95, -20, 100 + k)
    roof_life()
    c_end = Vector((6, 20, 34))
    for i, (az, el, w, h, sd) in enumerate(((4, 3.6, 40, 7, 5), (38, 3.2, 44, 4.6, 7), (80, 3.4, 40, 7.5, 12), (112, 3.6, 40, 7, 15), (-32, 4, 42, 9, 18), (-66, 4, 40, 12, 24))):
        cloud_bank(f'cl{i}', az, el, w, h, sd, ('#b9c9c8', '#dfd6c0', '#efe7d1'), dist=7600.0, c0=c_end, n=12)


def east_side():
    """El Templete's small temple front on the east side and the houses round it; washing on the roofs"""
    B = Builder('east')
    B.at((44, 6, 0), -math.pi / 2)
    tr = M['trim']
    B.box(M['stone'], -6, 6, 2, 13, 0, 7.6)
    B.box(tr, -6.6, 6.6, -.6, 2, 0, .7)
    for k in range(6):
        x = -5.2 + k * 2.08
        B.cyl(tr, (x, 0, .7), (x, 0, 6.2), .46, .38, n=10)
        B.box(tr, x - .55, x + .55, -.55, .55, 6.2, 6.5)
    B.box(tr, -6.4, 6.4, -.7, 2, 6.5, 7.5)
    B.poly(tr, [(-6.7, 7.5), (6.7, 7.5), (0, 10.0)], -.8, 12)
    B.done()
    facade('e1', (46, -2.0, 0), -math.pi / 2, 5, 5.2, 5.0, 4.8, M['sage'], 31, depth=13, roof='tile')
    facade('e2', (46, 42.0, 0), -math.pi / 2, 5, 5.2, 5.0, 4.6, M['rose'], 32, depth=13)
    rp = random.Random(77)
    B = Builder('roofs')
    # washing lines, huts, tanks and potted palms on the north and east roofs (z by house)
    lines = []
    for (x0, x1, y, z) in ((47, 58, 30, 9.8), (-30, -18, 43, 12.6)):
        for s_ in (x0, x1):
            B.cyl(M['wood'], (s_, y, z), (s_, y, z + 2.2), .05, n=5)
        B.cyl(M['rope'], (x0, y, z + 2.1), (x1, y, z + 2.1), .015, n=4)
        x = x0 + .5
        while x < x1 - 1.2:
            lines.append((x, y, z + 2.08, rp.uniform(.7, 1.2), rp.uniform(.8, 1.3)))
            x += rp.uniform(1.2, 1.7)
    for (x, y, z) in ((50, 22, 9.6), (55, 38, 9.6)):
        B.box(M['lime'], x - 1.6, x + 1.6, y - 1.4, y + 1.4, z, z + 2.3)
        B.box(M['tile'], x - 1.9, x + 1.9, y - 1.7, y + 1.7, z + 2.3, z + 2.5)
    B.done()
    for i, (x, y, z, w, h) in enumerate(lines):
        m = M[rp.choice(['b_white', 'b_white', 'lime', 'fl_p', 'shut'])]
        cloth(f'wash{i}', m, w, h, lambda f, u, v, x=x, y=y, z=z, w=w, h=h, i=i: Vector((x + w * u, y + .16 * v * h * (1.2 + math.sin(f / 7 + i + 2 * u)), z - h * v)), nx=5, nz=5, step=4)


ROOFS = []


def roof_life():
    """people, flags and washing on the flat roofs the crane passes over"""
    rp = random.Random(21)
    for i in range(13):
        citizen(f'rf{i}', Vector((-30 + i * 3.1 + rp.uniform(-.8, .8), rp.uniform(37.4, 40.5), 10.75)), t_up=-rp.randint(0, 40) if i % 4 else None)
        if i % 3 == 0:
            paper_flag(f'rpf{i}', Vector((-30 + i * 3.1, 38, 10.75)), 1.95, -20, 300 + i)
    B = Builder('nroof')
    z = 10.72
    for (x, y, w, d, h) in ((-33, 44, 3.4, 3.2, 2.5), (-6, 45, 4.2, 3.0, 2.6), (8, 43.5, 2.6, 2.6, 2.3)):
        B.box(M['rose'], x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h)
        B.box(M['tile'], x - w / 2 - .3, x + w / 2 + .3, y - d / 2 - .3, y + d / 2 + .3, z + h, z + h + .18)
        B.box(M['door'], x - .5, x + .5, y - d / 2 - .05, y - d / 2, z, z + 2.0)
    for k in range(14):
        x, y = rp.uniform(-36, 11), rp.uniform(41, 48.5)
        B.cyl(M['tile'], (x, y, z), (x, y, z + .5), .22, .3, n=8)
        B.ball(M['hedge2' if k % 2 else 'hedge'], (x, y, z + .9), .46, sub=1, jit=.2, seed=k)
    B.box(M['lime'], -36, -.5, 47.0, 47.3, z, z + .7)
    B.cyl(M['wood'], (-18, 46, z), (-18, 46, z + 2.2), 1.2, 1.1, n=12)
    B.done()
    for k, (x0, x1, y0, y1, z) in enumerate([r_ for r_ in ROOFS if (Vector((r_[0], r_[2], 0)) - Vector((6, 20, 0))).length < 105][:9]):
        for q in range(2):
            citizen(f'hr{k}{q}', Vector((rp.uniform(x0 + 1.5, x1 - 1.5), y1 - 1.2 if q else rp.uniform(y0 + 1.5, y1 - 2), z)), t_up=-rp.randint(0, 30) if q else None)
        if k % 2 == 0:
            for q in range(4):
                x, y, w = x0 + 1.2 + q * 1.5, (y0 + y1) / 2 + 1.5, 1.1
                cloth(f'hw{k}{q}', M[rp.choice(['b_white', 'b_white', 'fl_p', 'shut'])], w, 1.1, lambda f, u, v, x=x, y=y, z=z, w=w, i=k * 4 + q: Vector((x + w * u, y + .16 * v * (1.2 + math.sin(f / 7 + i + 2 * u)), z + 2.0 - 1.1 * v)), nx=5, nz=5, step=4)


def fuerza():
    """the Castillo de la Real Fuerza: coursed stone walls, arrow bastions, embrasures, guns, an inner court, the round tower"""
    M['fort'] = coursed(surf('h_fort', '#c9b893', blot=.20, facet=.07, streak=.30, grime=.35, grime_h=2.0), 1.5, .62, depth=.32, jitter=.16)
    M['fortw'] = surf('h_fortw', '#b09a74', blot=.22, facet=.12, plank={'w': 1.3, 'l': 1.3, 'axis': 'y', 'gap': .05})
    X, Y, S = 68.0, 45.0, 46.0
    B = Builder('fort')
    w = 9.5
    for (a, b, c, d) in ((X, X + S, Y, Y + w), (X, X + S, Y + S - w, Y + S), (X, X + w, Y, Y + S), (X + S - w, X + S, Y, Y + S)):
        B.box(M['fort'], a, b, c, d, -.5, 8.3)
        B.box(M['fortw'], a + .9, b - .9, c + .9, d - .9, 8.3, 8.36)
    B.box(M['pave'], X + w, X + S - w, Y + w, Y + S - w, -.4, .1)
    def merl(p, q):
        p, q = Vector(p), Vector(q)
        L_ = (q - p).length
        yaw = math.atan2((q - p).y, (q - p).x)
        C = Builder('m')
        B.at(p, yaw)
        n = int(L_ / 2.6)
        for k in range(n):
            B.box(M['fort'], k * L_ / n, (k + .62) * L_ / n, -.1, .95, 8.3, 9.75)
        B.box(M['trim'], 0, L_, -.22, .0, 7.7, 8.0)
        B.at((0, 0, 0), 0)
    for (cx, cy, a) in ((X, Y, 225), (X + S, Y, 315), (X, Y + S, 135), (X + S, Y + S, 45)):
        B.at((cx, cy, 0), math.radians(a))
        pts = [(-9, -9), (3, -9), (15, 0), (3, 9), (-9, 9)]
        bm_ = B.b(M['fort'])
        for i in range(5):
            p, q = pts[i], pts[(i + 1) % 5]
            bm_.faces.new([bm_.verts.new(B.T @ Vector(v)) for v in ((p[0], p[1], -.5), (q[0], q[1], -.5), (q[0], q[1], 8.3), (p[0], p[1], 8.3))])
        bm_ = B.b(M['fortw'])
        bm_.faces.new([bm_.verts.new(B.T @ Vector((x, y, 8.32))) for x, y in pts])
        for g in (-4.5, 4.5):                                    # a gun at each shoulder, looking out
            B.cyl(M['iron'], (5.0, g, 9.25), (9.4, g * .62, 9.45), .34, .22, n=9)
            B.box(M['door'], 4.6, 6.8, g - .5, g + .5, 8.35, 9.0)
        T = B.T.copy()
        B.at((0, 0, 0), 0)
        for i in (0, 1, 2, 3):
            merl(T @ Vector((*pts[i], 0)), T @ Vector((*pts[i + 1], 0)))
    merl((X + 6, Y, 0), (X + S - 6, Y, 0)); merl((X + S, Y + 6, 0), (X + S, Y + S - 6, 0))
    merl((X + S - 6, Y + S, 0), (X + 6, Y + S, 0)); merl((X, Y + S - 6, 0), (X, Y + 6, 0))
    for k in range(5):                                           # the court's arcade and windows in the curtain
        x = X + w + 2 + k * 5.2
        B.box(M['door'], x, x + 3, Y + S - w - .06, Y + S - w, .1, 4.6)
        B.box(M['door'], X + S - w - .06, X + S - w, Y + w + 2 + k * 5.2, Y + w + 5 + k * 5.2, .1, 4.6)
        B.box(M['glass'], x, x + 1.1, Y - .06, Y, 3.8, 5.4)
        B.box(M['glass'], X - .06, X, Y + 11 + k * 5.2, Y + 12.1 + k * 5.2, 3.8, 5.4)
    tx, ty = X + 5, Y + 7                                     # the tower: drum, belt courses, arched lantern, cap
    B.cyl(M['fort'], (tx, ty, 8.3), (tx, ty, 18.5), 3.1, 2.8, n=14)
    for z in (11.5, 15.0, 18.5):
        B.cyl(M['trim'], (tx, ty, z), (tx, ty, z + .4), 3.35, 3.35, n=14)
    for k in range(8):
        a = math.pi * k / 4
        B.cyl(M['trim'], (tx + 2.3 * math.cos(a), ty + 2.3 * math.sin(a), 18.9), (tx + 2.3 * math.cos(a), ty + 2.3 * math.sin(a), 22.2), .34, n=6)
    B.cyl(M['trim'], (tx, ty, 22.2), (tx, ty, 22.7), 3.0, 3.0, n=14)
    B.cyl(M['tile'], (tx, ty, 22.7), (tx, ty, 25.6), 2.9, .4, n=14)
    B.cyl(M['bronze'], (tx, ty, 25.6), (tx, ty, 27.4), .34, .2, n=7)
    B.ball(M['bronze'], (tx, ty, 27.7), .28)
    B.cyl(M['bronze'], (tx, ty, 27.0), (tx + 1.1, ty + .2, 27.8), .08, n=5)
    for k in range(12):                                          # quayside trees by the walls
        B.ball(M['leaf' if k % 2 else 'leaf2'], (X + S + 9 + (k % 3) * 1.5, Y - 12 + k * 6.2, 3.4), 2.3, (1, 1, .85), sub=2, jit=.18, seed=k)
        B.cyl(M['trunk'], (X + S + 9 + (k % 3) * 1.5, Y - 12 + k * 6.2, -.4), (X + S + 9 + (k % 3) * 1.5, Y - 12 + k * 6.2, 2.4), .22, n=6)
    B.done()
    rp = random.Random(3)
    for k in range(16):                                          # people in the court and along the near wall-walk
        p = Vector((X + w + 3 + rp.uniform(0, 21), Y + w + 8 + rp.uniform(0, 16), .12)) if k < 9 else Vector((X + 8 + (k - 9) * 4.6, Y + rp.uniform(3.5, 7), 8.36))
        citizen(f'fc{k}', p, t_up=-rp.randint(0, 40) if k % 3 else None)
    for k in range(8):
        citizen(f'ft{k}', Vector((X + 4 + k * 5.0, Y + S - 2.2 - (k % 2) * 1.2, 8.36)), t_up=-rp.randint(0, 40) if k % 3 else None)


def harbour(sh):
    """recolour, merge and place the Ep 1 harbour; the Morro drawn nearer and turned into the frame; the warship and craft"""
    cols = {}
    for k_, h_ in (('hv_t0', '#4c7436'), ('hv_t1', '#5d8740'), ('hv_t2', '#41663a'), ('hv_wall', '#dccda6'), ('hv_wall2', '#bfae88'), ('hv_roof', '#b5573c')):
        M[k_] = hazed(surf(k_, h_, blot=.16, facet=.12))
    footprint = lambda c: (-80 < c.x < 64 and -70 < c.y < 62)
    groups = {}
    removed = 0
    import re as _re
    wat = water_mat2('harb')
    morro0 = Vector((-930 + 530, 1850 - 500, 0))
    morro1 = Vector((250.0, 860.0, 0))
    dep = bpy.context.evaluated_depsgraph_get()
    for nm in sorted(KEEP_OBS):
        ob = bpy.data.objects.get(nm)
        if ob is None or ob.type != 'MESH':
            continue
        if nm.startswith('water'):
            ob.data.materials.clear()
            ob.data.materials.append(wat)
            ob.location += OFF + Vector((0, 0, 1.2 if False else 0))
            continue
        mw = ob.matrix_world.copy()
        mw.translation += OFF
        cs = [mw @ Vector(c) for c in ob.bound_box]
        c = sum(cs, Vector()) / 8
        big = max((a - b).length for a in cs for b in cs)
        kill = nm.startswith(('ham', 'Human', 'hill')) and False
        if big < 130 and footprint(c) or nm.startswith('fuerza'):
            kill = True
        if c.y < -420 or (c.x < -260 and not nm.startswith(('morro', 'cabana', 'wbank'))):
            kill = True
        if nm.startswith('punta') or (nm.startswith(('front', 'back', 'shed', 'tower', 'dome', 'palm', 'machina')) and c.y > -70):
            kill = True
        if not kill:
            if nm.startswith('morro'):
                mw.translation += morro1 - morro0
            mt = ob.data.materials[0] if ob.data.materials else None
            key_ = mt.name if mt else 'none'
            if key_ not in cols:
                h_ = '#b0a890'
                if mt and mt.use_nodes:
                    for n_ in mt.node_tree.nodes:
                        if n_.type in ('BSDF_PRINCIPLED', 'BSDF_DIFFUSE', 'EMISSION', 'RGB'):
                            v = n_.outputs[0].default_value if n_.type == 'RGB' else (n_.inputs.get('Base Color') or n_.inputs.get('Color')).default_value
                            h_ = '#' + ''.join('%02x' % int(round(255 * (x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055))) for x in [max(0, min(1, q)) for q in v[:3]])
                            break
                h_ = {'#7a9259': '#5f8a3e', '#8c9a86': '#6b8f5c', '#7f8a4c': '#7d9a46', '#6c733c': '#6f8f42'}.get(h_, h_)
                cols[key_] = hazed(surf('hv_' + key_, h_, blot=.16, facet=.12, streak=.12))
            bm = groups.setdefault(key_, bmesh.new())
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(dep))
            me.transform(mw)
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        else:
            removed += 1
        bpy.data.objects.remove(ob, do_unlink=True)
    from mathutils.bvhtree import BVHTree
    green = [BVHTree.FromBMesh(bm) for k, bm in groups.items() if k in ('#7a9259', '#8c9a86', '#7f8a4c', '#6c733c')]

    def ground_z(x, y):
        zs = [h[0].z for h in (t.ray_cast(Vector((x, y, 400)), Vector((0, 0, -1))) for t in green) if h[0] is not None]
        return max(zs) if zs else -99
    veg = Builder('veg')
    rp = random.Random(31)
    n_ = 0
    for _ in range(9000):                                                # scrub and trees in clumps on the ridge and the far bank
        az, d = math.radians(rp.uniform(-12, 100)), rp.uniform(330, 1150)
        x, y = 6 + d * math.sin(az), 20 + d * math.cos(az)
        z = ground_z(x, y)
        if z < (-1.5 if d < 760 else 1.5) or math.sin(x * .021) + math.sin(y * .027 + 1) + rp.uniform(-1, 1) < .1:
            continue
        s = rp.uniform(2.6, 5.5) * (1 + d / 1500)
        veg.ball(M['hv_t' + str(n_ % 3)], (x, y, z + s * .25), s, (1.2, 1.2, .72), sub=1, jit=.2, seed=n_)
        n_ += 1
        if n_ > 1100:
            break
    for _ in range(700):                                                 # and on the near point north of the town
        az, d = math.radians(rp.uniform(0, 46)), rp.uniform(160, 420)
        x, y = 6 + d * math.sin(az), 20 + d * math.cos(az)
        if y > 110 and ground_z(x, y) > -1.6:
            s = rp.uniform(2.4, 4.2)
            veg.ball(M['hv_t' + str(n_ % 3)], (x, y, max(0, ground_z(x, y)) + s * .3), s, (1.1, 1.1, .85), sub=1, jit=.2, seed=n_)
            n_ += 1
    veg.done()
    ft = Builder('cabanaf')                                              # the Cabana: a long pale wall stepping along the crest, bastions
    best = []
    for az in [x * 1.1 for x in range(26, 78)]:                          # the crest, seen from the crane's last position
        pts = []
        for d in range(380, 1100, 12):
            x, y = 6 + d * math.sin(math.radians(az)), 20 + d * math.cos(math.radians(az))
            z = ground_z(x, y)
            if z > 0:
                pts.append(((z - 34) / d, x, y, z))
        if pts:
            best.append(max(pts))
    for i, (a, b) in enumerate(zip(best, best[1:])):
        pa, pb = Vector((a[1], a[2], 0)), Vector((b[1], b[2], 0))
        L_ = (pb - pa).length
        if L_ > 90 or L_ < 1:
            continue
        zt = round((a[3] + b[3]) / 2 / 3) * 3 + 10
        ft.at(pa, math.atan2((pb - pa).y, (pb - pa).x))
        ft.box(M['hv_wall'], -1, L_ + 1, -5, 5, zt - 22, zt)
        ft.box(M['hv_wall2'], -1, L_ + 1, -6.2, 6.2, zt - 2.2, zt - 1.2)
        if i % 5 == 0:
            ft.cyl(M['hv_wall2'], (0, 0, zt - 22), (0, 0, zt + 4), 9, 8, n=8)
        if i % 5 == 3:
            ft.box(M['hv_wall'], 2, L_ - 2, 2, 16, zt - 4, zt + 7)
            ft.box(M['hv_roof'], 1, L_ - 1, 1, 17, zt + 7, zt + 8.6)
    ft.done()
    LOG.append(f'ridge: {n_} trees, {len(best)} fortress points')
    for k, bm in groups.items():
        bm_ob('hv_' + k, bm, cols[k])
    LOG.append(f'harbour: {len(groups)} merged paints, {removed} pieces removed; paints {[ (k) for k in list(cols)[:14]]}')
    B = Builder('gapfill')                                                # the ground under the near blocks
    B.box(M['pave'], -200, 134, -300, 130, -1.2, -.45)
    rp = random.Random(12)
    for (x0, x1, y0, y1) in ((64, 78, -60, 30), (-36, 60, 52, 92)):      # houses between the plaza and the quay
        x = x0
        while x < x1 - 8:
            y = y0
            w = rp.uniform(10, 15)
            while y < y1 - 8:
                d_ = rp.uniform(10, 17)
                h = rp.uniform(7.5, 11.5)
                m = M[rp.choice(['ochre', 'rose', 'sage', 'stone', 'lime'])]
                B.box(m, x, x + w - .6, y, y + d_ - .6, -.4, h)
                flat = rp.random() < .5
                B.box(M['lime' if flat else 'tile'], x - .3, x + w - .3, y - .3, y + d_ - .3, h, h + .5)
                if flat:
                    ROOFS.append((x, x + w - .6, y, y + d_ - .6, h + .5))
                    for (a, b, c, e) in ((x - .3, x + w - .3, y - .3, y), (x - .3, x + w - .3, y + d_ - .6, y + d_ - .3), (x - .3, x, y, y + d_ - .3), (x + w - .6, x + w - .3, y, y + d_ - .3)):
                        B.box(m, a, b, c, e, h + .5, h + 1.3)
                    if rp.random() < .6:
                        B.box(M['lime'], x + 2, x + 4.6, y + 2, y + 4.4, h + .5, h + 2.9)
                        B.box(M['tile'], x + 1.7, x + 4.9, y + 1.7, y + 4.7, h + 2.9, h + 3.1)
                    for q in range(3):
                        B.ball(M['hedge2'], (x + w - 2 - q * 1.1, y + d_ - 1.8, h + 1.1), .4, sub=1, jit=.2, seed=q)
                else:
                    bm_ = B.b(M['tile2' if rp.random() < .5 else 'tile'])
                    xm = x + w / 2 - .3
                    for (xa, za, xb, zb) in ((x - .5, h + .4, xm, h + 2.8), (xm, h + 2.8, x + w - .1, h + .4)):
                        bm_.faces.new([bm_.verts.new(p) for p in ((xa, y - .4, za), (xa, y + d_ - .2, za), (xb, y + d_ - .2, zb), (xb, y - .4, zb))])
                for q in range(int(d_ / 2.6)):
                    for zz in (1.2, h - 3.4):
                        B.box(M['shut' if q % 2 else 'glass'], x - .06, x, y + 1 + q * 2.6, y + 2.1 + q * 2.6, zz, zz + 2.1)
                for q in range(int(w / 2.6)):
                    B.box(M['shut2' if q % 2 else 'glass'], x + 1 + q * 2.6, x + 2.1 + q * 2.6, y - .06, y, h - 3.4, h - 1.3)
                y += d_
            x += w + 3.0
    B.done()
    far = Builder('farcity')                                              # the rest of the old town, north to the channel
    y = 96.0
    while y < 640:
        edge = -720 + 880 * math.sqrt(max(0, 1 - ((y + 650) / 1500) ** 2)) + 4
        x = -230.0
        d_ = rp.uniform(13, 19)
        while x < 330:
            w, h = rp.uniform(11, 19), rp.uniform(7, 12.5)
            if x > edge - 14 and min(ground_z(x - 2, y), ground_z(x + w, y), ground_z(x + w, y + d_), ground_z(x - 2, y + d_)) < -1.0:
                x += w
                continue
            m = M[rp.choice(['ochre', 'rose', 'sage', 'stone', 'lime'])]
            far.box(m, x, x + w - .8, y, y + d_ - 1.5, -3, h)
            far.box(M[rp.choice(['tile', 'tile2', 'lime', 'lime'])], x - .4, x + w - .4, y - .4, y + d_ - 1.1, h, h + .9)
            for q in range(int(w / 3.2)):
                far.box(M['glass'], x + 1 + q * 3.2, x + 2.2 + q * 3.2, y - .07, y, h - 3.6, h - 1.2)
            x += w + (3 if rp.random() < .2 else 0)
        y += d_ + (4 if rp.random() < .4 else 0)
    far.done()
    fuerza()
    # the warship: the kit's three-funnel ship, shortened and with taller funnels (scale), harbour awnings
    VK = {'__name__': 'vehicles_kit'}
    exec(compile(open(os.path.join(HERE, 'vehicles_kit.py'), encoding='utf-8').read(), 'vehicles_kit.py', 'exec'), VK)
    to_c = Vector((6, 20, 0)) - sh
    yaw = math.atan2(to_c.y, to_c.x) + math.pi / 2 + .16
    ship = VK['connecticut']('cruiser', loc=tuple(sh + Vector((0, 0, -2.0))), yaw=yaw + math.pi, scheme='white', flags=True, jack=True, smoke=.5, wear=.25)
    ship.scale = (.92, .85, 1.16)
    q = Builder('awn').at(sh + Vector((0, 0, -2.0)), yaw + math.pi)
    for (x0, x1) in ((-56, -38), (30, 47)):
        q.poly(M['b_white'], [(x0, 12.4), (x1, 12.4), (x1, 12.55), (x0, 12.55)], -6.5, 6.5)
        for x in (x0 + .3, (x0 + x1) / 2, x1 - .3):
            for y in (-6.3, 6.3):
                q.cyl(M['iron'], (x, y, 8), (x, y, 12.5), .06, n=4)
    q.done()
    ship.location.z += .0
    bob = list(range(0, N, 4))
    bake(ship, 'rotation_euler', 0, bob, [.006 * math.sin(f / 26) for f in bob], 'LINEAR')
    la = VK['launch']('lau', loc=(0, 0, 0), yaw=yaw + 2.6, crew=6, kind='sailors', smoke=.4)
    side = (Vector((6, 20, 0)) - sh).normalized()
    p0 = sh + side * 34
    dirn = Vector((math.cos(yaw + 2.6), math.sin(yaw + 2.6), 0))
    fr = [0, N - 1]
    bake_vec(la, 'location', fr, [tuple(p0 + dirn * -8 + Vector((0, 0, -2))), tuple(p0 + dirn * 22 + Vector((0, 0, -2)))], interp='LINEAR')
    la.scale = (1.25,) * 3
    # harbour craft: sailing lighters with gaff sails, rowing boats, a ferry; each drifts on its own
    sail = surf('h_sail', '#e9dcb8', blot=.1)
    for k, (x, y, hd, sc_) in enumerate(((215, 150, 40, 1.2), (225, 118, 215, 1.3), (330, 110, 60, 1.2), (455, 330, 250, 1.4), (190, 235, 20, 1.1), (205, 335, 130, 1.2), (500, 230, 80, 1.3))):
        e = link(bpy.data.objects.new(f'craft{k}', None))
        B = Builder(f'craft{k}')
        B.poly(M['door' if k % 2 else 'wood'], [(-6, .9), (-5, -.4), (5.5, -.4), (7.6, 1.5), (5.0, 1.0)], -1.5, 1.5)
        B.cyl(M['wood'], (1.0, 0, .6), (1.0, 0, 12.0), .12, .07, n=6)
        B.face(sail, [(.8, .05, 1.8), (-6.2, .05, 2.2), (-4.4, .05, 10.6), (.8, .05, 8.2)])
        B.face(sail, [(1.3, .05, 1.8), (7.2, .05, 1.9), (1.3, .05, 10.4)])
        for o in B.done():
            o.parent = e
        a = math.radians(hd)
        v = Vector((math.cos(a), math.sin(a), 0))
        e.rotation_euler = (0.05, 0, a)
        e.scale = (sc_,) * 3
        bake_vec(e, 'location', [0, N - 1], [(x, y, -2.1), tuple(Vector((x, y, -2.1)) + v * 9)], interp='LINEAR')
    VK['face_camera'](cam)
    glints(sh)


def water_mat2(name):
    """pale turquoise harbour: banded by distance, a travelling ripple bump, slow darker cat's-paws"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = .22
    b.inputs['Specular IOR Level'].default_value = .35
    geo = _n(nt, 'ShaderNodeNewGeometry')
    mp = _n(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.012, .035, 1)
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(-35))
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
    no = _n(nt, 'ShaderNodeTexNoise', noise_dimensions='4D')
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 1.6, 5
    nt.links.new(mp.outputs[0], no.inputs['Vector'])
    col = _ramp(nt, no.outputs['Fac'], [(.30, srgb('#1f6a76')), (.46, srgb('#34868c')), (.56, srgb('#54a19f')), (.68, srgb('#86bfb1'))])
    nt.links.new(col, b.inputs['Base Color'])
    bump = _n(nt, 'ShaderNodeTexNoise', noise_dimensions='4D')
    bump.inputs['Scale'].default_value, bump.inputs['Detail'].default_value = .35, 5
    nt.links.new(geo.outputs['Position'], bump.inputs['Vector'])
    bp = _n(nt, 'ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .35, .4
    nt.links.new(bump.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    for n_, k in ((no, .25), (bump, 1.0)):
        s = n_.inputs['W']
        bake(nt, f'nodes["{n_.name}"].inputs[{list(n_.inputs).index(s)}].default_value', 0, [0, N - 1], [0, k * N / FPS], 'LINEAR')
    return hazed(m)


def glints(sh):
    """sun glitter: small pale lozenges that wink on their own phase, in a lane under the sun's bearing"""
    m = emat('glint', '#fff6da', 1.15)
    rp = random.Random(3)
    c = Vector((6, 20, 34))
    for k in range(12):
        bm = bmesh.new()
        for q in range(46):
            az = math.radians(rp.gauss(56, 9) if rp.random() < .7 else rp.uniform(30, 90))
            d = rp.uniform(190, 520)
            x, y = c.x + d * math.sin(az), c.y + d * math.cos(az)
            if x < 150:
                continue
            w, h = rp.uniform(.8, 2.6), rp.uniform(.12, .3)
            r = Vector((math.cos(az), -math.sin(az), 0))
            t = Vector((math.sin(az), math.cos(az), 0))
            p = Vector((x, y, -1.75))
            bm.faces.new([bm.verts.new(v) for v in (p - r * w, p - t * h * 6, p + r * w, p + t * h * 6)])
        ob = bm_ob(f'glint{k}', bm, m)
        fr = list(range(0, N, 2))
        bake(ob, 'hide_render', 0, fr, [0 if math.sin(2 * math.pi * (f / 26 + k / 12)) > .1 else 1 for f in fr])


globals()['shot_' + CAMN]()
finish('day')
