# Ep 3 ch 12 "He Has, We Have": Allentown, September 1777 (the State House bell put under the floor of Zion church)
# and Samar burned. Contract: C:/15minhistorystyle/projects/American_Imperialism/ep3/scenes/ch12_BUILDSPEC.md.
# Log: ep3/blender/NOTES_ch12.md. Pieces: allentown_kit.py (bell_1777, ropes, cards, horse77, the Conestoga),
# allentown_samar.py (S1, the burned town).
#
#   blender -b --python render/utf8.py --python ep3/blender/look_v2.py --python render/cards_hook.py \
#           --python ep3/blender/allentown.py -- <out_dir> [scale%] [mode]          (LOOK_V2=all)
#   CAM   door (A1, outside at night) | lower (A2, the lowering) | crackL (A3, the crack's left half, 1056 x 1080)
#         | samar12 (S1)
#   mode  still (default): FRAMES=a,b (local frames; default first and last) -> <out>/ch12_<cam>_f<frame>.png
#         move: every frame -> <out>/<cam>/0000.png ... (resumable; FORCE=1 re-renders)
#   SAMPLES, NOMB=1 (no motion blur), PX=WxH (default 1920x1080; crackL 1056x1080)
import bpy, bmesh, math, os, sys, random, time, zlib
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'tests', 'ep3_preview', 'ch12'))
assert not OUT.upper().startswith('D:'), 'D: is off limits'
SCALE = int(argv[1]) if len(argv) > 1 else 50
MODE = os.environ.get('MODE') or (argv[2] if len(argv) > 2 else 'still')
CAMN = os.environ.get('CAM', 'lower')
SET = {'door': 'exterior', 'lower': 'interior', 'crackL': 'interior', 'samar12': 'samar'}[CAMN]
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
CELLS = os.path.join(HERE, 'assets', 'ch12_cells')            # local copies of cells (stub erased, stray lantern masked)

# ---- the series kit: light, sky and the mist composite from the church scene (its geometry is deleted)
os.environ['CHURCH_PEOPLE'] = '0'
os.environ['CHURCH_NORENDER'] = '1'
_saved = sys.argv
sys.argv = [sys.argv[0], '--', os.path.join(OUT, '_unused'), '0', '0', 'BLENDER_EEVEE', str(SCALE)]
CG = {'__file__': os.path.join(ROOT, 'tests', 'blender_church', 'church_scene.py'), '__name__': 'church'}
exec(compile(open(CG['__file__'], encoding='utf-8').read(), CG['__file__'], 'exec'), CG)
sys.argv = _saved
mat, lin = CG['mat'], CG['lin']
sc = bpy.context.scene
for ob in list(bpy.data.objects):
    if ob.name not in ('sun', 'cam'):
        bpy.data.objects.remove(ob, do_unlink=True)
cam = bpy.data.objects['cam']
cam.constraints.clear()
if cam.animation_data:
    cam.animation_data_clear()
sun = bpy.data.objects['sun']

FPS = 24
sc.render.fps = FPS
# render windows on the ch 12 audio clock (seconds) and frame counts (spec section 3)
SHOTS = {'door': (11.30, 151), 'lower': (15.60, 176), 'crackL': (31.14, 245), 'samar12': (0.0, 228)}
T_START, NK = SHOTS[CAMN]
sc.frame_start, sc.frame_end = 0, NK - 1


def tsec(f):
    return T_START + f / FPS


exec(compile(open(os.path.join(HERE, 'allentown_kit.py'), encoding='utf-8').read(), os.path.join(HERE, 'allentown_kit.py'), 'exec'), globals())


# ================================================================ the descent (4.3, shared with the Balangiga half)
def descent(T):
    P = [(0.0, 1.1, 0.00, 0.24), (1.5, 2.6, 0.25, 0.50), (3.0, 4.1, 0.51, 0.76), (4.5, 5.7, 0.77, 1.00)]
    if T <= 0:
        return 0.03 * T
    for t0, t1, p0, p1 in P:
        if T < t0:
            return p0 - 0.01 * (t0 - T) / 0.4
        if T <= t1:
            s = (T - t0) / (t1 - t0)
            return p0 + (p1 - p0) * s * s * (3 - 2 * s)
    return 1.00 + 0.13 * min(1.0, (T - 5.7) / 2.0) ** 0.8


PAYS = [(0.0, 1.1), (1.5, 2.6), (3.0, 4.1), (4.5, 5.7)]
CHECKS = [b for a, b in PAYS]


