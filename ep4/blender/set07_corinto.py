# EP 4 SET 7: Corinto, Nicaragua, August 14, 1912: a battalion steps ashore, marches up the pier, boards the train.
# Blender 4.1 EEVEE legacy. Run through ep4/tools/landing.sh (it loads utf8, look_v2, cards_hook first). Env: CAM, MODE,
# FRAMES, SAMPLES, NOVOL, LIFE, GREY, STEP, FORCE. Kit: landing_kit.py (+ _build, _people). Log: NOTES_set07.md.
# World: metres, +x east, +y north, sea z 0, pier deck z 3.2, the pier runs south from the shore (y 0).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CAMN = os.environ.get('CAM', 's07_01')
SETN = 'set07'
ED = {}
exec(open(os.path.join(HERE, 'set07_edit.py')).read(), ED)
# the colour script: humid wet-season afternoon; haze-softened sun from the south-west (the lens's side in all three
# shots), green-blue shade, a cream cumulus wall over the cordillera, milky green harbour
LIGHT = dict(
    elev=38, az=212, e=4.3, col=(1.0, 0.91, 0.74), soft=1.2, casc=220,
    sky=[(0.0, '#e3ead2'), (0.07, '#cfe3d4'), (0.20, '#9fd0cd'), (0.42, '#5fa9b8'), (0.85, '#3a7f9c')],
    glow='#fff0c8', glow_k=0.12, glow_p=5, amb=((0.30, 0.46, 0.52), 0.85),
    haze='#b4cfc6', hk=2600.0, haze_k=0.9, cloud=('#8fa9ae', '#dcdcc8', '#fbf3dc'),
    sea=('#35695f', '#57907f', '#8dbba5', '#e9f2dc'), sea_e=0.5, sea_spec=0.2, foam='#e6efdf', wind=(1.8, 1.4), frond=('#54803c', '#2f5a35'))
if CAMN == 's07_01':
    LIGHT.update(wave_rot=80)
exec(compile(open(os.path.join(HERE, 'landing_kit.py'), encoding='utf-8').read(), 'landing_kit.py', 'exec'), globals())

DECK = 3.2
PX0, PX1 = -3.5, 3.5
TRX = 1.6                                            # the track's centre line


def WT(y):
    return Vector((0, 0, y))


# ================================================================== the pier
def pier(y0=-186.0, y1=0.0, lo=None, hi=None):
    """planks, stringers, piles with weed bands and braces, kerb, rails; lo..hi = the stretch built in full detail"""
    lo, hi = lo if lo is not None else y0, hi if hi is not None else y1
    B = Batch('pier_deck', 7, 0.13)
    pl, pl2 = S('pr_plank', '#a3937a', blot=0.18, facet=0.05), S('pr_plank_d', '#857560', blot=0.18, facet=0.05)
    nail = S('ir_nail', '#62564a')
    y = y0
    while y < y1:
        w = 0.30 if lo <= y <= hi else 1.2
        for x0, x1 in ((PX0, -0.2), (-0.2, PX1)):
            B.box(((x0 + x1) / 2 + B.rp.uniform(-0.04, 0.04), y + w / 2, DECK - 0.06 + B.rp.uniform(-0.008, 0.008)), (x1 - x0 - 0.03, w - 0.04, 0.12),
                  pl if B.rp.random() < 0.8 else pl2, tone=1 + B.rp.uniform(-0.16, 0.13))
            if w < 1:
                for nx in (x0 + 0.25, (x0 + x1) / 2, x1 - 0.25):
                    if B.rp.random() < 0.6:
                        B.box((nx + B.rp.uniform(-0.03, 0.03), y + w / 2, DECK + 0.004), (0.022, 0.022, 0.012), nail)
        y += w
    tb = S('pr_timber', '#75624e', blot=0.2, streak=0.25)
    tb2 = S('pr_pile', '#5f5243', blot=0.25, streak=0.2)
    wd, bn, bd = S('pr_weed', '#3f5a3c', blot=0.3), S('pr_barn', '#9a9a82', blot=0.35), S('ir_band', '#4e4a45')
    for x in (PX0 + 0.12, PX1 - 0.12):                # kerb timbers in lengths, with scuppers
        yy = y0
        while yy < y1:
            B.box((x, yy + 2.9, DECK + 0.14), (0.24, 5.7, 0.2), tb)
            yy += 6.0
    B.box((0, (y0 + y1) / 2, DECK - 0.135), (6.8, y1 - y0, 0.02), S('pr_gap', '#3d342a', blot=0.1))
    for x in (-3.2, -1.1, 1.1, 3.2):
        B.box((x, (y0 + y1) / 2, DECK - 0.30), (0.26, y1 - y0, 0.34), tb, tone=0.8)
    B.box((PX0 - 0.02, (y0 + y1) / 2, DECK - 0.20), (0.1, y1 - y0, 0.34), tb, tone=1.05)
    yy, k = y0 + 1, 0
    while yy < y1 - 2:
        B.box((0, yy, DECK - 0.62), (7.3, 0.34, 0.34), tb, tone=0.9)
        for x in (-3.15, 0.0, 3.15):
            jx = B.rp.uniform(-0.05, 0.05)
            B.rod((x + jx, yy, -3.0), (x, yy, DECK - 0.45), 0.19, tb2, n=8, r2=0.17)
            B.rod((x + jx * 0.6, yy, -0.4), (x + jx * 0.5, yy, 0.55 + B.rp.uniform(-0.08, 0.08)), 0.205, wd, n=8)
            B.rod((x + jx * 0.5, yy, 0.5), (x + jx * 0.4, yy, 0.78 + B.rp.uniform(-0.1, 0.1)), 0.20, bn, n=8)
            B.rod((x, yy, DECK - 0.95), (x, yy, DECK - 0.87), 0.20, bd, n=8)
        if lo - 8 <= yy <= hi + 8:
            s = 1 if k % 2 else -1
            B.beam((-3.15, yy + 0.2, 0.9 if s > 0 else 2.6), (3.15, yy + 0.2, 2.6 if s > 0 else 0.9), 0.09, 0.24, tb)
            for x in (-3.3, 3.3):
                B.beam((x, yy, 0.95), (x, yy + 4.0, 2.5), 0.08, 0.2, tb, tone=0.85)
        yy += 4.0
        k += 1
    rl, rs, tar = S('rail_top', '#b9b3a4', rough=0.35, spec=0.5, blot=0.05), S('rail_side', '#6a4a36', blot=0.2), S('tar', '#3b342e', blot=0.2)
    for s in (-1, 1):
        x = TRX + s * 0.6
        B.box((x, (y0 + y1) / 2 + 20, DECK + 0.05), (0.10, y1 - y0 + 40, 0.09), rs, tone=1.0)
        B.box((x, (y0 + y1) / 2 + 20, DECK + 0.105), (0.065, y1 - y0 + 40, 0.03), rl, tone=1.0)
        B.box((x - s * 0.12, (y0 + y1) / 2, DECK + 0.012), (0.14, y1 - y0, 0.02), tar, tone=1.0)
    return B.done()


