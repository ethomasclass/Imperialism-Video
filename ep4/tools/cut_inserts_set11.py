"""SET 11 insert cards from h_inserts2_1917.jpg (2752x1536, two drawings on #00FF00), cut at native resolution:
  hand_walk.png  the officer's right hand hanging at the hip, khaki cuff (top-left), empty pinch grip (no paper drawn)
  pen.png        the lawmaker's pen hand (black frock-coat sleeve, white cuff) with the drawn page under it
into tests/lookdev/assets/sprites/c_ep4_inserts/ with set.json: 'grip' = the pinch point (px, y down) on hand_walk,
'nib' = the pen tip on pen.png, 'cuff' = the sleeve-edge pivot on hand_walk.
  python ep4/tools/cut_inserts_set11.py
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'lookdev'))
from cut_sets import key  # noqa: E402
SRC = 'C:/15minhistorystyle/projects/American_Imperialism/ep4/flow/in/h_inserts2_1917.jpg'
OUT = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_ep4_inserts')
os.makedirs(OUT, exist_ok=True)
rgb, a = key(SRC)
lab, n = nd.label(a > 0.5)
sizes = nd.sum(np.ones_like(a), lab, range(1, n + 1))
big = [i + 1 for i in np.argsort(sizes)[::-1][:2]]
boxes = sorted([(nd.find_objects((lab == i).astype(int))[0], i) for i in big], key=lambda t: t[0][1].start)
st = {'cells': {}}
for (sl, i), nm in zip(boxes, ('hand_walk', 'pen')):
    m = nd.binary_dilation(lab == i, iterations=3)
    al = np.where(m, a, 0)
    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    y0, x0 = max(0, y0 - 4), max(0, x0 - 4)
    y1, x1 = min(a.shape[0], y1 + 4), min(a.shape[1], x1 + 4)
    im = np.dstack([rgb[y0:y1, x0:x1], al[y0:y1, x0:x1]])
    Image.fromarray((im * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, nm + '.png'))
    st['cells'][nm] = {'w': x1 - x0, 'h': y1 - y0, 'src_box': [x0, y0, x1, y1]}
    print(nm, x1 - x0, y1 - y0)
json.dump(st, open(os.path.join(OUT, 'set.json'), 'w'), indent=1)
