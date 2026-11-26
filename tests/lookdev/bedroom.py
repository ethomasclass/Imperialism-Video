# The Queen's room, upstairs corner of ʻIolani Palace, 1895, morning (LOOK_BIBLE.md section 4), with the Queen at the window.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python bedroom.py -- <out_dir> [scale%]
import bpy, math, os, sys, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 'look.py'), encoding='utf-8').read(), 'look.py', 'exec'))
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
SCALE = int(argv[1]) if len(argv) > 1 else 67
os.makedirs(OUT, exist_ok=True)
clear()
rr = random.Random(4)

GRAIN, GRAIN_SCALE, WEAR, WEAR_DIST = 0.04, 40.0, 0.4, 0.35
WALL, TRIM, FLOOR, PLANK = mat('#e6dcc2', facet=0.06), mat(PAL['walnut'], facet=0.06), mat('#6e4b2f', facet=0.07), mat('#4e3522', facet=0.04)
KOA, IRON, LINEN, CURT = mat(PAL['koa'], facet=0.08), mat('#2a2a2e', rough=0.5, spec=0.5, facet=0.03), mat('#eeeadc', facet=0.05), mat('#243128', facet=0.08)
RUG, RUG2, GLASS, PAPER = mat('#7d7664', facet=0.06), mat('#5b5a4a', facet=0.06), glass('#c8d6d6', 0.15), mat('#efe7d4', facet=0.03)
BRASS, CERAMIC, SKY, SEA, HILL = mat('#b08a3a', rough=0.35, spec=0.8, facet=0.0), mat('#d9d2c2', facet=0.04), emit('#c9dde2', 0.9), emit('#7fa9a6', 0.7), emit('#9fae8e', 0.65)
STONE3, LEAF, TRUNK = mat('#e4d9bf', facet=0.04), mat(PAL['moss'], facet=0.12), mat(PAL['walnut'], facet=0.08)

# ---------------------------------------------------------------- the room: x across, y into the room from the window wall, z up
W0, W1, D0, D1, H = -3.1, 3.1, 0.0, 6.6, 4.3
WX, WW, WZ0, WZ1 = -1.3, 1.5, 0.75, 3.55                    # the key window on the -y wall
XW_Y, XW_Z0 = 3.4, 0.75                                     # a second window on the -x wall (the corner room)
box('floor', W0, D0, -0.06, W1, D1, 0.0, FLOOR, bevel=0.0)
for k in range(22):
    box(f'plank{k}', W0, D0 + 0.3 * k, 0.0, W1, D0 + 0.3 * k + 0.012, 0.004, PLANK, bevel=0.0)
box('ceiling', W0 - 0.1, D0 - 0.1, H, W1 + 0.1, D1 + 0.1, H + 0.15, mat('#ece4cf', facet=0.04), bevel=0.0)
box('cornice', W0, D0, H - 0.22, W1, D1, H, mat('#ded3b9', facet=0.04), bevel=0.03)
box('wall_back', W0, D1, 0, W1, D1 + 0.15, H, WALL, bevel=0.0)
box('wall_right', W1, D0, 0, W1 + 0.15, D1, H, WALL, bevel=0.0)
box('wall_left_a', W0 - 0.15, D0, 0, W0, XW_Y - 0.75, H, WALL, bevel=0.0)
box('wall_left_b', W0 - 0.15, XW_Y + 0.75, 0, W0, D1, H, WALL, bevel=0.0)
box('wall_left_top', W0 - 0.15, XW_Y - 0.75, WZ1, W0, XW_Y + 0.75, H, WALL, bevel=0.0)
box('wall_left_bot', W0 - 0.15, XW_Y - 0.75, 0, W0, XW_Y + 0.75, XW_Z0, WALL, bevel=0.0)
box('wall_win_l', W0, D0 - 0.15, 0, WX - WW / 2, D0, H, WALL, bevel=0.0)
box('wall_win_r', WX + WW / 2, D0 - 0.15, 0, W1, D0, H, WALL, bevel=0.0)
box('wall_win_top', WX - WW / 2, D0 - 0.15, WZ1, WX + WW / 2, D0, H, WALL, bevel=0.0)
box('wall_win_bot', WX - WW / 2, D0 - 0.15, 0, WX + WW / 2, D0, WZ0, WALL, bevel=0.0)
DY = 4.6                                                   # the door's centre on the right wall (built below)


