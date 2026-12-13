"""SET 1 rough animatic: the shot mp4s with handles trimmed, in edit order, then a 2 s slug for the EXPL route map.
A shot that is not rendered yet becomes a labelled slug of its body length.
  python ep4/blender/animatic_set01.py   -> C:/15minhistory_renders/ep4/previews/set01/set01_animatic.mp4"""
import os, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ED = {}
exec(open(os.path.join(HERE, 'set01_edit.py'), encoding='utf-8').read(), ED)
DST = 'C:/15minhistory_renders/ep4/previews/set01'
H, FPS = ED['H'], ED['FPS']
SUF = os.environ.get('SUF', '')                 # e.g. SUF=_r3 ANIM=set01_animatic_r3.mp4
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
    run(['-ss', f'{t0:.3f}', '-i', os.path.join(DST, f'set01_{shot}{SUF}.mp4'), '-t', f'{t1 - t0:.3f}', '-vf',
         f"scale=960:540,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='{shot}':fontcolor=yellow@0.6:fontsize=18:x=8:y=8", '-r', '24',
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', p])
    return p


i = 0
for item in ED['ANIMATIC']:
    i += 1
    if item[0] == 'slug':
        parts.append(slug(item[1], item[2], i))
        continue
    s = item[1]
    if not os.path.exists(os.path.join(DST, f'set01_{s}{SUF}.mp4')):
        parts.append(slug(ED['BODY'][s], f'{s} (not rendered)', i))
        continue
    b = ED['BODY'][s]
    parts.append(clip(s, H / FPS, H / FPS + b, i))
lst = os.path.join(tmp, 'list.txt')
open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
run(['-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(DST, os.environ.get('ANIM', 'set01_animatic.mp4'))])
print('animatic ->', os.path.join(DST, os.environ.get('ANIM', 'set01_animatic.mp4')))
