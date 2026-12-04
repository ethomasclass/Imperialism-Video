# Ep 3 ch 6-7: encode the shot previews and string the rough animatic (ffmpeg). Never reads or writes D:.
#   python ep3/blender/animatic_ch67.py
#   CH67_FRAMES  frames root: <root>/<cam>/0000.png ... (ch67.py MODE=move, 50 %); default tests/ep3_preview/ch67
#   CH67_OUT     default C:/15minhistory_renders/ep3/previews/ch67
# Out: ch67_<cam>_r2.mp4 (round 2; CH67_SUFFIX) for every shot rendered (whole clip, handles included) and ch67_animatic.mp4 in shot order:
# B1, B2 (to the cut on "including"), a 2 s slug (the DESK), S1 (S1+S2), a 1 s slug (logo), S3 (S3+S4 to the black and
# 1.6 s of black for TWO DAYS EARLIER), N1, N2, N3, N4 (to the cut 8 frames after the flash), N5 (N5+N6), each trimmed of
# its 1 s handles. Each mp4 is checked with ffprobe (frame count) before it is reported.
import os, subprocess, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ED = {}
exec(open(os.path.join(HERE, 'ch67_edit.py'), encoding='utf-8').read(), ED)
FR = os.environ.get('CH67_FRAMES', os.path.join(ROOT, 'tests', 'ep3_preview', 'ch67'))
D = os.environ.get('CH67_OUT', 'C:/15minhistory_renders/ep3/previews/ch67')
assert not os.path.abspath(D).upper().startswith('D:') and not os.path.abspath(FR).upper().startswith('D:'), 'D: is off limits'
os.makedirs(D, exist_ok=True)
FPS, H = ED['FPS'], int(ED['HANDLE'] * ED['FPS'])
ENC = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium']
CAMS = ('b1', 'b2', 's1', 's3', 'n1', 'n2', 'n3', 'n4', 'n5')
SUF = os.environ.get('CH67_SUFFIX', '_r2')                    # round 2: never overwrite round 1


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


def slug(name, secs, col):
    p = os.path.join(D, f'_a_{name}.mp4')
    ff('-f', 'lavfi', '-i', f'color=c={col}:s=960x540:r={FPS}', '-frames:v', str(int(secs * FPS)), *ENC, p)
    return p


report = []
for cam in CAMS:
    if have(cam):
        p = clip(cam, 0, ED['SHOTS'][cam], os.path.join(D, f'ch67_{cam}{SUF}.mp4'))
        report.append((p, probe(p)))
B = ED['BEATS']
ends = {c: ED['SHOTS'][c] - H for c in CAMS}                   # round 2: every live span is timed from the words
FALLBACK = os.environ.get('CH67_FALLBACK')                    # e.g. _r2: an unchanged shot is cut from that mp4
parts = []
for cam in CAMS:
    if not have(cam):
        src = os.path.join(D, f'ch67_{cam}{FALLBACK}.mp4') if FALLBACK else None
        if not (src and os.path.exists(src)):
            continue
        q = os.path.join(D, f'_a_{cam}.mp4')
        ff('-i', src, '-vf', f'select=between(n\,{H}\,{ends[cam] - 1}),setpts=N/{FPS}/TB', '-r', str(FPS), *ENC, q)
        parts.append(q)
    else:
        parts.append(clip(cam, H, ends[cam], os.path.join(D, f'_a_{cam}.mp4')))
    if cam == 'b2':
        parts.append(slug('desk', 2.0, '0x2a2420'))
    if cam == 's1':
        parts.append(slug('logo', 1.0, '0x101010'))
if parts:
    lst = os.path.join(D, '_list.txt')
    open(lst, 'w').write(''.join(f"file '{p.replace(os.sep, '/')}'\n" for p in parts))
    p = os.path.join(D, f'ch67_animatic{SUF}.mp4')
    ff('-f', 'concat', '-safe', '0', '-i', lst, *ENC, p)
    report.append((p, probe(p)))
    for q in parts + [lst]:
        os.remove(q)
for p, s in report:
    print(p, s.get('nb_read_frames'), 'frames', f"{s.get('width')}x{s.get('height')}", s.get('r_frame_rate'))
