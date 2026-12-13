# EP 4 SET 8: Veracruz, April 21, 1914 (an afternoon wave of boats; smoke already over the city) and the same waterfront
# later the same day. Blender 4.1 EEVEE legacy. Run through ep4/tools/landing.sh. Env as set07. Kit: landing_kit.py.
# World: metres, +x east (the harbour), +y north, sea z 0, quay z 2.4, the quay's face along x 0, the city west of it.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CAMN = os.environ.get('CAM', 's08_01')
SETN = 'set08'
ED = {}
exec(open(os.path.join(HERE, 'set08_edit.py')).read(), ED)
# the colour script: a heavy overcast with one pale slot low in the south-west behind the city (01, 02: steel and bone);
# two hours later the slot is dull brass and rakes along the Malecon (03)
DAY = dict(
    elev=17, az=243, e=2.6, col=(0.98, 0.95, 0.86), soft=3.0, casc=240,
    sky=[(0.0, '#ffe2a6'), (0.05, '#f6d3a0'), (0.11, '#cdbfa8'), (0.20, '#86a0a6'), (0.36, '#5c7f8c'), (1.0, '#4a5f69')],
    glow='#fff6dc', glow_k=0.28, glow_p=14, glow_at=(243, 5), amb=((0.34, 0.42, 0.48), 0.72),
    haze='#93a1a2', hk=1500.0, haze_k=0.9, cloud=('#59697a', '#8a9294', '#e3c79b'),
    sea=('#2f4a4b', '#476565', '#7f9a90', '#f0dcb4'), path=(243, 9, 0.35, '#cbd2c5'), sea_e=0.5, sea_spec=0.0, sea_h0=250, sea_h1=2500,
    foam='#d5dcd2', wind=(-0.6, -2.4), frond=('#45603a', '#2c4430'), extra={'top': (68, 95, 0.9, (0.80, 0.90, 1.0))})
BRASS = dict(
    DAY, elev=11, az=191, e=7.0, col=(1.0, 0.78, 0.50), soft=1.5,
    sky=[(0.0, '#ffe7ae'), (0.05, '#f7cf88'), (0.12, '#c9a47a'), (0.22, '#7f7b76'), (0.5, '#565c64'), (1.0, '#434b56')],
    glow='#ffd791', glow_k=0.55, glow_p=8, glow_at=(194, 4), amb=((0.34, 0.38, 0.50), 0.85), haze='#b7a88f', hk=1100.0,
    cloud=('#4f545c', '#857b70', '#d9b27a'), sea=('#2c4147', '#46595c', '#7a7f76', '#f0d7a4'), path=(172, 16, 0.5, '#f0c884'), foam='#d9d3c0',
    extra={'top': (68, 60, 0.5, (0.70, 0.82, 1.0))})
LIGHT = BRASS if CAMN == 's08_03' else DAY
if CAMN == 's08_02':                                       # turned away from the slot: its light falls full on the boats
    LIGHT = dict(DAY, e=4.4, hk=2000.0, amb=((0.34, 0.42, 0.48), 0.60), glow_at=(90, 6), glow_k=0.35, path=(88, 14, 0.4, '#f0dcb4'))
exec(compile(open(os.path.join(HERE, 'landing_kit.py'), encoding='utf-8').read(), 'landing_kit.py', 'exec'), globals())

QZ = 2.4
SMK = ('#39383a', '#5f5b57', '#8d857a')


def V(*a):
    return Vector(a)


def frame_axes(az):
    a = math.radians(az)
    d = V(math.sin(a), math.cos(a), 0)
    return d, V(d.y, -d.x, 0)


# ================================================================== the city
def plaster(hexc):
    return S('vp' + hexc, hexc, blot=0.16, streak=0.28, facet=0.05)


