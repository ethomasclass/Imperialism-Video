"""Contact sheet of the stills of SET 7, 8 or 10 (first and last body frames), with the value check printed and written
over each tile.  python ep4/tools/landing_contact.py <set07> <stills dir> <out.jpg> [label]"""
import os, sys, re
import numpy as np
from PIL import Image, ImageDraw
st, d, out = sys.argv[1:4]
lab = sys.argv[4] if len(sys.argv) > 4 else ''
fs = sorted(f for f in os.listdir(d) if re.match(st + r'_s\d\d_\d\d[a-z]?_f\d+\.png$', f))
TW, TH = 960, 540
sh = Image.new('RGB', (TW * 2 + 8, (TH + 24) * ((len(fs) + 1) // 2) + 26), (24, 24, 24))
dr = ImageDraw.Draw(sh)
dr.text((6, 6), f'{st} stills {lab}', fill=(255, 255, 255))
for i, f in enumerate(fs):
    im = Image.open(os.path.join(d, f)).convert('RGB')
    a = np.asarray(im.convert('L'), dtype=float) / 255
    lo, mid, hi = np.percentile(a, [2, 50, 98])
    h, w = a.shape                              # the largest share of one tone in 16 px blocks with no detail in them
    b = a[:h // 16 * 16, :w // 16 * 16].reshape(h // 16, 16, w // 16, 16)
    flat = b.std((1, 3)) < 0.006
    q = np.round(b.mean((1, 3)) * 20)
    fl = max((flat & (q == v)).mean() for v in np.unique(q))
    s = (f"{f[6:-4]}  P2 {lo:.2f} median {mid:.2f} P98 {hi:.2f} range {hi - lo:.2f} flat {fl * 100:.0f}%"
         + (' FLAT' if hi - lo < .55 else '') + (' CLIP' if hi > .97 or lo < .03 else ''))
    print(s)
    x, y = (i % 2) * (TW + 8), 26 + (i // 2) * (TH + 24)
    sh.paste(im.resize((TW, TH), Image.LANCZOS), (x, y + 18))
    dr.text((x + 4, y + 3), s, fill=(255, 220, 120))
sh.save(out, quality=86)
print(out, sh.size)
