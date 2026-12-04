# Ep 3 ch 10-11: encode the shot previews and the rough animatics (ffmpeg + Pillow). Never reads or writes D:.
#   python ep3/blender/animatic_ch1011.py
#   CH1011_FRAMES  frames root (<root>/<cam>/0000.png ..., MODE=move at 50 %); default tests/ep3_preview/ch1011
#   CH1011_OUT     default C:/15minhistory_renders/ep3/previews/ch1011;  CH1011_TAG e.g. _r2
# Out: ch1011_<cam>.mp4 per shot (whole render, handles included), crackR at its 528 x 540 half size, and
# ch10_animatic.mp4 / ch11_animatic.mp4 (the cut frames in order with the chapter's narration), plus crack_mirror.mp4
# (ch 12's crackL beside crackR, if the ch 12 frames exist). Every mp4 is ffprobe'd.
import os, subprocess, json, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ED = {}
exec(open(os.path.join(HERE, 'ch1011_edit.py'), encoding='utf-8').read(), ED)
FR = os.environ.get('CH1011_FRAMES', os.path.join(ROOT, 'tests', 'ep3_preview', 'ch1011'))
D = os.environ.get('CH1011_OUT', 'C:/15minhistory_renders/ep3/previews/ch1011')
TAG = os.environ.get('CH1011_TAG', '')
for p_ in (D, FR):
    assert not os.path.abspath(p_).upper().startswith('D:'), 'D: is off limits'
os.makedirs(D, exist_ok=True)
FPS, HD = ED['FPS'], ED['HD']
ENC = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium']
W, H = 960, 540


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                          'stream=nb_read_frames,width,height,r_frame_rate:format=duration', '-of', 'json', path], capture_output=True, text=True)
    j = json.loads(out.stdout)
    s = j['streams'][0]
    s['duration'] = j.get('format', {}).get('duration')
    return s


report = []
shots = [(e[2], e[5] + 2 * HD) for e in ED['EDIT'] if e[2]] + [ED['CRACK']]
for cam, n in shots:
    d = os.path.join(FR, cam)
    if not all(os.path.exists(os.path.join(d, f'{f:04d}.png')) for f in range(n)):
        print('MISSING frames for', cam)
        continue
    p = os.path.join(D, f'ch1011_{cam}{TAG}.mp4')
    ff('-framerate', str(FPS), '-i', os.path.join(d, '%04d.png'), '-frames:v', str(n), '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', *ENC, p)
    report.append((p, probe(p)))

for ch in (10, 11):
    tmp = os.path.join(FR, f'_anim{ch}')
    if os.path.isdir(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    k = 0
    t_first = None
    ok = True
    for nm, c_, cam, a, b, n in ED['EDIT']:
        if c_ != ch:
            continue
        t_first = a if t_first is None else t_first
        for i in range(n):
            if cam is None:
                im = Image.new('RGB', (W, H), (0, 0, 0))
            else:
                src = os.path.join(FR, cam, f'{HD + i:04d}.png')
                if not os.path.exists(src):
                    ok = False
                    im = Image.new('RGB', (W, H), (40, 0, 0))
                else:
                    im = Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS)
            im.save(os.path.join(tmp, f'{k:05d}.png'))
            k += 1
    p = os.path.join(D, f'ch{ch}_animatic{TAG}.mp4')
    ff('-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.png'), '-ss', f'{t_first:.3f}', '-i', ED['WAV'][ch], '-t', f'{k / FPS:.3f}',
       '-map', '0:v', '-map', '1:a', *ENC, '-c:a', 'aac', '-b:a', '160k', p)
    report.append((p, probe(p)))
    shutil.rmtree(tmp)
    if not ok:
        print('ch', ch, 'animatic has missing frames (dark red)')
# the crack: crackL (ch 12) | crackR side by side, visible halves (outer 960 px of each)
cl = os.path.join(ROOT, 'tests', 'ep3_preview', 'ch12', 'crackL')
cr = os.path.join(FR, 'crackR')
if os.path.isdir(cl) and os.path.isdir(cr):
    tmp = os.path.join(FR, '_crack')
    os.makedirs(tmp, exist_ok=True)
    for f in range(245):
        a_ = Image.open(os.path.join(cl, f'{f:04d}.png')).convert('RGB')
        b_ = Image.open(os.path.join(cr, f'{f:04d}.png')).convert('RGB')
        w, h = a_.size
        v = int(w * 960 / 1056)
        out = Image.new('RGB', (2 * v, h))
        out.paste(a_.crop((0, 0, v, h)), (0, 0))
        out.paste(b_.crop((w - v, 0, w, h)), (v, 0))
        out.save(os.path.join(tmp, f'{f:04d}.png'))
    p = os.path.join(D, f'crack_mirror{TAG}.mp4')
    ff('-framerate', str(FPS), '-i', os.path.join(tmp, '%04d.png'), *ENC, p)
    report.append((p, probe(p)))
    shutil.rmtree(tmp)
for p, s in report:
    print('OUT', p, s)
