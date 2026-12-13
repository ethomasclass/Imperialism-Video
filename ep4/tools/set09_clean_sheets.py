"""SET 9: clean the cavalry Flow sheets before cutting (the originals in <P>/ep4/flow/in are not touched).
E1: paint out the stray leg fragments (keep the three biggest figures). E1_10th: the middle of the sheet holds an
oversized rider drawn over figure 2: keep figures 1 and 3 only (FINISH_BRIEF: "rescale or skip it").
  python ep4/tools/set09_clean_sheets.py   -> tests/flow_src/ep4_cav_clean/sprite_ep4_cavalry1916_E1.png, ..._E1_10th.png"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SRC = 'C:/15minhistorystyle/projects/American_Imperialism/ep4/flow/in/sprites/ep4_cavalry1916/'
DST = os.path.join(ROOT, 'tests', 'flow_src', 'ep4_cav_clean')
os.makedirs(DST, exist_ok=True)


def comps(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    fg = ~((g > 140) & (g - r > 50) & (g - b > 50))
    fg = ndimage.binary_opening(fg, iterations=2)
    lab, n = ndimage.label(fg)
    sl = ndimage.find_objects(lab)
    return lab, [(i + 1, int((lab[s] == i + 1).sum()), s) for i, s in enumerate(sl)]


for name, keep in (('E1', 'big3'), ('E1_10th', 'ends')):
    a = np.asarray(Image.open(SRC + f'sprite_ep4_cavalry1916_{name}.jpg').convert('RGB')).copy()
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    if name == 'E1':          # the strays hang under and beside the middle horse's raised foreleg
        a[(yy >= 1100) | ((xx >= 1562) & (xx < 1800) & (yy >= 925))] = (0, 255, 0)
    else:                     # the oversized rider and the smear that touches figure 1's ears
        a[((xx >= 935) & (xx < 1870)) | ((xx >= 850) & (xx < 1870) & (yy <= 700)) | ((xx >= 880) & (xx < 1870) & (yy <= 735))] = (0, 255, 0)
    lab, cs = comps(a)
    cs.sort(key=lambda c: -c[1])
    if keep == 'big3':
        ok = [c[0] for c in cs[:3]]
    else:
        big = [c for c in cs if c[1] > 0.02 * cs[0][1]]
        big.sort(key=lambda c: c[2][1].start)
        ok = [big[0][0], big[-1][0]]
    print(name, [(c[1], c[2][1].start, c[2][1].stop, c[2][0].start, c[2][0].stop) for c in cs[:6]], 'keep', ok)
    m = np.isin(lab, ok)
    m = ndimage.binary_dilation(m, iterations=6)
    a[~m] = (0, 255, 0)
    Image.fromarray(a).save(os.path.join(DST, f'sprite_ep4_cavalry1916_{name}.png'))
