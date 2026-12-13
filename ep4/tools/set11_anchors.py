"""Per-cell horizontal anchors for the SET 11 cards: the x (px) of the head-and-torso centroid (alpha rows 8-45 % of the
cell height). The cutter crops each cell to its bounding box, so a walking figure's box centre moves as the legs swing:
anchoring the card at the box centre made the walkers jump sideways every drawing (Ellis: "shaky, flickery").
Writes set.json 'anchor' {cell: x}. Also makes the officer's legs-mirrored frames fa2m / fa3m (the upper body kept, so
the grip hand stays right) for a 1-2-3-2m back walk.
  python ep4/tools/set11_anchors.py [set ...]"""
import json, os, sys
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
SETS = sys.argv[1:] or ['c_ep4_officer', 'c_ep4_gendarme', 'c_ep4_lawmaker_a', 'c_ep4_lawmaker_b', 'c_ep4_lawmaker_c',
                        'c_ep4_lawmaker_d', 'c_ep4_lawmaker_e']


def anchor(p):
    a = np.asarray(Image.open(p).convert('RGBA'))[..., 3] > 128
    h = a.shape[0]
    band = a[int(h * 0.08):int(h * 0.45)]
    ys, xs = np.nonzero(band)
    return float(xs.mean()) if len(xs) else a.shape[1] / 2


def legs_mirror(src, dst, belt=0.56):
    im = Image.open(src).convert('RGBA')
    w, h = im.size
    ax = anchor(src)
    y0 = int(h * belt)
    low = im.crop((0, y0, w, h)).transpose(Image.FLIP_LEFT_RIGHT)
    out = im.copy()
    out.paste((0, 0, 0, 0), (0, y0, w, h))
    # mirror about the torso anchor, not the box centre
    dx = int(round(2 * ax - w))
    out.alpha_composite(low, (max(0, dx), y0)) if dx >= 0 else out.alpha_composite(low.crop((-dx, 0, w, h - y0)), (0, y0))
    # soften the seam: blend 12 rows of the original over it
    orig = np.asarray(im).astype(float)
    new = np.asarray(out).astype(float)
    for k in range(12):
        t = k / 12
        new[y0 + k] = orig[y0 + k] * (1 - t) + new[y0 + k] * t
    # the hands hang beside the hips: keep the original (unmirrored) outer columns down to 0.66 of the height
    xs = np.arange(w)
    outer = np.abs(xs - ax) > 0.30 * w
    y1 = int(h * 0.66)
    new[y0:y1, outer] = orig[y0:y1, outer]
    Image.fromarray(new.astype(np.uint8), 'RGBA').save(dst)


for s in SETS:
    d = os.path.join(SPR, s)
    if not os.path.exists(os.path.join(d, 'set.json')):
        continue
    if s == 'c_ep4_officer' and os.path.exists(os.path.join(d, 'fa2.png')):
        cells = json.load(open(os.path.join(d, 'cells.json')))
        for a, b in (('fa2', 'fa2m'), ('fa3', 'fa3m')):
            legs_mirror(os.path.join(d, a + '.png'), os.path.join(d, b + '.png'))
            if not any(c['name'] == b for c in cells):
                im = Image.open(os.path.join(d, b + '.png'))
                cells.append(dict(name=b, group='fa', w=im.width, h=im.height, ref=float(im.height)))
        json.dump(cells, open(os.path.join(d, 'cells.json'), 'w'), indent=1)
    st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
    st['anchor'] = {f[:-4]: round(anchor(os.path.join(d, f)), 1) for f in sorted(os.listdir(d)) if f.endswith('.png')}
    if s == 'c_ep4_officer':
        # fa1 has plain (unlaced) boots and a different stride from fa2 / fa3 (Flow edit): the cycle uses fa3 and the
        # legs-mirrored fa3m as the two contacts, fa2 / fa2m as the two passing frames (laced boots throughout)
        st['walk_away'] = ['fa3', 'fa2', 'fa3m', 'fa2m']
        st.setdefault('hand', {})['fa2m'] = st['hand'].get('fa2')
        st['hand']['fa3m'] = st['hand'].get('fa3')
    json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
    print(s, len(st['anchor']), 'anchors')