def wall_run(name, axis, fixed, a0, a1, z0, z1, gaps, inset=0.03, proud=0.02):
    """a moulding along one wall, broken where an opening is (gaps: list of (from, to) along the wall)"""
    cuts = sorted(gaps)
    spans, a = [], a0
    for g0, g1 in cuts:
        if g0 > a:
            spans.append((a, g0))
        a = max(a, g1)
    if a < a1:
        spans.append((a, a1))
    for k, (s0, s1) in enumerate(spans):
        if axis == 'x':                                      # runs along x, wall at y = fixed (inset toward +y or -y by sign)
            y0, y1 = (fixed, fixed + inset) if inset > 0 else (fixed + inset, fixed)
            box(f'{name}{k}', s0, y0 - (proud if inset > 0 else 0), z0, s1, y1 + (0 if inset > 0 else proud), z1, TRIM, bevel=0.01)
        else:
            x0, x1 = (fixed, fixed + inset) if inset > 0 else (fixed + inset, fixed)
            box(f'{name}{k}', x0 - (proud if inset > 0 else 0), s0, z0, x1 + (0 if inset > 0 else proud), s1, z1, TRIM, bevel=0.01)


DOOR_GAP = (DY - 0.7, DY + 0.7)
WIN_GAP = (WX - WW / 2 - 0.14, WX + WW / 2 + 0.14)
XWIN_GAP = (XW_Y - WW / 2 - 0.14, XW_Y + WW / 2 + 0.14)
# skirting (0 to 22 cm) and the picture rail (2.55 to 2.62 m), stopped at the door and the windows; the corners butt, not cross
wall_run('sk_back', 'x', D1, W0 + 0.03, W1 - 0.03, 0, 0.22, [], inset=-0.03, proud=0.0)
wall_run('sk_front', 'x', D0, W0 + 0.03, W1 - 0.03, 0, 0.22, [], inset=0.03, proud=0.0)
wall_run('sk_left', 'y', W0, D0, D1, 0, 0.22, [], inset=0.03, proud=0.0)
wall_run('sk_right', 'y', W1, D0, D1, 0, 0.22, [DOOR_GAP], inset=-0.03, proud=0.0)
wall_run('sk_back_rail', 'x', D1, W0 + 0.05, W1 - 0.05, 2.55, 2.62, [], inset=-0.05, proud=0.0)
wall_run('sk_front_rail', 'x', D0, W0 + 0.05, W1 - 0.05, 2.55, 2.62, [WIN_GAP], inset=0.05, proud=0.0)
wall_run('sk_left_rail', 'y', W0, D0, D1, 2.55, 2.62, [XWIN_GAP], inset=0.05, proud=0.0)
wall_run('sk_right_rail', 'y', W1, D0, D1, 2.55, 2.62, [DOOR_GAP], inset=-0.05, proud=0.0)


