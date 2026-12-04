"""Pose-guide leg masks for leg_swap (Dec 1, 2026).

Every Ep 3 walk sheet was drawn by Flow from a pose guide (`flow_templates/pose_guides/PG_<view>_a.png`, made by
ep3/tools/pose_guides.py): a grey mannequin whose RIGHT leg is dark grey (with a black toe cap) and LEFT leg light grey.
In frames 1-3 the LEFT (light) leg leads: forward at contact, bent under the body at down, the straight support leg at
passing; the RIGHT (dark) leg trails and swings past at passing. Flow keeps the guide's silhouette but always draws its
lead leg as the NEAR leg (lighter, detailed). So the guide tells, pixel for pixel, which part of the drawn lower body
is the lead leg and which the trail leg, whatever the costume's colours: that is the segmentation leg_swap needs.

  guide_legs(view, frame)              -> the guide figure's masks (lead, trail, crotch row, sole row)
  register(alpha, g)                   -> the guide warped onto a drawn figure (scale, x stretch, x/y shift)
  python ep3/tools/leg_guide.py show <cell.png> <view> <frame> <out.png>    # overlay check

Views: profile, q_front, q_back (E / W / H sheets); frame 0-2 = the sheet's figure 1-3.
"""
import os, sys
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage as nd

GUIDES = 'C:/15minhistorystyle/projects/American_Imperialism/flow_templates/pose_guides'
_CACHE = {}


def _cls(rgb, v, tol):
    return np.all(np.abs(rgb.astype(int) - v) <= tol, axis=-1)


def guide_legs(view, frame, sheet='a'):
    """masks of one guide figure, cropped to its box: dict(lead, trail, body, fig, crotch, sole, H)"""
    key = (view, frame, sheet)
    if key in _CACHE:
        return _CACHE[key]
    rgb = np.array(Image.open(os.path.join(GUIDES, f'PG_{view}_{sheet}.png')).convert('RGB'))
    green = (rgb[..., 1] > 200) & (rgb[..., 0] < 80) & (rgb[..., 2] < 80)
    fig_all = ~green
    lb, n = nd.label(nd.binary_closing(fig_all, structure=np.ones((5, 5))))
    objs = nd.find_objects(lb)
    sz = nd.sum(fig_all, lb, range(1, n + 1))
    big = sorted([i for i in range(n) if sz[i] > 0.2 * sz.max()], key=lambda i: objs[i][1].start)
    i = big[frame]
    sl = objs[i]
    pad = 4
    y0, y1 = max(0, sl[0].start - pad), sl[0].stop + pad
    x0, x1 = max(0, sl[1].start - pad), sl[1].stop + pad
    c = rgb[y0:y1, x0:x1]
    fig = (lb[y0:y1, x0:x1] == i + 1) & fig_all[y0:y1, x0:x1]
    dark = (_cls(c, (70, 70, 70), 14) | _cls(c, (27, 27, 27), 12)) & fig
    light = _cls(c, (210, 210, 210), 16) & fig
    body = (_cls(c, (140, 140, 140), 10) | _cls(c, (118, 118, 118), 8)) & fig
    ys = np.nonzero(fig.any(1))[0]
    top, sole = ys.min(), ys.max()
    H = sole - top
    # crotch: the pelvis (body grey) ends here; below it only legs (and maybe a hand)
    # (the anti-aliased edge between a light and a dark limb is body grey too: the pelvis is solid grey, in the
    # middle of the figure; in profile passing the near arm splits the torso, so no 'largest piece')
    bo = nd.binary_opening(body, structure=np.ones((5, 5)))
    bo[int(top + 0.62 * H):] = False
    body = nd.binary_dilation(bo, structure=np.ones((5, 5))) & body
    by = np.nonzero(bo.any(1))[0]
    crotch = by.max()
    yy = np.arange(c.shape[0])[:, None]

    def leg(m):
        m2 = m & (yy > crotch - 0.07 * H)
        # (outline strokes split a limb into pieces: bridge them, foot to shin to thigh)
        l, k = nd.label(nd.binary_closing(m2, structure=np.ones((7, 7))) | m2)
        if not k:
            return m2
        my = np.nonzero(m2.any(1))[0].max()                   # the foot: the lowest pixel of that colour
        ids = set(l[my][l[my] > 0])
        # (a support leg seen behind the swinging one is cut in two: its thigh is a piece of its own)
        szs = nd.sum(m2, l, range(1, k + 1))
        for j, o in enumerate(nd.find_objects(l), 1):
            if szs[j - 1] > 0.04 * m2.sum() and o[0].stop > crotch + 0.1 * H:
                ids.add(j)
        out = np.isin(l, list(ids)) & fig
        # (a hand touching the thigh joins the component: drop pieces above the crotch that stick out sideways)
        return out
    lead, trail = leg(light), leg(dark)
    # the outline strokes between parts: give them to the nearest leg
    rest = fig & ~lead & ~trail & ~body & (yy > crotch - 0.07 * H)
    lab = np.zeros(c.shape[:2], np.int32)
    lab[lead], lab[trail], lab[body] = 1, 2, 3
    _, (iy, ix) = nd.distance_transform_edt(lab == 0, return_indices=True)
    near = lab[iy, ix]
    d = nd.distance_transform_edt(lab == 0)
    lead = lead | (rest & (near == 1) & (d < 4))
    trail = trail | (rest & (near == 2) & (d < 4))
    g = dict(lead=lead, trail=trail, body=body, fig=fig, crotch=int(crotch), sole=int(sole), top=int(top), H=int(H))
    _CACHE[key] = g
    return g


def _warp(m, M, shape):
    return cv2.warpAffine(m.astype(np.float32), M, (shape[1], shape[0]), flags=cv2.INTER_LINEAR) > 0.5


