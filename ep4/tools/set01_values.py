"""Value check (BUILD_BRIEF_EP4_v2 section 6 D) on stills:  python ep4/tools/set01_values.py <png> ...
Also writes a 160 px greyscale thumbnail strip next to the first file when --thumb <out.jpg> is given."""
import sys, numpy as np
from PIL import Image
args = sys.argv[1:]
thumb = None
if '--thumb' in args:
    i = args.index('--thumb')
    thumb = args[i + 1]
    args = args[:i] + args[i + 2:]
ims = []
for f in args:
    im = Image.open(f).convert('L')
    a = np.asarray(im, dtype=float) / 255
    lo, mid, hi = np.percentile(a, [2, 50, 98])
    print(f"{f.replace(chr(92), '/').split('/')[-1]}: P2 {lo:.2f}  median {mid:.2f}  P98 {hi:.2f}  range {hi - lo:.2f}",
          'FLAT' if hi - lo < 0.55 else '', 'MURKY' if hi < 0.60 else '', 'CLIPPED' if hi > 0.97 or lo < 0.03 else '')
    ims.append(im.resize((160, 90), Image.LANCZOS))
if thumb and ims:
    sh = Image.new('L', (160 * len(ims), 90))
    for k, im in enumerate(ims):
        sh.paste(im, (k * 160, 0))
    sh.save(thumb, quality=90)