def hand_crane(c, yaw=0.0):
    e = link(bpy.data.objects.new('crane', None))
    e.location, e.rotation_euler = c, (0, 0, yaw)
    B = Batch('crane_b', 4, 0.05)
    ir, ir2 = S('cr_iron', '#3c4744', blot=0.15, spec=0.2), S('cr_red', '#8a4a35', blot=0.2)
    B.rod((0, 0, 0), (0, 0, 0.5), 0.5, ir, n=12, r2=0.32)
    B.rod((0, 0, 0.5), (0, 0, 3.4), 0.16, ir, n=8, r2=0.11)
    B.beam((0, 0.0, 1.3), (0, 3.0, 3.9), 0.12, 0.2, ir2)
    B.rod((0, 0, 3.35), (0, 2.95, 3.9), 0.03, ir, n=5)
    B.rod((-0.35, -0.15, 1.1), (0.35, -0.15, 1.1), 0.13, ir2, n=10)
    for s in (-1, 1):
        B.rod((s * 0.4, -0.15, 1.1), (s * 0.4, 0.2, 1.35), 0.025, ir, n=5)
    B.rod((0, 2.98, 3.85), (0, 2.98, 2.2), 0.018, rope_m(), n=5)
    B.box((0, 2.98, 2.1), (0.12, 0.08, 0.22), ir)
    B.done(e)
    return e


STX, ST_Y0, ST_Y1 = -4.25, -149.9, -145.6
STG = 0.62                                                # the pontoon's deck


def landing_stage():
    """a floating pontoon at the pier's west face and the stair up from it"""
    B = Batch('stage', 5, 0.14)
    wet, tb = S('st_wet', '#7c6b55', blot=0.22, spec=0.25, rough=0.5), S('st_timber', '#63533f', blot=0.2)
    for i in range(20):
        B.box((-6.4, -152.35 + i * 0.3, 0.56), (3.6, 0.275, 0.1), wet)
    for x in (-8.15, -4.65):
        B.box((x, -149.5, 0.36), (0.14, 6.0, 0.42), tb)
    for y in (-152.5, -146.5):
        B.box((-6.4, y, 0.36), (3.6, 0.14, 0.42), tb)
    B.box((-6.4, -149.5, 0.12), (3.5, 5.9, 0.28), S('pr_weed', '#3f5a3c', blot=0.3))
    for p in [Vector((-8.28, -151.9 + i * 1.2, STG)) for i in range(5)] + [Vector((x, -152.62, STG)) for x in (-7.6, -6.2, -5.2)]:
        B.rod(p, p - Vector((0, 0, 0.5)), 0.09, rope_m(), n=7)           # rope fenders
    B.box((-7.9, -152.1, 0.72), (0.16, 0.16, 0.5), tb)
    B.box((-7.9, -147.0, 0.9), (0.14, 0.14, 0.9), tb)
    B.done()
    C = Batch('stair', 6, 0.12)
    tr, sr = S('st_tread', '#a08f74', blot=0.2), S('st_string', '#6f5d49', blot=0.2)
    n = 13
    for i in range(n):
        C.box((STX, ST_Y0 + (i + 0.5) * (ST_Y1 - ST_Y0) / n, STG + (i + 1) * (DECK - STG) / n - 0.03), (1.25, 0.34, 0.06), tr)
    for s in (-1, 1):
        x = STX + s * 0.66
        C.beam((x, ST_Y0 - 0.1, 0.5), (x, ST_Y1 + 0.1, DECK - 0.1), 0.08, 0.34, sr)
        for k in range(4):
            t = k / 3
            C.box(Vector((x, lerp(ST_Y0, ST_Y1, t), lerp(STG, DECK, t) + 0.45)), (0.07, 0.07, 0.95), sr)
        C.beam((x, ST_Y0, 1.50), (x, ST_Y1, DECK + 0.88), 0.07, 0.09, tr, tone=1.1)
    C.box((STX + 0.1, ST_Y1 + 0.75, DECK - 0.06), (1.5, 1.5, 0.12), tr)
    for y in (ST_Y1 + 0.2, ST_Y1 + 1.4):
        C.rod((STX - 0.6, y, -2), (STX - 0.6, y, DECK + 0.95), 0.11, S('pr_pile', '#5f5243', blot=0.25, streak=0.2), n=7)
    C.done()


def stair_z(p):
    if p.x > STX + 0.75 or (p.y >= ST_Y1 and p.x > STX - 0.75):
        return DECK
    if p.y <= ST_Y0 or p.x < STX - 0.75:
        return STG
    n = 13
    v = (p.y - ST_Y0) / (ST_Y1 - ST_Y0) * n
    i = math.floor(v)
    return STG + (i + smooth((v - i) * 1.6)) * (DECK - STG) / n


# ================================================================== the train
def move_car(i, f):
    """how far car i (0 = the engine) has moved north by frame f: each coupler takes up in turn, then the pull"""
    if CAMN != 's07_03':
        return 0.0
    t = (f - 98 - i * 5) / FPS
    if t <= 0:
        return 0.0
    v = 0.28 * t + 0.5 * 0.26 * t * t
    return v * smooth(t * 3) + 0.05 * math.exp(-t * 5) * math.sin(t * 26) * (1 if i else 0.3)


CAR_Y = {}
FLOOR = 1.02


def car_root(name, i, y):
    e = link(bpy.data.objects.new(name, None))
    CAR_Y[name] = (i, y)
    bake_vec(e, 'location', range(N), [(TRX, y + move_car(i, f), DECK) for f in range(N)], interp='LINEAR')
    return e


def car_pt(name, f, p):
    i, y = CAR_Y[name]
    return Vector((TRX + p[0], y + move_car(i, f) + p[1], DECK + p[2]))


def iron():
    return S('bx_iron', '#3a3836', blot=0.2, spec=0.2)


def trucks(B, L):
    ir = S('cr_truck', '#3a3836', blot=0.2)
    for y in (-L / 2 + 1.5, L / 2 - 1.5):
        B.box((0, y, 0.5), (1.5, 1.6, 0.22), ir)
        for dy in (-0.5, 0.5):
            for s in (-1, 1):
                B.rod((s * 0.56, y + dy, 0.40), (s * 0.66, y + dy, 0.40), 0.30, ir, n=12)
                B.box((s * 0.74, y + dy, 0.42), (0.1, 0.22, 0.22), ir, tone=1.3)
    for s in (-1, 1):
        B.rod((s * 0.5, -L / 2 + 1.2, 0.62), (s * 0.5, 0, 0.34), 0.025, ir, n=4)
        B.rod((s * 0.5, 0, 0.34), (s * 0.5, L / 2 - 1.2, 0.62), 0.025, ir, n=4)
        B.box((0, s * (L / 2 + 0.28), 0.82), (0.22, 0.6, 0.16), ir)