def window(name, cx, cz0, cz1, wall='y'):
    """a tall sash window in a koa frame; glass, muntins, sill"""
    w = WW
    if wall == 'y':
        box(name + '_sill', cx - w / 2 - 0.12, D0 - 0.2, cz0 - 0.04, cx + w / 2 + 0.12, D0 + 0.18, cz0 + 0.06, KOA)
        for sx in (-1, 1):
            box(f'{name}_jamb{sx}', cx + sx * w / 2 - 0.06, D0 - 0.1, cz0, cx + sx * w / 2 + 0.06, D0 + 0.02, cz1, KOA, bevel=0.01)
        box(name + '_head', cx - w / 2 - 0.12, D0 - 0.12, cz1, cx + w / 2 + 0.12, D0 + 0.04, cz1 + 0.12, KOA, bevel=0.01)
        box(name + '_glass', cx - w / 2, D0 - 0.06, cz0, cx + w / 2, D0 - 0.05, cz1, GLASS, bevel=0.0)
        box(name + '_mull', cx - 0.03, D0 - 0.08, cz0, cx + 0.03, D0 - 0.02, cz1, KOA, bevel=0.0)
        for k in range(1, 4):
            z = cz0 + (cz1 - cz0) * k / 4
            box(f'{name}_bar{k}', cx - w / 2, D0 - 0.08, z - 0.025, cx + w / 2, D0 - 0.02, z + 0.025, KOA, bevel=0.0)
    else:
        box(name + '_sill', W0 - 0.2, cx - w / 2 - 0.12, cz0 - 0.04, W0 + 0.18, cx + w / 2 + 0.12, cz0 + 0.06, KOA)
        for sx in (-1, 1):
            box(f'{name}_jamb{sx}', W0 - 0.1, cx + sx * w / 2 - 0.06, cz0, W0 + 0.02, cx + sx * w / 2 + 0.06, cz1, KOA, bevel=0.01)
        box(name + '_head', W0 - 0.12, cx - w / 2 - 0.12, cz1, W0 + 0.04, cx + w / 2 + 0.12, cz1 + 0.12, KOA, bevel=0.01)
        box(name + '_glass', W0 - 0.06, cx - w / 2, cz0, W0 - 0.05, cx + w / 2, cz1, GLASS, bevel=0.0)
        box(name + '_mull', W0 - 0.08, cx - 0.03, cz0, W0 - 0.02, cx + 0.03, cz1, KOA, bevel=0.0)
        for k in range(1, 4):
            z = cz0 + (cz1 - cz0) * k / 4
            box(f'{name}_bar{k}', W0 - 0.08, cx - w / 2, z - 0.025, W0 - 0.02, cx + w / 2, z + 0.025, KOA, bevel=0.0)


window('win', WX, WZ0, WZ1, 'y')
window('xwin', XW_Y, XW_Z0, WZ1, 'x')
for ob in bpy.data.objects:
    if ob.name.endswith('_glass'):
        ob.visible_shadow = False
        facet_tint(ob)
# curtains: heavy, drawn back, with faceted folds (a wavy ring loft)
def curtain(name, cx, y, z0, z1, sx_, tie=True):
    rings = []
    for k, z in enumerate((z1, z1 - 0.5, (z0 + z1) / 2 + 0.3, z0 + 0.8, z0 + 0.3, z0)):
        pinch = 0.55 if (tie and abs(z - (z0 + 0.95)) < 0.3) else 1.0
        rings.append([(cx + math.cos(2 * math.pi * i / 10) * (0.17 + 0.06 * ((i % 2) * 2 - 1)) * pinch * sx_, y + math.sin(2 * math.pi * i / 10) * (0.11 + 0.04 * (i % 2)) * pinch, z) for i in range(10)])
    loft(name, rings, CURT)
curtain('curt_l', WX - WW / 2 - 0.25, D0 + 0.2, 0.06, WZ1 + 0.24, 1.0)
curtain('curt_r', WX + WW / 2 + 0.25, D0 + 0.2, 0.06, WZ1 + 0.24, 1.0)
cyl('rod', (WX - WW / 2 - 0.55, D0 + 0.2, WZ1 + 0.25), (WX + WW / 2 + 0.55, D0 + 0.2, WZ1 + 0.25), 0.02, BRASS, n=6)
for sx in (-1, 1):                                           # the rod's wall brackets
    box(f'rodbr{sx}', WX + sx * (WW / 2 + 0.52) - 0.015, D0, WZ1 + 0.235, WX + sx * (WW / 2 + 0.52) + 0.015, D0 + 0.21, WZ1 + 0.265, BRASS, bevel=0.0)
