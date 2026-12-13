"""SET 9: horse-colour variants of the mounted trooper (the crowd rule: three horse colours and a grey for the guidon
bearer). Recolours the bay horse of c_ep4_cavalry1916 keeping the drawn shading; the rider, saddle cloth and tack keep
their colours as far as hue allows. set.json / cells.json are copied (anchors carry over).
  python ep4/tools/set09_horses.py -> c_ep4_cavalry1916_b (chestnut), _c (dark brown), _g (grey)"""
import os, shutil, colorsys
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
SRC = os.path.join(SPR, 'c_ep4_cavalry1916')
VAR = {'b': ((0.045, 1.15, 1.22), None), 'c': ((0.0, 0.9, 0.62), None), 'g': (None, (0.62, 0.61, 0.60))}
for k, (shift, flat) in VAR.items():
    d = SRC + '_' + k
    os.makedirs(d, exist_ok=True)
    for j in ('set.json', 'cells.json'):
        shutil.copy(os.path.join(SRC, j), os.path.join(d, j))
    for f in os.listdir(SRC):
        if not f.endswith('.png'):
            continue
        a = np.asarray(Image.open(os.path.join(SRC, f)).convert('RGBA')).astype(float) / 255
        c, al = a[..., :3], a[..., 3]
        mx, mn = c.max(-1), c.min(-1)
        s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
        r, g, b = c[..., 0], c[..., 1], c[..., 2]
        hue = np.where(mx == r, ((g - b) / np.maximum(mx - mn, 1e-6)) % 6, np.where(mx == g, (b - r) / np.maximum(mx - mn, 1e-6) + 2, (r - g) / np.maximum(mx - mn, 1e-6) + 4)) / 6
        rows = np.arange(c.shape[0])[:, None] / c.shape[0]
        m = (al > 0.05) & ((hue < 0.075) | (hue > 0.96)) & (s > 0.3) & (rows > 0.2) & (mx < 0.72) & (mx > 0.16)      # the bay coat (not khaki, not the face)
        if flat is None:
            dh, ks, kv = shift
            h2, s2, v2 = (hue + dh) % 1.0, np.clip(s * ks, 0, 1), np.clip(mx * kv, 0, 1)
            i = np.floor(h2 * 6).astype(int) % 6
            fr = h2 * 6 - np.floor(h2 * 6)
            p, q, t = v2 * (1 - s2), v2 * (1 - fr * s2), v2 * (1 - (1 - fr) * s2)
            out = np.choose(i[..., None] * 0 + np.arange(3)[None, None, :] * 0 + i[..., None], [np.stack(x, -1) for x in ((v2, t, p), (q, v2, p), (p, v2, t), (p, q, v2), (t, p, v2), (v2, p, q))])
        else:
            out = np.array(flat)[None, None, :] * (mx / 0.42)[..., None]
        c = np.where(m[..., None], np.clip(out, 0, 1), c)
        Image.fromarray((np.dstack([c, al]) * 255).astype(np.uint8), 'RGBA').save(os.path.join(d, f))
    print(k, 'ok')
