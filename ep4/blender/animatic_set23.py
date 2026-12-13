"""SET 2 / SET 3 animatic: the preview mp4s with handles trimmed, in edit order, over the recorded narration.
  python ep4/blender/animatic_set23.py set02|set03  -> C:/15minhistory_renders/ep4/previews/<set>/<set>_animatic.mp4"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
setn = sys.argv[1]
ED = {}
exec(open(os.path.join(HERE, setn + '_edit.py'), encoding='utf-8').read(), ED)
DST = f'C:/15minhistory_renders/ep4/previews/{setn}'
AUD = 'C:/15minhistorystyle/projects/American_Imperialism/ep4/public/audio/'
wav, a0 = AUD + ED['AUDIO'][0], ED['AUDIO'][1]
dur = ED['AUDIO'][2]                                      # narration seconds; after that the hold is silent
args, flt = [], ''
for i, s in enumerate(ED['ORDER']):
    args += ['-ss', f"{ED['H'] / ED['FPS']:.3f}", '-t', f"{ED['BODY'][s]:.3f}", '-i', f'{DST}/{setn}_{s}.mp4']
    flt += f'[{i}:v]fps=24,setpts=PTS-STARTPTS[v{i}];'
n = len(ED['ORDER'])
flt += ''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[v];[{n}:a]apad[a]'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + args + ['-ss', f'{a0:.3f}', '-t', f'{dur:.3f}', '-i', wav, '-filter_complex', flt, '-map', '[v]', '-map', '[a]',
               '-t', f"{sum(ED['BODY'].values()):.3f}", '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', f'{DST}/{setn}_animatic.mp4'], check=True)
print(f'{DST}/{setn}_animatic.mp4')