# the door, right wall, four panels, brass knob
box('door', W1 - 0.08, DY - 0.55, 0, W1, DY + 0.55, 2.45, KOA, bevel=0.01)
box('doorf', W1 - 0.14, DY - 0.68, 0, W1 - 0.08, DY + 0.68, 2.58, TRIM, bevel=0.01)
for k, (y0, y1, z0, z1) in enumerate(((DY - 0.45, DY - 0.08, 0.2, 1.05), (DY + 0.08, DY + 0.45, 0.2, 1.05), (DY - 0.45, DY - 0.08, 1.25, 2.3), (DY + 0.08, DY + 0.45, 1.25, 2.3))):
    box(f'panel{k}', W1 - 0.11, y0, z0, W1 - 0.08, y1, z1, mat('#7a4e30', facet=0.05), bevel=0.01)
cyl('knob', (W1 - 0.13, DY - 0.42, 1.05), (W1 - 0.08, DY - 0.42, 1.05), 0.03, BRASS, n=8)
# the rug: two tones, a border
box('rug', W0 + 1.1, D0 + 1.1, 0.0, W1 - 1.0, D1 - 1.4, 0.018, RUG, bevel=0.0)
box('rug_in', W0 + 1.4, D0 + 1.4, 0.018, W1 - 1.3, D1 - 1.7, 0.024, RUG2, bevel=0.0)
# the iron bed against the back wall, white linen, the crazy quilt folded at the foot
BX0, BX1, BY0, BY1 = -2.6, -0.6, D1 - 1.21, D1 - 0.16      # clear of the dado rail on the back wall
box('mattress', BX0, BY0, 0.42, BX1, BY1, 0.64, LINEN, bevel=0.03)
box('sheet', BX0 - 0.02, BY0 + 0.1, 0.64, BX1 + 0.02, BY1 - 0.1, 0.70, LINEN, bevel=0.03)
box('pillow', BX1 - 0.55, BY0 + 0.12, 0.70, BX1 - 0.08, BY1 - 0.12, 0.84, LINEN, bevel=0.04)
# the iron frame stands just outside the mattress: posts at the corners, a rail along each side under the mattress,
# the head and foot rails with spindles clear of the linen
FX0, FX1, FY0, FY1 = BX0 - 0.045, BX1 + 0.045, BY0 - 0.03, BY1 + 0.03
for ex, hh in ((FX0, 1.05), (FX1, 1.3)):
    for ey in (FY0, FY1):
        cyl(f'post{ex}{ey}', (ex, ey, 0), (ex, ey, hh), 0.025, IRON, n=8)
        cyl(f'knobb{ex}{ey}', (ex, ey, hh), (ex, ey, hh + 0.05), 0.04, BRASS, n=8)
    box(f'brail{ex}', ex - 0.015, FY0, hh - 0.05, ex + 0.015, FY1, hh, IRON, bevel=0.0)
    box(f'blow{ex}', ex - 0.015, FY0, 0.36, ex + 0.015, FY1, 0.40, IRON, bevel=0.0)
    for k in range(6):
        cyl(f'spindle{ex}{k}', (ex, BY0 + 0.1 + k * 0.17, 0.40), (ex, BY0 + 0.1 + k * 0.17, hh - 0.05), 0.008, IRON, n=6)
for ey in (FY0, FY1):                                        # side rails, the mattress rests on these and on a slatted base
    box(f'bside{ey}', FX0, ey - 0.015, 0.38, FX1, ey + 0.015, 0.42, IRON, bevel=0.0)
box('bbase', FX0, FY0, 0.40, FX1, FY1, 0.42, mat('#6e4b2f', facet=0.04), bevel=0.0)
QUILT = ['#8f3b2e', '#1d3a6e', '#dfb43a', '#6c733c', '#d98b8c', '#3a3934', '#a7b9b6', '#d4732c']
for i in range(4):                                          # the quilt, folded at the foot (stops short of the pillow): a patchwork of facets
    for j in range(3):
        box(f'quilt{i}{j}', BX0 + 0.05 + i * 0.3, BY0 + 0.08 + j * 0.3, 0.70, BX0 + 0.05 + (i + 1) * 0.3 - 0.01, BY0 + 0.08 + (j + 1) * 0.3 - 0.01, 0.74 + 0.01 * ((i + j) % 2), mat(QUILT[(i * 3 + j) % 8], facet=0.08), bevel=0.006)
