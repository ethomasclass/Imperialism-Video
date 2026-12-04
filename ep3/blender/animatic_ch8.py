# Ep 3 ch 8: encode the shot previews and lay the rough animatic against the chapter WAV (ffmpeg + Pillow). Never
# reads or writes D:.
#   python ep3/blender/animatic_ch8.py
#   CH8_FRAMES  frames root: <root>/<shot>/0000.png ... (50 %); default tests/ep3_preview/ch8 (BV frames in <root>/bv)
#   CH8_OUT     default C:/15minhistory_renders/ep3/previews/ch8
# Out: ch8_<shot>.mp4 for every shot rendered (whole clip, handles included; bv = BV 0-540, B1 and B2 joined at the cut
# with the 4-frame flash-dissolve) and ch8_animatic.mp4: the EDL of ch8_edit.py, the chapter audio with the 2.5 s breath
# before "The American answer" and silent gaps for the seven testimony lines; DESK / EXPL / open / reply / logo are
# labelled slugs. Each mp4 is checked with ffprobe before it is reported.
import os, subprocess, json, shutil
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ED = {}
exec(open(os.path.join(HERE, 'ch8_edit.py'), encoding='utf-8').read(), ED)
FR = os.environ.get('CH8_FRAMES', os.path.join(ROOT, 'tests', 'ep3_preview', 'ch8'))
D = os.environ.get('CH8_OUT', 'C:/15minhistory_renders/ep3/previews/ch8')
WAV = 'C:/15minhistorystyle/projects/American_Imperialism/ep3/public/audio/ch08_the_war_nobody_named.wav'
for p_ in (D, FR):
    assert not os.path.abspath(p_).upper().startswith('D:'), 'D: is off limits'
os.makedirs(D, exist_ok=True)
FPS = ED['FPS']
ENC = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium']
TMP = os.path.join(FR, '_anim_tmp')
SUF = os.environ.get('CH8_SUFFIX', '_r2')                     # round 2: never overwrite round 1
os.makedirs(TMP, exist_ok=True)


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                          'stream=nb_read_frames,width,height,r_frame_rate', '-of', 'json', path], capture_output=True, text=True)
    return json.loads(out.stdout)['streams'][0]


def have(shot, a=0, b=None):
    d = os.path.join(FR, shot)
    b = ED['SHOTS'][shot] if b is None else b
    return os.path.isdir(d) and all(os.path.exists(os.path.join(d, f'{f:04d}.png')) for f in range(a, b))


def clip(shot, a, b, out):
    ff('-framerate', str(FPS), '-start_number', str(a), '-i', os.path.join(FR, shot, '%04d.png'), '-frames:v', str(b - a), *ENC, out)
    return out


def flash_frames():
    """the 4-frame flash-dissolve at BV 192: B1 -> a warm-white flash -> B2"""
    c = ED['BV_CUT']
    d = os.path.join(TMP, 'flash')
    os.makedirs(d, exist_ok=True)
    for i in range(ED['FLASH']):
        f = c - 2 + i
        a = Image.open(os.path.join(FR, 'bv', f'{f:04d}.png')).convert('RGB')
        b = Image.open(os.path.join(FR, 'bv2', f'{f:04d}.png')).convert('RGB')
        u = (i + 0.5) / ED['FLASH']
        m = Image.blend(a, b, u)
        lift = 1.0 + 0.55 * (1 - abs(2 * u - 1))
        m = ImageEnhance.Brightness(m).enhance(lift)
        m.save(os.path.join(d, f'{i:04d}.png'))
    return d


def slug(name, secs):
    p = os.path.join(TMP, f'slug_{len(os.listdir(TMP))}.mp4')
    im = Image.new('RGB', (960, 540), (34, 31, 28) if name.startswith('DESK') else (20, 20, 22))
    dr = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype('arial.ttf', 28)
    except Exception:
        font = ImageFont.load_default()
    dr.text((40, 250), name, fill=(220, 210, 190), font=font)
    png = p.replace('.mp4', '.png')
    im.save(png)
    ff('-loop', '1', '-framerate', str(FPS), '-i', png, '-frames:v', str(int(round(secs * FPS))), *ENC, p)
    return p


report = []
# ---- the whole clips
for shot in ('a1', 'a2', 'b3', 'c1', 'c1b', 'c2', 'c3'):
    if have(shot):
        p = clip(shot, 0, ED['SHOTS'][shot], os.path.join(D, f'ch8_{shot}{SUF}.mp4'))
        report.append((p, probe(p)))