def boxcar(name, i, y, seed=1, open_=True, L=8.6, W=2.5, H=2.35, hexc='#8f4a35'):
    """a wooden boxcar, hollow, its west door slid open: boards, frames, runners, grab irons, a stirrup"""
    e = car_root(name, i, y)
    B = Batch(name + '_b', seed, 0.10)
    bd, fr = S('bx_' + hexc, hexc, blot=0.2, streak=0.3), S('bx_fr' + hexc, '#6d3527', blot=0.18)
    inn, ir, rf = S('bx_in', '#6b4a35', blot=0.2), iron(), S('bx_roof', '#6f6a62', blot=0.25)
    trucks(B, L)
    B.box((0, 0, FLOOR - 0.12), (W, L, 0.2), fr)
    for k in range(int(L / 0.2)):
        B.box((0, -L / 2 + 0.1 + k * 0.2, FLOOR - 0.005), (W - 0.1, 0.19, 0.03), inn, tone=0.75)
    dw = 1.75
    nb = int(L / 0.15)
    for s in (-1, 1):
        for k in range(nb):
            yy = -L / 2 + (k + 0.5) * L / nb
            if s < 0 and open_ and abs(yy) < dw / 2:
                continue
            t = 1 + B.rp.uniform(-0.1, 0.08)
            B.box((s * (W / 2 - 0.02), yy, FLOOR + H / 2), (0.04, L / nb - 0.012, H), bd, tone=t)
            B.box((s * (W / 2 - 0.06), yy, FLOOR + H / 2), (0.03, L / nb, H), inn, tone=t * 0.42)
        for k in range(16):
            x = -W / 2 + (k + 0.5) * W / 16
            B.box((x, s * (L / 2 - 0.02), FLOOR + H / 2), (W / 16 - 0.012, 0.04, H), bd)
            B.box((x, s * (L / 2 - 0.06), FLOOR + H / 2), (W / 16, 0.03, H), inn, tone=0.42)
        for x in (-W / 2, W / 2):
            B.box((x, s * L / 2, FLOOR + H / 2), (0.1, 0.1, H), fr)
        B.box((s * W / 2, 0, FLOOR + H - 0.06), (0.1, L, 0.16), fr)
        B.box((s * W / 2, 0, FLOOR - 0.02), (0.1, L, 0.2), fr)
        B.box((-W / 2 - 0.02, s * (dw / 2 + 0.05), FLOOR + H / 2), (0.1, 0.12, H), fr)
    if open_:                                                            # the runner and the door, slid north
        B.box((-W / 2 - 0.06, 0.9, FLOOR + H - 0.12), (0.05, dw * 2 + 0.6, 0.08), ir)
        B.box((-W / 2 - 0.05, 0.9, FLOOR + 0.02), (0.05, dw * 2 + 0.4, 0.06), ir)
        for k in range(11):
            B.box((-W / 2 - 0.07, dw + 0.06 + (k - 5) * 0.158, FLOOR + H / 2 - 0.05), (0.04, 0.15, H - 0.2), bd, tone=1.12 + 0.06 * (k % 2))
        for z in (0.35, H - 0.45):
            B.box((-W / 2 - 0.10, dw + 0.06, FLOOR + z), (0.03, 1.7, 0.14), fr)
        B.beam((-W / 2 - 0.10, dw - 0.7, FLOOR + 0.4), (-W / 2 - 0.10, dw + 0.8, FLOOR + H - 0.5), 0.03, 0.13, fr)
    for k in range(4):                                                   # ladder irons at the ends
        for yy in (-L / 2 + 0.35, L / 2 - 0.35):
            B.box((-W / 2 - 0.07, yy, FLOOR + 0.25 + k * 0.5), (0.05, 0.42, 0.04), ir)
    B.box((0, 0, FLOOR + H - 0.03), (W - 0.04, L - 0.04, 0.05), inn, tone=0.35)                         # the ceiling: no sky through the car
    z = FLOOR + H
    for a, b in (((-W / 2 - 0.2, 0), (0, 0.34)), ((0, 0.34), (W / 2 + 0.2, 0))):      # a low gabled roof in strips
        for k in range(int(L / 0.43) + 1):
            y0, y1 = -L / 2 - 0.1 + k * 0.43, -L / 2 - 0.1 + (k + 1) * 0.43
            if y1 < L / 2 + 0.4:
                B.faces([(a[0], y0, z + a[1]), (a[0], y1 - 0.01, z + a[1]), (b[0], y1 - 0.01, z + b[1]), (b[0], y0, z + b[1])], [(0, 1, 2, 3)], rf)
                B.faces([(a[0], y0, z + a[1] - 0.09), (a[0], y1, z + a[1] - 0.09), (b[0], y1, z + b[1] - 0.09), (b[0], y0, z + b[1] - 0.09)], [(0, 1, 2, 3)], inn, tone=0.5)
    B.box((0, 0, z + 0.40), (0.45, L + 0.1, 0.05), fr, tone=1.3)
    B.box((-W / 2 - 0.045, -2.5, FLOOR + 1.62), (0.02, 1.2, 0.26), S('bx_lett', '#a0694f', blot=0.35))       # a faded blank board
    for yy in (-3.4, -2.4, -1.4, 1.4, 2.4, 3.4):
        for zz in (0.16, 0.30, H - 0.2):
            B.box((-W / 2 - 0.05, yy, FLOOR + zz), (0.03, 0.05, 0.05), ir)
    B.box((-W / 2 - 0.05, 0, FLOOR + 0.23), (0.03, L, 0.2), fr, tone=1.1)
    for yy in (-0.65, -0.15):                                            # the stirrup under the door
        B.rod((-W / 2 - 0.1, yy, FLOOR - 0.1), (-W / 2 - 0.1, yy, 0.52), 0.022, ir, n=5)
    B.box((-W / 2 - 0.1, -0.4, 0.5), (0.14, 0.54, 0.04), ir)
    B.done(e)
    return e


def flatcar(name, i, y, seed=2, L=8.6, W=2.5):
    e = car_root(name, i, y)
    B = Batch(name + '_b', seed, 0.13)
    fr, dk = S('fl_fr', '#6a6f6b', blot=0.2, streak=0.2), S('fl_dk', '#9b8a70', blot=0.2)
    trucks(B, L)
    for s in (-1, 1):
        B.box((s * (W / 2 - 0.06), 0, FLOOR - 0.14), (0.14, L, 0.26), fr)
        B.box((0, s * (L / 2 - 0.06), FLOOR - 0.14), (W, 0.14, 0.26), fr)
        for k in range(6):
            B.box((s * (W / 2 + 0.04), -L / 2 + 0.8 + k * 1.4, FLOOR - 0.1), (0.07, 0.12, 0.2), iron())
    for k in range(int(L / 0.22)):
        B.box((0, -L / 2 + 0.11 + k * 0.22, FLOOR - 0.02), (W, 0.205, 0.05), dk)
    rp = random.Random(seed)
    pk = S('pack', '#8a7c56', blot=0.2)
    for k in range(9):                                                   # blanket rolls and packs
        x, yy = rp.uniform(-0.8, 0.9), -3.6 + k * 0.85
        B.rod((x - 0.3, yy, FLOOR + 0.16), (x + 0.3, yy + 0.05, FLOOR + 0.16), 0.15, pk, n=8)
    cargo(B, (0.5, -2.0, FLOOR + 0.02), 'crates', rp, 0.1, 2)
    B.done(e)
    return e


