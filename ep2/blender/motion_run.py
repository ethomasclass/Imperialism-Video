"""Queue the Ep 2 motion clips: one Blender at a time (waits while any blender.exe runs), then encode and contact sheet.
  python motion_run.py <set> <shot> [<shot> ...]        shot names as in JOBS; env TEST=frames,... renders only those
"""
import os, subprocess, sys, time, json, glob
from PIL import Image, ImageDraw

REPO = 'C:/Imperialism-Video/.claude/worktrees/american-imperialism-ep2-6731ee'
BL = 'C:/Users/ellis/Downloads/blender-4.1.1-windows-x64/blender-4.1.1-windows-x64/blender.exe'
FR = 'D:/15minhistory_renders/projects/American_Imperialism/ep2/motion_frames'
JOBS = {
    'countryside': {  # shot: (CAM, seconds, extra env)
        'surround_ring': ('ring', 8.5, {}), 'tent_close': ('close', 6.5, {}), 'tent_desk': ('desk', 15.5, {}),
        'burning_road': ('road', 8.5, {}), 'burning_far': ('far', 6.0, {}), 'town_wire': ('wire', 11.5, {}),
        'town_high': ('high', 6.0, {}), 'town_tower': ('tower', 9.5, {}),
    },
    'hills': {
        'ridge_morning': ('ridge', 8.0, {}), 'beach_morning': ('beach', 6.5, {}), 'road_noon': ('road', 6.0, {}),
        'climb_noon': ('climb', 8.5, {}), 'ward_rain': ('ward', 8.0, {}), 'cots_rain': ('cots', 6.0, {}),
    },
    'santiago': {
        'gate_noon': ('gate', 12.2, {}), 'wide_noon': ('wide', 8.6, {}), 'reverse_noon': ('reverse', 7.6, {}),
        'wide_afternoon': ('wide', 11.8, {'LOOK': 'afternoon'}), 'profile_noon': ('profile', 11.4, {}),
        'wide_evening': ('wide', 8.7, {'LOOK': 'evening'}), 'high_noon': ('high', 11.6, {}),
    },
    'parkrow': {
        'dome': ('dome', 6.0, {}), 'tiltdown': ('tiltdown', 9.0, {}), 'run': ('run', 9.0, {}), 'bulletin': ('bulletin', 7.0, {}),
        'row': ('row', 8.0, {}), 'frontpage': ('frontpage', 9.0, {}), 'rally': ('rally', 6.0, {}),
    },
}


def blender_running():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq blender.exe', '/NH'], capture_output=True, text=True).stdout
    return 'blender.exe' in out.lower()


def wait_free():
    n = 0
    while blender_running():
        if n % 10 == 0:
            print(time.strftime('%H:%M:%S'), 'waiting: another blender.exe is running', flush=True)
        n += 1
        time.sleep(30)
    time.sleep(2)
    while blender_running():                     # (someone else may have grabbed it in the gap)
        time.sleep(30)


def render(setn, shot):
    cam, sec, extra = JOBS[setn][shot]
    out = f'{FR}/{setn}/{shot}'
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, CARDS='1', CAM=cam, SEC=str(sec), PYTHONIOENCODING='utf-8', **extra)
    if os.environ.get('TEST'):
        env['FRAMES'] = os.environ['TEST']
    log = os.path.join(REPO, 'tests', 'ep2_preview', setn, 'motion', f'_log_{shot}.txt')
    os.makedirs(os.path.dirname(log), exist_ok=True)
    wait_free()
    t = time.time()
    print(time.strftime('%H:%M:%S'), 'render', setn, shot, cam, sec, 's', flush=True)
    with open(log, 'w', encoding='utf-8') as fh:
        r = subprocess.run([BL, '-b', '--python', f'{REPO}/render/utf8.py', '--python', f'{REPO}/render/cards_hook.py',
                            '--python', f'{REPO}/ep2/blender/{setn}.py', '--', out, '50'], env=env, cwd=REPO, stdout=fh, stderr=subprocess.STDOUT)
    print(time.strftime('%H:%M:%S'), 'done', shot, 'rc', r.returncode, round((time.time() - t) / 60, 1), 'min', flush=True)
    return out, cam, sec


def frames_dir(out, cam):
    d = os.path.join(out, cam)
    return d if os.path.isdir(d) else out


def encode(setn, shot, out, cam, sec):
    d = frames_dir(out, cam)
    pngs = sorted(glob.glob(os.path.join(d, '[0-9][0-9][0-9][0-9].png')))
    if not pngs:
        print('no frames for', shot)
        return
    mp4 = os.path.join(REPO, 'tests', 'ep2_preview', setn, 'motion', f'{shot}.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', os.path.join(d, '%04d.png'), '-c:v', 'libx264', '-crf', '18',
                    '-preset', 'medium', '-pix_fmt', 'yuv420p', mp4], check=True)
    contact(setn, shot, pngs)
    print('wrote', mp4, len(pngs), 'frames', flush=True)


def contact(setn, shot, pngs, n=12):
    pick = [pngs[round(i * (len(pngs) - 1) / (n - 1))] for i in range(n)] if len(pngs) >= n else pngs
    W, H = 480, 270
    sheet = Image.new('RGB', (W * 4, (H + 18) * ((len(pick) + 3) // 4)), (20, 20, 20))
    dr = ImageDraw.Draw(sheet)
    for i, p in enumerate(pick):
        im = Image.open(p).convert('RGB').resize((W, H))
        x, y = (i % 4) * W, (i // 4) * (H + 18)
        sheet.paste(im, (x, y + 18))
        dr.text((x + 4, y + 3), f'{shot} f{int(os.path.basename(p)[:4])}', fill=(220, 220, 220))
    sheet.save(os.path.join(REPO, 'tests', 'ep2_preview', setn, 'motion', f'_contact_{shot}.jpg'), quality=88)


if __name__ == '__main__':
    setn = sys.argv[1]
    shots = sys.argv[2:] or list(JOBS[setn])
    for shot in shots:
        out, cam, sec = render(setn, shot)
        if not os.environ.get('TEST'):
            encode(setn, shot, out, cam, sec)
        else:
            d = frames_dir(out, cam)
            contact(setn, shot + '_TEST', sorted(glob.glob(os.path.join(d, '[0-9][0-9][0-9][0-9].png'))))
