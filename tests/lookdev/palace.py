# ʻIolani Palace and its grounds as the series' hero set piece (LOOK_BIBLE.md section 5), at golden hour.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python palace.py -- <out_dir> [scale%]
import bpy, math, os, sys, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 'look.py'), encoding='utf-8').read(), 'look.py', 'exec'))
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
SCALE = int(argv[1]) if len(argv) > 1 else 67
os.makedirs(OUT, exist_ok=True)
clear()

GRAIN, GRAIN_SCALE, WEAR, WEAR_DIST = 0.05, 2.5, 0.4, 1.2
STONE, STONE2, STONE3 = mat(PAL['stone'], facet=0.05), mat(PAL['stone2'], facet=0.06), mat('#e4d9bf', facet=0.04)
SHUTTER = mat('#2f4a3a', facet=0.06)
SLATE, DARK, GLASS = mat(PAL['slate'], facet=0.07), mat(PAL['slate2'], facet=0.05), mat('#2a3a33', rough=0.4, spec=0.5, facet=0.03)
LAWN, LAWN2, DRIVE = mat('#8e9452', facet=0.09), mat('#6c733c', facet=0.09), mat('#c9b998', facet=0.05)
TRUNK, LEAF, LEAF2, CANOPY = mat(PAL['walnut'], facet=0.08), mat(PAL['moss'], facet=0.12), mat(PAL['dark_green'], facet=0.12), mat('#56613a', facet=0.14)
CLOUD, MTN, MTN2, COPPER = mat('#f2e6c6', facet=0.05), mat('#6f7b5e', facet=0.08), mat('#8d957c', facet=0.08), mat('#6f8a76', facet=0.06)

# ---------------------------------------------------------------- the palace (front faces -y)
CW, CD = 17.0, 11.0                                         # core half-size
LW, LD = 21.5, 15.5                                         # lanai half-size
BZ, F1, F2, EZ = 0.0, 2.6, 8.4, 14.2                        # ground, lanai floors, eave
# basement: rusticated, with coursing grooves
box('basement', -LW - 0.6, -LD - 0.6, BZ, LW + 0.6, LD + 0.6, F1, STONE2, bevel=0.05)
for k in range(1, 5):
    z = BZ + k * 0.55
    box(f'course{k}', -LW - 0.62, -LD - 0.62, z - 0.03, LW + 0.62, LD + 0.62, z + 0.03, DARK, bevel=0.0)
# core walls, two storeys
box('core1', -CW, -CD, F1, CW, CD, F2, STONE)
box('core2', -CW, -CD, F2, CW, CD, EZ, STONE)
# lanai floors and the entablature
box('lanai1', -LW, -LD, F1 - 0.4, LW, LD, F1, STONE3, bevel=0.03)
box('lanai2', -LW, -LD, F2 - 0.45, LW, LD, F2, STONE3, bevel=0.03)
box('entab', -LW - 0.3, -LD - 0.3, EZ - 0.7, LW + 0.3, LD + 0.3, EZ + 0.3, STONE3, bevel=0.04)
box('roof', -LW - 0.8, -LD - 0.8, EZ + 0.3, LW + 0.8, LD + 0.8, EZ + 0.55, SLATE, bevel=0.02)
box('roofslope', -CW - 1, -CD - 1, EZ + 0.55, CW + 1, CD + 1, EZ + 1.6, SLATE, bevel=0.06)
# columns on both floors, around the lanai edge, and the balustrade upstairs
def perimeter(step, inset=0.0):
    pts = []
    for x in [-LW + inset + i * step for i in range(int((2 * (LW - inset)) / step) + 1)]:
        pts += [(x, -LD + inset), (x, LD - inset)]
    for y in [-LD + inset + i * step for i in range(1, int((2 * (LD - inset)) / step))]:
        pts += [(-LW + inset, y), (LW - inset, y)]
    return pts
