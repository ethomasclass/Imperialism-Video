# The Queen's room stage in the TRAVEL-POSTER look: the same 3D set, shaded in three flat tones with hard shadows,
# recoloured to the approved plate (cream and dusty-blue walls, deep brown floor, plum curtains, a patterned rug),
# with more pattern and depth (panelling, wallpaper stripes, beams, a rug design, foreground silhouettes) and a low,
# dramatic morning sun.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python stage_queens_room_poster.py -- <out_dir> [scale%]
import bpy, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('SPRITES', 'poster')
POSTER = True
POSTER_TONES = [(0.0, (0.27, 0.30, 0.46)), (0.16, (0.66, 0.68, 0.78)), (0.55, (1.0, 0.95, 0.84))]   # deep cool shadow, half-tone, warm lit
MARK = '# ---------------------------------------------------------------- light: morning sun through the window'
exec(compile(open(os.path.join(HERE, 'stage_queens_room.py'), encoding='utf-8').read().split(MARK)[0], 'stage_queens_room.py(set)', 'exec'))

# ---------------------------------------------------------------- the plate's palette
RECOLOUR = {'#e6dcc2': '#f1e6c8', '#5A4130': '#5e3320', '#6e4b2f': '#5b3220', '#4e3522': '#371c12', '#8A5A35': '#9c5f33', '#243128': '#4b2139',
            '#7d7664': '#e0cfa6', '#5b5a4a': '#6f93a6', '#ece4cf': '#5f8a9b', '#ded3b9': '#e7dcc0', '#6b4428': '#70432a', '#7a4e30': '#8a5433',
            '#6C733C': '#5f7f3a', '#e4d9bf': '#efe6cc', '#eeeadc': '#f4efe0', '#d9d2c2': '#e9e2d0'}
for old, new in RECOLOUR.items():
    m = bpy.data.materials.get(old)
    if m:
        for n in m.node_tree.nodes:
            if n.type == 'RGB':
                n.outputs[0].default_value = srgb(new)
for name, col, strength in (('emit_#c9dde2', '#f3e7c4', 1.0), ('emit_#7fa9a6', '#3f8f94', 0.9), ('emit_#9fae8e', '#6c8f6a', 0.9)):   # outside: cream sky, teal sea, green hills
    m = bpy.data.materials.get(name)
    if m:
        e = [n for n in m.node_tree.nodes if n.type == 'EMISSION'][0]
        e.inputs['Color'].default_value = srgb(col)
        e.inputs['Strength'].default_value = strength
BLUE = mat('#6f9aa8', facet=0.05)
for ob in bpy.data.objects:                                  # the window wall and the side wall are the plate's dusty blue
    if ob.name.startswith(('wall_win', 'wall_left')):
        ob.data.materials.clear()
        ob.data.materials.append(BLUE)

# ---------------------------------------------------------------- pattern and depth
CREAM2, BRICK, RUGBLUE, DARKW = mat('#e2d5b2', facet=0.04), mat('#b5532e', facet=0.06), mat('#56798f', facet=0.06), mat('#3a1f14', facet=0.05)
for k in range(17):                                          # wallpaper stripes on the back wall, above the dado
    x = W0 + 0.25 + k * 0.36
    box(f'stripe{k}', x, D1 - 0.012, 1.12, x + 0.05, D1 - 0.004, 2.52, CREAM2, bevel=0.0)
box('dado_back', W0, D1 - 0.05, 1.02, W1, D1, 1.1, KOA, bevel=0.01)
box('dado_right', W1 - 0.05, D0, 1.02, W1, D1, 1.1, KOA, bevel=0.01)
for k in range(7):                                           # panelled wainscot under the dado
    x = W0 + 0.12 + k * 0.87
    box(f'wains_b{k}', x, D1 - 0.035, 0.3, x + 0.72, D1 - 0.01, 0.95, CREAM2, bevel=0.01)
for k in range(7):
    y = D0 + 0.2 + k * 0.9
    if 3.9 < y + 0.36 < 5.3:                                 # the door
        continue
    box(f'wains_r{k}', W1 - 0.035, y, 0.3, W1 - 0.01, y + 0.72, 0.95, CREAM2, bevel=0.01)
for k in range(5):                                           # ceiling beams
    y = D0 + 0.7 + k * 1.3
    box(f'beam{k}', W0, y, H - 0.2, W1, y + 0.16, H, DARKW, bevel=0.01)
# the rug's design: a brick border, a blue field, a cream medallion, corner blocks
RX0, RX1, RY0, RY1 = W0 + 1.1, W1 - 1.0, D0 + 1.1, D1 - 1.4
for nm, (x0, y0, x1, y1) in {'rb_s': (RX0 + 0.12, RY0 + 0.12, RX1 - 0.12, RY0 + 0.24), 'rb_n': (RX0 + 0.12, RY1 - 0.24, RX1 - 0.12, RY1 - 0.12),
                             'rb_w': (RX0 + 0.12, RY0 + 0.12, RX0 + 0.24, RY1 - 0.12), 'rb_e': (RX1 - 0.24, RY0 + 0.12, RX1 - 0.12, RY1 - 0.12)}.items():
    box(nm, x0, y0, 0.024, x1, y1, 0.03, BRICK, bevel=0.0)
