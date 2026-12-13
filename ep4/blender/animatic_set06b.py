"""Rough animatic for SET 6b or SET 9: the shot mp4s with their handles trimmed, in edit order; a transition listed in
the edit file's DISSOLVE (frames) is built in between the last two shots (s6b_03 -> s6b_04). Unrendered shots become slugs.
  python ep4/blender/animatic_set06b.py [set06b|set09]   -> C:/15minhistory_renders/ep4/previews/<set>/<set>_animatic.mp4"""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
S = sys.argv[1] if len(sys.argv) > 1 else 'set06b'
ED = {}
exec(open(os.path.join(HERE, S + '_edit.py'), encoding='utf-8').read(), ED)
DST = 'C:/15minhistory_renders/ep4/previews/' + S
H, FPS = ED['H'], ED['FPS']
SUF = os.environ.get('SUF', '')
DIS = ED.get('DISSOLVE', 0)
tmp = tempfile.mkdtemp()
FONT = "fontfile='C\\:/Windows/Fonts/arial.ttf'"


def run(a):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + a, check=True)


order = [it[1] for it in ED['ANIMATIC'] if it[0] == 'shot']
parts = []
for i, s in enumerate(order):
    p = os.path.join(tmp, f'{i:02d}_{s}.mp4')
    src = os.path.join(DST, f'{S}_{s}{SUF}.mp4')
    b = ED['BODY'][s]
    last, pen = i == len(order) - 1, i == len(order) - 2
    t0 = H / FPS - (DIS / 2 / FPS if (last and DIS) else 0)          # the dissolve eats half of itself from each handle
    dur = b + (DIS / 2 / FPS if (pen and DIS) else 0) + (DIS / 2 / FPS if (last and DIS) else 0)
    if not os.path.exists(src):
        run(['-f', 'lavfi', '-i', f'color=c=black:s=960x540:r=24:d={dur}', '-vf',
             f"drawtext={FONT}:text='{s} (not rendered)':fontcolor=white@0.7:fontsize=26:x=(w-text_w)/2:y=(h-text_h)/2", '-c:v', 'libx264', '-pix_fmt', 'yuv420p', p])
    else:
        run(['-ss', f'{t0:.3f}', '-i', src, '-t', f'{dur:.3f}', '-vf',
             f"scale=960:540,drawtext={FONT}:text='{s}':fontcolor=yellow@0.6:fontsize=18:x=8:y=8", '-r', '24', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', p])
    parts.append((p, dur))
out = os.path.join(DST, os.environ.get('ANIM', f'{S}_animatic{SUF}.mp4'))
if DIS and len(parts) >= 2:
    head = parts[:-2]
    a, b = parts[-2], parts[-1]
    x = os.path.join(tmp, 'xfade.mp4')
    run(['-i', a[0], '-i', b[0], '-filter_complex', f'[0:v][1:v]xfade=transition=fade:duration={DIS / FPS:.3f}:offset={a[1] - DIS / FPS:.3f}[v]', '-map', '[v]',
         '-r', '24', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', x])
    parts = head + [(x, 0)]
lst = os.path.join(tmp, 'list.txt')
open(lst, 'w').write(''.join(f"file '{p}'\n" for p, _ in parts))
run(['-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out])
print('animatic ->', out)
