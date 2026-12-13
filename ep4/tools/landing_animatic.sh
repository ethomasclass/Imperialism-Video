#!/bin/sh
# the shot bodies (handles off) joined in order over the recorded narration.  sh ep4/tools/landing_animatic.sh <set07|set08|set10>
cd "$(dirname "$0")/../.."
S=$1; D=C:/15minhistory_renders/ep4/previews/$S
python - "$S" "$D" <<'P'
import sys, subprocess, os
sys.path.insert(0, 'ep4/blender'); sys.dont_write_bytecode = True
s, d = sys.argv[1:]
ed = __import__(s + '_edit')
# (chapter audio, {shot: (chapter time of cut-in, seconds used, voice on?)})
T = {'set07': ('ch07_dollars', {'s07_01': (42.12, 2.88, 1), 's07_02': (45.00, 3.8, 1), 's07_03': (48.80, 6.0, 1)}),
     'set08': ('ch08_morals', {'s08_01': (16.0, 4.0, 0), 's08_02': (43.00, 5.0, 1), 's08_03': (48.45, 6.2, 1)}),
     'set10': ('ch09_haiti', {'s10_01': (15.12, 5.5, 1), 's10_02': (20.62, 5.8, 1)})}[s]
aud = [p for p in (f'C:/15minhistorystyle/projects/American_Imperialism/ep4/public/audio/{T[0]}.wav',) if os.path.exists(p)]
print('audio', aud)
inp, fl, n = [], '', 0
F = "fontfile='C\\:/Windows/Fonts/arialbd.ttf':fontcolor=white:box=1:boxcolor=0x203040@0.85:boxborderw=10:fontsize=24"
SLUG = {'s07_03': ('[LOWER THIRD] Maj. Smedley Butler', 'x=60:y=h-110'), 's08_01': ('[CAPTION] SIX MONTHS LATER', 'x=w-tw-50:y=44'),
        's08_03': ('[COUNTERS] 17 / 150+', 'x=60:y=60')}                       # placeholders for the 2D overlays
for k in ed.ORDER:
    b = int(round(T[1][k][1] * 24))
    inp += ['-i', f'{d}/{k}.mp4']
    fl += f'[{n}:v]trim=start_frame=24:end_frame={24 + b},setpts=PTS-STARTPTS' + (f",drawtext={F}:text='{SLUG[k][0]}':{SLUG[k][1]}" if k in SLUG else '') + f'[v{n}];'
    n += 1
if aud:
    inp += ['-i', aud[0]]
    fl += f'[{n}:a]asplit={n}' + ''.join(f'[s{i}]' for i in range(n)) + ';'
    for i, k in enumerate(ed.ORDER):
        t, L, on = T[1][k]
        fl += f'[s{i}]atrim={t}:{t + L},asetpts=PTS-STARTPTS,volume={on}[a{i}];'
    fl += ''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a]'
else:
    fl += ''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[v]'
cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + inp + ['-filter_complex', fl, '-map', '[v]'] + (['-map', '[a]', '-c:a', 'aac'] if aud else []) + ['-r', '24', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', f'{d}/{s}_animatic.mp4']
subprocess.check_call(cmd)
out = subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', f'{d}/{s}_animatic.mp4']).decode().strip()
print(s, 'animatic frames', out, 'want', sum(int(round(T[1][k][1] * 24)) for k in ed.ORDER))
P
