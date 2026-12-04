# Ep 3 Kawit: encode the shot previews and string the rough animatic (ffmpeg). Never reads or writes D:.
#   python ep3/blender/animatic_kawit.py
#   KAWIT_FRAMES  frames root: <root>/<cam>/0000.png ... (kawit.py MODE=move, 50 %); default tests/ep3_preview/kawit
#   KAWIT_OUT     default C:/15minhistory_renders/ep3/previews/kawit
# Out: kawit_<cam>.mp4 for every shot rendered (whole clip, handles included), kawit_animatic_ch3.mp4 = K1 + K2-K3 (to the
# flag-sun frame, where the desk's seal takes over) + K4-K5, each trimmed of its 1 s handles, and kawit_k6_ch15.mp4 (K6
# without handles: the episode's last image). Each mp4 is checked with ffprobe (frame count) before it is reported.
import os, subprocess, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ED = {}
exec(open(os.path.join(HERE, 'kawit_edit.py'), encoding='utf-8').read(), ED)
FR = os.environ.get('KAWIT_FRAMES', os.path.join(ROOT, 'tests', 'ep3_preview', 'kawit'))
D = os.environ.get('KAWIT_OUT', 'C:/15minhistory_renders/ep3/previews/kawit')
assert not os.path.abspath(D).upper().startswith('D:') and not os.path.abspath(FR).upper().startswith('D:'), 'D: is off limits'
os.makedirs(D, exist_ok=True)
FPS, H = ED['FPS'], int(ED['HANDLE'] * ED['FPS'])
ENC = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium']


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)


def frames(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                          'stream=nb_read_frames,width,height,r_frame_rate', '-of', 'json', path], capture_output=True, text=True)
    return json.loads(out.stdout)['streams'][0]


def have(cam):
    d = os.path.join(FR, cam)
    n = ED['SHOTS'][cam]
    return os.path.isdir(d) and all(os.path.exists(os.path.join(d, f'{f:04d}.png')) for f in range(n))


def clip(cam, a, b, out):
    """frames a..b-1 of a shot -> mp4"""
    ff('-framerate', str(FPS), '-start_number', str(a), '-i', os.path.join(FR, cam, '%04d.png'), '-frames:v', str(b - a), *ENC, out)
    return out


report = []
for cam in ('k0', 'k1', 'k2', 'k4', 'k6'):
    if have(cam):
        p = clip(cam, 0, ED['SHOTS'][cam], os.path.join(D, f'kawit_{cam}.mp4'))
        report.append((p, frames(p)))
parts = []
if have('k1'):
    parts.append(clip('k1', H, ED['SHOTS']['k1'] - H, os.path.join(D, '_a1.mp4')))
if have('k2'):
    parts.append(clip('k2', H, round(ED['BEATS']['k2']['sun'] * FPS) + 1, os.path.join(D, '_a2.mp4')))
if have('k4'):
    parts.append(clip('k4', H, ED['SHOTS']['k4'] - H, os.path.join(D, '_a3.mp4')))
if parts:
    lst = os.path.join(D, '_list.txt')
    open(lst, 'w').write(''.join(f"file '{p.replace(os.sep, '/')}'\n" for p in parts))
    p = os.path.join(D, 'kawit_animatic_ch3.mp4')
    ff('-f', 'concat', '-safe', '0', '-i', lst, *ENC, p)
    report.append((p, frames(p)))
    for q in parts + [lst]:
        os.remove(q)
if have('k6'):
    p = clip('k6', H, ED['SHOTS']['k6'] - H, os.path.join(D, 'kawit_k6_ch15.mp4'))
    report.append((p, frames(p)))
for p, s in report:
    print(p, s.get('nb_read_frames'), 'frames', f"{s.get('width')}x{s.get('height')}", s.get('r_frame_rate'))