for i, (x, y) in enumerate(perimeter(3.1, 0.5)):
    if abs(x) > CW + 2.5 and abs(y) > CD + 2.5:            # towers stand at the corners
        continue
    cyl(f'col1_{i}', (x, y, F1), (x, y, F2 - 0.45), 0.32, STONE3, n=8, bevel=0.02)
    box(f'cap1_{i}', x - 0.42, y - 0.42, F2 - 0.75, x + 0.42, y + 0.42, F2 - 0.45, STONE3, bevel=0.02)
    cyl(f'col2_{i}', (x, y, F2), (x, y, EZ - 0.7), 0.28, STONE3, n=8, bevel=0.02)
    box(f'cap2_{i}', x - 0.38, y - 0.38, EZ - 1.0, x + 0.38, y + 0.38, EZ - 0.7, STONE3, bevel=0.02)
def arcade(zs, zt, edge_y=None, edge_x=None, step=3.1):
    pts = perimeter(step, 0.5)
    cols = [(x, y) for (x, y) in pts if not (abs(x) > CW + 2.5 and abs(y) > CD + 2.5)]
    for fixed, along, is_x in ((edge_y, 'x', True), (edge_x, 'y', False)):
        if fixed is None:
            continue
        for sgn in (-1, 1):
            line = sorted(set(round(x if is_x else y, 3) for (x, y) in cols if abs((y if is_x else x) - sgn * fixed) < 0.01))
            for a, b in zip(line, line[1:]):
                if b - a > step + 0.01:
                    continue
                cx, r = (a + b) / 2, (b - a) / 2 * 0.95
                arc = [(cx + math.cos(t) * r, zs + math.sin(t) * r) for t in [math.pi * k / 8 for k in range(8, -1, -1)]]
                poly = [(a, zs)] + arc + [(b, zs), (b, zt), (a, zt)]
                verts = [((p[0], sgn * fixed, p[1]) if is_x else (sgn * fixed, p[0], p[1])) for p in poly]
                mesh_from(f'arch_{sgn}{fixed}{a:.1f}', verts, [tuple(range(len(verts)))], STONE3)
arcade(F2 - 2.6, F2 - 0.45, edge_y=LD - 0.5, edge_x=LW - 0.5)
arcade(EZ - 2.9, EZ - 0.7, edge_y=LD - 0.5, edge_x=LW - 0.5)
box('rail2a', -LW, -LD - 0.15, F2 + 0.95, LW, -LD + 0.15, F2 + 1.1, STONE3, bevel=0.02)
box('rail2b', -LW - 0.15, -LD, F2 + 0.95, -LW + 0.15, LD, F2 + 1.1, STONE3, bevel=0.02)
box('rail2c', LW - 0.15, -LD, F2 + 0.95, LW + 0.15, LD, F2 + 1.1, STONE3, bevel=0.02)
for i, (x, y) in enumerate(perimeter(0.48, 0.0)):
    if y > 0 and abs(x) < LW - 0.01:
        continue
    if abs(x) > CW + 2.5 and abs(y) > CD + 2.5:
        continue
    box(f'bal{i}', x - 0.07, y - 0.07, F2, x + 0.07, y + 0.07, F2 + 0.95, STONE3, bevel=0.0)
