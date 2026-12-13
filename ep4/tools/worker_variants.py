"""Shirt / hat variants of the one West Indian canal worker drawing (SET 4/5 polish: the pay line read as clones).
Recolours the rust shirt (saturated orange, brighter than the skin) to white / blue / denim / stripes / green / khaki /
faded red, and the felt hat to straw on some, keeping the drawn shading (value ratio). Copies set.json and cells.json,
so anchors, walks and pose tables carry over.
  python ep4/tools/worker_variants.py      -> tests/lookdev/assets/sprites/c_ep4_canal_worker_v1..v7"""
import os, shutil
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
SRC = os.path.join(SPR, 'c_ep4_canal_worker')
VAR = {   # shirt colour (or 'stripe'), straw hat?
    'v1': ('#e6e1d4', False), 'v2': ('#8098ae', True), 'v3': ('#4f6a8a', False), 'v4': ('stripe', True),
    'v5': ('#7d8a62', False), 'v6': ('#b8a277', True), 'v7': ('#9b5a4e', True),
}


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255


def hsv(a):
    mx, mn = a.max(-1), a.min(-1)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    hue = np.where(mx == r, ((g - b) / np.maximum(mx - mn, 1e-6)) % 6, 0) / 6
    return hue, s, mx


def recolour(im, shirt, straw, top=0.12):
    a = np.asarray(im.convert('RGBA')).astype(float) / 255
    c, al = a[..., :3], a[..., 3]
    h, w = al.shape
    hue, s, v = hsv(c)
    rows = np.arange(h)[:, None] / h
    warm = (hue < 0.1) | (hue > 0.95)
    m = warm & (al > 0.05) & (rows > top) & (rows < 0.62) & (((s > 0.56) & (v > 0.40)) | ((s > 0.62) & (v > 0.3)) | ((v > 0.62) & (s > 0.3)))
    k = (v / 0.58)[..., None]
    if shirt == 'stripe':
        xs = (np.arange(w)[None, :] // 7) % 3 == 0
        tgt = np.where(xs[..., None], rgb('#4b6a9a'), rgb('#e8e3d6'))
    else:
        tgt = rgb(shirt)[None, None, :]
    c = np.where(m[..., None], np.clip(tgt * k, 0, 1), c)
    if straw:
        hm = (al > 0.05) & (rows < 0.08) & (s < 0.40) & (v < 0.5)
        c = np.where(hm[..., None], np.clip(rgb('#c9a96a') * (v / 0.3)[..., None] * 0.85, 0, 1), c)
    out = np.dstack([c, al])
    return Image.fromarray((out * 255).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    cells = [f for f in os.listdir(SRC) if f.endswith('.png')]
    for k, (shirt, straw) in VAR.items():
        d = SRC + '_' + k
        os.makedirs(d, exist_ok=True)
        for j in ('set.json', 'cells.json'):
            shutil.copy(os.path.join(SRC, j), os.path.join(d, j))
        for f in cells:
            recolour(Image.open(os.path.join(SRC, f)), shirt, straw and not f.startswith('pc'),
                     0.04 if f[:2] in ('pa', 'pb', 'pe') else 0.12).save(os.path.join(d, f))
        print(k, len(cells))
