"""SET 6 sprite data (Miraflores Locks): head-and-torso anchors (as set11_anchors.py) for the 1999 sets, plus the
halyard fist points for the rope cells. No rope is drawn on the P1 / P2 sheets (fists only), so nothing is erased:
the 3D halyard ends at set.json 'fist' {cell: [[x, y], ...]} (px, y down; the highest fist first; pa1 has two raised
fists, left and right). The pull sets have no standing cell: 'stand' is set to pa2 (top fist at about head height),
so the kit's card_scale keeps them at body height.
  python ep4/tools/set06_anchors.py"""
import json, os
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SPR = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
SETS = ['c_ep4_official1999', 'c_ep4_sailor1999', 'c_ep4_panama1999']


def alpha(p):
    return np.asarray(Image.open(p).convert('RGBA'))[..., 3] > 128


def anchor(a):
    h = a.shape[0]
    ys, xs = np.nonzero(a[int(h * 0.08):int(h * 0.45)])
    return float(xs.mean()) if len(xs) else a.shape[1] / 2


def top_fist(a, x0=0, x1=None):
    sub = a[:, x0:x1]
    rows = np.nonzero(sub.any(1))[0]
    if not len(rows):
        return None
    y0 = rows[0]
    band = sub[y0:y0 + max(6, int(a.shape[0] * 0.035))]      # the fist: the top ~3.5 % of the figure there
    ys, xs = np.nonzero(band)
    return [round(float(xs.mean()) + x0, 1), round(float(ys.mean() + y0), 1)]


for s in SETS:
    d = os.path.join(SPR, s)
    st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
    st['anchor'] = {}
    fists = {}
    for f in sorted(os.listdir(d)):
        if not f.endswith('.png'):
            continue
        a = alpha(os.path.join(d, f))
        c = f[:-4]
        st['anchor'][c] = round(anchor(a), 1)
        if c.startswith('pa'):
            w = a.shape[1]
            if c == 'pa1':
                fl = [top_fist(a, 0, w // 2), top_fist(a, w // 2, w)]
                fists[c] = sorted([q for q in fl if q], key=lambda q: q[1])
            else:
                # the 3/4 hand-over-hand cells: the upper fist is the topmost alpha right of the head (x > anchor +
                # 12 % w), the lower is the rightmost alpha in rows 25-60 %; the halyard runs through both
                ax = int(st['anchor'][c] + 0.12 * w)
                up = top_fist(a, ax, w)
                h = a.shape[0]
                band = a[int(h * 0.25):int(h * 0.60)]
                ys, xs = np.nonzero(band)
                xm = xs.max()
                sel = xs > xm - 0.04 * w
                lo = [round(float(xs[sel].mean()), 1), round(float(ys[sel].mean()) + int(h * 0.25), 1)]
                fists[c] = [q for q in (up, lo) if q]
    if fists:
        st['fist'] = fists
        st['stand'] = 'pa2'
    json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
    print(s, len(st['anchor']), 'anchors', fists)
