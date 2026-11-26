# The Queen's room as a STAGE for card characters (CARD_CAMERA_RULES.md): the room from bedroom.py, more dressing, named
# marks and lanes, and two "fronts" shot through a removed fourth wall at eye level.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python stage_queens_room.py -- <out_dir> [scale%]
import bpy, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
MARK = '# ---------------------------------------------------------------- the Queen at the window'
exec(compile(open(os.path.join(HERE, 'bedroom.py'), encoding='utf-8').read().split(MARK)[0], 'bedroom.py(set)', 'exec'))
exec(compile(open(os.path.join(HERE, 'stage.py'), encoding='utf-8').read(), 'stage.py', 'exec'))

# ---------------------------------------------------------------- more dressing: things to stand in front of and behind
WARD = mat('#6b4428', facet=0.07)
box('wardrobe', 2.35, 1.1, 0.0, 3.05, 2.5, 2.25, WARD, bevel=0.02)
box('wardrobe_top', 2.3, 1.05, 2.25, 3.08, 2.55, 2.33, TRIM, bevel=0.02)
for k, y0 in enumerate((1.18, 1.82)):
    box(f'wardrobe_door{k}', 2.32, y0, 0.15, 2.35, y0 + 0.6, 2.1, mat('#7a4e30', facet=0.05), bevel=0.01)
    cyl(f'wardrobe_knob{k}', (2.29, 1.76 + 0.08 * k, 1.1), (2.32, 1.76 + 0.08 * k, 1.1), 0.018, BRASS, n=8)
box('trunk', -2.1, 4.72, 0.0, -1.1, 5.2, 0.42, mat(PAL['walnut'], facet=0.07), bevel=0.02)       # at the foot of the bed, clear of its posts
box('trunk_lid', -2.12, 4.7, 0.42, -1.08, 5.22, 0.5, mat('#4a3424', facet=0.06), bevel=0.03)
for x in (-1.85, -1.35):
    box(f'trunk_strap{x}', x - 0.03, 4.69, 0.0, x + 0.03, 5.23, 0.51, BRASS, bevel=0.0)
for k, (x0, x1, z0, z1) in enumerate(((1.75, 2.35, 1.45, 2.25), (-2.7, -2.25, 1.6, 2.2))):      # framed pictures on the window wall
    box(f'frame{k}', x0, D0 + 0.0, z0, x1, D0 + 0.04, z1, BRASS, bevel=0.01)
    box(f'frame_in{k}', x0 + 0.06, D0 + 0.03, z0 + 0.06, x1 - 0.06, D0 + 0.05, z1 - 0.06, mat('#a79c86', facet=0.08), bevel=0.0)
cyl('fernstand', (-2.6, 1.6, 0.0), (-2.6, 1.6, 0.8), 0.05, KOA, n=8)
box('fernstand_top', -2.8, 1.4, 0.8, -2.4, 1.8, 0.84, KOA)
loft('fernpot', [ring(-2.6, 1.6, 0.84, 0.1, 8), ring(-2.6, 1.6, 1.0, 0.14, 8)], CERAMIC, cap_top=False)
for k in range(9):
    a = 2 * math.pi * k / 9
    tip = Vector((-2.6 + math.cos(a) * 0.5, 1.6 + math.sin(a) * 0.5, 1.05 + 0.25 * (k % 2)))
    mid = Vector((-2.6 + math.cos(a) * 0.25, 1.6 + math.sin(a) * 0.25, 1.35))
    side = Vector((-math.sin(a), math.cos(a), 0)) * 0.07
    mesh_from(f'fern{k}', [(-2.6, 1.6, 1.0), tuple(mid + side), tuple(tip), tuple(mid - side)], [(0, 1, 2), (0, 2, 3)], LEAF)

