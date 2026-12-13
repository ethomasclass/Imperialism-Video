"""SET 3: two 'flinch' cells for the Colombian soldier, made from his own drawings so that nobody seems to salute.
fa1 (front, from pb1) and fb1 (from behind, from pb3): the head is turned and tipped AWAY from the raised arm, the forearm is
lowered across the eyes. Writes the cells and their set.json rows in the base set and the three colourings.
  python ep4/tools/set23_flinch.py [preview.png]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests', 'lookdev', 'assets', 'sprites')
SS = 4


def mask(size, pts):
    m = Image.new('L', (size[0] * SS, size[1] * SS), 0)
    ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in pts], fill=255)
    return m.resize(size, Image.LANCZOS)


def cut(im, pts):
    o = im.copy()
    a = np.minimum(np.asarray(im.getchannel('A')), np.asarray(mask(im.size, pts)))
    o.putalpha(Image.fromarray(a))
    return o


def erase(im, pts):
    a = np.asarray(im.getchannel('A')).astype(int) * (255 - np.asarray(mask(im.size, pts)).astype(int)) // 255
    o = im.copy()
    o.putalpha(Image.fromarray(a.astype('uint8')))
    return o


def place(dst, part, pivot, to, deg, scale=1.0):
    """rotate part about pivot (CCW degrees) and lay it on dst with the pivot at `to`"""
    W, H = dst.size
    import math
    c, s = math.cos(math.radians(deg)) / scale, math.sin(math.radians(deg)) / scale
    # output (x, y) -> input: inverse rotation (PIL affine maps output to input)
    a, b, d, e = c, -s, s, c
    t = part.transform((W, H), Image.AFFINE, (a, b, pivot[0] - a * to[0] - b * to[1], d, e, pivot[1] - d * to[0] - e * to[1]), Image.BICUBIC)
    dst.alpha_composite(t)


HEADF = [(95, 0), (235, 0), (235, 70), (215, 100), (190, 152), (178, 160), (176, 188), (150, 172), (122, 152), (112, 135), (95, 100)]       # s045
HEADB = [(68, 0), (215, 0), (215, 70), (196, 120), (182, 152), (160, 156), (130, 149), (98, 148), (80, 110), (68, 80)]                     # s135
FORE_F = [(160, 46), (180, 33), (215, 28), (240, 29), (278, 47), (299, 52), (388, 112), (406, 146), (396, 166), (318, 148), (258, 94), (262, 79), (240, 79), (220, 73), (196, 64), (190, 57), (200, 53), (165, 52)]
FORE_B = [(206, 40), (228, 44), (262, 70), (276, 69), (358, 120), (388, 156), (372, 168), (298, 152), (240, 110), (245, 94), (214, 95), (206, 84)]


def flip(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def build(d):
    L = lambda c: Image.open(os.path.join(d, c + '.png')).convert('RGBA')
    pb1, pb3, f45, f135 = L('pb1'), L('pb3'), L('s045'), L('s135')
    # front
    arm = cut(pb1, FORE_F)
    q = np.asarray(arm).copy()                                   # (no slivers of the cap along the fingers)
    cap = (q[..., 0].astype(int) - q[..., 1] < 34)
    cap[:, 258:] = False
    cap[50:] = False
    q[..., 3][cap] = 0
    arm = Image.fromarray(q)
    b = erase(erase(pb1, FORE_F), [(100, 0), (240, 0), (225, 100), (206, 150), (128, 150), (100, 120)])
    h = flip(cut(f45, HEADF))
    w = f45.width
    place(b, h, (w - 152, 158), (168, 160), 9)
    b = erase(b, [(350, 100), (420, 100), (420, 240), (378, 178), (364, 150)])
    place(b, arm, (362, 150), (322, 147), 15)
    fa = b
    # back: the arm goes behind the head
    arm = cut(pb3, FORE_B)
    body = erase(erase(pb3, FORE_B), [(95, 0), (222, 0), (222, 100), (206, 144), (124, 144), (95, 100)])
    b = Image.new('RGBA', pb3.size)
    place(b, arm, (350, 150), (344, 156), 15)
    b.alpha_composite(body)
    h = flip(cut(f135, HEADB))
    place(b, h, (f135.width - 138, 150), (160, 151), 8)
    return fa, b


def clean(im):
    from scipy import ndimage
    a = np.asarray(im).copy()
    lab, n = ndimage.label(a[..., 3] > 40)
    sz = ndimage.sum(a[..., 3] > 40, lab, range(1, n + 1))
    for i, k in enumerate(sz):
        if k < 400:
            a[..., 3][lab == i + 1] = 0
    return Image.fromarray(a)


out = []
for s in ('c_ep4_colombian_soldier', 'c_ep4_colombian_soldier_v1', 'c_ep4_colombian_soldier_v2', 'c_ep4_colombian_soldier_v3'):
    d = os.path.join(R, s)
    fa, fb = map(clean, build(d))
    fa.save(os.path.join(d, 'fa1.png'))
    fb.save(os.path.join(d, 'fb1.png'))
    p = os.path.join(d, 'set.json')
    st = json.load(open(p, encoding='utf-8'))
    for new, old in (('fa1', 'pb1'), ('fb1', 'pb3')):
        for v in st.values():
            if isinstance(v, dict) and old in v:
                v[new] = v[old]
            elif isinstance(v, list) and old in v and new not in v:
                v.append(new)
    json.dump(st, open(p, 'w', encoding='utf-8'), indent=1)
    out += [fa, fb]
if len(sys.argv) > 1:
    S = Image.new('RGBA', (1640, 980), (150, 160, 175, 255))
    for k, im in enumerate(out[:4]):
        S.alpha_composite(im, (k * 410, 5))
    S.convert('RGB').save(sys.argv[1])