def arcade(name, x, y0, y1, hexc, storeys=2, depth=16.0, bay=4.2, trim='#e9e0c8', shut='#54706a', parapet=True, real=True, seed=1, fh=4.4, stain=True):
    """a waterfront block facing east (+x): a ground-floor arcade with real depth, an upper floor of tall shuttered windows
    with balconies, cornices, a flat roof behind a parapet. x = the front plane"""
    B = Batch(name, seed, 0.06)
    W_, T_ = plaster(hexc), S('vt' + trim, trim, blot=0.12, streak=0.2)
    SH, DK, PL = S('vs' + shut, shut, blot=0.15, streak=0.2), S('v_dark', '#24272b', blot=0.05), S('v_plinth', '#8d8674', blot=0.25)
    IR = S('v_iron', '#2f3436', blot=0.1)
    n = max(1, int(round((y1 - y0) / bay)))
    b = (y1 - y0) / n
    g = 3.2                                                              # the arcade's depth
    z0 = QZ
    pw = 0.75
    r = (b - pw) / 2
    sp = fh - 0.75 - r
    top = z0 + fh * storeys
    B.box((x - depth / 2 - g, (y0 + y1) / 2, (z0 + top) / 2), (depth, y1 - y0, top - z0), W_, tone=0.62)     # the body behind
    if storeys > 1:
        B.box((x - g / 2 - 0.2, (y0 + y1) / 2, (z0 + fh + top) / 2), (g + 0.4 - 0.4, y1 - y0, top - z0 - fh), W_, tone=1.0)
    B.box((x - g / 2 - 0.3, (y0 + y1) / 2, z0 + fh - 0.06), (g + 0.2, y1 - y0, 0.12), W_, tone=0.5)          # the arcade's ceiling
    B.box((x - g / 2, (y0 + y1) / 2, z0 + 0.06), (g, y1 - y0, 0.12), PL, tone=1.15)
    for i in range(n + 1):
        y = y0 + i * b
        B.box((x - 0.25, y, z0 + sp / 2), (0.5, pw, sp), W_)
        B.box((x - 0.23, y, z0 + 0.45), (0.58, pw + 0.1, 0.9), PL, tone=1.0 + 0.2 * B.rp.random())
        B.box((x - 0.22, y, z0 + sp - 0.06), (0.6, pw + 0.12, 0.16), T_)
    for i in range(n):
        yc = y0 + (i + 0.5) * b
        m = 10
        arc = [(yc + r * math.cos(PI * k / m), z0 + sp + r * math.sin(PI * k / m)) for k in range(m + 1)]
        zt = z0 + fh
        for k in range(m):
            (ya, za), (yb, zb) = arc[k], arc[k + 1]
            B.faces([(x, ya, za), (x, yb, zb), (x, yb, zt), (x, ya, zt)], [(0, 1, 2, 3)], W_, tone=1.0)      # the spandrel
            B.faces([(x, ya, za), (x, yb, zb), (x - 0.5, yb, zb), (x - 0.5, ya, za)], [(0, 1, 2, 3)], W_, tone=0.72)
            B.faces([(x + 0.03, ya, za), (x + 0.03, yb, zb), (x + 0.03, yc + (yb - yc) * 1.09, z0 + sp + (zb - z0 - sp) * 1.09), (x + 0.03, yc + (ya - yc) * 1.09, z0 + sp + (za - z0 - sp) * 1.09)], [(0, 1, 2, 3)], T_, tone=1.0)
        for s in (-1, 1):
            B.faces([(x, yc + s * r, z0 + sp), (x, yc + s * b / 2, z0 + sp), (x, yc + s * b / 2, zt), (x, yc + s * r, zt)], [(0, 1, 2, 3)], W_, tone=1.0)
        B.box((x - g + 0.02, yc, z0 + 1.5), (0.1, 1.5, 3.0), DK)                                              # doors in the shade
        for s in (-1, 1):
            B.box((x - g + 0.08, yc + s * (0.38 if B.rp.random() < 0.7 else 1.05), z0 + 1.5), (0.06, 0.74, 2.9), SH, tone=0.8)
        for st in range(1, storeys):
            zf = z0 + fh * st
            B.box((x + 0.02, yc, zf + 1.75), (0.1, 1.25, 2.9), DK)
            op = B.rp.random() < 0.3
            for s in (-1, 1):
                B.box((x + 0.08, yc + s * (0.95 if op else 0.32), zf + 1.75), (0.06, 0.6, 2.85), SH, tone=1 + 0.12 * B.rp.uniform(-1, 1))
                if not op:
                    for q in range(7):
                        B.box((x + 0.12, yc + s * 0.32, zf + 0.6 + q * 0.38), (0.03, 0.5, 0.05), SH, tone=0.7)
                B.box((x + 0.05, yc + s * 0.78 if not op else yc + s * 1.35, zf + 1.75), (0.12, 0.14, 3.1), T_)
            B.box((x + 0.10, yc, zf + 3.36), (0.3, 1.9, 0.18), T_)
            B.box((x + 0.45, yc, zf + 0.16), (0.9, 2.0, 0.14), T_, tone=0.9)                                  # the balcony
            B.box((x + 0.86, yc, zf + 1.12), (0.05, 2.0, 0.05), IR)
            for q in range(11):
                B.box((x + 0.86, yc - 0.95 + q * 0.19, zf + 0.67), (0.03, 0.03, 0.9), IR)
    for st in range(1, storeys + 1):
        B.box((x + 0.12, (y0 + y1) / 2, z0 + fh * st + (0.0 if st < storeys else 0.05)), (0.36, y1 - y0 + 0.3, 0.26), T_)
        B.box((x + 0.20, (y0 + y1) / 2, z0 + fh * st + (0.16 if st < storeys else 0.22)), (0.5, y1 - y0 + 0.4, 0.1), T_, tone=1.08)
    if parapet:
        B.box((x - 0.15, (y0 + y1) / 2, top + 0.70), (0.3, y1 - y0, 1.0), W_, tone=1.04)
        B.box((x - 0.12, (y0 + y1) / 2, top + 1.24), (0.45, y1 - y0 + 0.1, 0.12), T_)
        for i in range(n + 1):
            B.box((x - 0.12, y0 + i * b, top + 0.8), (0.42, 0.5, 1.15), T_)
            if i % 3 == 0:
                B.rod((x - 0.12, y0 + i * b, top + 1.4), (x - 0.12, y0 + i * b, top + 2.0), 0.18, T_, n=8, r2=0.05)
    for s, yy in ((-1, y0), (1, y1)):                                     # side windows
        for k in range(int(depth / 4.5)):
            for st in range(storeys):
                B.box((x - g - 2.5 - k * 4.5, yy + s * 0.02, z0 + st * fh + 1.9), (1.1, 0.1, 2.2), SH, tone=0.85)
    return B.done()


def house(B, c, w, d, h, hexc, rp):
    """a flat-roofed back-town block: parapet, a few dark openings on its east and north / south faces"""
    W_ = plaster(hexc)
    DK = S('v_dark', '#24272b', blot=0.05)
    x, y = c
    B.box((x, y, QZ + h / 2), (d, w, h), W_, tone=rp.uniform(0.88, 1.08))
    B.box((x, y, QZ + h + 0.25), (d + 0.2, w + 0.2, 0.5), W_, tone=1.1)
    for k in range(int(w / 3)):
        for st in range(int(h / 4)):
            B.box((x + d / 2 + 0.02, y - w / 2 + 1.5 + k * 3, QZ + 2.2 + st * 4), (0.1, 1.1, 2.0), DK)
    if rp.random() < 0.4:
        B.box((x - d * 0.2, y + w * 0.2, QZ + h + 1.5), (2.5, 2.5, 2.6), W_, tone=0.95)


def dome(name, c, r, h0, hexc='#b8a98a', rib='#8f8468'):
    """a church dome on a drum with a lantern"""
    B = Batch(name, 3, 0.05)
    W_, D_ = plaster('#d5c8a9'), S('vd' + hexc, hexc, blot=0.2, streak=0.2)
    x, y = c
    z = QZ + h0
    B.box((x, y, QZ + h0 / 2), (r * 2.6, r * 2.6, h0), W_)
    B.rod((x, y, z), (x, y, z + r * 0.8), r * 1.02, W_, n=16)
    for i in range(8):
        a = 2 * PI * (i + 0.5) / 8
        B.box((x + r * 1.02 * math.cos(a), y + r * 1.02 * math.sin(a), z + r * 0.4), (0.15, r * 0.22, r * 0.5), S('v_dark', '#24272b', blot=0.05), rot=a)
    n, m = 16, 6
    for j in range(m):
        for i in range(n):
            q = []
            for jj, ii in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)):
                t, a = jj / m * PI / 2 * 0.96, 2 * PI * ii / n
                q.append((x + r * math.cos(t) * math.cos(a), y + r * math.cos(t) * math.sin(a), z + r * 0.8 + r * 1.08 * math.sin(t)))
            B.faces(q, [(0, 1, 2, 3)], D_, tone=1.0 if i % 2 else 0.86)
    zt = z + r * 1.86
    B.rod((x, y, zt), (x, y, zt + r * 0.45), r * 0.2, W_, n=8)
    B.rod((x, y, zt + r * 0.45), (x, y, zt + r * 0.7), r * 0.22, D_, n=8, r2=0.05)
    B.rod((x, y, zt + r * 0.7), (x, y, zt + r * 1.05), 0.12, S('v_iron', '#2f3436', blot=0.1), n=5)
    B.box((x, y, zt + r * 0.92), (0.12, r * 0.22, 0.14), S('v_iron', '#2f3436', blot=0.1))
    B.done()


