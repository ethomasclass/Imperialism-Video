# Ep 3 cold open (round 5): 3x crisp upscales of the officer18 rope cells (pa1n..pb3n) for bell2018, where his fist and
# forearm sit near the 85 mm lens and the 690 px cells were magnified 3-6x (soft). Flat-colour art: premultiplied
# Lanczos 3x, an unsharp mask on the colour, the alpha edge tightened. Writes c_officer18/hi3/<cell>.png (same names,
# same aspect, so the hook's card size is unchanged; balangiga.py swaps the image in and scales OFF_FIST by 3).
#   python ep3/tools/officer_hires_cells.py
import os
import numpy as np
from PIL import Image, ImageFilter

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests', 'lookdev', 'assets', 'sprites', 'c_officer18')
K = 3
os.makedirs(os.path.join(D, 'hi3'), exist_ok=True)
for c in ('pa1n', 'pa2n', 'pa3n', 'pb1n', 'pb2n', 'pb3n'):
    im = Image.open(os.path.join(D, c + '.png')).convert('RGBA')
    a = np.asarray(im).astype(np.float32) / 255.0
    W, H = im.size
    # bleed the solid interior colour outward over the soft edge (the edge pixels carry halo / erased-rope tints)
    rgb, m = a[..., :3].copy(), (a[..., 3] > 0.92).astype(np.float32)
    for _ in range(12):
        acc, wt = np.zeros_like(rgb), np.zeros_like(m)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                acc += np.roll(np.roll(rgb * m[..., None], dy, 0), dx, 1)
                wt += np.roll(np.roll(m, dy, 0), dx, 1)
        fill = (m == 0) & (wt > 0)
        rgb[fill] = acc[fill] / wt[fill][:, None]
        m = np.maximum(m, fill.astype(np.float32))
    up_rgb = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8), 'RGB').resize((W * K, H * K), Image.LANCZOS)
    rgb_im = up_rgb.filter(ImageFilter.UnsharpMask(radius=2.2, percent=90, threshold=2))
    al = np.asarray(Image.fromarray((a[..., 3] * 255).astype(np.uint8), 'L').resize((W * K, H * K), Image.LANCZOS)).astype(np.float32) / 255.0
    al2 = np.clip((al - 0.5) * 2.2 + 0.5, 0, 1)
    out = np.dstack([np.asarray(rgb_im), (al2 * 255).astype(np.uint8)])
    Image.fromarray(out, 'RGBA').save(os.path.join(D, 'hi3', c + '.png'))
    print(c, (W, H), '->', (W * K, H * K))
