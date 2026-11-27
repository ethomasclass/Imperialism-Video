"""Cut the Flow student sheets (three seated students per 16:9 image on #00FF00) into transparent cards for lecture.py.

  python cut_students.py <S1.jpg> <S2.jpg> [<S3.jpg>]     -> back_1..6.png (S1, S2), front_1..3.png (S3), next to this file
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))


def key(im):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = g - np.maximum(r, b)
    alpha = np.clip(1.0 - (green - 0.10) / 0.22, 0, 1)
    a[..., 1] = np.clip(g - np.clip(green, 0, 1) * 0.65, 0, 1)
    return a, alpha


def cut(path, prefix, start):
    im = Image.open(path)
    a, al = key(im)
    H, W = al.shape
    n = start
    for c in range(3):
        x0, x1 = W * c // 3, W * (c + 1) // 3
        m = al[:, x0:x1] > 0.5
        lab, k = nd.label(m)
        if not k:
            continue
        sizes = nd.sum(m, lab, range(1, k + 1))
        keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 0.02 * sizes.max()])
        ys, xs = np.where(keep)
        y0, y1, xa, xb = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgba = np.dstack([a[y0:y1, x0 + xa:x0 + xb], (al[y0:y1, x0 + xa:x0 + xb] * keep[y0:y1, xa:xb])])
        Image.fromarray((rgba * 255).astype(np.uint8), 'RGBA').save(os.path.join(HERE, f'{prefix}_{n}.png'))
        print(prefix, n, xb - xa, y1 - y0)
        n += 1
    return n


if __name__ == '__main__':
    n = cut(sys.argv[1], 'back', 1)
    cut(sys.argv[2], 'back', n)
    if len(sys.argv) > 3:
        cut(sys.argv[3], 'front', 1)