def coach(name, i, y, seed=3, L=9.6, W=2.5):
    """an open-sided coach: posts, a long roof, benches"""
    e = car_root(name, i, y)
    B = Batch(name + '_b', seed, 0.08)
    yl, tr = S('co_body', '#b8934f', blot=0.15, streak=0.2), S('co_trim', '#6b4630', blot=0.15)
    rf, dk = S('co_roof', '#8f948c', blot=0.2), S('fl_dk', '#9b8a70', blot=0.2)
    trucks(B, L)
    B.box((0, 0, FLOOR - 0.12), (W, L, 0.2), tr)
    B.box((0, 0, FLOOR), (W - 0.1, L - 0.1, 0.04), dk)
    for s in (-1, 1):
        for k in range(10):
            yy = -L / 2 + 0.2 + k * (L - 0.4) / 9
            B.box((s * (W / 2 - 0.06), yy, FLOOR + 1.1), (0.09, 0.09, 2.2), tr)
            if k < 9:
                B.box((s * (W / 2 - 0.05), yy + (L - 0.4) / 18, FLOOR + 0.35), (0.05, (L - 0.4) / 9 - 0.08, 0.7), yl)
        B.box((s * (W / 2 - 0.05), 0, FLOOR + 0.72), (0.09, L, 0.07), tr)
        B.box((s * (W / 2 - 0.05), 0, FLOOR + 2.12), (0.07, L, 0.22), yl)
        B.box((0, s * (L / 2 - 0.05), FLOOR + 1.9), (W, 0.08, 0.6), yl)
        B.box((0, s * (L / 2 + 0.3), FLOOR - 0.45), (1.6, 0.4, 0.06), dk)
        B.box((0, s * (L / 2 + 0.2), FLOOR + 0.35), (W * 0.4, 0.05, 0.75), tr)
    for k in range(8):
        B.box((0, -L / 2 + 0.75 + k * 1.1, FLOOR + 0.45), (W - 0.3, 0.4, 0.06), dk, tone=0.8)
    z = FLOOR + 2.25
    E_ = L / 2 + 0.5
    for a, b in (((-W / 2 - 0.25, 0), (-0.5, 0.36)), ((-0.5, 0.36), (0.5, 0.36)), ((0.5, 0.36), (W / 2 + 0.25, 0))):
        B.faces([(a[0], -E_, z + a[1]), (a[0], E_, z + a[1]), (b[0], E_, z + b[1]), (b[0], -E_, z + b[1])], [(0, 1, 2, 3)], rf, tone=1.0)
        B.faces([(a[0], -E_, z + a[1] - 0.06), (a[0], E_, z + a[1] - 0.06), (b[0], E_, z + b[1] - 0.06), (b[0], -E_, z + b[1] - 0.06)], [(0, 1, 2, 3)], tr, tone=0.7)
    for s in (-1, 1):
        B.poly([(-W / 2 - 0.25, s * E_, z - 0.03), (W / 2 + 0.25, s * E_, z - 0.03), (0.5, s * E_, z + 0.35), (-0.5, s * E_, z + 0.35)], yl)
    B.done(e)
    return e


def engine(y):
    """set04_r4's 4-4-0 at narrow-gauge size, with a tender of split wood. Returns the stack's and the whistle's point"""
    def empty(name, loc=(0, 0, 0), rot=(0, 0, 0)):
        o = link(bpy.data.objects.new(name, None))
        o.location, o.rotation_euler = loc, rot
        return o

    def parent(ch, p):
        ch.parent = p
        return ch

    def ico(name, c, r, m, sub=1, sq=(1, 1, 1)):                          # (its coal: this engine burns wood)
        return box(name, (0, 0, 2.0), (0.01, 0.01, 0.01), m)
    ns = dict(globals())
    ns.update(empty=empty, parent=parent, ico=ico, M=dict(
        loco_blk=S('lc_blk', '#34383a', blot=0.15, spec=0.2, rough=0.5), loco_box=S('lc_box', '#5a5d5c', blot=0.15), loco_cab=S('lc_cab', '#7a3d2c', blot=0.15),
        lamp=emat('lc_lamp', '#f4e2b0', 0.9), coal=S('lc_wood', '#a7835a', blot=0.2), rail=S('lc_rail', '#8d8880', spec=0.4, rough=0.35),
        brass=S('lc_brass', '#c39a45', spec=0.5, rough=0.35), cabred=S('lc_red', '#9b4732', blot=0.12), dark=S('h_dark', '#26262a', blot=0.05),
        iron=S('lc_iron', '#3b3b3b', blot=0.1), iron2=S('lc_iron2', '#4a4845')))
    borrow('set04_r4.py', ('_cylY', 'loco', 'tender'), ns)
    borrow('set04_culebra.py', ('wheels',), ns)
    k = 0.85
    e = car_root('train0', 0, y)
    lo, te = ns['loco']('lc'), ns['tender']('td', random.Random(3))
    for o, dy in ((lo, 0.0), (te, -7.6 * k)):
        o.parent = e
        o.location, o.scale = (0, dy, 0.10 - 0.30 * k), (k, k, k)
    B = Batch('td_wood', 5, 0.18)
    w, we = S('lc_wood2', '#a7835a', blot=0.2), S('lc_woode', '#d0aa78', blot=0.1)
    for lv in range(4):
        for j in range(3):
            for i in range(6):
                x, yy, z = -0.95 + i * 0.38 + B.rp.uniform(-0.05, 0.05), -1.3 + j * 1.3, 3.1 + lv * 0.22
                B.rod((x, yy - 0.58, z), (x, yy + 0.58, z + B.rp.uniform(-0.04, 0.04)), 0.12, w, n=5)
                B.rod((x, yy - 0.60, z), (x, yy - 0.585, z), 0.11, we, n=5)
    B.done(te)

    def st(f):
        return Vector((TRX, y + move_car(0, f) + 3.75 * k, DECK + 5.1 * k - 0.15))
    puffs('wood', st, n=18, period=120, rise=13, wind=(5.5, 4.5), r0=0.45, r1=3.6, cols=('#70797c', '#a7adab', '#d9d9cc'), alpha=0.72, seed=4)
    return st, (lambda f: Vector((TRX + 0.26, y + move_car(0, f) - 1.25 * k, DECK + 3.75 * k)))


def train_(y):
    r = engine(y)
    boxcar('car1', 1, y - 14.3, 11)
    flatcar('car2', 2, y - 23.5, 12)
    boxcar('car3', 3, y - 32.8, 13)
    coach('car4', 4, y - 42.6, 14)
    return r


