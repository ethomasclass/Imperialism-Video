"""SET 11 round-3 insert cards (Flow, Dec 4), cut at native resolution into tests/lookdev/assets/sprites/c_ep4_inserts/:
  hand_decree.png   the Marine's firm right hand gripping the folded decree (drawn, seal visible), khaki cuff
  hand_empty.png    the same hand, empty grip (green slightly off #00FF00: a wider key; the fingertip bump is drawn)
  pen_r3.png        the lawmaker's pen hand on an upright page, writer at the bottom
set.json 'cells' gains their sizes. The key: green dominance with a soft edge + despill (cut_sets.key), widened for the
off-green sheet; the largest connected figure only.
  python ep4/tools/cut_inserts_r3.py"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SRC = 'C:/15minhistorystyle/projects/American_Imperialism/ep4/flow/in/sprites/ep4_inserts_r3/'
OUT = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_ep4_inserts')
JOBS = [('insert_ep4_hand_decree.jpg', 'hand_decree', 0.10), ('insert_ep4_hand_grip_empty.jpg', 'hand_empty', 0.06),
        ('insert_ep4_pen_writing.jpg', 'pen_r3', 0.10)]


def key(path, lo):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = g - np.maximum(r, b)
    alpha = np.clip(1.0 - (green - lo) / 0.22, 0, 1)
    a[..., 1] = np.clip(g - np.clip(green, 0, 1) * 0.75, 0, 1)
    return a, alpha


st = json.load(open(os.path.join(OUT, 'set.json')))
for f, nm, lo in JOBS:
    rgb, al = key(SRC + f, lo)
    lab, n = nd.label(al > 0.5)
    sizes = nd.sum(np.ones_like(al), lab, range(1, n + 1))
    keep = nd.binary_dilation(lab == (int(np.argmax(sizes)) + 1), iterations=3)
    al = np.where(keep, al, 0)
    ys, xs = np.nonzero(al > 0.02)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    im = np.dstack([rgb[y0:y1, x0:x1], al[y0:y1, x0:x1]])
    Image.fromarray((im * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, nm + '.png'))
    st['cells'][nm] = {'w': int(x1 - x0), 'h': int(y1 - y0), 'src_box': [int(x0), int(y0), int(x1), int(y1)]}
    print(nm, x1 - x0, y1 - y0)
json.dump(st, open(os.path.join(OUT, 'set.json'), 'w'), indent=1)
