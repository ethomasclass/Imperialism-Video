"""Kawit: the 1898 flag for the K2-K3 push (its sun has to fill the frame, far past what the sprite's flag can hold).

  python ep3/tools/kawit_flag.py     (run after cut_cards_ep3.py cut bautista98: a re-cut deletes pb3f)

1. ep3/blender/assets/ph_flag_1898.png: the flag drawn at 2256 x 1200 in the sprite's flat style: blue over red, the
   white equilateral triangle at the hoist, the sun with eight rays at its centre, a star in each corner. No lettering.
   2:1; it hangs behind him from his fists (the hoist reaching a little past his image-left fist).
2. c_bautista98/pb3f.png: Bautista holding the flag high (pb3) with the flag's own pixels keyed out (blue, red, yellow
   and the white triangle), so kawit.py can hang the hi-res flag just behind the card between his fists. Added to
   cells.json; set.json gets 'flag_rect' {cell: [x0, y0, x1, y1]} = where the sprite's flag was, in cell pixels.
   A debug sheet goes to tests/ep3_preview/sprite_test/_pb3f_debug.png.
"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
D = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_bautista98')
ASSET = os.path.join(ROOT, 'ep3', 'blender', 'assets', 'ph_flag_1898.png')
EXT = 95                # px the cloth reaches past his image-left fist (the free hoist), so its sun sits clear of that arm
BLUE, RED, WHITE, GOLD = (40, 62, 150), (196, 36, 44), (240, 234, 216), (238, 190, 60)


def star(d, cx, cy, r, col):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)


def flag_image(W=2400, H=1200):
    ss = 2
    im = Image.new('RGB', (W * ss, H * ss), WHITE)
    d = ImageDraw.Draw(im)
    w, h = W * ss, H * ss
    d.rectangle([0, 0, w, h // 2], fill=BLUE)
    d.rectangle([0, h // 2, w, h], fill=RED)
    tip = h * math.sqrt(3) / 2
    d.polygon([(0, 0), (tip, h / 2), (0, h)], fill=WHITE)
    cx, cy = tip / 3, h / 2                                     # the sun at the triangle's centre
    R0 = h * 0.075                                              # (kept compact so the sun clears his raised arm in the K3 push)
    for k in range(8):                                          # eight rays, each a main ray with two thin ones beside it
        a = k * math.pi / 4 + math.pi / 8
        for da, L, wd in ((0, 2.0, 0.22), (-0.17, 1.7, 0.1), (0.17, 1.7, 0.1)):
            aa = a + da
            p = lambda r, o: (cx + r * math.cos(aa) - o * math.sin(aa), cy + r * math.sin(aa) + o * math.cos(aa))
            d.polygon([p(R0 * 0.9, -R0 * wd), p(R0 * L, 0), p(R0 * 0.9, R0 * wd)], fill=GOLD)
    d.ellipse([cx - R0, cy - R0, cx + R0, cy + R0], fill=GOLD)
    m = h * 0.09
    for (sx, sy) in ((m * 0.95, m), (m * 0.95, h - m), (tip - m * 1.75, h / 2)):
        star(d, sx, sy, h * 0.05, GOLD)
    return im.resize((W, H), Image.LANCZOS), (cx / ss / W, cy / ss / H)


def key_flag(src, dst):
    im = np.array(Image.open(src).convert('RGBA')).astype(int)
    H, W, _ = im.shape
    r, g, b, a = (im[..., i] for i in range(4))
    op = a > 40
    blue = (b > r + 35) & (b > g + 12) & op
    red = (r > 130) & (g < 95) & (b < 105) & (r > g + 60) & op
    yel = (r > 170) & (g > 130) & (b < 125) & op
    flagc = blue | red
    ys, xs = np.nonzero(flagc)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    yy, xx = np.mgrid[0:H, 0:W]
    tip = x0 + (y1 - y0) * 0.9                               # the triangle (a touch wide, it is drawn with a soft edge)
    inside_tri = (xx >= x0 - 3) & (xx - (x0 - 3) <= (tip - x0) * (1 - np.abs(yy - (y0 + y1) / 2) / ((y1 - y0) / 2 + 4)))
    light = (r > 175) & (g > 165) & (b > 130) & op
    in_box = (yy >= y0 - 4) & (yy <= y1 + 4) & (xx >= x0 - 4) & (xx <= x1 + 4)
    flag = in_box & (flagc | (yel & (xx < tip + 10)) | (light & inside_tri))
    # the edge pixels between flag colours (antialiasing, the cloth's thin shading lines): mid tones next to the flag
    # inside the box that are not the man's dark coat or skin
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    skin = (r > g + 18) & (g > b) & (r > 90) & (r < 225) & ~red & ~yel
    near = nd.binary_dilation(flag, iterations=2)
    edge = near & in_box & ~flag & ~skin & (lum > 70) & op
    flag |= edge
    flag = nd.binary_closing(flag, iterations=1) & in_box
    out = im.copy()
    out[..., 3] = np.where(flag, 0, a)
    # keep the man whole: his own dark / skin / grey-hair blobs, and drop specks of flag the key left
    keep = out[..., 3] > 40
    lab, n = nd.label(keep)
    sizes = nd.sum(keep, lab, range(1, n + 1))
    for i, s in enumerate(sizes, 1):
        if s < 120:
            out[..., 3][lab == i] = 0
    Image.fromarray(out.astype(np.uint8), 'RGBA').save(dst)
    dbg = Image.new('RGB', (W * 2 + 10, H), (40, 160, 60))
    dbg.paste(Image.open(src), (0, 0), Image.open(src))
    k = Image.open(dst)
    dbg.paste(k, (W + 10, 0), k)
    dbg.save(os.path.join(ROOT, 'tests', 'ep3_preview', 'sprite_test', '_pb3f_debug.png'))
    # the cloth reaches 45 px past his image-left fist (the hoist hangs free of his hand, 2:1 like the real flag), so its
    # sun sits clear of that raised arm when the K3 push frames it
    return [int(x0) - EXT, int(y0), int(x1), int(y1)]


if __name__ == '__main__':
    os.makedirs(os.path.dirname(ASSET), exist_ok=True)
    rect = key_flag(os.path.join(D, 'pb3.png'), os.path.join(D, 'pb3f.png'))
    asp = (rect[2] - rect[0]) / (rect[3] - rect[1])           # drawn at the cloth's own aspect (the triangle stays equilateral)
    img, sun = flag_image(W=int(round(1200 * asp)), H=1200)
    img.save(ASSET)
    cells = json.load(open(os.path.join(D, 'cells.json'), encoding='utf-8'))
    cells = [c for c in cells if c['name'] != 'pb3f']
    im = Image.open(os.path.join(D, 'pb3f.png'))
    cells.append(dict(name='pb3f', group='pb', w=im.width, h=im.height, ref=float(im.height)))
    json.dump(cells, open(os.path.join(D, 'cells.json'), 'w'), indent=1)
    st = json.load(open(os.path.join(D, 'set.json'), encoding='utf-8'))
    st['flag_rect'] = {'pb3f': rect}
    st['flag_sun_uv'] = [round(sun[0], 4), round(sun[1], 4)]
    st['flag_fist_u'] = round(EXT / (rect[2] - rect[0]), 4)       # where his image-left fist grips the top edge
    st.setdefault('faces', {})['pb3f'] = 'front'
    st['poses']['pb3f'] = 'pb3f'
    json.dump(st, open(os.path.join(D, 'set.json'), 'w'), indent=1)
    print('flag', ASSET, img.size, 'sun uv', sun, '| pb3f flag rect', rect)
