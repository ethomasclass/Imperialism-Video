# Ep 3 ch 3: encode the shot previews and string the rough scene animatic (ffmpeg). Never reads or writes D:.
#   python ep3/blender/animatic_ch3.py
#   CH3_FRAMES  frames root: <root>/<cam>/0000.png ... (ch3.py MODE=move, 50 %); default tests/ep3_preview/ch3
#   CH3_OUT     default C:/15minhistory_renders/ep3/previews/ch3
#   CH3_SFX     file suffix, default _r2 (ch3_<cam>_r2.mp4, ch3_animatic_r2.mp4)
# Out: ch3_<cam>.mp4 for every shot rendered (whole clip, handles included) and ch3_animatic.mp4 = HK1, M1-M5 in shot
# order, each trimmed of its 1 s handles (the desk beats between M2/M3 and M4/M5 are not in it). Checked with ffprobe.
import os, subprocess, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ED = {}
exec(open(os.path.join(HERE, 'ch3_edit.py'), encoding='utf-8').read(), ED)
FR = os.environ.get('CH3_FRAMES', os.path.join(ROOT, 'tests', 'ep3_preview', 'ch3'))
D = os.environ.get('CH3_OUT', 'C:/15minhistory_renders/ep3/previews/ch3')
SFX = os.environ.get('CH3_SFX', '_r2')                          # round suffix: never overwrite an earlier round
assert not os.path.abspath(D).upper().startswith('D:') and not os.path.abspath(FR).upper().startswith('D:'), 'D: is off limits'
os.makedirs(D, exist_ok=True)
FPS, H = ED['FPS'], int(ED['HANDLE'] * ED['FPS'])
ENC = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium']
ORDER = ['hk1', 'm1', 'm2', 'm3', 'm4', 'm5']


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)


def frames(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                          'stream=nb_read_frames,width,height,r_frame_rate', '-of', 'json', path], capture_output=True, text=True)
    return json.loads(out.stdout)['streams'][0]


def have(cam):
    d = os.path.join(FR, cam)
    return os.path.isdir(d) and all(os.path.exists(os.path.join(d, f'{f:04d}.png')) for f in range(ED['SHOTS'][cam]))


def clip(cam, a, b, out):
    ff('-framerate', str(FPS), '-start_number', str(a), '-i', os.path.join(FR, cam, '%04d.png'), '-frames:v', str(b - a), *ENC, out)
    return out


report, parts = [], []
for cam in ORDER:
    if have(cam):
        p = clip(cam, 0, ED['SHOTS'][cam], os.path.join(D, f'ch3_{cam}{SFX}.mp4'))
        report.append((p, frames(p)))
        parts.append(clip(cam, H, ED['SHOTS'][cam] - H, os.path.join(D, f'_a_{cam}.mp4')))
if parts:
    lst = os.path.join(D, '_list.txt')
    open(lst, 'w').write(''.join(f"file '{p.replace(os.sep, '/')}'\n" for p in parts))
    p = os.path.join(D, f'ch3_animatic{SFX}.mp4')
    ff('-f', 'concat', '-safe', '0', '-i', lst, *ENC, p)
    report.append((p, frames(p)))
    for q in parts + [lst]:
        os.remove(q)
for p, s in report:
    print(p, s.get('nb_read_frames'), 'frames', f"{s.get('width')}x{s.get('height')}", s.get('r_frame_rate'))
