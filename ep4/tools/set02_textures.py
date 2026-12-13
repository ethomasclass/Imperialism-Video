"""SET 2 textures: the 45-star U.S. flag (rows 8 7 8 7 8 7, the 1896-1908 pattern) and Cuba's flag. Hoist at the image left.
  python ep4/tools/set02_textures.py -> ep4/blender/assets/set02/flag_us45.png, flag_cuba.png"""
import math, os
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender', 'assets', 'set02')


def star(d, cx, cy, r, col):
    d.polygon([(cx + (r if k % 2 == 0 else r * .382) * math.cos(-math.pi / 2 + k * math.pi / 5),
                cy + (r if k % 2 == 0 else r * .382) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)], fill=col)


def hems(im, col):
    d = ImageDraw.Draw(im, 'RGBA')
    W, H = im.size
    d.rectangle([0, 0, W * .012, H], fill=(236, 226, 200, 255))                 # the canvas heading at the hoist
    for x in (W - 16, W - 8):
        d.line([(x, 0), (x, H)], fill=(0, 0, 0, 40), width=2)


W, H = 2660, 1400
im = Image.new('RGB', (W, H), (238, 230, 212))
d = ImageDraw.Draw(im)
for k in range(0, 13, 2):
    d.rectangle([0, H * k / 13, W, H * (k + 1) / 13], fill=(178, 44, 50))
cw, ch = W * .4, H * 7 / 13
d.rectangle([0, 0, cw, ch], fill=(38, 52, 104))
n = 0
for r, cnt in enumerate((8, 7, 8, 7, 8, 7)):
    for c in range(cnt):
        x = cw * (c + (.75 if cnt == 8 else 1.25)) / 8.5
        star(d, x, ch * (r + .5) / 6, H * .030, (244, 238, 222))
        n += 1
assert n == 45
hems(im, 0)
im.resize((1330, 700), Image.LANCZOS).save(os.path.join(D, 'flag_us45.png'))
W, H = 2800, 1400
im = Image.new('RGB', (W, H), (240, 234, 216))
d = ImageDraw.Draw(im)
for k in (0, 2, 4):
    d.rectangle([0, H * k / 5, W, H * (k + 1) / 5], fill=(34, 66, 150))
d.polygon([(0, 0), (H * math.sqrt(3) / 2, H / 2), (0, H)], fill=(200, 36, 44))
star(d, H * math.sqrt(3) / 6, H / 2, H * .155, (246, 240, 226))
hems(im, 0)
im.resize((1400, 700), Image.LANCZOS).save(os.path.join(D, 'flag_cuba.png'))