def register(alpha, g, work_h=320, skirt=False):
    """fit the guide's legs onto a drawn figure (alpha: H x W, the figure's mask). The figure's legs fill the guide's
    leg area: uniform scale s (x0.8-1.25 of the height ratio), an extra x stretch ax (stride width), x shift by
    correlation, y shift +-3 %. Scored by IoU between the guide's legs and the drawn figure below the guide's crotch
    (below the knee only, with skirt=True). Returns dict(M = 2x3 guide->drawn, lead, trail masks at drawn size,
    crotch_y, score)."""
    Hd, Wd = alpha.shape
    solid = alpha > 128
    ys = np.nonzero(solid.any(1))[0]
    dtop, dsole = ys.min(), ys.max()
    f = work_h / Hd
    sw = (max(8, int(round(Wd * f))), work_h)
    D = cv2.resize(solid.astype(np.uint8), sw, interpolation=cv2.INTER_AREA) > 0
    legs = g['lead'] | g['trail']
    gh = g['sole'] - g['top']
    s0 = (dsole - dtop) / gh                     # drawn figure (hat and all) / guide figure height
    gx = np.nonzero(legs.any(0))[0].mean()
    best = None
    Wpad = sw[0] * 3
    for s in s0 * np.array([0.84, 0.9, 0.95, 1.0, 1.05, 1.1, 1.17]):
        for ax in (0.8, 0.88, 0.95, 1.0, 1.06, 1.14, 1.24):
            for dy in (-0.02, 0.0, 0.02):
                ty = dsole + dy * (dsole - dtop)
                # guide -> drawn work frame, x centred in a padded canvas (the x shift is found by correlation)
                M = np.float32([[s * ax * f, 0, Wpad / 2 - s * ax * f * gx],
                                [0, s * f, ty * f - s * f * g['sole']]])
                G = _warp(legs, M, (work_h, Wpad))
                cy = (ty - s * (g['sole'] - g['crotch'])) * f
                lo = cy + (0.5 if skirt else 0.12) * (ty * f - cy)
                rows = np.arange(work_h) > lo
                Dr = D & rows[:, None]
                Gr = G & rows[:, None]
                if Gr.sum() < 20:
                    continue
                # overlap for every x shift: correlation along x, summed over rows
                Fd = np.fft.rfft(np.pad(Dr.astype(np.float32), ((0, 0), (0, Wpad - sw[0]))), axis=1)
                Fg = np.fft.rfft(Gr.astype(np.float32), axis=1)
                corr = np.fft.irfft(Fd * np.conj(Fg), n=Wpad, axis=1).sum(0)   # corr[t] = sum D(x + t) G(x)
                # (the guide's centre must land inside the drawn figure's box: shift in [-Wpad/2, -Wpad/2 + width])
                tt = np.arange(Wpad)
                sh = np.where(tt < Wpad / 2, tt, tt - Wpad)
                corr = np.where((sh >= -Wpad / 2) & (sh <= -Wpad / 2 + sw[0]), corr, -1)
                t = int(np.argmax(corr))
                inter = corr[t]
                iou = inter / (Gr.sum() + Dr.sum() - inter)
                if best is None or iou > best[0]:
                    best = (iou, s, ax, ty, M, t)
    iou, s, ax, ty, M, t = best
    shift = t if t < Wpad / 2 else t - Wpad        # D(x + t) ~ G(x): the guide moves by +t
    Mfull = np.float32([[s * ax, 0, (Wpad / 2 - s * ax * f * gx + shift) / f],
                        [0, s, ty - s * g['sole']]])
    shape = (Hd, Wd)
    lead, trail = _warp(g['lead'], Mfull, shape), _warp(g['trail'], Mfull, shape)
    crotch_y = ty - s * (g['sole'] - g['crotch'])
    return dict(M=Mfull, lead=lead, trail=trail, crotch_y=float(crotch_y), score=float(iou), s=float(s), ax=float(ax))