box('rail1a', -LW, -LD - 0.15, F1 + 0.95, LW, -LD + 0.15, F1 + 1.1, STONE3, bevel=0.02)
# towers: four corners and two central, with steep mansard tops and a cap
def tower(name, cx, cy, hw, top, mansard, cap=0.6):
    box(name, cx - hw, cy - hw, BZ, cx + hw, cy + hw, top, STONE, bevel=0.03)
    box(name + '_band', cx - hw - 0.25, cy - hw - 0.25, top - 0.6, cx + hw + 0.25, cy + hw + 0.25, top, STONE3, bevel=0.03)
    loft(name + '_mansard', [[(cx - hw - 0.3, cy - hw - 0.3, top), (cx + hw + 0.3, cy - hw - 0.3, top), (cx + hw + 0.3, cy + hw + 0.3, top), (cx - hw - 0.3, cy + hw + 0.3, top)],
                             [(cx - hw * 0.55, cy - hw * 0.55, top + mansard), (cx + hw * 0.55, cy - hw * 0.55, top + mansard), (cx + hw * 0.55, cy + hw * 0.55, top + mansard), (cx - hw * 0.55, cy + hw * 0.55, top + mansard)]], SLATE)
    box(name + '_cap', cx - hw * 0.6, cy - hw * 0.6, top + mansard, cx + hw * 0.6, cy + hw * 0.6, top + mansard + cap, SLATE, bevel=0.04)
    cyl(name + '_finial', (cx, cy, top + mansard + cap), (cx, cy, top + mansard + cap + 1.6), 0.12, DARK, n=6)
    for k in range(int((top - BZ) / 1.1)):                   # quoins: alternating stone blocks up the four corners
        z = BZ + k * 1.1
        w = 0.95 if k % 2 else 0.65
        for sx in (-1, 1):
            for sy in (-1, 1):
                qx, qy = cx + sx * hw, cy + sy * hw
                box(f'{name}_quoin{k}{sx}{sy}', qx - w / 2 - 0.06, qy - w / 2 - 0.06, z, qx + w / 2 + 0.06, qy + w / 2 + 0.06, z + 0.5, mat('#dccfb5', facet=0.05), bevel=0.02)
    for sx in (-1, 1):                                      # tall arched windows on the tower faces, both storeys
        for z0, h in ((F1 + 1.2, 3.4), (F2 + 1.2, 3.2)):
            box(f'{name}_win{sx}{z0}', cx + sx * 1.1 - 0.55, cy - hw - 0.08, z0, cx + sx * 1.1 + 0.55, cy - hw + 0.02, z0 + h, GLASS, bevel=0.0)
            box(f'{name}_winf{sx}{z0}', cx + sx * 1.1 - 0.68, cy - hw - 0.12, z0 - 0.1, cx + sx * 1.1 + 0.68, cy - hw - 0.08, z0 + h + 0.1, STONE3, bevel=0.01)
for i, (cx, cy) in enumerate(((-LW + 3.4, -LD + 3.4), (LW - 3.4, -LD + 3.4), (-LW + 3.4, LD - 3.4), (LW - 3.4, LD - 3.4))):
    tower(f'tower{i}', cx, cy, 3.4, EZ + 2.2, 3.0)
tower('front_tower', 0, -LD + 3.6, 3.9, EZ + 4.6, 3.6, cap=0.8)
tower('rear_tower', 0, LD - 3.6, 3.6, EZ + 2.8, 3.0)
# windows along the core walls, both storeys, and the front doors
for sx in (-1, 1):
    for k in range(3):
        x = sx * (4.2 + 4.0 * k)
        for z0, h in ((F1 + 1.3, 3.6), (F2 + 1.1, 3.4)):
            box(f'win{sx}{k}{z0}', x - 0.75, -CD + 0.1, z0, x + 0.75, -CD + 0.14, z0 + h, GLASS, bevel=0.0)          # glass set back in a reveal
            for rx in (x - 0.9, x + 0.75):
                box(f'rev{sx}{k}{z0}{rx}', rx, -CD - 0.1, z0 - 0.12, rx + 0.15, -CD + 0.14, z0 + h + 0.12, STONE3, bevel=0.01)
            box(f'lint{sx}{k}{z0}', x - 0.9, -CD - 0.1, z0 + h, x + 0.9, -CD + 0.14, z0 + h + 0.12, STONE3, bevel=0.01)
            box(f'sillb{sx}{k}{z0}', x - 1.0, -CD - 0.2, z0 - 0.16, x + 1.0, -CD + 0.14, z0, STONE3, bevel=0.01)
            for ssx in (-1, 1):                                                                                    # louvred shutters folded back
                box(f'shut{sx}{k}{z0}{ssx}', x + ssx * 1.2 - 0.3, -CD - 0.16, z0 + 0.05, x + ssx * 1.2 + 0.3, -CD - 0.1, z0 + h - 0.05, SHUTTER, bevel=0.01)
            for mz in range(1, 4):
                box(f'mull{sx}{k}{z0}{mz}', x - 0.75, -CD + 0.08, z0 + h * mz / 4 - 0.03, x + 0.75, -CD + 0.12, z0 + h * mz / 4 + 0.03, STONE3, bevel=0.0)
            box(f'mullv{sx}{k}{z0}', x - 0.03, -CD + 0.08, z0, x + 0.03, -CD + 0.12, z0 + h, STONE3, bevel=0.0)
