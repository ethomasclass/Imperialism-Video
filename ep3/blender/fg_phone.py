# The crowd2018 foreground phone: ph18_woman pa3 (filming, back view) with her phone's screen pixels re-filled with a
# still of the bell, for balangiga.py (plain Python + Pillow; Blender's Python has no PIL).
#   python ep3/blender/fg_phone.py [bell_still.png]  -> tests/ep3_preview/balangiga/fg_phone_pa3.png
import os, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
cell = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_ph18_woman', 'pa3.png')
bell = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tests', 'ep3_preview', 'balangiga', 'bal_2018_bell2018.png')
out = os.path.join(ROOT, 'tests', 'ep3_preview', 'balangiga', 'fg_phone_pa3.png')
a = np.asarray(Image.open(cell).convert('RGBA')).astype(float)
x0, y0, x1, y1 = 52, 38, 180, 88                     # the phone's box in the cell (read off the drawing)
reg = a[y0:y1, x0:x1]
lum, sat = reg[..., :3].mean(-1), reg[..., :3].max(-1) - reg[..., :3].min(-1)
mask = (lum > 150) & (sat < 40) & (reg[..., 3] > 200)
bi = Image.open(bell).convert('RGB')
bw = bi.width * 0.5
top = bi.height * 0.18
bi = bi.crop((int(bi.width / 2 - bw / 2), int(top), int(bi.width / 2 + bw / 2), int(top + bw * (y1 - y0) / (x1 - x0)))).resize((x1 - x0, y1 - y0), Image.LANCZOS)
bb = np.asarray(bi).astype(float) * 1.1
reg[mask, :3] = np.clip(bb[mask], 0, 255)
a[y0:y1, x0:x1] = reg
Image.fromarray(a.astype(np.uint8), 'RGBA').save(out)
print('fg phone', out, int(mask.sum()), 'screen px')
