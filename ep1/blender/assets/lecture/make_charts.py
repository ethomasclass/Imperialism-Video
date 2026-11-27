"""The lecture-hall chart sheets from the Flow plates (ep1/flow/in/pitch2): phrenology, Morton, the ladder, the ladder
with a top hat on the top skull (drawn here in the same flat style), and a blank sheet made from the ladder sheet's paper.

  python make_charts.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r'C:\15minhistorystyle\projects\American_Imperialism\ep1\flow\in\pitch2'
W, H = 1920, 1080


def load(n):
    return Image.open(os.path.join(SRC, n)).convert('RGB').resize((W, H), Image.LANCZOS)


load('c1_phrenology_chart.jpg').save(os.path.join(HERE, 'chart_phren.png'))
load('c2_morton_chart.jpg').save(os.path.join(HERE, 'chart_morton.png'))
lad = load('c3_skull_ladder.jpg')
lad.save(os.path.join(HERE, 'chart_ladder.png'))

# the paper: the median colour of the sheet, with the sheet's own grain (a high-pass of an empty strip, tiled)
a = np.asarray(lad).astype(np.float32)
strip = a[:, :int(W * 0.22)]
paper = np.median(strip.reshape(-1, 3), axis=0)
grain = strip - nd.uniform_filter(strip, size=(25, 25, 1))
rng = np.random.default_rng(3)                              # fine paper grain (tiling the strip left seams)
g = nd.gaussian_filter(rng.normal(0, 1, (H, W)), 1.2)[..., None] * grain.std() * 1.6
# a soft darkening toward the edges, as on the real sheets
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.07 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
tone = paper[None, None, :] * vig[..., None]
blank = np.clip(tone + g, 0, 255).astype(np.uint8)
Image.fromarray(blank).save(os.path.join(HERE, 'chart_blank.png'))

# the top skull, measured on the Flow sheet (1920 wide): its crown and width
x0, x1, y0 = 880, 1050, 104
cx, sw = (x0 + x1) / 2, (x1 - x0)
# a flat-shaded top hat sitting on the crown: brim, crown (two tones), a band
hat = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(hat)
bw, bh = sw * 1.25, sw * 0.13
ch_w, ch_h = sw * 0.7, sw * 0.52
base = y0 + sw * 0.13                                       # the brim sits on the crown of the skull
INK, INK2, BAND, HL = (52, 49, 46, 255), (74, 70, 66, 255), (150, 92, 70, 255), (96, 92, 86, 255)
d.polygon([(cx - ch_w / 2, base - bh * 0.3), (cx - ch_w / 2 * 1.04, base - ch_h), (cx + ch_w / 2 * 1.04, base - ch_h),
           (cx + ch_w / 2, base - bh * 0.3)], fill=INK)
d.polygon([(cx + ch_w * 0.08, base - bh * 0.3), (cx + ch_w * 0.1, base - ch_h), (cx + ch_w / 2 * 1.04, base - ch_h),
           (cx + ch_w / 2, base - bh * 0.3)], fill=INK2)
d.ellipse([cx - ch_w / 2 * 1.04, base - ch_h - bh * 0.45, cx + ch_w / 2 * 1.04, base - ch_h + bh * 0.45], fill=HL)
d.rectangle([cx - ch_w / 2 * 1.0, base - bh * 0.3 - ch_h * 0.2, cx + ch_w / 2 * 1.0, base - bh * 0.3 - ch_h * 0.06], fill=BAND)
d.ellipse([cx - bw / 2, base - bh, cx + bw / 2, base + bh * 0.6], fill=INK)
d.ellipse([cx - bw / 2 * 0.92, base - bh * 0.95, cx + bw / 2 * 0.92, base + bh * 0.1], fill=INK2)
d.polygon([(cx - ch_w / 2, base - bh * 0.3), (cx + ch_w / 2, base - bh * 0.3), (cx + ch_w / 2, base - bh * 0.05),
           (cx - ch_w / 2, base - bh * 0.05)], fill=INK)
hat = hat.rotate(-6, center=(cx, base), resample=Image.BICUBIC)
out = lad.convert('RGBA')
out.alpha_composite(hat)
out.convert('RGB').save(os.path.join(HERE, 'chart_ladder_hat.png'))
print('charts written')
