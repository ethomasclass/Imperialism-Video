"""Split the round-3 pen insert (pen_r3.png: an upright page, the writer's hand from the bottom) into three layers so the
hand can write while the page stays still (s11_06):
  pen_page.png   the page alone: the hand painted out with the paper colour, line 3 cleared right of the nib and the lines
                 below it cleared (he is writing line 3: nothing is written under it yet)
  pen_hand.png   the hand, cuff, sleeve and pen alone (the text removed by a morphological opening of the non-paper mask)
  pen_ink.png    the ink of line 3 from the nib to +INK px: revealed left to right as the hand moves (the growing line)
set.json 'pen': nib px, line band, ink width.
  python ep4/tools/pen_layers_r3.py"""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
D = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites', 'c_ep4_inserts')
NIB = (795, 282)
LINE3 = (282, 372)        # rows of the line being written
INK = 200                 # px written during the shot (~3 cm)
im = np.asarray(Image.open(os.path.join(D, 'pen_r3.png')).convert('RGBA')).astype(np.float32)
rgb, a = im[..., :3], im[..., 3]
h, w = a.shape
lum = rgb.mean(2)
paper_px = rgb[(lum > 200) & (a > 200)]
paper = np.median(paper_px, axis=0)
non_paper = ((np.abs(rgb - paper).sum(2) > 60) | (rgb[..., 2] > paper[2] + 16)) & (a > 200)   # (+ the white cuff)
body = nd.binary_opening(non_paper, structure=np.ones((17, 17)))          # text strokes vanish, hand / pen / sleeve stay
lab, n = nd.label(body)
sizes = nd.sum(np.ones_like(a), lab, range(1, n + 1))
keep = np.isin(lab, [i + 1 for i in np.argsort(sizes)[::-1][:3] if sizes[i] > 4000])
hand = nd.binary_dilation(keep, iterations=4) & (a > 10)
hand = nd.binary_fill_holes(hand)
# the page
page = rgb.copy()
page[hand] = paper
ink = (lum < 150) & ~hand
clear = np.zeros_like(hand)
clear[LINE3[0]:LINE3[1], NIB[0]:] = True                       # line 3 right of the nib
clear[LINE3[1]:, :] = True                                     # everything below line 3
page[clear & ink] = paper
page[clear & (np.abs(rgb - paper).sum(2) > 40) & ~hand] = paper
Image.fromarray(np.dstack([page, a]).astype(np.uint8), 'RGBA').save(os.path.join(D, 'pen_page.png'))
Image.fromarray(np.dstack([rgb, np.where(hand, a, 0)]).astype(np.uint8), 'RGBA').save(os.path.join(D, 'pen_hand.png'))
inkim = np.zeros((h, w, 4), np.float32)
band = np.zeros_like(hand)
band[LINE3[0]:LINE3[1], NIB[0]:NIB[0] + INK] = True
alpha = np.clip((200 - lum) / 120, 0, 1) * band * ~hand
inkim[..., :3] = rgb
inkim[..., 3] = alpha * 255
Image.fromarray(inkim.astype(np.uint8), 'RGBA').save(os.path.join(D, 'pen_ink.png'))
st = json.load(open(os.path.join(D, 'set.json')))
st['pen'] = {'nib': list(NIB), 'line3': list(LINE3), 'ink': INK, 'w': w, 'h': h, 'paper': [round(float(v)) for v in paper]}
json.dump(st, open(os.path.join(D, 'set.json'), 'w'), indent=1)
print('pen layers', w, h, 'paper', paper.round(), 'hand px', int(hand.sum()))