# ---------------------------------------------------------------- surface textures: grain, plaster, cloth, wallpaper
if not globals().get('POSTER'):
    M_ = bpy.data.materials.get
    for hx in ('#6e4b2f', '#4e3522'):
        add_texture(M_(hx), 'wood', 1.0)                       # floorboards run along x
    for hx in (PAL['koa'], PAL['walnut'], '#6b4428', '#7a4e30', '#4a3424'):
        add_texture(M_(hx), 'wood_z', 0.8, 1.4)                # furniture and trim: upright grain
    add_texture(M_('#e6dcc2'), 'plaster', 1.0)
    add_texture(M_('#e6dcc2'), 'stripes', 1.0)
    add_texture(M_('#ece4cf'), 'plaster', 0.8)
    for hx in ('#243128', '#7d7664', '#5b5a4a', '#eeeadc', '#8f3b2e'):
        add_texture(M_(hx), 'weave', 1.0)                      # curtains, rug, linen, shawl
    # the rug's woven design, in the room's own colours
    RXa, RXb, RYa, RYb = W0 + 1.1, W1 - 1.0, D0 + 1.1, D1 - 1.4
    R_BORDER, R_CREAM, R_BLUE = mat('#93402f', facet=0.06), mat('#cfc4ab', facet=0.05), mat('#4f6b78', facet=0.06)
    for hm in (R_BORDER, R_CREAM, R_BLUE):
        add_texture(hm, 'weave', 1.0)
    for nm, (x0, y0, x1, y1) in {'rb_s': (RXa + 0.12, RYa + 0.12, RXb - 0.12, RYa + 0.22), 'rb_n': (RXa + 0.12, RYb - 0.22, RXb - 0.12, RYb - 0.12),
                                 'rb_w': (RXa + 0.12, RYa + 0.12, RXa + 0.22, RYb - 0.12), 'rb_e': (RXb - 0.22, RYa + 0.12, RXb - 0.12, RYb - 0.12)}.items():
        box(nm, x0, y0, 0.024, x1, y1, 0.028, R_BORDER, bevel=0.0)
    cxr, cyr = (RXa + RXb) / 2, (RYa + RYb) / 2
    loft('rug_medallion', [ring(cxr, cyr, 0.024, 0.7, 8, sy=1.25), ring(cxr, cyr, 0.028, 0.7, 8, sy=1.25)], R_CREAM)
    loft('rug_diamond', [ring(cxr, cyr, 0.028, 0.42, 4, sy=1.3), ring(cxr, cyr, 0.031, 0.42, 4, sy=1.3)], R_BORDER)
    loft('rug_core', [ring(cxr, cyr, 0.031, 0.18, 8), ring(cxr, cyr, 0.034, 0.18, 8)], R_BLUE)
    for sx in (-1, 1):
        for sy in (-1, 1):
            qx, qy = cxr + sx * (RXb - RXa) * 0.36, cyr + sy * (RYb - RYa) * 0.38
            loft(f'rug_corner{sx}{sy}', [ring(qx, qy, 0.024, 0.18, 4), ring(qx, qy, 0.028, 0.18, 4)], R_BORDER)
    # panelled wainscot and a dado rail on the back and door walls
    PANEL = mat('#d8ccae', facet=0.05)
    add_texture(PANEL, 'plaster', 0.6)
    box('dado_back', W0 + 0.03, D1 - 0.05, 1.02, W1 - 0.05, D1, 1.1, KOA, bevel=0.01)
    box('dado_right_a', W1 - 0.05, D0 + 0.03, 1.02, W1, DY - 0.7, 1.1, KOA, bevel=0.01)       # stopped at the door frame
    box('dado_right_b', W1 - 0.05, DY + 0.7, 1.02, W1, D1, 1.1, KOA, bevel=0.01)
    for k in range(7):
        x = W0 + 0.12 + k * 0.87
        box(f'wains_b{k}', x, D1 - 0.035, 0.3, x + 0.72, D1 - 0.01, 0.95, PANEL, bevel=0.012)
    for k in range(7):
        y = D0 + 0.2 + k * 0.9
        if not 3.9 < y + 0.36 < 5.3:
            box(f'wains_r{k}', W1 - 0.035, y, 0.3, W1 - 0.01, y + 0.72, 0.95, PANEL, bevel=0.012)

# ---------------------------------------------------------------- framed pictures on the back wall (public-domain photographs, see assets/art/SOURCES.md)
ART = os.path.join(HERE, 'assets', 'art')
if os.path.exists(os.path.join(ART, 'kalakaua_portrait.jpg')):
    picture('pic_king', os.path.join(ART, 'kalakaua_portrait.jpg'), (0.55, D1 - 0.012, 1.82), 0.52, facing=(0, -1))
    for extra, cx, w in (('wailuku_falls.jpg', -1.6, 1.05), ('volcano_painting.jpg', 2.0, 0.8)):   # hung when the files are present
        if os.path.exists(os.path.join(ART, extra)):
            picture('pic_' + extra.split('.')[0], os.path.join(ART, extra), (cx, D1 - 0.012, 1.80), w, facing=(0, -1), frame_hex='#4a3424')

# ---------------------------------------------------------------- the stage: marks (where figures stand) and lanes (where they walk)
MARKS = dict(window=(WX - 0.1, D0 + 0.72, 0.0), desk=(0.9, D0 + 1.7, 0.0), centre=(0.0, 3.0, 0.0), bedside=(-0.2, 4.6, 0.0), door=(2.5, 4.6, 0.0))
LANES = dict(cross=((2.5, 2.4, 0.0), (-2.2, 2.4, 0.0)), door_to_window=((2.5, 4.6, 0.0), MARKS['window']))

# ---------------------------------------------------------------- light: morning sun through the window (from the camera's side in front B)
rig_interior((WX, D0 - 0.05, (WZ0 + WZ1) / 2), (0, 1, 0), (0.38, 0.82, -0.42), size=(WW, WZ1 - WZ0), sun_energy=9.0, sky_energy=140)
area((W0 - 0.3, XW_Y, 2.1), (W0 + 2, XW_Y, 1.5), 1.4, 120, color=(0.8, 0.9, 1.0), name='xwindow')
HAZE_SIZE = (16, 22, 6)
haze(0.016, '#d9cbb0', 0.6)
render_settings(scale=SCALE, samples=96)
sc.eevee.volumetric_samples = 128
film(0.03, 0.3)

