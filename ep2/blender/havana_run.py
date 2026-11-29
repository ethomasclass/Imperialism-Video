"""Render the two Havana daylight clips (havana_ep2.py) one after the other, one Blender at a time, then encode and
make contact sheets.   python ep2/blender/havana_run.py [arrival] [morro]
  -> tests/ep2_preview/havana/<clip>.mp4 (24 fps, 960x540), _contact_<clip>.jpg; frames on the USB SSD
"""
import os, subprocess, sys, time, glob
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motion_run import REPO, BL, FR, wait_free

NAMES = {'arrival': 'maine_arrival', 'morro': 'morro_flags'}
PREV = os.path.join(REPO, 'tests', 'ep2_preview', 'havana')


def contact(name, pngs, n=12):
    pick = [pngs[round(i * (len(pngs) - 1) / (n - 1))] for i in range(n)]
    W, H = 480, 270
    sheet = Image.new('RGB', (W * 4, (H + 18) * 3), (20, 20, 20))
    dr = ImageDraw.Draw(sheet)
    for i, p in enumerate(pick):
        x, y = (i % 4) * W, (i // 4) * (H + 18)
        sheet.paste(Image.open(p).convert('RGB').resize((W, H)), (x, y + 18))
        dr.text((x + 4, y + 3), f'{name} f{int(os.path.basename(p)[:4])}  {int(os.path.basename(p)[:4]) / 24:.2f}s', fill=(220, 220, 220))
    sheet.save(os.path.join(PREV, f'_contact_{name}.jpg'), quality=88)


if __name__ == '__main__':
    os.makedirs(PREV, exist_ok=True)
    for shot in sys.argv[1:] or ['arrival', 'morro']:
        out = f'{FR}/havana'
        wait_free()
        t = time.time()
        print(time.strftime('%H:%M:%S'), 'render', shot, flush=True)
        env = dict(os.environ, CARDS='1', PYTHONIOENCODING='utf-8')
        with open(os.path.join(PREV, f'_log_{shot}.txt'), 'w', encoding='utf-8') as fh:
            r = subprocess.run([BL, '-b', '--python', f'{REPO}/render/utf8.py', '--python', f'{REPO}/render/cards_hook.py',
                                '--python', f'{REPO}/ep2/blender/havana_ep2.py', '--', out, '50', shot], env=env, cwd=REPO, stdout=fh, stderr=subprocess.STDOUT)
        print(time.strftime('%H:%M:%S'), 'done', shot, 'rc', r.returncode, round((time.time() - t) / 60, 1), 'min', flush=True)
        d = f'{out}/{shot}'
        pngs = sorted(glob.glob(os.path.join(d, '[0-9][0-9][0-9][0-9].png')))
        if not pngs:
            continue
        mp4 = os.path.join(PREV, NAMES[shot] + '.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', os.path.join(d, '%04d.png'), '-c:v', 'libx264', '-crf', '18',
                        '-preset', 'medium', '-pix_fmt', 'yuv420p', mp4], check=True)
        contact(NAMES[shot], pngs)
        print('wrote', mp4, len(pngs), 'frames', flush=True)
