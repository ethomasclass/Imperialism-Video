"""SET 2 / SET 3 batch tool (the lock is held per shot by set02.sh / set03.sh).
  python ep4/tools/set23_run.py stills set02 [round] [shots,comma]   the STILLS frames at 50 %, value check, contact sheet
  python ep4/tools/set23_run.py moves  set02 [shots,comma]           every frame at 50 %, 24 fps mp4, checked with ffprobe
  python ep4/tools/set23_run.py final  set02 [shots,comma]           every frame at 1920x1080, H.264 crf 15 (after main approves)
Resumable: frames already on disk are kept. It deletes nothing: it prints the frame folder that can go once the mp4 is checked."""
import glob, os, subprocess, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
os.chdir(ROOT)
job, setn, *rest = sys.argv[1:]
ED = {}
exec(open(f'ep4/blender/{setn}_edit.py', encoding='utf-8').read(), ED)
R = 'C:/15minhistory_renders/ep4'
env = dict(os.environ)


def sh(shot, mode, scale, outd, samples):
    env.update(OUTD=outd, SAMPLES=os.environ.get('SAMPLES', str(samples)))
    subprocess.run(['sh', f'ep4/tools/{setn}.sh', shot, mode, str(scale)], env=env)


if job == 'stills':
    rnd = rest[0] if rest else 'r1'
    shots = rest[1].split(',') if len(rest) > 1 else ED['ORDER']
    outd = f'tests/ep4_preview/{setn}/stills_{rnd}'
    for s in shots:
        sh(s, 'still', 50, outd, 32)
    subprocess.run([sys.executable, 'ep4/tools/set04_values.py', outd])
    os.makedirs(f'{R}/previews/{setn}', exist_ok=True)
    fs = sorted(glob.glob(outd + '/*.png'))
    subprocess.run([sys.executable, 'ep4/tools/set23_grid.py', f'{R}/previews/{setn}/{setn}_contact_{rnd}.jpg', '2', '960'] + fs)
else:
    fin = job == 'final'
    shots = rest[0].split(',') if rest else ED['ORDER']
    outd = f'{R}/renders/{setn}_final' if fin else f'tests/ep4_preview/{setn}/move'
    dst = f'{R}/finals' if fin else f'{R}/previews/{setn}'
    os.makedirs(dst, exist_ok=True)
    for s in shots:
        out = f'{dst}/{s}_1080.mp4' if fin else f'{dst}/{setn}_{s}.mp4'
        want = ED['SHOTS'][s]

        def count():
            if not os.path.exists(out):
                return 0
            r = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True)
            return int(r.stdout.strip() or 0)
        if fin and count() == want:
            print(s, 'final exists, skipped')
            continue
        sh(s, 'move', 100 if fin else 50, outd, 64 if fin else 24)
        have = len(glob.glob(f'{outd}/{s}/*.png'))
        if have != want:
            print(s, f'INCOMPLETE {have}/{want} frames, not encoded')
            continue
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '24', '-i', f'{outd}/{s}/%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '15' if fin else '19', out])
        print(s, f'mp4 {count()} / {want} frames', 'ok' if count() == want else 'BAD', '| frames can be deleted:', f'{outd}/{s}', flush=True)