def belltower(name, c, w, h, hexc='#cfc0a0', cap=True):
    B = Batch(name, 4, 0.05)
    W_, T_, DK = plaster(hexc), S('vt#e9e0c8', '#e9e0c8', blot=0.12, streak=0.2), S('v_dark', '#24272b', blot=0.05)
    x, y = c
    z = QZ
    for k, (f, hh) in enumerate(((1.0, 0.52), (0.88, 0.26), (0.68, 0.22))):
        B.box((x, y, z + h * hh / 2), (w * f, w * f, h * hh), W_)
        B.box((x, y, z + h * hh), (w * f + 0.5, w * f + 0.5, 0.35), T_)
        if k:
            for s in (-1, 1):
                B.arch((x + s * (w * f / 2 + 0.03), y, z + h * hh * 0.18), w * f * 0.34, h * hh * 0.6, DK, along=(0, 1, 0))
                B.arch((x, y + s * (w * f / 2 + 0.03), z + h * hh * 0.18), w * f * 0.34, h * hh * 0.6, DK, along=(1, 0, 0))
        z += h * hh
    B.rod((x, y, z), (x, y, z + w * 0.55), w * 0.36, S('vd#b8a98a', '#b8a98a', blot=0.2, streak=0.2), n=8, r2=0.1)
    B.rod((x, y, z + w * 0.5), (x, y, z + w * 0.95), 0.1, S('v_iron', '#2f3436', blot=0.1), n=5)
    B.done()


def lighthouse(c, h=36.0):
    """the Benito Juarez light: a tall tapering white tower on a domed two-storey block"""
    B = Batch('light', 5, 0.05)
    W_, T_, DK = plaster('#e4dcc6'), S('vt#e9e0c8', '#e9e0c8', blot=0.12, streak=0.2), S('v_dark', '#24272b', blot=0.05)
    x, y = c
    B.box((x, y, QZ + 4.6), (16, 22, 9.2), W_)
    B.box((x, y, QZ + 9.3), (16.8, 22.8, 0.5), T_)
    for k in range(5):
        for st in range(2):
            B.arch((x + 8.04, y - 8 + k * 4, QZ + 0.8 + st * 4.4), 1.6, 3.0, DK, along=(0, 1, 0))
    for k in range(3):
        for s in (-1, 1):
            B.arch((x - 4.5 + k * 4.5, y + s * 11.04, QZ + 0.8), 1.6, 3.0, DK, along=(1, 0, 0))
            B.arch((x - 4.5 + k * 4.5, y + s * 11.04, QZ + 5.2), 1.6, 3.0, DK, along=(1, 0, 0))
    z = QZ + 9.5
    B.rod((x, y, z), (x, y, z + 2.5), 3.6, W_, n=8)
    B.rod((x, y, z + 2.5), (x, y, QZ + h), 2.7, W_, n=8, r2=2.0)
    for q in range(4):
        B.box((x + 2.4 - q * 0.12, y, z + 6 + q * 5), (0.3, 0.7, 1.4), DK)
    z = QZ + h
    B.rod((x, y, z - 0.5), (x, y, z), 2.1, T_, n=8, r2=3.0)
    B.rod((x, y, z), (x, y, z + 0.25), 3.0, T_, n=8)
    for i in range(8):
        a, b = 2 * PI * i / 8, 2 * PI * (i + 1) / 8
        B.rod((x + 2.9 * math.cos(a), y + 2.9 * math.sin(a), z + 1.2), (x + 2.9 * math.cos(b), y + 2.9 * math.sin(b), z + 1.2), 0.06, S('v_iron', '#2f3436', blot=0.1), n=4)
        B.rod((x + 2.9 * math.cos(a), y + 2.9 * math.sin(a), z + 0.2), (x + 2.9 * math.cos(a), y + 2.9 * math.sin(a), z + 1.2), 0.05, S('v_iron', '#2f3436', blot=0.1), n=4)
    B.rod((x, y, z + 0.2), (x, y, z + 2.8), 1.45, S('v_glass', '#8fa5a8', spec=0.5, rough=0.2, blot=0.05), n=8)
    for i in range(8):
        a = 2 * PI * i / 8
        B.rod((x + 1.48 * math.cos(a), y + 1.48 * math.sin(a), z + 0.2), (x + 1.48 * math.cos(a), y + 1.48 * math.sin(a), z + 2.8), 0.07, DK, n=4)
    B.rod((x, y, z + 2.8), (x, y, z + 4.5), 1.8, S('vd#7c8478', '#7c8478', blot=0.2), n=8, r2=0.15)
    B.done()


def quay(y0=-620, y1=460, pier_y=0.0, near=None):
    """the sea wall in stone courses, the paved Malecon, Pier 4 on iron piles, a customs shed, a crane"""
    B = Batch('quay', 8, 0.10)
    st, st2, pv = S('q_stone', '#8f8d80', blot=0.22, streak=0.25), S('q_cope', '#a7a391', blot=0.18), S('q_pave', '#a39a84', blot=0.18, facet=0.05)
    wd = S('pr_weed', '#3f5a3c', blot=0.3)
    ny0, ny1 = near or (-90, 90)
    B.box((-200, (y0 + y1) / 2, QZ - 0.5), (399, y1 - y0, 0.9), pv, tone=0.92)
    y = y0
    while y < y1:
        w = 2.1 if ny0 <= y <= ny1 else 12.0
        for k in range(4):
            o = 0 if k % 2 else w / 2
            B.box((-0.45, y + o + w / 2, -0.5 + k * 0.75), (0.9 + 0.02 * B.rp.random(), w - 0.05, 0.71), wd if k == 0 else st, tone=(1 + B.rp.uniform(-0.14, 0.1)) * (0.8 if k == 1 else 1))
        B.box((-0.45, y + w / 2, QZ - 0.06), (1.1, w - 0.04, 0.3), st2)
        y += w
    if near:                                                              # setts, gutters, a tram track on the near stretch
        for yy in range(int(ny0), int(ny1), 3):
            for xx in range(-22, -1, 3):
                B.box((xx + 0.5, yy + 1.5, QZ - 0.045), (2.94, 2.94, 0.1), pv, tone=1 + B.rp.uniform(-0.10, 0.10))
        for xx in (-9.3, -8.0):
            B.box((xx, (ny0 + ny1) / 2, QZ + 0.012), (0.09, ny1 - ny0, 0.03), S('rail_top', '#b9b3a4', rough=0.55, spec=0.12, blot=0.05))
            B.box((xx, (ny0 + ny1) / 2, QZ + 0.008), (0.3, ny1 - ny0, 0.012), S('q_gut', '#6f6b5e', blot=0.2))
        B.box((-13.2, (ny0 + ny1) / 2, QZ + 0.05), (0.35, ny1 - ny0, 0.2), st2)
        B.box((-17.6, (ny0 + ny1) / 2, QZ + 0.05), (8.6, ny1 - ny0, 0.16), S('q_side', '#b3a98f', blot=0.16))
    for yy in range(-120, 121, 15):
        bollard(B, (-1.1, yy + 4, QZ))
    # Pier 4
    tb, dk, ir = S('pr_timber', '#75624e', blot=0.2, streak=0.25), S('pr_plank', '#a3937a', blot=0.18, facet=0.05), S('v_iron2', '#4b4f4d', blot=0.2, streak=0.2)
    py = pier_y
    B.box((60, py, QZ - 0.15), (120, 14, 0.3), dk, tone=0.9)
    for k in range(60):
        B.box((1 + k * 2, py, QZ + 0.02), (1.9, 13.9, 0.05), dk)
    for s in (-1, 1):
        B.box((60, py + s * 7, QZ - 0.2), (120, 0.3, 0.6), tb)
        for k in range(25):
            B.rod((2 + k * 4.9, py + s * 6.6, -3), (2 + k * 4.9, py + s * 6.6, QZ - 0.3), 0.2, ir, n=7)
            if k < 24:
                B.beam((2 + k * 4.9, py + s * 6.6, 0.5), (6.9 + k * 4.9, py + s * 6.6, QZ - 0.5), 0.1, 0.16, ir)
    rf, wl = S('q_tin', '#8b908c', blot=0.25, streak=0.2), S('q_shed', '#8c7a5f', blot=0.2, streak=0.25)
    B.box((40, py + 1, QZ + 2.4), (50, 8, 4.8), wl)
    B.faces([(14, py - 4, QZ + 4.8), (66, py - 4, QZ + 4.8), (66, py + 1, QZ + 7), (14, py + 1, QZ + 7), (66, py + 6, QZ + 4.8), (14, py + 6, QZ + 4.8)], [(0, 1, 2, 3), (3, 2, 4, 5)], rf)
    B.faces([(66.02, py - 3, QZ + 4.8), (66.02, py + 5, QZ + 4.8), (66.02, py + 1, QZ + 6.8)], [(0, 1, 2)], wl)
    for k in range(6):
        B.box((18 + k * 9, py - 3.04, QZ + 1.8), (3.4, 0.1, 3.6), S('v_dark', '#24272b', blot=0.05))
    B.done()


