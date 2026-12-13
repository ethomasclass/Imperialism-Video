"""tile stills: python ep4/tools/set23_grid.py out.jpg cols width file..."""
import sys
from PIL import Image
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ims = [Image.open(f).convert('RGB') for f in sys.argv[4:]]
ims = [i.resize((w, int(i.height * w / i.width)), Image.LANCZOS) for i in ims]
h = ims[0].height
s = Image.new('RGB', (c * w, h * ((len(ims) + c - 1) // c)))
for k, i in enumerate(ims):
    s.paste(i, (k % c * w, k // c * h))
s.save(o, quality=90)
