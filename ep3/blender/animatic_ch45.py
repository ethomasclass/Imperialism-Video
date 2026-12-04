# Ep 3 ch 4-5: encode the shot previews and string the rough animatic (ffmpeg). Never reads or writes D:.
#   python ep3/blender/animatic_ch45.py
#   CH45_FRAMES  frames root: <root>/<cam>/0000.png ... (ch45.py MODE=move, 50 %); default tests/ep3_preview/ch45
#   CH45_OUT     default C:/15minhistory_renders/ep3/previews/ch45
# Out: ch45_<cam>.mp4 for every shot rendered (whole clip, handles included) and ch45_animatic.mp4 in shot order
# (CS1, CS2 to the cut on the tip, SH1 to the GLOW frame + 1 s hold, a 2 s black slug for the EXPL map, MB1, MB2), each
# trimmed of its 1 s handles. Each mp4 is checked with ffprobe (frame count) before it is reported.
import os, subprocess, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ED = {}
exec(open(os.path.join(HERE, 'ch45_edit.py'), encoding='utf-8').read(), ED)
FR = os.environ.get('CH45_FRAMES', os.path.join(ROOT, 'tests', 'ep3_preview', 'ch45'))
D = os.environ.get('CH45_OUT', 'C:/15minhistory_renders/ep3/previews/ch45')
assert not os.path.abspath(D).upper().startswith('D:') and not os.path.abspath(FR).upper().startswith('D:'), 'D: is off limits'
os.makedirs(D, exist_ok=True)
FPS, H = ED['FPS'], int(ED['HANDLE'] * ED['FPS'])
ENC = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium']
CAMS = ('cs1', 'cs2', 'sh1', 'mb1', 'mb2')


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                          'stream=nb_read_frames,width,height,r_frame_rate', '-of', 'json', path], capture_output=True, text=True)
    return json.loads(out.stdout)['streams'][0]


def have(cam):
    d = os.path.join(FR, cam)
    return os.path.isdir(d) and all(os.path.exists(os.path.join(d, f'{f:04d}.png')) for f in range(ED['SHOTS'][cam]))


def clip(cam, a, b, out):
    ff('-framerate', str(FPS), '-start_number', str(a), '-i', os.path.join(FR, cam, '%04d.png'), '-frames:v', str(b - a), *ENC, out)
    return out


report = []
for cam in CAMS:
    if have(cam):
        p = clip(cam, 0, ED['SHOTS'][cam], os.path.join(D, f'ch45_{cam}.mp4'))
        report.append((p, probe(p)))
B = ED['BEATS']
ends = {'cs1': ED['SHOTS']['cs1'] - H, 'cs2': round(B['cs2']['cut'] * FPS), 'sh1': ED['SHOTS']['sh1'] - H,
        'mb1': ED['SHOTS']['mb1'] - H, 'mb2': ED['SHOTS']['mb2'] - H}
parts = []
for cam in CAMS:
    if not have(cam):
        continue
    parts.append(clip(cam, H, ends[cam], os.path.join(D, f'_a_{cam}.mp4')))
    if cam == 'sh1':                                          # the map's place: a 2 s slug (the EXPL ember route)
        slug = os.path.join(D, '_a_map.mp4')
        ff('-f', 'lavfi', '-i', f'color=c=0x1a0e08:s=960x540:r={FPS}', '-frames:v', str(2 * FPS), *ENC, slug)
        parts.append(slug)
if parts:
    lst = os.path.join(D, '_list.txt')
    open(lst, 'w').write(''.join(f"file '{p.replace(os.sep, '/')}'\n" for p in parts))
    p = os.path.join(D, 'ch45_animatic.mp4')
    ff('-f', 'concat', '-safe', '0', '-i', lst, *ENC, p)
    report.append((p, probe(p)))
    for q in parts + [lst]:
        os.remove(q)
for p, s in report:
    print(p, s.get('nb_read_frames'), 'frames', f"{s.get('width')}x{s.get('height')}", s.get('r_frame_rate'))
