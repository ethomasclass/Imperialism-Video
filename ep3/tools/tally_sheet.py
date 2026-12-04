# Ep 3 ch67 round 5 (S4a): the clerk's tally sheet, Feb 6, 1899: a ruled sheet with YEAS / NAYS columns and the roll's
# tally marks (57 and 27, in fives). The two totals are NOT drawn here: senate_r5.py writes them in 3D ink in sync with
# the narration. Output: ep3/blender/assets/tally_sheet.png (20 x 26 cm at 100 px/cm, the writer's view, upright).
#   python ep3/tools/tally_sheet.py
import os, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'blender', 'assets', 'tally_sheet.png')
PX = 100                                       # px per cm
W, H = 20 * PX, 26 * PX
rr = random.Random(1899)
FONTS = 'C:/Windows/Fonts/'

# paper: warm cream laid paper, fibre noise, faint chain lines, edges a touch darker
yy, xx = np.mgrid[0:H, 0:W]
base = np.array([233, 223, 198], float)
a = np.ones((H, W, 3)) * base
a *= (1 - 0.06 * (((xx / W - 0.5) * 2) ** 4 + ((yy / H - 0.5) * 2) ** 4))[..., None]
noise = np.random.default_rng(6).normal(0, 1, (H // 4, W // 4))
noise = np.array(Image.fromarray(((noise * 20) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), float) - 128
a += noise[..., None] * 0.12
a[:, ::int(2.5 * PX)] *= 0.985
im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
d = ImageDraw.Draw(im)


def P(x_cm, y_cm):
    """cm from the sheet's bottom-left -> px"""
    return x_cm * PX, H - y_cm * PX


# faint blue ruling, a red margin rule at the top
for k in range(30):
    y = 2.0 + 0.75 * k
    if y > 20.6:
        break
    d.line([P(0.6, y), P(19.4, y)], fill=(170, 186, 204), width=3)
d.line([P(0.6, 22.6), P(19.4, 22.6)], fill=(196, 120, 112), width=3)

INK = (34, 26, 22)
INK2 = (52, 40, 32)


def pen(points, w=9, col=INK):
    pts = [P(*p) for p in points]
    d.line(pts, fill=col, width=w, joint='curve')
    for q in (pts[0], pts[-1]):
        d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=col)


# printed headings (a ruled form): YEAS | NAYS, a double rule under them, the centre rule
fb = ImageFont.truetype(FONTS + 'BOOKOSB.TTF', int(1.05 * PX))
for word, cx in (('YEAS', 5.0), ('NAYS', 15.0)):
    bb = d.textbbox((0, 0), word, font=fb)
    x, y = P(cx, 21.85)
    d.text((x - (bb[2] - bb[0]) / 2, y - (bb[3] - bb[1]) / 2 - bb[1]), word, font=fb, fill=(28, 24, 22))
d.line([P(0.8, 20.95), P(19.2, 20.95)], fill=(30, 26, 24), width=7)
d.line([P(0.8, 20.75), P(19.2, 20.75)], fill=(30, 26, 24), width=3)
d.line([P(10.0, 22.4), P(10.0, 3.0)], fill=(30, 26, 24), width=5)
# the date, in the clerk's hand, top right
fi = ImageFont.truetype(FONTS + 'palai.ttf', int(0.72 * PX))
x, y = P(13.2, 24.2)
d.text((x, y), 'Feb. 6, 1899', font=fi, fill=INK2)


# the tally marks: groups of four uprights and a slash, three groups to a line, a little hand wobble
def tally(n, x0, y_top, x1):
    groups, singles = divmod(n, 5)
    x, y = x0, y_top
    gw, step, hgt = 1.15, 0.24, 0.95
    for g in range(groups + (1 if singles else 0)):
        if x + gw > x1:
            x, y = x0, y - 1.5
        cnt = 4 if g < groups else singles
        for k in range(cnt):
            xb = x + k * step + rr.uniform(-0.03, 0.03)
            pen([(xb + rr.uniform(-0.04, 0.04), y + rr.uniform(-0.05, 0.05)), (xb + rr.uniform(0.02, 0.08), y - hgt + rr.uniform(-0.05, 0.05))],
                w=rr.randint(7, 9))
        if g < groups:
            pen([(x - 0.15 + rr.uniform(-0.05, 0.05), y - hgt * 0.78 + rr.uniform(-0.06, 0.06)),
                 (x + 3 * step + 0.2 + rr.uniform(-0.05, 0.05), y - hgt * 0.22 + rr.uniform(-0.06, 0.06))], w=rr.randint(7, 9))
        x += gw + 0.45 + rr.uniform(-0.05, 0.05)


tally(57, 1.3, 20.2, 9.6)          # 11 fives and 2, three to a line
tally(27, 11.3, 20.2, 19.6)
# the sum rules the totals go under
pen([(2.6, 15.85), (8.2, 15.9)], w=6, col=INK2)
pen([(12.4, 15.85), (18.0, 15.88)], w=6, col=INK2)
im = im.filter(ImageFilter.GaussianBlur(0.6))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
im.save(OUT)
print('wrote', os.path.abspath(OUT), im.size)
