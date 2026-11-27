"""(Nov 26) the eraser wipe for "It wasn't": an order map for the ladder sheet. Five back-and-forth strokes from the
top down, a fat ragged brush; each pixel's value is when (0..1 along the strokes) the eraser first passes over it.
  python make_wipe.py -> wipe_order.png (16-bit grey)"""
import os
import numpy as np
from PIL import Image
W, H = 960, 540
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)
N = 5
pts = []
for k in range(N):
    y = (k + 0.5) / N * H
    xs = np.linspace(-60, W + 60, 140) if k % 2 == 0 else np.linspace(W + 60, -60, 140)
    for x in xs:
        pts.append((x, y + 18 * np.sin(x / 70 + k)))
pts = np.array(pts)
t = np.linspace(0, 1, len(pts))
order = np.full((H, W), 2.0)
yy, xx = np.mgrid[0:H, 0:W]
R = H / N * 0.78
for (px, py), tt in zip(pts, t):
    r = R * (0.9 + 0.2 * rng.random())
    x0, x1 = int(max(0, px - r)), int(min(W, px + r + 1))
    y0, y1 = int(max(0, py - r)), int(min(H, py + r + 1))
    if x0 >= x1 or y0 >= y1:
        continue
    d = (xx[y0:y1, x0:x1] - px) ** 2 + (yy[y0:y1, x0:x1] - py) ** 2 < r * r
    sub = order[y0:y1, x0:x1]
    sub[d & (sub > tt)] = tt
order = np.minimum(order, 1.0)
order += rng.random(order.shape) * 0.012          # a ragged, scrubby edge
Image.fromarray((np.clip(order, 0, 1) * 65535).astype(np.uint16)).save(os.path.join(HERE, 'wipe_order.png'))
print('ok', order.min(), order.max())