def city(near=True):
    rp = random.Random(1914)
    FR = -20.0                                                             # the fronts' line
    fronts = [(-330, -280, '#cbbf9f', 2, '#5d6f73'), (-272, -226, '#c8a68c', 2, '#54706a'), (-218, -178, '#d8cba8', 1, '#54706a'),
              (-92, -50, '#d9cfb4', 2, '#4f6a70'), (-44, 2, '#e2d8bd', 2, '#54706a'), (8, 46, '#cda88d', 2, '#6b6a52'), (52, 96, '#dccfa9', 2, '#54706a'),
              (102, 148, '#c9c3ae', 1, '#4f6a70'), (154, 206, '#d6b691', 2, '#54706a'), (212, 268, '#d9cfb4', 2, '#5d6f73')]
    for i, (a, b, c, s, sh) in enumerate(fronts):
        arcade(f'fr{i}', FR, a, b, c, s, seed=i + 2, shut=sh)
    arcade('academy', FR - 4, -452, -372, '#d8cba8', 2, 22, seed=40, fh=5.0)
    lighthouse((-32, -136))
    B = Batch('back', 6, 0.08)
    cols = ('#cfc3a5', '#bfa98c', '#c2ab96', '#b9b6a2', '#d6cbb0', '#c79f86')
    for r in range(5):
        y = -460
        while y < 330:
            w = rp.uniform(9, 20)
            if not (-160 < y < -110 and r == 0):
                house(B, (-58 - r * 30 + rp.uniform(-5, 5), y + w / 2), w - 1.5, rp.uniform(12, 20), rp.choice((5, 8.5, 8.5, 12.5)) + r * 0.6, rp.choice(cols), rp)
            y += w
    B.done()
    dome('parish', (-120, -62), 9.5, 16)
    belltower('parisht', (-104, -44), 8.5, 36)
    belltower('franc', (-84, 66), 6.5, 27, '#d9ceb4')
    dome('dome2', (-150, 130), 6.5, 13, '#8f9b88')
    belltower('tower3', (-130, -230), 7.0, 30, '#c8b797')
    for i, (y, k, s) in enumerate([(-300, 0, 0.9), (-262, 1, 0.8), (-205, 2, 1.0), (-170, 3, 0.9), (-108, 0, 0.95), (-84, 2, 1.0), (-58, 1, 0.8), (-30, 3, 0.9), (-8, 0, 0.85), (20, 2, 0.95), (48, 1, 0.75), (112, 0, 0.9), (150, 3, 0.95), (190, 2, 1.0), (230, 1, 0.8)]):
        palm(f'mp{i}', (-4.6, y, QZ - 0.1), k, s, i * 1.7, sway=2.6)
    for i, (x, y, r) in enumerate([(-190, -20, 7), (-210, 90, 8), (-70, -120, 6), (-200, -160, 8), (-60, 150, 6)]):
        tree(f'ct{i}', (x, y, QZ), r, i % 3, '#4a5f40')
    ridge('low', [(-2600, -2600, 40), (-2600, -1500, 130), (-2600, -700, 60), (-2600, 0, 110), (-2600, 800, 70), (-2600, 1700, 150), (-2600, 2600, 60)], 700, ('#6b7f78', '#586f69'), 4, k=2200, away=(-1, 0))


def staff(name, p, h, flag=True):
    cyl(name, p, 0.09, h, S('staffw', '#e8e2d2'), n=7)
    if flag:
        cloth(name + '_f', (p[0] + 0.1, p[1], p[2] + h - 0.2), 4.6, 2.8, ('#2f6b4a', '#e9e3d0', '#a63d35'), fly=(0.15, -1), axis='v', emblem=('#6b5a3c', 0.07, 0.15), emit=0.10)


def pillar(name, base, h=95, wind=(-18, -62), r0=3.0, r1=17, n=16, period=560, seed=1, alpha=0.6, cols=SMK, glow=False):
    """a tall soft column of smoke over the roofs, sheared south"""
    puffs(name, lambda f: Vector(base), n=n, period=period, rise=h, wind=wind, r0=r0, r1=r1, cols=cols, alpha=alpha, seed=seed, spin=14, bend=1.7, rexp=1.35, fade0=0.6)
    if glow:
        m = cloud_mat(name + 'gl', 'smk1', ('#8a4a2a', '#c9713a', '#eaa25a'), 0.55)
        for k in range(3):
            c = Vector(base) + V(3, (k - 1) * 3.5, 1.0 + k % 2)
            me = bpy.data.meshes.new(f'{name}g{k}')
            s = 3.6
            me.from_pydata([(0, -s, -s * 0.6), (0, s, -s * 0.6), (0, s, s * 0.7), (0, -s, s * 0.7)], [], [(0, 1, 2, 3)])
            ul = me.uv_layers.new()
            for j, l in enumerate(me.loops):
                ul.data[j].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
            me.materials.append(m)
            o = link(bpy.data.objects.new(f'puff_{name}g{k}', me))
            o.location = c
            if LIFE:
                bake(o, 'scale', 2, FR2, [1 + 0.16 * math.sin(f * 0.5 + k) + 0.1 * math.sin(f * 1.1) for f in FR2], 'LINEAR')


