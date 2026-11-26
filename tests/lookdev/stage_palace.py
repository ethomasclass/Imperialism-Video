# ʻIolani Palace as a STAGE for card characters (CARD_CAMERA_RULES.md): the set from palace.py, a gate and lamps for
# foreground, named marks and lanes, and four fronts: the drive (side-on), the gate (head-on), the upper lanai, the wide.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python stage_palace.py -- <out_dir> [scale%]
import bpy, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
MARK = '# ---------------------------------------------------------------- light, camera, render'
exec(compile(open(os.path.join(HERE, 'palace.py'), encoding='utf-8').read().split(MARK)[0], 'palace.py(set)', 'exec'))
exec(compile(open(os.path.join(HERE, 'stage.py'), encoding='utf-8').read(), 'stage.py', 'exec'))

# ---------------------------------------------------------------- stage dressing: the gate, the boundary railing, lamp posts
bpy.data.objects['fence'].hide_render = True                 # the old wall crossed the drive lane at knee height
for ob in bpy.data.objects:                                  # the flagpole stood on the approach's centre line: off to the side lawn
    if ob.name == 'flagpole' or ob.name.startswith('flag') or ob.name == 'canton':
        ob.location.x += 16.0
IRON = mat('#2a2a2e', rough=0.5, spec=0.5, facet=0.03)
GY = -52.0
for sx in (-1, 1):
    box(f'gatepost{sx}', sx * 5.6 - 0.55, GY - 0.55, 0, sx * 5.6 + 0.55, GY + 0.55, 3.8, STONE2, bevel=0.04)
    box(f'gatecap{sx}', sx * 5.6 - 0.7, GY - 0.7, 3.8, sx * 5.6 + 0.7, GY + 0.7, 4.1, STONE3, bevel=0.04)
    rock(f'gateorb{sx}', (sx * 5.6, GY, 4.45), 0.38, STONE3, seed=7, squash=(1, 1, 1))
    box(f'boundary{sx}', min(sx * 6.2, sx * 80), GY - 0.25, 0, max(sx * 6.2, sx * 80), GY + 0.25, 0.55, STONE2, bevel=0.03)
    for k in range(75):
        x = sx * (6.6 + k * 1.0)
        box(f'rail{sx}_{k}', x - 0.03, GY - 0.03, 0.55, x + 0.03, GY + 0.03, 1.9, IRON, bevel=0.0)
    box(f'railtop{sx}', min(sx * 6.2, sx * 80), GY - 0.04, 1.8, max(sx * 6.2, sx * 80), GY + 0.04, 1.86, IRON, bevel=0.0)
    for y in (-30.0, -42.0):
        cyl(f'lamp{sx}{y}', (sx * 7.0, y, 0), (sx * 7.0, y, 3.4), 0.07, IRON, n=6)
        box(f'lantern{sx}{y}', sx * 7.0 - 0.18, y - 0.18, 3.4, sx * 7.0 + 0.18, y + 0.18, 3.85, mat('#e9dbb8', facet=0.03), bevel=0.02)
        box(f'lanterncap{sx}{y}', sx * 7.0 - 0.24, y - 0.24, 3.85, sx * 7.0 + 0.24, y + 0.24, 3.93, IRON, bevel=0.01)

# ---------------------------------------------------------------- the stage: marks and lanes
DRIVE_Y = -LD - 7.2
MARKS = dict(steps_top=(0.0, -LD - 0.3, F1), steps_foot=(0.0, -LD - 5.6, 0.06), lanai_rail=(-7.5, -LD + 0.75, F2), gate=(0.0, GY + 3.0, 0.06), flagpole=(2.0, -LD - 15.0, 0.0))
LANES = dict(drive=((45.0, DRIVE_Y, 0.06), (-45.0, DRIVE_Y, 0.06)), approach=((0.0, GY + 3.0, 0.06), (0.0, -LD - 6.0, 0.06)), lanai=((-13.0, -LD + 1.6, F2), (-5.0, -LD + 1.6, F2)))

rig_golden()
HAZE_SIZE = (500, 900, 160)
haze(0.00035, '#e8dcc4', 0.5)
render_settings(scale=SCALE, samples=64)
film(0.03, 0.3)

# ---- FRONT 1, "the drive": side-on to the lane a column marches along, the facade behind. She stands at the top of the steps.
cam = stage_camera((17.0, -47.0, 1.65), (1.0, -15.0, 6.6), lens=32, name='drive')   # clear of the lamp posts
cards = standing((0, -1), MARKS['steps_top'], cam, name='queen', unlit=0.25)
walk = walking((-1, 0), (6.0, DRIVE_Y, 0.06), cam, frame=2, name='walker', unlit=0.25)      # a stand-in on the lane, for scale
shoot(os.path.join(OUT, 'palace1_drive_front.png'))
strike([cards, walk, cam])
# ---- FRONT 2, "the gate": head-on up the approach, the gate posts as foreground. Figures walk toward or away.
cam = stage_camera((0.0, -72.0, 1.7), (0.0, -15.0, 7.6), lens=45, name='gate')
walk = walking((1, 0), (-2.0, DRIVE_Y, 0.06), cam, frame=3, name='walker', unlit=0.25)
cards = standing((0, -1), MARKS['steps_top'], cam, name='queen', unlit=0.25)
shoot(os.path.join(OUT, 'palace2_gate_front.png'))
strike([cards, walk, cam])
# ---- FRONT 3, "the upper lanai": along the lanai at eye level, the grounds beyond the balustrade. She stands at the rail.
cam = stage_camera((-13.6, -LD + 2.6, F2 + 1.5), (-6.0, -LD + 0.6, F2 + 1.2), lens=40, fstop=4.0, focus=MARKS['lanai_rail'], name='lanai')
cards = standing((0, -1), MARKS['lanai_rail'], cam, name='queen', unlit=0.45)
shoot(os.path.join(OUT, 'palace3_upper_lanai.png'))
strike([cards, cam])
# ---- FRONT 4, "the wide": the establishing shot. Figures are small here, so the eye-level rule doesn't apply.
cam = stage_camera((-42.0, -60.0, 3.6), (-1.0, 0.0, 9.5), lens=30, wide=True, name='wide')
cards = standing((0, -1), MARKS['steps_top'], cam, name='queen', unlit=0.25)
shoot(os.path.join(OUT, 'palace4_wide.png'))
print('STAGE marks', MARKS, 'lanes', LANES, flush=True)
