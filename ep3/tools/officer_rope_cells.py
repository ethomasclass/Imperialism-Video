# Ep 3 cold open (round 4): the officer18 rope cells without the drawn rope, and the fist anchor per cell.
#   python ep3/tools/officer_rope_cells.py
# Writes <cell>n.png next to pa1..pb3 in tests/lookdev/assets/sprites/c_officer18/ (the drawn rope erased: olive
# pixels, R ~ G, B ~ half) and prints the fist anchors (pixel x, y in the cell, y down): the point where the drawn rope
# enters the uppermost fist (the topmost rope pixel within 3 px of skin). balangiga.py keeps them in OFF_FIST; the 3D
# rope ends there, just behind the card along the view ray, so the drawn fist covers its end.
import os, sys
from PIL import Image

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests', 'lookdev', 'assets', 'sprites', 'c_officer18')


def is_rope(p):
    r, g, b, a = p
    return a > 0 and abs(r - g) <= 14 and b < 0.78 * g and 50 <= r <= 175


def is_skin(p):
    r, g, b, a = p
    return a > 200 and r - g > 35 and g - b > 15


def officer():
  out = {}
  for c in ('pa1', 'pa2', 'pa3', 'pb1', 'pb2', 'pb3'):
    im = Image.open(os.path.join(D, c + '.png')).convert('RGBA')
    W, H = im.size
    px = im.load()
    rope = [(x, y) for y in range(H) for x in range(W) if is_rope(px[x, y])]
    rs = set(rope)
    # the drawn rope: 8-connected olive components of 40+ px (cap braid / hair pixels are small specks)
    seen, comps = set(), []
    for q in rope:
        if q in seen:
            continue
        st, comp = [q], []
        seen.add(q)
        while st:
            a = st.pop()
            comp.append(a)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (a[0] + dx, a[1] + dy)
                    if n in rs and n not in seen:
                        seen.add(n)
                        st.append(n)
        comps.append(comp)
    main = [q for cp in comps if len(cp) >= 40 for q in cp]
    best = None
    for x, y in main:
        if any(is_skin(px[x + dx, y + dy]) for dx in (-3, -2, -1, 0, 1, 2, 3) for dy in (-3, 0, 3)
               if 0 <= x + dx < W and 0 <= y + dy < H):
            if best is None or y < best[1]:
                best = (x, y)
    er = im.copy()
    ep = er.load()
    for x, y in rope:
        ep[x, y] = (0, 0, 0, 0)
    for x, y in rope:                                           # the rope's soft edge pixels next to it
        for dx in (-1, 1):
            q = (x + dx, y)
            if 0 <= q[0] < W and q not in rs:
                r, g, b, a = ep[q]
                if a < 200 and abs(r - g) <= 30:
                    ep[q] = (0, 0, 0, 0)
    er.save(os.path.join(D, c + 'n.png'))
    out[c] = best
    print(c, (W, H), 'rope px', len(rope), 'fist entry', best)
  print('OFF_FIST =', out)


# ---------------------------------------------------------------- (Dec 1) any set: the drawn rope ABOVE the fists
def erase_thin_rope(path_in, path_out, width=17, min_px=40):
    """Erase the drawn rope above the hands in a rope-pull cell (us_c9 P7, the pa77 haulers), whatever its colour: the
    part that runs up off the cell, where the scene's 3D rope continues (a drawn rope there fighting the 3D one was the
    'weird arm' of the cold open). Rope = the THIN part of the figure (gone under an opening `width` px wide), not
    skin, above the top hand (the first rows with 15+ skin px, + 2 % of the height), in pieces of `min_px`+. A tail
    hanging below the hands stays as drawn (it sits in front of the body). Returns (size, rope px, fist entry): the
    topmost rope pixel within 3 px of skin = where the 3D rope should end. Colour rules were tried and dropped: the
    ropes share their tans with sleeves and breeches."""
    import numpy as np
    from scipy import ndimage as nd
    im = Image.open(path_in).convert('RGBA')
    A = np.asarray(im).astype(int)
    r, g, b, a = A[..., 0], A[..., 1], A[..., 2], A[..., 3]
    H = A.shape[0]
    solid = a > 40
    yy, xx = np.ogrid[-(width // 2):width // 2 + 1, -(width // 2):width // 2 + 1]
    disk = xx * xx + yy * yy <= (width // 2) ** 2
    thin = solid & ~nd.binary_opening(solid, structure=disk)
    skin = (a > 160) & (r - g > 38) & (g - b > 12) & (r > 120)          # (the straw ropes run r - g ~20-32)
    skin = nd.binary_opening(skin, iterations=1)
    rows = np.nonzero(skin.sum(1) >= 15)[0]
    ytop = int(rows[0] + 0.02 * H) if len(rows) else int(0.3 * H)
    near_skin = nd.binary_dilation(skin, iterations=2)
    cand = thin & ~near_skin
    cand[ytop:] = False
    lab, n = nd.label(cand)
    rope = np.zeros_like(cand)
    if n:
        sz = nd.sum(cand, lab, range(1, n + 1))
        rope = np.isin(lab, [i + 1 for i, s_ in enumerate(sz) if s_ >= min_px])
    ys, xs = np.nonzero(nd.binary_dilation(rope, iterations=2) & nd.binary_dilation(skin, iterations=3))
    fist = (int(xs[np.argmin(ys)]), int(ys.min())) if len(ys) else None
    kill = nd.binary_dilation(rope, iterations=1) & ~skin
    out = A.copy()
    out[kill] = 0
    res = Image.fromarray(out.astype(np.uint8), 'RGBA')
    res.save(path_out)                                # same canvas as the cell: the fist px stay valid in both
    return im.size, int(rope.sum()), fist


if __name__ == '__main__':
    # python ep3/tools/officer_rope_cells.py                       the officer18 cells (olive rope), as before
    # python ep3/tools/officer_rope_cells.py <set> <cell> [...]   any set: writes <cell>n.png, prints the fists
    if len(sys.argv) > 2:
        d = os.path.join(os.path.dirname(D), 'c_' + sys.argv[1])
        fists = {}
        for c in sys.argv[2:]:
            size, n, fist = erase_thin_rope(os.path.join(d, c + '.png'), os.path.join(d, c + 'n.png'))
            fists[c] = fist
            print(c, size, 'rope px', n, 'fist entry', fist)
        print('FIST =', fists)
    else:
        officer()
