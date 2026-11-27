"""The chalk on the lecture-hall board (Nov 26): "Survival of the Fittest", underlined, and "H. Spencer, 1864".
Writes chalk_fittest.png (white chalk on transparent) and chalk_order.png (grey = when each pixel is written, 0..1,
left to right line by line; lecture.py reveals pixels whose order is below a keyframed value).

  python make_chalk.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 2400, 1200                       # the board patch is 2:1
FONT = r'C:\Windows\Fonts\LHANDW.TTF'   # Lucida Handwriting: a lecturer's hand
big = ImageFont.truetype(FONT, 190)
small = ImageFont.truetype(FONT, 92)

# each stroke group: (text or 'line', font, x, y, order start, order end)
LINES = [('Survival of', big, 160, 110, 0.00, 0.40),
         ('the Fittest', big, 420, 430, 0.40, 0.82),
         ('line', None, 380, 720, 0.82, 0.90),
         ('H. Spencer, 1864', small, 1220, 850, 0.90, 1.00)]
mask = np.zeros((H, W), np.float32)
order = np.ones((H, W), np.float32)
for txt, f, x, y, o0, o1 in LINES:
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    if txt == 'line':
        pts = [(x + i * 12, y + 10 * np.sin(i / 9.0)) for i in range(0, 125)]
        d.line(pts, fill=255, width=16, joint='curve')
    else:
        d.text((x, y), txt, font=f, fill=255)
    m = np.asarray(im).astype(np.float32) / 255
    ys, xs = np.nonzero(m > 0.02)
    x0, x1 = xs.min(), xs.max()
    o = o0 + (o1 - o0) * (np.arange(W) - x0) / max(1, x1 - x0)
    sel = m > 0.02
    order[sel] = np.broadcast_to(o[None, :], (H, W))[sel]
    mask = np.maximum(mask, m)

# chalk: broken, grainy strokes with a soft dusty halo
rng = np.random.default_rng(7)
grain = nd.gaussian_filter(rng.random((H, W)), 0.7)
grain = np.clip((grain - grain.mean()) / grain.std() * 0.5 + 0.75, 0, 1)
streak = nd.gaussian_filter(rng.random((H, W)), (0.6, 6))           # horizontal drag of the chalk
streak = np.clip((streak - streak.mean()) / streak.std() * 0.35 + 0.85, 0, 1)
a = mask * grain * streak
a = np.clip(a * 1.15, 0, 1)
halo = nd.gaussian_filter(mask, 6) * 0.18
a = np.clip(np.maximum(a, halo), 0, 1)
rgb = np.empty((H, W, 3), np.float32)
rgb[...] = (236, 236, 226)
out = np.dstack([rgb, a[..., None] * 255]).astype(np.uint8)
Image.fromarray(out, 'RGBA').save(os.path.join(HERE, 'chalk_fittest.png'))
# the halo is written with its stroke: spread the order outward a little
orr = nd.grey_erosion(order, size=(13, 13))
Image.fromarray((np.clip(orr, 0, 1) * 255).astype(np.uint8), 'L').save(os.path.join(HERE, 'chalk_order.png'))
print('ok')
