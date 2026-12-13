"""Sprite data for SETs 7, 8 and 10 (the landings), run after cut_cards_ep4.py cut:
  python ep4/tools/landing_sprites.py
1. ep4_bluejacket1912: Flow's back walk lifts the same (left) foot in all three drawings, so fa4 / fa5 / fa6 are made
   here: the upper body, the left hand and the slung rifle stay as drawn, the legs below the jumper are mirrored.
2. set.json 'anchor' for every cell (head-and-torso centroid: set06_anchors.anchor) and 'fist' points for the Marine's
   climbing cells (pb1-pb3: the two empty fists, px, y down) so the 3D grab iron meets them."""
import json, os, sys
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
SETS = ['ep4_marine1912', 'ep4_bluejacket1912', 'ep4_nic_woman', 'ep4_nic_boy', 'ep4_nic_man', 'ep4_ver_woman', 'ep4_ver_child',
        'ep4_ver_man', 'ep4_hai_woman', 'ep4_hai_man', 'ep4_hai_boy']


def rgba(p):
    return np.asarray(Image.open(p).convert('RGBA')).copy()


def anchor(a):
    m = a[..., 3] > 128
    h = m.shape[0]
    ys, xs = np.nonzero(m[int(h * 0.08):int(h * 0.45)])
    return float(xs.mean()) if len(xs) else m.shape[1] / 2


def mirror_legs(src, dst):
    a = rgba(src)
    h, w = a.shape[:2]
    y0 = int(h * 0.535)                          # just under the jumper's hem
    rgb = a[..., :3].astype(int)
    al = a[..., 3] > 60
    skin = al & (rgb[..., 0] > 200) & (rgb[..., 1] < 190) & (rgb[..., 2] < 170)
    # the rifle below the hem: brown / black pixels on the right, above the butt (row 0.67)
    rif = al & (rgb.sum(2) < 330)
    keep = np.zeros_like(al)
    yb = int(h * 0.68)
    rr = rif[y0:yb]
    xr = int(w * 0.68)
    for y in range(y0, yb):                      # everything right of the rifle's left edge is the rifle's side
        xs = np.nonzero(rif[y, xr:])[0]
        if len(xs):
            keep[y, xr + xs[0] - 2:] = al[y, xr + xs[0] - 2:]
    keep[y0:yb, :int(w * 0.18)] = al[y0:yb, :int(w * 0.18)]     # the left hand and cuff
    legs = a.copy()
    legs[~al] = 0
    legs[:y0] = 0
    legs[keep] = 0
    row = np.nonzero(legs[y0 + 4, :, 3] > 60)[0]
    cx = (row[0] + row[-1]) / 2                  # mirror about the hips
    out = a.copy()
    out[y0:][~keep[y0:]] = 0
    xs = np.arange(w)
    mx = np.round(2 * cx - xs).astype(int)
    ok = (mx >= 0) & (mx < w)
    ml = np.zeros_like(a)
    ml[:, ok] = legs[:, mx[ok]]
    m = (ml[..., 3] > 0) & ~keep
    m[:y0] = False
    out[m] = ml[m]
    Image.fromarray(out).save(dst)



def swap_legs(src, dst):
    """the Marine's profile walk, opposite contact: the near (light) and far (dark) leg trade tones below the hips;
    hands, rifle and upper body stay as drawn (leg_guide's ea4-ea6 darkened his fist: replaced by these)"""
    from PIL import ImageFilter
    a = rgba(src)
    h, w = a.shape[:2]
    rgb = a[..., :3].astype(float)
    al = a[..., 3] > 40
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    y0 = int(h * 0.585)
    skin = (r > 150) & (r - g > 45)
    wood = (r - g > 22) & (r < 150)                              # rifle stock and boots
    prot = al & (skin | wood)
    prot[int(h * 0.74):] = False
    prot = np.asarray(Image.fromarray((prot * 255).astype('uint8')).filter(ImageFilter.MaxFilter(7))) > 128
    prot[int(h * 0.74):int(h * 0.88)] = False
    prot[int(h * 0.88):] = (al & wood)[int(h * 0.88):]           # boots keep their brown
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    cloth = al & ~prot
    cloth[:y0] = False
    sm = np.asarray(Image.fromarray(np.where(cloth, lum, 120).astype('uint8')).filter(ImageFilter.MedianFilter(41))).astype(float)
    dark = sm < 112
    out = rgb.copy()
    k = 0.60
    f = np.where(dark, 1 / k, k)
    m = cloth
    out[m] = np.clip(out[m] * f[m][:, None], 0, 235)
    res = a.copy()
    res[..., :3] = out.astype('uint8')
    Image.fromarray(res).save(dst)