box('shoes', BX1 + 0.1, BY0 + 0.15, 0.0, BX1 + 0.22, BY0 + 0.38, 0.095, mat('#2a2622', facet=0.03), bevel=0.01)     # beside the bed, on the boards
box('shoes2', BX1 + 0.26, BY0 + 0.15, 0.0, BX1 + 0.38, BY0 + 0.38, 0.095, mat('#2a2622', facet=0.03), bevel=0.01)
# bedside table with a jug and basin; the chair with a shawl; the washstand
def table(name, x0, y0, x1, y1, h, m=KOA, top=0.04):
    box(name, x0, y0, h - top, x1, y1, h, m)
    for x in (x0 + 0.04, x1 - 0.04):
        for y in (y0 + 0.04, y1 - 0.04):
            box(f'{name}_leg{x}{y}', x - 0.025, y - 0.025, 0, x + 0.025, y + 0.025, h - top, m, bevel=0.006)
table('nightstand', BX1 + 0.3, D1 - 0.75, BX1 + 0.95, D1 - 0.15, 0.78)
loft('jug', [ring(BX1 + 0.55, D1 - 0.45, 0.78, 0.07, 8), ring(BX1 + 0.55, D1 - 0.45, 0.9, 0.09, 8), ring(BX1 + 0.55, D1 - 0.45, 1.02, 0.05, 8), ring(BX1 + 0.55, D1 - 0.45, 1.06, 0.06, 8)], CERAMIC)
loft('basin', [ring(BX1 + 0.8, D1 - 0.45, 0.78, 0.06, 8), ring(BX1 + 0.8, D1 - 0.45, 0.86, 0.12, 8)], CERAMIC, cap_top=False)
CHX, CHY = 1.4, D1 - 0.6
box('seat', CHX - 0.22, CHY - 0.22, 0.44, CHX + 0.22, CHY + 0.22, 0.48, KOA)
for x in (CHX - 0.19, CHX + 0.19):
    for y in (CHY - 0.19, CHY + 0.19):
        box(f'chleg{x}{y}', x - 0.02, y - 0.02, 0, x + 0.02, y + 0.02, 0.44 if y < CHY else 0.98, KOA, bevel=0.005)
for k in range(3):
    box(f'slat{k}', CHX - 0.19, CHY + 0.17, 0.58 + k * 0.13, CHX + 0.19, CHY + 0.2, 0.62 + k * 0.13, KOA, bevel=0.004)
# the shawl hangs over the chair's top rail: a short flap in front of the back slats, over the top, a longer drop behind
box('chtop', CHX - 0.21, CHY + 0.165, 0.96, CHX + 0.21, CHY + 0.215, 1.0, KOA, bevel=0.005)
SH = []
for k in range(7):                                           # columns across the shawl, a little wave for folds
    x = CHX - 0.26 + k * 0.52 / 6
    w = 0.012 * (1 if k % 2 else -1)
    SH.append([(x, CHY + 0.148 + w * 0.3, 0.80), (x, CHY + 0.152, 0.95), (x, CHY + 0.157, 1.008), (x, CHY + 0.19, 1.017),
               (x, CHY + 0.223, 1.008), (x, CHY + 0.228, 0.95), (x, CHY + 0.236 + w, 0.70), (x + w, CHY + 0.246 + w, 0.48)])