cxr, cyr = (RX0 + RX1) / 2, (RY0 + RY1) / 2
loft('rug_medallion', [ring(cxr, cyr, 0.024, 0.75, 8, sy=1.25), ring(cxr, cyr, 0.031, 0.75, 8, sy=1.25)], mat('#efe3c0', facet=0.03))
loft('rug_diamond', [ring(cxr, cyr, 0.031, 0.45, 4, sy=1.3), ring(cxr, cyr, 0.036, 0.45, 4, sy=1.3)], BRICK)
loft('rug_core', [ring(cxr, cyr, 0.036, 0.2, 8), ring(cxr, cyr, 0.04, 0.2, 8)], RUGBLUE)
for sx in (-1, 1):
    for sy in (-1, 1):
        px_, py_ = cxr + sx * (RX1 - RX0) * 0.36, cyr + sy * (RY1 - RY0) * 0.38
        loft(f'rug_corner{sx}{sy}', [ring(px_, py_, 0.024, 0.2, 4), ring(px_, py_, 0.03, 0.2, 4)], BRICK)
        loft(f'rug_dot{sx}{sy}', [ring(px_, py_, 0.03, 0.09, 8), ring(px_, py_, 0.034, 0.09, 8)], mat('#efe3c0', facet=0.03))
# foreground silhouettes, flat and dark, at the frame edges: the depth layer nearest the lens
SIL = emit('#2a1420', 1.0)
fgB = [box('fgB_curtain_l', -1.6, -1.25, 0.0, -0.17, -1.2, 4.4, SIL, bevel=0.0), box('fgB_curtain_r', 0.80, -1.25, 0.0, 2.2, -1.2, 4.4, SIL, bevel=0.0),
       box('fgB_pelmet', -1.6, -1.25, 1.79, 2.2, -1.2, 4.4, SIL, bevel=0.0)]
fgA = [box('fgA_jamb_r', 1.90, 8.38, 0.0, 2.9, 8.42, 4.4, SIL, bevel=0.0), box('fgA_jamb_l', 0.2, 8.38, 0.0, 1.16, 8.42, 4.4, SIL, bevel=0.0),
       box('fgA_lintel', 0.2, 8.38, 1.76, 2.9, 8.42, 4.4, SIL, bevel=0.0)]   # we look in through a dark doorway
for ob in fgA + fgB:
    ob.visible_shadow = False
    ob.hide_render = True

# ---------------------------------------------------------------- light: a low, orange morning sun; cool blue shade; thin dust in the shaft
rig_interior((WX, D0 - 0.05, (WZ0 + WZ1) / 2), (0, 1, 0), (0.36, 0.78, -0.52), size=(WW, WZ1 - WZ0), sun_energy=12.0, sky_energy=0.0)   # no area lights: their falloff prints as rings in three-tone shading
so = bpy.data.objects['sun']
so.data.color, so.data.angle = (1.0, 0.80, 0.55), math.radians(0.4)
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.12
sun((0.9, -0.1, -0.45), energy=1.1, color=(0.7, 0.85, 1.0), angle=0.4, name='xsun')   # a faint cool light through the side window: the half-tone
HAZE_SIZE = (16, 22, 6)
haze(0.02, '#f0d8a8', 0.75)
render_settings(scale=SCALE, samples=96)
sc.eevee.volumetric_samples = 128
film(0.07, 0.0)
CARD = dict(unlit=0.8)
FOURTH_A = ('wall_back', 'sk_back', 'dado_back', 'wains_b', 'stripe', 'nightstand', 'jug', 'basin', 'photo', 'pillow', 'post-0.6', 'knobb-0.6', 'brail-0.6', 'spindle-0.6')

# ---- FRONT A: toward the window wall
hidden_from_camera(FOURTH_A)
for ob in fgA:
    ob.hide_render = False
cam = stage_camera((1.9, 9.6, 1.5), (-1.0, 0.0, 1.35), lens=45, fstop=8.0, focus=MARKS['window'], name='A')
cards = standing((0, -1), MARKS['window'], cam, name='queen', **CARD)
shoot(os.path.join(OUT, 'posterA_at_the_window.png'))
strike([cards])
cards = standing((-1, -0.2), (0.6, 2.4, 0.0), cam, name='queen', **CARD)
shoot(os.path.join(OUT, 'posterA_turned.png'))
strike([cards, cam])
hidden_from_camera(FOURTH_A, on=False)
for ob in fgA:
    ob.hide_render = True

# ---- FRONT B: toward the bed wall, through the lanai curtains
hidden_from_camera(('wall_win', 'win_', 'curt_', 'rod', 'sk_front', 'frame'))
for nm in ('desk', 'letters', 'letter2', 'inkwell', 'pen', 'hymnbook', 'lampbase', 'chimney', 'candle', 'candlebase'):
    for ob in bpy.data.objects:
        if ob.name.startswith(nm):
            ob.hide_render = True
for ob in fgB:
    ob.hide_render = False
cam = stage_camera((0.3, -2.3, 1.5), (-0.2, 6.5, 1.15), lens=32, fstop=8.0, focus=(0.0, 3.3, 1.0), name='B')
cards = place(POSE('writing'), (-0.3, 3.2, 0.0), cam, name='queen', **CARD)
shoot(os.path.join(OUT, 'posterB_writing.png'))
strike([cards])
cards = standing((0.2, -1), (0.4, 3.0, 0.0), cam, name='queen', **CARD)
shoot(os.path.join(OUT, 'posterB_standing.png'))
