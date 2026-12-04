# Ep 3 ch 12: encode the shot previews and string the rough animatic (ffmpeg + Pillow). Never reads or writes D:.
#   python ep3/blender/animatic_ch12.py
#   CH12_FRAMES  frames root: <root>/<cam>/0000.png ... (allentown.py MODE=move, 50 %); default tests/ep3_preview/ch12
#   CH12_OUT     default C:/15minhistory_renders/ep3/previews/ch12
# Out: ch12_<cam>.mp4 for every shot (whole render, handles included; crackL at its 1056 x 1080 half-frame size, 50 %)
# and ch12_animatic.mp4: A1, A2, the desk (slug), A3 (its visible outer 960 px on the left of a 16:9 frame, the
# Balangiga half a dark panel on the right until ch 10 renders it), the parchment push (slug), S1; the narration under
# A1-A3 from the chapter wav (12.30-39.84 s), silence under the slugs after it and S1. Every mp4 is ffprobe'd.
import os, subprocess, json, shutil
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ED = {}
exec(open(os.path.join(HERE, 'ch12_edit.py'), encoding='utf-8').read(), ED)
FR = os.environ.get('CH12_FRAMES', os.path.join(ROOT, 'tests', 'ep3_preview', 'ch12'))
D = os.environ.get('CH12_OUT', 'C:/15minhistory_renders/ep3/previews/ch12')
WAV = 'C:/15minhistorystyle/projects/American_Imperialism/ep3/public/audio/ch12_he_has_we_have.wav'
for p_ in (D, FR):
    assert not os.path.abspath(p_).upper().startswith('D:'), 'D: is off limits'
os.makedirs(D, exist_ok=True)
FPS = ED['FPS']
ENC = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium']
W, H = 960, 540
TMP = os.path.join(FR, '_anim')
TAG = os.environ.get('CH12_TAG', '')                      # e.g. _r2


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                          'stream=nb_read_frames,width,height,r_frame_rate:format=duration', '-of', 'json', path], capture_output=True, text=True)
    j = json.loads(out.stdout)
    s = j['streams'][0]
    s['duration'] = j.get('format', {}).get('duration')
    return s


def font(sz):
    try:
        return ImageFont.truetype('arial.ttf', sz)
    except Exception:
        return ImageFont.load_default()


report = []
for cam, (t0, n, a, b) in ED['SHOTS'].items():
    d = os.path.join(FR, cam)
    if not all(os.path.exists(os.path.join(d, f'{f:04d}.png')) for f in range(n)):
        print('MISSING frames for', cam)
        continue
    p = os.path.join(D, f'ch12_{cam}{TAG}.mp4')
    ff('-framerate', str(FPS), '-i', os.path.join(d, '%04d.png'), '-frames:v', str(n), *ENC, p)
    report.append((p, probe(p)))

# the animatic: every frame composited to 960 x 540 in order, then one encode with the audio
if os.path.isdir(TMP):
    shutil.rmtree(TMP)
os.makedirs(TMP)
k = 0


def put(im):
    global k
    im.convert('RGB').save(os.path.join(TMP, f'{k:05d}.png'))
    k += 1


def slug(label, sub, secs, col):
    im = Image.new('RGB', (W, H), col)
    dr = ImageDraw.Draw(im)
    dr.text((40, 230), label, fill=(230, 222, 200), font=font(34))
    dr.text((40, 280), sub, fill=(200, 192, 170), font=font(18))
    for _ in range(int(round(secs * FPS))):
        put(im)


def shot(cam):
    a, b = ED['local_range'](cam)
    for f in range(a, b):
        im = Image.open(os.path.join(FR, cam, f'{f:04d}.png'))
        if cam == 'crackL':                                   # the visible outer 960 px (480 at 50 %) on the left
            vis = im.crop((0, 0, im.width * 960 // 1056, im.height)).resize((W // 2, H))
            c = Image.new('RGB', (W, H), (26, 29, 36))
            c.paste(vis, (0, 0))
            dr = ImageDraw.Draw(c)
            dr.text((W // 2 + 30, H // 2 - 10), 'Balangiga half (ch 10 CAM=crackR)', fill=(120, 126, 140), font=font(16))
            im = c
        elif im.size != (W, H):
            im = im.resize((W, H))
        put(im)


shot('door')
shot('lower')
slug('DESK', '"One was the State House bell ... Liberty Bell."  21.95-32.14 s', ED['DESK'][1] - ED['DESK'][0], (42, 36, 32))
shot('crackL')
slug('PARCHMENT PUSH', 'into the smoke veil', ED['PARCHMENT'], (154, 154, 148))
shot('samar12')
t_a = ED['SHOTS']['door'][2]
vo = (ED['g'](39.84) - ED['g'](t_a)) / FPS
p = os.path.join(D, f'ch12_animatic{TAG}.mp4')
ff('-framerate', str(FPS), '-i', os.path.join(TMP, '%05d.png'), '-ss', f'{t_a:.3f}', '-t', f'{vo:.3f}', '-i', WAV,
   '-filter_complex', '[1:a]apad[a]', '-map', '0:v', '-map', '[a]', '-frames:v', str(k), *ENC, '-c:a', 'aac', '-b:a', '160k', '-shortest', p)
report.append((p, probe(p)))
shutil.rmtree(TMP)
for p, s in report:
    print(p, s.get('nb_read_frames'), 'frames', f"{s.get('width')}x{s.get('height')}", s.get('r_frame_rate'), s.get('duration'), 's')