# ================================================================== tows
def rifles(boat, pts, seed=1):
    """upright rifles between the knees, like a fence"""
    B = Batch(boat.name + '_rifles', seed, 0.1)
    wd, ir = S('rf_wood', '#6b4329', blot=0.1), S('rf_iron', '#3a3f45', blot=0.05, spec=0.3)
    for x, y, z in pts:
        jx, jy = B.rp.uniform(-0.05, 0.05), B.rp.uniform(-0.05, 0.05)
        a = V(x, y, z)
        b = a + V(jx, jy, 1.10)
        B.rod(a, a.lerp(b, 0.28), 0.045, wd, n=5, r2=0.025)
        B.rod(a.lerp(b, 0.28), a.lerp(b, 0.82), 0.024, wd, n=5)
        B.rod(a.lerp(b, 0.82), b + V(0, 0, 0.06), 0.012, ir, n=5)
    B.done(boat.root)


def crew(boat, tag, kind, seed, sunk=None, rows=6, cox=True):
    """two men to a thwart (plus the bow), a coxswain at the tiller. Marines sit; bluejackets (no seated drawing) and any
    man seen from ahead stand sunk behind the gunwale"""
    rp = random.Random(seed)
    pts = []
    for r in range(rows):
        for s in (-1, 1):
            y = WB_T[r] + rp.uniform(-0.1, 0.1)
            x = s * (0.36 if 0 < r < 5 else 0.28)
            nm = mname(seed * 50 + r * 2 + s) if kind == 'M' else BLU
            if sunk or kind != 'M':
                rider(f'{tag}{r}{s}', boat, nm, (x, y, 0.56 + rp.uniform(-0.03, 0.04) - 0.98), rp.choice((0, 0, -20, 15)), seed * 50 + r * 2 + s, seated=False, sway=1.5)
                pts.append((x + 0.14, y + 0.26, 0.45))
            else:
                rider(f'{tag}{r}{s}', boat, nm, (x, y, WB['seat'] + 0.02), 0, seed * 50 + r * 2 + s, sway=1.5)
    if pts:
        rifles(boat, pts, seed)
    if cox:
        rider(f'{tag}cox', boat, BLU, (0, -3.75, 0.56), 0, seed + 9, seated=False, sway=1.0, cell=None if sunk else 'pa1')
        B = Batch(boat.name + '_til', 1, 0.0)
        B.beam((0.05, -4.25, 1.02), (0.18, -3.5, 1.10), 0.05, 0.05, S('wb_oar', '#c9a673', blot=0.1))
        B.beam((0, -4.36, -0.2), (0, -4.36, 1.05), 0.05, 0.4, S('wb_trim#7a5236', '#7a5236', blot=0.12))
        B.rod((0.5, -4.0, 0.9), (0.5, -4.15, 2.5), 0.018, S('staffw', '#e8e2d2'), n=5)
        B.done(boat.root)


def tow(tag, p0, az, speed, kinds, gap0=13.5, gap=12.2, seed=1, sunk=None, smoke_k=1.3, launch_crew=True):
    """a steam launch and its whaleboats in line astern along a straight lane: p0 = the launch at frame 0"""
    d, r = frame_axes(az)
    yaw = -math.radians(az)
    out = []

    def lane(back, wob, ph):
        return lambda f: tuple((Vector((p0[0], p0[1], 0)) + d * (speed * f / FPS - back) + r * (wob * math.sin(f / FPS * 0.55 + ph)))[:2]) + (yaw + 0.02 * math.cos(f / FPS * 0.55 + ph),)
    la = Boat(tag + '_l', lane(0, 0.12, seed), seed, amp=0.07, roll=1.6)
    vk = launch_boat(tag + '_l', la, smoke_k=smoke_k)
    la.bake()
    wake(tag + '_lw', la.path, 12.2, 2.8, 16, a=0.8)
    if launch_crew:
        rider(tag + '_lc', la, BLU, launch_pt(vk['coxswain'])[:2] + (0.62,) if False else (0.0, -3.4, 0.75), 0, seed + 3, seated=False, cell='pa1' if not sunk else None, sway=0.8)
        rider(tag + '_lb', la, BLU, (0.25, 4.4, 0.85), 0, seed + 4, seated=False, sway=0.8)
    prev, pe = la, (0, -6.0, 0.95)
    for i, k in enumerate(kinds):
        b = Boat(f'{tag}_b{i}', lane(gap0 + i * gap, 0.22, seed + 1.3 * i), seed + 10 + i, amp=0.07, roll=2.0, pitch=0.9)
        whaleboat(f'{tag}_b{i}', b, seed=seed + i, oars='shipped', hull='#ebe6d6' if (i + seed) % 3 else '#c9cbc2')
        crew(b, f'{tag}_b{i}_', k, seed * 10 + i, sunk)
        b.bake()
        wake(f'{tag}_bw{i}', b.path, 8.6, 2.1, 7, a=0.65)
        live_rope(f'{tag}_t{i}', lambda f, p=prev, e=pe: p.pt(f, e), lambda f, b=b: b.pt(f, (0, 4.25, 0.80)), lambda f, i=i: 0.38 + 0.10 * math.sin(f / FPS * 1.6 + i), 0.028)
        prev, pe = b, (0, -4.3, 0.75)
        out.append(b)
    return la, out, vk


# ================================================================== shots
def overcast(az):
    cloud('str0', az - 26, 9.5, 66, alpha=0.95, hz=0.0, squash=0.8)
    cloud('str2', az + 30, 11.5, 66, alpha=0.95, hz=0.0, squash=0.8, flip=True)
    cloud('str1', az + 4, 16.0, 74, alpha=0.95, hz=0.0, squash=0.9)
    cloud('str2', az - 14, 6.2, 40, alpha=0.75, hz=0.0, squash=0.35)
    cloud('str0', az + 22, 5.4, 44, alpha=0.7, hz=0.0, squash=0.28, flip=True)


