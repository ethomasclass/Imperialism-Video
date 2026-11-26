# Motion preview: the travel-poster Queen walking around her room (the original soft-lit 3D set, now textured).
# She comes in from the door side in profile, stops and turns to us, reads, then walks toward the window on the
# three-quarter cycle, stops and bows her head. The camera drifts and pushes in.
#   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python motion_queen_walkabout.py -- <out_dir> [scale%] [stills]
import bpy, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('SPRITES', 'queen3')
MARK = '# ---------------------------------------------------------------- light: morning sun through the window'
exec(compile(open(os.path.join(HERE, 'stage_queens_room.py'), encoding='utf-8').read().split(MARK)[0], 'stage_queens_room.py(set)', 'exec'))
STILLS_ONLY = len(sys.argv[sys.argv.index('--') + 1:]) > 2

rig_interior((WX, D0 - 0.05, (WZ0 + WZ1) / 2), (0, 1, 0), (0.38, 0.82, -0.42), size=(WW, WZ1 - WZ0), sun_energy=9.0, sky_energy=140)
area((W0 - 0.3, XW_Y, 2.1), (W0 + 2, XW_Y, 1.5), 1.4, 120, color=(0.8, 0.9, 1.0), name='xwindow')
HAZE_SIZE = (16, 22, 6)
haze(0.016, '#d9cbb0', 0.6)
render_settings(scale=SCALE, samples=32 if not STILLS_ONLY else 96)
sc.eevee.volumetric_samples = 96
film(0.03, 0.3)
hidden_from_camera(('wall_win', 'win_', 'curt_', 'rod', 'sk_front', 'frame'))      # front B: we look in from the lanai
CARD = dict(unlit=0.55, name='queen')
for ob in bpy.data.objects:                                  # her writing table stands against the fourth wall: struck for this side
    if ob.name.startswith(('desk', 'letters', 'letter2', 'inkwell', 'pen', 'hymnbook', 'lampbase', 'chimney', 'candle')):
        ob.hide_render = True

P0, P1, P2 = Vector((2.5, 3.5, 0.0)), Vector((-0.5, 3.5, 0.0)), Vector((1.1, 2.1, 0.0))
T1, T2, T3, T4, T5, END = 110, 128, 185, 275, 300, 345      # walk in | turn | read | walk to the window side | settle | bow
HOLD = 5
C0, C1 = Vector((0.9, -2.6, 1.5)), Vector((0.2, -1.0, 1.45))


def frame_setup(f):
    u = f / END
    e = u * u * (3 - 2 * u)
    cam = stage_camera(tuple(C0 + (C1 - C0) * e), (0.2, 6.5, 1.1), lens=32, fstop=5.6, focus=(0.3, 3.0, 1.0), name='walkabout')
    if f <= T1:                                              # in from the door, profile walk toward image-left
        cards = walking((-1, 0), tuple(P0 + (P1 - P0) * (f / T1)), cam, frame=f // HOLD, side=True, **CARD)
    elif f <= T2:                                            # turn to face us, three snaps
        k = (f - T1 - 1) * 3 // (T2 - T1)
        facing = [(-1, -0.25), (-0.7, -0.7), (-0.15, -1)][min(2, k)]
        cards = standing(facing, tuple(P1), cam, **CARD)
    elif f <= T3:
        cards = place(POSE('reading'), tuple(P1), cam, **CARD)
    elif f <= T4:                                            # across and toward us, three-quarter walk toward image-right
        cards = walking((1, -0.6), tuple(P1 + (P2 - P1) * ((f - T3) / (T4 - T3))), cam, frame=(f - T3) // HOLD, side=False, **CARD)
    elif f <= T5:
        cards = standing((0.2, -1), tuple(P2), cam, **CARD)
    else:
        cards = place(POSE('bowed'), tuple(P2), cam, **CARD)
    return cam, cards


frames = [40, 120, 160, 230, 330] if STILLS_ONLY else range(1, END + 1)
for f in frames:
    cam, cards = frame_setup(f)
    sc.render.filepath = os.path.join(OUT, f'w{f:04d}.png')
    bpy.ops.render.render(write_still=True)
    strike([cards, cam])
    if f % 30 == 0:
        print('WFRAME', f, flush=True)