def disk(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def segment(img, view, frame, skirt=False, seed_top=0.22, margin=0.55, skin_legs=False, seeds=None, dbg=None):
    """the drawn figure's two legs: watershed on the drawing's colours from seeds the registered guide gives.
    lead/trail seeds = the guide leg's core (eroded to ~40 % of its width, away from the other guide leg, below
    seed_top of the leg length so a hand at the hip is not seeded); 'other' seeds = the figure above the crotch and
    everything farther than margin x the leg length's... (in px: margin x guide thigh width) from both guide legs
    (a rifle's ends, a skirt, the arms), so props and hands flood in along their own colour and stay out of the legs.
    Returns dict(lead, trail, other, reg) at the image's size."""
    a = np.array(img.convert('RGBA'))
    rgb, alpha = a[..., :3], a[..., 3]
    solid = alpha > 128
    g = guide_legs(view, frame)
    r = register(alpha, g, skirt=skirt)
    Hd, Wd = alpha.shape
    yy = np.arange(Hd)[:, None] + np.zeros((1, Wd), int)
    ys = np.nonzero(solid.any(1))[0]
    sole = ys.max()
    cy = r['crotch_y']
    leglen = max(10.0, sole - cy)
    # guide thigh width at the drawn scale: area / length of a leg
    wid = 0.16 * leglen                       # the mannequin's thigh: 0.15 m across on a 0.92 m leg
    lead_g, trail_g = r['lead'], r['trail']
    er = max(2, int(0.3 * wid))
    gap = max(2, int(0.25 * wid))
    s_lead = nd.binary_erosion(lead_g, structure=disk(er)) & ~nd.binary_dilation(trail_g, structure=disk(gap))
    s_trail = nd.binary_erosion(trail_g, structure=disk(er)) & ~nd.binary_dilation(lead_g, structure=disk(gap))
    low = yy > cy + seed_top * leglen
    if skirt:
        low = yy > cy + 0.55 * leglen
    s_lead &= solid & low
    s_trail &= solid & low
    if seeds:
        # hand-placed strokes (leg_seeds.json): polylines in cell px for each leg, drawn ~0.25 x the leg width thick
        s_lead, s_trail = np.zeros_like(solid), np.zeros_like(solid)
        # keys: near / near2 ... -> lead (Flow's near leg is the guide's lead leg), far / far2 ... -> trail
        for key_, m in (('near', s_lead), ('far', s_trail)):
            cv = np.zeros((Hd, Wd), np.uint8)
            for line in [v for k_, v in seeds.items() if k_.startswith(key_)]:
                pts = np.int32([[round(x), round(y)] for x, y in line]).reshape(-1, 1, 2)
                cv2.polylines(cv, [pts], False, 1, thickness=max(3, int(0.25 * wid)))
            m |= (cv > 0) & solid
    near_g = nd.binary_dilation((s_lead | s_trail) if seeds else (lead_g | trail_g),
                                structure=disk(max(3, int(margin * wid * 2 + (1.2 * wid if seeds else 0)))))
    # (no 'other' seeds below mid-leg: down there everything is leg or shoe, even where Flow's stride differs from
    # the guide's; a skirt is seeded from above its hem)
    s_other = solid & ((yy < cy - 0.08 * leglen) | (~near_g & (yy < cy + 0.5 * leglen)))
    # hands hanging at the hip are never leg (bare legs: only the top of the thigh is checked)
    ri = rgb.astype(int)
    Lab0 = cv2.cvtColor(np.ascontiguousarray(rgb), cv2.COLOR_RGB2LAB)
    skin = solid & ((Lab0[..., 1] > 142) | (ri[..., 0] - ri[..., 1] > 45)) & (ri[..., 0] > 90)
    skin = nd.binary_opening(skin, structure=disk(2))
    s_other |= skin & (yy < cy + (0.3 if skin_legs else 0.5) * leglen)
    if skirt:
        s_other |= solid & (yy < cy + 0.3 * leglen)
    s_other &= ~nd.binary_dilation(s_lead | s_trail, structure=disk(3))
    if seeds and seeds.get('other'):
        cv = np.zeros((Hd, Wd), np.uint8)
        for line in [v for k_, v in seeds.items() if k_.startswith('other')]:
            pts = np.int32([[round(x), round(y)] for x, y in line]).reshape(-1, 1, 2)
            cv2.polylines(cv, [pts], False, 1, thickness=5)
        s_other |= (cv > 0) & solid
    mk = np.zeros((Hd, Wd), np.int32)
    mk[~solid] = 4
    mk[s_other] = 3
    mk[s_lead] = 1
    mk[s_trail] = 2
    sm = cv2.medianBlur(np.ascontiguousarray(rgb), 5)
    wimg = np.where(solid[..., None], sm, np.uint8([255, 0, 255]))
    ws = cv2.watershed(np.ascontiguousarray(wimg), mk)
    bad = (ws == -1) | ((ws == 4) & solid)
    if bad.any():
        good = ~bad & (ws > 0) & (ws < 4)
        _, (iy, ix) = nd.distance_transform_edt(~good, return_indices=True)
        ws = np.where(bad, ws[iy, ix], ws)
    lead, trail = (ws == 1) & solid, (ws == 2) & solid
    # TONE refinement: where Flow drew the far leg clearly darker, a pixel whose colour belongs to the other leg's
    # palette (k-means of each leg's seeded core) moves there, in solid pieces joined to that leg (no speckle)
    tone = None
    Lb = cv2.cvtColor(sm, cv2.COLOR_RGB2LAB).astype(np.float32)
    if s_lead.sum() > 200 and s_trail.sum() > 200 and not seeds:     # (hand seeds are trusted as they are)
        def pal(m, k=3):
            X = Lb[m]
            if len(X) > 20000:
                X = X[np.random.default_rng(0).choice(len(X), 20000, replace=False)]
            crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
            _, _, C = cv2.kmeans(X, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
            return C
        def dist(C):
            return np.min(np.linalg.norm(Lb[..., None, :] - C[None, None], axis=-1), -1)
        Ca, Cb = pal(s_lead), pal(s_trail)
        la, lb_ = np.median(Lb[s_lead][:, 0]), np.median(Lb[s_trail][:, 0])
        tone = float(la - lb_)
        if abs(tone) >= 8:
            da, db = dist(Ca), dist(Cb)
            for own, oth, d_own, d_oth in ((lead, trail, da, db), (trail, lead, db, da)):
                cand = own & (d_oth < d_own - 8) & (d_oth < 22) & ~nd.binary_dilation(s_lead | s_trail, structure=disk(2))
                cand = nd.binary_opening(cand, structure=disk(2))
                lbc, nc = nd.label(cand)
                if not nc:
                    continue
                touch = nd.binary_dilation(oth, structure=disk(2))
                szc = nd.sum(cand, lbc, range(1, nc + 1))
                hit = nd.maximum(touch, lbc, range(1, nc + 1))
                keep = np.isin(lbc, [i + 1 for i in range(nc) if hit[i] and szc[i] > 120])
                own &= ~keep
                oth |= keep
    other = solid & ~lead & ~trail
    out = dict(lead=lead, trail=trail, other=other, reg=r, tone=tone, crotch_y=cy, sole=int(sole), wid=wid,
               seeds=(s_lead, s_trail, s_other))
    return out


def seg_sheet(img, sg, path, label=''):
    a = np.array(img.convert('RGBA'))
    rgb = a[..., :3].astype(np.float32)
    al = a[..., 3:4] / 255.0
    base = rgb * al + 110 * (1 - al)
    o = base.copy()
    o[sg['lead']] = 0.5 * o[sg['lead']] + 0.5 * np.array([230, 60, 60])
    o[sg['trail']] = 0.5 * o[sg['trail']] + 0.5 * np.array([60, 110, 240])
    sd = np.full_like(base, 60)
    sd[a[..., 3] > 128] = 140
    s1, s2, s3 = sg['seeds']
    sd[s3] = (200, 200, 90)
    sd[sg['reg']['lead']] = (150, 90, 90)
    sd[sg['reg']['trail']] = (90, 100, 150)
    sd[s1] = (240, 50, 50)
    sd[s2] = (50, 100, 250)
    im = Image.fromarray(np.concatenate([base, sd, o], 1).astype(np.uint8))
    from PIL import ImageDraw
    ImageDraw.Draw(im).text((4, 4), f"{label} iou {sg['reg']['score']:.2f}  guide lead (red) / trail (blue), other seeds yellow", fill=(255, 255, 0))
    im.save(path)


def _lab(rgb):
    return cv2.cvtColor(np.ascontiguousarray(rgb, np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)


def _clusters(X, k):
    """k-means centres of Lab pixels X (features L x 0.5, a, b: materials split by hue first), and their sizes"""
    k = max(1, min(k, len(X) // 60))
    if len(X) > 15000:
        X = X[np.random.default_rng(1).choice(len(X), 15000, replace=False)]
    F = np.float32(X * [0.5, 1, 1])
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.3)
    _, lb, C = cv2.kmeans(F, k, None, crit, 4, cv2.KMEANS_PP_CENTERS)
    C = C / [0.5, 1, 1]
    n = np.bincount(lb[:, 0], minlength=k).astype(float)
    return np.float32(C), n


def _match(Ca, na, Cb, ab_tol=18.0, darker=True, nb=None, tone=0.0):
    """for each centre of Ca, the centre of Cb of the same material (nearest hue; Cb expected darker when darker=True):
    index or -1"""
    out = []
    ch = lambda C: np.hypot(C[..., 1] - 128, C[..., 2] - 128)
    hu = lambda C: np.degrees(np.arctan2(C[..., 2] - 128, C[..., 1] - 128))
    for c in Ca:
        # same material = same hue (a dark version of a colour loses chroma, so plain ab distance is not enough):
        # hue difference and chroma ratio where both are coloured, ab distance for greys
        dab = np.linalg.norm(Cb[:, 1:] - c[1:], axis=1)
        cb, cc = ch(Cb), ch(c)
        dh = np.abs((hu(Cb) - hu(c) + 180) % 360 - 180)
        colored = (cb > 6) & (cc > 6)
        dab = np.where(colored, 0.35 * dh + 0.4 * np.abs(cb - cc), dab)
        dl = Cb[:, 0] - c[0]
        # (greys have no hue: a grey stocking and a black shoe differ only in lightness, so it weighs more)
        lw = np.where(colored, 0.15, 0.6)
        cost = dab + lw * np.abs(dl) + (np.maximum(0, dl - 6) * 2 if darker else 0)
        if tone > 15:                               # a clearly darker far leg: its colours ARE darker
            cost = cost + np.where((dl > -0.4 * tone) if darker else (dl < 0.4 * tone), 40, 0)
        if nb is not None:                          # (a sliver of the other leg's colour is not a material)
            cost = np.where(nb < 0.04 * nb.sum(), 1e9, cost)
        j = int(np.argmin(cost))
        out.append(j if dab[j] < ab_tol and cost[j] < 1e8 else -1)
    return out


def _soft(Lab, C, vals, sigma=9.0):
    """per pixel: the values of the centres C blended by colour distance (no banding between materials)"""
    d = np.linalg.norm(Lab[..., None, :] * [0.5, 1, 1] - (C * [0.5, 1, 1])[None, None], axis=-1)
    w = np.exp(-(d - d.min(-1, keepdims=True)) ** 2 / (2 * sigma ** 2))
    w /= w.sum(-1, keepdims=True)
    return np.tensordot(w, vals, axes=([2], [0]))


def palette(Xn, Xf, faint=None, faint_ratio=0.82, far_ratio=0.74, k=4, pair='hue'):
    tone = float(np.median(Xn[:, 0]) - np.median(Xf[:, 0]))
    """the near -> far and far -> near colour moves from the two legs' Lab samples (one kit's frames pooled, so every
    frame of the kit gets the same moves): k-means centres per leg paired by hue; lightness as a ratio, chroma as an
    offset. faint (median far/near ratio over faint_ratio, or forced): the far look is the near colour x far_ratio."""
    Cn, nn = _clusters(Xn, k)
    Cf, nf = _clusters(Xf, k)
    mn = _match(Cn, nn, Cf, darker=True, nb=nf, tone=tone)    # near centre -> far centre of the same material
    mf = _match(Cf, nf, Cn, darker=False, nb=nn, tone=tone)   # far centre -> near centre
    if pair == 'rank':      # (Dec 2) a far leg drawn in ANOTHER material (porter98_w: a black far leg against a bare
        # near leg): no same-hue partner exists, so centres pair by lightness rank (light skin <-> the dark leg's lightest)
        rk = lambda C: np.argsort(np.argsort(C[:, 0])) / max(1, len(C) - 1)
        mn = [int(np.argmin(np.abs(rk(Cf) - r))) for r in rk(Cn)]
        mf = [int(np.argmin(np.abs(rk(Cn) - r))) for r in rk(Cf)]
    ratios = [(Cf[j][0] / max(Cn[i][0], 1), nn[i]) for i, j in enumerate(mn) if j >= 0]
    R = float(np.average([r for r, _ in ratios], weights=[w for _, w in ratios])) if ratios else 1.0
    if faint is None:
        faint = R > faint_ratio
    rn, abn = np.ones(len(Cn), np.float32), np.zeros((len(Cn), 2), np.float32)
    for i, j in enumerate(mn):
        if j >= 0 and not faint:
            rn[i], abn[i] = Cf[j][0] / max(Cn[i][0], 1), Cf[j][1:] - Cn[i][1:]
        else:                                       # faint, or no far match: a shadow of the near colour
            rn[i], abn[i] = (far_ratio if faint else min(R, 0.8)), -(Cn[i][1:] - 128) * 0.12
    # a centre with no same-hue partner (a black shoe against a brown one) pairs by lightness rank instead
    rank = lambda C: np.argsort(np.argsort(C[:, 0])) / max(1, len(C) - 1)
    rkn, rkf = rank(Cn), rank(Cf)
    mf = [i if i >= 0 else int(np.argmin(np.abs(rkn - rkf[j]))) for j, i in enumerate(mf)]
    rf, abf = np.ones(len(Cf), np.float32), np.zeros((len(Cf), 2), np.float32)
    for j, i in enumerate(mf):
        if i >= 0:
            rf[j], abf[j] = Cn[i][0] / max(Cf[j][0], 1), Cn[i][1:] - Cf[j][1:]
        else:
            rf[j], abf[j] = 1 / max(R, 0.5), (Cf[j][1:] - 128) * 0.1
    # the near leg only ever darkens and the far leg only ever lightens (a stripe or crease cluster matched across
    # the legs must not flip its tone)
    rn, rf = np.minimum(rn, 1.0), np.maximum(rf, 1.0)
    return dict(Cn=Cn, rn=rn, abn=abn, Cf=Cf, rf=rf, abf=abf, mf=mf, mn=mn, R=R, faint=bool(faint), nn=nn, nf=nf)


def recolour(img, near, far, crotch_y, mode='swap', cross=False, hip_angle=22.0, skirt=False,
             faint_ratio=0.82, far_ratio=0.74, arms=True, faint=None, swing=None, pal=None, dbg=None):
    """repaint the legs. mode 'swap': the old near leg takes the far leg's looks and the old far leg the near leg's
    (per material: k-means centres of each leg paired by hue; lightness SCALED so creases keep their contrast, chroma
    shifted). If Flow drew the far leg barely darker (median ratio over faint_ratio), the far look is the near colour
    x far_ratio instead, so the alternation reads. mode 'norm': only the far leg is moved to that look (the Flow frame of
    a faint set, so frames 1-3 and 4-6 share one near / far palette). Hip cut as in leg_swap.swap (the hips keep their
    look); cross=True for a passing frame: the swinging thigh is repainted over the support thigh."""
    a = np.array(img.convert('RGBA'))
    rgb, alpha = a[..., :3], a[..., 3]
    solid = alpha > 128
    Hh, Ww = alpha.shape
    yy, xx = np.mgrid[0:Hh, 0:Ww]
    L = _lab(rgb)
    legs = near | far
    ys = np.nonzero(legs.any(1))[0]
    sole = ys.max()
    leglen = max(10.0, sole - crotch_y)
    # crotch point P: the top of the background gap between the legs, else the guide's crotch
    bg = ~solid
    inner = bg & (np.cumsum(solid, 1) > 0) & (np.cumsum(solid[:, ::-1], 1)[:, ::-1] > 0) & (yy > crotch_y)
    lg, ng = nd.label(inner)
    Py, Px = crotch_y + 0.1 * leglen, None
    if ng:
        cand = [(i, o) for i, o in enumerate(nd.find_objects(lg), 1) if o[0].stop >= sole - 0.06 * leglen]
        if cand:
            i, o = max(cand, key=lambda c: (lg[c[1]] == c[0]).sum())
            gy, gx = np.nonzero(lg == i)
            j = np.argsort(gy)[:5]
            Py, Px = gy[j].mean(), gx[j].mean()
    Py = float(np.clip(Py, crotch_y, crotch_y + 0.12 * leglen))   # (3/4 views: the thighs overlap to the knee)
    if Px is None:
        bx = np.nonzero(legs[int(Py)])[0]
        Px = bx.mean() if len(bx) else Ww / 2
    lowr = yy > Py
    side = 1 if (near & lowr).any() and (far & lowr).any() and xx[near & lowr].mean() >= xx[far & lowr].mean() else -1
    d = (xx - Px) * side
    ycut = np.where(d > 0, Py - d * np.tan(np.radians(hip_angle)), Py - d * np.tan(np.radians(60)))
    ycut = np.maximum(ycut, crotch_y - 0.12 * leglen)
    if skirt:
        ycut = np.full_like(ycut, -1.0)
    below = (yy > ycut) | (yy > Py)            # (the cut only shapes what lies above the crotch point)
    ramp = np.where(yy > Py, 1.0, np.clip((yy - ycut) / 14.0, 0, 1)).astype(np.float32)   # a soft hip line
    N, F = near & below, far & below
    # CROSS (passing frame, P_ns -> P_fs): the old far leg swings; after the swap it is near and its thigh must cover
    # the support thigh: the support leg behind the line hip -> swinging knee joins the far region
    keep = np.zeros_like(N)
    if swing and mode == 'swap':
        # hand-given skeleton of the swinging leg where the support leg hides it ([[x, y, r], ...]): the support leg's
        # pixels inside it keep their near look, so the swinging leg (near after the swap) reads in front
        cap = np.zeros((Hh, Ww), np.uint8)
        for (x0, y0, r0), (x1, y1, r1) in zip(swing[:-1], swing[1:]):
            for t in np.linspace(0, 1, 40):
                cv2.circle(cap, (int(round(x0 + t * (x1 - x0))), int(round(y0 + t * (y1 - y0)))),
                           int(round(r0 + t * (r1 - r0))), 1, -1)
        keep = (cap > 0) & N
        N = N & ~keep
    elif cross and mode == 'swap':
        fb = lambda m: np.nonzero(m.any(1))[0].max() if m.any() else Hh
        fs = F & (yy > Py + 0.12 * (sole - Py))
        if fb(F) < fb(N) - 0.02 * leglen and fs.any():
            fy, fx = np.nonzero(fs)
            j = np.argsort(fy)[:max(5, len(fy) // 50)]
            K = np.array([fx[j].mean(), fy[j].mean()])
            fwd = 1 if xx[N & (yy > K[1])].mean() >= K[0] else -1
            row = np.nonzero(legs[int(Py)])[0]
            if len(row):
                back_x = row.min() if fwd > 0 else row.max()
                w = abs(row.max() - row.min())
                H0 = np.array([back_x + fwd * 0.62 * w, Py])
                kr = np.nonzero(fs[min(Hh - 1, int(K[1]) + 3)])[0]
                K0 = np.array([(kr.max() if fwd > 0 else kr.min()) if len(kr) else K[0], K[1]])
                tt = np.clip((yy - H0[1]) / max(1.0, K0[1] - H0[1]), 0, 1)
                xline = H0[0] + (K0[0] - H0[0]) * tt
                band = ((xx - xline) * fwd < 0) & below & (yy <= K0[1] + 2) & N
                # (the band is drawn in the near colours already: it stays as drawn, the rest of the support leg
                # darkens round it)
                N = N & ~band
                keep = band
                if dbg is not None:
                    dbg['cross'] = (H0, K0)
    # the outline rim (soft alpha) goes with the leg it borders
    rim = (alpha > 0) & (~solid | ~nd.binary_erosion(solid, structure=disk(2))) & ~N & ~F & ~keep & below
    lbl = np.where(N, 1, np.where(F, 2, 0))
    dist, (iy, ix) = nd.distance_transform_edt(lbl == 0, return_indices=True)
    grab = rim & (dist <= 3.5) & (lbl[iy, ix] > 0) & (legs | ~solid)
    N = N | (grab & (lbl[iy, ix] == 1))
    F = F | (grab & (lbl[iy, ix] == 2))
    # MATERIALS: each leg's colours, paired by hue
    core = lambda m: nd.binary_erosion(m, structure=disk(1)) & solid
    Xn, Xf = L[core(N)], L[core(F)]
    if len(Xn) < 200 or len(Xf) < 200:
        raise ValueError(f'a leg is too small to recolour: near {len(Xn)} far {len(Xf)} P {Px:.0f},{Py:.0f} side {side}')
    if pal is None:
        pal = palette(Xn, Xf, faint=faint, faint_ratio=faint_ratio, far_ratio=far_ratio)
    Cn, rn, abn, Cf, rf, abf, mf, R, faint = (pal[k] for k in ('Cn', 'rn', 'abn', 'Cf', 'rf', 'abf', 'mf', 'R', 'faint'))
    if mode == 'norm':                              # the far leg to the shadow look; the near leg as drawn
        if not faint:
            return img, dict(R=R, faint=False, changed=False)
        rf2 = np.float32([rf[j] * far_ratio for j in range(len(Cf))])
        abf2 = np.float32([abf[j] - (Cn[mf[j]][1:] - 128) * 0.12 if mf[j] >= 0 else abf[j] for j in range(len(Cf))])
        rf, abf = rf2, abf2
        N = np.zeros_like(N)
    vals_n = np.concatenate([rn[:, None], abn], 1)
    vals_f = np.concatenate([rf[:, None], abf], 1)
    tn = _soft(L, Cn, vals_n)
    tf = _soft(L, Cf, vals_f)
    wn = cv2.GaussianBlur(N.astype(np.float32), (0, 0), 0.9)
    wf = cv2.GaussianBlur(F.astype(np.float32), (0, 0), 0.9)
    sw = wn + wf
    sc = np.where(sw > 1, 1 / np.maximum(sw, 1e-6), 1)
    wn, wf = wn * sc * ramp, wf * sc * ramp
    Lo = L.copy()
    # (near-black stays near-black: a black shoe on the far leg is lifted little whatever it was paired with)
    lift_ok = np.clip((L[..., 0] - 45) / 45, 0, 1)
    tf0 = np.where(tf[..., 0] > 1, 1 + (tf[..., 0] - 1) * lift_ok, tf[..., 0])
    Lo[..., 0] = L[..., 0] * (1 + wn * (tn[..., 0] - 1) + wf * (tf0 - 1))
    Lo[..., 1:] = L[..., 1:] + wn[..., None] * tn[..., 1:] + wf[..., None] * tf[..., 1:]
    # nothing lightened past the near leg's lightest material
    cap = float(Cn[:, 0].max()) + 4 if mode == 'swap' else 255
    Lo[..., 0] = np.where(wf > 0, np.minimum(Lo[..., 0], np.maximum(cap, L[..., 0])), Lo[..., 0])
    res = cv2.cvtColor(np.clip(Lo, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
    # speckle guard: 3x3 medians along the seams and over the darkened leg (its thin light strokes break into dots)
    seam = nd.binary_dilation(N, structure=disk(1)) & nd.binary_dilation(F | keep, structure=disk(1))
    seam |= nd.binary_dilation(legs & (np.abs(yy - ycut) < 1.5), structure=disk(1))
    for reg in (N, F):
        seam |= nd.binary_dilation(reg, structure=disk(1)) & ~reg & nd.binary_erosion(solid, structure=disk(3)) & legs
    seam |= nd.binary_erosion(N if mode == 'swap' else F, structure=disk(1))
    seam = nd.binary_dilation(seam, structure=disk(2)) & solid & (N | F | nd.binary_dilation(N | F, structure=disk(2)))
    med = cv2.medianBlur(cv2.medianBlur(np.clip(res, 0, 255).astype(np.uint8), 3), 3).astype(np.float32)
    res = np.where(seam[..., None], med, res)
    res = np.clip(res, 0, 255).astype(np.uint8)
    info = dict(R=round(R, 3), faint=bool(faint), changed=True)
    if arms and mode == 'swap':
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from leg_swap import swap_arms
        ad = {}
        res = swap_arms(res, alpha, solid, int(crotch_y - 0.05 * leglen), ad)
        info['arms'] = ad.get('arms')
    if dbg is not None:
        dbg.update(N=N, F=F, keep=keep, ycut=ycut, P=(Px, Py))
    return Image.fromarray(np.dstack([res, alpha]), 'RGBA'), info


def flat_swap(img, near, far, crotch_y, tol=34.0):
    """(Dec 2) a far leg drawn in another material than the near one (porter98_w E1: a black far leg, a bare near leg):
    each leg's main colour (the median below the crotch; pixels within tol Lab of it, so the sandals and outlines stay)
    moves by a Lab offset to the other leg's main colour, with a soft weight by colour distance. Returns the image."""
    a = np.array(img.convert('RGBA'))
    Lab = _lab(a[..., :3])
    low = (np.arange(a.shape[0]) > crotch_y)[:, None]
    out = Lab.copy()
    mn = np.median(Lab[near & low], axis=0)
    mf = np.median(Lab[far & low], axis=0)
    for m, src, dst in ((near, mn, mf), (far, mf, mn)):
        reg = nd.binary_dilation(m, iterations=1) & low
        d = np.linalg.norm(Lab - src, axis=-1)
        w = np.clip((tol - d) / (0.4 * tol), 0, 1) * reg
        out = out + w[..., None] * (dst - src)
    rgb = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
    return Image.fromarray(np.dstack([rgb, a[..., 3]]), 'RGBA')


def pick_near(img, sg, near=None):
    """which segmented leg is the near one: the spec's 'lead'/'trail', else the lighter (median L over 5 apart),
    else Flow's habit: the guide's lead leg (drawn near: forward at contact, the support leg at passing)"""
    L = _lab(np.array(img.convert('RGB')))[..., 0]
    la = float(np.median(L[sg['lead']])) if sg['lead'].any() else 0
    lb = float(np.median(L[sg['trail']])) if sg['trail'].any() else 0
    if near in ('lead', 'trail'):
        k = near
    elif abs(la - lb) > 5:
        k = 'lead' if la > lb else 'trail'
    else:
        k = 'lead'
    return (sg['lead'], sg['trail']) if k == 'lead' else (sg['trail'], sg['lead']), k, round(la - lb, 1)


def debug_sheet(img, sg, nearm, farm, out, path, label='', dbg=None):
    a = np.array(img.convert('RGBA'))
    al = a[..., 3:4] / 255.0
    base = a[..., :3] * al + 110 * (1 - al)
    sd = np.full_like(base, 60.0)
    sd[a[..., 3] > 128] = 140
    sd[sg['other'] & (a[..., 3] > 128)] = (170, 170, 120)
    sd[nearm] = (220, 70, 60)
    sd[farm] = (60, 110, 230)
    s1, s2, s3 = sg['seeds']
    sd[s3] = (200, 200, 60)
    sd[s1 & nearm | s2 & nearm] = (255, 150, 140)
    sd[s1 & farm | s2 & farm] = (150, 190, 255)
    if dbg and 'N' in dbg:                       # what was recoloured: old near (darkened) / old far / kept
        sd2 = np.full_like(base, 60.0)
        sd2[a[..., 3] > 128] = 140
        sd2[dbg['N']] = (220, 70, 60)
        sd2[dbg['F']] = (60, 110, 230)
        sd2[dbg['keep']] = (60, 220, 90)
        sd = np.concatenate([sd, sd2], 1)
    b = np.array(out.convert('RGBA'))
    bo = b[..., :3] * (b[..., 3:4] / 255.0) + 110 * (1 - b[..., 3:4] / 255.0)
    im = Image.fromarray(np.concatenate([base, sd, bo], 1).astype(np.uint8))
    from PIL import ImageDraw
    ImageDraw.Draw(im).text((4, 4), label, fill=(255, 255, 0))
    im.save(path)


def overlay(img, r, path):
    a = np.array(img.convert('RGBA'))
    rgb = a[..., :3].astype(np.float32)
    bg = np.full_like(rgb, 110)
    al = (a[..., 3:4] / 255.0)
    base = rgb * al + bg * (1 - al)
    o = base.copy()
    o[r['lead']] = 0.45 * o[r['lead']] + 0.55 * np.array([230, 60, 60])
    o[r['trail']] = 0.45 * o[r['trail']] + 0.55 * np.array([60, 110, 240])
    out = np.concatenate([base, o], 1).astype(np.uint8)
    im = Image.fromarray(out)
    from PIL import ImageDraw
    ImageDraw.Draw(im).text((4, 4), f"iou {r['score']:.2f} s {r['s']:.2f} ax {r['ax']:.2f}", fill=(255, 255, 0))
    im.save(path)


# ---------------------------------------------------------------- kits from the cut cells
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SPRITES = os.path.join(ROOT, 'tests', 'lookdev', 'assets', 'sprites')
DEBUG = os.path.join(ROOT, 'tests', 'ep3_preview', 'legswap')
SEEDS = os.path.join(HERE, 'leg_seeds.json')
VIEW = {'ea': 'profile', 'wa': 'q_front', 'ha': 'q_back'}


def _md5(path):
    import hashlib
    return hashlib.md5(open(path, 'rb').read()).hexdigest()


def source(d, cell):
    """the Flow cell as cut: <set>/_flow/<cell>.png. A cell this tool rewrote (its md5 is in _flow/written.json) is
    read from the backup; any other (a fresh cut) replaces the backup first."""
    import json
    bak = os.path.join(d, '_flow')
    os.makedirs(bak, exist_ok=True)
    wj = os.path.join(bak, 'written.json')
    written = json.load(open(wj)) if os.path.exists(wj) else {}
    cp, bp = os.path.join(d, cell + '.png'), os.path.join(bak, cell + '.png')
    if not os.path.exists(bp) or written.get(cell) != _md5(cp):
        import shutil
        shutil.copy2(cp, bp)
    return Image.open(bp).convert('RGBA')


def _note_written(d, cell):
    import json
    wj = os.path.join(d, '_flow', 'written.json')
    written = json.load(open(wj)) if os.path.exists(wj) else {}
    written[cell] = _md5(os.path.join(d, cell + '.png'))
    json.dump(written, open(wj, 'w'), indent=1)


def run_kit(cid, kit, job, seeds_all, write=True, tag=''):
    """one walk kit: job = dict(src=[cells in cycle order, frames 1-3], frames=[guide frame per src], out=[new cells],
    cross=[per src], near, skirt, skin_legs, norm (rewrite a faint set's Flow cells with the shadow far leg), arms)"""
    d = os.path.join(SPRITES, f'c_{cid}')
    view = job.get('view') or VIEW[kit]          # ('view' names it for a p-group cycle: r5)
    seeds = seeds_all.get(cid, {})
    report = []
    srcs = {c: source(d, c) for c in job['src']}
    segs, nears = {}, {}
    single = [c for c in job['src'] if (seeds.get(c) or {}).get('single')]
    for c, fr in zip(job['src'], job.get('frames', range(len(job['src'])))):
        if c in single:                     # only one leg shows (it covers the other): the frame serves both halves
            continue
        img = srcs[c]
        sg = segment(img, view, fr, skirt=job.get('skirt', False), skin_legs=job.get('skin_legs', False),
                     seeds=seeds.get(c))
        segs[c] = (sg, fr)
    # near leg: one decision per kit (the same physical leg is near in frames 1-3)
    tones = []
    for c, (sg, fr) in segs.items():
        _, k, dl = pick_near(srcs[c], sg)
        tones.append(dl)
    # (Flow's near leg is the guide's lead leg; only a clearly lighter trail leg says otherwise)
    kk = job.get('near') or ('lead' if np.median(tones) >= -10 else 'trail')
    for c, (sg, fr) in segs.items():
        (nm, fm), _, _ = pick_near(srcs[c], sg, near=kk)
        nears[c] = (nm, fm)
    fr_ratio = job.get('far_ratio', 0.74)
    # one palette per kit: the near and far legs' pixels (below the crotch) of all its frames pooled
    Xn, Xf = [], []
    for c in segs:
        sg, fr = segs[c]
        nm, fm = nears[c]
        Lc = _lab(np.array(srcs[c])[..., :3])
        low = (np.arange(Lc.shape[0]) > sg['crotch_y'] + 0.08 * (sg['sole'] - sg['crotch_y']))[:, None]
        Xn.append(Lc[nd.binary_erosion(nm, structure=disk(2)) & low])
        Xf.append(Lc[nd.binary_erosion(fm, structure=disk(2)) & low])
    pal = palette(np.concatenate(Xn), np.concatenate(Xf), faint=job.get('faint'),
                  faint_ratio=job.get('faint_ratio', 0.82), far_ratio=fr_ratio, k=job.get('k', 4),
                  pair=job.get('pair', 'hue'))
    faint = pal['faint']
    Rs = [pal['R']]
    sw = seeds_all.get(cid, {})
    for i, c in enumerate(job['src']):
        o = job['out'][i]
        if c in single:
            report.append(f'{cid} {o}{tag} = {c} (one leg shows)')
            if write and o:
                srcs[c].save(os.path.join(d, o + '.png'))
            continue
        sg, fr = segs[c]
        nm, fm = nears[c]
        cross = job.get('cross', [False, False, kit == 'ea'] + [kit == 'ea'] * 3)[i]
        dbg = {}
        if job.get('flat'):                 # (Dec 2) two leg materials: a flat colour exchange (flat_swap)
            out, info = flat_swap(srcs[c], nm, fm, sg['crotch_y']), {'R': 'flat', 'arms': 'kept'}
        else:
            out, info = recolour(srcs[c], nm, fm, sg['crotch_y'], mode='swap', cross=cross, skirt=job.get('skirt', False) or job.get('nohip', False),   # (r6 'nohip': a tunic to the crotch)
                                 arms=job.get('arms', True), dbg=dbg, far_ratio=fr_ratio, faint=faint,
                                 swing=(sw.get(c) or {}).get('swing'), pal=pal)
        lab = (f"{cid} {o}{tag} <- swap({c}) f{fr} near={kk} tone {np.median(tones):+.0f} R {info['R']} "
               f"faint {faint} (kit R {np.median(Rs) if Rs else 0:.2f}) cross {cross} arms {info.get('arms')} "
               f"reg {sg['reg']['score']:.2f}{' SEEDS' if seeds.get(c) else ''}")
        debug_sheet(srcs[c], sg, nm, fm, out, os.path.join(DEBUG, f'g_{cid}_{o}{tag}.png'), lab, dbg)
        report.append(lab)
        if write and o:
            out.save(os.path.join(d, o + '.png'))
    # a kit no longer faint: Flow frames an earlier run normalised go back to the drawing
    if write and not (faint and job.get('norm', True)):
        import json
        wj = os.path.join(d, '_flow', 'written.json')
        written = json.load(open(wj)) if os.path.exists(wj) else {}
        for c in job['src']:
            if c in written:
                srcs[c].save(os.path.join(d, c + '.png'))
                written.pop(c)
                report.append(f'{cid} {c}: restored from _flow')
        json.dump(written, open(wj, 'w'), indent=1)
    # a faint set: the Flow frames get the same shadow far leg, so 1-3 and 4-6 read alike
    if faint and job.get('norm', True):
        for c in segs:
            sg, fr = segs[c]
            nm, fm = nears[c]
            out, info = recolour(srcs[c], nm, fm, sg['crotch_y'], mode='norm', skirt=job.get('skirt', False) or job.get('nohip', False),
                                 far_ratio=fr_ratio, faint=True, pal=pal)
            debug_sheet(srcs[c], sg, nm, fm, out, os.path.join(DEBUG, f'g_{cid}_{c}{tag}_norm.png'),
                        f'{cid} {c}: far leg to the shadow tone (R {info["R"]})')
            report.append(f'{cid} {c}: Flow frame normalised (far leg x{fr_ratio}; R was {info["R"]})')
            if write:
                out.save(os.path.join(d, c + '.png'))
                _note_written(d, c)
    return report


def kits(ids=None, write=True, only=None):
    """the kits in leg_guide_jobs.JOBS for these sets (all when ids is None): cells, set.json walk lists, walk_notes,
    cells.json; debug sheets in tests/ep3_preview/legswap/g_<set>_<cell>.png"""
    import json
    sys.path.insert(0, HERE)
    from leg_guide_jobs import JOBS, WALKS, STALE, NOTE
    os.makedirs(DEBUG, exist_ok=True)
    seeds_all = json.load(open(SEEDS)) if os.path.exists(SEEDS) else {}
    for cid in (ids or list(JOBS)):
        if cid not in JOBS:
            continue
        faint_kits = []
        for kit, job in JOBS[cid].items():
            if only and kit not in only:
                continue
            for line in run_kit(cid, kit, dict(job), seeds_all, write=write):
                print(line, flush=True)
                if 'normalised' in line and kit not in faint_kits:
                    faint_kits.append(kit)
        if write and not only:
            d = os.path.join(SPRITES, f'c_{cid}')
            st = json.load(open(os.path.join(d, 'set.json'), encoding='utf-8'))
            for key, frames in WALKS.get(cid, {}).items():
                st[key] = frames
            have = sorted(f[:-4] for f in os.listdir(d) if f.endswith('.png'))
            for nm in have:
                st.setdefault('faces', {}).setdefault(nm, 'right')
            notes = [n for n in st.get('walk_notes', []) if not any(k in n for k in STALE)]
            notes.append(NOTE.format(kits=' / '.join(JOBS[cid]),
                                     faint=f' (far leg drawn barely darker: {", ".join(faint_kits)} Flow frames get the '
                                           f'same shadow far leg)' if faint_kits else ''))
            st['walk_notes'] = notes
            cells = []
            for nm in have:
                im = Image.open(os.path.join(d, nm + '.png'))
                cells.append(dict(name=nm, group=nm[:2], w=im.width, h=im.height, ref=float(im.height)))
            json.dump(cells, open(os.path.join(d, 'cells.json'), 'w'), indent=1)
            json.dump(st, open(os.path.join(d, 'set.json'), 'w'), indent=1)
            print(cid, 'walks', {k: st.get(k) for k in WALKS.get(cid, {})}, flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'show':
        img = Image.open(a[1]).convert('RGBA')
        g = guide_legs(a[2], int(a[3]))
        r = register(np.array(img)[..., 3], g)
        overlay(img, r, a[4])
    elif a[0] == 'kits':                     # python leg_guide.py kits [<id ...>] [--dry] [--only ea,wa]
        only = a[a.index('--only') + 1].split(',') if '--only' in a else None
        ids = [x for i, x in enumerate(a[1:], 1) if not x.startswith('--') and a[i - 1] != '--only']
        kits(ids or None, write='--dry' not in a, only=only)
    elif a[0] == 'seg':
        img = Image.open(a[1]).convert('RGBA')
        sg = segment(img, a[2], int(a[3]), skirt='--skirt' in a)
        seg_sheet(img, sg, a[4], os.path.basename(a[1]))
