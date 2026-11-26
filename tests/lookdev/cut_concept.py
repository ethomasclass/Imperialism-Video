# Stand-in sprite sets from a Flow CONCEPT sheet (four full figures on one ground line, then a head close-up and
# swatches on the right, on cream): front, three-quarter (toward image-right), side (facing image-right), signature pose.
# Keys out the cream, cuts each figure at the ground line, and writes cells.json + set.json for render/cards_hook.py.
#   python tests/lookdev/cut_concept.py <sheet.jpg> <set_name> [--title]     (--title: blank a text title at top left)
import json, os, sys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, NAME = sys.argv[1], sys.argv[2]
TITLE = '--title' in sys.argv
OUT = os.path.join(HERE, 'assets', 'sprites', NAME)
os.makedirs(OUT, exist_ok=True)

im = Image.open(SRC).convert('RGB')
a = np.asarray(im).astype(int)
H, W, _ = a.shape
bg = np.median(np.concatenate([a[4:40, 4:40].reshape(-1, 3), a[4:40, -40:-4].reshape(-1, 3)]), 0)
dist = np.abs(a - bg).sum(2)
TOL = int(next((a_[6:] for a_ in sys.argv if a_.startswith("--tol=")), 28))
fg = dist > TOL

# the ground line: long thin dark rows low in the sheet
span = slice(int(W * 0.05), int(W * 0.7))
line_rows = [y for y in range(int(H * 0.7), H) if fg[y, span].mean() > 0.9]
if not line_rows:
    sys.exit('no ground line found')
LINE = min(line_rows)
fg[LINE:] = False
if TITLE:
    fg[:int(H * 0.125), :int(W * 0.5)] = False

# split figures by empty columns, keep the segments whose lowest pixel sits on the line (the close-up floats above)
cnt = fg[:LINE].sum(0)
occ = cnt > 2
segs, x = [], 0
while x < W:
    if occ[x]:
        x0 = x
        gap = 0
        while x < W and gap < 6:
            gap = 0 if occ[x] else gap + 1
            x += 1
        segs.append((x0, x - gap))
    else:
        x += 1
figs = []
for x0, x1 in segs:
    ys = np.where(fg[:LINE, x0:x1].any(1))[0]
    if len(ys) and ys.max() > LINE - 20 and x1 - x0 > 40 and fg[LINE - 3:LINE, x0:x1].sum() > 20:
        figs.append((x0, x1, ys.min()))
print('figures found:', len(figs), figs)
if len(figs) < 4:
    sys.exit('expected four figures on the line')
figs = figs[:4]

cells = []
for nm, (x0, x1, y0) in zip(('f', 'q', 's', 'p'), figs):
    x0, x1, y0 = max(x0 - 4, 0), min(x1 + 4, W), max(y0 - 4, 0)
    sub = fg[y0:LINE, x0:x1]
    # keep only what is joined to the feet (drops the head close-up sitting beside the pose figure)
    keep = np.zeros_like(sub)
    sh, sw = sub.shape
    q = deque((sh - 1 - k, xx) for k in range(3) for xx in np.where(sub[sh - 1 - k])[0])
    for yy, xx in q:
        keep[yy, xx] = True
    while q:
        yy, xx = q.popleft()
        for ny in (yy - 1, yy, yy + 1):
            for nx in (xx - 1, xx, xx + 1):
                if 0 <= ny < sh and 0 <= nx < sw and sub[ny, nx] and not keep[ny, nx]:
                    keep[ny, nx] = True
                    q.append((ny, nx))
    ys, xs = np.where(keep)
    y0, x1, x0 = y0 + max(ys.min() - 4, 0), x0 + min(xs.max() + 5, sw), x0 + max(xs.min() - 4, 0)
    fg[:, :] = fg
    sub = keep[ys.min() - min(ys.min(), 4):, max(xs.min() - 4, 0):min(xs.max() + 5, sw)]
    m = Image.fromarray((sub * 255).astype(np.uint8))
    m = Image.fromarray(np.pad(np.asarray(m), 2))               # a clear border so the outside floods as one region
    ImageDraw.floodfill(m, (0, 0), 128)
    arr = np.asarray(m).copy()
    d = np.pad(dist[y0:LINE, x0:x1], 2)
    # enclosed pockets: cream that is the background seen through (between arm and body) is dropped, anything else
    # (a cream book page, a light shirt patch) is kept
    hole = arr == 0
    seen = np.zeros_like(hole)
    hh, ww = hole.shape
    for sy, sx in np.argwhere(hole):
        if seen[sy, sx]:
            continue
        q, reg = deque([(sy, sx)]), []
        seen[sy, sx] = True
        while q:
            y, x_ = q.popleft()
            reg.append((y, x_))
            for ny, nx in ((y + 1, x_), (y - 1, x_), (y, x_ + 1), (y, x_ - 1)):
                if 0 <= ny < hh and 0 <= nx < ww and hole[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        ry, rx = np.array(reg).T
        arr[ry, rx] = 128 if (len(reg) > 150 and d[ry, rx].mean() < 30) else 255
    alpha = np.where(arr == 255, 255, 0).astype(np.uint8)[2:-2, 2:-2]
    al = Image.fromarray(alpha).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.6))   # 1 px in: no cream fringe
    rgba = im.crop((x0, y0, x1, LINE)).convert('RGBA')
    rgba.putalpha(al)
    bb = rgba.getbbox()
    rgba = rgba.crop((bb[0], bb[1], bb[2], rgba.height))          # keep the bottom at the ground line for every cell
    rgba.save(os.path.join(OUT, nm + '.png'))
    cells.append(dict(name=nm, group='c', w=rgba.width, h=rgba.height, ref=float(rgba.height)))
json.dump(cells, open(os.path.join(OUT, 'cells.json'), 'w'), indent=1)
json.dump({
    'stand': 'f',
    'turn': [[0, 'f', False], [-45, 'q', False], [45, 'q', True], [-90, 's', False], [90, 's', True],
             [-135, 's', False], [135, 's', True], [180, 'f', False]],
    'walk': ['q'], 'walk_side': ['s'],
    'poses': {'gesture': 'p'},
    'widen': {},
    'note': 'STAND-IN from one concept sheet (front, three-quarter, side, signature pose); no walk or back drawings yet',
}, open(os.path.join(OUT, 'set.json'), 'w'), indent=1)
print('wrote', OUT, [(c['name'], c['w'], c['h']) for c in cells])
