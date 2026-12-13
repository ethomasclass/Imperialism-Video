"""SET 11 rough animatic: the shot mp4s with handles trimmed, in edit order, with the slugs (2.5 s black before s11_01,
4 s Wilson quote before s11_14, 3 s ch 10 DESK + parchment before s11_16). s11_14 = s11_10's held tail (its last 2.5 s
of body), cut in after the Wilson slug.
  python ep4/blender/animatic_set11.py   -> C:/15minhistory_renders/ep4/previews/set11/set11_animatic.mp4"""
import os, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ED = {}
exec(open(os.path.join(HERE, 'set11_edit.py'), encoding='utf-8').read(), ED)
DST = 'C:/15minhistory_renders/ep4/previews/set11'
H, FPS = ED['H'], ED['FPS']
tmp = tempfile.mkdtemp()
parts = []


def run(a):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + a, check=True)


def slug(sec, label, i):
    p = os.path.join(tmp, f'{i:02d}_slug.mp4')
    txt = label.replace(':', '')
    run(['-f', 'lavfi', '-i', f'color=c=black:s=960x540:r=24:d={sec}', '-vf',
         f"drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='{txt}':fontcolor=white@0.7:fontsize=26:x=(w-text_w)/2:y=(h-text_h)/2",
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', p])
    return p


def clip(shot, t0, t1, i):
    p = os.path.join(tmp, f'{i:02d}_{shot}.mp4')
    run(['-ss', f'{t0:.3f}', '-i', os.path.join(DST, f'set11_{shot}.mp4'), '-t', f'{t1 - t0:.3f}', '-vf',
         f"scale=960:540,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='{shot}':fontcolor=yellow@0.6:fontsize=18:x=8:y=8", '-r', '24',
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', p])
    return p


i = 0
for item in ED['ANIMATIC']:
    i += 1
    if item[0] == 'slug':
        parts.append(slug(item[1], item[2], i))
        if 'WILSON' in item[2]:              # s11_14: the held tail of s11_10
            i += 1
            b = ED['BODY']['s11_10']
            parts.append(clip('s11_10', (H + (b - 2.5) * FPS) / FPS, (H + b * FPS) / FPS, i))
        continue
    s = item[1]
    if not os.path.exists(os.path.join(DST, f'set11_{s}.mp4')):
        parts.append(slug(ED['BODY'][s], f'{s} (not rendered)', i))
        continue
    b = ED['BODY'][s] - (2.5 if s == 's11_10' else 0)
    parts.append(clip(s, H / FPS, H / FPS + b, i))
lst = os.path.join(tmp, 'list.txt')
open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
run(['-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(DST, os.environ.get('ANIM', 'set11_animatic.mp4'))])
print('animatic ->', os.path.join(DST, os.environ.get('ANIM', 'set11_animatic.mp4')))