R_ = len(SH[0])
verts = [p for col in SH for p in col]
faces = [(c * R_ + r, c * R_ + r + 1, (c + 1) * R_ + r + 1, (c + 1) * R_ + r) for c in range(6) for r in range(R_ - 1)]
shawl = mesh_from('shawl', verts, faces, mat('#8f3b2e', facet=0.08))
sm_ = shawl.modifiers.new('solid', 'SOLIDIFY')
sm_.thickness, sm_.offset = 0.008, 0.0
# the writing table by the window: papers, inkwell, pen, a prayer book, the lamp
TX0, TY0, TX1, TY1 = 0.2, D0 + 0.5, 1.5, D0 + 1.25
table('desk', TX0, TY0, TX1, TY1, 0.76)
box('letters', TX0 + 0.2, TY0 + 0.15, 0.76, TX0 + 0.55, TY0 + 0.62, 0.79, PAPER, bevel=0.003)
box('letter2', TX0 + 0.28, TY0 + 0.22, 0.79, TX0 + 0.62, TY0 + 0.69, 0.795, PAPER, bevel=0.002)
loft('inkwell', [ring(TX0 + 0.85, TY0 + 0.5, 0.76, 0.04, 8), ring(TX0 + 0.85, TY0 + 0.5, 0.82, 0.035, 8), ring(TX0 + 0.85, TY0 + 0.5, 0.84, 0.02, 8)], mat('#1c1c22', rough=0.3, spec=0.6, facet=0.0))
cyl('pen', (TX0 + 0.7, TY0 + 0.3, 0.765), (TX0 + 0.95, TY0 + 0.22, 0.77), 0.005, mat('#2a2018', facet=0.0), n=5)
box('hymnbook', TX0 + 1.0, TY0 + 0.12, 0.76, TX0 + 1.22, TY0 + 0.4, 0.80, mat('#5a2a2a', facet=0.04), bevel=0.004)
loft('lampbase', [ring(TX1 - 0.2, TY1 - 0.2, 0.76, 0.07, 8), ring(TX1 - 0.2, TY1 - 0.2, 0.80, 0.05, 8), ring(TX1 - 0.2, TY1 - 0.2, 0.98, 0.03, 8), ring(TX1 - 0.2, TY1 - 0.2, 1.02, 0.07, 8), ring(TX1 - 0.2, TY1 - 0.2, 1.1, 0.06, 8)], BRASS)
loft('chimney', [ring(TX1 - 0.2, TY1 - 0.2, 1.1, 0.045, 8), ring(TX1 - 0.2, TY1 - 0.2, 1.22, 0.06, 8), ring(TX1 - 0.2, TY1 - 0.2, 1.36, 0.03, 8)], GLASS, cap_top=False)
# the quilt frame near the other window: a koa frame on trestles with the crazy quilt stretched in it
QX0, QY0 = W0 + 0.35, XW_Y - 0.6
box('qframe_a', QX0, QY0, 0.86, QX0 + 1.2, QY0 + 0.05, 0.9, KOA, bevel=0.005)
box('qframe_b', QX0, QY0 + 1.0, 0.86, QX0 + 1.2, QY0 + 1.05, 0.9, KOA, bevel=0.005)
for x in (QX0 + 0.05, QX0 + 1.15):
    box(f'qtrestle{x}', x - 0.025, QY0 - 0.02, 0, x + 0.025, QY0 + 1.07, 0.86, KOA, bevel=0.005)
for i in range(7):
    for j in range(5):
        c = QUILT[rr.randrange(8)] if rr.random() < 0.8 else '#efe7d4'
        box(f'q{i}{j}', QX0 + 0.05 + i * 0.16, QY0 + 0.1 + j * 0.17, 0.885, QX0 + 0.05 + (i + 1) * 0.16 - 0.008, QY0 + 0.1 + (j + 1) * 0.17 - 0.008, 0.895, mat(c, facet=0.08), bevel=0.0)
box('qback', QX0, QY0 + 0.05, 0.862, QX0 + 1.2, QY0 + 1.0, 0.885, LINEN, bevel=0.0)   # the backing the patches are sewn to, stretched between the rails
# small things: a clock on the wall (right wall, between the window corner and the wardrobe), a candlestick
box('clock', W1 - 0.06, 0.55, 2.0, W1 - 0.0, 0.85, 2.3, KOA, bevel=0.01)
cyl('clockface', (W1 - 0.07, 0.70, 2.15), (W1 - 0.06, 0.70, 2.15), 0.11, CERAMIC, n=12)
box('photo', BX1 + 0.33, D1 - 0.22, 0.78, BX1 + 0.5, D1 - 0.2, 1.0, mat('#8a7a5a', facet=0.03), bevel=0.004)
cyl('candle', (TX0 + 0.1, TY1 - 0.15, 0.76), (TX0 + 0.1, TY1 - 0.15, 0.93), 0.015, LINEN, n=6)
cyl('candlebase', (TX0 + 0.1, TY1 - 0.15, 0.76), (TX0 + 0.1, TY1 - 0.15, 0.78), 0.05, BRASS, n=8)
# ---------------------------------------------------------------- beyond the glass: the lanai, then layers
box('lanai_floor', W0 - 6, D0 - 3.2, -0.45, W1 + 6, D0 - 0.15, -0.4, STONE3, bevel=0.0)
for k in range(5):
    x = W0 - 5 + k * 3.1
    cyl(f'lcol{k}', (x, D0 - 2.9, -0.4), (x, D0 - 2.9, 3.9), 0.3, STONE3, n=8)