box('door', -1.4, -CD - 0.08, F1, 1.4, -CD + 0.02, F1 + 4.2, mat(PAL['walnut'], facet=0.05), bevel=0.01)
box('doorf', -1.7, -CD - 0.12, F1, 1.7, -CD - 0.08, F1 + 4.5, STONE3, bevel=0.01)
# the front steps: a broad flight down from the lanai to the drive
for k in range(9):
    z = F1 - 0.3 * (k + 1)
    box(f'step{k}', -5.5 - 0.3 * k, -LD - 0.6 - 0.42 * (k + 1), max(BZ, z), 5.5 + 0.3 * k, -LD - 0.6 - 0.42 * k, max(BZ, z) + 0.3, STONE3, bevel=0.02)
# ---------------------------------------------------------------- grounds
rr = random.Random(2)
plane_grid('lawn', -110, -110, 110, 150, 44, 52, LAWN, height=lambda x, y: 0.0 if abs(x) < LW + 3 and abs(y) < LD + 8 else rr.uniform(-0.18, 0.18), jitter=0.9)
for k in range(28):                                         # darker patches of lawn and the drive's edge
    x, y = rr.uniform(-90, 90), rr.uniform(-90, 120)
    if abs(x) < LW + 4 and abs(y) < LD + 10:
        continue
    rock(f'patch{k}', (x, y, -0.05), rr.uniform(3, 8), LAWN2, seed=k, squash=(1.4, 1.0, 0.03))
box('drive', -60, -LD - 9.5, 0.02, 60, -LD - 5.0, 0.06, DRIVE, bevel=0.0)
box('drive2', -5.8, -75, 0.02, 5.8, -LD - 5.0, 0.06, DRIVE, bevel=0.0)
box('fence', -75, -LD - 10.2, 0.0, 75, -LD - 9.9, 1.2, STONE2, bevel=0.02)
cyl('flagpole', (0, -LD - 16, 0), (0, -LD - 16, 20), 0.14, STONE3, n=6)
for k, c in enumerate(('#ECE4D0', '#8F3B2E', '#1D3A6E', '#ECE4D0', '#8F3B2E', '#1D3A6E', '#ECE4D0', '#8F3B2E')):
    box(f'flag{k}', 0.1, -LD - 16.04, 17.0 + k * 0.32, 0.1 + 4.2, -LD - 15.96, 17.0 + (k + 1) * 0.32, mat(c, facet=0.06), bevel=0.0)
box('canton', 0.1, -LD - 16.05, 18.28, 0.1 + 1.9, -LD - 15.95, 19.56, mat('#1D3A6E', facet=0.06), bevel=0.0)
for k in range(40):                                           # flower beds along the drive: small bright facets in the lawn
    x = -60 + k * 3.0 + rr.uniform(-0.5, 0.5)
    rock(f'bed{k}', (x, -LD - 11.2 + rr.uniform(-0.4, 0.4), 0.12), rr.uniform(0.35, 0.6), mat(('#d98b8c', '#dfb43a', '#d4732c')[k % 3], facet=0.1), seed=90 + k, squash=(1.2, 1.0, 0.5))
for k in range(9):                                            # birds, far off
    bx, by, bz = rr.uniform(-80, 80), rr.uniform(100, 200), rr.uniform(30, 60)
    mesh_from(f'bird{k}', [(bx - 0.9, by, bz), (bx, by, bz + 0.35), (bx + 0.9, by, bz), (bx, by + 0.2, bz + 0.1)], [(0, 1, 3), (1, 2, 3)], DARK)
for k in range(26):
    x = -LW - 2 + k * 1.75 + rr.uniform(-0.3, 0.3)
    rock(f'shrub{k}', (x, -LD - 1.9 - rr.uniform(0, 0.6), 0.5), rr.uniform(0.7, 1.2), LEAF2 if k % 2 else CANOPY, seed=50 + k, squash=(1.1, 1.0, 0.8))