B1a, B1b = ED['BV_B1']
B2a, B2b = ED['BV_B2']
bv_ok = have('bv', B1a, B1b + 1) and have('bv2', B2a, B2b + 1)
if bv_ok:
    c = ED['BV_CUT']
    fl = flash_frames()
    parts = [clip('bv', 0, c - 2, os.path.join(TMP, 'bv_a.mp4'))]
    ff('-framerate', str(FPS), '-i', os.path.join(fl, '%04d.png'), *ENC, os.path.join(TMP, 'bv_f.mp4'))
    parts.append(os.path.join(TMP, 'bv_f.mp4'))
    parts.append(clip('bv2', c + 2, B2b + 1, os.path.join(TMP, 'bv_b.mp4')))
    lst = os.path.join(TMP, 'bv.txt')
    open(lst, 'w').write(''.join(f"file '{q.replace(os.sep, '/')}'\n" for q in parts))
    p = os.path.join(D, f'ch8_bv{SUF}.mp4')
    ff('-f', 'concat', '-safe', '0', '-i', lst, *ENC, p)
    report.append((p, probe(p)))

# ---- the animatic: walk the EDL, cutting picture and building the audio track
cursor = {}
vparts, aparts = [], []
t_edit = 0.0
for pic, kind, span in ED['edl']():
    dur = span if kind == 'gap' else span[1] - span[0]
    nfr = int(round(dur * FPS))
    if kind == 'audio':
        aparts.append(('a', span[0], span[1]))
    else:
        aparts.append(('s', dur))
    shot = pic
    if shot in ED['SHOTS'] and shot != 'bv' and have(shot):
        if shot not in cursor:
            cursor[shot] = ED['HANDLE'] if kind == 'gap' else int(round(ED['HANDLE'] + (span[0] - ED['IN'][shot]) * FPS))
        a = cursor[shot]
        b = min(ED['SHOTS'][shot], a + nfr)
        vparts.append(clip(shot, a, b, os.path.join(TMP, f'p{len(vparts):03d}.mp4')))
        if b - a < nfr:
            vparts.append(slug(f'({shot} short)', (nfr - (b - a)) / FPS))
        cursor[shot] = b
    elif shot == 'bv' and bv_ok:
        c = ED['BV_CUT']
        if 'bv' not in cursor:                                # B1 from (cut - live - breath), through the flash, into B2
            cursor['bv'] = int(round(c - (ED['BURN_T'] - ED['BREATH_AT']) * FPS - ED['BREATH'] * FPS))
        a = cursor['bv']
        b = a + nfr
        segs = []
        if a < c - 2:
            segs.append(('bv', a, min(b, c - 2)))
        if b > c - 2 and a < c + 2:
            segs.append(('flash', max(a, c - 2) - (c - 2), min(b, c + 2) - (c - 2)))
        if b > c + 2:
            segs.append(('bv2', max(a, c + 2), b))
        for src, x, y in segs:
            if src == 'flash':
                ff('-framerate', str(FPS), '-start_number', str(x), '-i', os.path.join(TMP, 'flash', '%04d.png'), '-frames:v', str(y - x), *ENC,
                   os.path.join(TMP, f'p{len(vparts):03d}.mp4'))
                vparts.append(os.path.join(TMP, f'p{len(vparts):03d}.mp4'))
            else:
                vparts.append(clip(src, x, y, os.path.join(TMP, f'p{len(vparts):03d}.mp4')))
        cursor['bv'] = b
    else:
        vparts.append(slug(pic if shot not in ED['SHOTS'] else f'({shot} not rendered)', dur))
    t_edit += dur
lst = os.path.join(TMP, 'anim.txt')
open(lst, 'w').write(''.join(f"file '{q.replace(os.sep, '/')}'\n" for q in vparts))
vid = os.path.join(TMP, 'anim_v.mp4')
ff('-f', 'concat', '-safe', '0', '-i', lst, *ENC, vid)
# audio: the chapter WAV cut into its spans with the silences opened between them
fc, ins = [], []
for i, part in enumerate(aparts):
    if part[0] == 'a':
        fc.append(f'[0:a]atrim={part[1]:.3f}:{part[2]:.3f},asetpts=PTS-STARTPTS[s{i}]')
    else:
        fc.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{part[1]:.3f},asetpts=PTS-STARTPTS[s{i}]')
    ins.append(f'[s{i}]')
fc.append(f"{''.join(ins)}concat=n={len(ins)}:v=0:a=1[aout]")
aud = os.path.join(TMP, 'anim_a.wav')
ff('-i', WAV, '-filter_complex', ';'.join(fc), '-map', '[aout]', '-ar', '48000', '-ac', '2', aud)
p = os.path.join(D, f'ch8_animatic{SUF}.mp4')
ff('-i', vid, '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', p)
report.append((p, probe(p)))
shutil.rmtree(TMP, ignore_errors=True)
for p, s in report:
    print(p, s.get('nb_read_frames'), 'frames', f"{s.get('width')}x{s.get('height')}", s.get('r_frame_rate'))
print('animatic edit length', round(t_edit, 2), 's')