def lift_shade():
    """fa1-fa3 (marching away) are drawn with the far leg and arm nearly black beside pale khaki: on the set he looked
    split down the middle. Those large olive-black areas go up to the uniform's shade tone. Run on a FRESH cut only"""
    from PIL import ImageFilter
    from scipy import ndimage
    for c in ('fa1', 'fa2', 'fa3'):
        p = os.path.join(dm, c + '.png')
        im = rgba(p)
        rgb = np.asarray(Image.open(p).convert('RGB').filter(ImageFilter.MedianFilter(9))).astype(float)
        r, g, b, L = rgb[..., 0], rgb[..., 1], rgb[..., 2], rgb.mean(-1)
        m = (np.abs(r - g) < 14) & (r - b > 8) & (r - b < 34) & (L > 36) & (L < 84) & (im[..., 3] > 0)
        lab, n = ndimage.label(m)
        sz = ndimage.sum(m, lab, range(1, n + 1))
        m = ndimage.binary_closing(np.isin(lab, [i + 1 for i in range(n) if sz[i] > 1500]), iterations=3)
        w = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.0))).astype(float)[..., None] / 255
        up = np.minimum(im[..., :3] * np.array([1.85, 1.68, 1.55]), 255)
        im[..., :3] = (im[..., :3] * (1 - w) + up * w).astype('uint8')
        Image.fromarray(im).save(p)
        print(c, 'shade lifted', int(m.sum()), 'px')


dm = os.path.join(SPR, 'c_ep4_marine1912')
for i in (1, 2, 3):
    swap_legs(os.path.join(dm, f'ea{i}.png'), os.path.join(dm, f'ea{i + 3}.png'))
lift_shade()
d = os.path.join(SPR, 'c_ep4_bluejacket1912')
for i in (1, 2, 3):
    mirror_legs(os.path.join(d, f'fa{i}.png'), os.path.join(d, f'fa{i + 3}.png'))
cells = json.load(open(os.path.join(d, 'cells.json'), encoding='utf-8'))
by = {c['name']: c for c in cells}
for i in (1, 2, 3):
    c = dict(by[f'fa{i}'], name=f'fa{i + 3}')
    cells = [x for x in cells if x['name'] != c['name']] + [c]
json.dump(cells, open(os.path.join(d, 'cells.json'), 'w', encoding='utf-8'), indent=1)

for s in SETS:
    d = os.path.join(SPR, 'c_' + s)
    st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
    st['anchor'] = {}
    for f in sorted(os.listdir(d)):
        if f.endswith('.png'):
            st['anchor'][f[:-4]] = round(anchor(rgba(os.path.join(d, f))), 1)
    if s == 'ep4_bluejacket1912':
        st['walk_away'] = ['fa1', 'fa2', 'fa4', 'fa5']
    if s == 'ep4_marine1912':
        fist = {}
        for c in ('pb1', 'pb2', 'pb3'):
            a = rgba(os.path.join(d, c + '.png'))
            h, w = a.shape[:2]
            m = a[..., 3] > 128
            sub = m[:int(h * 0.45), int(w * 0.80):]
            rows = np.nonzero(sub.any(1))[0]
            groups = np.split(rows, np.nonzero(np.diff(rows) > 3)[0] + 1)
            pts = []
            rgb = a[..., :3].astype(int)
            skin = m & (rgb[..., 0] > 170) & (rgb[..., 0] - rgb[..., 2] > 60) & (rgb[..., 2] > 70) & (rgb[..., 1] < 170)
            ys, xs = np.nonzero(skin[:int(h * 0.45), int(w * 0.78):])
            mid = (ys.min() + ys.max()) / 2
            for sel in (ys < mid, ys >= mid):
                pts.append([round(float(xs[sel].mean()) + int(w * 0.78), 1), round(float(ys[sel].mean()), 1)])
            fist[c] = pts
        st['fist'] = fist
        print('fists', fist)
    json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
    print(s, len(st['anchor']), 'anchors')


def variant(src, dst, hue, sat, val):
    """the same Marine in another issue of khaki: cloth pixels only (hue shift, saturation, value); skin, boots, wood stay"""
    import shutil
    from PIL import ImageFilter
    s, d = os.path.join(SPR, 'c_' + src), os.path.join(SPR, 'c_' + dst)
    os.makedirs(d, exist_ok=True)
    for f in sorted(os.listdir(s)):
        if f.endswith('.json'):
            shutil.copy(os.path.join(s, f), d)
        if not f.endswith('.png'):
            continue
        im = Image.open(os.path.join(s, f)).convert('RGBA')
        a = np.asarray(im).copy()
        h = np.asarray(im.convert('RGB').convert('HSV')).astype(float)
        r, g, b = (a[..., i].astype(float) for i in range(3))
        cl = (r - g < 40) & (h[..., 1] > 35) & (h[..., 2] > 55) & (h[..., 0] > 18) & (h[..., 0] < 70)
        w = np.asarray(Image.fromarray((cl * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))).astype(float)[..., None] / 255
        h[..., 0] = np.clip(h[..., 0] + hue, 0, 255)
        h[..., 1] = np.clip(h[..., 1] * sat, 0, 255)
        h[..., 2] = np.clip(h[..., 2] * val, 0, 255)
        c = np.asarray(Image.fromarray(h.astype('uint8'), 'HSV').convert('RGB')).astype(float)
        a[..., :3] = (a[..., :3] * (1 - w) + c * w).astype('uint8')
        Image.fromarray(a).save(os.path.join(d, f))
    print(dst, 'variant of', src)


variant('ep4_marine1912', 'ep4_marine1912_v1', 4, 0.98, 0.88)        # older, greener issue
variant('ep4_marine1912', 'ep4_marine1912_v2', -2, 0.80, 1.08)       # washed pale