def car_man(nm, name, car, p, face, seed, cell=None, flip=False, h=None, frames=None, sil=False):
    """a man riding a car: his foot (or, for the seated cells, his seat) at p in the car's space"""
    c = man(nm, seed, h, sil, 0.0)
    for f in (frames or range(N)):
        q = car_pt(car, f, p)
        if cell:
            cc, fl = cell(f) if callable(cell) else (cell, flip)
        else:
            cc, fl, _ = pick(name, face, q, cam_at(N // 2))
        if cc.startswith('pc'):
            q = q - Vector((0, 0, sset(name)[2][cc]['h'] * card_scale(name, cc, c.height) * SEAT_Z))
        c.set(f, name, cc, fl, q)
    return c


# ================================================================== the shore, the town, the far land
def shore():
    sd, gr = S('sh_sand', '#c9b487', blot=0.18), S('sh_grass', '#7f9450', blot=0.22)
    B = Batch('shore', 9, 0.08)
    rp = random.Random(4)
    e0 = [(x, 1.5 + 4 * math.sin(x * 0.021) + 2 * math.sin(x * 0.07)) for x in [-420 + i * 14 for i in range(62)]]
    for a, b in zip(e0, e0[1:]):
        for (d0, z0), (d1, z1), m in (((-5, -0.5), (3, 0.6), sd), ((3, 0.6), (11, 1.5), sd), ((11, 1.5), (30, 2.4), gr), ((30, 2.4), (90, 3.4), gr), ((90, 3.4), (420, 6.0), gr)):
            B.faces([(a[0], a[1] + d0, z0), (b[0], b[1] + d0, z0), (b[0], b[1] + d1, z1), (a[0], a[1] + d1, z1)], [(0, 1, 2, 3)], m)
    B.done()
    lap('shorefoam', [(x, y - 4.2, 0) for x, y in e0[::2]], w=1.2, a=0.8)
    plants('shoretuft', [(rp.uniform(-120, 160), rp.uniform(12, 24), 1.6) for _ in range(110)], 5, '#6d8a40', 2.2)


def gnd(y):
    return 1.6 if y < 20 else 2.4 if y < 60 else 3.2


def town():
    rp = random.Random(12)
    wood_house('customs', (-13.5, 15, 1.7), 0.06, rp, 13, 8, 2, '#d9c9a2', '#a9aca4', '#efe6cf', 0.8, shut='#4b7a6c')
    H_ = [(13, 20, 10, 7, 1, '#b98d5e'), (27, 15, 9, 7, 1, '#8fa596'), (-30, 18, 11, 7, 1, '#c7a06d'), (-46, 15, 9, 6, 1, '#c98d74'), (42, 19, 12, 7, 2, '#d2c29b'),
          (60, 16, 9, 6, 1, '#b3895d'), (-62, 20, 10, 7, 1, '#a3b09a'), (12, 44, 9, 7, 1, '#cfae7c'), (-16, 42, 11, 7, 2, '#c2a27a'), (30, 46, 10, 7, 1, '#c98d74'),
          (-36, 46, 10, 7, 1, '#b7b594'), (78, 22, 9, 6, 1, '#cdb98c'), (-80, 17, 9, 6, 1, '#b98d5e'), (54, 48, 10, 7, 1, '#a3b09a')]
    for i, (x, y, w, d, s, c) in enumerate(H_):
        wood_house(f'h{i}', (x, y, gnd(y)), rp.uniform(-0.08, 0.08), rp, w, d, s, c, rp.choice(('#9c9a94', '#b08a6c', '#8d9794')), z0=rp.choice((0.5, 0.8)))
    for i, (x, y, k, s) in enumerate([(-24, 10, 0, 1.0), (-21, 13, 2, 0.9), (7, 13, 1, 0.95), (20, 11, 3, 1.0), (35, 10, 0, 1.05), (36.5, 13, 2, 1.0), (52, 11, 1, 0.9),
                                      (-39, 10, 3, 1.0), (-54, 11, 1, 1.0), (-56, 14, 0, 0.9), (70, 12, 2, 1.0), (-71, 11, 2, 1.1), (3, 34, 1, 1.15), (-25, 33, 0, 1.2),
                                      (22, 36, 2, 1.2), (45, 34, 3, 1.15), (-48, 36, 1, 1.1), (90, 14, 0, 1.1), (-92, 12, 3, 1.0), (105, 12, 1, 1.1), (64, 36, 0, 1.2),
                                      (-8, 60, 3, 1.3), (9, 62, 0, 1.3)]):
        palm(f'tpalm{i}', (x, y, gnd(y) - 0.2), k, s, rp.uniform(0, 6.28))
    for i, (x, y, r) in enumerate([(-30, 60, 7), (-8, 72, 8), (20, 66, 7), (44, 70, 8), (70, 62, 7), (-58, 64, 8), (-85, 45, 7), (100, 50, 8), (125, 30, 7), (-110, 30, 7),
                                   (150, 28, 7), (-135, 26, 7), (172, 30, 8), (-160, 28, 8), (200, 26, 8)]):
        tree(f'tt{i}', (x, y, gnd(y)), r, i % 3, '#4b7040' if i % 2 else '#3f6238')
    B = Batch('tank', 3, 0.1)                                             # the water tank on its trestle
    tb, tk, ir = S('tk_tb', '#7a6650', blot=0.2), S('tk_w', '#8f6a48', blot=0.2, streak=0.3), iron()
    c = Vector((7.5, 8, 1.6))
    for sx in (-1.3, 1.3):
        for sy in (-1.3, 1.3):
            B.beam(c + Vector((sx * 1.2, sy * 1.2, 0)), c + Vector((sx, sy, 4.6)), 0.24, 0.24, tb)
    for s in (-1, 1):
        B.beam(c + Vector((-1.5, s * 1.5, 0.5)), c + Vector((1.4, s * 1.4, 4.2)), 0.1, 0.16, tb)
        B.beam(c + Vector((s * 1.5, -1.5, 4.2)), c + Vector((s * 1.4, 1.4, 0.5)), 0.1, 0.16, tb)
    B.box(c + WT(4.7), (3.6, 3.6, 0.2), tb)
    B.rod(c + WT(4.8), c + WT(7.6), 1.7, tk, n=16, r2=1.6)
    for z in (5.1, 5.9, 6.7, 7.4):
        B.rod(c + WT(z), c + WT(z + 0.07), 1.72, ir, n=16)
    B.rod(c + WT(7.6), c + WT(8.6), 1.9, S('tk_roof', '#8d9794', blot=0.2), n=16, r2=0.1)
    B.rod(c + Vector((-1.6, 0, 5.2)), c + Vector((-3.4, 0, 4.4)), 0.1, ir, n=6)
    B.done()
    cyl('staff', (-5.0, 7.5, 1.6), 0.07, 11.0, S('staffw', '#e8e2d2'), n=7)
    cloth('nicflag', (-4.95, 7.5, 12.4), 3.4, 2.1, ('#3f78b8', '#f1ead8', '#3f78b8'), fly=(1, 0.3), emblem=('#c9cf9d', 0.09, 0.13))


def far_land(vaz, vdist=5200.0, vh=900.0):
    """the Maribios chain in haze layers and San Cristobal at azimuth vaz from this lens (cheated per shot: logged)"""
    c0 = cam_at(0)
    a = math.radians(vaz)
    d = Vector((math.sin(a), math.cos(a), 0))
    s = Vector((d.y, -d.x, 0))

    def P(u, r, z):
        return tuple(Vector((c0.x, c0.y, z)) + d * r + s * u)
    volcano('cristobal', P(0, vdist, 0), 3300, vh, ('#3f6b45', '#40625c', '#5d6f70'), k=13500)
    volcano('casita', P(1750, vdist + 700, 0), 2100, vh * 0.50, ('#46704c', '#48686a', '#5f7478'), seed=5, k=9500)
    volcano('telica', P(-3300, vdist + 1800, 0), 2600, vh * 0.52, ('#46704c', '#48686a', '#5f7478'), seed=8, k=9500)
    ridge('hills2', [P(u, 3500, z) for u, z in ((-4200, 60), (-3000, 190), (-2100, 120), (-1200, 175), (-300, 90), (600, 150), (1500, 240), (2300, 130), (3300, 210), (4300, 80))],
          700, ('#4f7d4a', '#35603f'), 5, k=8000, away=tuple(d[:2]))
    ridge('hills1', [P(u, 1500, z) for u, z in ((-2600, 26), (-1900, 62), (-1200, 34), (-600, 58), (0, 30), (500, 46), (1100, 78), (1700, 40), (2600, 60))],
          420, ('#5a8a42', '#33603a'), 9, k=6000, away=tuple(d[:2]))
    top = Vector(P(0, vdist, vh * 0.97))                                  # a thin plume, leaning with the wind
    puffs('plume', lambda f: top, n=9, period=900, rise=240, wind=(700, 420), r0=45, r1=170, cols=('#b9c4c2', '#d5d8cd', '#efeadb'), alpha=0.55, seed=2, spin=8)


def sky_wall(az):
    """the wet-season cumulus wall over the cordillera; a clear zenith"""
    lo = ('#9fb9ba', '#c6d6cd', '#e3e8d8')
    cloud('cum1', az - 31, 2.5, 34, cols=lo, alpha=1.0, hz=0.55)
    cloud('cum3', az + 25, 2.0, 38, cols=lo, alpha=1.0, hz=0.55, flip=True)
    cloud('cum4', az - 2, 3.0, 24, cols=lo, alpha=1.0, hz=0.55, squash=1.1)
    cloud('cum2', az - 16, 6.5, 24, hz=0.15)
    cloud('cum0', az + 18, 9.0, 21, hz=0.15, flip=True)


# ================================================================== shots
def shot_s07_01():
    """stepping ashore"""
    c0, c1 = Vector((-16.9, -152.4, 2.05)), Vector((-16.7, -151.6, 2.2))

    def camf(f):
        u = ease_io(f / (N - 1))
        br = 0.05 * math.sin(f / FPS * 1.2) if LIFE else 0
        p = c0.lerp(c1, u) + Vector((0, 0, br))
        t = Vector((-6, lerp(-152.7, -151.5, u), lerp(1.95, 2.45, u) + br * 0.7))
        return p, t, 34, 9.4, 5.6, 0.008 * math.sin(f / FPS * 0.9)
    bake_camera(camf)
    sky_wall(84)
    far_land(71, vh=1000)
    sea()
    pier(-186, 0, -170, -125)
    landing_stage()
    lap('stagefoam', [(-8.4, -146.4, 0), (-8.45, -149.5, 0), (-8.4, -152.6, 0), (-6.4, -152.8, 0), (-4.6, -152.6, 0)], w=0.22, a=0.65)
    D = Batch('deckgoods', 8, 0.1)
    rp = random.Random(6)
    cargo(D, (-2.2, -156.3, DECK), 'sacks', rp, 0.05, 4)
    cargo(D, (-2.0, -159.4, DECK), 'sacks', rp, -0.05, 3)
    cargo(D, (-0.6, -142.2, DECK), 'logs', rp, 0.0, 3)
    cargo(D, (-2.5, -153.9, DECK), 'barrels', rp, 0.2, 5)
    for y in (-157.5, -150.6, -143.0, -139):
        bollard(D, (PX0 + 0.45, y, DECK))
    coil(D, (PX0 + 0.75, -151.4, DECK))
    D.done()
    cr = hand_crane((2.3, -153.2, DECK), 0.9)
    if LIFE:
        bake(cr, 'rotation_euler', 2, FR2, [0.9 + 0.03 * math.sin(f / FPS * 0.8) for f in FR2], 'LINEAR')
    # the whaleboat, bows-on to the stage; its men go one by one
    wb = Boat('wb', lambda f: (-6.75, -156.95, 0.0), 3, amp=0.05, roll=1.3, pitch=0.5)
    whaleboat('wb', wb)
    side = [(-0.36, 5), (0.36, 5), (-0.36, 4), (0.36, 4), (-0.36, 3), (0.36, 3), (-0.36, 2), (0.36, 2)]
    for i, t0 in enumerate([-118, -78, -44, -6, 33, 64, 101, 131]):
        q = t0 - 26
        sx, sy = side[i]
        if q > 0:
            rider(f'wait{i}', wb, mname(40 + i), (sx, WB_T[sy], WB['seat'] + 0.02), 0, 40 + i, frames=range(0, min(N, q)))
        yx = -6.55 + 0.25 * (i % 2)
        step_ashore(f'go{i}', wb, 40 + i, t0, (0.0, 3.35, 0.56), (-6.75, -152.5, STG), STG,
                    [(yx, -150.9, 0), (STX, ST_Y0 - 0.15, 0), (STX, ST_Y1 + 0.5, 0), (-2.6, ST_Y1 + 1.0, 0), (-2.4, -120, 0)], queue=max(0, q), zfn=stair_z, speed=1.12)
    for j, (sx, sy) in enumerate([(-0.36, 1), (0.36, 1), (-0.36, 0), (0.36, 0)]):
        rider(f'stay{j}', wb, mname(60 + j), (sx, WB_T[sy], WB['seat'] + 0.02), 0, 60 + j)
    live_rope('painter', lambda f: wb.pt(f, (0.0, 4.2, 0.95)), lambda f: (-7.9, -152.1, 0.95), 0.12, 0.018, S('rope_l', '#cdb88a', blot=0.1))
    wb.bake()
    lap('wbfoam', [(-8.0, -160, 0), (-7.95, -157, 0), (-7.7, -154.6, 0), (-6.9, -152.95, 0)], w=0.14, a=0.5)
    # a bluejacket holds the boat in; a man at the stair head; men already on the deck
    stander('bow', BLU, (-7.5, -148.3, STG), 200, 5)
    stander('sgt', MAR, (-2.75, -146.9, DECK), 205, 8, h=1.80)
    for i, (x, y) in enumerate([(-1.9, -141.5), (-2.7, -139.6)]):
        path_walk(f'dk{i}', mname(80 + i), [(x, y, DECK), (x, y + 40, DECK)], 80 + i, speed=1.1)
    stander('dw1', 'ep4_canal_worker_v2', (-1.0, -155.2, DECK), 250, 13, h=1.68)
    stander('dw2', 'ep4_canal_worker_v5', (-1.6, -157.8, DECK), 300, 14, h=1.72)
    # beyond the piles: the launch with a second boat in tow, the gunboat at anchor, the mangrove coast
    la = Boat('la', lambda f: (19 + 0.1 * f / FPS, -160 + 1.5 * f / FPS, -0.07), 7, amp=0.06, roll=1.2)
    launch_boat('la', la, smoke_k=1.5)
    la.bake()
    wake('law', la.path, 12.2, 2.8, 20)
    w2 = Boat('w2', lambda f: (18.6 + 0.1 * f / FPS, -175 + 1.5 * f / FPS, -0.07), 9, amp=0.06)
    whaleboat('w2', w2, seed=2)
    for j in range(8):
        rider(f'w2r{j}', w2, mname(90 + j), (-0.36 if j % 2 else 0.36, WB_T[j // 2 + 1], WB['seat']), 0, 90 + j)
    w2.bake()
    live_rope('tow', lambda f: la.pt(f, (0, -6.0, 0.9)), lambda f: w2.pt(f, (0, 4.3, 0.8)), 0.35, 0.025)
    an = VK['nashville']('annapolis', (330, -118, 0), math.radians(104), scheme='grey', smoke=0)
    ship_haze(an, 1500)
    ship_smoke('ansm', an, n=7, period=260, rise=15, wind=(16, 14), r0=0.8, r1=5)
    # our own boat's gunwale and an oar, lower left
    F = Batch('ours', 3, 0.05)
    tr, ht, oa = S('fg_tr', '#4a3527', blot=0.1), S('fg_h', '#b9b4a2', blot=0.1), S('wb_oar', '#c9a673', blot=0.1)

    def gw(t):
        return Vector((-14.35 - 0.75 * t ** 2, -150.2 + 1.9 * (1 - t) - 0.4 * t, 1.18 - 0.22 * t))
    for i in range(8):
        a, b = gw(i / 8), gw((i + 1) / 8)
        F.beam(a, b, 0.10, 0.07, tr)
        F.faces([a, b, b - Vector((0.1, 0, 0.6)), a - Vector((0.1, 0, 0.6))], [(0, 1, 2, 3)], ht)
    F.rod((-15.0, -151.2, 0.98), (-13.3, -149.6, 1.28), 0.035, oa, n=7)
    F.box((-13.05, -149.37, 1.32), (0.75, 0.17, 0.035), oa, rot=0.75)
    of = F.done()
    if LIFE:
        bake(of, 'location', 2, range(N), [0.05 * math.sin(f / FPS * 1.2 + 0.4) for f in range(N)], 'LINEAR')
    birds((40, -140, 0), 5, z=11, seed=4, kind='pelican', line=True, heading=(-0.25, 1, 0), speed=0.8, size=1.2)
    birds((60, -120, 0), 4, 30, 22, 6, 'frigate', 1.4)
    haze_box('air', (-14, -260, -2), (420, 60, 30), 0.0007)


def shot_s07_02():
    """the pier, down the lens"""
    c0, c1 = Vector((-1.15, -112.0, 4.10)), Vector((-1.0, -108.2, 4.45))

    def camf(f):
        u = ease_io(f / (N - 1)) * 0.6 + 0.4 * f / (N - 1)
        p = c0.lerp(c1, u) + drift(f, 0.012)
        return p, p + Vector((0.55, 30, 0.75 - 0.5 * u)), 40, 9.0, 5.6
    bake_camera(camf)
    sky_wall(2)
    far_land(1.5, vh=980)
    sea()
    pier(-130, 0, -116, -60)
    shore()
    town()
    train_(-35.0)
    column('col', [(-2.65, -106.3), (-1.85, -106.2)], 8, 1.45, 1.25, zfn=lambda p: DECK)
    column('far', [(-2.9, -76), (-2.0, -76)], 6, 1.45, 1.1, zfn=lambda p: DECK, seed=2)
    D = Batch('deckgoods', 8, 0.1)
    rp = random.Random(6)
    cargo(D, (2.75, -92.5, DECK), 'sacks', rp, 1.57, 3)
    cargo(D, (2.85, -97.6, DECK), 'barrels', rp, 1.57, 3)
    bollard(D, (PX1 - 0.5, -103.6, DECK))
    coil(D, (PX1 - 0.95, -104.6, DECK), 0.36, 4)
    for y in range(-98, -20, 12):
        bollard(D, (PX0 + 0.35, y, DECK))
        bollard(D, (PX1 - 0.35, y + 5, DECK))
    D.done()
    stander('g1', BLU, (-3.2, -90.5, DECK), 150, 3)
    stander('g2', BLU, (2.95, -101.2, DECK), 235, 4)
    stander('dw1', 'ep4_canal_worker_v3', (2.75, -90.6, DECK), 220, 13, h=1.68)
    stander('dw2', 'ep4_canal_worker_v6', (3.0, -95.2, DECK), 250, 14, h=1.71)
    for i, (x, y, cy) in enumerate([(0.05, -80.2, ('pb1', 'pb2')), (0.0, -72.5, ('pb1', 'pb3')), (0.05, -69.6, ('pb2', 'pb3'))]):
        stander(f'cl{i}', mname(30 + i), (x - 0.25, y, DECK + (0.35 if i else 0.0)), 90, 30 + i, cell=lambda f, cy=cy, i=i: (cy[((f + i * 17) // 44) % 2], False))
    for i in range(7):
        car_man(f'co{i}', mname(50 + i), 'car4', (-0.7 + 0.45 * (i % 4), -4.0 + 1.1 * i, FLOOR + 0.48), 0, 50 + i, cell='pc3')
    for i, (n_, x, y) in enumerate((('ep4_nic_woman', -9.5, 8.3), ('ep4_nic_man', -11, 8.0), ('ep4_nic_boy', -8.6, 8.1), ('ep4_nic_man', 10.5, 10.5), ('ep4_nic_woman', 12, 10.8))):
        stander(f'tn{i}', n_, (x, y, 1.6), 180, 70 + i, cell='pa1', flip=i % 2 == 0, h=(1.60, 1.70, 1.3, 1.68, 1.58)[i])
    birds((30, -60, 0), 5, z=9, seed=4, kind='pelican', line=True, heading=(-1, 0.25, 0), speed=1.0, size=1.2)
    birds((-20, 40, 0), 5, 35, 30, 6, 'frigate', 1.3)
    haze_box('air', (-200, -100, -2), (200, 90, 30), 0.0009)


def shot_s07_03():
    """boarding the train; the lower-third hold"""
    c0, c1 = Vector((-3.0, -66.0, 4.72)), Vector((-2.85, -65.2, 4.78))
    az = math.radians(21.5)

    def camf(f):
        u = smooth(f / (N - 1)) * 0.75 + 0.25 * f / (N - 1)
        p = c0.lerp(c1, u) + drift(f, 0.01)
        return p, p + Vector((math.sin(az) * 10, math.cos(az) * 10, 0.28)), 35, 7.2, 4.0
    bake_camera(camf)
    sky_wall(10)
    far_land(6, vh=1050)
    sea()
    pier(-90, 0, -72, -30)
    shore()
    town()
    _, wh = train_(-25.2)
    puffs('whist', wh, n=14, period=44, rise=5.5, wind=(2.6, 2.0), r0=0.12, r1=1.5, cols=('#cfd9d6', '#f0efe4', '#fffdf2'), alpha=0.9, burst=(66, 92), seed=8)
    puffs('cylst', lambda f: (TRX - 1.0, -25.2 + move_car(0, f) + 2.6, DECK + 1.0), n=10, period=40, rise=1.2, wind=(-1.6, 0.4), r0=0.15, r1=1.1,
          cols=('#cfd9d6', '#ecebe0', '#fbf8ec'), alpha=0.7, burst=(96, 999), seed=9)
    irons = []
    GX, GY = -1.42, -0.68                                    # the grab iron, beside the door

    def climber(i, t0, yo, seed):
        """he steps up from the queue, takes the iron, gets a foot on the stirrup, pulls up, is inside"""
        nm = mname(seed)
        c = man(f'cl{i}', seed, breath=0.0)
        seq = [(t0, 'pb1', (-1.95, yo, 0.0)), (t0 + 16, 'pb2', (-1.75, yo, 0.14)), (t0 + 30, 'pb3', (-1.40, yo, 0.52)), (t0 + 42, 's135', (-0.75, yo + 0.35, FLOOR))]
        for k in range(3):                                   # slide each drawing along so its fists close on the one iron
            t, cell, p = seq[k]
            c.set(t + 1, nm, cell, False, car_pt('car3', t + 1, p))
            q = [c.cell_px_world(t + 1, *pt) - car_pt('car3', t + 1, (0, 0, 0)) for pt in sset(nm)[1]['fist'][cell]]
            seq[k] = (t, cell, (p[0] + GX - sum(v[0] for v in q) / len(q), p[1] + GY - sum(v[1] for v in q) / len(q), p[2]))
        cyc = sset(nm)[1]['walk_away']
        wx, wy = ((-3.2, yo - 0.3), (-3.15, yo - 0.35), (-3.45, yo - 1.75))[i]    # each man waits on his own spot
        for f in range(0, min(N, t0 + 56)):
            cur = [s for s in seq if f >= s[0]]
            if cur:
                c.set(f, nm, cur[-1][1], False, car_pt('car3', f, cur[-1][2]))
            else:
                u = smooth((f - (t0 - 40)) / 36)
                go = 0 < u < 1
                c.set(f, nm, cyc[int(u * 1.6 / 0.36) % 4] if go else 's135', False, car_pt('car3', f, (lerp(wx, -2.35, u), lerp(wy, yo, u), 0)))
        for s in seq[:3]:
            if 0 <= s[0] + 1 < N:
                for pt in sset(nm)[1]['fist'][s[1]]:
                    irons.append(c.cell_px_world(s[0] + 1, *pt) - car_pt('car3', s[0] + 1, (0, 0, 0)))
    climber(0, 8, -0.55, 21)
    climber(1, 66, -0.55, 24)
    climber(2, 126, -0.55, 27)
    xs, ys, zs = ([q[k] for q in irons] for k in range(3))
    LOG.append('fists (car space) x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
    B = Batch('grab', 2, 0.02)
    ir = S('bx_grab', '#57534e', spec=0.3, rough=0.4)
    gx, gy = GX, GY
    B.rod((gx, gy, FLOOR - 0.05), (gx, gy, FLOOR + 1.5), 0.018, ir, n=7)
    for z in (FLOOR + 0.0, FLOOR + 1.45):
        B.rod((gx, gy, z), (-1.28, gy, z), 0.022, ir, n=6)
    B.done(bpy.data.objects['car3'])
    # the cars already hold men: one on the sill with his legs out, shapes inside, more on the flat car
    car_man('sill1', mname(31), 'car3', (-1.22, 0.62, FLOOR + 0.02), 0, 31, cell='pc2', flip=True)
    for i, (x, y) in enumerate([(0.3, 0.3), (0.65, -0.35), (0.75, 0.75)]):
        car_man(f'in{i}', mname(33 + i), 'car3', (x, y, FLOOR), 260, 33 + i, h=1.70)
    for i in range(7):
        car_man(f'fl{i}', mname(50 + i), 'car2', (-0.85 + 0.55 * (i % 3), -3.4 + 1.05 * i, FLOOR + 0.40), 0, 50 + i, cell='pc1' if i % 2 else 'pc2', flip=i % 4 == 0)
    car_man('bx1', mname(61), 'car1', (-1.2, 0.2, FLOOR + 0.02), 0, 61, cell='pc2', flip=True)
    stander('q1', mname(71), (-0.15, -60.75, DECK), 350, 71)
    stander('g1', BLU, (-2.75, -47.5, DECK), 140, 3)
    stander('dw1', 'ep4_canal_worker_v3', (-2.3, -40.5, DECK), 150, 13, h=1.68)
    stander('dw2', 'ep4_canal_worker_v6', (-2.9, -38.8, DECK), 130, 14, h=1.71)
    column('far', [(-2.6, -44), (-1.8, -44)], 4, 1.5, 1.0, zfn=lambda p: DECK, seed=2)
    D = Batch('deckgoods', 8, 0.1)
    rp = random.Random(6)
    cargo(D, (-2.75, -36.5, DECK), 'sacks', rp, 0.0, 3)
    cargo(D, (-2.8, -50.2, DECK), 'barrels', rp, 1.57, 3)
    for y in range(-56, -20, 9):
        bollard(D, (PX0 + 0.35, y, DECK))
    coil(D, (PX0 + 0.85, -57.4, DECK), 0.36, 4)
    D.done()
    birds((-30, -10, 0), 5, z=12, seed=4, kind='pelican', line=True, heading=(1, 0.3, 0), speed=1.0, size=1.2)
    birds((-10, 60, 0), 5, 35, 34, 6, 'frigate', 1.3)
    haze_box('air', (-200, -60, -2), (200, 90, 30), 0.0009)


globals()['shot_' + CAMN]()
finish(amb_hue={'day': 0.50, 'night': 0.6})
