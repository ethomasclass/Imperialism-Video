"""Contact sheet of a set's stills (first and last body frame of every shot), labelled. Used by SET 6b and SET 9.
  python ep4/tools/set06b_contact.py <set> <stills dir> <out.jpg> [round label]"""
import os, sys, re
from PIL import Image, ImageDraw
S, d, out = sys.argv[1], sys.argv[2], sys.argv[3]
lab = sys.argv[4] if len(sys.argv) > 4 else ''
fs = sorted(f for f in os.listdir(d) if re.match(S + r'_s\w+_f\d+\.png$', f))
shots = {}
for f in fs:
    shots.setdefault(re.match(S + r'_(s\w+?)_f', f).group(1), []).append(f)
TW = 640
rows = []
for s in sorted(shots):
    ims = [Image.open(os.path.join(d, f)).convert('RGB') for f in shots[s][:2]]
    rows.append((s, shots[s][:2], [im.resize((TW, int(im.height * TW / im.width))) for im in ims]))
th = rows[0][2][0].height
sheet = Image.new('RGB', (TW * 2 + 10, (th + 22) * len(rows) + 30), (24, 24, 24))
dr = ImageDraw.Draw(sheet)
dr.text((6, 6), f'{S} stills {lab}', fill=(255, 255, 255))
for i, (s, names, ims) in enumerate(rows):
    y0 = 30 + i * (th + 22)
    for k, (im, nm) in enumerate(zip(ims, names)):
        sheet.paste(im, (k * (TW + 10), y0 + 18))
        dr.text((k * (TW + 10) + 4, y0 + 3), f'{s} {nm.rsplit("_", 1)[1][:-4]}', fill=(255, 220, 120))
sheet.save(out, quality=88)
print(out, sheet.size)
