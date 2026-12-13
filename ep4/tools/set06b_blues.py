"""SET 6b: the 1907 sailor in winter blues (December): recolour the whites of c_ep4_sailor1907 to dark navy, keeping the
drawn shading (value ratio); skin, the collar stripes' base, the neckerchief and the shoes are untouched. set.json and
cells.json are copied, so anchors and tables carry over.
  python ep4/tools/set06b_blues.py   -> tests/lookdev/assets/sprites/c_ep4_sailor1907_blue"""
import os, shutil
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
SRC, DST = os.path.join(SPR, 'c_ep4_sailor1907'), os.path.join(SPR, 'c_ep4_sailor1907_blue')
os.makedirs(DST, exist_ok=True)
for j in ('set.json', 'cells.json'):
    shutil.copy(os.path.join(SRC, j), os.path.join(DST, j))
navy = np.array([0x22, 0x2c, 0x48], float) / 255
for f in os.listdir(SRC):
    if not f.endswith('.png'):
        continue
    a = np.asarray(Image.open(os.path.join(SRC, f)).convert('RGBA')).astype(float) / 255
    c, al = a[..., :3], a[..., 3]
    mx, mn = c.max(-1), c.min(-1)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    m = (al > 0.05) & (s < 0.2) & (mx > 0.5)                 # the white cloth (and its grey shading)
    k = np.clip(mx / 0.93, 0.45, 1.12)[..., None] ** 1.6
    c = np.where(m[..., None], np.clip(navy * k, 0, 1), c)
    Image.fromarray((np.dstack([c, al]) * 255).astype(np.uint8), 'RGBA').save(os.path.join(DST, f))
print('blue cells', len([f for f in os.listdir(DST) if f.endswith('.png')]))