def swing(T, sign=1.0):
    """(rope-plane deg, across deg, twist deg, bounce m): the bell as a pendulum from the blocks (2.7 s), kicked at the checks"""
    kick = sum(math.exp(-(T - tc) / 1.4) for tc in CHECKS if T > tc)
    a = (0.72 + 0.3 * kick) * math.sin(2 * math.pi * T / 2.7)
    b = (0.3 + 0.12 * kick) * math.sin(2 * math.pi * T / 2.7 + 1.4)
    tw = 2.5 * (1 - math.cos(2 * math.pi * (T + 1.0) / 12.0))
    bz = 0.0
    for tc in CHECKS:
        if T > tc:
            d = T - tc
            bz += -0.02 * math.exp(-d / 0.2) * math.sin(2 * math.pi * 2.2 * d)
    return sign * a, b, tw, bz


def lean(T, mx):
    """a hauler's lean (deg, + = forward toward the bell): eases forward through each pay, snaps back 0.5 past upright
    in 3 frames at the check, then settles"""
    if T <= 0:
        return 0.0
    for t0, t1 in PAYS:
        if t0 <= T <= t1:
            return mx * smooth((T - t0) / (t1 - t0))
    last = max((b for a, b in PAYS if b < T), default=None)
    if last is None:
        return 0.0
    d = T - last
    if d < 3 / FPS:
        return mx + (-0.5 - mx) * d / (3 / FPS)
    return -0.5 * math.exp(-(d - 3 / FPS) / 0.3)


# ================================================================ sets
INTERIOR = SET == 'interior'
EXTERIOR = SET == 'exterior'
if INTERIOR:
    exec(compile(open(os.path.join(HERE, 'allentown_interior.py'), encoding='utf-8').read(), os.path.join(HERE, 'allentown_interior.py'), 'exec'), globals())
elif EXTERIOR:
    exec(compile(open(os.path.join(HERE, 'allentown_exterior.py'), encoding='utf-8').read(), os.path.join(HERE, 'allentown_exterior.py'), 'exec'), globals())
else:
    exec(compile(open(os.path.join(HERE, 'allentown_samar.py'), encoding='utf-8').read(), os.path.join(HERE, 'allentown_samar.py'), 'exec'), globals())

# ================================================================ camera (set by the set file: CAM_POS(f), CAM_AIM(f), FOCUS(f), LENS, FSTOP)


def look_rot(pos, aim):
    d = (Vector(aim) - Vector(pos)).normalized()
    return d.to_track_quat('-Z', 'Y').to_euler()


cd = cam.data
cd.lens = LENS
cd.sensor_fit = SENSOR_FIT
if SENSOR_FIT == 'VERTICAL':
    cd.sensor_height = 20.25
else:
    cd.sensor_width = 36.0
cd.clip_start = 0.05
cd.clip_end = 600
cd.dof.use_dof = True
cd.dof.aperture_fstop = float(os.environ.get('FSTOP', FSTOP))
prev = None
locs, rots, fds = [], [], []
for f in range(NK):
    p, a = Vector(CAM_POS(f)), Vector(CAM_AIM(f))
    e = look_rot(p, a)
    if prev is not None:
        e.make_compatible(prev)
    prev = e
    locs.append(tuple(p))
    rots.append(tuple(e))
    fds.append((Vector(FOCUS(f)) - p).length)
bake_obj(cam, locs, 'location')
bake_obj(cam, rots, 'rotation_euler')
bake(cd, 'dof.focus_distance', 0, fds)
sc.render.use_motion_blur = not os.environ.get('NOMB')
sc.render.motion_blur_shutter = 0.5

# ================================================================ render
W_, H_ = (int(v) for v in os.environ.get('PX', '1056x1080' if CAMN == 'crackL' else '1920x1080').split('x'))
sc.render.resolution_x, sc.render.resolution_y = W_, H_
sc.render.resolution_percentage = SCALE
sc.render.image_settings.file_format = 'PNG'
sc.eevee.taa_render_samples = int(os.environ.get('SAMPLES', '32'))
os.makedirs(OUT, exist_ok=True)
if 'AFTER_BUILD' in globals():
    AFTER_BUILD()
if MODE == 'still':
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else [0, NK - 1]
    jobs = [(f, os.path.join(OUT, f'ch12_{CAMN}_f{f:03d}.png')) for f in FR]
else:
    d_ = os.path.join(OUT, CAMN)
    os.makedirs(d_, exist_ok=True)
    FR = [int(v) for v in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(0, NK, int(os.environ.get('STEP', '1')))
    jobs = [(f, os.path.join(d_, f'{f:04d}.png')) for f in FR]
print('CH12 built:', CAMN, SET, MODE, 'objects', len(bpy.data.objects),
      'tris', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render), flush=True)
exec(open(os.environ['WB']).read()) if os.environ.get('WB') else None
t_all = time.time()
for f, path in jobs:
    if MODE != 'still' and os.path.exists(path) and os.path.getsize(path) > 0 and not os.environ.get('FORCE'):
        continue
    sc.frame_set(f)
    if 'PER_FRAME' in globals():
        PER_FRAME(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t, 2), flush=True)
print('CH12 done', CAMN, len(jobs), 'frames', round(time.time() - t_all, 1), 's', flush=True)
