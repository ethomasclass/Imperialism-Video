"""Tonal check of the SET 4/5 stills (look-audit numbers): luma median, 2nd / 98th percentiles and the range.
  python ep4/tools/set04_values.py <stills dir>"""
import os, sys
import numpy as np
from PIL import Image
d = sys.argv[1]
for f in sorted(os.listdir(d)):
    if f.endswith('.png'):
        a = np.asarray(Image.open(os.path.join(d, f)).convert('RGB')).astype(float) / 255
        y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
        lo, med, hi = np.percentile(y, [2, 50, 98])
        print(f'{f:28s} median {med:.2f}  p2 {lo:.2f}  p98 {hi:.2f}  range {hi - lo:.2f}')
