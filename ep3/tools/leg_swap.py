"""Leg swap: turn a profile / 3/4 walk frame drawn with the NEAR leg forward into the same pose with the FAR leg
forward (and a passing frame on one leg into the passing frame on the other), by swapping the two legs' looks.

Why: Google Flow draws the near leg (the one closer to the viewer: lighter tone, visible detail such as us_c9's
legging laces) forward at every contact of a profile or 3/4 walk, whatever the prompt says, so those cycles shuffle.
Front/back walks are fixed by mirroring; side walks can't be (mirroring turns the figure round). The silhouette of a
contact frame is the same whichever leg is forward; only which leg is drawn near (light, detailed) and which far
(dark, plain) changes. So the swap keeps every pixel's shape and repaints the legs:

  1. classify the lower body by the character's palette (PROFILES: per material a near and a far colour, refined per
     frame); skin and lace strokes are kept out;
  2. split the two legs by watershed (seeded by the far-tone and near-tone masses when the far leg is drawn dark to the
     foot, else by the two feet); the lighter (or laced) leg is the near one;
  3. HIP CUT: above a line from the crotch rising toward the old near leg nothing changes, so the hips stay near-tone
     and read as the new near thigh's top;
  4. laces (us_c9) are lifted off the old near legging (flat fill, below the knee band) and laid onto the new near
     shin by an affine between the two shin axes; shoes go with their leg;
  5. each leg is recoloured by Lab offsets onto the frame's own near/far colours (creases keep their contrast), with
     soft region weights, the outline rim following its region and a 3x3 median only along the seams (no speckle);
  6. passing frames (`--cross`): the swinging leg's thigh is repainted over the support thigh so it reads in front.
  See NOTES_sprites.md "Leg swap" for results and how to set up a new character.

  python ep3/tools/leg_swap.py cell <in.png> <out.png> --profile us_c9 [--cross] [--debug dbg.png]
  python ep3/tools/leg_swap.py probe <in.png>                 # k-means palette of the lower body (for a new PROFILE)
  python ep3/tools/leg_swap.py kits [us_c9 officer18] [--dry]  # build the swapped cells named in cards_spec_ep3
      '_legswap' from the source sheets at full size, scale them as the cutter does, write the cells, back up the old
      ones to <set>/_preswap/, rewrite the walk lists (spec '_walks'), cells.json, and the debug sheets in
      tests/ep3_preview/legswap/
"""
import json, os, shutil, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SPRITES = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
DEBUG = os.path.join(ROOT, 'tests', 'ep3_preview', 'legswap')

# Per character: materials as (name, near rgb, far rgb) read with `probe` on a contact frame. 'lace' = the lace colour
# (laces moved to the new near leg) or None. 'tol' = Lab distance a pixel may be from a material colour.
PROFILES = {
    'us_c9': dict(materials=[('trouser', (183, 156, 105), (120, 101, 65)),
                             ('shoe', (109, 77, 51), (74, 50, 34))],
                  lace=(84, 60, 40), tol=26),
    'officer18': dict(materials=[('trouser', (35, 63, 87), (19, 49, 71))], lace=None, tol=16),
    # bare legs below a skirt: 'skin_legs' lets skin-toned pixels below the hem (the 'waist' here) count as leg
    'ph18_woman': dict(materials=[('skin', (207, 165, 120), (130, 114, 90)),          # E1pg (profile)
                                  ('sandal', (205, 190, 148), (67, 55, 40))], lace=None, tol=24, skin_legs=True),
    'ph18_woman_w': dict(materials=[('skin', (174, 125, 82), (92, 76, 65)),           # W1 #1 (3/4 front)
                                    ('sandal', (208, 173, 127), (127, 107, 82))], lace=None, tol=32, skin_legs=True),
    'ph18_woman_w2': dict(materials=[('skin', (173, 126, 81), (134, 87, 58)),         # W1 #2-3: far leg barely darker
                                     ('sandal', (206, 172, 126), (160, 137, 87))], lace=None, tol=18, skin_legs=True),
    'ph18_woman_h': dict(materials=[('skin', (186, 130, 83), (142, 91, 57)),          # H1 (3/4 back)
                                    ('sandal', (213, 181, 131), (168, 140, 89))], lace=None, tol=20, skin_legs=True),
    'ph18_man': dict(materials=[('trouser', (63, 85, 105), (50, 64, 81))], lace=None, tol=16),
    # Dec 1 scene-agent sets (probed on the cut walk cells)
    'phsol98': dict(materials=[('trouser', (230, 231, 233), (178, 183, 191)),          # white, rolled to the knee
                               ('skin', (184, 132, 87), (127, 97, 75))], lace=None, tol=22, skin_legs=True, waist_min=0.5),
    'ph98_manv2': dict(materials=[('trouser', (68, 68, 68), (53, 54, 56))], lace=None, tol=12),
    'grayson99': dict(materials=[('trouser', (144, 177, 196), (64, 97, 113)),
                                 ('legging', (191, 158, 111), (123, 96, 63))], lace=None, tol=22, shoe_top=0.62),
    'grayson99_h': dict(materials=[('trouser', (131, 164, 178), (89, 117, 126)),
                                   ('legging', (184, 153, 106), (144, 117, 77))], lace=None, tol=18, shoe_top=0.62),
    'us_vol99': dict(materials=[('trouser', (126, 157, 167), (92, 118, 127)),
                                ('legging', (162, 143, 101), (130, 107, 77))], lace=None, tol=18, shoe_top=0.62),
    'marine00': dict(materials=[('trouser', (122, 157, 176), (57, 78, 85)),
                                ('legging', (171, 151, 101), (71, 63, 46))], lace=None, tol=24, shoe_top=0.62),
    'marine00_h': dict(materials=[('trouser', (119, 153, 173), (87, 114, 124)),
                                  ('legging', (170, 151, 103), (130, 113, 72))], lace=None, tol=18, shoe_top=0.62),
    'sikh00': dict(materials=[('khaki', (160, 141, 93), (106, 91, 58))], lace=None, tol=20, waist_min=0.45),
    'ba_man': dict(materials=[('trouser', (139, 124, 103), (82, 75, 65)),
                              ('skin', (163, 120, 81), (123, 82, 55))], lace=None, tol=18, skin_legs=True, waist_min=0.45),
    'pa77_farmer': dict(materials=[('breeches', (191, 148, 101), (125, 96, 58))], lace=None, tol=20, waist_min=0.42),
    'stoker98': dict(materials=[('trouser', (45, 55, 74), (34, 41, 57)),
                                ('boot', (30, 35, 37), (17, 23, 24))], lace=None, tol=10),
    'porter98_m': dict(materials=[('trouser', (53, 55, 53), (31, 42, 44)),
                                  ('skin', (206, 156, 93), (149, 113, 72))], lace=None, tol=16, skin_legs=True),
}


