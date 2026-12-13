"""Grip points (the drawn right-hand pinch) on the officer's walk / pose cells: the skin blobs below the belt, the one
furthest image-right (his right hand, seen from behind). Writes set.json 'hand' {cell: [[x, y]]} (cell px, y down) and
an overlay check sheet. P2 / P3 (two hands): both blobs, left to right -> hand [[l], [r]].
  python ep4/tools/officer_grips.py [sheet.jpg]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
D = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_ep4_officer')
st = json.load(open(os.path.join(D, 'set.json'), encoding='utf-8'))
hand, tiles = {}, []
cells = ['fa1', 'fa2', 'fa3'] + [f'ha{i}' for i in range(1, 7)] + ['pa1', 'pa2', 'pa3', 'pb1', 'pb2', 'pb3', 'pc1', 'pc2', 'pc3']
for c in cells:
    p = os.path.join(D, c + '.png')
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert('RGBA')
    a = np.asarray(im).astype(float)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    skin = (al > 128) & (r > 170) & (r - g > 25) & (r - g < 90) & (g - b > 10) & (b < 170)
    H = a.shape[0]
    skin[:int(H * 0.35)] = False                     # below the collar: hands only
    lab, n = nd.label(nd.binary_opening(skin, iterations=2))
    blobs = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(xs) > 150:
            blobs.append((xs.mean(), ys.mean(), len(xs)))
    blobs.sort()
    if c[:2] in ('pb', 'pc') and len(blobs) >= 2:
        pts = [blobs[0], blobs[-1]]
    else:
        pts = blobs[-1:]
    hand[c] = [[int(x), int(y)] for x, y, _ in pts]
    t = im.copy()
    d = ImageDraw.Draw(t)
    for x, y, _ in pts:
        d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=(255, 0, 0, 255), width=5)
    t.thumbnail((260, 400))
    tiles.append(t)
    print(c, hand[c], [(int(x), int(y), s) for x, y, s in blobs])
st['hand'] = hand
json.dump(st, open(os.path.join(D, 'set.json'), 'w'), indent=1)
W = sum(t.width for t in tiles)
sh = Image.new('RGB', (W, 400), (90, 90, 90))
x = 0
for t in tiles:
    sh.paste(t, (x, 0), t)
    x += t.width
sh.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'ep4', 'cards_scan', 'officer_grips.jpg'), quality=85)