box('lrail', W0 - 6, D0 - 3.05, 0.95, W1 + 6, D0 - 2.9, 1.08, STONE3, bevel=0.01)
for k in range(32):
    x = W0 - 6 + k * 0.46
    box(f'lbal{k}', x - 0.06, D0 - 3.04, -0.4, x + 0.06, D0 - 2.92, 0.95, STONE3, bevel=0.0)
box('lceil', W0 - 6, D0 - 3.2, 3.9, W1 + 6, D0 - 0.15, 4.3, STONE3, bevel=0.0)
palm('lpalm', (WX - 1.5, D0 - 8.5, -9.0), 11.0, TRUNK, LEAF, seed=2, lean=(0.5, 0.0), span=3.2)
palm('lpalm2', (WX + 4.5, D0 - 11.0, -9.0), 12.5, TRUNK, LEAF, seed=5, lean=(-0.8, 0.0), span=3.0)
for nm, pts, m, y in (('sky', [(-60, -20), (60, -20), (60, 50), (-60, 50)], SKY, D0 - 40), ('hills', [(-60, -20), (60, -20), (60, 2.5), (20, 5.5), (0, 3.0), (-15, 6.5), (-35, 3.0), (-60, 4.5)], HILL, D0 - 34),
                      ('sea', [(-60, -20), (60, -20), (60, 0.8), (-60, 0.8)], SEA, D0 - 30)):
    ob = mesh_from(nm, [(x, y, z) for x, z in pts], [tuple(range(len(pts)))], m)
    ob.visible_shadow = False
# ---------------------------------------------------------------- the Queen at the window
QGLB = os.path.join(HERE, 'assets', 'queen_window.glb')
SPRITE = os.environ.get('SPRITE')
CAM1 = (2.5, 6.0, 1.5)
if SPRITE:
    card_figure(SPRITE, (WX - 0.1, D0 + 0.72, 0.0), 1.58, CAM1, 'queen_card', unlit=0.4)
elif os.path.exists(QGLB):
    import_figure(QGLB, (WX - 0.1, D0 + 0.72, 0.0), 0.0, 'queen')
else:
    print('NO FIGURE: run build_queen_c.py first', flush=True)
# ---------------------------------------------------------------- light: morning sun through the window, the window as a soft key, haze for the shafts
rig_interior((WX, D0 - 0.05, (WZ0 + WZ1) / 2), (0, 1, 0), (0.38, 0.82, -0.42), size=(WW, WZ1 - WZ0), sun_energy=9.0, sky_energy=140)
area((W0 - 0.3, XW_Y, 2.1), (W0 + 2, XW_Y, 1.5), 1.4, 120, color=(0.8, 0.9, 1.0), name='xwindow')
HAZE_SIZE = (16, 16, 6)
haze(0.018, '#d9cbb0', 0.6)
render_settings(scale=SCALE, samples=96)
sc.eevee.volumetric_samples = 128
film(0.03, 0.3)
camera((2.5, 6.0, 1.5), (-1.1, 0.5, 1.25), lens=30, fstop=5.6, focus=(WX, D0 + 0.8, 1.2))
if not os.environ.get('SKIP_STILLS'):
    shoot(os.path.join(OUT, 'bedroom_morning.png'))
