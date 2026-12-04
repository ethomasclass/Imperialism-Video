"""Synthetic facing v3 sprite set c_v3test: the pose-guide mannequin drawn like a v3 Flow kit, to test the facing v3
engine (render/cards_hook.py) and the cutter's T-sheet path without waiting for Flow.

  python ep3/tools/v3test_set.py          renders the sheets in Blender (one Blender at a time: waits for any other),
                                          then cuts them: python ep3/tools/cut_cards_ep3.py cut v3test
  blender -b --factory-startup -P ep3/tools/v3test_set.py     (the Blender half only)

Sheets (1720x960 on #00FF00, three figures in the template boxes, like Flow's) go to
tests/lookdev/assets/sprites/c_v3test/_sheets/sprite_v3test_<code>.png:
  T1 T2 T3   standing at bearings 0 22.5 45 / 67.5 90 112.5 / 135 157.5 180 (level camera, as PG_TURN)
  G1 W1 E1 H1 F1 (+ G1b ... F1b)   walk frames 1-3 and 4-6 at bearings 0 / 45 / 90 / 135 / 180 (the guides' 10-degree
             tilt, profile level). All six frames are rendered: the mannequin needs no leg_swap
  P1 P2      seated at 0 45 90 / 135 180
Bearing b -> pose_guides yaw = b - 180 (yaw 180 faces the camera, -90 is the profile facing image-right).

pose_guides.py is exec'd, never edited (another agent extends it): its render loop at the end of blender_main is
swapped for ours, and its sheet size is scaled 1.25x so the cells are about as tall as a Flow set's (~690 px).
"""
import os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SHEETS = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_v3test', '_sheets')
BLENDER = os.environ.get('BLENDER', 'C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe')
K = 1.25
STAND_B = [0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5, 180]
WALK_B = {'G1': (0, 'front'), 'W1': (45, 'q_front'), 'E1': (90, 'profile'), 'H1': (135, 'q_back'), 'F1': (180, 'back')}


def blender_side():
    src = open(os.path.join(HERE, 'pose_guides.py'), encoding='utf-8').read()
    lines = src.split('\n')
    i0 = next(i for i, l in enumerate(lines) if re.match(r'^    for view in \(', l))
    i1 = next(i for i in range(i0, len(lines)) if re.match(r'^    print\(', lines[i]))
    lines[i0:i1 + 1] = ['    _V3_HOOK(render, rigs, set_camera, log)']
    g = {'__name__': 'pose_guides_v3test'}
    exec(compile('\n'.join(lines), 'pose_guides.py (v3test)', 'exec'), g)
    # bigger sheets: the module-level layout numbers, recomputed at K x
    g['W'], g['H'] = int(1376 * K), int(768 * K)
    g['SX'], g['SY'] = g['W'] / 1920.0, g['H'] / 1080.0
    g['BOX_CX'] = [323.0 * g['SX'], 959.5 * g['SX'], 1596.5 * g['SX']]
    g['GROUND_PY'] = 970.0 * g['SY']
    g['BOX_H'] = (1020 - 50) * g['SY']
    g['PPM'] = 0.80 * g['BOX_H'] / g['FIG_H_M']
    g['OUT_DIR'] = SHEETS
    g['MODE'] = 'classic'                                # (the original mannequin, not the guides' newer v3 mode)
    os.makedirs(SHEETS, exist_ok=True)

    def hook(render, rigs, set_camera, log):
        yaw = lambda b: b - 180.0
        for k, code in enumerate(('T1', 'T2', 'T3')):
            render('sprite_v3test_' + code, [(g['STAND'], yaw(b), None) for b in STAND_B[3 * k:3 * k + 3]], 0.0)
        for code, (b, view) in WALK_B.items():
            el = g['WALK_ELEV'][view]
            render('sprite_v3test_' + code, [(g['walk_frame'](i), yaw(b), i) for i in (0, 1, 2)], el)
            render('sprite_v3test_' + code + 'b', [(g['walk_frame'](i), yaw(b), i) for i in (3, 4, 5)], el)
        render('sprite_v3test_P1', [(g['SIT'], yaw(b), None) for b in (0, 45, 90)], g['SIT_ELEV'])
        rigs[2]['root'].location = (500.0, 0.0, 0.0)      # (two figures on P2: the third rig out of shot)
        render('sprite_v3test_P2', [(g['SIT'], yaw(b), None) for b in (135, 180)], g['SIT_ELEV'])
        print('V3TEST sheets ->', SHEETS, flush=True)
    g['_V3_HOOK'] = hook
    g['blender_main']()


def wait_for_blender():
    while True:
        out = subprocess.run(['tasklist'], capture_output=True, text=True).stdout.lower()
        if 'blender' not in out:
            return
        print('another Blender is running; waiting 30 s', flush=True)
        time.sleep(30)


if __name__ == '__main__':
    try:
        import bpy  # noqa: F401
        blender_side()
    except ImportError:
        wait_for_blender()
        r = subprocess.run([BLENDER, '-b', '--factory-startup', '-P', os.path.abspath(__file__)], capture_output=True,
                           text=True, encoding='utf-8', errors='replace')
        if 'V3TEST sheets' not in r.stdout:
            print(r.stdout[-3000:], r.stderr[-3000:])
            raise SystemExit('sheet render failed')
        subprocess.run([sys.executable, os.path.join(HERE, 'cut_cards_ep3.py'), 'cut', 'v3test'], check=True)
