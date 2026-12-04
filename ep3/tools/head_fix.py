"""Head-scale fix for Flow's big-headed figures (Dec 1; FACINGS_V3.md proportion rule: adults 7-7.5 heads).

Flow pulls heads big (Kawit v2 front views 6.2-6.8 heads). The cutter's per-set '_headscale' shrinks the region above
the neck line about the neck point, the same factor for every cell of a set, so the turn table and walks stay one person.

  ratio(im)               total height / (top of head or hat -> neck). The neck is the narrowest run, through the head's
                          own column, in the band 7-22 % of a standing figure's height below the top (the ch 3 agent's
                          measure; compare FRONT views: the profile reads the neck low).
  fix(im, k, hs=None)     the head (the piece above the neck line that holds the neck run, so a hand raised clear of the
                          head is not shrunk) scaled by k about the neck point, blended over BLEND rows at the neck.
  k_for(r, target=7.2)    the factor that brings a figure measured r heads to `target`: k = (r - 1) / (target - 1)
  python ep3/tools/head_fix.py <cell.png> [k]     prints the ratio (and the ratio after k); writes <cell>_hf.png
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

BLEND = 4          # rows either side of the neck line cross-faded between the old and the scaled head


def _alpha(im):
    return np.asarray(im.convert('RGBA'))[..., 3].astype(np.float32) / 255.0


def neck(im, hs=None, top=None):
    """(neck row, neck centre x, top row) of a figure image. hs = the height a standing figure has in this image's
    pixels (for seated / crouched poses; default: the figure's own height). top = the head's top row if not the
    figure's top (a raised hat or flag above the head)."""
    a = _alpha(im) > 0.5
    rows = np.nonzero(a.any(1))[0]
    if not len(rows):
        return None
    t = int(rows[0]) if top is None else int(top)
    hs = float(hs or (rows[-1] - t + 1))
    # the head's column: centre of the solid pixels in the top 4 % of a standing height
    ys, xs = np.nonzero(a[t:t + max(3, int(0.04 * hs))])
    cx = int(np.median(xs)) if len(xs) else a.shape[1] // 2
    best = None
    for y in range(t + int(0.07 * hs), min(a.shape[0], t + int(0.22 * hs))):
        row = a[y]
        # the run of solid pixels through (or nearest to) the head column
        on = np.nonzero(row)[0]
        if not len(on):
            continue
        c = cx if row[cx] else int(on[np.argmin(np.abs(on - cx))])
        l = c
        while l > 0 and row[l - 1]:
            l -= 1
        r = c
        while r < len(row) - 1 and row[r + 1]:
            r += 1
        w = r - l + 1
        if best is None or w < best[0]:
            best = (w, y, (l + r) // 2)
        cx = (l + r) // 2                      # follow the neck as it leans
    if best is None:
        return None
    return best[1], best[2], t


def ratio(im, hs=None, top=None):
    n = neck(im, hs, top)
    if n is None:
        return None
    a = _alpha(im) > 0.5
    rows = np.nonzero(a.any(1))[0]
    return (rows[-1] - rows[0] + 1) / max(1, n[0] - n[2])


def k_for(r, target=7.2):
    return min(1.0, (r - 1) / (target - 1))


def fix(im, k, hs=None, top=None, nk=None):
    """scale the head by k about the neck point. nk = (neck row, neck x) to override the search."""
    if k is None or abs(k - 1) < 1e-3:
        return im
    im = im.convert('RGBA')
    A = np.asarray(im).astype(np.float32)
    H, W = A.shape[:2]
    n = neck(im, hs, top)
    if nk is None:
        if n is None:
            return im
        ny, nx = n[0], n[1]
    else:
        ny, nx = nk
    t = n[2] if n else 0
    a = A[..., 3] > 127
    # the head lives in a box over the neck: rows from its top (less a hat's margin), columns within 0.75 head
    # heights of the neck x (wide brims fit; a flag or basket held above / an arm beside the head stays as drawn)
    hh = max(8, ny - t)
    box = np.zeros_like(a)
    box[max(0, t - 4):, max(0, nx - int(0.75 * hh)):nx + int(0.75 * hh) + 1] = True
    a &= box
    # the head piece: solid pixels above ny + BLEND connected to the neck run (a raised hand clear of the head stays)
    up = a.copy()
    up[ny + BLEND + 1:] = False
    lab, _ = nd.label(up)
    seeds = lab[ny, max(0, nx - 2):nx + 3]
    ids = [i for i in np.unique(seeds) if i]
    if not ids:
        return im
    head = np.isin(lab, ids)
    head = nd.binary_dilation(head, iterations=2) & (A[..., 3] > 0) & box
    head[ny + BLEND + 1:] = False
    # the head layer, scaled about (nx, ny)
    layer = A * head[..., None]
    L = Image.fromarray(layer.astype(np.uint8), 'RGBA')
    w2, h2 = max(1, round(W * k)), max(1, round(H * k))
    Ls = L.resize((w2, h2), Image.LANCZOS)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ox, oy = round(nx - nx * k), round(ny - ny * k)
    canvas.paste(Ls, (ox, oy))
    S = np.asarray(canvas).astype(np.float32)
    # weights per row: above ny - BLEND the scaled head only, below ny + BLEND the original only
    y = np.arange(H, dtype=np.float32)[:, None]
    wS = np.clip((ny + BLEND - y) / (2.0 * BLEND), 0, 1)
    base = A.copy()
    base[head] = 0                                          # the old head comes off above the blend
    # and its faint halo (alpha < 0.5 left by the key's soft edge, up to ~8 px over the hair)
    halo = box & (A[..., 3] < 128) & (y < ny - BLEND)
    base[halo] = 0
    keep = np.where(head[..., None], (1 - wS)[..., None] * A, base)   # in the blend band the old neck fades out
    keep = np.where((y > ny + BLEND)[..., None], A, keep)
    # composite the scaled head over what is left (premultiplied "over")
    sa = S[..., 3:4] / 255.0
    ka = keep[..., 3:4] / 255.0
    out_a = sa + ka * (1 - sa)
    out_rgb = (S[..., :3] * sa + keep[..., :3] * ka * (1 - sa)) / np.maximum(out_a, 1e-6)
    out = np.dstack([out_rgb, out_a * 255.0])
    out[..., 3][out[..., 3] < 6] = 0
    res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')
    bb = res.getbbox()
    return res.crop(bb) if bb else res


if __name__ == '__main__':
    im = Image.open(sys.argv[1]).convert('RGBA')
    r = ratio(im)
    print('ratio', round(r, 2), 'neck', neck(im), 'suggested k', round(k_for(r), 3))
    if len(sys.argv) > 2:
        k = float(sys.argv[2])
        out = fix(im, k)
        print('after', round(ratio(out), 2))
        out.save(sys.argv[1][:-4] + '_hf.png')


def body_top(im):
    """(standing poses with a flag / hat / basket held above the head) the head's top row: up the column through the
    torso from mid-height until two clear rows (the gap between the hair and what is held above it). None if the
    column never clears (the object touches the head)."""
    a = _alpha(im) > 0.5
    H = a.shape[0]
    y0 = int(H * 0.5)
    xs = np.nonzero(a[y0])[0]
    if not len(xs):
        return None
    # the torso's column: the middle of the widest run at mid-height
    runs, s = [], xs[0]
    for p, q in zip(xs, list(xs[1:]) + [None]):
        if q is None or q != p + 1:
            runs.append((s, p))
            s = q
    l, r = max(runs, key=lambda t: t[1] - t[0])
    cx = (l + r) // 2
    for y in range(y0, 1, -1):
        band = a[y - 2:y, max(0, cx - 3):cx + 4]
        if not band.any():
            return y
        # follow the body as it narrows (neck / head): re-centre on the run at this row
        row = a[y]
        if row[cx]:
            ll = cx
            while ll > 0 and row[ll - 1]:
                ll -= 1
            rr = cx
            while rr < len(row) - 1 and row[rr + 1]:
                rr += 1
            if rr - ll < 0.5 * (r - l):               # within the neck / head: follow it
                cx = (ll + rr) // 2
    return None
