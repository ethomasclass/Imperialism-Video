# Ep 3 ch 9: encode the shot previews and string the rough animatic (ffmpeg). Never reads or writes D:.
#   python ep3/blender/animatic_ch9.py
#   CH9_FRAMES  frames root: <root>/<cam>/0000.png ... (ch9_wall.py MODE=move, 50 %); default tests/ep3_preview/ch9/frames
#   CH9_OUT     default C:/15minhistory_renders/ep3/previews/ch9
# Out: ch9_<cam>.mp4 for every shot rendered (whole clip with handles) and ch9_animatic.mp4 in shot order, each clip
# from its cut-in to its cut-out (ch9_edit.py CLIPS), with 1.5 s slugs where the EXPL flag cards (between W2 and W3) and
# the indemnity / desk (between W3 and W4) go. W4 runs from T0 (the door opening) to the logo frame + 1 s.
# The narration (public/audio/ch09_the_siege.wav) is laid under each clip at its chapter time when it exists.
import os, subprocess, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ED = {}
exec(open(os.path.join(HERE, 'ch9_edit.py'), encoding='utf-8').read(), ED)
FR = os.environ.get('CH9_FRAMES', os.path.join(ROOT, 'tests', 'ep3_preview', 'ch9', 'frames'))
D = os.environ.get('CH9_OUT', 'C:/15minhistory_renders/ep3/previews/ch9')
WAV = r'C:\15minhistorystyle\projects\American_Imperialism\ep3\public\audio\ch09_the_siege.wav'
assert not os.path.abspath(D).upper().startswith('D:') and not os.path.abspath(FR).upper().startswith('D:'), 'D: is off limits'
os.makedirs(D, exist_ok=True)
FPS = ED['FPS']
ENC = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium']
CAMS = ('w1', 'w2', 'w3', 'w4')
SUF = os.environ.get('CH9_SUFFIX', '')          # e.g. _r2


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                          'stream=nb_read_frames,width,height,r_frame_rate', '-of', 'json', path], capture_output=True, text=True)
    return json.loads(out.stdout)['streams'][0]


def have(cam):
    d = os.path.join(FR, cam)
    return os.path.isdir(d) and all(os.path.exists(os.path.join(d, f'{f:04d}.png')) for f in range(ED['SHOTS'][cam]))


def clip(cam, a, b, out, audio=True):
    args = ['-framerate', str(FPS), '-start_number', str(a), '-i', os.path.join(FR, cam, '%04d.png')]
    c0 = ED['CLIPS'][cam]['c0'] + a / FPS
    if audio and os.path.exists(WAV):
        args += ['-ss', f'{c0:.3f}', '-t', f'{(b - a) / FPS:.3f}', '-i', WAV, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-ac', '2']
    ff(*args, '-frames:v', str(b - a), *ENC, out)
    return out


def slug(out, secs, col='0x231d18'):
    ff('-f', 'lavfi', '-i', f'color=c={col}:s=960x540:r={FPS}', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
       '-frames:v', str(int(secs * FPS)), '-t', f'{secs:.3f}', *ENC, '-c:a', 'aac', out)
    return out


report = []
for cam in CAMS:
    if have(cam):
        p = clip(cam, 0, ED['SHOTS'][cam], os.path.join(D, f'ch9_{cam}{SUF}.mp4'))
        report.append((p, probe(p)))
parts = []
for cam in CAMS:
    if not have(cam):
        continue
    a, b = ED['CLIPS'][cam]['cut']
    if cam == 'w4':
        b = min(ED['SHOTS'][cam], b + FPS)
    parts.append(clip(cam, a, b, os.path.join(D, f'_a_{cam}.mp4')))
    if cam in ('w2', 'w3'):
        parts.append(slug(os.path.join(D, f'_a_slug_{cam}.mp4'), 1.5))
if parts:
    lst = os.path.join(D, '_list.txt')
    open(lst, 'w').write(''.join(f"file '{p.replace(os.sep, '/')}'\n" for p in parts))
    p = os.path.join(D, f'ch9_animatic{SUF}.mp4')
    ff('-f', 'concat', '-safe', '0', '-i', lst, *ENC, '-c:a', 'aac', p)
    report.append((p, probe(p)))
    for q in parts + [lst]:
        os.remove(q)
for p, s in report:
    print(p, s.get('nb_read_frames'), 'frames', f"{s.get('width')}x{s.get('height')}", s.get('r_frame_rate'))