def shot_s08_01():
    """the hard cut: boats under the guns. Already moving on frame 1"""
    az = 258
    d, r = frame_axes(az)
    P0 = V(215, -20, 2.9)

    def camf(f):
        u = 1 - (1 - f / (N - 1)) ** 1.5
        p = P0 + d * 2.5 * u + V(0, 0, 0.4 * u) + drift(f, 0.04)
        return p, p + d * 100 + V(0, 0, 8.6 - 0.6 * u), 35, 22.0, 5.6, 0.006 * math.sin(f / FPS * 1.1)
    bake_camera(camf)
    overcast(az)
    sea()
    quay(pier_y=-34)
    city()
    W = lambda u, q: V(P0.x, P0.y, 0) + r * u + d * q
    # the near tow crosses right to left, then a second one further in
    a = math.degrees(math.atan2((d * 0.42 - r * 0.91).x, (d * 0.42 - r * 0.91).y))
    p = W(2.5, 21.0)
    tow('a', (p.x, p.y), a, 2.3, 'MSM', seed=1)
    p = W(16, 47)
    tow('b', (p.x, p.y), a + 3, 2.1, 'SM', seed=5)
    # the Florida's bow looms at the left edge (moved in close for this lens: logged)
    c = W(-60, 152)
    to = math.degrees(math.atan2((W(-16, 40) - c).x, (W(-16, 40) - c).y))
    fl = florida('florida', (c.x, c.y, 0), math.radians(90 - to - 6), train=32)
    ship_haze(fl, 1300)
    ship_smoke('flsm', fl, n=9, period=240, rise=24, wind=(-6, -30), r0=1.6, r1=8, alpha=0.5)
    c = W(120, 330)                                                          # the Prairie, inside the harbour
    pr = VK['ancon']('prairie', (c.x, c.y, 0), math.radians(-70), dressed=False, smoke=0, over={'hull': '#7f868a', 'upper': '#8d9496', 'funnel': '#8d9496'})
    ship_haze(pr, 900)
    ship_smoke('prsm', pr, n=6, period=260, rise=20, wind=(-6, -32), r0=1.4, r1=7, alpha=0.4)
    # the customs house still flies its flag; men form up on the pier; smoke over three quarters of the town
    staff('cust', (-21.5, -21, QZ + 8.8 + 1.0), 9.5)
    for i in range(14):
        stander(f'pm{i}', mname(300 + i) if i % 3 else BLU, (70 + (i % 7) * 2.4, -38.5 + (i // 7) * 1.3, QZ + 0.05), 270, 300 + i, sil=False)
    pillar('sm1', (-170, -70, QZ + 10), 92, (-16, -66), 3.5, 19, seed=1, glow=True)
    pillar('sm2', (-300, -190, QZ + 10), 110, (-16, -80), 4, 22, seed=2, alpha=0.5)
    pillar('sm3', (-150, 88, QZ + 10), 62, (-12, -50), 2.5, 13, seed=3, alpha=0.55)
    birds((20, 30, 0), 11, 12, QZ + 10, 5, 'pigeon', 1.6, 1.3, rise=13, heading=(0.6, -1, 0), f0=30)
    birds(tuple(W(6, 55)), 7, 15, 9, 8, 'gull', 1.2, 1.4)
    haze_box('air', (-300, -420, -1), (200, 320, 40), 0.0010, col=(0.92, 0.96, 1.0))


def shot_s08_02():
    """in the tow: from the launch's stern, the first whaleboat and the ships beyond"""
    heading = 268.0
    d, r = frame_axes(heading)                                               # r = the launch's starboard
    p0 = V(330, 30, 0)

    hd = lambda f: heading - 4.0 * smooth(f / (N - 1))
    CAMP.update({f: p0 + d * 2.3 * f / FPS + V(0, 0, 2.6) for f in range(N)})      # (roughly, for the smoke cards; the real camera rides the launch)
    la, bs, vk = tow('a', (p0.x, p0.y), heading, 2.3, 'MSM', gap0=14.2, gap=12.6, seed=2, sunk=True, smoke_k=0.8, launch_crew=False)

    def camf(f):
        u = ease_io(f / (N - 1))
        m = la.mat(f)
        p = m @ V(2.35, -3.6 - 0.3 * u, 2.55)
        e = m.to_3x3()
        a = math.radians(lerp(5.0, 4.6, u))                                  # off the stern line, easing toward the shore side
        v = e @ V(-math.sin(a), -math.cos(a), -0.085 + 0.015 * u)
        v = v.lerp(V(-d.x, -d.y, -0.085 + 0.015 * u), 0.55).normalized()
        return p, p + v * 10, 46, 9.5, 4.0, math.radians(0.5) * math.sin(f / FPS * 1.45)
    bake_camera(camf)
    overcast(heading - 180)
    sea()
    W = lambda u, q: V(p0.x, p0.y, 0) - d * q + r * u                         # u to the launch's starboard, q astern
    for nm, u, q, yw in (('florida', 62, 330, 0.30), ('utah', -120, 520, 0.16)):
        c = W(u, q)
        s = florida(nm, (c.x, c.y, 0), math.radians(90 - heading) + PI / 2 + yw, train=20)
        ship_haze(s, 950)
        ship_smoke(nm + 's', s, n=9, period=240, rise=26, wind=(-8, -34), r0=1.6, r1=9, alpha=0.5)
    c = W(230, 420)
    pr = VK['ancon']('prairie', (c.x, c.y, 0), math.radians(60), dressed=False, smoke=0, over={'hull': '#7f868a', 'upper': '#8d9496', 'funnel': '#8d9496'})
    ship_haze(pr, 900)
    p = W(38, 120)
    tow('b', (p.x, p.y), heading + 2, 2.2, 'SM', seed=5)
    p = W(-46, 190)
    tow('c', (p.x, p.y), heading + 1, 2.2, 'MS', seed=7)
    # the launch's stern: the towing bitt and its line are the kit's; a coxswain's shoulder at the edge, the boat flag
    ridge('ulua', [tuple(W(-700, 1100) + V(0, 0, 8)), tuple(W(-420, 1100) + V(0, 0, 14)), tuple(W(-200, 1100) + V(0, 0, 10)), tuple(W(100, 1150) + V(0, 0, 6))], 60, ('#8f948a', '#6f786f'), 3, k=1300, away=(1, 0))
    birds(tuple(W(10, 40)), 7, 13, 8, 8, 'gull', 1.1, 1.4)
    haze_box('air', (200, -420, -1), (1100, 420, 40), 0.0010, col=(0.92, 0.96, 1.0))


def tram(c, yaw=0.0):
    """a mule tram left on its track (no mule): open sides, benches, a canvas roof, blank boards"""
    e = link(bpy.data.objects.new('tram', None))
    e.location, e.rotation_euler = c, (0, 0, yaw)
    B = Batch('tram_b', 4, 0.07)
    yl, tr, rf, ir = S('tm_body', '#b5843f', blot=0.15, streak=0.2), S('tm_trim', '#5b3a2a', blot=0.12), S('tm_roof', '#cfc4a6', blot=0.15), S('v_iron', '#2f3436', blot=0.1)
    B.box((0, 0, 0.62), (2.0, 5.2, 0.16), tr)
    for s in (-1, 1):
        for y in (-1.2, 1.2):
            B.rod((s * 0.6, y, 0.36), (s * 0.72, y, 0.36), 0.36, ir, n=14)
        for k in range(6):
            B.box((s * 0.95, -2.45 + k * 0.98, 1.65), (0.07, 0.07, 2.0), tr)
        B.box((s * 0.95, 0, 0.95), (0.05, 5.1, 0.5), yl)
        B.box((s * 0.98, 0, 2.5), (0.05, 5.6, 0.32), yl, tone=1.1)
        B.box((0, s * 2.85, 0.55), (1.7, 0.7, 0.08), tr)
        B.box((0, s * 3.18, 1.0), (1.8, 0.06, 0.85), yl)
        B.rod((0.5, s * 3.1, 1.4), (0.5, s * 3.1, 1.75), 0.04, ir, n=6)
    for k in range(5):
        B.box((0, -1.95 + k * 0.98, 1.08), (1.8, 0.4, 0.06), tr, tone=1.3)
        B.box((0, -1.78 + k * 0.98, 1.4), (1.8, 0.05, 0.42), tr, tone=1.3)
    B.faces([(-1.15, -3.5, 2.66), (-1.15, 3.5, 2.66), (-0.5, 3.5, 2.92), (-0.5, -3.5, 2.92), (0.5, 3.5, 2.92), (0.5, -3.5, 2.92), (1.15, 3.5, 2.66), (1.15, -3.5, 2.66)], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)], rf)
    B.done(e)
    return e


def sandbags(B, c, yaw, n, rows, rp):
    cargo_m = S('sb', '#a89c7c', blot=0.2, facet=0.1)
    R_ = Matrix.Rotation(yaw, 4, 'Z')
    c = Vector(c)
    for lv in range(rows):
        for i in range(n - lv % 2):
            p = c + R_ @ V((i - (n - lv % 2 - 1) / 2) * 0.62, rp.uniform(-0.04, 0.04), 0.11 + lv * 0.19)
            pts, fs = [], []
            for u, w_, h_ in ((-0.5, 0.10, 0.05), (-0.34, 0.20, 0.10), (0.34, 0.20, 0.10), (0.5, 0.10, 0.05)):
                for a in range(6):
                    t = 2 * PI * a / 6 + 0.5
                    pts.append(p + R_ @ V(u * 0.62, w_ * math.cos(t), h_ * math.sin(t)))
            for q in range(3):
                fs += [(q * 6 + a, q * 6 + (a + 1) % 6, q * 6 + 6 + (a + 1) % 6, q * 6 + 6 + a) for a in range(6)]
            B.faces(pts, fs + [tuple(range(6)), tuple(range(18, 24))], cargo_m)


def papers(n=44, box_=((-13, 30), (-1.5, 62)), seed=3, speed=3.2):
    """loose sheets skating and lifting along the quay with the norther"""
    if not LIFE:
        return
    rp = random.Random(seed)
    m = S('paper', '#ded6c0', blot=0.08, facet=0.0)
    (x0, y0), (x1, y1) = box_
    for i in range(n):
        s = rp.uniform(0.11, 0.17)
        me_ = mesh_ob(f'paper{i}', [(-s, -s * 1.35, 0), (0, -s * 1.35, 0.03), (s, -s * 1.35, 0), (s, s * 1.35, 0), (0, s * 1.35, 0.035), (-s, s * 1.35, 0)], [(0, 1, 4, 5), (1, 2, 3, 4)], m)
        x, y, ph = rp.uniform(x0, x1), rp.uniform(y0, y1), rp.uniform(0, 6.28)
        v = speed * rp.uniform(0.4, 1.3)
        hop = rp.uniform(0.0, 0.9) if rp.random() < 0.6 else 0.02
        L, R_ = [], []
        yy = y
        for f in range(N):
            t = f / FPS
            g = max(0.0, math.sin(t * 1.3 + ph)) ** 1.5                        # gusts
            yy -= v * (0.15 + g) / FPS
            L.append((x + 0.4 * math.sin(t * 0.9 + ph), yy, QZ + 0.04 + hop * g * (0.6 + 0.4 * math.sin(t * 5 + ph))))
            k = min(1.0, hop * 3) * g
            R_.append((k * 1.6 * math.sin(t * 4 + ph), k * 2.0 * math.sin(t * 3.1 + 2 * ph), ph + t * 0.6 * g))
        bake_vec(me_, 'location', range(N), L, interp='LINEAR')
        bake_vec(me_, 'rotation_euler', range(N), R_, interp='LINEAR')


def shot_s08_03():
    """the waterfront, after: emptiness with marks on it"""
    P0 = V(-6.4, 72, QZ + 1.5)

    def camf(f):
        u = 0.7 * smooth(f / (N - 1)) + 0.3 * f / (N - 1)
        p = P0 + V(0, -1.5 * u, 0.12 * u) + drift(f, 0.012)
        a = math.radians(lerp(180.5, 178.2, u))
        return p, p + V(math.sin(a) * 50, math.cos(a) * 50, 5.4), 28, 14.0, 5.6
    bake_camera(camf)
    cloud('str0', 160, 9.0, 70, alpha=0.95, hz=0.0, squash=0.8)
    cloud('str2', 214, 10.0, 66, alpha=0.95, hz=0.0, squash=0.8, flip=True)
    cloud('str1', 184, 15.0, 80, alpha=0.95, hz=0.0, squash=0.9)
    cloud('str2', 196, 6.0, 42, alpha=0.75, hz=0.0, squash=0.3)
    cloud('str0', 170, 4.6, 40, alpha=0.6, hz=0.0, squash=0.22, flip=True)
    sea()
    quay(near=(-70, 78), pier_y=-12)
    city()
    tram((-8.65, 34, QZ + 0.02), 0.0)
    for i, (y, k, s) in enumerate([(61, 1, 0.62), (44, 2, 0.85), (29, 0, 0.72), (12, 3, 0.7)]):
        palm(f'np{i}', (-3.6, y, QZ - 0.1), k, s, 1.1 + i * 2.1, sway=3.2)
    B = Batch('marks', 5, 0.08)
    rp = random.Random(5)
    lp, gl = S('v_iron', '#2f3436', blot=0.1), S('v_glass', '#8fa5a8', spec=0.5, rough=0.2, blot=0.05)
    for y in (52, 37, 20, 4, -14, -32):                                       # lamp posts
        p = V(-2.6, y, QZ)
        B.rod(p, p + V(0, 0, 0.5), 0.16, lp, n=8, r2=0.09)
        B.rod(p + V(0, 0, 0.5), p + V(0, 0, 3.5), 0.06, lp, n=7, r2=0.045)
        B.rod(p + V(0, 0, 3.5), p + V(0, 0, 3.95), 0.13, gl, n=6, r2=0.2)
        B.rod(p + V(0, 0, 3.95), p + V(0, 0, 4.2), 0.24, lp, n=6, r2=0.03)
    sandbags(B, (-18.6, 45.5, QZ + 0.13), 1.57, 6, 5, rp)
    sandbags(B, (-17.2, 48.6, QZ + 0.13), 0.0, 5, 5, rp)
    sandbags(B, (-18.4, 20, QZ + 0.13), 1.57, 6, 4, rp)
    cr = S('tarp', '#7b7a5c', blot=0.2, facet=0.12)                           # stores under a tarpaulin
    for k, (x, y, w, d_, h) in enumerate(((-3.4, 24.0, 2.6, 4.2, 1.5), (-3.2, 17.6, 2.2, 3.2, 1.1))):
        n = 7
        P = []
        for j in range(5):
            for i in range(n):
                u, v = i / (n - 1) - 0.5, j / 4 - 0.5
                e = max(abs(u), abs(v)) * 2
                z = h * (1 - max(0, e - 0.62) / 0.38 * 0.97) * (1 + 0.10 * math.sin(i * 2.1 + j * 1.7))
                P.append((x + v * w * 1.15, y + u * d_ * 1.12, QZ + max(0.02, z)))
        B.faces(P, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(4) for i in range(n - 1)], cr)
        for s in (-0.28, 0.28):
            B.rod((x - w * 0.6, y + s * d_, QZ + 0.04), (x - w * 0.36, y + s * d_, QZ + h * 1.04), 0.02, rope_m(), n=4)
            B.rod((x - w * 0.36, y + s * d_, QZ + h * 1.04), (x + w * 0.36, y + s * d_, QZ + h * 1.04), 0.02, rope_m(), n=4)
    cargo(B, (-3.0, 30.4, QZ), 'crates', rp, 1.5, 2)
    cargo(B, (-12.4, 57.8, QZ), 'barrels', rp, 0.3, 3)
    # a fallen shutter, broken glass as glints, toppled cafe chairs and a table at lower right
    sh = S('vs#54706a', '#54706a', blot=0.15, streak=0.2)
    B.box((-14.6, 59.5, QZ + 0.16), (0.62, 2.3, 0.06), sh, rot=Matrix.Rotation(0.5, 4, 'Z') @ Matrix.Rotation(0.12, 4, 'Y'))
    gm = S('glint', '#e8d7a8', spec=0.8, rough=0.15, blot=0.0)
    for _ in range(40):
        a = V(rp.uniform(-15.6, -13.4), rp.uniform(52, 63), QZ + 0.14 if rp.random() < 0.6 else QZ + 0.02)
        B.faces([a, a + V(rp.uniform(0.02, 0.1), 0.02, 0.01), a + V(0.02, rp.uniform(0.03, 0.12), 0.02)], [(0, 1, 2)], gm)

    def chair(c, rot):
        M4 = Matrix.Translation(c) @ rot
        T = lambda *q: M4 @ V(*q)
        wd = S('chair', '#5a3c2a', blot=0.1)
        for x, y in ((-0.19, -0.19), (0.19, -0.19), (0.19, 0.19), (-0.19, 0.19)):
            B.rod(T(x * 1.1, y * 1.1, 0), T(x, y, 0.45 if y < 0 else 0.95), 0.018, wd, n=5)
        B.rod(T(0, 0, 0.44), T(0, 0, 0.47), 0.23, S('cane', '#b9935c', blot=0.1), n=12)
        for z in (0.72, 0.9):
            B.rod(T(-0.19, 0.19, z), T(0.19, 0.19, z), 0.02, wd, n=5)
    chair(V(-9.35, 66.3, QZ + 0.23), Matrix.Rotation(0.6, 4, 'Z') @ Matrix.Rotation(1.50, 4, 'X'))
    chair(V(-10.6, 65.4, QZ + 0.13), Matrix.Rotation(2.6, 4, 'Z'))
    B.rod((-10.0, 64.6, QZ), (-10.0, 64.6, QZ + 0.72), 0.03, lp, n=6)
    B.rod((-10.0, 64.6, QZ + 0.72), (-10.0, 64.6, QZ + 0.75), 0.38, S('v_marble', '#cfc8b6', blot=0.12), n=16)
    B.done()
    # a torn awning on the near arcade, moving
    cloth('awn', (-19.7, 70, QZ + 4.2), 6.0, 1.3, ('#b9ac8c', '#8f4b3c', '#b9ac8c', '#8f4b3c', '#b9ac8c'), fly=(0.06, -1), axis='v', amp=0.03, speed=3.4, emit=0.04)
    # empty whaleboats in a row under the quay wall, nodding
    for i in range(4):
        y = 50 - i * 10.8
        b = Boat(f'mt{i}', lambda f, y=y: (1.75, y, 0.02), 20 + i, amp=0.10, roll=2.4, pitch=1.2)
        whaleboat(f'mt{i}', b, seed=i, hull='#ebe6d6' if i % 2 else '#c9cbc2')
        b.bake()
        live_rope(f'mtr{i}', lambda f, b=b: b.pt(f, (0, 4.2, 0.95)), lambda f, y=y: (-1.1, y + 6, QZ + 0.3), 0.25, 0.02)
    lap('quayfoam', [(0.2, y, 0) for y in range(70, -120, -6)], w=0.25, a=0.6)
    # the people: two Marines at the pier head, one walking his post, one on the roof by the bare staff; two townspeople
    stander('s1', MAR, (2.2, 3.5, QZ), 100, 3)
    stander('s2', MAR1, (3.6, 1.0, QZ), 130, 4)
    path_walk('post', MAR2, [(-10.9, 55.0, QZ), (-1.6, 54.0, QZ)], 9, speed=1.05, f0=-6)
    staff('bare', (-21.5, -21, QZ + 8.8 + 1.0), 9.5, flag=False)
    stander('roof', BLU, (-20.7, -15.0, QZ + 8.8 + 0.2), 90, 6, h=1.78)
    stander('tw', 'ep4_ver_woman', (-15.0, 42.5, QZ + 0.13), 180, 7, cell='pa1', h=1.60)
    stander('tc', 'ep4_ver_child', (-14.3, 42.2, QZ + 0.13), 180, 8, cell='pa1', h=1.15)
    papers()
    # the harbour: the ships catch the brass on their upperworks; one thin column of smoke left
    for nm, c, yw in (('florida', (560, -330, 0), 2.0), ('utah', (700, -60, 0), 1.9)):
        s = florida(nm, c, yw)
        ship_haze(s, 1300)
        ship_smoke(nm + 's', s, n=7, period=260, rise=26, wind=(-8, -36), r0=1.6, r1=9, alpha=0.4, cols=('#4d4a4c', '#7a6f66', '#b79a76'))
    pr = VK['ancon']('prairie', (300, -330, 0), 2.6, dressed=False, smoke=0, over={'hull': '#7f868a', 'upper': '#8d9496', 'funnel': '#8d9496'})
    ship_haze(pr, 1200)
    tg = Boat('tug', lambda f: (120 - 1.6 * f / FPS, -70 - 0.6 * f / FPS, 2.0), 5, amp=0.05)
    launch_boat('tug', tg, smoke_k=2.2)
    tg.bake()
    wake('tugw', tg.path, 12, 2.8, 18, a=0.7)
    pillar('sm1', (-170, -150, QZ + 10), 90, (-14, -60), 2.6, 15, n=13, seed=1, alpha=0.5, cols=('#4b4646', '#83705f', '#c99f6a'))
    birds((40, 0, 0), 6, 22, 14, 8, 'gull', 1.2, 1.2)
    haze_box('air', (-40, -420, -1), (500, 60, 40), 0.0007, col=(1.0, 0.9, 0.74))


globals()['shot_' + CAMN]()
finish(amb_hue={'day': 0.56 if CAMN != 's08_03' else 0.60, 'night': 0.6})