def lab(rgb):
    return cv2.cvtColor(np.ascontiguousarray(rgb, np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)


def lab1(c):
    return lab(np.array(c, np.uint8).reshape(1, 1, 3))[0, 0]


def to_rgb(L):
    return cv2.cvtColor(np.clip(L, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)


def disk(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def classify(L, solid, prof):
    """per pixel: (material index, 0 near / 1 far) or -1; and the refined colours"""
    mats = prof['materials']
    cols = np.array([[lab1(n), lab1(f)] for _, n, f in mats])          # (m, 2, 3)
    flat = cols.reshape(-1, 3)
    for _ in range(2):                                                  # refine the palette on this frame
        d = np.linalg.norm(L[..., None, :] - flat[None, None], axis=-1)
        k = d.argmin(-1)
        ok = solid & (d.min(-1) < prof['tol'])
        for j in range(len(flat)):
            sel = ok & (k == j)
            if sel.sum() > 200:
                flat[j] = 0.5 * flat[j] + 0.5 * L[sel].mean(0)
    d = np.linalg.norm(L[..., None, :] - flat[None, None], axis=-1)
    k = np.where(solid & (d.min(-1) < prof['tol']), d.argmin(-1), -1)
    return k, flat.reshape(-1, 2, 3)


def leg_axis(pts):
    """centroid and unit principal direction (pointing up) of a point set (N, 2) as (x, y)"""
    c = pts.mean(0)
    u = np.linalg.svd(pts - c, full_matrices=False)[2][0]
    if u[1] > 0:
        u = -u
    return c, u


def swap(img, prof, cross=False, hip_angle=22.0, dbg=None, near_side=None, mode='swap', far_strength=1.0, arms=False):
    """img: RGBA PIL figure heading image-right. Returns the swapped RGBA image (and fills dbg dict for the sheet)."""
    a = np.array(img.convert('RGBA'))
    rgb, alpha = a[..., :3].copy(), a[..., 3]
    Hh, Ww = alpha.shape
    solid = alpha > 160
    L = lab(rgb)
    k, cols = classify(L, solid, prof)
    xx, yy = np.meshgrid(np.arange(Ww), np.arange(Hh))
    # the lower body only: from the waist (first row, below a third of the height, that is mostly trouser) down;
    # shoes only in the bottom quarter (skin and a hat can share their tones)
    tro = (k == 0) | (k == 1)
    frac = tro.sum(1) / np.maximum(1, solid.sum(1))
    # ('waist_min': a jacket the trousers' colour, phsol98's white cotton, would pass for trouser: start lower)
    rows = np.nonzero((frac > 0.45) & (np.arange(Hh) > Hh * prof.get('waist_min', 0.33)))[0]
    waist = rows.min() if len(rows) else int(Hh * 0.45)
    k = np.where(yy < waist, -1, k)
    k = np.where((k >= 2) & (yy < Hh * prof.get('shoe_top', 0.75)), -1, k)   # ('shoe_top': leggings reach the knee)
    sh = k >= 2                                  # shoes are solid blobs; lace strokes share their brown: not shoes
    sh_core = nd.binary_dilation(nd.binary_opening(sh, structure=disk(3)), structure=disk(2)) & sh
    k = np.where(sh & ~sh_core, -1, k)
    tro_n, tro_f = k == 0, k == 1
    rgbi = rgb.astype(int)
    skin = solid & ((L[..., 1] > 142) | (rgbi[..., 0] - rgbi[..., 1] > 45))   # a hand is never trousers
    skin = nd.binary_opening(skin, structure=disk(2))
    if prof.get('skin_legs'):                    # bare legs (ph18_woman): the legs ARE skin; only hands above the hem stay out
        skin &= yy < waist
    shoe = (k == 2) | (k == 3)
    tro = nd.binary_fill_holes(tro_n | tro_f) & solid & ~skin & (yy >= waist)   # trousers + what they enclose
    lower = (tro | shoe) & ~skin
    hem = np.zeros_like(solid)
    if prof.get('skin_legs'):
        # the skirt's shadow under the hem darkens the top of BOTH legs: rows (from the hem down, at most 8 % of
        # the leg) that are mostly far-toned are left as drawn, and kept out of the far-tone seed
        ys_l = np.nonzero(lower.any(1))[0]
        r = waist
        while len(ys_l) and r < waist + 0.08 * (ys_l.max() - waist):
            row = lower[r]
            if row.sum() and (row & tro_f).sum() < 0.75 * row.sum():
                break
            r += 1
        hem = lower & (yy <= r + 1)
        tro_f = tro_f & ~hem
    # far-TONE mass (characters drawn with a clearly darker far leg): opening drops the near leg's crease strokes,
    # reconstruction keeps the far leg's thin parts
    far_tone = np.zeros_like(solid)
    seed = nd.binary_opening(tro_f, structure=disk(4))
    lab_s, n = nd.label(seed)
    if n:
        sz = nd.sum(seed, lab_s, range(1, n + 1))
        seed = np.isin(lab_s, [i + 1 for i, s_ in enumerate(sz) if s_ >= max(0.08 * sz.max(), 400)])
        far_tone = nd.binary_propagation(seed, mask=nd.binary_closing(tro_f, structure=disk(1)) & ~tro_n)
        far_tone = nd.binary_fill_holes(far_tone) & tro
    # LEGS by watershed from the two feet (the bottom band of the lower body, widened until it holds two pieces),
    # so a leg is one region whatever its tone; the boundary follows the drawn edge between the legs
    ys_ = np.nonzero(lower.any(1))[0]
    ybot = ys_.max()
    seeds = None
    # tone mode: a far leg drawn dark down to the foot (profile walks) seeds itself; the near seed is the near-tone
    # mass below the hips. Otherwise (3/4 views, similar tones) seed from the feet.
    # (bare legs: a far leg raised behind in a passing frame never reaches the feet band; its tone is still the cue)
    if far_tone.sum() > (0.15 if prof.get('skin_legs') else 0.03) * lower.sum() and (prof.get('skin_legs') or
                                                np.nonzero(far_tone.any(1))[0].max() >= ybot - 0.25 * (ybot - waist)):
        ns_ = nd.binary_opening(tro_n & ~far_tone & (yy > waist + 0.1 * Hh), structure=disk(4))
        if ns_.sum() > 0.03 * lower.sum():
            seeds = [nd.binary_erosion(far_tone, structure=disk(2)), ns_]
    for f in ((0.06, 0.12, 0.2, 0.3) if seeds is None else ()):
        band = lower & (yy > ybot - f * Hh)
        lb, nb = nd.label(nd.binary_opening(band, structure=disk(2)))
        if nb >= 2:
            szb = nd.sum(band, lb, range(1, nb + 1))
            two = np.argsort(-szb)[:2]
            if szb[two[1]] >= 0.12 * szb[two[0]]:
                seeds = [lb == two[0] + 1, lb == two[1] + 1]
                break
    if seeds is None:                                   # feet overlap: seed with the tone masses instead
        if not far_tone.any():
            raise ValueError('cannot separate the legs')
        seeds = [nd.binary_erosion(far_tone, structure=disk(3)),
                 nd.binary_opening(tro_n & ~far_tone & (yy > waist + 0.15 * Hh), structure=disk(4))]
    mk = np.zeros((Hh, Ww), np.int32)
    mk[~lower] = 3
    mk[seeds[0]] = 1
    mk[seeds[1]] = 2
    wimg = np.where(lower[..., None], rgb, np.uint8([255, 0, 255]))   # the silhouette edge: the steepest wall
    ws = cv2.watershed(np.ascontiguousarray(wimg), mk)
    bad = (ws == -1) | ((ws == 3) & lower)              # watershed lines, or lower pixels the outside reached
    if bad.any():
        _, (iy, ix) = nd.distance_transform_edt(bad | ~lower, return_indices=True)
        ws = np.where(bad, ws[iy, ix], ws)
    legA, legB = (ws == 1) & lower, (ws == 2) & lower
    # CROTCH P: the top of the gap between the legs (background enclosed left and right, reaching the feet),
    # kept between 7 % and 18 % of the height below the waist
    bg = ~solid
    inner = bg & (np.cumsum(solid, 1) > 0) & (np.cumsum(solid[:, ::-1], 1)[:, ::-1] > 0) & (yy > waist)
    lg, ng = nd.label(inner)
    py, px = waist + 0.14 * Hh, None
    if ng:
        objs = nd.find_objects(lg)
        cand = [(i, o_) for i, o_ in enumerate(objs, 1) if o_[0].stop >= ybot - 0.05 * Hh]
        if cand:
            i, o_ = max(cand, key=lambda c: (lg[c[1]] == c[0]).sum())
            gy, gx = np.nonzero(lg == i)
            j = np.argsort(gy)[:5]
            py, px = gy[j].mean(), gx[j].mean()
    py = float(np.clip(py, waist + 0.07 * Hh, waist + 0.18 * Hh))
    if px is None:
        bx = np.nonzero(legA[int(py)] | legB[int(py)])[0]
        px = bx.mean() if len(bx) else Ww / 2
    P = np.array([px, py])
    # NEAR leg: the lighter one (trouser pixels below the crotch), or the laced one when the tones are close,
    # or the spec's 'near' ('left'/'right' = the image side of its foot)
    th = cv2.morphologyEx(L[..., 0], cv2.MORPH_BLACKHAT, disk(4).astype(np.uint8))

    def stats(leg):
        m = leg & tro & (yy > py) & ((k == 0) | (k == 1))
        lace_px = (th > 14) & leg & tro & (yy > py + 0.35 * (ybot - py))
        fx_ = xx[leg & shoe].mean() if (leg & shoe).any() else xx[leg].mean()
        return (np.median(L[..., 0][m]) if m.any() else 0), lace_px.sum(), fx_
    sA, sB = stats(legA), stats(legB)
    if near_side in ('left', 'right'):
        a_near = (sA[2] < sB[2]) == (near_side == 'left')
    elif abs(sA[0] - sB[0]) >= 4 or prof.get('lace') is None:
        a_near = sA[0] > sB[0]
    else:
        a_near = sA[1] > sB[1]
    near_leg, far_leg = (legA, legB) if a_near else (legB, legA)
    # tone fix-up where the two legs are drawn in clearly different tones: a near-tone mass the watershed split
    # goes wholly to the leg holding most of it (else a sliver of the near thigh turns pale), likewise far-tone
    if abs(sA[0] - sB[0]) >= 4:
        for tone, home, other in ((tro_n, 'n', 'f'), (tro_f, 'f', 'n')):
            lt, nt = nd.label(nd.binary_opening(tone, structure=disk(3)))
            for i in range(1, nt + 1):
                c = lt == i
                inn, inf = (c & near_leg).sum(), (c & far_leg).sum()
                cc = nd.binary_propagation(c, mask=tone & lower)
                if home == 'n' and inn > inf:
                    far_leg = far_leg & ~cc
                    near_leg = near_leg | (cc & lower)
                elif home == 'f' and (inf > inn or (prof.get('skin_legs') and c.sum() > 150)):
                    # (bare legs have no dark creases: a far-tone mass is far leg, e.g. a far thigh seen past the
                    # support leg in a passing frame, cut off from its shin)
                    near_leg = near_leg & ~cc
                    far_leg = far_leg | (cc & lower)
    # HIP CUT: above a line from P rising toward the old near leg's side at hip_angle (flat on the other side) the
    # trousers keep their look (the hips, the seat), so they read as the new near thigh's top
    side = 1 if xx[near_leg & (yy > py)].mean() >= xx[far_leg & (yy > py)].mean() else -1
    t = np.tan(np.radians(hip_angle))
    d = (xx - P[0]) * side
    ycut = np.where(d > 0, P[1] - d * t, P[1] - d * np.tan(np.radians(60)))   # far side: drops steeply
    ycut = np.maximum(ycut, waist + 0.33 * (P[1] - waist))           # never up into the waistband
    if prof.get('skin_legs'):                                        # the hips are under the skirt: the whole leg swaps
        ycut = np.full_like(ycut, waist - 1.0)
    below = yy > ycut
    near = near_leg & below
    far = far_leg & (below | far_tone)
    # both legs laced (us_c9's first 3/4 front sheets): only when the tones are close too - on a clearly darker far
    # leg the dark-stroke count is creases and the knee band, not laces
    lacing_both = (prof.get('lace') is not None and abs(sA[0] - sB[0]) < 15
                   and min(sA[1], sB[1]) > 0.4 * max(sA[1], sB[1], 1))
    # the outline rim (soft alpha, the cutter's spill-clamped fringe) goes with the region it borders
    rim = (alpha > 0) & (~solid | ~nd.binary_erosion(solid, structure=disk(2)))
    rim &= ~near & ~far & (yy >= waist)
    lbl = np.where(near, 1, np.where(far, 2, 0))
    dist, (iy, ix) = nd.distance_transform_edt(lbl == 0, return_indices=True)
    grab = rim & (dist <= 3.5) & ~nd.binary_dilation(skin, structure=disk(3)) & (lbl[iy, ix] > 0)
    grab &= ~((k >= 0) & ~shoe & ~tro)
    near = near | (grab & (lbl[iy, ix] == 1))
    far = far | (grab & (lbl[iy, ix] == 2))

    out = rgb.astype(np.float32)
    lace_dbg = None
    # LACES: off the old near legging (inpaint), onto the new near legging
    lace_layer = None
    if prof.get('lace') is not None and mode == 'swap' and not lacing_both:
        legz = near & (yy > P[1] + 0.35 * (Hh - P[1])) & ~((k == 2) | (k == 3))   # the old near legging
        th = cv2.morphologyEx(L[..., 0], cv2.MORPH_BLACKHAT, disk(4).astype(np.uint8))
        cand = (th > 10) & nd.binary_erosion(legz | ((k < 0) & solid), structure=disk(1)) & legz
        lab_l, nl = nd.label(nd.binary_dilation(cand, structure=disk(2)))
        if nl:
            szl = nd.sum(cand, lab_l, range(1, nl + 1))
            big = int(np.argmax(szl)) + 1
            lace = cand & (lab_l == big)
            ly, lx = np.nonzero(lace)
            lace = trim_lace(lace)
            ly, lx = np.nonzero(lace)
            if len(ly) > 60 and (ly.max() - ly.min()) > 3 * max(1, (lx.max() - lx.min()) / 3):
                m = (nd.binary_dilation(lace, structure=disk(3)) & legz).astype(np.uint8) * 255
                # flat fill with the legging's own base colour (poster style; an inpaint smears the knee band)
                base = legz & (k == 0) & ~(m > 0)
                clean = rgb.copy()
                clean[m > 0] = np.median(rgb[base], axis=0) if base.sum() > 50 else np.median(rgb[legz], axis=0)
                k = np.where(m > 0, 0, k)                                    # the fill is near tone now
                Lc = lab(clean)
                depth = (Lc[..., 0] - L[..., 0])
                dl = depth[lace]
                full = max(8.0, np.percentile(dl, 85))
                strength = np.clip(depth / full, 0, 1) * nd.binary_dilation(lace, structure=disk(2))
                core = lace & (depth > 0.8 * full)
                prof = dict(prof, lace=tuple(rgb[core].mean(0)) if core.sum() > 10 else prof['lace'])
                out = np.where((m > 0)[..., None], clean.astype(np.float32), out)
                lace_layer = (strength.astype(np.float32), lace)
                lace_dbg = lace
    L2 = lab(out.astype(np.uint8))

    # CROSSING (passing frames, --cross): the swinging leg is the new near leg, so its thigh must cover the support
    # thigh: everything of the old near leg behind a line from the hip to the swinging knee (K, the top of the far
    # shin) is repainted as the far region (it becomes near-tone); the silhouette clips the band at the back
    if cross:
        fs = far & ~shoe & (yy > P[1] + 0.12 * (ybot - P[1]))
        fb = lambda m: np.nonzero(m.any(1))[0].max() if m.any() else Hh
        if fb(far) >= fb(near) - 0.02 * Hh:                                # the far foot is not the raised one
            fs = fs & False
        if fs.any():
            fy, fx = np.nonzero(fs)
            j = np.argsort(fy)[:max(5, len(fy) // 50)]
            K = np.array([fx[j].mean(), fy[j].mean()])
            fwd = 1 if xx[near & (yy > K[1])].mean() >= K[0] else -1      # the support leg lies forward of K
            row = np.nonzero(lower[int(P[1])])[0]
            back_x = row.min() if fwd > 0 else row.max()
            w = abs(row.max() - row.min())
            H0 = np.array([back_x + fwd * 0.62 * w, P[1]])               # the swinging thigh's front at the hip
            kr = np.nonzero(fs[int(K[1]) + 3])[0] if int(K[1]) + 3 < Hh else []
            K0 = np.array([(kr.max() if fwd > 0 else kr.min()) if len(kr) else K[0], K[1]])
            tt = np.clip((yy - H0[1]) / max(1.0, K0[1] - H0[1]), 0, 1)
            xline = H0[0] + (K0[0] - H0[0]) * tt
            band = ((xx - xline) * fwd < 0) & (yy >= ycut) & (yy <= K0[1] + 2) & near & ~shoe
            far = far | band
            near = near & ~band
            if dbg is not None:
                dbg['axes'] = dbg.get('axes', []) + [(H0, (K0 - H0) / np.linalg.norm(K0 - H0), np.linalg.norm(K0 - H0))]

    # RECOLOUR: soft region weights, Lab offsets per material (trouser offset for enclosed details)
    wn = cv2.GaussianBlur(near.astype(np.float32), (0, 0), 0.9)
    wf = cv2.GaussianBlur(far.astype(np.float32), (0, 0), 0.9)
    s = wn + wf
    scale = np.where(s > 1, 1 / np.maximum(s, 1e-6), 1)
    wn, wf = wn * scale, wf * scale
    # each region's base colour per material (median) is moved onto the target: the far colour for the old near
    # leg, the near colour for the old far leg (mode 'normalise': each to its own, to even out a kit's originals)
    off_n2f = np.zeros_like(L2)
    off_f2n = np.zeros_like(L2)
    rat_n2f = np.ones(L2.shape[:2], np.float32)                      # (bare legs) lightness scaled, not shifted
    rat_f2n = np.ones(L2.shape[:2], np.float32)
    ab_n2f = np.zeros(L2.shape[:2] + (2,), np.float32)
    has_n2f = np.zeros(L2.shape[:2], np.float32)                     # 1 where a material's far target was set
    Lmin_n2f = np.zeros(L2.shape[:2], np.float32)
    capL = np.full(L2.shape[:2], 255.0, np.float32)
    km = np.where(k >= 0, k // 2, 0)
    for j, (_, cn, cf) in enumerate(prof['materials']):
        mn = near & (k >= 0) & (km == j)
        mf = far & (k >= 0) & (km == j)
        if mn.sum() < 30 or mf.sum() < 30:
            continue
        med_n, med_f = np.median(L2[mn], axis=0), np.median(L2[mf], axis=0)
        # targets from this frame (so the untouched hips match): its own near colour, and its own far colour or,
        # if Flow drew the far leg barely darker, the near colour stepped by the profile's near->far difference
        style = med_n + far_strength * (lab1(cf) - lab1(cn))
        tn, tf = med_n, (med_f if med_f[0] <= style[0] + 3 else style)
        capL[km == j] = (tn if mode == 'swap' else tf)[0] + 4      # nothing in the far region lifts past the target
        if mode == 'swap':
            off_n2f[km == j], off_f2n[km == j] = tf - med_n, tn - med_f
            if prof.get('skin_legs'):
                rat_n2f[km == j], rat_f2n[km == j] = tf[0] / max(med_n[0], 1), tn[0] / max(med_f[0], 1)
                ab_n2f[km == j] = tf[1:]
                has_n2f[km == j] = 1
                Lmin_n2f[km == j] = 0.8 * tf[0]
        else:
            off_n2f[km == j], off_f2n[km == j] = 0, tf - med_f
        # a big patch of the OTHER tone inside a region (3/4 views: a far leg with a dark thigh but a light legging,
        # a piece of the near thigh the split gave to the far leg) goes to the target from its own tone, so it is
        # not pushed past it; thin crease strokes keep the region's offset (their contrast survives)
        # (bare legs: the skirt's shadow band under the hem is far-toned on BOTH legs; it keeps the region's offset)
        for reg, off, tgt in (() if prof.get('skin_legs') else
                              ((near, off_n2f, tf if mode == 'swap' else tn), (far, off_f2n, tn if mode == 'swap' else tf))):
            cn_, cf_ = (reg & (k == 2 * j)).sum(), (reg & (k == 2 * j + 1)).sum()
            fi = 1 if cn_ >= cf_ else 0
            fm = reg & (k == 2 * j + fi)
            big = nd.binary_propagation(nd.binary_opening(fm, structure=disk(3)), mask=fm)
            if big.any():
                off[big] = tgt - cols[j, fi]
    Lout = L2 + wn[..., None] * off_n2f + wf[..., None] * off_f2n
    if prof.get('skin_legs'):
        # a shift would push the skirt's shadow band on the darkened leg to near black-red; a scale keeps it a shadow
        Lout[..., 0] = L2[..., 0] * (1 + wn * (rat_n2f - 1) + wf * (rat_f2n - 1))
        # and the darkened leg's colour pulled most of the way to the flat far colour: the hem's shadow is redder
        # than the skin, and shifted it turns into a dark red band
        pull = 0.6 * (wn * has_n2f)[..., None]
        Lout[..., 1:] = Lout[..., 1:] * (1 - pull) + ab_n2f * pull
        # (and no darker than 0.8 x the far colour, so that shadow stays a shadow, not a hole)
        Lout[..., 0] = np.where(wn * has_n2f > 0.5, np.maximum(Lout[..., 0], Lmin_n2f), Lout[..., 0])
    lifted = np.minimum(Lout[..., 0], np.maximum(capL, L2[..., 0]))
    Lout[..., 0] = np.where(wf > 0, L2[..., 0] + (lifted - L2[..., 0]), Lout[..., 0])
    res = to_rgb(Lout).astype(np.float32)
    # laces onto the new near legging (the old far leg): a rigid move along the shin axis
    if lace_layer is not None and mode == 'swap':
        strength, lace = lace_layer
        res = place_laces(res, strength, lace, near, far, k, prof, dbg)
    # speckle guard: a 3x3 median along the near/far seam, the hip cut and where the laces came off
    seam = (nd.binary_dilation(near, structure=disk(1)) & nd.binary_dilation(far, structure=disk(1)))
    seam |= nd.binary_dilation(lower & (np.abs(yy - ycut) < 1.5), structure=disk(1))
    for reg in (near, far):                                  # where a recoloured region meets untouched trousers
        seam |= nd.binary_dilation(reg, structure=disk(1)) & ~reg & nd.binary_erosion(solid, structure=disk(3)) & lower
    if lace_dbg is not None:
        seam |= nd.binary_dilation(lace_dbg, structure=disk(4)) & near
    # and the whole darkened leg: the near leg's thin light contour/highlight strokes break into dots once darkened
    seam |= nd.binary_erosion(near, structure=disk(1))
    seam = nd.binary_dilation(seam, structure=disk(2)) & solid & ~skin
    med = cv2.medianBlur(np.clip(res, 0, 255).astype(np.uint8), 3).astype(np.float32)
    med = cv2.medianBlur(med.astype(np.uint8), 3).astype(np.float32)
    res = np.where(seam[..., None], med, res)
    res = np.clip(res, 0, 255).astype(np.uint8)
    if arms and mode == 'swap':
        res = swap_arms(res, alpha, solid, waist, dbg, legs_skin=bool(prof.get('skin_legs')))
    o = np.dstack([res, alpha])
    if dbg is not None:
        dbg.update(near=near, far=far, P=P, ycut=ycut, lace=lace_dbg, hipline=below, laces_both=lacing_both,
                   legs=dict(near_L=round(float(max(sA[0], sB[0]) if a_near == (sA[0] > sB[0]) else min(sA[0], sB[0])), 1), A=sA[:2], B=sB[:2], a_near=bool(a_near)))
    return Image.fromarray(o, 'RGBA')


def swap_arms(rgb, alpha, solid, waist, dbg=None, legs_skin=False):
    """the arms' looks exchanged like the legs': the near arm is drawn in the lighter skin tone, the far arm (whatever
    of it shows past the torso) darker. Each visible arm's skin (forearm + hand; the officer's whole short-sleeved arm)
    is one region; the regions swap medians by a Lab offset with soft edges, the rim following its region. Sleeves are
    left alone: over the torso they are the shirt's own colour, so every outline stays as drawn. Returns rgb (and sets
    dbg['arms'] = 'swapped' or why not)."""
    H, W = alpha.shape
    L = lab(rgb)
    ri = rgb.astype(int)
    yy = np.arange(H)[:, None] + np.zeros((1, W), int)
    skin = solid & ((L[..., 1] > 142) | (ri[..., 0] - ri[..., 1] > 45)) & (ri[..., 0] > 90)
    skin = nd.binary_opening(skin, structure=disk(1))
    skin = nd.binary_closing(skin, structure=disk(2)) & solid
    if legs_skin:                                # bare legs below the hem are not arms
        skin &= yy < waist
    lb, n = nd.label(skin)
    comps = []
    for i, o in enumerate(nd.find_objects(lb), 1):
        c = lb == i
        if c.sum() < 0.0015 * solid.sum() or o[0].start < 0.22 * H or o[0].start > waist + 0.1 * H:
            continue                                     # the face and neck, crumbs, anything down at the legs
        comps.append(c)
    if len(comps) < 2:
        if dbg is not None:
            dbg['arms'] = f'not swapped: {len(comps)} arm(s) visible'
        return rgb
    comps = sorted(comps, key=lambda c: -c.sum())[:2]
    meds = [np.median(L[c], axis=0) for c in comps]
    if abs(meds[0][0] - meds[1][0]) < 4:
        if dbg is not None:
            dbg['arms'] = 'not swapped: both arms the same tone'
        return rgb
    ni = 0 if meds[0][0] > meds[1][0] else 1
    near_a, far_a = comps[ni], comps[1 - ni]
    # the rim (soft alpha / anti-aliased edge pixels next to the arm) goes with its arm
    rim = (alpha > 0) & ~solid
    for reg in (near_a, far_a):
        reg |= nd.binary_dilation(reg, structure=disk(2)) & rim
    off = np.zeros_like(L)
    off[near_a] = meds[1 - ni] - meds[ni]
    off[far_a] = meds[ni] - meds[1 - ni]
    w = cv2.GaussianBlur((near_a | far_a).astype(np.float32), (0, 0), 0.8)
    w = np.where(near_a | far_a, 1.0, w)
    offs = cv2.GaussianBlur(off, (0, 0), 0.8) / np.maximum(cv2.GaussianBlur((near_a | far_a).astype(np.float32), (0, 0), 0.8), 1e-3)[..., None]
    offs = np.where((near_a | far_a)[..., None], off, offs)
    Lo = L + w[..., None] * offs
    # nothing in the lightened arm rises above the old near tone
    lift = far_a | (nd.binary_dilation(far_a, structure=disk(2)) & ~near_a)
    Lo[..., 0] = np.where(lift, np.minimum(Lo[..., 0], np.maximum(meds[ni][0] + 4, L[..., 0])), Lo[..., 0])
    out = to_rgb(Lo)
    if dbg is not None:
        dbg['arms'] = 'swapped'
        dbg['arm_near'], dbg['arm_far'] = near_a, far_a
    return out


def trim_lace(lace):
    """keep the zigzag: a corridor round its axis (the knee band crosses the whole shin, and the laces stop below it)"""
    ly, lx = np.nonzero(lace)
    pts = np.column_stack([lx, ly]).astype(float)
    c, u = leg_axis(pts)
    p = np.array([-u[1], u[0]])
    acr, alg = (pts - c) @ p, (pts - c) @ u
    med = np.median(acr)
    keep = np.abs(acr - med) < 2.5 * max(2.0, np.median(np.abs(acr - med)))
    # the knee band: a spike in the along-axis histogram near the top end; the laces stop below it
    bins = np.floor((alg - alg.min()) / 3).astype(int)
    cnt = np.bincount(bins[keep])
    nz = cnt[cnt > 0]
    if len(nz):
        spike = np.nonzero(cnt > 2.0 * np.median(nz))[0]
        spike = spike[spike * 3 > 0.7 * (alg.max() - alg.min())]          # u points up: the top has the big along
        if len(spike):
            keep &= bins < spike.min() - 1
    out = np.zeros_like(lace)
    out[ly[keep], lx[keep]] = True
    return out


def ankle_and_shin(leg, shoe, length):
    """the point where a leg meets its shoe, and the shin's axis over `length` px above it"""
    ring = nd.binary_dilation(shoe, structure=disk(4)) & leg
    if ring.sum() < 5:
        ys, xs = np.nonzero(leg)
        i = np.argsort(ys)[-max(5, len(ys) // 50):]
        A = np.array([xs[i].mean(), ys[i].mean()])
    else:
        ys, xs = np.nonzero(ring)
        A = np.array([xs.mean(), ys.mean()])
    ys, xs = np.nonzero(leg)
    pts = np.column_stack([xs, ys]).astype(float)
    sel = (np.linalg.norm(pts - A, axis=1) < length) & (ys < A[1] + 3)
    c, u = leg_axis(pts[sel])
    return A, c, u, pts[sel]


def place_laces(res, strength, lace, old_leg, new_leg, k, prof, dbg):
    shoe = (k == 2) | (k == 3)
    ly, lx = np.nonzero(lace)
    lp = np.column_stack([lx, ly]).astype(float)
    lc_, lu = leg_axis(lp)
    tproj = (lp - lc_) @ lu
    length = tproj.max() - tproj.min()
    Ao, co, uo, _ = ankle_and_shin(old_leg & ~shoe, old_leg & shoe, length * 1.15)
    An, cn, un, shin_pts = ankle_and_shin(new_leg & ~shoe, new_leg & shoe, length * 1.15)
    # the lace in the old shin frame: along = from the ankle up the shin axis, across = from the shin's centre line
    perp = lambda u: np.array([-u[1], u[0]])
    def frame(c, u, A):
        a0 = (A - c) @ u
        return c + u * a0, u, perp(u)
    Oo, uo_, po = frame(co, uo, Ao)
    On, un_, pn = frame(cn, un, An)
    # shin half widths, to scale the across offset
    def halfw(pts, c, p):
        d = (pts - c) @ p
        return max(4.0, (np.percentile(d, 95) - np.percentile(d, 5)) / 2)
    _, _, _, old_pts = ankle_and_shin(old_leg & ~shoe, old_leg & shoe, length * 1.15)
    wo, wn = halfw(old_pts, co, po), halfw(shin_pts, cn, pn)
    # affine: (along, across) in the old frame -> the same along, across * wn/wo in the new frame
    src = np.float32([Oo, Oo + uo_ * 50, Oo + po * 50])
    dst = np.float32([On, On + un_ * 50, On + pn * 50 * wn / wo])
    M = cv2.getAffineTransform(src, dst)
    H, W = strength.shape
    st = cv2.warpAffine(strength, M, (W, H), flags=cv2.INTER_LINEAR)
    inside = nd.binary_erosion(new_leg & ~shoe, structure=disk(3)).astype(np.float32)
    inside = cv2.GaussianBlur(inside, (0, 0), 0.8)
    st = np.clip(st, 0, 1) * inside
    col = np.array(prof['lace'], np.float32)
    res = res * (1 - st[..., None]) + col * st[..., None]
    if dbg is not None:
        dbg.update(lace_new=st > 0.3, axes=[(Oo, uo_, length), (On, un_, length)])
    return res


def debug_sheet(img, out, dbg, path, label=''):
    """original | segmentation (near red, far blue, laces yellow, hip cut green) | swapped, on mid grey, 1:1"""
    a = np.array(img.convert('RGBA'))
    H, W = a.shape[:2]
    seg = np.full((H, W, 3), 60, np.uint8)
    seg[a[..., 3] > 128] = (150, 150, 150)
    seg[dbg['near']] = (220, 70, 60)
    seg[dbg['far']] = (60, 110, 230)
    if dbg.get('lace') is not None:
        seg[dbg['lace']] = (250, 230, 40)
    if dbg.get('lace_new') is not None:
        seg[dbg['lace_new']] = (250, 160, 20)
    if dbg.get('arm_near') is not None:
        seg[dbg['arm_near']] = (240, 120, 200)
        seg[dbg['arm_far']] = (90, 220, 230)
    edge = dbg['hipline'] & ~nd.binary_erosion(dbg['hipline'])
    seg[edge] = (40, 220, 60)
    sheet = Image.new('RGB', (W * 3 + 40, H + 24), (110, 110, 110))
    sheet.paste(img, (0, 24), img)
    sheet.paste(Image.fromarray(seg), (W + 20, 24))
    sheet.paste(out, (2 * W + 40, 24), out)
    d = ImageDraw.Draw(sheet)
    d.text((4, 4), f'{label}  original', fill=(255, 255, 0))
    d.text((W + 24, 4), 'old near leg red / far blue / laces yellow->orange / hip cut green / old near arm pink, far cyan', fill=(255, 255, 0))
    d.text((2 * W + 44, 4), 'swapped', fill=(255, 255, 0))
    P = dbg['P']
    d.ellipse([W + 20 + P[0] - 4, 24 + P[1] - 4, W + 20 + P[0] + 4, 24 + P[1] + 4], outline=(0, 255, 0))
    for O, u, ln in dbg.get('axes', []):
        d.line([W + 20 + O[0], 24 + O[1], W + 20 + O[0] + u[0] * ln, 24 + O[1] + u[1] * ln], fill=(255, 255, 255))
    sheet.save(path)


def probe(path, k=8):
    a = np.array(Image.open(path).convert('RGBA'))
    sub = a[int(a.shape[0] * 0.42):]
    m = sub[..., 3] > 200
    X = lab(sub[..., :3])[m]
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.5)
    _, lbl, C = cv2.kmeans(X, k, None, crit, 5, cv2.KMEANS_PP_CENTERS)
    rgbC = to_rgb(C.reshape(1, -1, 3))[0]
    for i in np.argsort(-np.bincount(lbl[:, 0], minlength=k)):
        print(f'rgb {tuple(int(v) for v in rgbC[i])}  share {np.mean(lbl == i):.2f}')


# ---------------------------------------------------------------- kits: cells from the sheets, at full size
def kits(ids, dry=False):
    sys.path.insert(0, HERE)
    from cut_cards_ep3 import cells_of, SRC, sheet_path, prep
    from cards_spec_ep3 import SPEC
    os.makedirs(DEBUG, exist_ok=True)
    for cid in ids:
        sp = SPEC[cid]
        jobs = sp.get('_legswap', {})
        if not jobs:
            continue
        d = os.path.join(SPRITES, f'c_{cid}')
        st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
        bak = os.path.join(d, '_preswap')
        if not dry and not os.path.exists(bak):                       # the first run keeps the Flow-only cut
            os.makedirs(bak)
            for f in os.listdir(d):
                if f.endswith('.png') or f in ('set.json', 'cells.json'):
                    shutil.copy2(os.path.join(d, f), os.path.join(bak, f))
        sheets = {}
        for nm, job in jobs.items():
            code, idx = job[0], job[1]
            opts = job[2] if len(job) > 2 else {}
            if code not in sheets:
                sheets[code] = cells_of(sheet_path(sp, cid, code), expect=len(sp.get(code, [])) or None)
            fig = sheets[code][idx]
            same = [c for c, (cc, ii) in _spec_cells(sp).items() if cc == code and ii == idx]
            fig = prep(sp, same[0] if same else nm, fig)            # (the cutter's recolour / flip of this figure)
            dbg = {}
            out = swap(fig, PROFILES[opts.get('profile', cid)], cross=opts.get('cross', False), hip_angle=opts.get('hip', 22.0), dbg=dbg,
                       near_side=opts.get('near'), far_strength=opts.get('far', 1.0), arms=opts.get('arms', True))
            print(f'   arms: {dbg.get("arms")}', flush=True)
            debug_sheet(fig, out, dbg, os.path.join(DEBUG, f'{cid}_{nm}_{code}{idx + 1}.png'), f'{cid} {nm} <- swap({code} #{idx + 1})')
            # scale as the cutter does: the sheet's height scale (an existing cell of this figure fixes it exactly)
            s = st.get('scale_log', {}).get(code, st.get('scale_log', {}).get('_default', 1.0))
            hf = st.get('headfix') or {}
            if same and same[0] in st.get('cell_scale', {}):                   # (Dec 1) repeat the cut exactly
                s = st['cell_scale'][same[0]]
            elif same and os.path.exists(os.path.join(d, same[0] + '.png')):   # the cut cell of this very figure
                ref = Image.open(os.path.join(d, same[0] + '.png'))
                s = ref.height / fig.height
            out = out.resize((max(1, round(out.width * s)), max(1, round(out.height * s))), Image.LANCZOS)
            k = hf.get('k_src', {}).get(code, hf.get('k', 1.0))
            rn = hf.get('renorm', 1.0)
            if isinstance(rn, dict):                                          # (Dec 2) the cutter's '_renorm': 'per_k'
                rn = rn.get(f'{round(k, 4):g}', 1.0)
            if rn != 1.0 or abs(k - 1) > 1e-3:                                # the cutter's head fix + renormalisation
                import head_fix as HF
                out = HF.fix(out, k, hs=hf.get('tgt'))
                out = out.resize((max(1, round(out.width * rn)), max(1, round(out.height * rn))), Image.LANCZOS)
            print(f'{cid} {nm} <- swap({code} #{idx + 1}) scale {s:.3f} -> {out.size}', flush=True)
            if not dry:
                out.save(os.path.join(d, nm + '.png'))
        if dry:
            continue
        # cells that only the swap kit needs from the sheets ('_extra': {cell: (code, idx)}) are cut too
        for nm, (code, idx) in sp.get('_extra', {}).items():
            if code not in sheets:
                sheets[code] = cells_of(sheet_path(sp, cid, code), expect=len(sp.get(code, [])) or None)
            fig = sheets[code][idx]
            s = st.get('scale_log', {}).get(code, 1.0)
            fig.resize((max(1, round(fig.width * s)), max(1, round(fig.height * s))), Image.LANCZOS).save(os.path.join(d, nm + '.png'))
        rewrite_set(d, st, sp)


def _spec_cells(sp):
    out = {}
    for code, names in sp.items():
        if code.startswith('_'):
            continue
        for i, nm in enumerate(names):
            if nm:
                out[nm] = (code, i)
    return out


def rewrite_set(d, st, sp):
    """walk lists from the spec's '_walks', cells.json for every png, 'faces' for new cells, walk_notes"""
    have = sorted(f[:-4] for f in os.listdir(d) if f.endswith('.png'))
    for key, frames in sp.get('_walks', {}).items():
        st[key] = frames
    for nm in have:
        st['faces'].setdefault(nm, 'right')
    if sp.get('_notes'):
        st['walk_notes'] = sp['_notes']
    cells = []
    for nm in have:
        im = Image.open(os.path.join(d, nm + '.png'))
        cells.append(dict(name=nm, group=nm[:2], w=im.width, h=im.height, ref=float(im.height)))
    json.dump(cells, open(os.path.join(d, 'cells.json'), 'w'), indent=1)
    json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
    print(os.path.basename(d), 'walks', {k: st.get(k) for k in ('walk_side', 'walk', 'walk_away34')}, flush=True)


if __name__ == '__main__':
    args = sys.argv[1:]
    mode = args.pop(0)
    if mode == 'probe':
        probe(args[0])
    elif mode == 'cell':
        prof = args[args.index('--profile') + 1]
        dbgp = args[args.index('--debug') + 1] if '--debug' in args else None
        hip = float(args[args.index('--hip') + 1]) if '--hip' in args else 22.0
        # --arms: swap the arms too (kits do it by default; spec option 'arms': False keeps a frame leg-only)
        im = Image.open(args[0]).convert('RGBA')
        dbg = {}
        out = swap(im, PROFILES[prof], cross='--cross' in args, hip_angle=hip, dbg=dbg, arms='--arms' in args)
        out.save(args[1])
        if dbgp:
            debug_sheet(im, out, dbg, dbgp, os.path.basename(args[0]))
    elif mode == 'kits':
        dry = '--dry' in args
        kits([a for a in args if not a.startswith('--')] or ['us_c9', 'officer18'], dry=dry)