# royal palms: tall, leaning a little, along the drive and the sides
for k, (x, y, h) in enumerate(((-30, -34, 12), (-42, -22, 10), (30, -36, 13), (44, -20, 11), (-52, 6, 12), (52, 10, 11), (-36, 30, 10), (38, 32, 12),
                                (-14, -42, 9), (16, -44, 10), (-62, -30, 11), (62, -34, 12), (-24, 46, 11), (26, 44, 10))):
    palm(f'palm{k}', (x, y, 0), h * 0.85, TRUNK, LEAF if k % 3 else LEAF2, seed=k, lean=(rr.uniform(-1.2, 1.2), rr.uniform(-1.2, 1.2)), span=3.8)
# a banyan: three trunks under one wide faceted canopy
for k in range(3):
    cyl(f'banyan_t{k}', (-50 + 3 * k, 36 + 2 * (k % 2), 0), (-48 + 2 * k, 38, 7.5), 0.9 - 0.2 * k, TRUNK, n=7)
for k in range(5):
    rock(f'banyan_c{k}', (-49 + rr.uniform(-7, 7), 38 + rr.uniform(-5, 5), 9.5 + rr.uniform(-1, 1.5)), rr.uniform(5, 7.5), CANOPY, seed=30 + k, squash=(1.3, 1.1, 0.55))
# the Coronation Pavilion: an octagonal platform, eight columns, a copper roof
PX, PY = 44, -2
loft('pav_base', [ring(PX, PY, 0, 5.2, 8), ring(PX, PY, 1.0, 5.0, 8)], STONE3)
for i, (x, y, z) in enumerate(ring(PX, PY, 1.0, 4.0, 8)):
    cyl(f'pav_col{i}', (x, y, 1.0), (x, y, 5.2), 0.22, STONE3, n=8)
loft('pav_roof', [ring(PX, PY, 5.2, 5.4, 8), ring(PX, PY, 6.0, 4.6, 8), ring(PX, PY, 8.6, 0.6, 8)], COPPER)
cyl('pav_fin', (PX, PY, 8.6), (PX, PY, 9.8), 0.1, DARK, n=6)
# ---------------------------------------------------------------- beyond: the Koʻolau ridge, clouds, haze
def ridge(x, y):
    t = (x + 160) / 320
    return 28 + 26 * math.sin(t * 6.2) ** 2 + 16 * math.sin(t * 13.1 + 1.0) + 9 * math.sin(t * 29 + 2) * (0.5 + 0.5 * math.sin(y / 30)) + (y - 140) * 0.22
plane_grid('ridge', -170, 140, 170, 300, 60, 24, MTN, height=lambda x, y: max(0.0, ridge(x, y)) * min(1.0, (y - 140) / 70), jitter=1.5, seed=5)
plane_grid('ridge2', -260, 280, 260, 420, 50, 16, MTN2, height=lambda x, y: max(0.0, ridge(x * 0.7 + 40, y) * 1.3 + 8) * min(1.0, (y - 280) / 60), jitter=2.0, seed=6)
for k, (x, y, z, s) in enumerate(((-170, 330, 70, 30), (40, 400, 95, 40), (230, 320, 60, 26), (-60, 520, 120, 48), (160, 560, 130, 44))):
    cloud(f'cloud{k}', (x, y, z), s, CLOUD, seed=k)
for ob in bpy.data.objects:
    if ob.name.startswith(('cloud', 'ridge')):
        ob.visible_shadow = False

# ---------------------------------------------------------------- light, camera, render
rig_golden()
HAZE_SIZE = (500, 900, 160)
haze(0.00035, '#e8dcc4', 0.5)
render_settings(scale=SCALE, samples=64)
film(0.03, 0.3)
camera((-42, -60, 3.6), (-1, 0, 9.5), lens=30)
shoot(os.path.join(OUT, 'palace_golden.png'))
# the cold open's corner window, close
cam2 = camera((-38, -30, 9.5), (-20, -14, 10.5), lens=55)
shoot(os.path.join(OUT, 'palace_corner.png'))
