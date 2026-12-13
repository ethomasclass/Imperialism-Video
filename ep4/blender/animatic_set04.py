"""SET 4/5 animatic: the shot mp4s with handles trimmed, in edit order, slugs for the 2D beats, and the recorded ch 5
narration laid under the shots it belongs to (silence under the wordless shots).
  ANIM=set04_animatic_r5.mp4 python ep4/blender/animatic_set04.py   -> C:/15minhistory_renders/ep4/previews/set04/
Each shot uses set04_<shot>_r5.mp4 if it exists, else the r4 clip."""
import os, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ED = {}
exec(open(os.path.join(HERE, 'set04_edit.py'), encoding='utf-8').read(), ED)
DST = 'C:/15minhistory_renders/ep4/previews/set04'
VO = 'C:/15minhistorystyle/projects/American_Imperialism/ep4/public/audio/ch05_the_ditch.wav'
H, FPS = ED['H'], ED['FPS']
FONT = "fontfile='C\\:/Windows/Fonts/arial.ttf'"


def run(a):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + a, check=True)


with tempfile.TemporaryDirectory() as tmp:
    def audio(span, sec, i):
        p = os.path.join(tmp, f'{i:02d}.wav')
        if span is None:
            run(['-f', 'lavfi', '-i', f'anullsrc=r=48000:cl=mono:d={sec:.4f}', p])
            return p
        a, b = span
        lead = max(0.0, -a)
        run(['-ss', f'{max(0.0, a):.4f}', '-t', f'{b - max(0.0, a):.4f}', '-i', VO, '-af',
             f'aresample=48000,adelay={int(lead * 1000)}:all=1,apad,atrim=0:{sec:.4f}', '-ac', '1', p])
        return p

    vids, auds, i, T = [], [], 0, 0.0
    for it in ED['ANIMATIC']:
        i += 1
        p = os.path.join(tmp, f'{i:02d}.mp4')
        if it[0] == 'slug':
            _, sec, label, span = it
            n = round(sec * FPS)
            run(['-f', 'lavfi', '-i', 'color=c=black:s=960x540:r=24', '-vf',
                 f"drawtext={FONT}:text='{label.replace(':', '')}':fontcolor=white@0.7:fontsize=26:x=(w-text_w)/2:y=(h-text_h)/2",
                 '-frames:v', str(n), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', p])
            name = label
        else:
            name, span = it[1], it[2]
            n = round((it[3] if len(it) > 3 else ED['BODY'][name]) * FPS)
            src = os.path.join(DST, f'set04_{name}_r5.mp4')
            if not os.path.exists(src):
                src = os.path.join(DST, f'set04_{name}.mp4')
            run(['-i', src, '-vf', f"trim=start_frame={H}:end_frame={H + n},setpts=PTS-STARTPTS,scale=960:540,"
                 f"drawtext={FONT}:text='{name}':fontcolor=yellow@0.6:fontsize=18:x=8:y=8", '-r', '24', '-c:v', 'libx264',
                 '-pix_fmt', 'yuv420p', p])
        print(f'{T:6.2f}  {n / FPS:5.2f} s  {name}  ch5 {span}')
        T += n / FPS
        vids.append(p)
        auds.append(audio(span, n / FPS, i))
    for nm, fs in (('v', vids), ('a', auds)):
        with open(os.path.join(tmp, nm + '.txt'), 'w') as fh:
            fh.write(''.join(f"file '{p}'\n" for p in fs))
    out = os.path.join(DST, os.environ.get('ANIM', 'set04_animatic_r5.mp4'))
    run(['-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'v.txt'), '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'a.txt'),
         '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', out])
print('animatic ->', out, f'{T:.2f} s')
