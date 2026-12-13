"""Frame strips of the SET 11 motion previews for checking (every Nth frame, small, labelled), one sheet per call.
  python ep4/tools/set11_strip.py <out.jpg> <every> <shot> [<shot> ...]"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw
out, every, shots = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
DST = 'C:/15minhistory_renders/ep4/previews/set11'
rows = []
for s in shots:
    t = tempfile.mkdtemp()
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{DST}/set11_{s}.mp4', '-vf', f"select='not(mod(n\\,{every}))',scale=240:-1",
                    '-fps_mode', 'vfr', f'{t}/%03d.png'], check=True)
    fs = sorted(os.listdir(t))
    rows.append((s, [Image.open(os.path.join(t, f)) for f in fs]))
W = max(len(r[1]) for r in rows) * 240
H = sum(r[1][0].height + 14 for r in rows)
sh = Image.new('RGB', (W, H), (20, 20, 20))
d = ImageDraw.Draw(sh)
y = 0
for s, ims in rows:
    for i, im in enumerate(ims):
        sh.paste(im, (i * 240, y + 14))
        d.text((i * 240 + 3, y + 1), f'{s} f{i * every}', fill=(255, 220, 120))
    y += ims[0].height + 14
sh.save(out, quality=85)
print(out, sh.size)
