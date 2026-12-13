"""Contact sheet of the SET 4/5 stills (first and last body frames of every shot), labelled.
  python ep4/tools/set11_contact.py <stills dir> <out.jpg> [round label]"""
import os, sys, re
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
lab = sys.argv[3] if len(sys.argv) > 3 else ''
fs = sorted(f for f in os.listdir(d) if re.match(r'set04_s0[45]_\d\d[a-z]?_f\d+\.png$', f))
shots = {}
for f in fs:
    shots.setdefault(re.match(r'set04_(s0[45]_\w+?)_f', f).group(1), []).append(f)
TW = 480
rows = []
for s in sorted(shots):
    ims = [Image.open(os.path.join(d, f)).convert('RGB') for f in shots[s][:2]]
    ims = [im.resize((TW, int(im.height * TW / im.width))) for im in ims]
    rows.append((s, shots[s][:2], ims))
cols = 2
th = rows[0][2][0].height
per = 2                       # two shots per row (4 tiles)
R = (len(rows) + per - 1) // per
sheet = Image.new('RGB', (TW * 2 * per + 10 * per, (th + 22) * R + 30), (24, 24, 24))
dr = ImageDraw.Draw(sheet)
dr.text((6, 6), f'SET 4/5 Culebra Cut + pay car stills {lab}', fill=(255, 255, 255))
for i, (s, names, ims) in enumerate(rows):
    x0 = (i % per) * (TW * 2 + 10)
    y0 = 30 + (i // per) * (th + 22)
    for k, (im, nm) in enumerate(zip(ims, names)):
        sheet.paste(im, (x0 + k * TW, y0 + 18))
        dr.text((x0 + k * TW + 4, y0 + 3), f'{s} {nm.rsplit("_", 1)[1][:-4]}', fill=(255, 220, 120))
sheet.save(out, quality=88)
print(out, sheet.size)