MOTION = os.environ.get('MOTION')
STILLS = not MOTION
# ---- FRONT A, "the house": the back wall is the fourth wall; we look at the window wall. She stands at the window.
FOURTH_A = ('wall_back', 'sk_back', 'nightstand', 'jug', 'basin', 'photo', 'pillow', f'post{FX1}', f'knobb{FX1}', f'brail{FX1}', f'spindle{FX1}', 'pic_', 'dado_back', 'wains_b')   # the bed stays as a low foreground piece
wall = hidden_from_camera(FOURTH_A)
cam = stage_camera((1.9, 9.6, 1.55), (-1.0, 0.0, 1.3), lens=45, fstop=5.6, focus=MARKS['window'], name='A')
if STILLS:
    cards = standing((0, -1), MARKS['window'], cam, name='queen')
    shoot(os.path.join(OUT, 'roomA_at_the_window.png'))
    strike([cards])
    cards = walking((-1, 0), (0.9, 2.4, 0.0), cam, frame=2, name='queen')
    shoot(os.path.join(OUT, 'roomA_crossing.png'))
    strike([cards])
strike([cam])
hidden_from_camera(FOURTH_A, on=False)

# ---- FRONT B, "the lanai": the window wall is the fourth wall; we look at the bed wall. She writes at her table.
hidden_from_camera(('wall_win', 'win_', 'curt_', 'rod', 'sk_front', 'frame'))
for nm in ('desk', 'letters', 'letter2', 'inkwell', 'pen', 'hymnbook', 'lampbase', 'chimney', 'candle', 'candlebase'):   # her table is drawn into the sprite here
    for ob in bpy.data.objects:
        if ob.name.startswith(nm):
            ob.hide_render = True
cam = stage_camera((0.3, -2.3, 1.5), (-0.4, 6.5, 1.05), lens=35, fstop=5.6, focus=(-0.2, 3.3, 1.0), name='B')
if STILLS:
    cards = place(POSE('writing'), (-0.2, 3.3, 0.0), cam, name='queen')
    shoot(os.path.join(OUT, 'roomB_writing.png'))
    strike([cards])
    cards = place(POSE('reading'), MARKS['bedside'], cam, name='queen')
    shoot(os.path.join(OUT, 'roomB_reading.png'))
    strike([cards])
    cards = place(POSE('refusal'), MARKS['centre'], cam, name='queen')
    shoot(os.path.join(OUT, 'roomB_refusal.png'))
    strike([cards])
    cc = stage_camera((CHX - 0.9, CHY - 1.6, 1.25), (CHX, CHY + 0.1, 0.8), lens=40, fstop=8, focus=(CHX, CHY, 0.8), name='detail')
    shoot(os.path.join(OUT, 'roomB_detail_chair.png'))
    strike([cc])
    cc = stage_camera((BX1 + 1.4, BY0 - 1.5, 1.4), ((BX0 + BX1) / 2, (BY0 + BY1) / 2, 0.5), lens=32, fstop=8, focus=((BX0 + BX1) / 2, BY0, 0.6), name='detail')
    shoot(os.path.join(OUT, 'roomB_detail_bed.png'))
    strike([cc])
    sc.camera = cam
if MOTION:                                                   # the motion test: she walks in from the left, stops, reads, refuses, bows her head
    strike([cam])
    sc.render.resolution_percentage = int(os.environ.get('VID_SCALE', '50'))
    sc.eevee.taa_render_samples = 32
    A, Bp = Vector((-2.3, 3.0, 0.0)), Vector((0.5, 3.0, 0.0))
    T_WALK, HOLD = 105, 5                                    # 2.8 m at 0.8 m/s; each walk cell held 5 frames
    beats = [(T_WALK, None), (T_WALK + 50, 'reading'), (T_WALK + 95, 'refusal'), (T_WALK + 135, 'bowed')]
    END = beats[-1][0]
    c0, c1 = Vector((0.3, -2.6, 1.5)), Vector((0.4, -0.9, 1.45))
    for f in range(1, END + 1):
        u = f / END
        e = u * u * (3 - 2 * u)
        cam = stage_camera(tuple(c0 + (c1 - c0) * e), (0.3, 6.5, 1.1), lens=35, fstop=5.6, focus=tuple(Bp + Vector((0, 0, 1.0))), name='motion')
        if f <= T_WALK:
            pos = A + (Bp - A) * (f / T_WALK)
            cards = walking((1, 0), tuple(pos), cam, frame=(f // HOLD), name='queen')
        else:
            pose = next(p for t, p in beats if f <= t and p)
            cards = place(POSE(pose), tuple(Bp), cam, name='queen')
        sc.render.filepath = os.path.join(OUT, f'm{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        strike([cards, cam])
        if f % 30 == 0:
            print('MFRAME', f, flush=True)
print('STAGE marks', MARKS, 'lanes', LANES, flush=True)