cam2 = camera((-0.4, 3.6, 1.35), (WX, D0 + 0.6, 1.25), lens=45, fstop=3.5, focus=(WX, D0 + 0.8, 1.3))
if not os.environ.get('SKIP_STILLS'):
    shoot(os.path.join(OUT, 'bedroom_queen.png'))
cam3 = camera((-2.5, 0.9, 1.55), (1.0, 5.6, 0.9), lens=28, fstop=8.0, focus=(0.2, 4.5, 0.8))   # the reverse: bed, door, chair
if not os.environ.get('SKIP_STILLS'):
    shoot(os.path.join(OUT, 'bedroom_reverse.png'))
VID = os.environ.get('WALK_VIDEO')
if VID:                                                      # the clip: she crosses from the door to the window, turns, settles; the camera drifts in
    for ob in bpy.data.objects:
        if ob.name.startswith('queen'):
            ob.hide_render = True
    walk = [os.path.join(VID, f'r2c{k}.png') for k in range(1, 7)]
    turn = [os.path.join(VID, n) for n in ('r1c3.png', 'r1c4.png', 'r1c5.png')]
    FPS, T_WALK, T_TURN, T_END = 30, 84, 102, 180
    start, goal = Vector((2.2, 3.4, 0.0)), Vector((WX - 0.1, D0 + 0.72, 0.0))
    camv = camera((2.9, 5.9, 1.55), (WX - 0.2, D0 + 0.8, 1.2), lens=32, fstop=5.6, focus=(WX, D0 + 0.8, 1.2))
    card = card_figure(walk[0], tuple(start), 1.58, tuple(camv.location), 'walker', unlit=0.4)
    sc.frame_start, sc.frame_end = 1, T_END

    def drive(scene):
        f = scene.frame_current
        if f <= T_WALK:
            u = f / T_WALK
            ease = u * u * (3 - 2 * u) if u > 0.85 else u / 0.85 * 0.85 + 0.0
            pos = start + (goal - start) * min(1.0, u)
            card.location = pos
            card_set_image(card, walk[(f // 3) % 6])
        elif f <= T_TURN:
            card.location = goal
            k = min(2, (f - T_WALK) * 3 // (T_TURN - T_WALK))
            card_set_image(card, turn[k])
        else:
            card.location = goal
            card_set_image(card, turn[2])
        cu = min(1.0, f / T_END)
        camv.location = Vector((2.9, 5.9, 1.55)) + (Vector((1.6, 4.6, 1.45)) - Vector((2.9, 5.9, 1.55))) * (cu * cu * (3 - 2 * cu))
        camv.rotation_euler = (Vector((WX - 0.1, D0 + 0.8, 1.15)) - camv.location).to_track_quat('-Z', 'Y').to_euler()
        card_face(card, camv.location)
    bpy.app.handlers.frame_change_pre.append(drive)
    sc.render.resolution_percentage = int(os.environ.get('VID_SCALE', '50'))
    sc.eevee.taa_render_samples = 32
    sc.render.image_settings.file_format = 'PNG'
    for f in range(1, T_END + 1):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(OUT, f'v{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        if f % 30 == 0:
            print('VFRAME', f, flush=True)
WALK = os.environ.get('SPRITE_WALK')
if WALK:                                                     # the walk cycle: the card crosses the room toward the window, six frames
    frames = [os.path.join(WALK, f'r2c{k}.png') for k in range(1, 7)]
    for ob in bpy.data.objects:
        if ob.name.startswith('queen'):
            ob.hide_render = True
    cam4 = camera((3.0, 2.2, 1.45), (-0.4, 3.0, 1.0), lens=32, fstop=6.0, focus=(0.4, 3.0, 0.9))
    for k in range(6):
        x = 1.8 - 0.55 * k
        walker = card_figure(frames[k], (x, 3.0, 0.0), 1.58, (3.0, 2.2, 1.45), f'walker{k}', unlit=0.4)
        shoot(os.path.join(OUT, f'walk_{k}.png'))
        bpy.data.objects.remove(walker, do_unlink=True)
